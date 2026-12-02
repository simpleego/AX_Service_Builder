"""교안 Day 2 4-5. 스트리밍"""
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

stream = client.responses.create(
    model=MODEL,
    input="AI Native 개발에 대해 5문장으로 설명해 줘.",
    stream=True,
)

for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
print()
