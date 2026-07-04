import asyncio
import json
import os
import re
from typing import Any

import google.generativeai as genai
from deepeval.metrics import GEval
from deepeval.models.base_model import DeepEvalBaseLLM
from deepeval.test_case import LLMTestCase, SingleTurnParams
from groq import AsyncGroq, Groq
from pydantic import BaseModel

GROQ_JUDGE_MODEL = "llama3-70b-8192"
GEMINI_JUDGE_MODEL = "gemini-1.5-flash"

_RELEVANCE_CRITERIA = (
    "Evaluate how directly and appropriately the actual output addresses the intent, "
    "constraints, and goals expressed in the input prompt. A high score means the response "
    "stays on topic, answers what was asked, and avoids irrelevant tangents."
)

_CLARITY_CRITERIA = (
    "Evaluate how clear, well-organized, and easy to understand the actual output is. "
    "A high score means the response uses precise language, logical structure, and readable "
    "formatting so the user can follow the answer without confusion."
)

_COMPLETENESS_CRITERIA = (
    "Evaluate whether the actual output fully covers every important aspect requested in the "
    "input prompt. A high score means the response is thorough, includes necessary details, "
    "and does not omit key parts of the task."
)

_ZERO_SCORE: dict[str, float | str] = {
    "relevance": 0.0,
    "clarity": 0.0,
    "completeness": 0.0,
    "overall": 0.0,
    "judge_model": "",
}

_JSON_PATTERN = re.compile(r"\{.*\}", re.DOTALL)


def _parse_schema_response(text: str, schema: type[BaseModel]) -> BaseModel:
    try:
        data: dict[str, Any] = json.loads(text)
    except json.JSONDecodeError:
        match = _JSON_PATTERN.search(text)
        if match is None:
            raise
        data = json.loads(match.group(0))
    return schema.model_validate(data)


def _normalize_score(raw: float | None) -> float:
    if raw is None:
        return 0.0
    return max(0.0, min(10.0, float(raw) * 10.0))


class GroqJudgeModel(DeepEvalBaseLLM):
    def __init__(self) -> None:
        self._model_id = GROQ_JUDGE_MODEL
        self._client: Groq | None = None
        self._async_client: AsyncGroq | None = None

    def load_model(self) -> Groq:
        if self._client is None:
            api_key = os.environ.get("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY is not set")
            self._client = Groq(api_key=api_key)
        return self._client

    def _load_async_model(self) -> AsyncGroq:
        if self._async_client is None:
            api_key = os.environ.get("GROQ_API_KEY")
            if not api_key:
                raise ValueError("GROQ_API_KEY is not set")
            self._async_client = AsyncGroq(api_key=api_key)
        return self._async_client

    def generate(
        self,
        prompt: str,
        schema: type[BaseModel] | None = None,
    ) -> str | BaseModel:
        client = self.load_model()
        response = client.chat.completions.create(
            model=self._model_id,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=1024,
        )
        text = response.choices[0].message.content or ""
        if schema is not None:
            return _parse_schema_response(text, schema)
        return text

    async def a_generate(
        self,
        prompt: str,
        schema: type[BaseModel] | None = None,
    ) -> str | BaseModel:
        client = self._load_async_model()
        response = await client.chat.completions.create(
            model=self._model_id,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.0,
            max_tokens=1024,
        )
        text = response.choices[0].message.content or ""
        if schema is not None:
            return _parse_schema_response(text, schema)
        return text

    def get_model_name(self) -> str:
        return self._model_id


class GeminiJudgeModel(DeepEvalBaseLLM):
    def __init__(self) -> None:
        self._model_id = GEMINI_JUDGE_MODEL
        self._model: genai.GenerativeModel | None = None

    def load_model(self) -> genai.GenerativeModel:
        if self._model is None:
            api_key = os.environ.get("GEMINI_API_KEY")
            if not api_key:
                raise ValueError("GEMINI_API_KEY is not set")
            genai.configure(api_key=api_key)
            self._model = genai.GenerativeModel(self._model_id)
        return self._model

    def generate(
        self,
        prompt: str,
        schema: type[BaseModel] | None = None,
    ) -> str | BaseModel:
        model = self.load_model()
        response = model.generate_content(prompt)
        text = response.text or ""
        if schema is not None:
            return _parse_schema_response(text, schema)
        return text

    async def a_generate(
        self,
        prompt: str,
        schema: type[BaseModel] | None = None,
    ) -> str | BaseModel:
        return await asyncio.to_thread(self.generate, prompt, schema)

    def get_model_name(self) -> str:
        return self._model_id


_groq_judge: GroqJudgeModel | None = None
_gemini_judge: GeminiJudgeModel | None = None


def _get_groq_judge() -> GroqJudgeModel:
    global _groq_judge
    if _groq_judge is None:
        _groq_judge = GroqJudgeModel()
    return _groq_judge


def _get_gemini_judge() -> GeminiJudgeModel:
    global _gemini_judge
    if _gemini_judge is None:
        _gemini_judge = GeminiJudgeModel()
    return _gemini_judge


def select_judge(model_name: str) -> DeepEvalBaseLLM:
    """Pick a cross-model judge so a provider never scores its own output."""
    normalized = model_name.strip().lower()
    if normalized == "groq":
        return _get_gemini_judge()
    if normalized in {"gemini", "cohere"}:
        return _get_groq_judge()
    return _get_gemini_judge()


async def _measure_criterion(
    judge: DeepEvalBaseLLM,
    name: str,
    criteria: str,
    test_case: LLMTestCase,
) -> float:
    metric = GEval(
        name=name,
        criteria=criteria,
        evaluation_params=[SingleTurnParams.INPUT, SingleTurnParams.ACTUAL_OUTPUT],
        model=judge,
        async_mode=False,
        verbose_mode=False,
    )
    await metric.a_measure(test_case)
    return _normalize_score(metric.score)


async def score_output(
    output_text: str,
    system_prompt: str,
    human_prompt: str,
    model_name: str,
) -> dict[str, float | str]:
    if not output_text.strip():
        return dict(_ZERO_SCORE)

    try:
        judge = select_judge(model_name)
        combined_input = f"{system_prompt}\n\n{human_prompt}".strip()
        test_case = LLMTestCase(input=combined_input, actual_output=output_text)

        relevance = await _measure_criterion(
            judge,
            "Relevance",
            _RELEVANCE_CRITERIA,
            test_case,
        )
        clarity = await _measure_criterion(
            judge,
            "Clarity",
            _CLARITY_CRITERIA,
            test_case,
        )
        completeness = await _measure_criterion(
            judge,
            "Completeness",
            _COMPLETENESS_CRITERIA,
            test_case,
        )
        overall = (relevance + clarity + completeness) / 3.0

        return {
            "relevance": relevance,
            "clarity": clarity,
            "completeness": completeness,
            "overall": overall,
            "judge_model": judge.get_model_name(),
        }
    except Exception:
        return dict(_ZERO_SCORE)
