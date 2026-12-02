"""교안 Day 2 5-9. 오류 처리"""
import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")


def get_text(response) -> str:
    """Claude 응답에서 text 블록만 이어 붙여 반환"""
    return "".join(block.text for block in response.content if block.type == "text")

try:
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": "안녕"}],
    )
    if response.stop_reason == "refusal":
        print("모델이 응답을 거절했습니다.")
    else:
        print(get_text(response))
except anthropic.AuthenticationError:
    print("API 키가 올바르지 않습니다. .env 파일을 확인하세요.")
except anthropic.BadRequestError as e:
    print(f"요청 형식 오류: {e.message}")
except anthropic.NotFoundError:
    print("모델 이름을 확인하세요.")
except anthropic.RateLimitError:
    print("요청이 너무 많습니다. 잠시 후 다시 시도하세요.")
except anthropic.APIConnectionError:
    print("인터넷 연결을 확인하세요.")
except anthropic.APIStatusError as e:
    print(f"API 오류 ({e.status_code}): {e.message}")
