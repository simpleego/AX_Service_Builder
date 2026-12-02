"""GPT vs Claude 비교 챗봇: 한 번 질문하면 두 모델의 답을 나란히 보여 준다.

사용법:
    python chat_compare.py
명령어:
    /reset    대화 기록 지우기
    /history  지금까지 주고받은 횟수 보기
    /save     대화 기록을 JSON 파일로 저장
    quit      종료
"""
import json
import time
from pathlib import Path

import llm_client

SYSTEM = "너는 입문 개발자를 돕는 친절한 멘토야. 5문장 이내로 답해."


class DualChat:
    """두 모델과의 대화 기록을 따로 관리한다."""

    def __init__(self, providers=llm_client.PROVIDERS, system=SYSTEM):
        self.providers = list(providers)
        self.system = system
        self.histories = {p: [] for p in self.providers}

    def send(self, user_text: str) -> dict:
        user_text = user_text.strip()
        if not user_text:
            raise ValueError("빈 메시지는 보낼 수 없습니다.")

        results = {}
        for provider in self.providers:
            history = self.histories[provider]
            history.append({"role": "user", "content": user_text})
            start = time.time()
            try:
                answer = llm_client.chat(provider, history, system=self.system)
            except Exception:
                history.pop()  # 실패하면 방금 넣은 질문을 되돌린다
                raise
            history.append({"role": "assistant", "content": answer})
            results[provider] = {"answer": answer, "seconds": round(time.time() - start, 2)}
        return results

    def reset(self) -> None:
        self.histories = {p: [] for p in self.providers}

    def turns(self) -> int:
        """주고받은 횟수 (질문 1개 + 답변 1개 = 1회)"""
        return len(self.histories[self.providers[0]]) // 2

    def save(self, path: str) -> None:
        Path(path).write_text(json.dumps(self.histories, ensure_ascii=False, indent=2),
                              encoding="utf-8")


def main():
    chat = DualChat()
    mode = "MOCK(연습) 모드" if llm_client.is_mock() else "실제 API 모드"
    print(f"GPT vs Claude 비교 챗봇 — {mode}  (명령어: /reset /history /save quit)")

    while True:
        text = input("\n나: ").strip()
        if text.lower() == "quit":
            break
        if text == "/reset":
            chat.reset()
            print("대화 기록을 지웠습니다.")
            continue
        if text == "/history":
            print(f"지금까지 {chat.turns()}번 주고받았습니다.")
            continue
        if text == "/save":
            chat.save("chat_history.json")
            print("chat_history.json 에 저장했습니다.")
            continue
        if not text:
            continue

        try:
            results = chat.send(text)
        except Exception as e:
            print(f"오류가 발생했습니다: {e}")
            continue

        for provider, result in results.items():
            print(f"\n■ {provider} ({result['seconds']}초)")
            print(result["answer"])


if __name__ == "__main__":
    main()
