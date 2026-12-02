import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

history = [
    {"role": "developer", "content": "너는 간결하게 답하는 코딩 도우미야."},
]

print("GPT와 대화를 시작합니다. (종료: quit)")
while True:
    user_input = input("\n나: ")
    if user_input.strip().lower() == "quit":
        break

    history.append({"role": "user", "content": user_input})

    response = client.responses.create(model=MODEL, input=history)
    answer = response.output_text

    # 모델의 답도 기록에 추가해야 다음 질문에서 기억함
    history.append({"role": "assistant", "content": answer})
    print(f"GPT: {answer}")
    print(f"   (누적 입력 토큰: {response.usage.input_tokens})")
