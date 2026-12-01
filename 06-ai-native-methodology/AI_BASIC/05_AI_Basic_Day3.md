> **AI 기초 사전 과정 강의 교안** · [← Day 2 — GPT와 LLM 이해, API로 사용하기](04_AI_Basic_Day2.md) · [📚 목차](02_AI_Basic.md) · [부록 →](06_AI_Basic_Appendix.md)

# Day 3 — AI Native 개발과 품질 자동화 입문

> 오늘의 질문: **"AI가 만든 코드를 어떻게 믿고 쓸 수 있을까?"**

---

## 1교시. AI Native 개발 패러다임

> 🔗 본 과정 **6-1. AI Native 개발 패러다임 이해**의 사전 학습입니다.

### 🎯 학습 목표
- AI-Assisted 개발과 AI Native 개발의 차이를 설명할 수 있다.
- 대표적인 AI 코딩 도구의 종류와 특징을 구분할 수 있다.
- AI가 만든 코드를 검증하는 원칙을 설명할 수 있다.

### 💡 1-1. 개발 방식의 변화

| 단계 | 이름 | AI의 역할 | 비유 |
|---|---|---|---|
| 1 | 전통적 개발 | 없음 | 혼자 운전 |
| 2 | **AI-Assisted** (보조) | 자동 완성, 질문에 답변 | 내비게이션 |
| 3 | **AI Native** (협업) | 설계·구현·테스트·리뷰를 함께 수행 | 운전 보조 시스템 + 동승한 정비사 |

AI Native 개발은 "AI를 가끔 쓰는 것"이 아닙니다. **개발 프로세스 전체가 AI와 협업하는 것을 전제로 설계**된 방식입니다.

### 💡 1-2. AI 코딩 도구의 종류

| 유형 | 예시 | 하는 일 |
|---|---|---|
| 채팅형 | ChatGPT, Claude.ai | 질문하고 코드를 받아서 복사 |
| IDE 통합형 | GitHub Copilot, Cursor | 편집기 안에서 자동 완성, 코드 수정 |
| **에이전트형** | Claude Code, Codex 등 | 파일을 읽고, 코드를 고치고, 명령을 실행하고, 테스트까지 스스로 반복 |
| API 활용형 | 우리가 만든 프로그램 | 내 서비스와 자동화 파이프라인에 AI를 넣음 |

> 💡 에이전트형 도구는 **"목표를 주면 여러 단계를 스스로 수행"**합니다. 예: "로그인 API에 테스트를 추가하고 통과할 때까지 고쳐 줘"

### 💡 1-3. AI 협업 워크플로우

```mermaid
flowchart TB
    A["① 명세 작성 (사람)<br/>무엇을, 왜, 어떤 조건으로 만들지 명확히"]
    B["② 계획 수립 (AI + 사람)<br/>AI가 계획 제안 → 사람이 검토·수정"]
    C["③ 구현 (AI)<br/>AI가 코드 초안 작성"]
    subgraph D["④ 검증 (사람 + 자동화) ⭐ 오늘의 핵심"]
        direction LR
        D1["사람의 코드 리뷰<br/><small>이해 못 하면 통과 금지</small>"]
        D2["자동 테스트<br/><small>pytest</small>"]
        D3["AI 코드 리뷰<br/><small>2교시</small>"]
    end
    E["⑤ 통합·배포 (자동화)<br/>Git 커밋 → CI 자동 테스트 → 배포 게이트 통과 시 배포"]
    A --> B --> C --> D --> E
    D -. "문제 발견 시 되돌아가 수정" .-> C
    classDef h fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef mix fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ai fill:#fce4ec,stroke:#c2185b,color:#880e4f
    classDef auto fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef v fill:#fff3e0,stroke:#ef6c00,color:#e65100
    class A h
    class B mix
    class C ai
    class D1,D2,D3 v
    class E auto
    style D fill:#fff8e1,stroke:#f9a825,stroke-width:2px,color:#e65100
```

### 💡 1-4. AI가 만든 코드를 검증하는 6원칙

| # | 원칙 | 이유 |
|---|---|---|
| 1 | **이해하지 못한 코드는 쓰지 않는다** | 문제가 생기면 고칠 수 없음 |
| 2 | **실행하고 테스트한다** | AI는 그럴듯하지만 틀린 코드를 만들 수 있음 (환각) |
| 3 | **존재하는 API인지 확인한다** | 없는 함수, 오래된 사용법을 쓸 수 있음 (Day 2 5교시의 temperature 사례) |
| 4 | **보안을 확인한다** | 키 하드코딩, 입력값 검증 누락, 위험한 명령 실행 |
| 5 | **작게 나눠 요청한다** | 한 번에 큰 것을 요청하면 검증이 어려움 |
| 6 | **사람이 최종 책임진다** | "AI가 만들었다"는 변명이 되지 않음 |

### 💡 1-5. AI에게 프로젝트 규칙 알려주기

에이전트형 도구는 프로젝트 폴더의 **규칙 파일**을 읽고 따릅니다. Claude Code는 `CLAUDE.md`, 여러 도구가 함께 쓰는 `AGENTS.md` 등이 있습니다.

```markdown
# CLAUDE.md 예시

## 프로젝트 개요
입문자용 AI 실습 프로젝트. Python 3.12, pytest 사용.

## 규칙
- API 키는 절대 코드에 쓰지 말고 .env에서 읽는다.
- 새 함수를 만들면 tests/ 에 테스트도 함께 만든다.
- 코드를 바꾼 뒤에는 `pytest day3` 를 실행해 통과를 확인한다.
- 주석과 메시지는 한국어로 쓴다.
```

> 💡 규칙 파일은 **AI에게 주는 팀 온보딩 문서**입니다. 본 과정에서 자세히 다룹니다.

### ✅ 확인 퀴즈
30. AI-Assisted 개발과 AI Native 개발의 차이는?
31. AI가 만든 코드를 검증하는 원칙 중 3가지를 쓰세요.

---

## 2교시. AI 코드 리뷰어 만들기

> 🔗 본 과정 **6-2. 생성형 AI 기반 코드 생성·리뷰 심화**의 사전 학습입니다.

### 🎯 학습 목표
- GPT와 Claude를 같은 방식으로 호출하는 공통 모듈을 만들 수 있다.
- 파이썬 파일을 읽어 AI에게 리뷰를 요청하고, 결과를 JSON 리포트로 저장할 수 있다.
- API 키 없이도 실습할 수 있는 MOCK 모드를 이해한다.

