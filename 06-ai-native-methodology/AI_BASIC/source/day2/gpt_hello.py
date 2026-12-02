import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()  # OPENAI_API_KEY 환경변수를 자동으로 읽음
MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

response = client.responses.create(
    model=MODEL,
    input="파이썬의 장점 3가지를 짧게 알려줘.",
)

print(response.output_text)          # 답변 텍스트만 바로 꺼내는 편의 속성
print("-" * 40)
print("응답 ID     :", response.id)
print("모델        :", response.model)
print("입력 토큰    :", response.usage.input_tokens)
print("출력 토큰    :", response.usage.output_tokens)
