"""GPT와 Claude를 같은 방식으로 호출하는 공통 모듈.

MOCK_MODE=1 이면 실제 API를 호출하지 않고 가짜 응답을 돌려준다.
(API 키가 없을 때, 테스트할 때, CI에서 사용)
"""
import json
import os

from dotenv import load_dotenv

load_dotenv()

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")
PROVIDERS = ("claude", "gpt")


def is_mock() -> bool:
    return os.getenv("MOCK_MODE", "0") == "1"


def chat(provider: str, messages: list[dict], system: str = "",
         json_schema: dict | None = None) -> str:
    """대화 기록(messages)을 보내고 답변 텍스트를 돌려준다.

    messages 예: [{"role": "user", "content": "안녕"}]
    json_schema를 주면 그 형식의 JSON 문자열로 답한다.
    """
    if provider not in PROVIDERS:
        raise ValueError(f"provider는 {PROVIDERS} 중 하나여야 합니다: {provider}")
    if not messages or messages[-1]["role"] != "user":
        raise ValueError("마지막 메시지는 user 역할이어야 합니다.")

    if is_mock():
        return _mock_answer(provider, messages, json_schema)
    if provider == "claude":
        return _chat_claude(messages, system, json_schema)
    return _chat_gpt(messages, system, json_schema)


def ask(provider: str, prompt: str, system: str = "",
        json_schema: dict | None = None) -> str:
    """질문 하나를 보내는 간단한 버전"""
    return chat(provider, [{"role": "user", "content": prompt}], system, json_schema)


def _chat_claude(messages, system, json_schema):
    import anthropic  # 실제로 호출할 때만 불러온다

    client = anthropic.Anthropic()
    options = {}
    if system:
        options["system"] = system
    if json_schema:
        options["output_config"] = {"format": {"type": "json_schema", "schema": json_schema}}

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=16000,
        messages=messages,
        **options,
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude가 응답을 거절했습니다.")
    return "".join(block.text for block in response.content if block.type == "text")


def _chat_gpt(messages, system, json_schema):
    from openai import OpenAI

    client = OpenAI()
    options = {}
    if system:
        options["instructions"] = system
    if json_schema:
        options["text"] = {"format": {"type": "json_schema", "name": "result",
                                      "schema": json_schema, "strict": True}}

    response = client.responses.create(model=OPENAI_MODEL, input=messages, **options)
    return response.output_text


def _mock_answer(provider, messages, json_schema):
    if json_schema:
        return json.dumps(_fake_from_schema(json_schema), ensure_ascii=False)
    question = messages[-1]["content"]
    return f"[MOCK {provider}] '{question[:30]}'에 대한 연습용 답변입니다."


def _fake_from_schema(schema: dict):
    """JSON 스키마 모양에 맞는 가짜 데이터를 만든다"""
    if "enum" in schema:
        return schema["enum"][0]
    kind = schema.get("type")
    if kind == "object":
        return {key: _fake_from_schema(sub) for key, sub in schema["properties"].items()}
    if kind == "array":
        return []
    if kind == "integer":
        return 0
    if kind == "number":
        return 0.0
    if kind == "boolean":
        return False
    return "[MOCK]"
