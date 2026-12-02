"""교안 Day 2 4-4. 추론 노력 조절: reasoning effort"""
import time
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

question = "1부터 100까지 숫자 중 3의 배수이면서 5의 배수가 아닌 수의 합은?"

for effort in ["low", "high"]:
    start = time.time()
    response = client.responses.create(
        model=MODEL,
        reasoning={"effort": effort},
        input=question,
    )
    elapsed = time.time() - start
    print(f"[effort={effort}] {elapsed:.1f}초, 출력 토큰 {response.usage.output_tokens}")
    print("  ", response.output_text[:200])
