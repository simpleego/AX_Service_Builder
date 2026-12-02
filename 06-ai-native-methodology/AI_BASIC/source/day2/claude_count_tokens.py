"""교안 Day 2 5-8. 요청 전에 토큰 수 세기"""
import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")


def get_text(response) -> str:
    """Claude 응답에서 text 블록만 이어 붙여 반환"""
    return "".join(block.text for block in response.content if block.type == "text")

messages = [{"role": "user", "content": "인공지능의 역사를 자세히 설명해 줘."}]

count = client.messages.count_tokens(model=MODEL, messages=messages)
print("입력 토큰 수:", count.input_tokens)

price_per_million = 4.00   # 예: 입력 100만 토큰당 $4 (모델·시점마다 다름, 가격표 확인)
print(f"예상 입력 비용: ${count.input_tokens * price_per_million / 1_000_000:.6f}")
