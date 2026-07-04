import json
import re

_VARIABLE_PATTERN = re.compile(r"\{\{(\w+)\}\}")


def substitute_variables(template: str, values: dict[str, str]) -> str:
    def replacer(match: re.Match[str]) -> str:
        key = match.group(1)
        return values.get(key, match.group(0))

    return _VARIABLE_PATTERN.sub(replacer, template)


def generate_snippets(
    system_prompt: str,
    human_prompt: str,
    model: str,
    variable_values: dict[str, str],
) -> dict[str, str]:
    resolved_system = substitute_variables(system_prompt, variable_values)
    resolved_human = substitute_variables(human_prompt, variable_values)

    return {
        "python": _python_snippet(resolved_system, resolved_human, model),
        "typescript": _typescript_snippet(resolved_system, resolved_human, model),
        "curl": _curl_snippet(resolved_system, resolved_human, model),
    }


def _python_snippet(system: str, human: str, model: str) -> str:
    return (
        "import os\n"
        "from groq import Groq\n"
        "\n"
        'client = Groq(api_key=os.environ["GROQ_API_KEY"])\n'
        "\n"
        "response = client.chat.completions.create(\n"
        f'    model="{model}",\n'
        "    messages=[\n"
        f'        {{"role": "system", "content": {json.dumps(system)}}},\n'
        f'        {{"role": "user",   "content": {json.dumps(human)}}}\n'
        "    ]\n"
        ")\n"
        "\n"
        "print(response.choices[0].message.content)\n"
    )


def _typescript_snippet(system: str, human: str, model: str) -> str:
    return (
        'import Groq from "groq-sdk";\n'
        "\n"
        'const client = new Groq({ apiKey: process.env.GROQ_API_KEY });\n'
        "\n"
        "const response = await client.chat.completions.create({\n"
        f'  model: "{model}",\n'
        "  messages: [\n"
        f"    {{ role: \"system\", content: {json.dumps(system)} }},\n"
        f"    {{ role: \"user\", content: {json.dumps(human)} }},\n"
        "  ],\n"
        "});\n"
        "\n"
        "console.log(response.choices[0]?.message?.content);\n"
    )


def _curl_snippet(system: str, human: str, model: str) -> str:
    body = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": human},
        ],
    }
    json_body = json.dumps(body)
    escaped = json_body.replace("\\", "\\\\").replace('"', '\\"').replace("$", "\\$")
    return (
        'curl https://api.groq.com/openai/v1/chat/completions \\\n'
        '  -H "Authorization: Bearer $GROQ_API_KEY" \\\n'
        '  -H "Content-Type: application/json" \\\n'
        f'  -d "{escaped}"\n'
    )