### 💡 2-1. 만들 프로그램

```mermaid
flowchart LR
    SRC[/"sample_code.py"/] --> RV["reviewer.py"]
    RV --> CL["Claude"]
    RV --> GP["GPT"]
    CL --> REP[("review_report.json")]
    GP --> REP
    REP --> SCR["화면 출력"]
    REP --> G{"high 이슈가<br/>있나?"}
    G -- "예" --> F(["종료 코드 1 = 실패"])
    G -- "아니오" --> P(["종료 코드 0 = 성공"])
    classDef f_ fill:#f5f5f5,stroke:#616161,color:#212121
    classDef rv fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef llm fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef rep fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef bad fill:#ffebee,stroke:#c62828,color:#b71c1c
    classDef ok fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    class SRC,SCR f_
    class RV rv
    class CL,GP llm
    class REP,G rep
    class F bad
    class P ok
```

### 🔧 2-2. 공통 모듈: llm_client.py

Day 2에서 GPT와 Claude는 호출 방법이 조금씩 달랐습니다. 매번 신경 쓰지 않도록 **같은 함수로 부를 수 있게 감싸는 모듈**을 만듭니다.

**MOCK 모드**: `.env`의 `MOCK_MODE=1`이면 실제 API를 부르지 않고 가짜 답변을 돌려줍니다.
- API 키가 없는 수강생도 프로그램 흐름을 끝까지 실습할 수 있습니다.
- 테스트와 CI에서 **돈과 시간을 쓰지 않고**, **항상 같은 결과**로 검증할 수 있습니다.

`day3/llm_client.py`

```python
"""GPT와 Claude를 같은 방식으로 호출하는 공통 모듈.

MOCK_MODE=1 이면 실제 API를 호출하지 않고 가짜 응답을 돌려준다.
(API 키가 없을 때, 테스트할 때, CI에서 사용)
"""
import json
import os

from dotenv import load_dotenv

load_dotenv()

CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")
PROVIDERS = ("claude", "gpt")


def is_mock() -> bool:
    return os.getenv("MOCK_MODE", "0") == "1"


def chat(provider: str, messages: list[dict], system: str = "",
         json_schema: dict | None = None) -> str:
    """대화 기록(messages)을 보내고 답변 텍스트를 돌려준다.

    messages 예: [{"role": "user", "content": "안녕"}]
    json_schema를 주면 그 형식의 JSON 문자열로 답한다.
    """
    if provider not in PROVIDERS:
        raise ValueError(f"provider는 {PROVIDERS} 중 하나여야 합니다: {provider}")
    if not messages or messages[-1]["role"] != "user":
        raise ValueError("마지막 메시지는 user 역할이어야 합니다.")

    if is_mock():
        return _mock_answer(provider, messages, json_schema)
    if provider == "claude":
        return _chat_claude(messages, system, json_schema)
    return _chat_gpt(messages, system, json_schema)


def ask(provider: str, prompt: str, system: str = "",
        json_schema: dict | None = None) -> str:
    """질문 하나를 보내는 간단한 버전"""
    return chat(provider, [{"role": "user", "content": prompt}], system, json_schema)


def _chat_claude(messages, system, json_schema):
    import anthropic  # 실제로 호출할 때만 불러온다

    client = anthropic.Anthropic()
    options = {}
    if system:
        options["system"] = system
    if json_schema:
        options["output_config"] = {"format": {"type": "json_schema", "schema": json_schema}}

    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=16000,
        messages=messages,
        **options,
    )
    if response.stop_reason == "refusal":
        raise RuntimeError("Claude가 응답을 거절했습니다.")
    return "".join(block.text for block in response.content if block.type == "text")


def _chat_gpt(messages, system, json_schema):
    from openai import OpenAI

    client = OpenAI()
    options = {}
    if system:
        options["instructions"] = system
    if json_schema:
        options["text"] = {"format": {"type": "json_schema", "name": "result",
                                      "schema": json_schema, "strict": True}}

    response = client.responses.create(model=OPENAI_MODEL, input=messages, **options)
    return response.output_text


def _mock_answer(provider, messages, json_schema):
    if json_schema:
        return json.dumps(_fake_from_schema(json_schema), ensure_ascii=False)
    question = messages[-1]["content"]
    return f"[MOCK {provider}] '{question[:30]}'에 대한 연습용 답변입니다."


def _fake_from_schema(schema: dict):
    """JSON 스키마 모양에 맞는 가짜 데이터를 만든다"""
    if "enum" in schema:
        return schema["enum"][0]
    kind = schema.get("type")
    if kind == "object":
        return {key: _fake_from_schema(sub) for key, sub in schema["properties"].items()}
    if kind == "array":
        return []
    if kind == "integer":
        return 0
    if kind == "number":
        return 0.0
    if kind == "boolean":
        return False
    return "[MOCK]"
```

**코드 읽기 포인트**

| 부분 | 설명 |
|---|---|
| `chat()` / `ask()` | 프로그램의 다른 부분은 이 두 함수만 사용. 어느 회사 모델인지는 `provider`로 선택 |
| `import anthropic`을 함수 안에서 | MOCK 모드에서는 SDK와 키가 없어도 동작하게 함 |
| `_fake_from_schema()` | JSON 스키마를 보고 형식에 맞는 가짜 데이터를 만듦 |

> 💡 이처럼 외부 서비스를 감싸는 모듈을 **어댑터(Adapter)**라고 부릅니다. 나중에 다른 모델을 추가해도 이 파일만 고치면 됩니다.

### 🔧 2-3. 리뷰받을 코드: sample_code.py

일부러 문제를 넣은 코드입니다. 몇 개의 문제를 찾을 수 있는지 먼저 직접 리뷰해 보세요.

`day3/sample_code.py`

```python
import os

API_KEY = "sk-test-1234567890"


def average(scores):
    return sum(scores) / len(scores)


def read_config(path):
    f = open(path)
    return f.read()


def run_command(user_input):
    os.system("echo " + user_input)


def find_user(users, name):
    for u in users:
        if u["name"] == name:
            return u
```

<details>
<summary>정답 보기 (먼저 직접 찾아보세요)</summary>

