"""교안 Day 2 5-7. effort로 생각의 양 조절"""
import time
import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")


def get_text(response) -> str:
    """Claude 응답에서 text 블록만 이어 붙여 반환"""
    return "".join(block.text for block in response.content if block.type == "text")

question = "1부터 100까지 숫자 중 3의 배수이면서 5의 배수가 아닌 수의 합은?"

for effort in ["low", "high"]:
    start = time.time()
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": question}],
    )
    elapsed = time.time() - start
    print(f"[effort={effort}] {elapsed:.1f}초, 출력 토큰 {response.usage.output_tokens}")
    print("  ", get_text(response)[:200])
