"""캡스톤 참조 구현 — 사내 정책 도우미 (GradioUI).

실행:
    python capstone_app.py            # 실제 모델(키 필요) 없으면 대본 모델로 동작
    python capstone_app.py --check    # 도구·가드레일만 점검(모델 호출 없음)

구성:
    researcher  CodeAgent + search_docs   (RAG, [D#] 인용 강제)
    analyst     CodeAgent + calc          (수치 계산)
    manager     supervisor (managed_agents)
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass

from smolagents import CodeAgent, InferenceClientModel, tool

# ---------------------------------------------------------------- 코퍼스 / 검색기
DOCS = [
    {"id": "D1", "title": "환불 정책", "text": "구매 후 14일 이내에는 전액 환불이 가능합니다. 14일 이후에는 50% 환불되며, 개봉한 상품은 환불이 제한됩니다."},
    {"id": "D2", "title": "배송 정책", "text": "평일 14시 이전 결제 건은 당일 출고됩니다. 도서산간 지역은 2일이 추가로 소요되며 추가 배송비 3,000원이 부과됩니다."},
    {"id": "D3", "title": "멤버십 혜택", "text": "연회비 39,000원으로 무료배송 5회와 상시 5% 할인을 제공합니다. 멤버십은 가입일로부터 1년간 유효합니다."},
    {"id": "D4", "title": "A/S 절차", "text": "제품 하자 발생 시 구매 내역을 지참하고 고객센터로 접수하세요. 수리 기간은 평균 3영업일이며 왕복 배송비는 회사가 부담합니다."},
    {"id": "D5", "title": "개인정보 처리", "text": "수집한 개인정보는 배송과 고객 응대 목적으로만 사용하며 보유 기간은 3년입니다. 회원 탈퇴 시 즉시 파기합니다."},
    {"id": "D6", "title": "프로모션 규정", "text": "할인 쿠폰은 중복 사용이 불가합니다. 프로모션 상품은 환불 시 쿠폰이 소멸되며, 최대 할인율은 30%입니다."},
]


class Retriever:
    """문자 n-gram TF-IDF 검색기. 외부 형태소 분석기 없이 한국어를 처리한다."""

    def __init__(self, docs: list[dict]):
        from sklearn.feature_extraction.text import TfidfVectorizer

        self.docs = docs
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=1)
        self.matrix = self.vec.fit_transform([d["text"] for d in docs])

    def search(self, query: str, k: int = 3) -> list[dict]:
        from sklearn.metrics.pairwise import cosine_similarity

        scores = cosine_similarity(self.vec.transform([query]), self.matrix)[0]
        order = scores.argsort()[::-1][:k]
        return [{**self.docs[i], "score": float(scores[i])} for i in order]


retriever = Retriever(DOCS)


# ---------------------------------------------------------------------- 도구
@tool
def search_docs(query: str, k: int = 3) -> str:
    """사내 정책 문서를 검색해 관련도 순으로 반환합니다. 정책·절차·혜택 질문에 사용하세요.

    Args:
        query: 검색어 (자연어 가능)
        k: 반환할 문서 수 (기본 3, 최대 6)
    """
    hits = retriever.search(query, k=min(k, 6))
    return "\n\n".join(f"[{h['id']}] {h['title']} | score={h['score']:.3f}\n{h['text']}" for h in hits)


@tool
def calc(expression: str) -> float:
    """사칙연산 식을 계산합니다. 예: "(39000 + 3000) * 0.05".

    Args:
        expression: 계산식 문자열 (숫자와 + - * / ( ) . 만 허용)
    """
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:
        raise ValueError("허용되지 않은 문자가 있습니다.")
    return round(eval(expression, {"__builtins__": {}}, {}), 2)


# ------------------------------------------------------------------ 가드레일
def has_citation(final_answer, agent_memory=None, agent=None) -> bool:
    """최종 답에 [D1] 형태의 문서 인용이 있는지 검사합니다."""
    ok = bool(re.search(r"\[D\d+\]", str(final_answer)))
    assert ok, "최종 답에 [D번호] 형식의 근거 인용이 없습니다."
    return ok


# ------------------------------------------------------------------- 에이전트
@dataclass
class App:
    manager: CodeAgent

    def ask(self, question: str) -> str:
        res = self.manager.run(question, return_full_result=True)
        if res.state != "success":
            return f"[확인 필요] 상태={res.state}\n마지막 출력: {res.output}"
        return str(res.output)


def build(model=None) -> App:
    model = model or InferenceClientModel()

    researcher = CodeAgent(
        tools=[search_docs],
        model=model,
        name="researcher",
        description="사내 정책 문서에서 근거를 찾아 [D번호] 인용과 함께 3줄 이내로 답합니다.",
        max_steps=5,
        final_answer_checks=[has_citation],
    )

    analyst = CodeAgent(
        tools=[calc],
        model=model,
        name="analyst",
        description="수치 계산이 필요할 때 호출합니다. 입력: 계산이 필요한 질문.",
        max_steps=4,
    )

    manager = CodeAgent(
        tools=[],
        model=model,
        managed_agents=[researcher, analyst],
        max_steps=8,
        instructions=(
            "정책·절차 질문은 researcher에게, 계산은 analyst에게 맡기세요. "
            "최종 답에는 반드시 [D번호] 인용을 포함하세요."
        ),
        final_answer_checks=[has_citation],
    )
    return App(manager)


# --------------------------------------------------------------------- 실행
def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="모델 호출 없이 도구만 점검")
    parser.add_argument("--share", action="store_true", help="Gradio 공개 링크")
    args = parser.parse_args()

    print("검색 점검:", [h["id"] for h in retriever.search("환불 며칠", k=3)])
    print("계산 점검:", calc("(39000 + 3000) * 0.05"))
    try:
        has_citation("인용 없음")
    except AssertionError as e:
        print("가드레일 점검:", e)

    if args.check:
        print("점검 완료 (모델 호출 없음)")
        return 0

    from smolagents import GradioUI

    app = build()
    GradioUI(app.manager).launch(share=args.share)
    return 0


if __name__ == "__main__":
    sys.exit(main())
