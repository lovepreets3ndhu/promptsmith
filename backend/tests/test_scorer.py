"""Scorer service unit tests."""

from __future__ import annotations

import json
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from pydantic import BaseModel

from services.scorer_service import (
    GeminiJudgeModel,
    GroqJudgeModel,
    _measure_criterion,
    _normalize_score,
    _parse_schema_response,
    score_output,
    select_judge,
)


class SampleSchema(BaseModel):
    score: float


def test_select_judge_groq_uses_non_groq_judge() -> None:
    judge = select_judge("groq")
    assert isinstance(judge, GeminiJudgeModel)
    assert "groq" not in judge.get_model_name().lower()


def test_select_judge_gemini_uses_non_gemini_judge() -> None:
    judge = select_judge("gemini")
    assert isinstance(judge, GroqJudgeModel)
    assert "gemini" not in judge.get_model_name().lower()


def test_select_judge_cohere_uses_non_cohere_judge() -> None:
    judge = select_judge("cohere")
    assert isinstance(judge, GroqJudgeModel)
    name = judge.get_model_name().lower()
    assert "cohere" not in name


def test_normalize_score_scales_to_ten() -> None:
    assert _normalize_score(0.85) == 8.5
    assert _normalize_score(None) == 0.0
    assert _normalize_score(1.5) == 10.0


def test_parse_schema_response_from_json() -> None:
    result = _parse_schema_response('{"score": 9.5}', SampleSchema)
    assert result.score == 9.5


def test_parse_schema_response_from_embedded_json() -> None:
    result = _parse_schema_response(
        'Here is the result: {"score": 7.0}',
        SampleSchema,
    )
    assert result.score == 7.0


@pytest.mark.asyncio
async def test_score_output_returns_all_required_keys() -> None:
    with patch(
        "services.scorer_service._measure_criterion",
        new=AsyncMock(side_effect=[8.0, 7.0, 9.0]),
    ):
        result = await score_output(
            output_text="Answer text",
            system_prompt="System",
            human_prompt="Human",
            model_name="groq",
        )
    assert set(result.keys()) == {
        "relevance",
        "clarity",
        "completeness",
        "overall",
        "judge_model",
    }


@pytest.mark.asyncio
async def test_score_output_overall_is_average() -> None:
    with patch(
        "services.scorer_service._measure_criterion",
        new=AsyncMock(side_effect=[9.0, 6.0, 6.0]),
    ):
        result = await score_output("text", "sys", "human", "gemini")
    assert result["overall"] == pytest.approx(7.0)


@pytest.mark.asyncio
async def test_score_output_values_in_range() -> None:
    with patch(
        "services.scorer_service._measure_criterion",
        new=AsyncMock(side_effect=[10.0, 0.0, 5.5]),
    ):
        result = await score_output("text", "sys", "human", "cohere")
    for key in ("relevance", "clarity", "completeness", "overall"):
        value = result[key]
        assert isinstance(value, float)
        assert 0.0 <= value <= 10.0


@pytest.mark.asyncio
async def test_score_output_empty_text_returns_zeros() -> None:
    result = await score_output("", "sys", "human", "groq")
    assert result["overall"] == 0.0
    assert result["judge_model"] == ""


@pytest.mark.asyncio
async def test_score_output_exception_returns_zeros_without_raising() -> None:
    with patch(
        "services.scorer_service._measure_criterion",
        new=AsyncMock(side_effect=RuntimeError("judge failed")),
    ):
        result = await score_output("text", "sys", "human", "groq")
    assert result["overall"] == 0.0
    assert result["relevance"] == 0.0


@pytest.mark.asyncio
async def test_measure_criterion_normalizes_geval_score() -> None:
    metric = MagicMock()
    metric.score = 0.75
    metric.a_measure = AsyncMock()

    with patch("services.scorer_service.GEval", return_value=metric):
        score = await _measure_criterion(
            GroqJudgeModel(),
            "Relevance",
            "criteria",
            MagicMock(),
        )
    assert score == 7.5


def test_groq_judge_generate_and_load_model(mocker: pytest.MockFixture) -> None:
    mock_client = MagicMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"score": 1.0}'))]
    )
    mocker.patch.object(GroqJudgeModel, "load_model", return_value=mock_client)
    judge = GroqJudgeModel()
    text = judge.generate("Evaluate this")
    assert text == '{"score": 1.0}'
    parsed = judge.generate("Evaluate", SampleSchema)
    assert parsed.score == 1.0


