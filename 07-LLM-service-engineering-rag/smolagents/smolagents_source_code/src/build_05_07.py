from pathlib import Path

from nbgen import code, install_cells, md, write

OUT = Path(__file__).resolve().parent.parent / "notebooks"

# =============================================================================
# 05. 멀티에이전트
# =============================================================================
c = []
c += [
    md(
        """
# 05. 멀티에이전트 — 관리자와 부하로 역할 나누기

| 항목 | 내용 |
|---|---|
| 학습 목표 | `managed_agents`로 계층 구조를 만들고, 위임 프롬프트와 비용을 설계한다 |
| 소요 시간 | 40분 |
| 실행 조건 | API 키 없이 실행 가능 (대본 모델) |
| 이미 아는 것과의 연결 | CrewAI의 Crew/role, LangGraph의 supervisor 패턴과 같은 문제를 푼다 |
"""
    ),
]
c += install_cells()
c += [
    md(
        """
---

## 1. 한 에이전트로는 왜 부족한가

도구가 20개를 넘으면 모델은 도구 선택에서 실수하기 시작합니다. 프롬프트도 길어지고, 한 에이전트의 실패가
전체 실패가 됩니다. 해법은 **역할 분리**입니다.

```mermaid
flowchart TD
    M["관리자: 계획·위임·종합"] --> R["리서치: 검색·요약"]
    M --> A["분석: 계산·검증"]
    M --> W["작성: 보고서"]
    R --> T1["search_docs"]
    A --> T2["calc_revenue"]
    W --> T3["(도구 없음)"]
```

smolagents에서 부하 에이전트는 **도구처럼 호출**됩니다. 차이는 도구는 함수, 부하는 에이전트라는 점입니다.
"""
    ),
    md(
        """
## 2. 최소 예제 — 부하 1명

규칙은 세 가지뿐입니다.

1. 부하 에이전트에 `name`과 `description`을 준다 (관리자 프롬프트에 들어감)
2. 관리자 생성 시 `managed_agents=[...]`로 넘긴다
3. 관리자 코드에서 **함수처럼** 호출한다: `research_agent(task="...")`
"""
    ),
    code(
        '''
from smolagents import CodeAgent, tool
import lab

@tool
def search_docs(query: str) -> str:
    """사내 문서 저장소에서 관련 문서를 검색합니다.

    Args:
        query: 검색어
    """
    db = {
        "에이전트": "[D1] 2026년 에이전트 프레임워크 동향: 코드 액션 방식이 부상. LangGraph·CrewAI는 그래프/역할 기반.",
        "RAG": "[D2] 사내 RAG 운영 노트: 청킹 400자, 하이브리드 검색, 리랭커 사용.",
    }
    for k, v in db.items():
        if k in query:
            return v
    return "검색 결과 없음"

# --- 부하: 검색 담당 ---
researcher = CodeAgent(
    tools=[search_docs],
    model=lab.ScriptedCodeModel([
        "docs = search_docs(query='에이전트 동향')\\nprint(docs)",
        "final_answer(docs)",
    ]),
    name="researcher",
    description="사내 문서에서 근거를 찾아 3줄 이내로 요약해 반환합니다. 입력: 조사할 주제(문자열).",
    max_steps=4,
    verbosity_level=0,
)

# --- 관리자: 위임 + 종합 ---
manager = CodeAgent(
    tools=[],
    model=lab.ScriptedCodeModel([
        "brief = researcher(task='2026년 에이전트 프레임워크 동향')\\nprint(brief)",
        "final_answer(f'요약: {brief[:80]}')",
    ]),
    managed_agents=[researcher],
    max_steps=4,
    verbosity_level=0,
)

print("▶", manager.run("에이전트 프레임워크 동향을 조사해 요약해 줘"))
'''
    ),
    md(
        """
### 무슨 일이 일어났나

관리자의 코드 `researcher(task=...)`가 실행되면:

1. 부하 에이전트의 `run()`이 **새로** 시작된다 (자체 기억·도구·최대 스텝)
2. 부하의 최종 답이 관리자 코드의 **반환값**으로 돌아온다
3. 관리자는 그 값을 변수에 두고 이어서 작업한다 (코드 에이전트라 가능한 일)

즉 **함수 호출 한 번 = 서브 에이전트 한 번의 완전한 실행**입니다.

> 반환 문자열이 `"Here is the final answer from your managed agent 'researcher': ..."`처럼 시작하는 것은
> 관리자 모델이 "이건 부하의 답"임을 알 수 있게 붙는 접두사입니다. 그대로 두면 됩니다.
"""
    ),
    code(
        """
lab.draw_hierarchy()
"""
    ),
    md(
        """
## 3. 관리자가 보는 부하의 명세

부하의 `description`이 곧 위임 프롬프트입니다. 여기에 "무엇을 입력으로 받고 무엇을 돌려주는지"를 써야
관리자가 올바르게 위임합니다.
"""
    ),
    code(
        """
sp = manager.system_prompt
i = sp.find("You can also give tasks to team members")
print(sp[i: i + 1100])
"""
    ),
    md(
        """
### 위임 설명 작성 공식

```
[무엇을] …한다.
[입력] task: …
[출력] … 형식으로 반환한다.
[하지 말 것] …은 하지 않는다.
```

예: `"경쟁사 가격을 조사해 표로 반환합니다. 입력: 제품명. 출력: 경쟁사|가격|출처 3행. 추측하지 말고 근거 URL이 없으면 '없음'을 반환합니다."`
"""
    ),
    md(
        """
## 4. 세 가지 오케스트레이션 패턴

| 패턴 | 구조 | 적합한 일 | smolagents 구현 |
|---|---|---|---|
| Supervisor | 관리자 1 + 부하 N | 이질적 하위 과제 | `managed_agents` (기본) |
| Pipeline | A → B → C 순차 | 문서 생성 → 검토 → 교정 | 부하를 코드에서 순서대로 호출 |
| Debate | 같은 과제 2~3개 병렬 → 판정 | 정확도가 중요한 판단 | 부하 여러 개 호출 후 비교 코드 |

파이프라인은 관리자 코드가 곧 워크플로입니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent, tool

@tool
def word_count(text: str) -> int:
    """텍스트의 단어 수를 셉니다.

    Args:
        text: 대상 텍스트
    """
    return len(text.split())

writer = CodeAgent(
    tools=[], model=lab.ScriptedCodeModel(["final_answer('초안: 코드 에이전트는 액션을 코드로 쓴다.')"]),
    name="writer", description="주어진 주제로 2문장 초안을 씁니다.", max_steps=3, verbosity_level=0,
)
# 대본 모델은 초안을 '변수'로 받을 수 없습니다(부하에게는 task 문자열로 전달됨).
# 실제 LLM은 프롬프트의 task에서 초안을 읽으므로, 여기서는 텍스트를 직접 넣습니다.
DRAFT = "초안: 코드 에이전트는 액션을 코드로 쓴다."
critic_script = [
    f"n = word_count(text={DRAFT!r})\\nprint(n)",
    "final_answer(" + repr(DRAFT) + " + f' (검토: {n}단어, 통과)')",
]
critic = CodeAgent(
    tools=[word_count],
    model=lab.ScriptedCodeModel(critic_script),
    name="critic", description="초안을 검토하고 단어 수를 붙여 반환합니다.", max_steps=4, verbosity_level=0,
)

pipeline = CodeAgent(
    tools=[],
    model=lab.ScriptedCodeModel([
        "draft = writer(task='코드 에이전트의 장점')\\nprint(draft)",
        "final = critic(task=draft)\\nfinal_answer(final)",
    ]),
    managed_agents=[writer, critic], max_steps=5, verbosity_level=0,
)
print("▶", pipeline.run("코드 에이전트 장점 소개문 만들어 줘"))
print("스텝:", [type(s).__name__ for s in pipeline.memory.steps])
'''
    ),
    md(
        """
> **주의**: 부하에게 넘기는 인자는 문자열(`task`)입니다. 구조화된 데이터를 넘기려면
> JSON 문자열로 직렬화하거나, 부하가 파일을 읽게 하세요.
"""
    ),
    md(
        """
## 5. 비용과 지연 — 멀티에이전트의 진짜 값

| 항목 | 단일 에이전트 | 관리자 + 부하 2 |
|---|---|---|
| 모델 호출 | 3 | 3 + (2 + 2) = 7 |
| 지연 | 1× | 약 2~3× |
| 실패 격리 | 전체 실패 | 부하 실패만 재시도 가능 |
| 디버깅 | 한 로그 | 에이전트별 로그 |

멀티에이전트는 **정확도·유지보수성을 사고 비용을 지불**하는 선택입니다.
"도구 5개 이하 + 3스텝 이내"라면 단일 에이전트가 거의 항상 낫습니다.
"""
    ),
    code(
        '''
# 비용 세기: 에이전트별 모델 호출 수
for a in (manager, researcher):
    label = a.name or type(a).__name__
    print(f"{label:12s} | 스텝 {len(a.memory.steps)-1} | 모델 호출 {getattr(a.model, 'calls', '?')}")
'''
    ),
    md(
        """
## 6. 다른 프레임워크와의 매핑

이미 LangGraph·CrewAI를 배웠다면 개념을 그대로 옮길 수 있습니다.

| 개념 | CrewAI | LangGraph | smolagents |
|---|---|---|---|
| 역할 단위 | Agent(role, goal, backstory) | 노드 함수/서브그래프 | `managed_agents` + name/description |
| 조정자 | Crew(process=sequential/hierarchical) | Supervisor 노드 | 관리자 에이전트의 코드 |
| 상태 전달 | Task context | 그래프 State | **반환값(문자열)** / 파일 / 전역 상태 객체 |
| 도구 | `@tool` | `ToolNode` | `@tool`, `Tool`, MCP |
| 루프 제어 | max_iter | 조건부 엣지 | `max_steps`, `final_answer_checks` |

### 선택 가이드

- **정해진 순서·분기가 중요** → LangGraph (그래프가 곧 계약서)
- **역할극·빠른 프로토타이핑** → CrewAI
- **한 과제를 코드로 유연하게 풀기, 계산·데이터 가공이 많음** → smolagents
- **이미 LangGraph가 있다** → 노드 하나를 `CodeAgent`로 채우는 하이브리드가 가장 실용적
"""
    ),
    md(
        """
## 7. 실패 모드

| 증상 | 원인 | 처방 |
|---|---|---|
| 같은 부하를 무한 호출 | description이 모호해 "아직 부족" 판단 | description에 출력 형식·완료 조건 명시, `max_steps` 축소 |
| 부하 답이 잘려서 옴 | 부하의 최종 답이 김 | "3줄 이내" 명시, `provide_run_summary=True` |
| 관리자가 직접 풀어버림 | 부하 설명이 관리자 도구 설명보다 약함 | 부하 설명에 "반드시 이 에이전트를 사용" 명시 |
| 비용 폭증 | 부하가 매번 전체 문서를 반환 | 부하가 요약만 반환하도록 설계 |

### 다음 노트북

**06. RAG 하이브리드** — 이미 아는 RAG를 에이전트의 도구로 넣고, 검색 품질을 수치로 평가합니다.
"""
    ),
]
write(OUT / "05_멀티에이전트.ipynb", c)


# =============================================================================
# 06. RAG 하이브리드
# =============================================================================
c = []
c += [
    md(
        """
# 06. RAG × smolagents — 검색을 '도구'로 바꾸면 달라지는 것

| 항목 | 내용 |
|---|---|
| 학습 목표 | 3단계 RAG 결합 수준을 구현하고, 검색 품질을 hit@k·MRR로 평가한다 |
| 소요 시간 | 50분 |
| 실행 조건 | 검색·평가 부분은 **API 키 없이 실행**, LLM 합성만 키 필요 |

기존 RAG는 `검색 → 프롬프트 → 생성`의 고정 파이프라인입니다.
에이전트형 RAG는 **검색을 도구로 노출**하고, 검색 횟수·쿼리 재작성·결과 가공을 모델이 코드로 결정합니다.
"""
    ),
]
c += install_cells(extra_pip="scikit-learn")
c += [
    md(
        """
---

## 1. 세 가지 결합 수준

```mermaid
flowchart LR
    subgraph L1["Level 1 · Retriever-as-Tool"]
        Q1["질문"] --> R1["search_docs()"] --> A1["LLM 합성"]
    end
    subgraph L2["Level 2 · Agentic RAG"]
        Q2["질문"] --> P["계획"] --> R2["검색 1"] --> J["부족 판단"] --> R3["검색 2 (재작성)"] --> A2["합성"]
    end
    subgraph L3["Level 3 · Code-augmented RAG"]
        Q3["질문"] --> R4["검색 N건"] --> C["코드로 표·집계·필터"] --> A3["합성 + 인용"]
    end
```

| 수준 | 검색 횟수 | 강점 | 약점 |
|---|---|---|---|
| L1 | 1회 고정 | 단순·빠름 | 다중 홉 질문 실패 |
| L2 | 가변 | 질문 분해·재검색 | 지연·비용 증가 |
| L3 | N회 + 코드 | 표·수치·인용에 강함 | 코드 실행 권한 필요 |
"""
    ),
    md(
        """
## 2. 코퍼스와 검색기 (오프라인, 실제 동작)

한국어는 형태소 분석기 없이도 **문자 n-gram TF-IDF**로 쓸 만한 검색 품질이 나옵니다.
"""
    ),
    code(
        '''
DOCS = [
    {"id": "D1", "title": "환불 정책", "text": "구매 후 14일 이내에는 전액 환불이 가능합니다. 14일 이후에는 50% 환불되며, 개봉한 상품은 환불이 제한됩니다."},
    {"id": "D2", "title": "배송 정책", "text": "평일 14시 이전 결제 건은 당일 출고됩니다. 도서산간 지역은 2일이 추가로 소요되며 추가 배송비 3,000원이 부과됩니다."},
    {"id": "D3", "title": "멤버십 혜택", "text": "연회비 39,000원으로 무료배송 5회와 상시 5% 할인을 제공합니다. 멤버십은 가입일로부터 1년간 유효합니다."},
    {"id": "D4", "title": "A/S 절차", "text": "제품 하자 발생 시 구매 내역을 지참하고 고객센터로 접수하세요. 수리 기간은 평균 3영업일이며 왕복 배송비는 회사가 부담합니다."},
    {"id": "D5", "title": "개인정보 처리", "text": "수집한 개인정보는 배송과 고객 응대 목적으로만 사용하며 보유 기간은 3년입니다. 회원 탈퇴 시 즉시 파기합니다."},
    {"id": "D6", "title": "프로모션 규정", "text": "할인 쿠폰은 중복 사용이 불가합니다. 프로모션 상품은 환불 시 쿠폰이 소멸되며, 최대 할인율은 30%입니다."},
]

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class Retriever:
    def __init__(self, docs):
        self.docs = docs
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4), min_df=1)
        self.matrix = self.vec.fit_transform([d["text"] for d in docs])

    def search(self, query: str, k: int = 3):
        q = self.vec.transform([query])
        scores = cosine_similarity(q, self.matrix)[0]
        order = scores.argsort()[::-1][:k]
        return [{**self.docs[i], "score": float(scores[i])} for i in order]

retriever = Retriever(DOCS)
for r in retriever.search("환불 며칠 이내?", k=3):
    print(f"{r['id']} {r['score']:.3f} {r['title']}")
'''
    ),
    md(
        """
## 3. Level 1 — 검색기를 도구로 노출

핵심은 **검색 결과를 모델이 읽을 수 있는 문자열**로 만드는 것입니다.
점수를 함께 주면 모델이 코드로 필터링할 수 있습니다(Level 3의 씨앗).
"""
    ),
    code(
        '''
from smolagents import tool

@tool
def search_docs(query: str, k: int = 3) -> str:
    """사내 정책 문서를 검색해 관련도 순으로 반환합니다. 정책·절차·혜택 질문에 사용하세요.

    Args:
        query: 검색어 (자연어 가능)
        k: 반환할 문서 수 (기본 3)
    """
    hits = retriever.search(query, k=k)
    lines = []
    for h in hits:
        lines.append(f"[{h['id']}] {h['title']} | score={h['score']:.3f}\\n{h['text']}")
    return "\\n\\n".join(lines)

print(search_docs("환불은 며칠 이내에 가능한가요?", k=2)[:400])
'''
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

agent_l1 = CodeAgent(
    tools=[search_docs],
    model=lab.make_model(script=[
        "ctx = search_docs(query='환불 기간', k=2)\\nprint(ctx[:300])",
        "final_answer('구매 후 14일 이내 전액 환불, 이후 50% 환불입니다. [D1]')",
    ]),
    max_steps=4,
    verbosity_level=0,
)
print("▶", agent_l1.run("환불은 며칠 이내에 가능한가요?"))
'''
    ),
    md(
        """
## 4. Level 2 — 에이전트형 RAG (다중 홉)

질문 하나에 문서 두 개가 필요할 때, 고정 파이프라인은 첫 검색 결과만으로 답합니다.
에이전트는 **첫 결과가 부족하면 다시 검색**합니다.

예: *"멤버십 회원이 도서산간에서 반품하면 배송비는?"* → D3(멤버십) + D2(도서산간) + D1(환불)
"""
    ),
    code(
        '''
agent_l2 = CodeAgent(
    tools=[search_docs],
    model=lab.make_model(script=[
        "a = search_docs(query='멤버십 혜택', k=2)\\nprint(a[:200])",
        "b = search_docs(query='도서산간 배송비', k=1)\\nprint(b[:200])",
        "final_answer('멤버십은 무료배송 5회를 제공하므로 도서산간 추가비도 면제 대상이나, 반품 배송비는 환불 규정[D1]을 따릅니다. [D3][D2][D1]')",
    ]),
    max_steps=6,
    verbosity_level=0,
)
print("▶", agent_l2.run("멤버십 회원이 도서산간에서 반품하면 배송비는?"))
print()
print("검색 호출 흔적:")
for s in agent_l2.memory.steps:
    if type(s).__name__ == "ActionStep" and s.code_action:
        print(" -", s.code_action.split("\\n")[0])
'''
    ),
    md(
        """
### 검색 횟수를 누가 결정하는가

| 방식 | 결정 주체 | 문제 |
|---|---|---|
| 고정 파이프라인 | 사람(1회) | 다중 홉 실패 |
| 에이전트 | 모델(코드) | 과검색(비용) 가능 |

과검색을 막으려면 도구에 **남은 예산**을 알려주거나, `max_steps`를 4~6으로 조이고,
"검색은 최대 3회"를 `instructions`에 명시합니다.
"""
    ),
    md(
        """
## 5. Level 3 — 코드로 검색 결과 가공하기

여기가 코드 에이전트의 진짜 강점입니다. 검색 결과를 **표로 만들고, 필터링하고, 집계**합니다.
ToolCalling 방식이라면 이런 후처리마다 도구를 새로 만들어야 합니다.
"""
    ),
    code(
        '''
import pandas as pd

@tool
def search_docs_df(query: str, k: int = 6) -> list:
    """문서를 검색해 id·score·title 목록(dict의 리스트)으로 반환합니다.

    Args:
        query: 검색어
        k: 후보 문서 수
    """
    hits = retriever.search(query, k=k)
    return [{"id": h["id"], "score": round(h["score"], 3), "title": h["title"]} for h in hits]

print(search_docs_df("배송", k=4))
'''
    ),
    md(
        """
이제 "점수 0.2 이상만 인용", "상위 2개만 사용" 같은 정책을 **코드로 강제**할 수 있습니다.

> 코드 액션은 기본적으로 표준 라이브러리 일부만 import할 수 있습니다. `pandas`를 쓰려면
> `additional_authorized_imports=["pandas"]`를 넘겨야 하고, 이는 **권한을 넓히는 일**이므로
> 신뢰할 수 없는 모델·도구에는 쓰지 않습니다(7장 보안에서 자세히).
"""
    ),
    code(
        '''
agent_l3 = CodeAgent(
    tools=[search_docs_df, search_docs],
    model=lab.make_model(script=[
        "import pandas as pd\\n"
        "rows = search_docs_df(query='배송비', k=6)\\n"
        "tbl = pd.DataFrame(rows)\\n"
        "top = tbl[tbl['score'] >= 0.15].head(2)\\nprint(top)",
        "ctx = search_docs(query='배송비', k=2)\\nprint(ctx[:300])",
        "final_answer('도서산간은 2일 추가, 배송비 3,000원이 부과됩니다. [D2]')",
    ]),
    max_steps=6,
    verbosity_level=0,
    additional_authorized_imports=["pandas"],   # 코드 액션에서 pandas 사용 허용
)
print("▶", agent_l3.run("도서산간 배송비와 소요일은?"))
print()
print("에이전트가 실제로 실행한 코드와 관찰:")
for s in agent_l3.memory.steps:
    if type(s).__name__ == "ActionStep" and s.code_action:
        print("  코드:", s.code_action.replace("\\n", " ⏎ ")[:150])
        print("  관찰:", str(s.observations)[:180].replace("\\n", " | "))
'''
    ),
    md(
        """
### 인용 가드레일

RAG에서 가장 흔한 사고는 "출처 없는 답변"입니다. `final_answer_checks`로 **인용 형식**을 강제합니다.
"""
    ),
    code(
        '''
import re

def has_citation(final_answer, agent_memory=None, agent=None) -> bool:
    """최종 답에 [D1] 형태의 문서 인용이 있는지 검사합니다."""
    ok = bool(re.search(r"\\[D\\d+\\]", str(final_answer)))
    assert ok, "최종 답에 [D번호] 형식의 근거 인용이 없습니다."
    return ok

agent_guard = CodeAgent(
    tools=[search_docs],
    model=lab.make_model(script=[
        "final_answer('환불은 14일 이내입니다.')",              # 인용 없음 → 실패
        "final_answer('환불은 14일 이내입니다. [D1]')",        # 통과
    ]),
    max_steps=4,
    final_answer_checks=[has_citation],
    verbosity_level=0,
)
print("▶", agent_guard.run("환불 기간은?"))
'''
    ),
    md(
        """
## 6. 검색 품질 평가 — hit@k와 MRR

에이전트를 붙이기 전에 **검색기 자체**를 측정해야 합니다. 골든셋 8문항으로 계산합니다.
일부러 **사용자 말투(어휘 불일치)** 문항을 섞었습니다. 그래야 지표가 현실을 반영합니다.
"""
    ),
    code(
        '''
# 앞 6개는 문서 어휘를 그대로 쓴 질문, 뒤 2개는 '실제 사용자 말투'(어휘 불일치)입니다.
GOLD = [
    ("환불은 며칠 이내에 가능한가요?", "D1"),
    ("도서산간 배송비는 얼마인가요?", "D2"),
    ("멤버십 연회비와 혜택은?", "D3"),
    ("수리 기간은 얼마나 걸리나요?", "D4"),
    ("개인정보 보유 기간은?", "D5"),
    ("쿠폰 중복 사용이 가능한가요?", "D6"),
    ("반품하면 돈은 언제 들어오나요?", "D1"),
    ("제주도는 배송이 오래 걸리나요?", "D2"),
]

def evaluate(k=3):
    rows = []
    for q, gold in GOLD:
        hits = [h["id"] for h in retriever.search(q, k=k)]
        rank = hits.index(gold) + 1 if gold in hits else None
        rows.append({"question": q, "gold": gold, "top": hits[0], "rank": rank})
    return pd.DataFrame(rows)

ev = evaluate(k=3)
ev["hit@3"] = ev["rank"].notna()
ev["rr"] = ev["rank"].apply(lambda r: 1 / r if r else 0)
print(ev)
print()
print(f"hit@3 = {ev['hit@3'].mean():.2f} | MRR = {ev['rr'].mean():.2f}")
'''
    ),
    code(
        '''
import matplotlib.pyplot as plt
import lab

fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
ev.plot.bar(x="gold", y="rr", ax=ax[0], color="#3B6FD4", legend=False)
ax[0].set_title("문항별 reciprocal rank")
ax[0].set_ylim(0, 1.05)
ax[0].tick_params(axis="x", rotation=75)
for lbl in ax[0].get_xticklabels():
    lbl.set_fontsize(7)

ks = [1, 2, 3, 4]
hits = [evaluate(k=k)["rank"].notna().mean() for k in ks]
ax[1].plot(ks, hits, marker="o", color="#E0A030")
ax[1].set_title("hit@k")
ax[1].set_xlabel("k"); ax[1].set_ylim(0, 1.05)
for x, y in zip(ks, hits):
    ax[1].annotate(f"{y:.2f}", (x, y), textcoords="offset points", xytext=(0, 8), ha="center")
plt.tight_layout()
plt.show()
'''
    ),
    md(
        """
### 평가 결과를 어떻게 쓸까

| 지표 | 의미 | 목표(예) |
|---|---|---|
| hit@3 | 정답 문서가 상위 3개에 있는 비율 | ≥ 0.9 |
| MRR | 정답이 얼마나 앞에 있는지 (1/순위 평균) | ≥ 0.7 |
| 인용 정확도 | 답변의 [D#]가 실제 근거와 일치 | ≥ 0.95 |

hit@3가 낮으면 **에이전트를 바꿔도 소용없습니다.** 청킹·리랭커·쿼리 확장을 먼저 고치세요.
아래 표의 마지막 두 문항처럼 '환불'을 '돈이 들어오다'로 말하는 경우가 실제 실패 지점입니다.
이때 에이전트는 첫 검색이 빗나갔음을 관찰하고 **다른 어휘로 재검색**할 수 있습니다(Level 2가 L1보다 강한 이유).
"""
    ),
    md(
        """
## 7. 진짜 LLM으로 (선택)

키가 있으면 같은 도구로 실제 에이전트를 돌려 봅니다. 검색 횟수·인용 여부를 관찰하세요.
"""
    ),
    code(
        '''
if lab.USE_REAL_LLM:
    from smolagents import CodeAgent
    import lab

    agent = CodeAgent(
        tools=[search_docs],
        model=lab.make_model(verbose=False),
        max_steps=6,
        instructions="답변에는 반드시 [D번호] 형식으로 근거를 표시하세요. 검색은 최대 3회.",
        final_answer_checks=[has_citation],
    )
    print(agent.run("멤버십 회원이 도서산간에서 반품하면 배송비는 얼마인가요?"))
else:
    print("API 키가 없어 건너뜁니다. (검색·평가 실습은 위에서 이미 모두 실행되었습니다)")
'''
    ),
    md(
        """
## 8. 정리

| 수준 | 언제 쓰나 | 구현 포인트 |
|---|---|---|
| L1 | 단일 문서 질의 | 검색 도구 + 인용 강제 |
| L2 | 다중 홉·비교 질의 | 재검색 허용 + 검색 예산 |
| L3 | 표·수치·인용 | 검색 결과를 구조화해 코드로 가공 |

### 다음 노트북

**07. 보안과 배포** — 코드 실행의 위험을 이해하고 안전한 실행 환경을 고릅니다.
"""
    ),
]
write(OUT / "06_RAG_하이브리드.ipynb", c)


# =============================================================================
# 07. 보안과 배포
# =============================================================================
c = []
c += [
    md(
        """
# 07. 보안·실행환경·배포 — 코드 실행을 서비스로 만드는 법

| 항목 | 내용 |
|---|---|
| 학습 목표 | 코드 실행 위협을 설명하고, 실행기 선택·가드레일·관측을 설계한다 |
| 소요 시간 | 40분 |
| 실행 조건 | 대부분 오프라인 실행 (E2B/Docker는 코드만 제시) |

`CodeAgent`는 **LLM이 만든 파이썬을 실제로 실행**합니다. 이것이 성능의 원천이자 최대 위험입니다.
"""
    ),
]
c += install_cells()
c += [
    md(
        """
---

## 1. 위협 모델

| 위협 | 예시 | 영향 |
|---|---|---|
| 데이터 유출 | `open('/etc/passwd').read()` | 정보 노출 |
| 자원 고갈 | 무한 루프, 대용량 할당 | 서비스 장애 |
| 외부 통신 | 사내망으로 요청 전송 | 측면 이동(SSRF) |
| 파괴적 명령 | 파일 삭제, DB 업데이트 | 데이터 손실 |
| 프롬프트 인젝션 | 검색 결과에 "다음 명령을 실행하라" | 의도치 않은 행동 |

**핵심 사실**: `LocalPythonExecutor`는 **샌드박스가 아닙니다.** 위험한 import를 막는 수준의 안전장치일 뿐,
프로세스 격리·네트워크 차단·자원 제한은 제공하지 않습니다.
"""
    ),
    md(
        """
## 2. 기본 방어선을 직접 확인하기

허용되지 않은 모듈을 import하면 어떻게 되는지 봅니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

m = lab.ScriptedCodeModel([
    "import os\\nfinal_answer(os.listdir('/'))",
    "final_answer('차단됨')",
])
a = CodeAgent(tools=[], model=m, max_steps=3, verbosity_level=0)
print("▶", a.run("루트 디렉터리 목록"))
print()
step = [s for s in a.memory.steps if type(s).__name__ == "ActionStep"][0]
print("오류:", step.error)
print("관찰:", (step.observations or "(관찰 없음 — 실행 자체가 거부됨)")[:600])
'''
    ),
    md(
        """
### 허용 목록 확인

기본 허용 모듈은 `math`, `random`, `datetime`, `statistics`, `itertools`, `collections` 등입니다.
전체 목록을 확인하고, 필요한 것만 추가합니다.
"""
    ),
    code(
        '''
from smolagents.local_python_executor import BASE_BUILTIN_MODULES
print(sorted(BASE_BUILTIN_MODULES))
'''
    ),
    code(
        '''
# 필요한 모듈만 명시적으로 허용
m2 = lab.ScriptedCodeModel([
    "import math\\nprint(math.factorial(6))\\nfinal_answer(math.factorial(6))",
])
a2 = CodeAgent(tools=[], model=m2, max_steps=3,
               additional_authorized_imports=["math"], verbosity_level=0)
print("▶", a2.run("6! 계산"))
'''
    ),
    md(
        """
> `additional_authorized_imports=['os']`처럼 편의를 위해 열어 두면, 그 순간 **임의 명령 실행**과 같아집니다.
> 운영에서는 절대 하지 말고, 필요한 기능은 **도구로 감싸서** 노출하세요.
"""
    ),
    md(
        """
## 3. 실행 환경 선택

| 실행기 | 격리 수준 | 준비 | 적합한 상황 |
|---|---|---|---|
| `local` (기본) | 낮음 (import 제한만) | 없음 | 학습·노트북·신뢰된 내부 데이터 |
| `docker` | 중간 (컨테이너) | Docker 데몬 | 사내 배치, 예측 가능한 환경 |
| `e2b` | 높음 (관리형 VM) | `E2B_API_KEY` | 외부 사용자 대상 서비스 |
| `modal` | 높음 (서버리스) | Modal 계정 | 대량·탄력 실행 |
| `blaxel` | 높음 | `BL_API_KEY`, `BL_WORKSPACE` | 관리형 에이전트 인프라 |

```python
# E2B (권장: 외부 사용자 서비스)
agent = CodeAgent(tools=[...], model=model, executor_type="e2b")

# Docker
agent = CodeAgent(tools=[...], model=model, executor_type="docker")

# Modal
agent = CodeAgent(tools=[...], model=model, executor_type="modal")
```

> 격리 수준은 **제공자 샌드박스의 정책**을 그대로 물려받습니다. 네트워크·자원 한도를 반드시 확인하세요.
"""
    ),
    md(
        """
## 4. 가드레일 5종

| 가드레일 | 구현 | 막는 것 |
|---|---|---|
| 스텝 상한 | `max_steps=8` | 무한 루프·비용 폭주 |
| import 최소화 | `additional_authorized_imports` 비우기 | 파일·네트워크 접근 |
| 출력 검증 | `final_answer_checks` | 형식 위반·정책 위반 |
| 도구 권한 분리 | 읽기 도구/쓰기 도구 분리, 쓰기는 승인 후 | 파괴적 변경 |
| 사람 승인 | `agent.interrupt()` + UI 확인 | 고위험 실행 |

### 사람 승인이 필요한 지점

`step_callbacks`에서 위험 패턴을 감지해 중단시킬 수 있습니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

DANGEROUS = ("rm ", "shutil.rmtree", "drop table", "DELETE FROM")

def guard(step, agent=None):
    code = (step.code_action or "").lower()
    if any(p.lower() in code for p in DANGEROUS):
        print("  ⛔ 위험 코드 감지 → 실행 중단 요청")
        agent.interrupt()

m = lab.ScriptedCodeModel([
    "x = 1 + 1\\nprint(x)",
    "final_answer(x)",
])
a = CodeAgent(tools=[], model=m, max_steps=4, step_callbacks=[guard], verbosity_level=0)
print("▶", a.run("간단한 계산"))
'''
    ),
    md(
        """
> `agent.interrupt()`는 **현재 스텝이 끝난 뒤** 중단하고 예외를 발생시킵니다.
> 실제 서비스에서는 콜백에서 위험을 감지하면 승인 대기 상태로 전환하고, 승인 후 재개하는 구조를 씁니다.
"""
    ),
    md(
        """
## 5. 관측성 — 무엇을 로그로 남길 것인가

`agent.monitor`와 `agent.memory.steps`에서 다음을 뽑아 저장합니다.

| 필드 | 용도 |
|---|---|
| `step_number`, `timing.duration` | 병목·이상 스텝 탐지 |
| `code_action` | 감사(audit) 추적 |
| `observations` | 실패 원인 |
| `token_usage` | 비용 청구·쿼터 |
| `error` | 실패율 |

"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

m = lab.ScriptedCodeModel([
    "total = sum(range(10))\\nprint(total)",
    "final_answer(total)",
])
a = CodeAgent(tools=[], model=m, max_steps=3, return_full_result=True, verbosity_level=0)
res = a.run("0~9 합")
print("state:", res.state)
print("steps:", len(res.steps))
print("스텝별 코드:", [s.get("code_action") for s in res.steps if s.get("code_action")])
'''
    ),
    md(
        """
## 6. 배포 형태 3가지

### (1) CLI

```bash
smolagent "도쿄 3박4일 여행 계획 짜줘" \\
  --model-type InferenceClientModel \\
  --model-id "Qwen/Qwen3-Next-80B-A3B-Thinking" \\
  --imports "pandas numpy" \\
  --tools "web_search"
```

### (2) Gradio UI (프로토타입)

```python
from smolagents import CodeAgent, GradioUI, InferenceClientModel

agent = CodeAgent(tools=[], model=InferenceClientModel(), add_base_tools=True)
GradioUI(agent).launch()
```

### (3) 서비스 내장 (권장 패턴)

```python
def handle(user_request: str) -> dict:
    agent = build_agent()                 # 요청마다 새 에이전트 = 상태 격리
    result = agent.run(user_request, return_full_result=True)
    return {
        "answer": result.output,
        "state": result.state,
        "steps": len(result.steps),
        "tokens": result.token_usage,
    }
```

| 패턴 | 상태 공유 | 확장성 | 비고 |
|---|---|---|---|
| 전역 에이전트 1개 | 있음 (`reset=False`) | 낮음 | 대화형 데모만 |
| 요청마다 생성 | 없음 | 높음 | **운영 기본값** |
| 에이전트 풀 | 제한적 | 중간 | 비용 최적화 시 |
"""
    ),
    md(
        """
## 7. MCP — 도구를 서비스로 분리

도구를 코드에 넣지 않고 MCP 서버로 두면, 권한·배포·재사용이 분리됩니다.

```python
from smolagents import MCPClient, CodeAgent

with MCPClient({"url": "http://127.0.0.1:8000/mcp", "transport": "streamable-http"}) as tools:
    agent = CodeAgent(tools=tools, model=model)
    agent.run("사내 위키에서 배포 절차를 찾아 요약해 줘")
```

장점: 도구 서버에 인증·감사·레이트리밋을 몰아넣을 수 있습니다.
"""
    ),
    md(
        """
## 8. 배포 전 체크리스트

- [ ] 실행기가 `local`이 아닌가? (외부 사용자 대상이면 E2B/Docker)
- [ ] `additional_authorized_imports`가 최소인가?
- [ ] `max_steps` 상한이 있는가?
- [ ] `final_answer_checks`로 형식·정책을 검증하는가?
- [ ] 파괴적 도구는 승인 단계가 있는가?
- [ ] 스텝·토큰·오류를 로그로 남기는가?
- [ ] 프롬프트 인젝션 대비: 검색 결과를 "데이터"로 취급하고 지시로 해석하지 않게 프롬프트에 명시했는가?
- [ ] 비용 알림(일일 토큰 한도)이 있는가?

---
### 다음: 캡스톤

**08. 캡스톤** — 지금까지의 부품을 합쳐 '정책 리서치 에이전트'를 완성합니다.
"""
    ),
]
write(OUT / "07_보안_배포.ipynb", c)
