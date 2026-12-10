# 과제 2: 펑션 콜링으로 ReAct 에이전트 루프 직접 구현하기

> 핵심 개념: 펑션 콜링, ReAct · 난이도: ★★☆
> 소요 시간: **60분 이내**
> 실습 환경: Python 3.10+, Google Colab 또는 Jupyter, LLM은 `gemini-2.5-flash`(무료 티어)

[과제 1](과제1_RAG_챗봇.md) · **과제 2** · [과제 3](과제3_LangGraph_라우팅.md)

## 목차

- [공통 실습 환경 준비](#공통-실습-환경-준비)
- [문제](#문제)
- [문제 설명](#문제-설명)
- [문제풀이](#문제풀이)
- [최종결과 예시](#최종결과-예시)
- [제출 방법 및 평가 기준](#제출-방법-및-평가-기준)

---

## 공통 실습 환경 준비

```bash
pip install -qU langchain langchain-core langchain-community langchain-google-genai \
    langchain-huggingface langchain-text-splitters langgraph faiss-cpu sentence-transformers
```

```python
import os

# Colab을 사용할 경우: 왼쪽 열쇠 아이콘(보안 비밀)에 GOOGLE_API_KEY를 등록한 뒤 불러온다
# from google.colab import userdata
# os.environ["GOOGLE_API_KEY"] = userdata.get("GOOGLE_API_KEY")

os.environ.setdefault("GOOGLE_API_KEY", "여기에_발급받은_키_입력")

from langchain_google_genai import ChatGoogleGenerativeAI

# 모든 과제에서 공통으로 사용할 LLM (temperature=0 → 답변을 최대한 일정하게)
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)


def to_text(message) -> str:
    """AIMessage의 content가 문자열이든 블록 리스트이든 문자열로 변환한다."""
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(block.get("text", "") for block in content if isinstance(block, dict))
```

---

## 문제

LangChain의 에이전트 생성 함수를 쓰지 말고, `bind_tools()` 기반 **펑션 콜링**만으로 **ReAct(Reason + Act) 루프**를 직접 구현하시오.
에이전트는 아래 3개의 도구를 사용해 "강좌 수강료를 외화로 환산"하는 다단계 질문에 답해야 하며, 각 단계의 **Action(도구 호출)과 Observation(도구 결과)**을 출력해야 한다.

## 문제 설명

**학습 목표**

- 펑션 콜링의 동작 방식(LLM은 도구를 실행하지 않고 "호출 요청"만 생성한다)을 이해한다.
- `AIMessage.tool_calls` → 도구 실행 → `ToolMessage` 반환으로 이어지는 흐름을 직접 구현한다.
- 도구 결과를 보고 다음 행동을 결정하는 ReAct 루프와, 무한 반복을 막는 최대 단계 제한을 구현한다.

**요구사항**

1. `@tool` 데코레이터로 다음 3개 도구를 만든다. 도구 설명(docstring)은 LLM이 도구를 고르는 기준이므로 구체적으로 작성한다.

   | 도구 | 입력 | 출력 |
   |---|---|---|
   | `search_course` | 강좌 키워드 | 강좌명, 수강료(원), 기간 |
   | `get_exchange_rate` | 통화 코드 (`USD`, `JPY`, `EUR`) | 1단위당 원화 환율 |
   | `calculate` | 사칙연산 수식 문자열 | 계산 결과 |

2. `run_agent(question, max_steps=6)` 함수를 작성한다.
   - LLM이 `tool_calls`를 반환하면 해당 도구를 실행하고 결과를 `ToolMessage`로 대화에 추가한다.
   - `tool_calls`가 없으면 최종 답변으로 보고 반환한다.
   - `max_steps`를 넘으면 중단한다.
3. 각 단계마다 `[Step n] Action: 도구명(인자) → Observation: 결과`를 출력한다.
4. `calculate`는 `eval`의 위험을 줄이기 위해 숫자와 연산자만 허용한다.
5. 존재하지 않는 통화(예: `GBP`)를 물으면 도구가 오류 메시지를 돌려주고, 에이전트가 이를 사용자에게 설명해야 한다.

**권장 시간 배분 (60분)**

| 단계 | 내용 | 시간 |
|---|---|:---:|
| 1 | 도구 3개 작성 및 단독 테스트 | 15분 |
| 2 | `bind_tools()`로 1회 호출해 `tool_calls` 구조 확인 | 10분 |
| 3 | ReAct 루프 `run_agent()` 구현 | 25분 |
| 4 | 테스트 질문 실행 및 결과 정리 | 10분 |

## 문제풀이

```python
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

# ------------------------------------------------------------
# 1) 도구 정의: docstring이 곧 LLM에게 전달되는 "도구 설명서"다
# ------------------------------------------------------------
COURSES = {
    "파이썬 기초": {"price": 450000, "period": "4주"},
    "AI 에이전트 실무": {"price": 890000, "period": "6주"},
    "도커와 쿠버네티스": {"price": 620000, "period": "5주"},
}
EXCHANGE_RATES = {"USD": 1380.5, "JPY": 9.21, "EUR": 1495.3}  # 실습용 가상 환율


@tool
def search_course(keyword: str) -> str:
    """학원 강좌를 키워드로 검색해 강좌명, 수강료(원), 기간을 반환한다. 예: '파이썬', '에이전트'"""
    found = [
        f"{name}: 수강료 {info['price']}원, 기간 {info['period']}"
        for name, info in COURSES.items()
        if keyword.replace(" ", "") in name.replace(" ", "")
    ]
    return "\n".join(found) if found else f"'{keyword}'에 해당하는 강좌가 없습니다."


@tool
def get_exchange_rate(currency: str) -> str:
    """통화 코드(USD, JPY, EUR)를 받아 해당 통화 1단위가 몇 원인지 반환한다."""
    code = currency.strip().upper()
    if code not in EXCHANGE_RATES:
        return f"오류: {code}는 지원하지 않는 통화입니다. 지원 통화: {', '.join(EXCHANGE_RATES)}"
    return f"1 {code} = {EXCHANGE_RATES[code]}원"


@tool
def calculate(expression: str) -> str:
    """사칙연산 수식 문자열을 계산해 소수 둘째 자리까지 반환한다. 예: '450000 / 1380.5'"""
    allowed = set("0123456789+-*/(). ")
    if not set(expression) <= allowed:          # 숫자·연산자 이외의 문자는 거부
        return "오류: 숫자와 + - * / ( ) . 만 사용할 수 있습니다."
    try:
        result = eval(expression, {"__builtins__": {}}, {})   # 내장 함수 접근 차단
        return str(round(result, 2))
    except Exception as e:
        return f"오류: 계산할 수 없는 수식입니다 ({e})"


tools = [search_course, get_exchange_rate, calculate]
tool_map = {t.name: t for t in tools}           # 이름으로 도구를 찾기 위한 딕셔너리

# ------------------------------------------------------------
# 2) 펑션 콜링: LLM에 도구 스키마를 연결한다
# ------------------------------------------------------------
llm_with_tools = llm.bind_tools(tools)

# (확인용) 1회 호출 시 LLM이 무엇을 돌려주는지 직접 본다
probe = llm_with_tools.invoke("파이썬 강좌 수강료 알려줘")
print(probe.tool_calls)
# 예: [{'name': 'search_course', 'args': {'keyword': '파이썬'}, 'id': '...', 'type': 'tool_call'}]

# ------------------------------------------------------------
# 3) ReAct 루프: 생각(LLM 판단) → 행동(도구 호출) → 관찰(결과) 반복
# ------------------------------------------------------------
SYSTEM_PROMPT = (
    "너는 학원 수강 상담 에이전트다. 필요한 정보는 반드시 도구로 조회하고, "
    "숫자 계산은 직접 하지 말고 calculate 도구를 사용하라. "
    "최종 답변은 한국어로, 계산 과정을 한 줄로 요약해 포함하라."
)


def run_agent(question: str, max_steps: int = 6, verbose: bool = True) -> str:
    messages = [SystemMessage(SYSTEM_PROMPT), HumanMessage(question)]

    for step in range(1, max_steps + 1):
        ai_msg = llm_with_tools.invoke(messages)     # Reason: 다음 행동을 LLM이 결정
        messages.append(ai_msg)

        if not ai_msg.tool_calls:                    # 도구 요청이 없으면 최종 답변
            return to_text(ai_msg)

        for call in ai_msg.tool_calls:               # Act: 요청된 도구를 실제로 실행
            tool_fn = tool_map.get(call["name"])
            observation = tool_fn.invoke(call["args"]) if tool_fn else f"오류: {call['name']} 도구 없음"
            if verbose:
                print(f"[Step {step}] Action: {call['name']}({call['args']})")
                print(f"          Observation: {observation}")
            # Observe: 결과를 tool_call_id와 함께 대화에 추가해야 LLM이 짝을 맞출 수 있다
            messages.append(ToolMessage(content=str(observation), tool_call_id=call["id"]))

    return f"최대 단계({max_steps})를 초과해 답변을 완료하지 못했습니다."


# ------------------------------------------------------------
# 4) 테스트
# ------------------------------------------------------------
tests = [
    "파이썬 기초 강좌 수강료를 달러로 환산하면 얼마야?",
    "AI 에이전트 실무와 도커와 쿠버네티스를 둘 다 들으면 총 몇 엔이야?",
    "파이썬 기초 수강료를 파운드(GBP)로 알려줘",
]
for q in tests:
    print("=" * 70)
    print(f"질문: {q}")
    print(f"최종 답변: {run_agent(q)}")
```

**풀이 해설**

- **LLM은 도구를 실행하지 않습니다.** `bind_tools()`는 도구의 이름·설명·인자 스키마를 LLM에 전달할 뿐이고, LLM은 "이 도구를 이 인자로 불러 달라"는 `tool_calls`만 돌려줍니다. 실제 실행은 우리 코드(`tool_fn.invoke`)가 합니다.
- **`tool_call_id`가 중요합니다.** 한 번에 여러 도구를 요청하는 병렬 호출이 있을 수 있으므로, 각 `ToolMessage`가 어떤 요청의 결과인지 id로 연결해야 합니다.
- **ReAct의 Thought는 어디에?** 고전적인 ReAct는 `Thought:` 텍스트를 출력하게 했지만, 펑션 콜링 방식에서는 "어떤 도구를 부를지"가 곧 추론 결과입니다. 루프 구조(판단 → 행동 → 관찰 → 재판단)는 동일합니다.
- **`max_steps`**는 LLM이 같은 도구를 반복 호출하는 상황에 대비한 안전장치입니다.
- 과제 3에서 재사용할 수 있도록 `verbose` 옵션을 두었습니다.

## 최종결과 예시

> 도구 호출 순서와 단계 수는 실행할 때마다 달라질 수 있습니다. (예: 두 도구를 한 단계에서 병렬 호출)

```text
[{'name': 'search_course', 'args': {'keyword': '파이썬'}, 'id': 'a1f3...', 'type': 'tool_call'}]
======================================================================
질문: 파이썬 기초 강좌 수강료를 달러로 환산하면 얼마야?
[Step 1] Action: search_course({'keyword': '파이썬 기초'})
          Observation: 파이썬 기초: 수강료 450000원, 기간 4주
[Step 1] Action: get_exchange_rate({'currency': 'USD'})
          Observation: 1 USD = 1380.5원
[Step 2] Action: calculate({'expression': '450000 / 1380.5'})
          Observation: 325.97
최종 답변: 파이썬 기초 강좌의 수강료는 450,000원이며, 달러로 환산하면 약 325.97달러입니다. (450,000 ÷ 1,380.5 = 325.97)
======================================================================
질문: AI 에이전트 실무와 도커와 쿠버네티스를 둘 다 들으면 총 몇 엔이야?
[Step 1] Action: search_course({'keyword': 'AI 에이전트'})
          Observation: AI 에이전트 실무: 수강료 890000원, 기간 6주
[Step 1] Action: search_course({'keyword': '도커'})
          Observation: 도커와 쿠버네티스: 수강료 620000원, 기간 5주
[Step 1] Action: get_exchange_rate({'currency': 'JPY'})
          Observation: 1 JPY = 9.21원
[Step 2] Action: calculate({'expression': '(890000 + 620000) / 9.21'})
          Observation: 163952.23
최종 답변: 두 강좌의 수강료 합계는 1,510,000원이며, 엔화로는 약 163,952.23엔입니다. ((890,000 + 620,000) ÷ 9.21)
======================================================================
질문: 파이썬 기초 수강료를 파운드(GBP)로 알려줘
[Step 1] Action: search_course({'keyword': '파이썬 기초'})
          Observation: 파이썬 기초: 수강료 450000원, 기간 4주
[Step 1] Action: get_exchange_rate({'currency': 'GBP'})
          Observation: 오류: GBP는 지원하지 않는 통화입니다. 지원 통화: USD, JPY, EUR
최종 답변: 파이썬 기초 강좌의 수강료는 450,000원입니다. 다만 파운드(GBP) 환율은 지원하지 않아 환산할 수 없습니다. 달러(USD), 엔(JPY), 유로(EUR) 중 하나로 환산해 드릴까요?
```

---

## 제출 방법 및 평가 기준

**제출물**

1. 실행 결과가 모두 남아 있는 노트북 파일(`.ipynb`) 1개 — 파일명: `과제2_이름.ipynb`
2. 노트북 마지막 셀(마크다운)에 **느낀 점·문제 해결 과정** 3~5줄

**평가 기준 (100점)**

| 항목 | 배점 | 확인 내용 |
|---|:---:|---|
| 기능 구현 | 50 | 요구사항을 모두 구현했고 오류 없이 실행되는가 |
| 결과 검증 | 20 | 테스트 질문을 실행했고, 결과가 기대와 맞는지 스스로 확인했는가 |
| 코드 품질 | 15 | 함수 분리, 한글 주석, 변수명이 명확한가 |
| 정리·고찰 | 15 | 각 Step의 Action·Observation이 왜 그 순서로 나왔는지 해석했는가 |

**자주 발생하는 오류**

| 증상 | 원인 | 해결 |
|---|---|---|
| `429 Resource exhausted` | 무료 티어 호출 한도 초과 | 1~2분 후 재실행, 테스트 질문 수를 줄이기 |
| `ToolMessage` 관련 오류 | `tool_call_id` 누락 | `call["id"]`를 반드시 전달 |
| 같은 도구를 계속 호출 | 종료 조건 없음 | `max_steps`로 반복 횟수 제한 |
