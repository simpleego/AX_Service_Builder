"""AI 코드 리뷰어: 파이썬 파일을 GPT·Claude에게 리뷰받고 JSON 리포트로 저장한다.

사용법:
    python reviewer.py sample_code.py
    python reviewer.py sample_code.py --provider claude --out report.json
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import llm_client

SYSTEM = (
    "너는 꼼꼼한 시니어 파이썬 코드 리뷰어야. "
    "입문 개발자가 이해할 수 있게 한국어로 짧고 구체적으로 설명해. "
    "확실하지 않은 내용은 추측하지 말고 problem에 '확인 필요'라고 적어."
)

REVIEW_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "score": {"type": "integer"},
        "issues": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "line": {"type": "integer"},
                    "severity": {"type": "string", "enum": ["high", "medium", "low"]},
                    "problem": {"type": "string"},
                    "suggestion": {"type": "string"},
                },
                "required": ["line", "severity", "problem", "suggestion"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["summary", "score", "issues"],
    "additionalProperties": False,
}


def build_prompt(code: str, filename: str) -> str:
    """리뷰 요청 프롬프트를 만든다. 코드에 줄 번호를 붙여 위치를 정확히 짚게 한다."""
    numbered = "\n".join(f"{i:3d} | {line}" for i, line in enumerate(code.splitlines(), 1))
    return (
        f"아래 파일 `{filename}` 을 리뷰해 줘.\n"
        "1) 버그 2) 예외 상황 3) 보안 4) 가독성 순서로 확인해.\n"
        "severity 기준: high=실행 오류나 보안 문제, medium=특정 상황의 오동작, low=가독성·스타일.\n"
        "score는 0~100점의 코드 품질 점수야.\n\n"
        f"<code>\n{numbered}\n</code>"
    )


def parse_review(text: str) -> dict:
    """모델의 JSON 답변을 검증해서 딕셔너리로 바꾼다."""
    data = json.loads(text)
    for key in ("summary", "score", "issues"):
        if key not in data:
            raise ValueError(f"리뷰 결과에 '{key}' 항목이 없습니다.")
    data["score"] = max(0, min(100, int(data["score"])))  # 0~100 범위로 보정
    return data


def review_code(code: str, filename: str, provider: str) -> dict:
    answer = llm_client.ask(provider, build_prompt(code, filename),
                            system=SYSTEM, json_schema=REVIEW_SCHEMA)
    review = parse_review(answer)
    review["provider"] = provider
    return review


def count_high(reviews: list[dict]) -> int:
    return sum(1 for r in reviews for issue in r["issues"] if issue["severity"] == "high")


def print_review(review: dict) -> None:
    print(f"\n■ {review['provider']} — 점수 {review['score']}점")
    print(f"  요약: {review['summary']}")
    for issue in sorted(review["issues"], key=lambda x: x["line"]):
        print(f"  [{issue['severity']:6}] {issue['line']}행: {issue['problem']}")
        print(f"           → {issue['suggestion']}")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="AI 코드 리뷰어")
    parser.add_argument("file", help="리뷰할 파이썬 파일")
    parser.add_argument("--provider", choices=["claude", "gpt", "both"], default="both")
    parser.add_argument("--out", default="review_report.json", help="리포트 저장 경로")
    args = parser.parse_args(argv)

    path = Path(args.file)
    code = path.read_text(encoding="utf-8")
    providers = ["claude", "gpt"] if args.provider == "both" else [args.provider]

    reviews = []
    for provider in providers:
        review = review_code(code, path.name, provider)
        print_review(review)
        reviews.append(review)

    report = {
        "file": str(path),
        "reviewed_at": datetime.now().isoformat(timespec="seconds"),
        "high_issues": count_high(reviews),
        "reviews": reviews,
    }
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n리포트 저장: {args.out} (high 이슈 {report['high_issues']}건)")

    # 배포 게이트 맛보기: 심각한 문제가 있으면 실패(1)로 종료
    return 1 if report["high_issues"] > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
