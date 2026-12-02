import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()  # ANTHROPIC_API_KEY 환경변수를 자동으로 읽음
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")

response = client.messages.create(
    model=MODEL,
    max_tokens=16000,              # Claude는 max_tokens가 필수
    messages=[
        {"role": "user", "content": "파이썬의 장점 3가지를 짧게 알려줘."}
    ],
)

# content는 블록의 리스트. text 블록만 골라 출력
for block in response.content:
    if block.type == "text":
        print(block.text)

print("-" * 40)
print("응답 ID     :", response.id)
print("모델        :", response.model)
print("멈춘 이유    :", response.stop_reason)
print("입력 토큰    :", response.usage.input_tokens)
print("출력 토큰    :", response.usage.output_tokens)