| 행 | 문제 | 심각도 |
|---|---|---|
| 3 | API 키를 코드에 직접 작성 (하드코딩) | high |
| 7 | 빈 리스트면 `ZeroDivisionError` | high |
| 11 | 파일을 닫지 않음 (`with` 미사용), 인코딩 미지정 | medium |
| 16 | 사용자 입력을 그대로 시스템 명령에 붙임 → **명령어 주입** 보안 취약점 | high |
| 19~21 | 찾지 못하면 아무 말 없이 `None` 반환 | low |

</details>

### 🔧 2-4. 리뷰어 본체: reviewer.py

`day3/reviewer.py`

```python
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
```

**코드 읽기 포인트**

| 부분 | 설명 |
|---|---|
| `SYSTEM` | 역할 + 대상 + 환각 방지 지시 (Day 2 6교시의 프롬프트 5요소) |
| `REVIEW_SCHEMA` | 답변을 항상 같은 JSON 형식으로 받기 위한 스키마 |
| `build_prompt()` | 코드에 줄 번호를 붙여 AI가 위치를 정확히 짚게 함 |
| `parse_review()` | **AI의 답도 검증**: 필수 항목 확인, 점수 범위 보정 |
| `return 1 if ... else 0` | 프로그램 종료 코드. 0 = 성공, 1 = 실패. **CI가 이 값으로 통과·실패를 판단**함 (5교시) |

### 🔧 2-5. 실행해 보기

```powershell
cd day3

# 1) MOCK 모드로 흐름 확인 (API 키 불필요)
$env:MOCK_MODE="1"
python reviewer.py sample_code.py

# 2) 실제 API로 리뷰 (.env에 키가 있어야 함)
$env:MOCK_MODE="0"
python reviewer.py sample_code.py --provider claude
python reviewer.py sample_code.py --provider both --out my_report.json
```

> 💡 `$env:이름="값"`은 PowerShell에서 **현재 터미널에만** 환경변수를 설정하는 방법입니다. 이렇게 설정한 값은 `.env` 파일의 값보다 우선합니다.

실제 API 실행 결과 예시 (모델과 실행 시점에 따라 다름):

```
■ claude — 점수 35점
  요약: 하드코딩된 API 키와 명령어 주입 취약점이 있어 즉시 수정이 필요합니다.
  [high  ] 3행: API 키가 소스 코드에 그대로 노출되어 있습니다.
           → 환경변수나 .env 파일에서 읽어 오세요.
  [high  ] 7행: scores가 빈 리스트이면 ZeroDivisionError가 발생합니다.
           → 빈 리스트인지 먼저 확인하세요.
  ...
리포트 저장: review_report.json (high 이슈 5건)
```

### 📊 실습: 두 모델의 리뷰 비교

| 비교 항목 | Claude | GPT |
|---|---|---|
| 찾은 문제 수 | | |
| 정답표(2-3)와 일치한 수 | | |
| 정답표에 없는데 찾은 것 (타당한가?) | | |
| 틀린 지적 (환각) | | |
| 점수 | | |

> 💡 같은 코드를 여러 번 리뷰시키면 결과가 조금씩 다를 수 있습니다. 그래서 **AI 리뷰는 사람의 리뷰와 테스트를 대체하지 않고 보완**합니다.

### ✍️ 과제
1. 여러분이 이전에 작성한 파이썬 파일을 리뷰시켜 보세요.
2. `SYSTEM` 프롬프트에 "PEP 8 스타일 위반도 low로 알려줘"를 추가하고 결과를 비교하세요.
3. 리뷰 결과를 보고 `sample_code.py`를 고친 뒤 다시 리뷰시켜 점수가 오르는지 확인하세요.

### ✅ 확인 퀴즈
32. MOCK 모드가 필요한 이유 두 가지는?
33. 프로그램의 종료 코드 0과 1은 각각 무엇을 뜻하나요?

---

## 3교시. 테스트 자동화 기초

> 🔗 본 과정 **6-4. E2E 테스트 자동화 구현**의 사전 학습입니다.

### 🎯 학습 목표
- 테스트를 자동화하는 이유와 테스트 피라미드(단위·통합·E2E)를 설명할 수 있다.
- pytest로 테스트를 작성하고 실행할 수 있다.
- LLM 호출을 가짜(Mock)로 바꿔 테스트하는 방법을 이해한다.

### 💡 3-1. 왜 테스트를 자동화하나

| 수동 테스트 | 자동 테스트 |
|---|---|
| 코드를 고칠 때마다 직접 실행해서 눈으로 확인 | 명령 한 줄로 수백 개를 몇 초 만에 확인 |
| 깜빡하고 빠뜨림 | 매번 같은 항목을 빠짐없이 확인 |
| 사람마다 기준이 다름 | 기준이 코드로 명확히 남음 |

**AI Native 개발에서는 더욱 중요합니다.** AI가 코드를 빠르게 많이 만들수록, 그 코드가 맞는지 확인하는 **안전망**이 필요합니다. 테스트가 있으면 AI에게 "테스트가 통과할 때까지 고쳐 줘"라고 시킬 수도 있습니다.

### 💡 3-2. 테스트 피라미드

```mermaid
flowchart TB
    E2E["🔺 E2E 테스트<br/>사용자처럼 프로그램 전체를 실행<br/><small>느림 · 적게</small>"]
    INT["통합 테스트<br/>여러 모듈이 함께 잘 동작하는지<br/><small>중간</small>"]
    UNIT["단위 테스트<br/>함수 하나하나가 맞는지<br/><small>빠름 · 많이</small>"]
    E2E --- INT --- UNIT
    classDef e fill:#ffebee,stroke:#c62828,color:#b71c1c
    classDef i fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef u fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    class E2E e
    class INT i
    class UNIT u
```

| 종류 | 대상 | 이 교안의 예 |
|---|---|---|
| **단위** | 함수 하나 | `calculate_cost()`, `parse_review()` |
| **통합** | 여러 부품의 협력 | `review_code()` = 프롬프트 생성 + LLM 호출 + 결과 검증 |
| **E2E** (End-to-End) | 사용자 관점의 전체 흐름 | 터미널에서 `python reviewer.py ...` 실행 → 리포트 파일 생성 확인 |

> 💡 웹 서비스의 E2E 테스트는 **Playwright** 같은 도구로 실제 브라우저를 자동으로 조작해 "로그인 → 글쓰기 → 확인"을 검사합니다. 본 과정 6-4에서 다룹니다.

