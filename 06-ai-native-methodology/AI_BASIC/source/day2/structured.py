import json
import os
from dotenv import load_dotenv
import anthropic
from openai import OpenAI

load_dotenv()

# 받고 싶은 JSON의 모양 (JSON Schema)
schema = {
    "type": "object",
    "properties": {
        "language": {"type": "string"},
        "difficulty": {"type": "string", "enum": ["입문", "중급", "고급"]},
        "keywords": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["language", "difficulty", "keywords", "summary"],
    "additionalProperties": False,
}

text = "FastAPI는 파이썬으로 빠르게 REST API를 만들 수 있는 웹 프레임워크로, 타입 힌트와 비동기를 지원한다."
prompt = f"다음 글을 분석해 줘.\n\n<text>{text}</text>"

# --- Claude ---
claude = anthropic.Anthropic()
response = claude.messages.create(
    model=os.getenv("CLAUDE_MODEL", "claude-opus-5-5"),
    max_tokens=16000,
    output_config={"format": {"type": "json_schema", "schema": schema}},
    messages=[{"role": "user", "content": prompt}],
)
claude_text = next(b.text for b in response.content if b.type == "text")
claude_data = json.loads(claude_text)       # 문자열 → 딕셔너리
print("Claude:", claude_data)
print("  키워드:", claude_data["keywords"])

# --- GPT ---
gpt = OpenAI()
response = gpt.responses.create(
    model=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
    input=prompt,
    text={"format": {"type": "json_schema", "name": "analysis", "schema": schema, "strict": True}},
)
gpt_data = json.loads(response.output_text)
print("GPT   :", gpt_data)
print("  키워드:", gpt_data["keywords"])