@pytest.mark.asyncio
async def test_groq_judge_a_generate(mocker: pytest.MockFixture) -> None:
    mock_client = AsyncMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content="async result"))]
    )
    judge = GroqJudgeModel()
    judge._async_client = mock_client
    result = await judge.a_generate("prompt")
    assert result == "async result"


def test_gemini_judge_generate(mocker: pytest.MockFixture) -> None:
    mock_model = MagicMock()
    mock_model.generate_content.return_value = MagicMock(text="gemini text")
    mocker.patch.object(GeminiJudgeModel, "load_model", return_value=mock_model)
    judge = GeminiJudgeModel()
    assert judge.generate("prompt") == "gemini text"
    assert judge.get_model_name() == "gemini-1.5-flash"


@pytest.mark.asyncio
async def test_gemini_judge_a_generate(mocker: pytest.MockFixture) -> None:
    mocker.patch.object(
        GeminiJudgeModel,
        "generate",
        return_value="threaded",
    )
    judge = GeminiJudgeModel()
    result = await judge.a_generate("prompt")
    assert result == "threaded"


def test_groq_judge_sync_load_model_missing_key(mocker: pytest.MockFixture) -> None:
    mocker.patch.dict("os.environ", {}, clear=True)
    judge = GroqJudgeModel()
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        judge.load_model()


def test_gemini_judge_sync_load_model_missing_key(mocker: pytest.MockFixture) -> None:
    mocker.patch.dict("os.environ", {}, clear=True)
    judge = GeminiJudgeModel()
    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        judge.load_model()


def test_groq_judge_load_model_creates_client(mocker: pytest.MockFixture) -> None:
    mock_groq_cls = mocker.patch("services.scorer_service.Groq")
    mocker.patch.dict("os.environ", {"GROQ_API_KEY": "key"})
    judge = GroqJudgeModel()
    client = judge.load_model()
    assert client is mock_groq_cls.return_value
    assert judge.load_model() is client


def test_groq_judge_async_client_missing_key(mocker: pytest.MockFixture) -> None:
    mocker.patch.dict("os.environ", {}, clear=True)
    judge = GroqJudgeModel()
    with pytest.raises(ValueError, match="GROQ_API_KEY"):
        judge._load_async_model()


def test_gemini_judge_load_model_creates_model(mocker: pytest.MockFixture) -> None:
    mock_model_cls = mocker.patch("services.scorer_service.genai.GenerativeModel")
    mocker.patch("services.scorer_service.genai.configure")
    mocker.patch.dict("os.environ", {"GEMINI_API_KEY": "key"})
    judge = GeminiJudgeModel()
    model = judge.load_model()
    assert model is mock_model_cls.return_value
    assert judge.load_model() is model


def test_scorer_parse_schema_response_raises() -> None:
    with pytest.raises(json.JSONDecodeError):
        _parse_schema_response("not json at all", SampleSchema)


def test_scorer_select_judge_unknown_defaults_to_gemini() -> None:
    judge = select_judge("unknown-provider")
    assert isinstance(judge, GeminiJudgeModel)


def test_scorer_groq_load_async_client(mocker: pytest.MockFixture) -> None:
    mocker.patch.dict("os.environ", {"GROQ_API_KEY": "key"})
    judge = GroqJudgeModel()
    client = judge._load_async_model()
    assert client is not None
    assert judge._load_async_model() is client


def test_scorer_gemini_generate_with_schema(mocker: pytest.MockFixture) -> None:
    mock_model = MagicMock()
    mock_model.generate_content.return_value = MagicMock(
        text='{"score": 4.5}',
    )
    mocker.patch.object(GeminiJudgeModel, "load_model", return_value=mock_model)
    judge = GeminiJudgeModel()
    parsed = judge.generate("prompt", SampleSchema)
    assert parsed.score == 4.5


@pytest.mark.asyncio
async def test_groq_judge_a_generate_with_schema(mocker: pytest.MockFixture) -> None:
    mock_client = AsyncMock()
    mock_client.chat.completions.create.return_value = MagicMock(
        choices=[MagicMock(message=MagicMock(content='{"score": 2.0}'))]
    )
    mocker.patch.dict("os.environ", {"GROQ_API_KEY": "key"})
    judge = GroqJudgeModel()
    judge._async_client = mock_client
    parsed = await judge.a_generate("prompt", SampleSchema)
    assert parsed.score == 2.0