### 🔧 3-3. 첫 번째 테스트: 단위 테스트

테스트할 함수입니다.

`day3/cost.py`

```python
"""토큰 사용량으로 API 비용을 계산하는 함수 (테스트 연습용)"""


def calculate_cost(input_tokens: int, output_tokens: int,
                   input_price: float, output_price: float) -> float:
    """비용(달러)을 계산한다. 가격은 100만 토큰당 달러."""
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("토큰 수는 0 이상이어야 합니다.")
    cost = (input_tokens * input_price + output_tokens * output_price) / 1_000_000
    return round(cost, 6)
```

테스트 파일입니다. **파일 이름은 `test_`로 시작**하고, **함수 이름도 `test_`로 시작**해야 pytest가 찾습니다.

`day3/tests/test_cost.py`

```python
import pytest

from cost import calculate_cost


def test_basic_cost():
    # 입력 100만 토큰 × $4 + 출력 100만 토큰 × $20 = $24
    assert calculate_cost(1_000_000, 1_000_000, 4.0, 20.0) == 24.0


def test_zero_tokens():
    assert calculate_cost(0, 0, 4.0, 20.0) == 0.0


def test_small_request():
    # 입력 1,000 토큰, 출력 500 토큰 → 0.004 + 0.01 = 0.014
    assert calculate_cost(1_000, 500, 4.0, 20.0) == pytest.approx(0.014)


def test_negative_tokens_raise_error():
    with pytest.raises(ValueError):
        calculate_cost(-1, 0, 4.0, 20.0)


@pytest.mark.parametrize("inp, out, expected", [
    (1_000_000, 0, 4.0),
    (0, 1_000_000, 20.0),
    (500_000, 500_000, 12.0),
])
def test_many_cases(inp, out, expected):
    assert calculate_cost(inp, out, 4.0, 20.0) == pytest.approx(expected)
```

| 문법 | 의미 |
|---|---|
| `assert 조건` | 조건이 거짓이면 테스트 실패 |
| `pytest.approx(값)` | 소수점 오차를 허용하며 비교 (`0.1 + 0.2 == 0.3`은 거짓!) |
| `with pytest.raises(에러):` | 이 안에서 해당 에러가 **나야** 성공 |
| `@pytest.mark.parametrize` | 같은 테스트를 여러 입력값으로 반복 |

pytest가 `day3` 폴더의 모듈을 찾을 수 있게 설정 파일을 만듭니다.

`day3/pytest.ini`

```ini
[pytest]
pythonpath = .
testpaths = tests
```

실행:

```powershell
# ai_basic 폴더에서
pytest day3 -v
```

```
day3\tests\test_cost.py::test_basic_cost PASSED
day3\tests\test_cost.py::test_zero_tokens PASSED
day3\tests\test_cost.py::test_small_request PASSED
day3\tests\test_cost.py::test_negative_tokens_raise_error PASSED
...
```

### 🔧 3-4. 실패를 경험해 보기

`cost.py`의 `/ 1_000_000`을 `/ 1_000`으로 일부러 바꾸고 다시 실행해 보세요.

```
FAILED day3/tests/test_cost.py::test_basic_cost - assert 24000.0 == 24.0
```

**어떤 테스트가, 어떤 값 때문에** 실패했는지 정확히 알려 줍니다. 확인했으면 원래대로 되돌리세요.

> 💡 **"테스트가 실패하는 것을 먼저 보라"**: 테스트가 정말로 버그를 잡을 수 있는지 확인하는 좋은 습관입니다.

### 🔧 3-5. LLM을 가짜로 바꿔 테스트하기 (Mock)

LLM을 실제로 호출하는 테스트에는 문제가 있습니다.

| 문제 | 설명 |
|---|---|
| 비용 | 테스트할 때마다 돈이 듦 |
| 속도 | 한 번에 몇 초~수십 초 |
| 불안정 | 매번 답이 달라서 `assert`로 비교하기 어려움 |
| 키 필요 | CI 서버나 다른 팀원 환경에 키가 없을 수 있음 |

해결책: **LLM 호출 부분만 가짜 함수로 바꿔 끼우고, 나머지 로직을 테스트**합니다. pytest의 `monkeypatch`를 사용합니다.

`day3/tests/test_reviewer.py`

```python
import json

import pytest

import llm_client
import reviewer


def test_build_prompt_adds_line_numbers():
    prompt = reviewer.build_prompt("a = 1\nb = 2", "x.py")
    assert "  1 | a = 1" in prompt
    assert "  2 | b = 2" in prompt
    assert "x.py" in prompt


def test_parse_review_clamps_score():
    text = json.dumps({"summary": "ok", "score": 150, "issues": []})
    assert reviewer.parse_review(text)["score"] == 100


def test_parse_review_rejects_missing_key():
    with pytest.raises(ValueError):
        reviewer.parse_review(json.dumps({"summary": "ok"}))


def test_parse_review_rejects_broken_json():
    with pytest.raises(json.JSONDecodeError):
        reviewer.parse_review("이건 JSON이 아닙니다")


def test_review_code_with_fake_llm(monkeypatch):
    """LLM 호출을 가짜 함수로 바꿔서, 리뷰어의 '나머지 로직'만 테스트한다."""
    fake_answer = json.dumps({
        "summary": "0으로 나누기 위험",
        "score": 60,
        "issues": [{"line": 2, "severity": "high",
                    "problem": "빈 리스트면 ZeroDivisionError",
                    "suggestion": "빈 리스트를 먼저 검사"}],
    })

    def fake_ask(provider, prompt, system="", json_schema=None):
        assert json_schema is reviewer.REVIEW_SCHEMA   # 스키마를 제대로 넘겼는지 확인
        return fake_answer

    monkeypatch.setattr(llm_client, "ask", fake_ask)

    review = reviewer.review_code("def f(x):\n    return 1 / len(x)", "f.py", "claude")
    assert review["provider"] == "claude"
    assert review["score"] == 60
    assert reviewer.count_high([review]) == 1


def test_mock_mode_returns_schema_shaped_json(monkeypatch):
    monkeypatch.setenv("MOCK_MODE", "1")
    review = reviewer.review_code("x = 1", "x.py", "gpt")
    assert review["issues"] == []
    assert review["summary"] == "[MOCK]"
```

