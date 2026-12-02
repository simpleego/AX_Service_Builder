"""교안 Day 2 4-6. 오류 처리"""
import openai
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

try:
    response = client.responses.create(model=MODEL, input="안녕")
    print(response.output_text)
except openai.AuthenticationError:
    print("API 키가 올바르지 않습니다. .env 파일을 확인하세요.")
except openai.RateLimitError:
    print("요청이 너무 많거나 크레딧이 부족합니다. 잠시 후 다시 시도하세요.")
except openai.NotFoundError:
    print("모델 이름을 확인하세요.")
except openai.APIConnectionError:
    print("인터넷 연결을 확인하세요.")
except openai.APIStatusError as e:
    print(f"API 오류 ({e.status_code}): {e.message}")
