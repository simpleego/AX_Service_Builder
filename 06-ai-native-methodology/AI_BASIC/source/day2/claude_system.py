"""교안 Day 2 5-4. system 프롬프트"""
import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")


def get_text(response) -> str:
    """Claude 응답에서 text 블록만 이어 붙여 반환"""
    return "".join(block.text for block in response.content if block.type == "text")

response = client.messages.create(
    model=MODEL,
    max_tokens=16000,
    system="너는 초등학생에게 설명하는 친절한 과학 선생님이야. 비유를 꼭 사용해.",
    messages=[{"role": "user", "content": "인공지능은 어떻게 공부해?"}],
)
print(get_text(response))