| 도구 | 하는 일 |
|---|---|
| `monkeypatch.setattr(모듈, "함수명", 가짜함수)` | 테스트하는 동안만 함수를 바꿔 끼움. 테스트가 끝나면 자동 원상복구 |
| `monkeypatch.setenv("이름", "값")` | 테스트하는 동안만 환경변수를 설정 |

### 🔧 3-6. E2E 테스트: 사용자처럼 실행하기

`subprocess`로 터미널에서 명령을 입력하는 것과 똑같이 프로그램을 실행하고, 결과를 확인합니다.

`day3/tests/test_e2e_cli.py`

```python
"""E2E(종단 간) 테스트: 사용자가 터미널에서 실행하는 것과 똑같이 프로그램을 실행해 본다."""
import json
import os
import subprocess
import sys
from pathlib import Path

DAY3 = Path(__file__).resolve().parent.parent


def test_reviewer_cli_end_to_end(tmp_path):
    report = tmp_path / "report.json"
    env = {**os.environ, "MOCK_MODE": "1", "PYTHONIOENCODING": "utf-8"}

    result = subprocess.run(
        [sys.executable, "reviewer.py", "sample_code.py", "--out", str(report)],
        cwd=DAY3, env=env, capture_output=True, text=True, encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr        # 정상 종료
    assert "리포트 저장" in result.stdout                 # 화면 출력 확인
    data = json.loads(report.read_text(encoding="utf-8"))  # 파일 생성 확인
    assert data["file"] == "sample_code.py"
    assert len(data["reviews"]) == 2                     # claude, gpt 두 개
```

> 💡 `tmp_path`는 pytest가 제공하는 **임시 폴더**입니다. 테스트가 만든 파일이 프로젝트 폴더를 어지럽히지 않습니다.

### 🔧 3-7. 전체 실행

```powershell
pytest day3 -v
```

```
...
day3\tests\test_e2e_cli.py::test_reviewer_cli_end_to_end PASSED
day3\tests\test_reviewer.py::test_build_prompt_adds_line_numbers PASSED
...
============================= 14 passed in 0.31s =============================
```

> 💡 **API 키 없이, 돈을 쓰지 않고, 1초 안에** 리뷰어 프로그램 전체를 검증했습니다. (테스트 수와 시간은 환경마다 조금 다를 수 있습니다.)

### ✍️ 과제
1. `calculate_cost`에 "가격이 음수면 에러"라는 규칙을 추가하고, 테스트를 **먼저** 작성한 뒤 구현하세요. (이런 방식을 **TDD, 테스트 주도 개발**이라고 합니다)
2. Claude나 GPT에게 `cost.py`를 보여 주고 "빠진 테스트 케이스를 제안해 줘"라고 요청해 보세요. 제안이 타당한지 직접 판단하세요.

### ✅ 확인 퀴즈
34. 테스트 피라미드에서 가장 많이 작성해야 하는 테스트는? 그 이유는?
35. LLM을 호출하는 코드를 테스트할 때 Mock을 쓰는 이유는?

---

## 4교시. Git과 GitHub 기초

### 🎯 학습 목표
- Git이 필요한 이유와 핵심 개념(저장소, 커밋, 브랜치)을 설명할 수 있다.
- 기본 명령어로 변경 사항을 커밋하고 GitHub에 올릴 수 있다.
- Pull Request로 협업하는 흐름을 이해한다.

### 💡 4-1. Git이란: 코드의 타임머신

❌ `최종.py` → `최종_수정.py` → `최종_진짜최종.py` → `최종_진짜최종2.py` 처럼 파일을 계속 복사하는 대신,
✅ Git은 **하나의 파일**에 모든 변경 기록을 커밋으로 남깁니다.

```mermaid
gitGraph
    commit id: "첫 작성"
    commit id: "리뷰어 추가"
    commit id: "테스트 추가"
    commit id: "버그 수정"
```

| 개념 | 설명 | 비유 |
|---|---|---|
| **저장소 (Repository)** | Git이 관리하는 프로젝트 폴더 | 앨범 |
| **커밋 (Commit)** | 변경 사항을 기록한 하나의 시점 | 사진 한 장 + 설명 |
| **브랜치 (Branch)** | 독립적으로 작업하는 갈래 | 평행 세계 |
| **원격 저장소 (Remote)** | GitHub 같은 서버에 있는 저장소 | 클라우드 백업 |
| **Pull Request (PR)** | 내 브랜치를 main에 합쳐 달라는 요청 | 결재 요청서 |

### 💡 4-2. 파일의 세 가지 상태

```mermaid
flowchart LR
    W["📁 작업 폴더<br/><small>파일 수정</small>"] -- "git add" --> S["📋 스테이징 영역<br/><small>이번 커밋에 넣을 것</small>"]
    S -- "git commit" --> R[("🗄 로컬 저장소<br/><small>기록 완료</small>")]
    R -- "git push" --> G[("☁ GitHub<br/><small>원격 저장소</small>")]
    G -. "git pull" .-> W
    classDef w fill:#f5f5f5,stroke:#616161,color:#212121
    classDef s fill:#fffde7,stroke:#f9a825,color:#f57f17
    classDef r fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef g fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    class W w
    class S s
    class R r
    class G g
```

### 🔧 4-3. 실습: 첫 커밋

**① 설치와 설정** (최초 1회)

Git을 설치한 뒤(git-scm.com), 이름과 이메일을 설정합니다.

```powershell
git config --global user.name "홍길동"
git config --global user.email "my-email@example.com"
```

**② 저장소 만들기**

```powershell
cd ai_basic
git init
git status
```

**③ ⚠️ `.env`가 올라가지 않는지 반드시 확인**

`git status` 결과에 `.env`가 **보이면 안 됩니다.** 보인다면 Day 2 3교시의 `.gitignore`를 다시 확인하세요.

```
Untracked files:
  .gitignore
  day1/
  day2/
  day3/
  requirements.txt
                       ← .env, .venv 는 목록에 없어야 정상
```

**④ 커밋하기**

```powershell
git add .
git commit -m "AI 기초 과정 실습 코드 추가"
git log --oneline
```

**⑤ 수정하고 다시 커밋**

```powershell
# sample_code.py 를 수정한 뒤
git status            # 무엇이 바뀌었나
git diff              # 어떻게 바뀌었나 (자세히)
git add day3/sample_code.py
git commit -m "sample_code: 빈 리스트 평균 계산 버그 수정"
```

