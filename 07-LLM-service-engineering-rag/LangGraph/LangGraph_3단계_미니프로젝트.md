# LangGraph 단계별 미니프로젝트 3선 (Google Colab 실습용)

> **대상**: LLM API 호출, 프롬프트 작성, LangChain 기초(ChatModel·Prompt·Tool) 정도는 다룰 수 있는 입문 개발자
> **목표**: LangGraph의 핵심 기능을 **기초 → 중급 → 심화** 3단계 미니프로젝트로 직접 구현해 보기
> **환경**: Google Colab (Python 3.10+), `langgraph 1.x`, `langchain 1.x`, OpenAI API

---

<a id="toc"></a>

## 목차

0. [학습 로드맵과 사전 준비](#sec0)
1. [1단계(기초) — 팁 데이터 분석 Q&A 라우터](#sec1)
2. [2단계(중급) — 온라인 서점 주문 도우미 에이전트](#sec2)
3. [3단계(심화) — 웹 문서 기반 리서치 리포트 생성기 + Gradio UI](#sec3)
4. [부록 — 자주 만나는 오류와 개념 요약](#appendix)

---

<a id="sec0"></a>

## 0. 학습 로드맵과 사전 준비

### 0-1. 단계별 학습 로드맵

| 단계 | 미니프로젝트 | 익히는 LangGraph 기능 | 사용 데이터 |
|---|---|---|---|
| **1단계 기초** | 팁 데이터 분석 Q&A 라우터 | `StateGraph`, `TypedDict` 상태, 노드·엣지, **조건부 엣지(라우팅)**, 리듀서(`operator.add`), 구조화 출력, `invoke`/`stream`, 그래프 시각화 | 🌐 웹 CSV: [seaborn tips.csv](https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv) |
| **2단계 중급** | 온라인 서점 주문 도우미 에이전트 | `MessagesState`, **도구 호출(Tool Calling)**, `ToolNode`·`tools_condition`, **ReAct 루프(순환 그래프)**, **체크포인터 메모리(`thread_id`)**, **Human-in-the-Loop(`interrupt`/`Command`)**, 상태 조회 | 📄 가상 CSV: `books.csv` (웹에 적당한 데이터가 없어 직접 생성) |
| **3단계 심화** | 웹 문서 기반 리서치 리포트 생성기 | **`Send` 병렬 처리(Map-Reduce)**, **서브그래프**, **자기 검토(Reflection) 루프**, RAG(벡터 검색), 노드 단위 스트리밍, **Gradio UI** | 🌐 웹 문서: 한국어 위키백과 4개 문서 (실패 시 가상 CSV로 대체) |

각 단계는 **이전 단계 개념을 전제로** 새로운 기능을 하나씩 더하는 구조입니다.

```
1단계: 직선 + 분기          START → 분류 → (분석 | 일반) → END
2단계: 순환 + 멈춤          START → agent ⇄ tools → END   (+ 메모리, 사람 승인)
3단계: 병렬 + 중첩 + 반복   START → planner → [researcher × N] → writer ⇄ reviewer → END
```

### 0-2. OpenAI API 키 등록 (최초 1회)

1. Colab 왼쪽 사이드바의 **🔑 (보안 비밀, Secrets)** 아이콘 클릭
2. **새 보안 비밀 추가** → 이름: `OPENAI_API_KEY`, 값: `sk-...` 입력
3. **노트북 액세스** 토글을 켭니다.

> 💡 다른 모델 공급자(Anthropic, Google 등)를 쓰려면 아래 공통 셀의 `MODEL_NAME`만 `"anthropic:claude-..."`처럼 바꾸고 해당 패키지(`langchain-anthropic` 등)를 설치하면 됩니다. `init_chat_model`이 공급자별 차이를 감춰 줍니다.

### 0-3. 공통 준비 셀 (각 프로젝트 노트북 맨 위에서 실행)

> 프로젝트마다 **새 노트북**을 만들어 진행하는 것을 권장합니다. 각 노트북 맨 위에서 아래 두 셀을 먼저 실행하세요.

```python
# [셀 0-1] 패키지 설치 — Colab에서는 앞에 !를 붙이면 셸 명령이 실행됩니다.
!pip install -qU "langgraph>=1.0" "langchain>=1.0" langchain-openai langchain-community \
    langchain-text-splitters beautifulsoup4 gradio pandas
```

```python
# [셀 0-2] API 키 설정 + 공통 LLM 객체 생성
import os
from google.colab import userdata          # Colab 보안 비밀(Secrets) 읽기 모듈

os.environ["OPENAI_API_KEY"] = userdata.get("OPENAI_API_KEY")

from langchain.chat_models import init_chat_model

MODEL_NAME = "openai:gpt-4o-mini"          # 저렴하고 빠른 실습용 모델. 필요시 변경
llm = init_chat_model(MODEL_NAME, temperature=0)   # temperature=0 → 답변을 최대한 일관되게

print(llm.invoke("한 문장으로 자기소개 해줘").content)   # 연결 확인용
```

---

<a id="sec1"></a>

## 1단계(기초) — 팁 데이터 분석 Q&A 라우터

### 1-0. 프로젝트 개요

식당 손님의 **결제 금액·팁·요일·시간대** 데이터를 웹에서 바로 불러와, 사용자의 자연어 질문을 받아 처리하는 그래프를 만듭니다.

- "요일별 평균 팁은?"처럼 **계산이 필요한 질문** → pandas로 정확히 계산한 뒤 LLM이 해석
- "이 데이터는 어떤 데이터야?"처럼 **일반 질문** → LLM이 바로 답변

```
          ┌─────────────┐
 START ──▶│  classify   │  질문 분류 (구조화 출력)
          └──────┬──────┘
        analysis │ general        ← 조건부 엣지
        ┌────────┴────────┐
        ▼                 ▼
  ┌──────────┐      ┌──────────┐
  │ analyze  │      │ general  │
  └────┬─────┘      └────┬─────┘
       ▼                 │
  ┌──────────┐           │
  │ explain  │           │
  └────┬─────┘           │
       └───────▶ END ◀───┘
```

**이 단계에서 배우는 것**

| 개념 | 한 줄 설명 |
|---|---|
| State | 그래프 전체가 공유하는 "작업 메모장"(dict). `TypedDict`로 키를 정의 |
| Node | State를 받아 **바뀐 부분만** dict로 돌려주는 파이썬 함수 |
| Edge | 노드 실행 순서. `add_edge(A, B)` |
| Conditional Edge | 함수의 반환값에 따라 다음 노드를 고르는 분기 |
| Reducer | 같은 키에 값이 들어올 때 **덮어쓰기 대신 합치는** 규칙 (`operator.add`) |

### 1-1. 워밍업: LLM 없이 그래프 감 잡기

LLM을 붙이기 전에, 순수 파이썬 함수만으로 State·Node·Edge·Reducer의 동작을 확인합니다.

```python
# [셀 1-1] 워밍업 — LLM 없이 LangGraph 기본 구조 이해하기
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# ① State 정의: 그래프가 주고받을 데이터의 "모양"
class WarmupState(TypedDict):
    text: str                                   # 리듀서 없음 → 노드가 반환하면 '덮어쓰기'
    logs: Annotated[list[str], operator.add]    # 리듀서 operator.add → 리스트를 '이어 붙이기'

# ② Node 정의: State를 받아 '변경할 키만' 반환
def to_upper(state: WarmupState) -> dict:
    return {"text": state["text"].upper(), "logs": ["to_upper 실행"]}

def add_exclaim(state: WarmupState) -> dict:
    return {"text": state["text"] + "!!!", "logs": ["add_exclaim 실행"]}

# ③ 그래프 조립: 노드 등록 → 엣지 연결 → compile
builder = StateGraph(WarmupState)
builder.add_node("to_upper", to_upper)
builder.add_node("add_exclaim", add_exclaim)
builder.add_edge(START, "to_upper")          # 시작점 → to_upper
builder.add_edge("to_upper", "add_exclaim")  # to_upper → add_exclaim
builder.add_edge("add_exclaim", END)         # add_exclaim → 종료

warmup_graph = builder.compile()             # compile() 후에야 실행 가능

result = warmup_graph.invoke({"text": "hello langgraph", "logs": ["시작"]})
print(result)
# {'text': 'HELLO LANGGRAPH!!!', 'logs': ['시작', 'to_upper 실행', 'add_exclaim 실행']}
#   → text는 덮어써졌고, logs는 누적된 것을 확인하세요.
```

### 1-2. 웹 데이터 로드

```python
# [셀 1-2] 웹 CSV 링크에서 데이터 바로 읽기
import pandas as pd

TIPS_URL = "https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv"
df = pd.read_csv(TIPS_URL)      # URL을 넣으면 다운로드 없이 바로 DataFrame으로 로드

# 파생 컬럼: 팁 비율(%) = 팁 / 결제금액 × 100
df["tip_pct"] = (df["tip"] / df["total_bill"] * 100).round(2)

print(df.shape)                 # (244, 8)
df.head()
```

| 컬럼 | 의미 | 값 예시 |
|---|---|---|
| total_bill | 결제 금액(달러) | 16.99 |
| tip | 팁(달러) | 1.01 |
| sex | 결제자 성별 | Female / Male |
| smoker | 흡연석 여부 | Yes / No |
| day | 요일 | Thur / Fri / Sat / Sun |
| time | 시간대 | Lunch / Dinner |
| size | 일행 수 | 1~6 |
| tip_pct | 팁 비율(%) — 파생 | 5.94 |

```python
# [셀 1-3] LLM에게 알려줄 데이터 설명문(스키마) 만들기
DATA_SCHEMA = f"""
[데이터셋: 레스토랑 팁 데이터 (총 {len(df)}건)]
- total_bill: 결제 금액(달러)
- tip: 팁(달러)
- sex: 결제자 성별 (Female/Male)
- smoker: 흡연석 여부 (Yes/No)
- day: 요일 (Thur/Fri/Sat/Sun)
- time: 시간대 (Lunch/Dinner)
- size: 일행 수 (1~6)
- tip_pct: 팁 비율(%) = tip / total_bill * 100
"""
print(DATA_SCHEMA)
```

### 1-3. State와 구조화 출력 스키마 정의

```python
# [셀 1-4] State 및 LLM 구조화 출력(Structured Output) 스키마
import operator
from typing import Annotated, Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field

class TipsState(TypedDict, total=False):        # total=False → 모든 키가 '선택'(처음엔 비어 있어도 됨)
    question: str                               # 사용자 질문
    category: str                               # 분류 결과: "analysis" | "general"
    plan: dict                                  # 분석 계획 (그룹 기준·지표·집계함수)
    result_table: str                           # pandas 계산 결과(문자열)
    answer: str                                 # 최종 답변
    trace: Annotated[list[str], operator.add]   # 거쳐 간 노드 기록(누적)

# LLM이 '정해진 형식'으로만 답하게 만드는 Pydantic 모델
class RouteDecision(BaseModel):
    """사용자 질문의 처리 경로를 결정한다."""
    category: Literal["analysis", "general"] = Field(
        description="데이터 집계·계산이 필요하면 analysis, 데이터 설명·개념 질문이면 general"
    )
    reason: str = Field(description="그렇게 분류한 이유(한 문장)")

class AnalysisPlan(BaseModel):
    """질문에 답하기 위한 pandas 집계 계획."""
    group_by: Literal["day", "time", "sex", "smoker", "size", "none"] = Field(
        description="그룹으로 묶을 컬럼. 전체 통계면 none"
    )
    metric: Literal["tip", "total_bill", "tip_pct"] = Field(description="집계할 수치 컬럼")
    agg: Literal["mean", "sum", "count", "max", "min"] = Field(description="집계 함수")
```

> 💡 **왜 LLM에게 pandas 코드를 직접 쓰게 하지 않나요?**
> LLM이 생성한 코드를 `eval()`로 실행하면 보안·오류 위험이 큽니다. 대신 **선택지(Literal)만 고르게** 하고 실제 계산은 우리가 작성한 안전한 코드가 수행합니다. 이것이 실무에서 자주 쓰는 "LLM은 판단, 코드는 실행" 패턴입니다.

### 1-4. 노드 구현

```python
# [셀 1-5] 노드 함수들
from langchain_core.messages import SystemMessage, HumanMessage

# with_structured_output: LLM 응답을 Pydantic 객체로 바로 받기
router_llm = llm.with_structured_output(RouteDecision)
planner_llm = llm.with_structured_output(AnalysisPlan)

def classify_node(state: TipsState) -> dict:
    """① 질문을 analysis / general 로 분류"""
    decision: RouteDecision = router_llm.invoke([
        SystemMessage(f"너는 데이터 분석 질문 분류기다.\n{DATA_SCHEMA}"),
        HumanMessage(state["question"]),
    ])
    return {
        "category": decision.category,
        "trace": [f"classify → {decision.category} ({decision.reason})"],
    }

def analyze_node(state: TipsState) -> dict:
    """② 분석 계획을 세우고 pandas로 실제 계산"""
    plan: AnalysisPlan = planner_llm.invoke([
        SystemMessage(f"질문에 답하기 위한 집계 계획을 세워라.\n{DATA_SCHEMA}"),
        HumanMessage(state["question"]),
    ])

    # ---- 여기부터는 LLM이 아니라 '우리 코드'가 계산 ----
    if plan.group_by == "none":
        value = getattr(df[plan.metric], plan.agg)()          # 예: df["tip"].mean()
        table = f"전체 {plan.metric} {plan.agg}: {value:.2f}"
    else:
        series = df.groupby(plan.group_by)[plan.metric].agg(plan.agg).round(2)
        table = series.sort_values(ascending=False).to_string()

    return {
        "plan": plan.model_dump(),                            # Pydantic → dict
        "result_table": table,
        "trace": [f"analyze → {plan.group_by}/{plan.metric}/{plan.agg}"],
    }

def explain_node(state: TipsState) -> dict:
    """③ 계산 결과를 바탕으로 자연어 해석"""
    response = llm.invoke([
        SystemMessage("너는 친절한 데이터 분석가다. 계산 결과만 근거로 한국어로 3~4문장 답하라. "
                      "숫자는 그대로 인용하고, 결과에 없는 내용은 추측하지 마라."),
        HumanMessage(f"질문: {state['question']}\n분석 계획: {state['plan']}\n"
                     f"계산 결과:\n{state['result_table']}"),
    ])
    return {"answer": response.content, "trace": ["explain → 답변 생성"]}

def general_node(state: TipsState) -> dict:
    """④ 계산이 필요 없는 일반 질문 처리"""
    response = llm.invoke([
        SystemMessage(f"아래 데이터셋에 대한 질문에 한국어로 간결히 답하라.\n{DATA_SCHEMA}"),
        HumanMessage(state["question"]),
    ])
    return {"answer": response.content, "trace": ["general → 답변 생성"]}
```

### 1-5. 라우팅 함수와 그래프 조립

```python
# [셀 1-6] 조건부 엣지용 라우팅 함수 + 그래프 조립
from langgraph.graph import StateGraph, START, END

def route_by_category(state: TipsState) -> Literal["analyze", "general"]:
    """classify 결과(category)를 보고 다음 노드 이름을 반환"""
    return "analyze" if state["category"] == "analysis" else "general"

builder = StateGraph(TipsState)

# 노드 등록 (이름, 함수)
builder.add_node("classify", classify_node)
builder.add_node("analyze", analyze_node)
builder.add_node("explain", explain_node)
builder.add_node("general", general_node)

# 엣지 연결
builder.add_edge(START, "classify")
builder.add_conditional_edges(            # ★ 조건부 엣지
    "classify",                           # 이 노드가 끝나면
    route_by_category,                    # 이 함수를 호출해서
    ["analyze", "general"],               # 반환값에 해당하는 노드로 이동 (시각화용 후보 목록)
)
builder.add_edge("analyze", "explain")
builder.add_edge("explain", END)
builder.add_edge("general", END)

tips_graph = builder.compile()
```

```python
# [셀 1-7] 그래프 시각화 — 그림이 안 나오면 Mermaid 텍스트로 출력
from IPython.display import Image, display

try:
    display(Image(tips_graph.get_graph().draw_mermaid_png()))   # mermaid.ink 웹 API 사용
except Exception as e:
    print("PNG 렌더링 실패 → Mermaid 코드 출력 (https://mermaid.live 에 붙여넣기)\n")
    print(tips_graph.get_graph().draw_mermaid())
```

### 1-6. 실행: `invoke`와 `stream`

```python
# [셀 1-8] invoke — 최종 State 한 번에 받기
def ask(question: str):
    result = tips_graph.invoke({"question": question})
    print(f"❓ 질문: {question}")
    print("🧭 경로:", " | ".join(result["trace"]))
    if result.get("result_table"):
        print(f"📊 계산 결과:\n{result['result_table']}")
    print(f"💬 답변: {result['answer']}\n" + "-" * 60)

ask("요일별 평균 팁 비율은 어떻게 돼?")
ask("흡연석과 비흡연석 중 어디 결제 금액 합계가 더 커?")
ask("이 데이터셋은 어떤 데이터이고 어떤 분석을 해볼 수 있어?")
```

```python
# [셀 1-9] stream — 노드가 끝날 때마다 '그 노드가 바꾼 값'을 실시간으로 받기
for step in tips_graph.stream({"question": "일행 수별 최대 팁은?"}, stream_mode="updates"):
    for node_name, update in step.items():          # step = {노드이름: 반환 dict}
        print(f"✅ [{node_name}] 완료 → 변경된 키: {list(update.keys())}")
```

> 💡 `stream_mode` 옵션
> - `"updates"`: 각 노드가 **반환한 변경분**만 (진행 상황 표시에 적합)
> - `"values"`: 매 단계마다 **전체 State** 스냅샷
> - `"messages"`: LLM 토큰 단위 스트리밍 (채팅 UI에 적합)

### 1-7. 정리 및 실습 과제

**정리**
- 노드는 "State 전체"가 아닌 **변경할 키만** 반환합니다.
- 리듀서가 있는 키(`trace`)는 누적, 없는 키는 덮어쓰기입니다.
- 분기는 `add_conditional_edges(출발노드, 라우팅함수, 후보목록)`으로 만듭니다.

**🧪 실습 과제**
1. `RouteDecision`에 `"chart"` 카테고리를 추가하고, matplotlib으로 막대그래프를 그려 `chart.png`로 저장하는 `chart_node`를 연결해 보세요.
2. 질문이 데이터와 무관할 때(예: "오늘 날씨는?") 정중히 거절하는 `reject_node`를 추가해 3갈래 분기를 만들어 보세요.
3. `AnalysisPlan`에 `filter_time: Literal["Lunch","Dinner","all"]`을 추가해 "저녁 시간대 요일별 평균 팁"처럼 필터가 있는 질문도 처리해 보세요.

---

<a id="sec2"></a>

## 2단계(중급) — 온라인 서점 주문 도우미 에이전트

### 2-0. 프로젝트 개요

가상의 온라인 서점 데이터(`books.csv`)를 바탕으로 **도서 검색 → 상세 조회 → 주문**까지 대화로 처리하는 에이전트입니다.
1단계는 우리가 흐름을 정했다면, 2단계는 **LLM이 스스로 어떤 도구를 몇 번 쓸지 결정**하는 순환(loop) 구조입니다.

```
           ┌────────────────────────────┐
           ▼                            │
 START ─▶ agent ──(도구 호출 있음)──▶ tools ──┘
           │                         (place_order 실행 시 ⏸ interrupt → 사람 승인)
           └──(도구 호출 없음)──▶ END
```

**이 단계에서 배우는 것**

| 개념 | 한 줄 설명 |
|---|---|
| `MessagesState` | 대화 메시지 리스트를 담는 내장 State (`add_messages` 리듀서 포함) |
| `@tool` / `bind_tools` | 파이썬 함수를 LLM이 호출할 수 있는 도구로 등록 |
| `ToolNode` / `tools_condition` | 도구 실행 노드 / "도구 호출이 있으면 tools, 없으면 END" 라우터 |
| 체크포인터 (`InMemorySaver`) | 각 단계의 State를 저장 → `thread_id`별 **대화 기억** |
| `interrupt()` / `Command(resume=)` | 실행을 **일시정지**하고 사람의 입력을 받아 **재개** |

> 📌 **데이터 안내**: 도서 재고·가격처럼 "주문 가능한" 웹 공개 데이터는 마땅치 않아 **가상 CSV**를 사용합니다. 아래 셀이 Colab 작업 폴더에 `books.csv`를 생성합니다. (함께 제공된 `books.csv` 파일을 Colab 왼쪽 📁 파일 창에 업로드해도 됩니다.)

### 2-1. 가상 데이터(CSV) 생성 및 로드

**[셀 2-1] 가상 데이터 파일 생성** — `%%writefile`은 셀 내용을 그대로 파일로 저장하는 Colab 매직 명령입니다.

```python
%%writefile books.csv
book_id,title,author,category,price,stock
B001,혼자 공부하는 파이썬,윤인성,프로그래밍,22000,12
B002,Do it! 점프 투 파이썬,박응용,프로그래밍,18800,7
B003,밑바닥부터 시작하는 딥러닝,사이토 고키,인공지능,24000,5
B004,핸즈온 머신러닝,오렐리앙 제롱,인공지능,55000,3
B005,랭체인으로 LLM 기반 AI 서비스 개발하기,서지영,인공지능,28000,9
B006,모두의 데이터 분석 with 파이썬,송석리,데이터분석,16800,0
B007,파이썬 라이브러리를 활용한 데이터 분석,웨스 맥키니,데이터분석,38000,4
B008,이것이 자바다,신용권,프로그래밍,30000,10
B009,도커 교과서,엘튼 스톤맨,인프라,36000,6
B010,쿠버네티스 인 액션,마르코 룩샤,인프라,48000,2
B011,클린 코드,로버트 C. 마틴,소프트웨어공학,33000,8
B012,객체지향의 사실과 오해,조영호,소프트웨어공학,20000,11
B013,FastAPI로 배우는 백엔드 프로그래밍,정해일,웹개발,27000,5
B014,생성형 AI 프롬프트 엔지니어링,김민수,인공지능,19800,15
B015,SQL 첫걸음,아사이 아츠시,데이터분석,18000,0
```

> ⚠️ `%%writefile`은 반드시 **셀의 첫 줄**에 있어야 하며, 그 셀에는 주석을 포함해 다른 코드를 넣지 마세요.

```python
# [셀 2-2] CSV 로드
import pandas as pd

BOOKS_PATH = "books.csv"
books_df = pd.read_csv(BOOKS_PATH, dtype={"book_id": str})
orders: list[dict] = []          # 주문 내역 (실습용으로 메모리에 보관)
books_df
```

### 2-2. 도구(Tool) 정의 — 사람 승인(interrupt) 포함

```python
# [셀 2-3] 에이전트가 사용할 도구 4종
from langchain_core.tools import tool
from langgraph.types import interrupt

@tool
def search_books(keyword: str = "", category: str = "") -> str:
    """도서를 검색한다. keyword는 제목/저자에 포함된 단어, category는
    프로그래밍·인공지능·데이터분석·인프라·소프트웨어공학·웹개발 중 하나. 둘 다 비우면 전체 목록."""
    # ※ docstring은 LLM이 '언제, 어떻게' 이 도구를 쓸지 판단하는 설명서입니다. 구체적으로 쓰세요!
    result = books_df
    if keyword:
        mask = (result["title"].str.contains(keyword, case=False)
                | result["author"].str.contains(keyword, case=False))
        result = result[mask]
    if category:
        result = result[result["category"] == category]
    if result.empty:
        return "검색 결과가 없습니다."
    return result[["book_id", "title", "author", "price", "stock"]].to_string(index=False)

@tool
def get_book_detail(book_id: str) -> str:
    """book_id(예: B003)로 도서 1권의 상세 정보(저자, 분류, 가격, 재고)를 조회한다."""
    row = books_df[books_df["book_id"] == book_id]
    if row.empty:
        return f"{book_id}에 해당하는 도서가 없습니다."
    return row.iloc[0].to_json(force_ascii=False)

@tool
def place_order(book_id: str, quantity: int) -> str:
    """도서를 주문한다. 실행 전 반드시 사람(관리자)의 승인을 받는다."""
    row = books_df[books_df["book_id"] == book_id]
    if row.empty:
        return f"주문 실패: {book_id} 도서가 없습니다."
    book = row.iloc[0]
    if quantity <= 0:
        return "주문 실패: 수량은 1 이상이어야 합니다."
    if book["stock"] < quantity:
        return f"주문 실패: 재고 부족 (요청 {quantity}권 / 재고 {book['stock']}권)"

    total = int(book["price"]) * quantity

    # ★ 여기서 그래프 실행이 '일시정지'됩니다.
    #   interrupt()에 넘긴 값은 호출자에게 전달되고,
    #   나중에 Command(resume=값)으로 재개하면 그 값이 decision에 들어옵니다.
    #   (재개 시 이 도구 함수는 처음부터 다시 실행되므로, interrupt 이전에는 '부작용'이 없게 작성!)
    decision = interrupt({
        "action": "주문 승인 요청",
        "book": f"{book['title']} ({book_id})",
        "quantity": quantity,
        "total_price": f"{total:,}원",
    })

    if str(decision).strip().lower() not in ("yes", "y", "승인", "예", "네"):
        return "관리자가 주문을 거절했습니다. 주문이 취소되었습니다."

    # ---- 승인된 경우에만 실제 처리(부작용) ----
    books_df.loc[books_df["book_id"] == book_id, "stock"] -= quantity
    books_df.to_csv(BOOKS_PATH, index=False)                  # 변경된 재고를 CSV에 저장
    order = {"order_id": f"ORD-{len(orders)+1:03d}", "book_id": book_id,
             "title": book["title"], "quantity": quantity, "total": total}
    orders.append(order)
    return f"주문 완료: {order}"

@tool
def list_orders() -> str:
    """지금까지 완료된 주문 내역을 조회한다."""
    if not orders:
        return "주문 내역이 없습니다."
    return pd.DataFrame(orders).to_string(index=False)

tools = [search_books, get_book_detail, place_order, list_orders]
```

### 2-3. 에이전트 그래프 조립 (ReAct 루프 + 메모리)

```python
# [셀 2-4] 그래프: agent ⇄ tools 순환 구조
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import InMemorySaver

SYSTEM_PROMPT = """너는 'LG북스' 온라인 서점의 주문 도우미다.
- 도서 정보는 반드시 도구로 확인하고, 추측하지 마라.
- 주문 요청 시 book_id와 수량을 확인한 뒤 place_order를 호출하라.
- 재고가 0인 책은 주문할 수 없음을 안내하고 같은 분야의 대체 도서를 추천하라.
- 답변은 한국어로 간결하게, 가격은 '원' 단위로 표기하라."""

# parallel_tool_calls=False → 한 번에 도구 하나씩 호출 (승인 흐름을 단순하게 유지)
llm_with_tools = llm.bind_tools(tools, parallel_tool_calls=False)

def agent_node(state: MessagesState) -> dict:
    """LLM이 대화 내용을 보고 '답변' 또는 '도구 호출'을 결정"""
    messages = [SystemMessage(SYSTEM_PROMPT)] + state["messages"]
    response = llm_with_tools.invoke(messages)
    return {"messages": [response]}     # add_messages 리듀서가 기존 대화 뒤에 이어 붙임

builder = StateGraph(MessagesState)
builder.add_node("agent", agent_node)
builder.add_node("tools", ToolNode(tools))      # AIMessage의 tool_calls를 실제로 실행하는 노드

builder.add_edge(START, "agent")
builder.add_conditional_edges("agent", tools_condition)  # tool_calls 있으면 "tools", 없으면 END
builder.add_edge("tools", "agent")                       # ★ 도구 결과를 들고 다시 agent로 → 순환

memory = InMemorySaver()                         # 메모리 체크포인터 (런타임 재시작 시 초기화)
book_agent = builder.compile(checkpointer=memory)

from IPython.display import Image, display
try:
    display(Image(book_agent.get_graph().draw_mermaid_png()))
except Exception:
    print(book_agent.get_graph().draw_mermaid())
```

> 💡 **체크포인터가 하는 일**: 노드가 실행될 때마다 State를 `thread_id` 단위로 저장합니다. 그래서 ① 같은 `thread_id`로 다시 호출하면 이전 대화를 기억하고, ② `interrupt`로 멈춘 지점부터 재개할 수 있습니다. **interrupt는 체크포인터가 있어야만 동작합니다.**

### 2-4. 대화 헬퍼 함수

```python
# [셀 2-5] 대화·승인 처리를 편하게 해 주는 헬퍼
from langchain_core.messages import HumanMessage, AIMessage, ToolMessage
from langgraph.types import Command

def _show(result: dict, config: dict):
    """실행 결과 출력: interrupt로 멈췄으면 승인 요청을, 아니면 마지막 답변을 보여줌"""
    if "__interrupt__" in result:                      # 일시정지 상태
        req = result["__interrupt__"][0].value         # interrupt()에 넘겼던 dict
        print("⏸️  [승인 필요]", req)
        print("   → approve('yes') 또는 approve('no') 를 실행하세요.")
    else:
        print("🤖", result["messages"][-1].content)

def chat(user_input: str, thread_id: str = "customer-1"):
    """사용자 메시지 1개를 보내고 결과 출력"""
    config = {"configurable": {"thread_id": thread_id}}   # ★ 대화방 ID
    print("🙋", user_input)
    result = book_agent.invoke({"messages": [HumanMessage(user_input)]}, config)
    _show(result, config)

def approve(answer: str, thread_id: str = "customer-1"):
    """멈춰 있는 그래프를 사람의 결정(answer)으로 재개"""
    config = {"configurable": {"thread_id": thread_id}}
    result = book_agent.invoke(Command(resume=answer), config)   # ★ resume 값이 interrupt() 반환값이 됨
    _show(result, config)

def show_trace(thread_id: str = "customer-1", last_n: int = 10):
    """에이전트가 내부적으로 어떤 도구를 호출했는지 확인 (디버깅용)"""
    state = book_agent.get_state({"configurable": {"thread_id": thread_id}})
    for m in state.values["messages"][-last_n:]:
        if isinstance(m, AIMessage) and m.tool_calls:
            for tc in m.tool_calls:
                print(f"  🔧 호출: {tc['name']}({tc['args']})")
        elif isinstance(m, ToolMessage):
            print(f"  📦 결과: {m.content[:80]}...")
```

### 2-5. 실행 시나리오

```python
# [셀 2-6] 시나리오 ① 검색 → 멀티턴(메모리) 확인
chat("인공지능 분야 책 뭐 있어?")
chat("그 중에 제일 싼 책은 재고가 몇 권이야?")   # '그 중에' → 이전 대화를 기억해야 답할 수 있음
show_trace()
```

```python
# [셀 2-7] 시나리오 ② 주문 → interrupt로 일시정지
chat("B005 책 2권 주문해줘")
# ⏸️ [승인 필요] {...} 가 출력되면 그래프가 멈춘 상태입니다.

# 멈춘 상태 확인: 다음에 실행될 노드가 'tools'로 남아 있음
state = book_agent.get_state({"configurable": {"thread_id": "customer-1"}})
print("다음 실행 대기 노드:", state.next)
```

```python
# [셀 2-8] 시나리오 ②-계속: 관리자 승인 → 재개
approve("yes")
print(books_df[books_df["book_id"] == "B005"])   # 재고가 9 → 7로 줄었는지 확인
```

```python
# [셀 2-9] 시나리오 ③ 거절 / 재고 없음 / 다른 대화방
chat("B004 1권 주문할게")
approve("no")                                     # 거절 → 주문 취소 응답

chat("모두의 데이터 분석 책 살 수 있어?")          # 재고 0 → 대체 도서 추천 기대

chat("내가 아까 무슨 책 물어봤지?", thread_id="customer-2")   # 새 thread → 기억 없음
chat("주문 내역 보여줘")
```

```python
# [셀 2-10] (선택) 콘솔형 대화 루프 — 'q' 입력 시 종료
def run_console(thread_id: str = "console-1"):
    config = {"configurable": {"thread_id": thread_id}}
    while True:
        user = input("🙋 > ")
        if user.strip().lower() in ("q", "quit", "exit"):
            break
        result = book_agent.invoke({"messages": [HumanMessage(user)]}, config)
        while "__interrupt__" in result:          # 승인 요청이 연속될 수 있으므로 while
            print("⏸️ ", result["__interrupt__"][0].value)
            decision = input("승인하시겠습니까? (yes/no) > ")
            result = book_agent.invoke(Command(resume=decision), config)
        print("🤖", result["messages"][-1].content)

# run_console()
```

### 2-6. 정리 및 실습 과제

**정리**
- `tools → agent` 엣지가 **순환**을 만들고, `tools_condition`이 탈출 조건이 됩니다.
- 체크포인터 + `thread_id` = 대화 기억. 같은 그래프로 여러 사용자를 분리해 응대할 수 있습니다.
- `interrupt()`는 **도구·노드 어디서든** 실행을 멈추고, `Command(resume=...)`로 이어갑니다.

**🧪 실습 과제**
1. `cancel_order(order_id)` 도구를 추가하고, 취소 시에도 승인을 받도록 하세요. (재고 복원 포함)
2. 승인 시 `"yes"` 대신 `{"approved": True, "quantity": 1}`처럼 **수량을 수정해서** 재개할 수 있게 바꿔 보세요. (`interrupt` 반환값은 dict도 가능)
3. `book_agent.get_state_history(config)`로 저장된 체크포인트 목록을 출력하고, 특정 시점의 `config`로 `invoke(None, 과거config)`를 호출해 **타임 트래블**을 체험해 보세요.
4. `InMemorySaver` 대신 `langgraph-checkpoint-sqlite`의 `SqliteSaver`를 써서 런타임을 재시작해도 대화가 유지되게 해 보세요.

---

<a id="sec3"></a>

## 3단계(심화) — 웹 문서 기반 리서치 리포트 생성기 + Gradio UI

### 3-0. 프로젝트 개요

사용자가 주제를 입력하면 ① 하위 질문으로 쪼개고 ② **여러 리서처가 병렬로** 웹 문서(위키백과)에서 근거를 찾아 요약한 뒤 ③ 작가가 보고서를 쓰고 ④ 검토자가 점수를 매겨 **기준 미달이면 다시 쓰게** 합니다. 마지막으로 이 전체 과정을 **Gradio 웹 UI**에서 실시간으로 확인합니다.

```
                         ┌─▶ researcher(Q1) ─┐      ← Send로 동적 병렬 실행
 START ─▶ planner ──Send─┼─▶ researcher(Q2) ─┼─▶ writer ─▶ reviewer ─┬─▶ END (승인 또는 최대 횟수)
                         └─▶ researcher(Q3) ─┘       ▲                │
                              (서브그래프:              └──── 수정 요청 ─┘   ← Reflection 루프
                               retrieve → summarize)
```

**이 단계에서 배우는 것**

| 개념 | 한 줄 설명 |
|---|---|
| `Send` | 실행 시점에 개수가 정해지는 작업을 **같은 노드에 여러 번 병렬로** 보내기 (Map) |
| 리듀서로 결과 합치기 | 병렬 결과를 `operator.add`로 하나의 리스트에 모으기 (Reduce) |
| 서브그래프 | 컴파일된 그래프를 다른 그래프의 **노드로** 사용 (모듈화) |
| `output_schema` | 서브그래프가 부모에게 돌려줄 키만 제한 |
| Reflection 루프 | 생성 → 평가 → 재생성 반복, 횟수 제한으로 무한 루프 방지 |
| Gradio + `stream` | 노드 진행 상황을 제너레이터로 `yield` 해 UI에 실시간 표시 |

### 3-1. 웹 문서 로드 (실패 시 가상 CSV로 대체)

**[셀 3-1] 대체용 가상 문서 CSV** — 웹 로드가 실패할 때만 사용됩니다.

```python
%%writefile knowledge_fallback.csv
title,source,content
대형 언어 모델,virtual://llm,"대형 언어 모델(LLM)은 방대한 텍스트로 사전학습된 수십억 개 이상의 파라미터를 가진 신경망 언어 모델이다. 트랜스포머 구조를 기반으로 다음 토큰을 예측하는 방식으로 학습되며, 미세조정과 인간 피드백 강화학습(RLHF)을 통해 대화형 서비스로 발전했다."
트랜스포머,virtual://transformer,"트랜스포머는 2017년 발표된 어텐션 기반 신경망 구조로, 순환 구조 없이 문장 전체를 병렬 처리한다. 셀프 어텐션은 각 토큰이 다른 모든 토큰과의 관련도를 계산하게 해 긴 문맥을 효과적으로 다룬다."
프롬프트 엔지니어링,virtual://prompt,"프롬프트 엔지니어링은 모델 파라미터를 바꾸지 않고 입력 지시문을 설계해 원하는 출력을 얻는 기법이다. 역할 부여, 예시 제공(Few-shot), 단계별 사고 유도(Chain-of-Thought), 출력 형식 지정 등이 대표적이다."
검색 증강 생성,virtual://rag,"검색 증강 생성(RAG)은 질문과 관련된 외부 문서를 검색해 프롬프트에 함께 넣어 답변을 생성하는 방식이다. 최신 정보 반영과 환각 감소에 효과적이며 문서 분할, 임베딩, 벡터 검색 단계로 구성된다."
AI 에이전트,virtual://agent,"AI 에이전트는 LLM이 목표 달성을 위해 스스로 계획을 세우고 도구를 호출하며 결과를 관찰해 다음 행동을 결정하는 시스템이다. ReAct 패턴, 메모리, 사람 승인 단계 등이 핵심 구성 요소다."
LLM의 한계,virtual://limits,"LLM은 사실이 아닌 내용을 그럴듯하게 생성하는 환각, 학습 시점 이후 정보 부족, 편향, 높은 연산 비용 등의 한계를 가진다. 이를 보완하기 위해 RAG, 도구 사용, 평가 체계가 함께 활용된다."
```

```python
# [셀 3-2] 웹 문서 로드 → 분할 → 벡터스토어 구축
import os
os.environ.setdefault("USER_AGENT", "Mozilla/5.0 (LangGraph-Colab-Tutorial)")  # 위키백과는 User-Agent 필요

import bs4
import pandas as pd
from langchain_core.documents import Document
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings

# 🌐 웹 데이터 소스 — 원하는 위키백과 문서 URL로 자유롭게 바꿔 보세요.
WEB_SOURCES = [
    "https://ko.wikipedia.org/wiki/대형_언어_모델",
    "https://ko.wikipedia.org/wiki/프롬프트_엔지니어링",
    "https://ko.wikipedia.org/wiki/자연어_처리",
    "https://ko.wikipedia.org/wiki/인공지능",
]

def load_documents() -> list[Document]:
    """웹 문서를 우선 로드하고, 실패하면 가상 CSV로 대체"""
    try:
        loader = WebBaseLoader(
            web_paths=WEB_SOURCES,
            # 위키백과 본문 영역(id="mw-content-text")만 파싱 → 메뉴·사이드바 등 잡음 제거
            bs_kwargs={"parse_only": bs4.SoupStrainer(id="mw-content-text")},
        )
        docs = loader.load()
        docs = [d for d in docs if len(d.page_content.strip()) > 500]   # 내용이 거의 없는 문서 제외
        if not docs:
            raise ValueError("본문을 가져온 문서가 없습니다.")
        print(f"🌐 웹 문서 {len(docs)}개 로드 완료")
        return docs
    except Exception as e:
        print(f"⚠️ 웹 로드 실패({e}) → 가상 CSV 사용")
        fb = pd.read_csv("knowledge_fallback.csv")
        return [Document(page_content=r.content, metadata={"source": r.source, "title": r.title})
                for r in fb.itertuples()]

raw_docs = load_documents()

# 긴 문서를 검색하기 좋은 크기로 자르기 (chunk_overlap: 앞뒤 문맥이 끊기지 않게 겹치는 글자 수)
splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=100)
chunks = splitter.split_documents(raw_docs)
print(f"✂️ 청크 {len(chunks)}개 생성")

# 임베딩 → 메모리 벡터스토어 (별도 DB 설치 불필요)
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = InMemoryVectorStore.from_documents(chunks, embeddings)
retriever = vectorstore.as_retriever(search_kwargs={"k": 4})   # 질문당 상위 4개 청크 검색

print(retriever.invoke("LLM의 한계")[0].page_content[:200])
```

### 3-2. 서브그래프: 리서처 (검색 → 요약)

```python
# [셀 3-3] 리서처 서브그래프 — 하위 질문 1개를 받아 '근거 요약 1건'을 만든다
import operator
from typing import Annotated
from typing_extensions import TypedDict
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

class ResearchState(TypedDict, total=False):      # 서브그래프 내부 State
    question: str
    docs: list[Document]
    findings: Annotated[list[dict], operator.add]

class ResearchOutput(TypedDict):                   # ★ 부모 그래프로 내보낼 키만 정의
    findings: Annotated[list[dict], operator.add]

def retrieve_node(state: ResearchState) -> dict:
    return {"docs": retriever.invoke(state["question"])}

def summarize_node(state: ResearchState) -> dict:
    context = "\n\n".join(f"[출처: {d.metadata.get('source')}]\n{d.page_content}"
                          for d in state["docs"])
    response = llm.invoke([
        SystemMessage("너는 리서처다. 주어진 자료만 근거로 질문에 대한 핵심 내용을 "
                      "한국어 4~5문장으로 요약하라. 자료에 없으면 '자료 부족'이라고 밝혀라."),
        HumanMessage(f"질문: {state['question']}\n\n자료:\n{context}"),
    ])
    sources = sorted({d.metadata.get("source", "") for d in state["docs"]})
    return {"findings": [{"question": state["question"],
                          "summary": response.content,
                          "sources": sources}]}

research_builder = StateGraph(ResearchState, output_schema=ResearchOutput)
research_builder.add_node("retrieve", retrieve_node)
research_builder.add_node("summarize", summarize_node)
research_builder.add_edge(START, "retrieve")
research_builder.add_edge("retrieve", "summarize")
research_builder.add_edge("summarize", END)
research_graph = research_builder.compile()

# 서브그래프 단독 테스트 — 그래프는 컴파일하면 단독으로도, 다른 그래프의 노드로도 쓸 수 있습니다.
test = research_graph.invoke({"question": "프롬프트 엔지니어링의 대표 기법은?"})
print(test["findings"][0]["summary"])
print(test.keys())        # dict_keys(['findings'])  ← output_schema 덕분에 findings만 반환
```

### 3-3. 메인 그래프: 계획 → 병렬 조사(Send) → 작성 ⇄ 검토

```python
# [셀 3-4] 메인 State와 구조화 출력 스키마
from pydantic import BaseModel, Field

class ReportState(TypedDict, total=False):
    topic: str                                      # 사용자 입력 주제
    sub_questions: list[str]                        # planner가 만든 하위 질문
    findings: Annotated[list[dict], operator.add]   # ★ 병렬 리서처 결과가 여기로 모임(Reduce)
    draft: str                                      # 보고서 초안
    feedback: str                                   # 검토 의견
    score: int                                      # 검토 점수
    approved: bool                                  # 승인 여부
    revision: int                                   # 작성 횟수
    max_revisions: int                              # 최대 작성 횟수 (무한 루프 방지)

class ResearchPlan(BaseModel):
    sub_questions: list[str] = Field(description="주제를 조사하기 위한 서로 겹치지 않는 하위 질문 3개")

class Review(BaseModel):
    score: int = Field(ge=1, le=10, description="보고서 품질 점수(1~10)")
    approved: bool = Field(description="점수 8 이상이고 근거가 충실하면 true")
    feedback: str = Field(description="구체적인 개선 요청 사항(한국어 2~3문장)")
```

```python
# [셀 3-5] 메인 그래프 노드 + Send 분배 함수
from langgraph.types import Send

def planner_node(state: ReportState) -> dict:
    plan = llm.with_structured_output(ResearchPlan).invoke([
        SystemMessage("너는 리서치 기획자다. 주제를 깊이 있게 다루기 위한 하위 질문 3개를 만들어라."),
        HumanMessage(f"주제: {state['topic']}"),
    ])
    return {"sub_questions": plan.sub_questions[:4], "revision": 0}

def dispatch_research(state: ReportState) -> list[Send]:
    """★ 하위 질문 개수만큼 researcher 노드를 병렬로 실행
    Send(노드이름, 그 노드에 넘길 입력) — 입력은 메인 State가 아니라 각자 전용 dict"""
    return [Send("researcher", {"question": q}) for q in state["sub_questions"]]

def writer_node(state: ReportState) -> dict:
    notes = "\n\n".join(f"### {f['question']}\n{f['summary']}\n(출처: {', '.join(f['sources'])})"
                        for f in state["findings"])
    revise_guide = ""
    if state.get("feedback"):                       # 재작성인 경우 검토 의견 반영
        revise_guide = f"\n\n[이전 초안]\n{state['draft']}\n\n[검토 의견 — 반드시 반영]\n{state['feedback']}"
    response = llm.invoke([
        SystemMessage("너는 기술 리포트 작가다. 조사 노트만 근거로 마크다운 보고서를 작성하라. "
                      "구성: # 제목, ## 요약(3줄), ## 본문(소제목 2~4개), ## 결론, ## 참고자료(URL 목록)."),
        HumanMessage(f"주제: {state['topic']}\n\n[조사 노트]\n{notes}{revise_guide}"),
    ])
    return {"draft": response.content, "revision": state.get("revision", 0) + 1}

def reviewer_node(state: ReportState) -> dict:
    review = llm.with_structured_output(Review).invoke([
        SystemMessage("너는 깐깐한 편집장이다. 정확성·구성·근거 제시·가독성을 기준으로 평가하라."),
        HumanMessage(f"주제: {state['topic']}\n\n[보고서]\n{state['draft']}"),
    ])
    return {"score": review.score, "approved": review.approved, "feedback": review.feedback}

def after_review(state: ReportState) -> str:
    """승인됐거나 최대 횟수에 도달하면 종료, 아니면 writer로 되돌아가 재작성"""
    if state["approved"] or state["revision"] >= state.get("max_revisions", 2):
        return END
    return "writer"
```

```python
# [셀 3-6] 메인 그래프 조립
builder = StateGraph(ReportState)
builder.add_node("planner", planner_node)
builder.add_node("researcher", research_graph)     # ★ 컴파일된 서브그래프를 노드로 등록
builder.add_node("writer", writer_node)
builder.add_node("reviewer", reviewer_node)

builder.add_edge(START, "planner")
builder.add_conditional_edges("planner", dispatch_research, ["researcher"])  # Send 리스트 반환 → 병렬
builder.add_edge("researcher", "writer")           # 모든 병렬 researcher가 끝나야 writer 실행
builder.add_edge("writer", "reviewer")
builder.add_conditional_edges("reviewer", after_review, ["writer", END])

report_graph = builder.compile()

from IPython.display import Image, display
try:
    display(Image(report_graph.get_graph(xray=True).draw_mermaid_png()))   # xray=True → 서브그래프 내부까지 표시
except Exception:
    print(report_graph.get_graph(xray=True).draw_mermaid())
```

```python
# [셀 3-7] 콘솔에서 먼저 테스트 — 노드별 진행 상황 스트리밍
inputs = {"topic": "대형 언어 모델의 발전과 프롬프트 엔지니어링의 역할", "max_revisions": 2}

final_draft = ""
for step in report_graph.stream(inputs, stream_mode="updates"):
    for node, update in step.items():
        if node == "planner":
            print("🗂️ 하위 질문:", update["sub_questions"])
        elif node == "researcher":
            print("🔎 조사 완료:", update["findings"][0]["question"])
        elif node == "writer":
            final_draft = update["draft"]
            print(f"✍️ 보고서 작성 (#{update['revision']})")
        elif node == "reviewer":
            print(f"🧐 검토: {update['score']}점, 승인={update['approved']} / {update['feedback'][:60]}...")

print("\n" + final_draft)
```

### 3-4. Gradio UI 적용

```python
# [셀 3-8] Gradio 웹 UI — 진행 로그와 보고서를 실시간 표시
import gradio as gr

NODE_LABEL = {"planner": "🗂️ 계획 수립", "researcher": "🔎 자료 조사",
              "writer": "✍️ 보고서 작성", "reviewer": "🧐 품질 검토"}

def run_research(topic: str, max_revisions: int):
    """Gradio 이벤트 함수 — yield 할 때마다 화면이 갱신되는 '제너레이터'"""
    if not topic or not topic.strip():
        yield "⚠️ 주제를 입력해 주세요.", "", ""
        return

    logs, draft, sources = [], "", set()
    inputs = {"topic": topic.strip(), "max_revisions": int(max_revisions)}

    for step in report_graph.stream(inputs, stream_mode="updates"):
        for node, update in step.items():
            label = NODE_LABEL.get(node, node)
            if node == "planner":
                qs = "\n".join(f"   • {q}" for q in update["sub_questions"])
                logs.append(f"{label} 완료\n{qs}")
            elif node == "researcher":
                f = update["findings"][0]
                sources.update(f["sources"])
                logs.append(f"{label}: {f['question']}")
            elif node == "writer":
                draft = update["draft"]
                logs.append(f"{label} (#{update['revision']}차)")
            elif node == "reviewer":
                mark = "✅ 승인" if update["approved"] else "🔁 수정 요청"
                logs.append(f"{label}: {update['score']}/10 {mark}\n   └ {update['feedback']}")

            source_md = "\n".join(f"- {s}" for s in sorted(sources))
            yield "\n".join(logs), draft, source_md      # (진행 로그, 보고서, 출처) 순서로 출력 갱신

    logs.append("🎉 완료!")
    yield "\n".join(logs), draft, "\n".join(f"- {s}" for s in sorted(sources))

with gr.Blocks(title="LangGraph 리서치 리포트 생성기") as demo:
    gr.Markdown("# 📑 LangGraph 리서치 리포트 생성기\n"
                "주제를 입력하면 **계획 → 병렬 조사 → 작성 → 검토** 과정을 거쳐 보고서를 만듭니다.")
    with gr.Row():
        with gr.Column(scale=1):
            topic_in = gr.Textbox(label="리서치 주제", placeholder="예) LLM의 한계와 극복 방법", lines=2)
            rev_in = gr.Slider(1, 3, value=2, step=1, label="최대 작성 횟수 (Reflection 루프)")
            run_btn = gr.Button("🚀 리포트 생성", variant="primary")
            gr.Examples(
                examples=[["대형 언어 모델의 발전과 프롬프트 엔지니어링의 역할"],
                          ["자연어 처리 기술이 인공지능 발전에 미친 영향"],
                          ["LLM의 한계와 이를 보완하는 방법"]],
                inputs=[topic_in],
            )
        with gr.Column(scale=1):
            log_out = gr.Textbox(label="진행 로그", lines=16, interactive=False)
    report_out = gr.Markdown(label="보고서")
    with gr.Accordion("📚 참고한 출처", open=False):
        source_out = gr.Markdown()

    run_btn.click(run_research, inputs=[topic_in, rev_in], outputs=[log_out, report_out, source_out])
    topic_in.submit(run_research, inputs=[topic_in, rev_in], outputs=[log_out, report_out, source_out])

# share=True → 외부에서 접속 가능한 임시 공개 링크(72시간) 생성, debug=True → 셀에서 오류 로그 확인
demo.queue().launch(share=True, debug=True)
```

> 💡 **Colab에서 Gradio 사용 팁**
> - 셀 출력에 UI가 바로 나타나며, `*.gradio.live` 공개 링크로 새 탭/모바일에서도 접속할 수 있습니다.
> - `debug=True`이면 셀이 계속 실행 중 상태로 유지됩니다. 코드를 수정하려면 **■(중지)** 후 `demo.close()`를 실행하고 다시 실행하세요.
> - 수업에서 학생들에게 링크를 공유하면 각자 주제를 넣어 체험할 수 있습니다. (API 비용은 키 소유자에게 청구되니 유의)

### 3-5. 정리 및 실습 과제

**정리**
- `add_conditional_edges`의 라우팅 함수가 **`Send` 리스트**를 반환하면 동적 병렬 실행이 됩니다.
- 병렬 노드가 같은 키에 쓰면 반드시 **리듀서**가 필요합니다(없으면 `InvalidUpdateError`).
- 컴파일된 그래프 = 노드. 서브그래프로 복잡한 로직을 캡슐화하고 단독 테스트할 수 있습니다.
- Reflection 루프는 **종료 조건(횟수 제한)**을 꼭 함께 설계해야 비용 폭주를 막을 수 있습니다.

**🧪 실습 과제**
1. `WEB_SOURCES`를 수업 주제(예: 도커, 쿠버네티스 위키백과 문서)로 바꿔 다른 도메인 리포트를 만들어 보세요.
2. reviewer가 "근거 부족"을 지적하면 writer가 아닌 **planner로 돌아가 추가 질문**을 만들도록 라우팅을 확장해 보세요.
3. 그래프에 `InMemorySaver`와 `interrupt()`를 추가해, 하위 질문 목록을 **사람이 확인·수정한 뒤** 조사가 시작되게 하세요. Gradio에서는 "승인" 버튼으로 재개합니다.
4. `stream_mode=["updates", "messages"]`를 사용해 writer의 보고서가 **토큰 단위로 타이핑되듯** 표시되도록 개선해 보세요.

---

<a id="appendix"></a>

## 부록 — 자주 만나는 오류와 개념 요약

### A. 자주 만나는 오류

| 증상 / 오류 메시지 | 원인 | 해결 |
|---|---|---|
| `SecretNotFoundError` | Colab 보안 비밀 미등록 또는 노트북 액세스 꺼짐 | 0-2 절차 확인 |
| `InvalidUpdateError: ... can receive only one value per step` | 병렬 노드가 리듀서 없는 같은 키에 동시에 씀 | `Annotated[list, operator.add]`로 리듀서 지정 |
| `KeyError: 'category'` 등 | 노드가 이전 노드가 채우지 않은 키를 읽음 | 엣지 순서 확인, `state.get("키", 기본값)` 사용 |
| interrupt가 동작하지 않거나 오류 | `compile()`에 체크포인터 없음 / `thread_id` 누락 | `compile(checkpointer=InMemorySaver())` + config에 `thread_id` |
| `GraphRecursionError` | 순환이 끝나지 않음 (기본 한도 25단계 내외) | 종료 조건 점검, 필요 시 `config={"recursion_limit": 50}` |
| `%%writefile` 셀 오류 | 매직 명령이 첫 줄이 아님 | 셀 첫 줄을 `%%writefile 파일명`으로 |
| 웹 문서 로드 실패 | 네트워크·User-Agent·URL 문제 | `USER_AGENT` 설정 확인, 대체 CSV 자동 사용 |
| 그래프 PNG가 안 나옴 | mermaid.ink 외부 API 일시 장애 | 출력된 Mermaid 코드를 https://mermaid.live 에 붙여넣기 |

### B. 단계별 핵심 API 요약

| 구분 | API | 사용 단계 |
|---|---|---|
| 그래프 생성 | `StateGraph(State)`, `.add_node()`, `.add_edge()`, `.compile()` | 1·2·3 |
| 분기 | `.add_conditional_edges(src, router_fn, [후보])` | 1·2·3 |
| 상태 누적 | `Annotated[list, operator.add]`, `MessagesState`(add_messages) | 1·2·3 |
| 구조화 출력 | `llm.with_structured_output(PydanticModel)` | 1·3 |
| 도구 | `@tool`, `llm.bind_tools()`, `ToolNode`, `tools_condition` | 2 |
| 메모리 | `InMemorySaver`, `config={"configurable":{"thread_id":...}}`, `get_state()` | 2 |
| 사람 개입 | `interrupt(value)`, `Command(resume=value)` | 2 |
| 병렬 | `Send(node, input)` | 3 |
| 모듈화 | 서브그래프(컴파일된 그래프를 노드로), `output_schema` | 3 |
| 실행 | `invoke`, `stream(stream_mode="updates" \| "values" \| "messages")` | 1·2·3 |
| UI | `gr.Blocks`, 제너레이터 `yield`, `.launch(share=True)` | 3 |

### C. 참고 자료

- LangGraph 공식 문서 (Graph API): https://docs.langchain.com/oss/python/langgraph/graph-api
- LangGraph v1 릴리스 노트: https://docs.langchain.com/oss/python/releases/langgraph-v1
- Gradio 공식 문서: https://www.gradio.app/docs
- 실습 데이터: [seaborn tips.csv](https://raw.githubusercontent.com/mwaskom/seaborn-data/master/tips.csv), [위키백과 — 대형 언어 모델](https://ko.wikipedia.org/wiki/대형_언어_모델)
