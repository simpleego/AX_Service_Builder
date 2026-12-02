import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
SYSTEM = "너는 간결하게 답하는 코딩 도우미야."


def get_text(response) -> str:
    return "".join(block.text for block in response.content if block.type == "text")


messages = []  # Claude는 system을 messages 밖에 따로 둠

print("Claude와 대화를 시작합니다. (종료: quit)")
while True:
    user_input = input("\n나: ")
    if user_input.strip().lower() == "quit":
        break

    messages.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        messages=messages,
    )

    # 응답 내용 전체를 그대로 기록에 추가 (생각 블록 포함)
    messages.append({"role": "assistant", "content": response.content})

    print(f"Claude: {get_text(response)}")
    print(f"   (누적 입력 토큰: {response.usage.input_tokens})")