> 💡 **좋은 커밋 메시지**: "수정" ❌ → "reviewer: 점수가 100을 넘지 않도록 보정" ✅. 무엇을, 왜 바꿨는지 씁니다. AI에게 `git diff` 결과를 주고 커밋 메시지 초안을 부탁할 수도 있습니다.

### 🔧 4-4. GitHub에 올리기

1. github.com에서 새 저장소를 만듭니다 (`ai-basic`, **Private** 권장).
2. 화면에 나오는 주소로 연결하고 올립니다.

```powershell
git branch -M main
git remote add origin https://github.com/내아이디/ai-basic.git
git push -u origin main
```

### 🔧 4-5. 브랜치와 Pull Request

실무에서는 main에 직접 올리지 않고, **브랜치에서 작업 → PR → 리뷰 → 합치기(merge)** 순서로 진행합니다.

```powershell
git switch -c feature/cost-validation     # 새 브랜치 만들고 이동
# ... 코드 수정, 테스트 실행 ...
git add .
git commit -m "cost: 음수 가격 입력 시 에러 처리"
git push -u origin feature/cost-validation
```

GitHub 화면에서 **"Compare & pull request"** 버튼을 눌러 PR을 만듭니다.

```mermaid
gitGraph
    commit id: "시작"
    branch feature/cost-validation
    checkout feature/cost-validation
    commit id: "작업 1"
    commit id: "작업 2"
    commit id: "작업 3"
    checkout main
    merge feature/cost-validation id: "PR 합치기" tag: "리뷰 + CI 통과"
```

> 💡 다음 교시에서 PR을 만들면 **자동으로 테스트가 실행**되게 만듭니다. 테스트가 실패하면 합칠 수 없게 하는 것이 **배포 게이트**의 시작입니다.

### 📋 자주 쓰는 Git 명령어

| 명령 | 하는 일 |
|---|---|
| `git status` | 현재 상태 확인 (가장 자주 씀) |
| `git add 파일` / `git add .` | 커밋할 파일 담기 |
| `git commit -m "메시지"` | 기록하기 |
| `git log --oneline` | 기록 목록 보기 |
| `git diff` | 변경 내용 보기 |
| `git switch -c 브랜치` | 새 브랜치 만들고 이동 |
| `git push` / `git pull` | GitHub로 올리기 / 내려받기 |

### ✅ 확인 퀴즈
36. `git add`와 `git commit`의 차이는?
37. `.env` 파일이 Git에 올라가지 않게 하려면 어떻게 해야 하나요?

---

## 5교시. GitHub Actions CI 입문

> 🔗 본 과정 **6-5. GitHub Actions 기반 CI 구축**, **6-6. 배포 게이트 설계 실습**의 사전 학습입니다.

### 🎯 학습 목표
- CI(지속적 통합)의 개념과 필요성을 설명할 수 있다.
- GitHub Actions 워크플로우 YAML의 구조를 읽고 작성할 수 있다.
- push·PR 때 pytest가 자동으로 실행되게 만들 수 있다.
- Secrets와 배포 게이트의 개념을 이해한다.

### 💡 5-1. CI란

**CI(Continuous Integration, 지속적 통합)**: 코드를 올릴 때마다 **자동으로 빌드하고 테스트**해서 문제를 일찍 발견하는 방법

```mermaid
flowchart LR
    DEV(["👩‍💻 개발자 push"]) --> GH["GitHub"]
    GH --> GA
    subgraph GA["GitHub Actions 서버"]
        direction TB
        S1["1. 코드 내려받기"] --> S2["2. Python 설치"] --> S3["3. 라이브러리 설치"] --> S4["4. pytest 실행"]
    end
    S4 --> R{"5. 결과"}
    R -- "성공" --> OK(["✅ 통과"])
    R -- "실패" --> NG(["❌ 실패 → 알림"])
    classDef dev fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef gh fill:#f5f5f5,stroke:#616161,color:#212121
    classDef step fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ok fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef ng fill:#ffebee,stroke:#c62828,color:#b71c1c
    classDef r fill:#fff3e0,stroke:#ef6c00,color:#e65100
    class DEV dev
    class GH gh
    class S1,S2,S3,S4 step
    class OK ok
    class NG ng
    class R r
```

| CI가 없을 때 | CI가 있을 때 |
|---|---|
| "제 컴퓨터에선 되는데요?" | 깨끗한 서버에서 매번 똑같이 검증 |
| 테스트 실행을 잊어버림 | push하면 무조건 실행 |
| 버그가 main에 섞여 들어감 | 실패한 PR은 표시되고 합치기 전에 발견 |

### 💡 5-2. YAML 기초

GitHub Actions 설정은 **YAML** 형식으로 씁니다. **들여쓰기(공백 2칸)로 구조를 표현**합니다.

```yaml
name: 홍길동              # 키: 값
skills:                  # 리스트
  - python
  - git
address:                 # 중첩 구조 (들여쓰기)
  city: 서울
  zip: "04524"           # 숫자처럼 보여도 문자열로 쓰려면 따옴표
```

> ⚠️ YAML은 **탭(Tab) 대신 공백**을 써야 합니다. 들여쓰기가 한 칸만 틀려도 오류가 납니다.

### 🔧 5-3. 첫 번째 워크플로우

`ai_basic/.github/workflows/ci.yml` (폴더 이름과 위치가 정확해야 합니다)

```yaml
name: CI

# 언제 실행할까?
on:
  push:
    branches: [main]
  pull_request:

# 무엇을 실행할까?
jobs:
  test:
    runs-on: ubuntu-latest        # GitHub가 제공하는 리눅스 서버
    env:
      MOCK_MODE: "1"              # CI에서는 실제 API를 호출하지 않음

    steps:
      - name: 코드 내려받기
        uses: actions/checkout@v4

      - name: Python 설치
        uses: actions/setup-python@v5
        with:
          python-version: "3.12"

      - name: 라이브러리 설치
        run: pip install -r requirements.txt

      - name: 테스트 실행
        run: pytest day3 -v
```

| 키 | 의미 |
|---|---|
| `on` | 실행 조건 (트리거). 여기서는 main에 push할 때 + PR을 만들거나 갱신할 때 |
| `jobs` | 실행할 작업 묶음 |
| `runs-on` | 작업을 실행할 서버 종류 |
| `steps` | 차례로 실행할 단계 |
| `uses` | 다른 사람이 만들어 둔 Action을 가져다 씀 |
| `run` | 터미널 명령을 직접 실행 |

