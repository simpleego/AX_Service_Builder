import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = "https://api.openai.com/v1/responses"
headers = {
    "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}",  # 인증 방식이 Claude와 다름
    "Content-Type": "application/json",
}
body = {
    "model": os.getenv("OPENAI_MODEL", "gpt-5-mini"),
    "input": "인공지능을 한 문장으로 설명해 주세요.",
}

response = requests.post(url, headers=headers, json=body, timeout=120)
print("상태 코드:", response.status_code)

data = response.json()
if response.status_code != 200:
    print("오류:", data)
else:
    # output 리스트에서 type이 "message"인 항목의 텍스트를 찾음
    for item in data["output"]:
        if item["type"] == "message":
            for content in item["content"]:
                if content["type"] == "output_text":
                    print("답변:", content["text"])
    print("사용 토큰:", data["usage"])
