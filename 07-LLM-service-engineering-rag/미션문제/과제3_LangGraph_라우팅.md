# 과제 3: LangGraph로 질문 라우팅 에이전트 만들기

> 핵심 개념: LangGraph (과제 1·2 통합) · 난이도: ★★★
> 소요 시간: **60분 이내**
> 실습 환경: Python 3.10+, Google Colab 또는 Jupyter, LLM은 `gemini-2.5-flash`(무료 티어)

[과제 1](과제1_RAG_챗봇.md) · [과제 2](과제2_ReAct_펑션콜링.md) · **과제 3**

## 목차

- [공통 실습 환경 준비](#공통-실습-환경-준비)
- [사전 준비: 과제 1·2 함수 불러오기](#사전-준비-과제-12-함수-불러오기)
- [문제](#문제)
- [문제 설명](#문제-설명)
- [문제풀이](#문제풀이)
- [최종결과 예시](#최종결과-예시)
- [도전 과제 (선택, 추가 점수)](#도전-과제-선택-추가-점수)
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

## 사전 준비: 과제 1·2 함수 불러오기

이 과제는 과제 1의 `ask()` 함수와 과제 2의 `run_agent()` 함수를 노드 안에서 재사용합니다.

- **같은 노트북에서 진행하는 경우**: 과제 1, 과제 2의 코드 셀을 먼저 실행합니다.
- **새 노트북에서 진행하는 경우**: 아래 순서대로 코드를 복사해 실행합니다.
  1. [과제 1](과제1_RAG_챗봇.md) 문제풀이 코드에서 `vectorstore` 생성과 `ask()` 함수 정의까지
  2. [과제 2](과제2_ReAct_펑션콜링.md) 문제풀이 코드에서 도구 정의와 `run_agent()` 함수 정의까지

```python
# 준비 확인: 두 줄 모두 오류 없이 출력되면 시작할 수 있다
print(ask("지각 기준은?")[0])
print(run_agent("파이썬 기초 수강료 알려줘", verbose=False))
```

> 사전 준비 시간은 60분에 포함하지 않습니다.

---

## 문제

LangGraph의 `StateGraph`를 사용해, 사용자의 질문을 먼저 분류한 뒤 알맞은 처리 경로로 보내는 **라우팅 에이전트**를 만드시오.

- 학원 **규정**에 대한 질문 → `rag` 노드 ([과제 1](과제1_RAG_챗봇.md)의 `ask()` 사용)
- **수강료 조회·환율·계산**이 필요한 질문 → `tool` 노드 ([과제 2](과제2_ReAct_펑션콜링.md)의 `run_agent()` 사용)
- 그 밖의 **일반 대화** → `chat` 노드 (LLM 직접 응답)

## 문제 설명

**학습 목표**

- 상태(State), 노드(Node), 엣지(Edge), 조건부 엣지(Conditional Edge)로 에이전트 흐름을 설계한다.
- `with_structured_output()`으로 LLM의 분류 결과를 정해진 값으로 받는 방법을 익힌다.
- 앞에서 만든 RAG와 ReAct 에이전트를 하나의 그래프로 통합한다.

**요구사항**

1. 상태는 `TypedDict`로 정의하며 `question`, `route`, `answer`, `sources` 필드를 가진다.
2. `router` 노드는 Pydantic 모델과 `with_structured_output()`을 사용해 `"rag" | "tool" | "chat"` 중 하나만 반환한다.
3. `add_conditional_edges()`로 `route` 값에 따라 3개 노드 중 하나로 분기한다.
4. 각 처리 노드는 `answer`와 `sources`를 채우고 `END`로 연결한다.
5. `app.get_graph().draw_mermaid()`로 그래프 구조를 출력해 설계와 일치하는지 확인한다.
6. 경로별 질문을 최소 1개씩, 총 3개 이상 실행해 **선택된 경로와 답변**을 출력한다.

**설계할 그래프**

```mermaid
flowchart TD
    S([START]) --> R[router<br/>질문 분류]
    R -- rag --> G[rag<br/>규정 문서 검색 답변]
    R -- tool --> T[tool<br/>ReAct 에이전트]
    R -- chat --> C[chat<br/>일반 대화]
    G --> E([END])
    T --> E
    C --> E
```

**권장 시간 배분 (60분)**

| 단계 | 내용 | 시간 |
|---|---|:---:|
| 1 | State 정의, 그래프 설계도 그리기 | 10분 |
| 2 | router 노드 (구조화 출력) 구현·단독 테스트 | 15분 |
| 3 | rag / tool / chat 노드 구현 | 15분 |
| 4 | 그래프 조립·컴파일·Mermaid 확인 | 10분 |
| 5 | 경로별 테스트 실행 및 정리 | 10분 |

## 문제풀이

```python
from typing import TypedDict, Literal
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END

# ------------------------------------------------------------
# 1) 상태 정의: 노드들이 함께 읽고 쓰는 "공유 메모"
# ------------------------------------------------------------
class AgentState(TypedDict):
    question: str          # 사용자 질문
    route: str             # router가 결정한 경로
    answer: str            # 최종 답변
    sources: list[str]     # 답변 근거 (문서명 또는 사용한 처리 방식)


# ------------------------------------------------------------
# 2) router 노드: 구조화 출력으로 분류 결과를 3개 값 중 하나로 강제
# ------------------------------------------------------------
class RouteDecision(BaseModel):
    route: Literal["rag", "tool", "chat"] = Field(
        description=(
            "rag: 출결, 지각, 결석, 환불, 실습실 이용 등 학원 규정 질문 / "
            "tool: 강좌 수강료 조회, 환율 환산, 금액 계산이 필요한 질문 / "
            "chat: 인사, 공부 방법 등 그 밖의 일반 대화"
        )
    )

router_llm = llm.with_structured_output(RouteDecision)


def router_node(state: AgentState) -> dict:
    decision = router_llm.invoke(
        f"다음 질문을 처리할 경로를 하나 고르시오.\n질문: {state['question']}"
    )
    return {"route": decision.route}       # 반환한 키만 상태에 갱신된다


# ------------------------------------------------------------
# 3) 처리 노드: 과제 1, 2에서 만든 함수를 그대로 재사용
# ------------------------------------------------------------
def rag_node(state: AgentState) -> dict:
    answer, sources = ask(state["question"])            # 과제 1
    return {"answer": answer, "sources": sources}


def tool_node(state: AgentState) -> dict:
    answer = run_agent(state["question"], verbose=False)  # 과제 2
    return {"answer": answer, "sources": ["ReAct 에이전트(도구 사용)"]}


def chat_node(state: AgentState) -> dict:
    reply = llm.invoke(
        "너는 친절한 IT 학원 상담원이다. 3문장 이내로 한국어로 답하라.\n"
        f"질문: {state['question']}"
    )
    return {"answer": to_text(reply), "sources": ["LLM 일반 응답"]}


# ------------------------------------------------------------
# 4) 그래프 조립
# ------------------------------------------------------------
graph = StateGraph(AgentState)
graph.add_node("router", router_node)
graph.add_node("rag", rag_node)
graph.add_node("tool", tool_node)
graph.add_node("chat", chat_node)

graph.add_edge(START, "router")
graph.add_conditional_edges(
    "router",
    lambda state: state["route"],                   # 분기 기준: route 값
    {"rag": "rag", "tool": "tool", "chat": "chat"},  # 값 → 다음 노드 이름
)
for node in ["rag", "tool", "chat"]:
    graph.add_edge(node, END)

app = graph.compile()
print(app.get_graph().draw_mermaid())               # 설계도와 비교

# ------------------------------------------------------------
# 5) 경로별 테스트
# ------------------------------------------------------------
test_questions = [
    "결석 처리 기준이 어떻게 되나요?",                 # → rag
    "도커와 쿠버네티스 강좌를 유로로 내면 얼마예요?",    # → tool
    "비전공자인데 AI 공부를 어떻게 시작하면 좋을까요?",  # → chat
]
for q in test_questions:
    result = app.invoke({"question": q})
    print("=" * 70)
    print(f"질문: {q}")
    print(f"경로: {result['route']}")
    print(f"답변: {result['answer']}")
    print(f"근거: {', '.join(result['sources'])}")
```

**풀이 해설**

- **노드는 상태 전체가 아니라 바뀐 키만 반환**합니다. LangGraph가 반환값을 기존 상태에 병합하므로 `router_node`는 `route`만, 처리 노드는 `answer`와 `sources`만 돌려주면 됩니다.
- **구조화 출력을 쓰는 이유**: 라우터가 "RAG 경로가 적절해 보입니다" 같은 자유 문장을 내면 분기 코드가 깨집니다. `Literal` 타입을 지정하면 정해진 3개 값만 받게 되어 조건부 엣지와 안전하게 연결됩니다.
- **분류 기준은 `Field(description=...)`에 적습니다.** 이 설명이 LLM에 스키마로 전달되므로, 라우팅이 틀리면 프롬프트보다 이 설명을 먼저 다듬는 것이 효과적입니다.
- 과제 1·2의 함수를 노드 안에 그대로 넣었기 때문에, **기존 기능을 고치지 않고 흐름만 새로 설계**한 것이 LangGraph 활용의 핵심입니다.

## 최종결과 예시

```text
---
config:
  flowchart:
    curve: linear
---
graph TD;
	__start__([<p>__start__</p>]):::first
	router(router)
	rag(rag)
	tool(tool)
	chat(chat)
	__end__([<p>__end__</p>]):::last
	__start__ --> router;
	router -.-> chat;
	router -.-> rag;
	router -.-> tool;
	chat --> __end__;
	rag --> __end__;
	tool --> __end__;
	...
======================================================================
질문: 결석 처리 기준이 어떻게 되나요?
경로: rag
답변: 수업 시작 후 30분이 지나면 결석으로 처리됩니다 [1]. 또한 지각 3회는 결석 1회로 간주됩니다 [1]. 병원 진료 등 부득이한 사유는 증빙 서류를 3일 이내 행정실에 제출하면 출석으로 인정됩니다 [2].
근거: 수강료환불규정.txt, 출결규정.txt
======================================================================
질문: 도커와 쿠버네티스 강좌를 유로로 내면 얼마예요?
경로: tool
답변: 도커와 쿠버네티스 강좌의 수강료는 620,000원이며, 유로로 환산하면 약 414.63유로입니다. (620,000 ÷ 1,495.3 = 414.63)
근거: ReAct 에이전트(도구 사용)
======================================================================
질문: 비전공자인데 AI 공부를 어떻게 시작하면 좋을까요?
경로: chat
답변: 먼저 파이썬 기초 문법을 익히고, 간단한 데이터 다루기를 연습해 보세요. 그다음 ChatGPT·Gemini 같은 LLM API를 직접 호출해 보는 실습으로 넘어가면 흥미를 유지하기 좋습니다. 저희 학원의 '파이썬 기초' 과정부터 시작하시는 것도 추천드립니다.
근거: LLM 일반 응답
```

> `draw_mermaid()` 출력 형식은 LangGraph 버전에 따라 조금 다를 수 있습니다. 점선(`-.->`)이 조건부 엣지, 실선(`-->`)이 일반 엣지입니다.

## 도전 과제 (선택, 추가 점수)

`rag` 노드의 답변이 "문서에서 찾을 수 없습니다."이면 `chat` 노드로 한 번 더 보내는 **fallback 조건부 엣지**를 추가하시오. 이때 `chat` 노드는 "규정 문서에는 없는 내용"이라는 안내를 답변 앞에 붙여야 한다.

---

## 제출 방법 및 평가 기준

**제출물**

1. 실행 결과가 모두 남아 있는 노트북 파일(`.ipynb`) 1개 — 파일명: `과제3_이름.ipynb`
2. 노트북 마지막 셀(마크다운)에 **느낀 점·문제 해결 과정** 3~5줄

**평가 기준 (100점)**

| 항목 | 배점 | 확인 내용 |
|---|:---:|---|
| 기능 구현 | 50 | 요구사항을 모두 구현했고 오류 없이 실행되는가 |
| 결과 검증 | 20 | 테스트 질문을 실행했고, 결과가 기대와 맞는지 스스로 확인했는가 |
| 코드 품질 | 15 | 함수 분리, 한글 주석, 변수명이 명확한가 |
| 정리·고찰 | 15 | 경로가 잘못 선택된 사례가 있었다면 원인과 개선 방법을 적었는가 |

**자주 발생하는 오류**

| 증상 | 원인 | 해결 |
|---|---|---|
| `429 Resource exhausted` | 무료 티어 호출 한도 초과 | 1~2분 후 재실행, 테스트 질문 수를 줄이기 |
| `NameError: ask` / `run_agent` | 과제 1·2 코드 미실행 | 사전 준비 단계의 코드를 먼저 실행 |
| 라우터가 엉뚱한 경로 선택 | 분류 기준 설명 부족 | `RouteDecision`의 `Field(description=...)` 보강 |
| bge-m3 다운로드가 오래 걸림 | 약 2GB 모델 | Colab 사용 또는 Gemini 임베딩으로 교체 |