### 🔧 5-4. 실행 확인

```powershell
git add .github/workflows/ci.yml
git commit -m "CI: push와 PR 때 pytest 자동 실행"
git push
```

GitHub 저장소의 **Actions** 탭에서 실행 과정을 실시간으로 볼 수 있습니다.

**실패도 경험해 보기**: 3교시처럼 `cost.py`에 일부러 버그를 넣고 push해 보세요. Actions 탭에 ❌가 표시되고, 로그에서 어떤 테스트가 실패했는지 확인할 수 있습니다. (확인 후 원래대로 되돌리세요.)

### 💡 5-5. Secrets: CI에서 API 키 쓰기

실제 AI 리뷰를 CI에서 돌리려면 API 키가 필요합니다. 키는 **절대 YAML 파일에 쓰지 않고** GitHub **Secrets**에 저장합니다.

1. 저장소 → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**
2. 이름: `ANTHROPIC_API_KEY`, 값: 발급받은 키

워크플로우에서는 `${{ secrets.이름 }}`으로 꺼내 씁니다. 로그에는 `***`로 가려져 표시됩니다.

### 💡 5-6. 배포 게이트 맛보기: AI 리뷰를 품질 관문으로

**배포 게이트(Deployment Gate)**: 정해진 품질 기준을 통과해야만 다음 단계(합치기, 배포)로 넘어가게 하는 **관문**

2교시의 `reviewer.py`는 high 이슈가 있으면 **종료 코드 1**을 돌려줍니다. CI는 종료 코드가 0이 아니면 그 단계를 **실패**로 처리합니다. 이 둘을 연결하면 AI 리뷰가 품질 관문이 됩니다.

`.github/workflows/ci.yml`의 `jobs:` 아래에 작업을 하나 추가합니다.

```yaml
  ai-review:
    runs-on: ubuntu-latest
    needs: test                   # test 작업이 성공해야 실행
    if: github.event_name == 'pull_request'
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt

      - name: AI 코드 리뷰 (high 이슈가 있으면 실패)
        working-directory: day3
        env:
          MOCK_MODE: "0"
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
        run: python reviewer.py sample_code.py --provider claude --out review_report.json

      - name: 리뷰 리포트 보관
        if: always()              # 앞 단계가 실패해도 리포트는 저장
        uses: actions/upload-artifact@v4
        with:
          name: ai-review-report
          path: day3/review_report.json
```

```mermaid
flowchart LR
    PR(["PR 생성"]) --> T{"test<br/>단위·E2E 테스트"}
    T -- "✅ 통과" --> AI{"ai-review<br/>AI 코드 리뷰"}
    T -- "❌ 실패" --> FIX1["합치기 전에 수정"]
    AI -- "✅ high 이슈 없음" --> M(["합치기 가능"])
    AI -- "❌ high 이슈" --> FIX2["수정 필요"]
    FIX1 -.-> PR
    FIX2 -.-> PR
    classDef pr fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef gate fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef ok fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef ng fill:#ffebee,stroke:#c62828,color:#b71c1c
    class PR pr
    class T,AI gate
    class M ok
    class FIX1,FIX2 ng
```

> 💡 GitHub 저장소의 **Branch protection rules**에서 이 검사들을 "필수(Required)"로 지정하면, 통과하지 못한 PR은 main에 합칠 수 없습니다. 테스트 통과율, 커버리지, 보안 검사 등 여러 기준을 조합해 배포 게이트를 설계하는 것은 본 과정 6-6에서 다룹니다.

> ⚠️ 실습용 `sample_code.py`에는 일부러 넣은 문제가 있으므로 이 단계는 **실패하는 것이 정상**입니다. 게이트가 제대로 막는지 확인한 뒤, 코드를 고쳐 통과시켜 보세요.

### ✅ 확인 퀴즈
38. CI의 뜻과 장점을 한 문장으로 설명하세요.
39. CI에서 API 키를 안전하게 사용하는 방법은?
40. 배포 게이트란 무엇인가요?

---

## 6교시. 종합 미니 프로젝트: GPT vs Claude 비교 챗봇

### 🎯 학습 목표
- 3일 동안 배운 내용(API 호출, 멀티턴, Mock, 테스트, Git, CI)을 하나의 프로그램으로 통합할 수 있다.
- AI 도구를 활용해 기능을 추가하고, 그 결과를 테스트로 검증할 수 있다.

### 📋 프로젝트 요구사항

| # | 요구사항 | 관련 학습 |
|---|---|---|
| 1 | 질문을 입력하면 GPT와 Claude의 답변을 **나란히** 보여 준다 | Day 2 4·5교시 |
| 2 | 각 모델과의 **대화 기록을 따로** 유지한다 (멀티턴) | Day 2 4·5교시 |
| 3 | `/reset`, `/history`, `/save`, `quit` 명령을 지원한다 | — |
| 4 | API 오류가 나도 프로그램이 멈추지 않는다 | Day 2 오류 처리 |
| 5 | MOCK 모드로 API 키 없이 실행할 수 있다 | Day 3 2교시 |
| 6 | 핵심 로직에 pytest 테스트가 있다 | Day 3 3교시 |
| 7 | GitHub에 올리고 CI가 통과한다 | Day 3 4·5교시 |

### 🔧 6-1. 기본 코드

`day3/chat_compare.py`

```python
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
```

**설계 포인트**

| 설계 | 이유 |
|---|---|
| 대화 로직(`DualChat`)과 화면 입출력(`main`)을 분리 | `input()`이 없는 `DualChat`은 **테스트하기 쉬움** |
| `llm_client.chat()`만 사용 | 모델 호출 방식이 바뀌어도 이 파일은 그대로 |
| 실패 시 `history.pop()` | 실패한 질문이 기록에 남아 대화가 꼬이는 것을 방지 |

> 💡 이 챗봇은 두 모델에 같은 형식으로 기록을 보내기 위해 답변 **텍스트만** 저장합니다. Claude만 쓰는 프로그램이라면 Day 2 5-5처럼 `response.content`를 그대로 저장하는 편이 좋습니다.

### 🔧 6-2. 테스트

`day3/tests/test_chat_compare.py`

