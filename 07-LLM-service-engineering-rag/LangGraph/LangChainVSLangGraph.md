# LangChain vs LangGraph 비교 실습

> 같은 문제를 **LangChain(LCEL)** 과 **LangGraph**로 각각 구현해서 두 프레임워크의 차이를 코드로 확인하는 실습 자료입니다.
> 실습 환경은 **Google Colab**이며, 같은 내용의 노트북은 `LangChain_vs_LangGraph.ipynb`입니다.

## 목차

- [한눈에 보는 차이](#한눈에-보는-차이)
- [환경 설정](#환경-설정)
- [Part 1. 순차 처리](#part-1-순차-처리)
  - [1-A. LangChain 파이프로 이어 붙이기](#1-a-langchain-파이프로-이어-붙이기)
  - [1-B. LangGraph State와 노드와 엣지](#1-b-langgraph-state와-노드와-엣지)
- [Part 2. 조건 분기](#part-2-조건-분기)
  - [2-A. LangChain RunnableBranch](#2-a-langchain-runnablebranch)
  - [2-B. LangGraph 조건부 엣지](#2-b-langgraph-조건부-엣지)
- [Part 3. 반복 루프](#part-3-반복-루프)
  - [3-A. LangChain 바깥 for 루프](#3-a-langchain-바깥-for-루프)
  - [3-B. LangGraph 순환 엣지](#3-b-langgraph-순환-엣지)
- [Part 4. 메모리와 상태 이력](#part-4-메모리와-상태-이력)
  - [4-A. LangChain 수동 메모리](#4-a-langchain-수동-메모리)
  - [4-B. LangGraph 체크포인터 메모리](#4-b-langgraph-체크포인터-메모리)
  - [4-C. LangGraph 상태 이력 조회](#4-c-langgraph-상태-이력-조회)
- [Part 5. Human-in-the-loop](#part-5-human-in-the-loop)
- [Part 6. 최종 정리](#part-6-최종-정리)
- [실습 과제](#실습-과제)

---

## 한눈에 보는 차이

| | **LangChain (LCEL)** | **LangGraph** |
|---|---|---|
| 핵심 개념 | 파이프라인 (`A \| B \| C`) | 상태(State) + 노드(Node) + 엣지(Edge) |
| 흐름 구조 | 한 방향 DAG (**순환 불가**) | 그래프 (**순환·루프 가능**) |
| 중간 결과 | 다음 단계로 넘기면 사라짐 | 공유 State에 모두 남음 |
| 흐름 제어 | 체인 밖의 파이썬 코드(`if`, `for`) | 그래프 안의 **조건부 엣지** |
| 메모리 | 개발자가 직접 리스트·딕셔너리로 관리 | **Checkpointer + thread_id**로 자동 저장 |
| 중단/재개 | 불가 | **`interrupt()` → `Command(resume=...)`** |
| 잘 맞는 용도 | 단순·직선형 작업 | 에이전트, 반복 개선, 사람 승인 단계 |

두 프레임워크를 이해하는 가장 쉬운 비유는 다음과 같습니다.

- **LangChain은 컨베이어 벨트**입니다. 재료가 한쪽에서 들어가 각 공정을 한 번씩 거쳐 반대쪽으로 나옵니다. 벨트는 거꾸로 돌지 않고, 앞 공정의 결과물은 다음 공정에 넘겨지는 순간 형태가 바뀝니다.
- **LangGraph는 칠판이 있는 회의실**입니다. 모든 참석자(노드)가 같은 칠판(State)을 보고, 자기 차례에 필요한 칸만 고쳐 씁니다. 사회자(엣지)는 칠판 내용을 보고 다음 발언자를 정하며, 같은 사람을 다시 부를 수도 있습니다. 회의를 중간에 멈추고 칠판 사진을 찍어 두었다가(체크포인트) 나중에 이어서 할 수도 있습니다.

---

## 환경 설정

**1) 패키지 설치**

```bash
pip install -qU langchain langchain-openai langgraph grandalf
```

> Colab 셀에서는 앞에 `!`를 붙여 `!pip install ...`로 실행합니다.

| 패키지 | 역할 |
|---|---|
| `langchain` | LCEL, 프롬프트, 파서 등 체인 구성 요소 |
| `langchain-openai` | OpenAI 모델 연결 (`ChatOpenAI`) |
| `langgraph` | `StateGraph`, 체크포인터, `interrupt` |
| `grandalf` | LangChain 체인 구조를 ASCII 그림으로 출력 (`print_ascii()`) |

**2) API 키 설정**

Colab 왼쪽 사이드바의 🔑 **Secrets**에 `OPENAI_API_KEY`를 등록하고 *노트북 액세스*를 켭니다.

```python
import os

try:
    from google.colab import userdata          # Colab Secrets에서 키 읽기
    os.environ["OPENAI_API_KEY"] = userdata.get("OPENAI_API_KEY")
except Exception:
    import getpass                              # Colab이 아니거나 Secret이 없으면 직접 입력
    if not os.environ.get("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = getpass.getpass("OPENAI_API_KEY: ")

print("API 키 설정 완료")
```

**3) LLM 준비**

```python
from langchain_openai import ChatOpenAI

MODEL_NAME = "gpt-4o-mini"   # 사용 가능한 다른 모델명으로 바꿔도 됩니다
llm = ChatOpenAI(model=MODEL_NAME, temperature=0.7)

print(llm.invoke("한 문장으로 자기소개 해줘").content)
```

> `llm` 객체 하나를 **두 프레임워크가 함께** 사용합니다. 모델이 같으니 결과 차이는 구조 차이에서만 나옵니다.

**4) 공통 유틸리티**

```python
# 공통 유틸리티
import re
from IPython.display import Image, display

def show_graph(app):
    # LangGraph 그래프를 그림으로 출력 (실패하면 Mermaid 텍스트로 대신 출력)
    try:
        display(Image(app.get_graph().draw_mermaid_png()))
    except Exception as e:
        print(f"(PNG 렌더링 실패: {e.__class__.__name__}) → Mermaid 코드로 출력합니다")
        print(app.get_graph().draw_mermaid())

def parse_score(text: str) -> int:
    # '점수: 8' 같은 텍스트에서 첫 번째 숫자를 뽑아 냄
    m = re.search(r"\d+", text)
    return int(m.group()) if m else 0

def banner(title: str):
    print("\n" + "=" * 70 + f"\n{title}\n" + "=" * 70)
```

- `show_graph()`: LangGraph의 `compile()` 결과는 자기 구조를 알고 있어서 그림으로 그릴 수 있습니다. 이 함수를 Part 1~5에서 계속 씁니다.
- `parse_score()`: Part 3에서 평가 결과 텍스트(`점수: 8 ...`)에서 숫자만 뽑습니다.

---

## Part 1. 순차 처리

**시나리오**: 주제 → ① 핵심 키워드 3개 추출 → ② 키워드로 초보자용 설명 작성

단순한 직선 흐름이라 두 프레임워크 모두 구현할 수 있습니다. 차이는 **코드 양**과 **결과로 무엇이 돌아오는가**에서 납니다.

### 1-A. LangChain 파이프로 이어 붙이기

```python
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

keyword_prompt = ChatPromptTemplate.from_template(
    "'{topic}'의 핵심 키워드 3개를 쉼표로만 구분해서 나열해줘. 다른 말은 쓰지 마."
)
explain_prompt = ChatPromptTemplate.from_template(
    "다음 키워드를 모두 사용해서 초보자용 설명을 3문장으로 써줘.\n키워드: {keywords}"
)

keyword_chain = keyword_prompt | llm | StrOutputParser()

seq_chain = (
    {"keywords": keyword_chain}           # ① 키워드 추출 결과를 'keywords'로 넘김
    | explain_prompt | llm | StrOutputParser()  # ② 설명 생성
)

banner("LangChain 결과 (최종 문자열만 반환)")
lc_result = seq_chain.invoke({"topic": "도커 컨테이너"})
print("반환값이 문자열인가?", isinstance(lc_result, str))
print(lc_result)
```

**🔍 코드 해설**

- **`prompt | llm | StrOutputParser()`**: LCEL의 핵심 문법입니다. `|` 연산자는 *왼쪽의 출력을 오른쪽의 입력으로* 넘깁니다. 리눅스 셸의 파이프(`cat a | grep b`)와 같은 개념입니다.
- **`{"keywords": keyword_chain}`**: 딕셔너리를 체인 맨 앞에 두면 LangChain이 자동으로 `RunnableParallel`로 바꿉니다. 입력 `{"topic": ...}`을 받아 `keyword_chain`을 실행하고, 그 결과를 `keywords`라는 키에 담아 다음 단계로 넘깁니다.
- **⚠️ 비교 포인트: 입력이 사라진다.** 이 딕셔너리를 통과하면 원래 입력 `topic`은 **사라지고** `{"keywords": ...}`만 남습니다. 그래서 `explain_prompt`는 `{topic}`을 쓸 수 없습니다. 원래 입력을 계속 들고 가려면 `RunnablePassthrough.assign(keywords=...)`처럼 따로 장치를 넣어야 합니다.
- **반환값은 문자열 하나**입니다. 마지막 `StrOutputParser()`의 출력이 곧 체인 전체의 출력이고, 중간에 만든 키워드는 결과에 남지 않습니다.

```python
# 체인 구조 보기: 왼쪽에서 오른쪽으로 한 방향으로만 흐름
seq_chain.get_graph().print_ascii()
```

**실행 결과 (구조)**

```text
+-------------------------+  
| Parallel<keywords>Input |  
+-------------------------+  
              *              
              *              
              *              
  +--------------------+     
  | ChatPromptTemplate |     
  +--------------------+     
              *              
              *              
              *              
      +------------+         
      | ChatOpenAI |         
      +------------+         
              *              
              *              
              *              
    +-----------------+      
    | StrOutputParser |      
    +-----------------+      
              *              
              *              
              *              
  +--------------------+     
  | ChatPromptTemplate |     
  +--------------------+     
              *              
              *              
              *              
      +------------+         
      | ChatOpenAI |         
      +------------+         
              *              
              *              
              *              
    +-----------------+      
    | StrOutputParser |      
    +-----------------+      
              *              
              *              
              *              
 +-----------------------+   
 | StrOutputParserOutput |   
 +-----------------------+
```

> 위에서 아래로 **한 방향으로만** 흐르는 일직선입니다. 되돌아가는 화살표는 원리적으로 만들 수 없습니다. LCEL 체인은 DAG(방향성 비순환 그래프)이기 때문입니다.

### 1-B. LangGraph State와 노드와 엣지

```python
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# ① 공유 상태(State) 정의: 모든 노드가 같은 '칠판'을 읽고 씀
class SeqState(TypedDict):
    topic: str
    keywords: str
    explanation: str

# ② 노드 = State를 받아서 '바꿀 부분만' dict로 반환하는 함수
def extract_keywords(state: SeqState):
    kw = keyword_chain.invoke({"topic": state["topic"]})
    return {"keywords": kw}

def explain(state: SeqState):
    text = (explain_prompt | llm | StrOutputParser()).invoke({"keywords": state["keywords"]})
    return {"explanation": text}

# ③ 그래프 조립
builder = StateGraph(SeqState)
builder.add_node("extract_keywords", extract_keywords)
builder.add_node("explain", explain)
builder.add_edge(START, "extract_keywords")
builder.add_edge("extract_keywords", "explain")
builder.add_edge("explain", END)

seq_app = builder.compile()
show_graph(seq_app)
```

**🔍 코드 해설**

LangGraph 코드는 항상 **① State 정의 → ② 노드 함수 작성 → ③ 그래프 조립 → ④ compile** 네 단계로 짭니다.

- **① `class SeqState(TypedDict)`**: 그래프 전체가 공유하는 **데이터 칠판**입니다. 어떤 값이 오가는지(`topic`, `keywords`, `explanation`)가 코드 맨 위에 명시적으로 드러납니다. LangChain에서는 이 정보가 딕셔너리 키 속에 흩어져 있었습니다.
- **② 노드 함수 규칙**: 노드는 `state`를 **받아서**, **바꾸고 싶은 키만 담은 dict를 반환**합니다.
  - `extract_keywords`는 `{"keywords": kw}`만 반환합니다. 그래도 `topic`은 지워지지 않습니다. LangGraph가 반환값을 기존 State에 **병합(update)** 하기 때문입니다.
  - 1-A에서 입력이 사라지던 문제가 여기서는 생기지 않습니다.
- **노드 안에서 LangChain 체인을 그대로 씁니다** (`keyword_chain.invoke(...)`). 둘은 경쟁 관계가 아니라 **LangGraph가 흐름을 맡고, LangChain이 각 단계의 LLM 호출을 맡는** 계층 관계입니다.
- **③ `add_node` / `add_edge`**: 노드를 등록하고 실행 순서를 화살표로 연결합니다. `START`와 `END`는 LangGraph가 제공하는 특수 노드로, 그래프의 입구와 출구입니다.
- **④ `compile()`**: 설계도(`builder`)를 실행 가능한 앱(`seq_app`)으로 만듭니다. 컴파일된 앱은 LangChain의 Runnable과 똑같이 `invoke`, `stream`을 쓸 수 있습니다. 체크포인터 같은 실행 옵션도 이 단계에서 붙입니다(Part 4).

**그래프 구조**

```mermaid
graph TD;
	__start__([__start__]):::first
	extract_keywords(extract_keywords)
	explain(explain)
	__end__([__end__]):::last
	__start__ --> extract_keywords;
	extract_keywords --> explain;
	explain --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

```python
banner("LangGraph 결과 (최종 State 전체를 반환)")
lg_result = seq_app.invoke({"topic": "도커 컨테이너"})
print("반환 타입:", type(lg_result).__name__)
for k, v in lg_result.items():
    print(f"[{k}]\n{v}\n")
```

**🔍 코드 해설**

- **반환 타입이 `dict`** 입니다. 최종 State 전체(`topic`, `keywords`, `explanation`)가 돌아오기 때문에 중간 결과인 키워드도 확인할 수 있습니다.
- 1-A의 반환값은 `str` 하나였습니다. **이 반환값의 차이가 두 프레임워크의 설계 철학 차이**를 그대로 보여 줍니다. LangChain은 *변환 파이프라인*이고, LangGraph는 *상태 기계(state machine)* 입니다.

**✅ Part 1 정리**

| | LangChain | LangGraph |
|---|---|---|
| 코드 양 | **짧다** (한 줄 파이프) | 길다 (State·노드·엣지 정의) |
| 원래 입력 | 딕셔너리 단계를 지나면 사라짐 | State에 계속 남음 |
| 반환값 | 최종 문자열 | **State 전체** |
| 결론 | 단순한 직선 흐름이면 LangChain으로 충분 | 중간 결과를 계속 들고 다녀야 하면 LangGraph |

---

## Part 2. 조건 분기

**시나리오**: 고객 문의 → 분류(`refund` / `tech` / `general`) → 분류별 담당자가 답변

```python
# 두 방식에서 같이 쓰는 프롬프트와 체인
classify_prompt = ChatPromptTemplate.from_template(
    "고객 문의를 refund(환불/결제), tech(기술/오류), general(기타) 중 하나로 분류해.\n"
    "반드시 영어 단어 하나만 출력해.\n문의: {question}"
)

def normalize_category(text: str) -> str:
    text = text.lower()
    for c in ("refund", "tech", "general"):
        if c in text:
            return c
    return "general"

classify_chain = classify_prompt | llm | StrOutputParser() | normalize_category

refund_chain  = ChatPromptTemplate.from_template("당신은 환불 담당자입니다. 환불 절차를 2문장으로 안내하세요.\n문의: {question}") | llm | StrOutputParser()
tech_chain    = ChatPromptTemplate.from_template("당신은 기술지원 엔지니어입니다. 해결 단계를 2문장으로 안내하세요.\n문의: {question}") | llm | StrOutputParser()
general_chain = ChatPromptTemplate.from_template("당신은 친절한 상담원입니다. 2문장으로 답하세요.\n문의: {question}") | llm | StrOutputParser()

questions = [
    "어제 결제한 강의를 취소하고 돈을 돌려받고 싶어요.",
    "앱을 실행하면 계속 오류 코드 500이 떠요.",
    "주말에도 상담이 가능한가요?",
]
```

**🔍 코드 해설**

- 분류 체인과 담당자별 답변 체인 3개는 **두 방식에서 똑같이 재사용**합니다. 비교 대상은 *"분류 결과를 보고 어디로 보낼지"* 를 정하는 부분뿐입니다.
- **`| normalize_category`**: 일반 파이썬 함수를 `|` 뒤에 두면 LangChain이 자동으로 `RunnableLambda`로 감쌉니다. LLM이 `"Refund."`처럼 답해도 `"refund"`로 정리해 줍니다.

### 2-A. LangChain RunnableBranch

```python
from langchain_core.runnables import RunnableBranch, RunnablePassthrough

branch = RunnableBranch(
    (lambda x: x["category"] == "refund", refund_chain),
    (lambda x: x["category"] == "tech",   tech_chain),
    general_chain,                                   # 기본값
)
router_chain = RunnablePassthrough.assign(category=classify_chain) | branch

banner("LangChain RunnableBranch")
for q in questions:
    print(f"Q: {q}\nA: {router_chain.invoke({'question': q})}\n")
```

**🔍 코드 해설**

- **`RunnablePassthrough.assign(category=classify_chain)`**: 입력 `{"question": ...}`은 **그대로 두고** `category` 키를 추가합니다. 결과는 `{"question": ..., "category": "refund"}`입니다. Part 1-A에서 입력이 사라지던 문제를 피하려고 이 장치를 썼습니다.
- **`RunnableBranch((조건, 체인), (조건, 체인), 기본체인)`**: 위에서부터 조건을 하나씩 검사해서 처음으로 `True`가 되는 체인을 실행합니다. 파이썬의 `if / elif / else`와 같습니다.
- **⚠️ 비교 포인트 1: 경로 정보가 사라진다.** `router_chain.invoke()`의 반환값은 답변 문자열뿐입니다. 어느 분기로 갔는지(`category`)는 결과에 남지 않습니다. 로그를 남기려면 체인을 또 고쳐야 합니다.
- **⚠️ 비교 포인트 2: 조건이 람다 안에 숨는다.** 분기 조건이 `lambda` 안에 들어 있어서 코드를 실행하지 않고는 구조를 알 수 없습니다.

```python
# 구조를 그려 보면 분기가 'Branch'라는 상자 하나로만 보임
router_chain.get_graph().print_ascii()
```

**실행 결과 (구조)**

```text
             +-------------------------+           
             | Parallel<category>Input |           
             +-------------------------+           
                  ***            ***               
                **                  ***            
              **                       **          
+--------------------+                   **        
| ChatPromptTemplate |                    *        
+--------------------+                    *        
           *                              *        
           *                              *        
           *                              *        
    +------------+                        *        
    | ChatOpenAI |                        *        
    +------------+                        *        
           *                              *        
           *                              *        
           *                              *        
  +-----------------+                     *        
  | StrOutputParser |                     *        
  +-----------------+                     *        
           *                              *        
           *                              *        
           *                              *        
+--------------------+            +-------------+  
| normalize_category |            | Passthrough |  
+--------------------+            +-------------+  
                  ***            ***               
                     **        **                  
                       **    **                    
            +--------------------------+           
            | Parallel<category>Output |           
            +--------------------------+           
                          *                        
                          *                        
                          *                        
                     +--------+                    
                     | Branch |                    
                     +--------+                    
                          *                        
                          *                        
                          *                        
                  +--------------+                 
                  | BranchOutput |                 
                  +--------------+
```

> 분기 세 갈래가 **`Branch`라는 상자 하나로 가려져** 있습니다. 어떤 담당자 체인이 있는지 그림만 봐서는 알 수 없습니다.

### 2-B. LangGraph 조건부 엣지

```python
from typing import Literal

class RouteState(TypedDict):
    question: str
    category: str
    answer: str

def classify(state: RouteState):
    return {"category": classify_chain.invoke({"question": state["question"]})}

def refund_agent(state: RouteState):
    return {"answer": refund_chain.invoke({"question": state["question"]})}

def tech_agent(state: RouteState):
    return {"answer": tech_chain.invoke({"question": state["question"]})}

def general_agent(state: RouteState):
    return {"answer": general_chain.invoke({"question": state["question"]})}

# 라우팅 함수: State를 보고 '다음에 갈 노드 이름'을 반환
def route(state: RouteState) -> Literal["refund_agent", "tech_agent", "general_agent"]:
    return f"{state['category']}_agent"

builder = StateGraph(RouteState)
builder.add_node("classify", classify)
builder.add_node("refund_agent", refund_agent)
builder.add_node("tech_agent", tech_agent)
builder.add_node("general_agent", general_agent)

builder.add_edge(START, "classify")
builder.add_conditional_edges("classify", route)   # ← 분기가 그래프에 그대로 드러남
for n in ("refund_agent", "tech_agent", "general_agent"):
    builder.add_edge(n, END)

route_app = builder.compile()
show_graph(route_app)
```

**🔍 코드 해설**

- **`classify` 노드가 `{"category": ...}`를 State에 기록**합니다. 분기 결과가 State에 남기 때문에 나중에 꺼내 볼 수 있습니다.
- **라우팅 함수 `route(state)`**: State를 보고 **다음에 실행할 노드 이름(문자열)** 을 반환합니다. 노드처럼 State를 *바꾸는* 함수가 아니라 *방향만 정하는* 함수라는 점에 주의하세요.
- **`-> Literal["refund_agent", "tech_agent", "general_agent"]`**: 반환 타입 힌트는 장식이 아닙니다. LangGraph는 이 `Literal`을 읽어서 **갈 수 있는 경로를 미리 알아내고**, 아래 그림에 세 갈래 화살표를 그립니다. 타입 힌트를 빼면 그래프 그림에서 경로가 정확히 표시되지 않습니다.
- **`add_conditional_edges("classify", route)`**: "`classify`가 끝나면 `route()`를 호출해서 다음 노드를 정하라"는 뜻입니다. LangChain의 `RunnableBranch`가 하던 일을 **그래프의 엣지**가 맡습니다.

**그래프 구조**

```mermaid
graph TD;
	__start__([__start__]):::first
	classify(classify)
	refund_agent(refund_agent)
	tech_agent(tech_agent)
	general_agent(general_agent)
	__end__([__end__]):::last
	__start__ --> classify;
	classify -.-> general_agent;
	classify -.-> refund_agent;
	classify -.-> tech_agent;
	general_agent --> __end__;
	refund_agent --> __end__;
	tech_agent --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

> 점선 화살표가 **조건부 엣지**입니다. 2-A의 `Branch` 상자와 달리 세 담당자 노드가 모두 드러납니다.

```python
banner("LangGraph 조건부 엣지")
for q in questions:
    r = route_app.invoke({"question": q})
    print(f"Q: {r['question']}\n  → 분류: {r['category']}\nA: {r['answer']}\n")
```

- 결과 dict에서 `r['category']`로 **어느 경로를 탔는지** 바로 확인할 수 있습니다. 2-A에서는 불가능했던 일입니다.

**✅ Part 2 정리**

| | LangChain `RunnableBranch` | LangGraph 조건부 엣지 |
|---|---|---|
| 분기 조건 위치 | `lambda` 안에 숨어 있음 | 이름 있는 라우팅 함수 |
| 분기 결과 | 반환값에 남지 않음 | State에 `category`로 남음 |
| 구조 시각화 | `Branch` 상자 하나 | 모든 경로가 그림에 표시 |
| 분기 추가 | 튜플을 하나 더 넣음 | 노드 추가 + `Literal`에 이름 추가 |

---

## Part 3. 반복 루프

> ⭐ **두 프레임워크의 차이가 가장 크게 드러나는 파트입니다.**

**시나리오**: 제품 홍보 문구 작성 → 깐깐한 디렉터가 10점 만점으로 평가 → 기준점 미만이면 **피드백을 반영해 다시 작성** (최대 3회)

```text
 작성 ──▶ 평가 ──▶ (점수 ≥ 기준?) ──Yes──▶ 종료
   ▲                    │
   └───────No───────────┘      ← 이 '되돌아가는 화살표'가 핵심
```

```python
PRODUCT   = "AI가 일정을 자동으로 정리해 주는 대학생용 플래너 앱"
THRESHOLD = 9    # 일부러 높게 잡아서 루프가 돌게 함
MAX_ITER  = 3

write_prompt = ChatPromptTemplate.from_template(
    "다음 제품의 홍보 문구를 2문장으로 써줘.\n제품: {product}\n"
    "이전 피드백(있으면 반드시 반영): {feedback}"
)
review_prompt = ChatPromptTemplate.from_template(
    "너는 매우 깐깐한 마케팅 디렉터야. 아래 홍보 문구를 10점 만점으로 엄격하게 평가해.\n"
    "첫 줄은 반드시 '점수: N' 형식으로 쓰고, 둘째 줄부터 구체적인 개선 피드백을 써.\n\n문구: {draft}"
)
write_chain  = write_prompt  | llm | StrOutputParser()
review_chain = review_prompt | llm | StrOutputParser()
```

**🔍 코드 해설**

- **`THRESHOLD = 9`**: 일부러 높게 잡았습니다. 실제 LLM은 첫 문구에 7~8점을 주는 경우가 많아서, 이 값이면 루프가 2~3회 돕니다. 시연할 때 루프가 너무 빨리 끝나면 이 값을 올리세요.
- **`write_prompt`의 `{feedback}`**: 첫 회차에는 `"없음"`, 이후에는 디렉터의 평가가 들어갑니다. **이전 회차의 출력이 다음 회차의 입력이 되는 구조**인데, 바로 이것이 체인으로는 표현할 수 없는 순환입니다.
- 작성 체인과 평가 체인은 두 방식에서 똑같이 씁니다.

### 3-A. LangChain 바깥 for 루프

```python
def langchain_refine(product: str):
    feedback, history = "없음", []
    for i in range(1, MAX_ITER + 1):          # ← 흐름 제어가 체인 '밖'의 파이썬 코드에 있음
        draft  = write_chain.invoke({"product": product, "feedback": feedback})
        review = review_chain.invoke({"draft": draft})
        score  = parse_score(review)
        history.append({"iteration": i, "score": score, "draft": draft})
        print(f"[{i}회차] 점수 {score}\n  문구: {draft}\n")
        if score >= THRESHOLD:
            break
        feedback = review                      # 상태도 지역 변수로 직접 관리
    return draft, history

banner("LangChain + 파이썬 for 루프")
final_draft, lc_history = langchain_refine(PRODUCT)
print("최종 문구:", final_draft)
```

**🔍 코드 해설**

- **⚠️ 비교 포인트 1: 흐름 제어가 체인 밖에 있다.** `for`, `if ... break`, `feedback = review`가 모두 **일반 파이썬 코드**입니다. `write_chain`과 `review_chain`은 한 번씩 호출되는 부품일 뿐이고, 루프를 아는 것은 `langchain_refine()` 함수입니다.
- **⚠️ 비교 포인트 2: 상태가 지역 변수에 흩어져 있다.** `feedback`, `history`, `draft`, `score`가 함수의 지역 변수입니다. 함수가 끝나면 사라지고, 실행 도중에는 바깥에서 들여다볼 수 없습니다.
- **⚠️ 비교 포인트 3: 중간에 실패하면 처음부터 다시.** 2회차 평가 중에 네트워크 오류가 나면 1회차 결과도 함께 잃습니다. 이어서 실행할 방법이 없습니다.
- 그래서 이 코드는 *루프를 가진 체인*이 아니라 **체인을 여러 번 부르는 파이썬 프로그램**입니다. `langchain_refine` 전체를 `get_graph()`로 그릴 수도 없습니다.

### 3-B. LangGraph 순환 엣지

```python
from typing import Annotated
import operator

class LoopState(TypedDict):
    product: str
    draft: str
    feedback: str
    score: int
    iteration: int
    history: Annotated[list, operator.add]   # ← 리듀서: 덮어쓰지 않고 '누적'

def write_node(state: LoopState):
    draft = write_chain.invoke({"product": state["product"], "feedback": state["feedback"]})
    return {"draft": draft, "iteration": state["iteration"] + 1}

def review_node(state: LoopState):
    review = review_chain.invoke({"draft": state["draft"]})
    score = parse_score(review)
    return {
        "score": score,
        "feedback": review,
        "history": [{"iteration": state["iteration"], "score": score, "draft": state["draft"]}],
    }

def should_continue(state: LoopState) -> Literal["write", "__end__"]:
    if state["score"] >= THRESHOLD or state["iteration"] >= MAX_ITER:
        return END
    return "write"                            # ← 이전 노드로 되돌아가는 순환

loop_builder = StateGraph(LoopState)
loop_builder.add_node("write", write_node)
loop_builder.add_node("review", review_node)
loop_builder.add_edge(START, "write")
loop_builder.add_edge("write", "review")
loop_builder.add_conditional_edges("review", should_continue)

loop_app = loop_builder.compile()
show_graph(loop_app)    # review → write 로 되돌아가는 점선 화살표 확인!
```

**🔍 코드 해설**

- **`history: Annotated[list, operator.add]`** ← 이 파트에서 가장 중요한 한 줄입니다.
  - 일반 키(`draft`, `score` 등)는 노드가 값을 반환하면 **덮어쓰기**됩니다.
  - `Annotated[타입, 리듀서]`로 선언한 키는 **리듀서 함수로 합쳐집니다.** `operator.add`는 리스트 덧셈이므로 `기존 리스트 + 새 리스트`, 즉 **누적**이 됩니다.
  - 그래서 `review_node`가 `{"history": [이번 회차 기록]}`처럼 **한 건만** 반환해도 회차가 쌓입니다. 3-A에서 `history.append()`로 직접 하던 일을 State 정의가 대신합니다.
- **`write_node`의 `"iteration": state["iteration"] + 1`**: 회차 수도 State에 저장합니다. 반복 횟수 제한(`MAX_ITER`)을 그래프가 스스로 판단할 수 있게 됩니다.
- **`should_continue()`가 `"write"`를 반환하는 순간이 순환**입니다. `review → write`로 **이전 노드로 되돌아가는 엣지**가 생깁니다. LCEL에서는 원리적으로 만들 수 없는 구조입니다.
- **`-> Literal["write", "__end__"]`**: `END` 상수의 실제 값이 `"__end__"`라서 타입 힌트에는 문자열로 적습니다. 함수 안에서는 `return END`로 씁니다.
- **`add_conditional_edges("review", should_continue)`**: 종료 조건이 3-A의 `if ... break`에서 **그래프의 엣지**로 옮겨 왔습니다.

**그래프 구조**

```mermaid
graph TD;
	__start__([__start__]):::first
	write(write)
	review(review)
	__end__([__end__]):::last
	__start__ --> write;
	review -.-> __end__;
	review -.-> write;
	write --> review;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

> `review -.-> write` 점선이 **되돌아가는 화살표**입니다. 위의 텍스트 다이어그램과 같은 구조가 코드에서 그대로 나왔습니다.

```python
banner("LangGraph 순환 그래프 (노드 단위 스트리밍)")
init = {"product": PRODUCT, "feedback": "없음", "iteration": 0, "history": []}

# stream_mode="updates": 각 노드가 State를 어떻게 바꿨는지 실시간으로 확인
for chunk in loop_app.stream(init, stream_mode="updates"):
    for node, update in chunk.items():
        if node == "write":
            print(f"✍️  [write]  {update['iteration']}회차 작성\n    {update['draft']}")
        else:
            print(f"🧐 [review] 점수 {update['score']}\n")
```

**🔍 코드 해설**

- **`stream(..., stream_mode="updates")`**: 노드 하나가 끝날 때마다 `{노드이름: 그 노드가 반환한 dict}`를 내보냅니다. 루프가 몇 회차인지, 점수가 어떻게 바뀌는지 **실행 중에 실시간으로** 볼 수 있습니다.
- 3-A에서 같은 정보를 보려면 함수 안에 `print`를 직접 넣어야 했습니다. LangGraph는 **노드 경계를 프레임워크가 알기 때문에** 별도 코드 없이 단계별 출력을 줍니다.
- `stream_mode="values"`로 바꾸면 매 단계의 **State 전체**가 나옵니다. 두 모드를 비교해 보는 것도 좋은 실습입니다.

```python
# invoke로 실행하면 최종 State 안에 전체 이력이 누적되어 있음
result = loop_app.invoke(init)
print(f"총 {result['iteration']}회 작성, 최종 점수 {result['score']}")
for h in result["history"]:
    print(f"  {h['iteration']}회차: {h['score']}점")
```

- `invoke`의 결과에는 **누적된 `history`** 가 들어 있습니다. 3-A처럼 별도 반환값을 설계하지 않아도 됩니다.

**✅ Part 3 정리**

| | LangChain + `for` | LangGraph |
|---|---|---|
| 루프 위치 | 체인 **밖** (파이썬) | 그래프 **안** (순환 엣지) |
| 종료 조건 | `if ... break` | 조건부 엣지 함수 `should_continue` |
| 이력 관리 | 지역 변수 `history.append` | State 리듀서 `Annotated[list, operator.add]` |
| 진행 상황 확인 | `print` 직접 삽입 | `stream_mode="updates"` |
| 시각화 | 불가 | 순환 구조가 그림에 표시 |
| 무한 루프 방지 | 직접 구현 | 기본 `recursion_limit`(25 스텝)이 안전장치 |

> 🔑 **ReAct 에이전트**(생각 → 도구 호출 → 관찰 → 다시 생각)가 바로 이 루프 구조입니다. `write`를 "LLM이 생각", `review`를 "도구 실행"으로 바꾸면 에이전트가 됩니다. LangGraph가 에이전트 프레임워크로 쓰이는 이유입니다.

---

## Part 4. 메모리와 상태 이력

**시나리오**: 대화를 기억하는 튜터 챗봇. 학생 A와 학생 B의 대화를 **따로** 기억해야 합니다.

### 4-A. LangChain 수동 메모리

```python
from langchain_core.prompts import MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

chat_prompt = ChatPromptTemplate.from_messages([
    ("system", "너는 친절한 프로그래밍 튜터야. 짧게 답해."),
    MessagesPlaceholder("history"),
    ("human", "{input}"),
])
chat_chain = chat_prompt | llm | StrOutputParser()

store = {}   # ← 사용자별 기록 저장소를 직접 만들어야 함

def lc_chat(user_id: str, text: str) -> str:
    history = store.setdefault(user_id, [])
    answer = chat_chain.invoke({"history": history, "input": text})
    history.extend([HumanMessage(text), AIMessage(answer)])   # ← 저장도 직접
    return answer

banner("LangChain 수동 메모리")
print("A:", lc_chat("student-A", "안녕, 내 이름은 철수고 파이썬을 배우는 중이야."))
print("A:", lc_chat("student-A", "내 이름이랑 배우는 언어가 뭐라고 했지?"))
print("B:", lc_chat("student-B", "내 이름이 뭐라고 했지?"))
print("\n저장된 메시지 수:", {k: len(v) for k, v in store.items()})
```

**🔍 코드 해설**

- **`MessagesPlaceholder("history")`**: 프롬프트 안에 **메시지 리스트가 통째로 들어갈 자리**를 만듭니다. 이전 대화를 여기에 끼워 넣어야 LLM이 맥락을 압니다. LLM 자체는 아무것도 기억하지 못하기 때문입니다.
- **⚠️ 비교 포인트: 메모리의 모든 단계를 직접 구현한다.**
  1. **저장소**: `store = {}` 딕셔너리를 직접 만듭니다.
  2. **사용자 구분**: `store.setdefault(user_id, [])`로 사용자별 리스트를 직접 나눕니다.
  3. **불러오기**: 매번 `history`를 체인 입력으로 직접 넘깁니다.
  4. **저장하기**: 답변이 끝나면 `history.extend([...])`로 직접 추가합니다. 이 줄을 빠뜨리면 챗봇은 바로 기억을 잃습니다.
  5. **영속화**: 노트북을 재시작하면 `store`는 사라집니다. DB에 저장하려면 그 코드도 직접 써야 합니다.

### 4-B. LangGraph 체크포인터 메모리

```python
from langgraph.graph import MessagesState          # messages 필드 + 자동 누적 리듀서 내장
from langgraph.checkpoint.memory import MemorySaver

def tutor(state: MessagesState):
    system = SystemMessage("너는 친절한 프로그래밍 튜터야. 짧게 답해.")
    return {"messages": [llm.invoke([system] + state["messages"])]}

builder = StateGraph(MessagesState)
builder.add_node("tutor", tutor)
builder.add_edge(START, "tutor")
builder.add_edge("tutor", END)

memory_app = builder.compile(checkpointer=MemorySaver())   # ← 이 한 줄이 핵심

cfg_a = {"configurable": {"thread_id": "student-A"}}
cfg_b = {"configurable": {"thread_id": "student-B"}}

def lg_chat(cfg, text):
    out = memory_app.invoke({"messages": [HumanMessage(text)]}, cfg)   # 새 메시지만 넘김
    return out["messages"][-1].content

banner("LangGraph Checkpointer 메모리")
print("A:", lg_chat(cfg_a, "안녕, 내 이름은 철수고 파이썬을 배우는 중이야."))
print("A:", lg_chat(cfg_a, "내 이름이랑 배우는 언어가 뭐라고 했지?"))
print("B:", lg_chat(cfg_b, "내 이름이 뭐라고 했지?"))
```

**🔍 코드 해설**

- **`MessagesState`**: LangGraph가 미리 만들어 둔 State입니다. 내부는 `messages: Annotated[list, add_messages]`입니다. Part 3의 `operator.add`처럼 **리듀서가 붙어 있어서** 노드가 새 메시지를 반환하면 기존 대화에 자동으로 이어 붙습니다.
- **`tutor` 노드는 새 AI 메시지 하나만 반환**합니다. `history.extend()` 같은 저장 코드가 없습니다.
- **`compile(checkpointer=MemorySaver())`** ← 이 한 줄이 4-A의 저장소·불러오기·저장하기를 모두 대신합니다. 체크포인터는 **노드가 실행될 때마다 State 전체를 자동으로 저장**합니다.
- **`{"configurable": {"thread_id": "student-A"}}`**: 대화방 번호입니다. 같은 `thread_id`로 호출하면 저장된 State를 **자동으로 불러와서** 이어서 실행합니다. 4-A의 `user_id`별 딕셔너리 관리가 이 설정 하나로 끝납니다.
- **`lg_chat()`은 새 메시지 하나만 넘깁니다.** 이전 대화를 넘기지 않아도 체크포인터가 불러온 기존 `messages`에 리듀서가 새 메시지를 이어 붙입니다.
- 실행해 보면 학생 B는 이름을 모릅니다. 학생 A와 `thread_id`가 달라서 State가 분리되어 있기 때문입니다.

```python
# 저장된 상태를 언제든 꺼내 볼 수 있음
snap = memory_app.get_state(cfg_a)
print("student-A 저장 메시지 수:", len(snap.values["messages"]))
for m in snap.values["messages"]:
    print(f"  [{m.type:5}] {m.content[:60]}")
```

- **`get_state(config)`**: 해당 `thread_id`의 **현재 저장된 State**를 꺼냅니다. 4-A에서는 `store` 딕셔너리를 직접 들여다봐야 했지만, 여기서는 표준 API로 조회합니다.

### 4-C. LangGraph 상태 이력 조회

Part 3의 루프 그래프에 체크포인터를 붙이면 **회차별 상태를 모두** 되돌아볼 수 있습니다.

```python
loop_app_mem = loop_builder.compile(checkpointer=MemorySaver())   # 같은 builder 재사용
cfg_loop = {"configurable": {"thread_id": "copy-1"}}
loop_app_mem.invoke(init, cfg_loop)

banner("체크포인트 이력 (최신 → 과거)")
for s in loop_app_mem.get_state_history(cfg_loop):
    v = s.values
    print(f"step={s.metadata.get('step'):>2} | 다음 노드={s.next} | 회차={v.get('iteration')} | 점수={v.get('score')}")
```

**🔍 코드 해설**

- **`loop_builder.compile(checkpointer=...)`**: Part 3에서 만든 설계도를 **그대로 재사용**합니다. 그래프 코드는 한 줄도 고치지 않고 실행 옵션만 바꿨습니다.
- **`get_state_history(config)`**: 체크포인터가 저장한 **모든 스냅샷**을 최신 순으로 돌려줍니다. 노드가 하나 실행될 때마다 스냅샷이 하나씩 쌓입니다.
- **`s.next`**: 그 시점에 **다음으로 실행될 노드**입니다. `()`이면 그래프가 끝난 상태입니다.

**실행 결과 예시** (가짜 LLM으로 점수를 5 → 7 → 9로 고정해서 실행한 결과)

```text
step= 6 | 다음 노드=() | 회차=3 | 점수=9
step= 5 | 다음 노드=('review',) | 회차=3 | 점수=7
step= 4 | 다음 노드=('write',) | 회차=2 | 점수=7
step= 3 | 다음 노드=('review',) | 회차=2 | 점수=5
step= 2 | 다음 노드=('write',) | 회차=1 | 점수=5
step= 1 | 다음 노드=('review',) | 회차=1 | 점수=None
step= 0 | 다음 노드=('write',) | 회차=0 | 점수=None
step=-1 | 다음 노드=('__start__',) | 회차=None | 점수=None
```

> 아래에서 위로 읽으면 `write → review → write → review → write → review` 순서로 **루프가 세 번 돈 과정이 그대로 기록**되어 있습니다.
> 과거 스냅샷의 `s.config`를 넣어 다시 `invoke`하면 **그 시점부터 다시 실행(time travel)** 할 수도 있습니다. 예를 들어 2회차부터 다른 피드백으로 갈라져 나가게 할 수 있습니다.
> 운영 환경에서는 `MemorySaver`(메모리) 대신 `SqliteSaver`, `PostgresSaver`를 쓰면 서버를 재시작해도 상태가 유지됩니다.

**✅ Part 4 정리**

| | LangChain | LangGraph |
|---|---|---|
| 저장소 | `store = {}` 직접 생성 | `checkpointer=MemorySaver()` |
| 사용자 구분 | `user_id`별 딕셔너리 직접 관리 | `thread_id` 설정 |
| 대화 누적 | `history.extend()` 직접 호출 | `add_messages` 리듀서가 자동 처리 |
| 상태 조회 | 딕셔너리 직접 확인 | `get_state()` |
| 과거 이력 | 없음 | `get_state_history()`, time travel |

---

## Part 5. Human-in-the-loop

> ⭐ **LangGraph에서만 가능한 기능입니다.**

**시나리오**: AI가 홍보 문구 작성 → **사람이 승인 또는 거절** → 거절하면 피드백을 반영해 재작성 → 승인하면 게시

**LangChain에서는?**
체인 중간에 `input()`을 넣으면 **프로세스가 그 자리에서 멈춘 채로** 기다립니다. 웹 서비스에서 담당자가 내일 승인한다면, 그동안 서버 프로세스를 계속 붙잡고 있어야 합니다. 현실적으로 불가능합니다. LangChain에는 **"상태를 저장하고 일단 끝냈다가, 나중에 이어서 실행"** 하는 개념이 없습니다.

**LangGraph에서는?**
`interrupt()`를 만나면 상태를 체크포인터에 저장하고 실행을 **종료**합니다. 나중에 같은 `thread_id`로 `Command(resume=...)`를 보내면 **멈춘 지점부터** 이어서 실행합니다.

```python
from langgraph.types import interrupt, Command

class HitlState(TypedDict):
    product: str
    draft: str
    feedback: str
    approved: bool

def draft_node(state: HitlState):
    return {"draft": write_chain.invoke({"product": state["product"], "feedback": state["feedback"]})}

def human_review(state: HitlState):
    # ⏸️ 여기서 그래프가 멈추고, 아래 dict가 호출한 쪽으로 전달됨
    decision = interrupt({"question": "이 문구를 승인할까요?", "draft": state["draft"]})
    # ▶️ Command(resume=값)으로 재개하면 그 값이 decision에 들어옴
    if decision.get("approved"):
        return {"approved": True}
    return {"approved": False, "feedback": decision.get("feedback", "")}

def publish(state: HitlState):
    print(f"📢 게시 완료: {state['draft']}")
    return {}

def after_review(state: HitlState) -> Literal["publish", "draft"]:
    return "publish" if state["approved"] else "draft"

builder = StateGraph(HitlState)
builder.add_node("draft", draft_node)
builder.add_node("human_review", human_review)
builder.add_node("publish", publish)
builder.add_edge(START, "draft")
builder.add_edge("draft", "human_review")
builder.add_conditional_edges("human_review", after_review)
builder.add_edge("publish", END)

hitl_app = builder.compile(checkpointer=MemorySaver())   # interrupt에는 checkpointer가 필수
show_graph(hitl_app)
```

**🔍 코드 해설**

- **`interrupt(값)`** ← 이 파트의 핵심입니다.
  - 실행이 이 줄에 오면 그래프는 **현재 State를 저장하고 `invoke()`를 반환**합니다. 프로세스가 기다리지 않고 **끝납니다.**
  - 괄호 안의 값(`{"question": ..., "draft": ...}`)은 호출한 쪽에 전달됩니다. 웹 서비스라면 이 값을 승인 화면에 보여 주면 됩니다.
- **`decision = interrupt(...)`의 반환값**: 나중에 `Command(resume=X)`로 재개하면 **`X`가 `decision`에 들어옵니다.** 그래서 `interrupt()`는 "사람에게 묻고 답을 받는 함수"처럼 읽힙니다.
- **⚠️ 재개할 때 노드는 처음부터 다시 실행됩니다.** `human_review` 함수의 첫 줄부터 다시 실행되며, 이번에는 `interrupt()`가 멈추지 않고 resume 값을 반환합니다. 그래서 `interrupt()` **앞에** API 호출이나 DB 쓰기처럼 두 번 실행되면 안 되는 코드를 두지 않아야 합니다.
- **`compile(checkpointer=MemorySaver())`가 꼭 필요**합니다. 체크포인터가 없어도 `interrupt()`에서 멈추기는 하지만, 멈춘 상태가 저장되지 않아서 `Command(resume=...)`로 **이어서 실행할 수 없습니다.**
- **`after_review`**: 승인이면 `publish`로, 거절이면 `draft`로 돌아갑니다. Part 3의 **순환**과 Part 5의 **중단**이 한 그래프 안에서 함께 동작합니다.

**그래프 구조**

```mermaid
graph TD;
	__start__([__start__]):::first
	draft(draft)
	human_review(human_review)
	publish(publish)
	__end__([__end__]):::last
	__start__ --> draft;
	draft --> human_review;
	human_review -.-> draft;
	human_review -.-> publish;
	publish --> __end__;
	classDef default fill:#f2f0ff,line-height:1.2
	classDef first fill-opacity:0
	classDef last fill:#bfb6fc
```

```python
def print_pending(app, cfg):
    st = app.get_state(cfg)
    if st.next:   # 아직 실행할 노드가 남아 있으면 '멈춘' 상태
        payload = st.tasks[0].interrupts[0].value
        print(f"⏸️  멈춘 위치: {st.next}\n   질문: {payload['question']}\n   초안: {payload['draft']}")
    else:
        print("✅ 그래프 실행 완료")

cfg_h = {"configurable": {"thread_id": "hitl-1"}}

banner("① 최초 실행 → human_review에서 멈춤")
hitl_app.invoke({"product": PRODUCT, "feedback": "없음", "approved": False}, cfg_h)
print_pending(hitl_app, cfg_h)
```

**🔍 코드 해설**

- **`st.next`가 비어 있지 않으면 멈춘 상태**입니다. 이 예제에서는 `('human_review',)`가 나옵니다.
- **`st.tasks[0].interrupts[0].value`**: `interrupt()`에 넘긴 값을 꺼냅니다. 실제 서비스에서는 이 값으로 승인 요청 화면을 만들면 됩니다.
- **①의 `invoke()`는 `human_review`에서 멈춘 뒤 바로 반환됩니다.** 프로그램이 멈춰서 기다리지 않고 다음 셀을 실행할 수 있습니다. 이것이 LangChain의 `input()`과 결정적으로 다른 점입니다.

```python
banner("② (시간이 흐른 뒤) 사람이 '거절 + 피드백'으로 재개")
hitl_app.invoke(
    Command(resume={"approved": False, "feedback": "20대 대학생 말투로, 더 유머러스하게 바꿔줘"}),
    cfg_h,
)
print_pending(hitl_app, cfg_h)    # draft를 다시 실행한 뒤 또 멈춤
```

**🔍 코드 해설**

- **`Command(resume={...})`**: 첫 번째 인자로 *새 입력* 대신 **재개 명령**을 넘깁니다. 같은 `cfg_h`(같은 `thread_id`)를 써야 멈춘 그래프를 찾아 이어서 실행합니다.
- 실행 흐름: `human_review` 재개 → 거절이므로 `feedback` 저장 → `after_review`가 `draft`로 보냄 → 피드백 반영해 재작성 → `human_review`에서 **다시 멈춤**.
- 실제 서비스라면 ①과 ② 사이에 몇 시간, 며칠이 지나도 괜찮습니다. 상태가 체크포인터(운영 환경에서는 DB)에 저장되어 있기 때문입니다.

```python
banner("③ 사람이 '승인'으로 재개 → publish 실행 후 종료")
hitl_app.invoke(Command(resume={"approved": True}), cfg_h)
print_pending(hitl_app, cfg_h)
```

- 승인 값으로 재개하면 `publish` 노드가 실행되고 그래프가 끝납니다. `st.next`가 비어서 "✅ 그래프 실행 완료"가 출력됩니다.

**(선택) 직접 입력하며 체험하기**

`INTERACTIVE = True`로 바꾸고 실행하면 승인 여부를 직접 입력할 수 있습니다.

```python
INTERACTIVE = False

if INTERACTIVE:
    cfg_i = {"configurable": {"thread_id": "hitl-interactive"}}
    hitl_app.invoke({"product": PRODUCT, "feedback": "없음", "approved": False}, cfg_i)
    while hitl_app.get_state(cfg_i).next:
        print_pending(hitl_app, cfg_i)
        ans = input("승인하시겠습니까? (y / 거절 사유 입력): ").strip()
        resume = {"approved": True} if ans.lower() == "y" else {"approved": False, "feedback": ans}
        hitl_app.invoke(Command(resume=resume), cfg_i)
    print_pending(hitl_app, cfg_i)
```

- **`while app.get_state(cfg).next:`**: "아직 멈춘 지점이 있는 동안" 사람에게 묻고 재개하기를 반복합니다. 웹 서비스에서는 이 반복을 사용자의 버튼 클릭이 대신합니다.

**✅ Part 5 정리**

| | LangChain | LangGraph |
|---|---|---|
| 사람 입력 대기 | `input()` → 프로세스가 붙잡힘 | `interrupt()` → 상태 저장 후 종료 |
| 재개 | 불가 | `Command(resume=값)` |
| 대기 시간 | 프로세스가 살아 있는 동안만 | 제한 없음 (체크포인터에 저장) |
| 필요 조건 | — | 체크포인터 (없으면 재개 불가) |

---

## Part 6. 최종 정리

| 비교 항목 | LangChain (LCEL) | LangGraph | 확인한 파트 |
|---|---|---|---|
| 기본 단위 | Runnable 파이프라인 | State + Node + Edge | Part 1 |
| 중간 결과 | 사라짐 (별도 처리 필요) | State에 모두 보존 | Part 1 |
| 조건 분기 | `RunnableBranch` (내부가 안 보임) | 조건부 엣지 (그림에 드러남) | Part 2 |
| **반복/순환** | ❌ 불가 → 바깥 파이썬 루프 | ✅ 순환 엣지 | **Part 3** |
| 상태 누적 | 지역 변수 | 리듀서 (`operator.add`, `add_messages`) | Part 3, 4 |
| 대화 메모리 | 직접 구현 | Checkpointer + `thread_id` | Part 4 |
| 상태 이력·time travel | ❌ | ✅ `get_state_history()` | Part 4 |
| **중단 후 재개** | ❌ | ✅ `interrupt()` / `Command(resume)` | **Part 5** |
| 학습 곡선 | 낮음 | 중간 | — |

**언제 무엇을 쓸까?**

- **LangChain**: 프롬프트 → LLM → 파서처럼 **한 번 흐르고 끝나는** 작업 (요약, 번역, 단순 RAG)
- **LangGraph**: **반복**, **분기가 복잡한 흐름**, **기억**, **사람 승인**이 필요한 작업 (에이전트, 멀티 에이전트, 워크플로 자동화)

> 🔗 둘은 경쟁 관계가 아니라 **계층 관계**입니다. 이 실습에서도 LangGraph 노드 **안에서** LangChain 체인(`write_chain`, `classify_chain`)을 그대로 불러 썼습니다.
> LangChain 1.x의 에이전트(`create_agent`)도 내부적으로는 LangGraph 위에서 동작합니다.

---

## 실습 과제

1. **(Part 2 확장)** `complaint`(불만) 카테고리와 `complaint_agent` 노드를 추가하세요. LangChain `RunnableBranch`와 LangGraph에서 각각 무엇을 고쳐야 했는지 비교해 보세요.
2. **(Part 3 확장)** 평가자를 둘로 나누세요(`review_tone`, `review_clarity`). 두 점수의 **평균**으로 종료 여부를 판단하도록 바꾸세요. 힌트: 두 노드를 `write` 다음에 병렬로 연결합니다.
3. **(Part 3 + 5 결합)** 루프가 `MAX_ITER`에 도달했는데도 기준점에 못 미치면 사람에게 `interrupt()`로 최종 판단을 받도록 바꾸세요.
4. **(생각해 보기)** Part 3의 LangChain 버전에서 2회차 실행 중 오류가 나면 어떻게 될까요? LangGraph + 체크포인터 버전과 비교해서 설명하세요.
