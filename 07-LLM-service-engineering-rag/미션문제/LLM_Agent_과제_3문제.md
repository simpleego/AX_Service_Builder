# LLM · RAG · ReAct · 펑션 콜링 · LangGraph 실습 과제 (3문제)

> 대상: LLM, RAG, ReAct, 펑션 콜링(Function Calling), LangGraph를 학습한 수강생
> 과제당 소요 시간: **60분 이내**
> 실습 환경: Python 3.10+, Google Colab 또는 Jupyter, LLM은 `gemini-2.5-flash`(무료 티어)

## 목차

- [공통 실습 환경 준비](#공통-실습-환경-준비)
- [과제 1: 학원 규정 RAG 챗봇 만들기](#과제-1-학원-규정-rag-챗봇-만들기)
- [과제 2: 펑션 콜링으로 ReAct 에이전트 루프 직접 구현하기](#과제-2-펑션-콜링으로-react-에이전트-루프-직접-구현하기)
- [과제 3: LangGraph로 질문 라우팅 에이전트 만들기](#과제-3-langgraph로-질문-라우팅-에이전트-만들기)
- [제출 방법 및 공통 평가 기준](#제출-방법-및-공통-평가-기준)

### 과제 구성 한눈에 보기

| 과제 | 핵심 개념 | 만드는 것 | 난이도 |
|:---:|---|---|:---:|
| 1 | LLM, RAG | 문서 근거로 답하고 출처를 밝히는 Q&A 챗봇 | ★★☆ |
| 2 | 펑션 콜링, ReAct | 도구를 여러 번 호출하며 추론하는 에이전트 루프 | ★★☆ |
| 3 | LangGraph | 질문 유형에 따라 RAG / 도구 / 일반 대화로 분기하는 그래프 | ★★★ |

```mermaid
flowchart LR
    A[과제 1<br/>RAG 챗봇] --> C[과제 3<br/>LangGraph 라우터]
    B[과제 2<br/>ReAct 에이전트] --> C
```

> 과제 3은 과제 1의 `ask()` 함수와 과제 2의 `run_agent()` 함수를 재사용합니다. 같은 노트북에서 순서대로 진행하는 것을 권장합니다.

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

## 과제 1: 학원 규정 RAG 챗봇 만들기

### 문제

학원의 내부 규정 문서 3개(출결, 환불, 실습실 이용)를 근거로 답하는 **RAG 챗봇**을 만드시오.
챗봇은 반드시 **문서에 근거해서만** 답하고, 답변에 **출처 문서명**을 함께 표시해야 하며, 문서에 없는 내용은 "문서에서 찾을 수 없습니다"라고 답해야 한다.
또한 같은 질문을 **LLM 단독**으로 했을 때와 **RAG**로 했을 때의 답변을 비교하시오.

### 문제 설명

**학습 목표**

- LLM 단독 답변의 한계(학원 고유 정보를 모름, 그럴듯한 추측)를 직접 확인한다.
- 문서 분할 → 임베딩 → 벡터 저장소 → 검색 → 프롬프트 주입으로 이어지는 RAG 파이프라인을 구현한다.
- 프롬프트로 "근거 없는 답변 금지"와 "출처 표기"를 강제하는 방법을 익힌다.

**요구사항**

1. 아래 제공 문서 3개를 `Document` 객체로 만들고, `metadata["source"]`에 파일명을 넣는다.
2. `RecursiveCharacterTextSplitter`로 분할한다. (`chunk_size=200`, `chunk_overlap=30`)
3. `BAAI/bge-m3` 임베딩과 FAISS로 벡터 저장소를 만든다.
4. 질문을 받아 상위 3개 청크를 검색하고, 답변과 출처 목록을 반환하는 `ask(question)` 함수를 작성한다.
5. 답변 문장 끝에 근거 청크 번호를 `[1]`, `[2]`처럼 표시하게 한다.
6. 문서에 없는 질문에는 "문서에서 찾을 수 없습니다."라고 답하게 한다.
7. 테스트 질문 3개 이상에 대해 **LLM 단독 답변**과 **RAG 답변**을 나란히 출력한다.

**제공 데이터**

```text
[출결규정.txt]
수업 시작 후 10분 이내 입실은 지각으로 처리한다. 지각 3회는 결석 1회로 간주한다.
수업 시작 후 30분이 지나면 결석으로 처리한다. 출석률이 80% 미만인 경우 수료증이 발급되지 않는다.
병원 진료 등 부득이한 사유는 증빙 서류를 3일 이내 행정실에 제출하면 출석으로 인정한다.

[수강료환불규정.txt]
개강 전 취소 시 수강료 전액을 환불한다. 총 수업 시간의 1/3 경과 전에는 수강료의 2/3를 환불한다.
총 수업 시간의 1/2 경과 전에는 수강료의 1/2을 환불한다. 1/2 경과 후에는 환불하지 않는다.
환불 신청은 행정실 방문 또는 홈페이지 1:1 문의로 접수하며, 접수 후 5영업일 이내 처리한다.

[실습실이용수칙.txt]
실습실은 평일 09:00~22:00, 토요일 10:00~18:00에 개방하며 일요일과 공휴일은 휴관한다.
실습실 내 음식물 반입은 금지되며 뚜껑이 있는 음료만 허용된다.
개인 프로그램 설치는 강사의 승인을 받은 경우에만 가능하며, 퇴실 시 PC를 반드시 종료해야 한다.
```

**권장 시간 배분 (60분)**

| 단계 | 내용 | 시간 |
|---|---|:---:|
| 1 | 문서 준비 및 분할 | 10분 |
| 2 | 임베딩·FAISS 구축 (모델 다운로드 포함) | 15분 |
| 3 | 프롬프트와 `ask()` 함수 작성 | 20분 |
| 4 | LLM 단독 vs RAG 비교 실행 및 정리 | 15분 |

> `bge-m3` 모델은 약 2GB입니다. 다운로드가 느린 환경에서는 `GoogleGenerativeAIEmbeddings(model="models/gemini-embedding-001")`로 바꿔도 됩니다.

### 문제풀이

```python
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# ------------------------------------------------------------
# 1) 문서 준비: 파일명을 metadata["source"]에 기록해 두어야 출처 표기가 가능하다
# ------------------------------------------------------------
RAW_DOCS = {
    "출결규정.txt": (
        "수업 시작 후 10분 이내 입실은 지각으로 처리한다. 지각 3회는 결석 1회로 간주한다.\n"
        "수업 시작 후 30분이 지나면 결석으로 처리한다. 출석률이 80% 미만인 경우 수료증이 발급되지 않는다.\n"
        "병원 진료 등 부득이한 사유는 증빙 서류를 3일 이내 행정실에 제출하면 출석으로 인정한다."
    ),
    "수강료환불규정.txt": (
        "개강 전 취소 시 수강료 전액을 환불한다. 총 수업 시간의 1/3 경과 전에는 수강료의 2/3를 환불한다.\n"
        "총 수업 시간의 1/2 경과 전에는 수강료의 1/2을 환불한다. 1/2 경과 후에는 환불하지 않는다.\n"
        "환불 신청은 행정실 방문 또는 홈페이지 1:1 문의로 접수하며, 접수 후 5영업일 이내 처리한다."
    ),
    "실습실이용수칙.txt": (
        "실습실은 평일 09:00~22:00, 토요일 10:00~18:00에 개방하며 일요일과 공휴일은 휴관한다.\n"
        "실습실 내 음식물 반입은 금지되며 뚜껑이 있는 음료만 허용된다.\n"
        "개인 프로그램 설치는 강사의 승인을 받은 경우에만 가능하며, 퇴실 시 PC를 반드시 종료해야 한다."
    ),
}
docs = [Document(page_content=text, metadata={"source": name}) for name, text in RAW_DOCS.items()]

# ------------------------------------------------------------
# 2) 문서 분할: 청크가 너무 크면 검색 정확도가, 너무 작으면 문맥이 떨어진다
# ------------------------------------------------------------
splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=30)
chunks = splitter.split_documents(docs)
print(f"원본 문서 {len(docs)}개 → 청크 {len(chunks)}개")

# ------------------------------------------------------------
# 3) 임베딩 + FAISS 벡터 저장소
#    normalize_embeddings=True → 코사인 유사도 기반 검색과 같은 효과
# ------------------------------------------------------------
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3",
    encode_kwargs={"normalize_embeddings": True},
)
vectorstore = FAISS.from_documents(chunks, embeddings)

# ------------------------------------------------------------
# 4) RAG 프롬프트: 근거 제한 + 모를 때의 답변 + 출처 번호 표기를 명시한다
# ------------------------------------------------------------
rag_prompt = ChatPromptTemplate.from_messages([
    ("system",
     "너는 학원 행정 안내 챗봇이다. 반드시 아래 [참고 문서]의 내용만 근거로 한국어로 답하라.\n"
     "- 답변의 각 문장 끝에 근거가 된 문서 번호를 [1], [2]처럼 표시하라.\n"
     "- 참고 문서에 답이 없으면 추측하지 말고 정확히 '문서에서 찾을 수 없습니다.'라고만 답하라.\n\n"
     "[참고 문서]\n{context}"),
    ("human", "{question}"),
])
rag_chain = rag_prompt | llm | StrOutputParser()


def ask(question: str, k: int = 3):
    """질문 → 검색 → 프롬프트 주입 → 답변. (답변, 출처 목록)을 반환한다."""
    hits = vectorstore.similarity_search(question, k=k)
    # 검색된 청크에 번호와 출처를 붙여 LLM이 [번호]로 인용할 수 있게 한다
    context = "\n\n".join(
        f"[{i}] (출처: {d.metadata['source']}) {d.page_content}"
        for i, d in enumerate(hits, start=1)
    )
    answer = rag_chain.invoke({"context": context, "question": question})
    sources = sorted({d.metadata["source"] for d in hits})
    return answer, sources


# ------------------------------------------------------------
# 5) LLM 단독 답변: 비교용 (학원 문서를 전혀 보지 못한 상태)
# ------------------------------------------------------------
def ask_llm_only(question: str) -> str:
    return to_text(llm.invoke(f"우리 학원 규정에 대해 묻습니다. {question}"))


# ------------------------------------------------------------
# 6) 비교 실행
# ------------------------------------------------------------
questions = [
    "지각을 몇 번 하면 결석 1번이 되나요?",
    "전체 수업의 40% 정도 들었는데 환불받을 수 있나요?",
    "토요일 저녁 7시에 실습실을 쓸 수 있나요?",
    "학원 주차장은 무료인가요?",   # 문서에 없는 질문
]

for q in questions:
    rag_answer, sources = ask(q)
    print("=" * 70)
    print(f"질문: {q}")
    print(f"[LLM 단독] {ask_llm_only(q)[:150]}...")
    print(f"[RAG]      {rag_answer}")
    print(f"[출처]     {', '.join(sources)}")
```

**풀이 해설**

- **출처 표기의 핵심은 메타데이터**입니다. 분할 단계에서 `metadata`가 각 청크로 그대로 복사되므로, 문서를 만들 때 `source`만 넣어 두면 검색 결과에서 바로 꺼낼 수 있습니다.
- **번호를 붙인 컨텍스트**(`[1] (출처: …)`)를 넣어야 LLM이 문장별로 `[1]`처럼 인용할 수 있습니다.
- **"문서에서 찾을 수 없습니다"**는 프롬프트로 강제합니다. 검색은 항상 무언가를 돌려주기 때문에(주차장 질문에도 가장 비슷한 청크 3개가 나옴), 검색 결과가 있다는 것만으로 답이 있다고 판단하면 안 됩니다.
- 40% 수강 질문은 1/3(약 33%) 초과, 1/2 미만 구간이므로 **1/2 환불**이 정답입니다. 모델이 구간을 제대로 판단하는지 확인하는 문항입니다.

### 최종결과 예시

> LLM의 답변 문장은 실행할 때마다 조금씩 달라질 수 있습니다.

```text
원본 문서 3개 → 청크 6개
======================================================================
질문: 지각을 몇 번 하면 결석 1번이 되나요?
[LLM 단독] 학원마다 규정이 다르지만, 일반적으로 지각 3회를 결석 1회로 처리하는 경우가 많습니다. 정확한 내용은 학원 행정실에 문의하시는 것이...
[RAG]      지각 3회는 결석 1회로 간주됩니다 [1].
[출처]     실습실이용수칙.txt, 출결규정.txt
======================================================================
질문: 전체 수업의 40% 정도 들었는데 환불받을 수 있나요?
[LLM 단독] 일반적으로 학원법에 따라 수강 기간에 비례해 환불이 이루어지며, 40%를 수강했다면 남은 60%에 해당하는 금액을...
[RAG]      총 수업 시간의 1/3은 지났지만 1/2이 지나기 전이므로 수강료의 1/2을 환불받을 수 있습니다 [1]. 환불 신청은 행정실 방문 또는 홈페이지 1:1 문의로 접수하며 5영업일 이내 처리됩니다 [2].
[출처]     수강료환불규정.txt
======================================================================
질문: 토요일 저녁 7시에 실습실을 쓸 수 있나요?
[LLM 단독] 학원의 운영 시간에 따라 다릅니다. 많은 학원이 주말에도 실습실을 개방하므로...
[RAG]      아니요. 실습실은 토요일에 10:00~18:00까지만 개방하므로 저녁 7시에는 이용할 수 없습니다 [1].
[출처]     실습실이용수칙.txt, 출결규정.txt, 수강료환불규정.txt
======================================================================
질문: 학원 주차장은 무료인가요?
[LLM 단독] 학원 건물에 따라 다르지만 수강생에게 무료 주차를 제공하는 곳이 많습니다...
[RAG]      문서에서 찾을 수 없습니다.
[출처]     실습실이용수칙.txt, 출결규정.txt, 수강료환불규정.txt
```

**정리 포인트 (제출 시 함께 작성)**: LLM 단독 답변은 "일반적으로", "많은 학원이" 같은 추측에 의존하고, RAG 답변은 학원 고유 규정을 정확히 인용한다.

---

## 과제 2: 펑션 콜링으로 ReAct 에이전트 루프 직접 구현하기

### 문제

LangChain의 에이전트 생성 함수를 쓰지 말고, `bind_tools()` 기반 **펑션 콜링**만으로 **ReAct(Reason + Act) 루프**를 직접 구현하시오.
에이전트는 아래 3개의 도구를 사용해 "강좌 수강료를 외화로 환산"하는 다단계 질문에 답해야 하며, 각 단계의 **Action(도구 호출)과 Observation(도구 결과)**을 출력해야 한다.

### 문제 설명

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

### 문제풀이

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

### 최종결과 예시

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

## 과제 3: LangGraph로 질문 라우팅 에이전트 만들기

### 문제

LangGraph의 `StateGraph`를 사용해, 사용자의 질문을 먼저 분류한 뒤 알맞은 처리 경로로 보내는 **라우팅 에이전트**를 만드시오.

- 학원 **규정**에 대한 질문 → `rag` 노드 (과제 1의 `ask()` 사용)
- **수강료 조회·환율·계산**이 필요한 질문 → `tool` 노드 (과제 2의 `run_agent()` 사용)
- 그 밖의 **일반 대화** → `chat` 노드 (LLM 직접 응답)

### 문제 설명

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

### 문제풀이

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

### 최종결과 예시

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

### 도전 과제 (선택, 추가 점수)

`rag` 노드의 답변이 "문서에서 찾을 수 없습니다."이면 `chat` 노드로 한 번 더 보내는 **fallback 조건부 엣지**를 추가하시오. 이때 `chat` 노드는 "규정 문서에는 없는 내용"이라는 안내를 답변 앞에 붙여야 한다.

---

## 제출 방법 및 공통 평가 기준

**제출물**

1. 실행 결과가 모두 남아 있는 노트북 파일(`.ipynb`) 1개 — 과제 1~3을 순서대로 작성
2. 노트북 마지막 셀(마크다운)에 과제별 **느낀 점·문제 해결 과정** 3~5줄

**평가 기준 (과제당 100점)**

| 항목 | 배점 | 확인 내용 |
|---|:---:|---|
| 기능 구현 | 50 | 요구사항을 모두 구현했고 오류 없이 실행되는가 |
| 결과 검증 | 20 | 테스트 질문을 실행했고, 결과가 기대와 맞는지 스스로 확인했는가 |
| 코드 품질 | 15 | 함수 분리, 한글 주석, 변수명이 명확한가 |
| 정리·고찰 | 15 | LLM 단독 vs RAG 비교, ReAct 단계 해석, 라우팅 오류 분석 등을 작성했는가 |

**자주 발생하는 오류**

| 증상 | 원인 | 해결 |
|---|---|---|
| `429 Resource exhausted` | 무료 티어 호출 한도 초과 | 1~2분 후 재실행, 테스트 질문 수를 줄이기 |
| bge-m3 다운로드가 오래 걸림 | 약 2GB 모델 | Colab 사용 또는 Gemini 임베딩으로 교체 |
| `ToolMessage` 관련 오류 | `tool_call_id` 누락 | `call["id"]`를 반드시 전달 |
| 라우터가 엉뚱한 경로 선택 | 분류 기준 설명 부족 | `RouteDecision`의 `Field(description=...)` 보강 |