```python
import json

import pytest

import llm_client
from chat_compare import DualChat


@pytest.fixture
def mock_mode(monkeypatch):
    """이 fixture를 쓰는 테스트는 실제 API 대신 MOCK 응답을 사용한다."""
    monkeypatch.setenv("MOCK_MODE", "1")


def test_send_returns_both_answers(mock_mode):
    chat = DualChat()
    results = chat.send("안녕?")
    assert set(results) == {"claude", "gpt"}
    assert "[MOCK claude]" in results["claude"]["answer"]
    assert "[MOCK gpt]" in results["gpt"]["answer"]


def test_history_grows_each_turn(mock_mode):
    chat = DualChat()
    chat.send("첫 질문")
    chat.send("두 번째 질문")
    assert chat.turns() == 2
    assert len(chat.histories["claude"]) == 4   # user, assistant, user, assistant
    assert chat.histories["gpt"][-2] == {"role": "user", "content": "두 번째 질문"}


def test_reset_clears_history(mock_mode):
    chat = DualChat()
    chat.send("질문")
    chat.reset()
    assert chat.turns() == 0


def test_empty_message_is_rejected(mock_mode):
    with pytest.raises(ValueError):
        DualChat().send("   ")


def test_failed_call_rolls_back_history(monkeypatch):
    def broken_chat(provider, messages, system=""):
        raise ConnectionError("네트워크 오류")

    monkeypatch.setattr(llm_client, "chat", broken_chat)
    chat = DualChat()
    with pytest.raises(ConnectionError):
        chat.send("질문")
    assert chat.histories["claude"] == []   # 실패한 질문이 기록에 남지 않아야 함


def test_save_writes_json(mock_mode, tmp_path):
    chat = DualChat()
    chat.send("저장 테스트")
    out = tmp_path / "history.json"
    chat.save(str(out))
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved["claude"][0]["content"] == "저장 테스트"
```

> 💡 `@pytest.fixture`는 여러 테스트가 **공통으로 쓰는 준비 작업**입니다. 테스트 함수의 인자로 `mock_mode`를 쓰면 그 테스트가 실행되기 전에 자동으로 MOCK 모드가 켜집니다.

### 🔧 6-3. 실행

```powershell
# 1) 테스트 전체 통과 확인
pytest day3 -v

# 2) MOCK 모드로 실행
cd day3
$env:MOCK_MODE="1"
python chat_compare.py

# 3) 실제 API로 실행
$env:MOCK_MODE="0"
python chat_compare.py
```

```
GPT vs Claude 비교 챗봇 — 실제 API 모드  (명령어: /reset /history /save quit)

나: 파이썬 리스트와 튜플의 차이는?

■ claude (4.21초)
리스트는 만든 뒤에도 내용을 바꿀 수 있고, 튜플은 바꿀 수 없습니다. ...

■ gpt (3.87초)
가장 큰 차이는 변경 가능성입니다. 리스트는 [ ]로 만들고 ...

나: 그럼 언제 튜플을 써?        ← 앞 대화를 기억하는지 확인
```

### 🚀 6-4. 확장 미션 (AI와 함께 구현하기)

아래 기능 중 하나 이상을 골라 **AI 코딩 도구의 도움을 받아** 구현하세요. 단, 1교시의 검증 6원칙을 지켜야 합니다.

| 난이도 | 미션 |
|---|---|
| ⭐ | `/models` 명령: 현재 사용 중인 모델 이름 출력 |
| ⭐ | `/only claude`, `/only gpt`: 한 모델에만 질문하기 |
| ⭐⭐ | 각 답변의 토큰 사용량과 예상 비용 표시 (`cost.py` 재사용) |
| ⭐⭐ | `/judge`: 마지막 두 답변을 Claude에게 보여 주고 어느 쪽이 나은지 평가받기 (**LLM-as-a-Judge**) |
| ⭐⭐⭐ | Claude 답변을 스트리밍으로 실시간 출력 |

**AI에게 요청하는 프롬프트 예시**

```
너는 파이썬 개발 멘토야.
아래 chat_compare.py에 '/only <provider>' 명령을 추가하고 싶어.
- '/only claude' 이후에는 Claude에게만 질문이 가고, '/only all' 이면 다시 둘 다로 돌아가.
- DualChat 클래스에 메서드를 추가하는 방식으로 해 줘. (main은 명령 파싱만)
- 이 기능을 검증하는 pytest 테스트도 tests/test_chat_compare.py에 추가할 코드로 줘.
- 테스트는 mock_mode fixture를 사용해.

<code>
(chat_compare.py 내용 붙여넣기)
</code>
```

**완료 기준 (체크리스트)**

- [ ] AI가 만든 코드를 한 줄씩 읽고 설명할 수 있다
- [ ] 새 기능에 대한 테스트가 있고 `pytest day3`가 모두 통과한다
- [ ] 브랜치를 만들어 커밋하고, PR을 올렸다
- [ ] PR에서 CI가 ✅ 통과했다
- [ ] `.env`가 GitHub에 올라가지 않았다

### 📝 6-5. 3일 과정 회고

| 질문 | 나의 답 |
|---|---|
| 가장 새롭게 알게 된 개념은? | |
| GPT와 Claude를 써 보니 어떤 차이를 느꼈나? | |
| AI가 틀린 답을 한 경험이 있었나? 어떻게 알아챘나? | |
| 본 과정에서 가장 기대되는 내용은? | |

### 📝 Day 3 정리

| 교시 | 핵심 한 줄 |
|---|---|
| 1 | AI Native = AI와 협업을 전제로 한 개발. 핵심은 **검증** |
| 2 | 어댑터(`llm_client`)로 모델 호출을 통일, 구조화 출력으로 리뷰 결과를 받음 |
| 3 | 테스트 피라미드(단위 → 통합 → E2E), LLM은 Mock으로 바꿔 테스트 |
| 4 | Git = 코드의 타임머신. 브랜치 → 커밋 → PR |
| 5 | CI = push·PR마다 자동 테스트. Secrets로 키 관리, 종료 코드로 배포 게이트 |
| 6 | 배운 모든 것을 하나로: 비교 챗봇 + 테스트 + CI |

---

[← Day 2 — GPT와 LLM 이해, API로 사용하기](AI_Basic_Day2.md) · [📚 목차](AI_Basic.md) · [부록 →](AI_Basic_Appendix.md)
