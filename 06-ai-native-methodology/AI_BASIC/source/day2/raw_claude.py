import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = "https://api.anthropic.com/v1/messages"
headers = {
    "x-api-key": os.getenv("ANTHROPIC_API_KEY"),   # 인증
    "anthropic-version": "2026-10-21",              # API 버전
    "content-type": "application/json",
}
body = {
    "model": os.getenv("CLAUDE_MODEL", "claude-opus-5-5"),
    "max_tokens": 16000,
    "messages": [
        {"role": "user", "content": "인공지능을 한 문장으로 설명해 주세요."}
    ],
}

response = requests.post(url, headers=headers, json=body, timeout=120)
print("상태 코드:", response.status_code)

data = response.json()
if response.status_code != 200:
    print("오류:", data)
else:
    # content는 블록의 리스트. type이 "text"인 블록에 답변이 있음
    for block in data["content"]:
        if block["type"] == "text":
            print("답변:", block["text"])
    print("사용 토큰:", data["usage"])
