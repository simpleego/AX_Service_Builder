from pathlib import Path

from nbgen import code, install_cells, md, write

OUT = Path(__file__).resolve().parent.parent / "notebooks"

# =============================================================================
# 03. 에이전트 루프 해부 (완전 오프라인)
# =============================================================================
c = []
c += [
    md(
        """
# 03. 에이전트 루프 해부 — 모델을 '대본'으로 바꿔 내부를 통제하기

| 항목 | 내용 |
|---|---|
| 학습 목표 | 스텝 구조·기억·종료 조건·계획·콜백·스트리밍을 손으로 제어한다 |
| 소요 시간 | 45분 |
| 실행 조건 | **API 키 불필요** (모든 셀이 오프라인 실행) |

에이전트가 이상하게 동작할 때 우리는 보통 "프롬프트를 고친다"는 한 가지 수단만 씁니다.
하지만 루프에는 조절 나사가 여섯 개 있습니다. 이 노트북은 **모델을 대본으로 고정**해
나머지 나사가 어떻게 작동하는지 하나씩 확인합니다.

```
모델(대본) → 코드 → 실행기 → 관찰 → 기억 → (다음 스텝)
```
"""
    ),
]
c += install_cells()
c += [
    md(
        """
---

## 1. 대본 모델 — LLM을 '고정 응답기'로 만들기

`Model`을 상속해 `generate()`만 구현하면 어떤 객체든 모델이 됩니다.
아래 `ScriptedCodeModel`은 **정해진 코드 문자열을 순서대로 반환**합니다.
에이전트 입장에서는 진짜 LLM과 구분되지 않습니다(같은 `Model` 인터페이스).
"""
    ),
    code(
        """
import lab
print(type(lab.ScriptedCodeModel).__mro__)
print(lab.ScriptedCodeModel.generate.__doc__ or "(generate 구현부는 lab.py 참고)")
"""
    ),
    md(
        """
이것이 smolagents의 중요한 설계입니다. **모델은 교체 가능한 부품**입니다.
테스트에서는 대본 모델, 개발에서는 소형 모델, 운영에서는 대형 모델 — 코드는 그대로입니다.
"""
    ),
    md(
        """
## 2. 4스텝 시나리오를 손으로 설계하기

과제: *"예산 100만 원으로 키보드를 최대 몇 개 살 수 있나?"*

사람이 짠 계획은 이렇습니다.

| 스텝 | 하는 일 | 코드 |
|---|---|---|
| 1 | 단가 조회 (도구) | `p = get_price("키보드")` |
| 2 | 개수 계산 | `n = budget // p` |
| 3 | 총액 검산 | `total = n * p` |
| 4 | 종료 | `final_answer(...)` |

이 계획을 그대로 대본으로 넣습니다.
"""
    ),
    code(
        '''
from smolagents import CodeAgent, tool

@tool
def get_price(product: str) -> int:
    """상품의 단가(원)를 반환합니다.

    Args:
        product: 상품명 (예: "키보드", "마우스")
    """
    catalog = {"키보드": 89000, "마우스": 32000, "모니터": 310000}
    return catalog.get(product, 0)

script = [
    "p = get_price(product='키보드')\\nprint('단가', p)",
    "n = 1_000_000 // p\\nprint('최대 개수', n)",
    "total = n * p\\nprint('총액', total)",
    "final_answer(f'키보드 {n}개, 총 {total:,}원')",
]

model = lab.ScriptedCodeModel(script)
agent = CodeAgent(tools=[get_price], model=model, max_steps=6)
print("▶", agent.run("예산 100만원으로 키보드 최대 몇 개?"))
print("모델 호출 횟수:", model.calls)
'''
    ),
    md(
        """
## 3. 기억(Memory)의 실제 구조

`agent.memory.steps`는 dataclass 리스트입니다. 어떤 필드가 쌓이는지 직접 봅니다.
"""
    ),
    code(
        """
import dataclasses
from smolagents import ActionStep, PlanningStep, TaskStep

for cls in (TaskStep, PlanningStep, ActionStep):
    print(cls.__name__, "→", [f.name for f in dataclasses.fields(cls)])
"""
    ),
    md(
        """
| 필드 | 의미 | 디버깅에서 쓰는 법 |
|---|---|---|
| `model_input_messages` | 이 스텝에서 모델에 실제로 들어간 메시지 | 프롬프트가 얼마나 커졌는지 확인 |
| `code_action` | 모델이 쓴 코드 | "왜 이 코드를 썼나" 추적 |
| `observations` | 실행 로그 + 마지막 값 + 오류 | 실패 원인의 90% |
| `action_output` | `final_answer` 인자 | 최종 답 검증 |
| `token_usage` | 입력/출력 토큰 | 비용 추적 |
| `timing` | 시작·종료·소요 | 병목 찾기 |

스텝 하나를 통째로 덤프해 봅니다.
"""
    ),
    code(
        """
import json
step = [s for s in agent.memory.steps if type(s).__name__ == "ActionStep"][1]
print("코드:", step.code_action)
print("관찰:", step.observations)
print("입력 메시지 수:", len(step.model_input_messages))
print("마지막 메시지 역할:", step.model_input_messages[-1].role)
"""
    ),
    md(
        """
### 프롬프트가 자라는 방식

매 스텝 `model_input_messages`는 **시스템 프롬프트 + 과거 모든 스텝의 압축본**입니다.
스텝이 늘수록 입력 토큰이 늘어나는 구조라, `max_steps`는 비용 상한이기도 합니다.
"""
    ),
    code(
        """
for s in agent.memory.steps:
    if type(s).__name__ == "ActionStep":
        n = len(s.model_input_messages or [])
        print(f"step {s.step_number}: 입력 메시지 {n}개")
"""
    ),
    md(
        """
## 4. 종료 조건 ①: `max_steps`와 `return_full_result`

`max_steps`를 넘기면 **예외가 아니라 마지막 출력 문자열**이 반환됩니다.
운영 코드에서는 반드시 상태를 확인해야 합니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

stubborn = lab.ScriptedCodeModel([
    "x = 1",
    "x = x + 1",
    "x = x + 1",
    "final_answer(x)",
])
a = CodeAgent(tools=[], model=stubborn, max_steps=2, verbosity_level=0)
res = a.run("1부터 세기", return_full_result=True)
print("state  :", res.state)
print("output :", repr(res.output))
print("steps  :", len(res.steps))
print("소요   :", round(res.timing.duration, 3), "초")
'''
    ),
    md(
        """
`state == "max_steps_error"`이면 실패입니다. 서비스에서는 이 값을 보고 재시도·에스컬레이션을 결정합니다.
"""
    ),
    md(
        """
## 5. 종료 조건 ②: `final_answer_checks` — 답변 형식 강제

LLM은 형식을 자주 어깁니다. `final_answer_checks`는 **최종 답을 검사하는 파이썬 함수**입니다.
`False`를 반환하면 에이전트는 종료하지 않고 **스스로 고쳐 다시 답합니다**.

아래 실험: 첫 답은 `'일곱'`(문자열) → 검사 실패 → 두 번째 답 `7` → 통과.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

def must_be_integer(final_answer, agent_memory=None, agent=None) -> bool:
    """최종 답이 정수로 변환 가능한지 검사합니다."""
    try:
        int(str(final_answer).replace(",", ""))
        return True
    except ValueError:
        return False

m = lab.ScriptedCodeModel([
    "final_answer('일곱')",   # 1차: 형식 위반
    "final_answer(7)",        # 2차: 재시도
])
a = CodeAgent(tools=[], model=m, max_steps=5,
              final_answer_checks=[must_be_integer], verbosity_level=0)
print("▶", a.run("3+4는?"))
print("모델 호출:", m.calls, "회  (검사 실패로 1회 재시도)")
'''
    ),
    md(
        """
### 검사 함수 작성 규칙

| 규칙 | 설명 |
|---|---|
| 인자 | `(final_answer, agent_memory=None, agent=None)` — 메모리·에이전트를 활용해 근거 검증 가능 |
| 반환 | `bool` (또는 예외 없이 bool로 평가되는 값) |
| 부작용 금지 | 로그·전송 같은 일은 하지 말 것 |
| 메시지 | 실패 시 에이전트가 읽을 수 있게 assert 메시지를 구체적으로 |

실무에서는 ①JSON 스키마 검증 ②인용 출처 존재 여부 ③금지어/개인정보 ④숫자 범위 검증을 넣습니다.
"""
    ),
    md(
        """
## 6. 계획(Planning) — 주기적으로 스스로 재계획하기

`planning_interval=N`이면 N스텝마다 계획을 세우고 갱신합니다.
계획도 **모델 호출**이라는 점이 비용에 중요합니다(대본에서도 슬롯을 하나 먹습니다).
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

@tool
def get_price(product: str) -> int:
    """상품의 단가(원)를 반환합니다.

    Args:
        product: 상품명
    """
    return {"키보드": 89000, "마우스": 32000}.get(product, 0)

# planning_interval=2 → [계획][행동][행동][계획][행동] ... 순서로 모델이 호출됨
plan_script = [
    "계획: 1) 단가 조회 2) 예산으로 나눔 3) 총액 검산",
    "p = get_price(product='키보드')",
    "n = 1_000_000 // p",
    "계획 갱신: 계산이 끝났으니 총액을 검산하고 답한다",
    "total = n * p\\nfinal_answer(f'{n}개 / {total:,}원')",
]
m = lab.ScriptedCodeModel(plan_script)
a = CodeAgent(tools=[get_price], model=m, max_steps=8,
              planning_interval=2, verbosity_level=0)
print("▶", a.run("예산 100만원으로 키보드 최대 몇 개?"))
print("스텝 구성:", [type(s).__name__ for s in a.memory.steps])
print("모델 호출:", m.calls, "회")
'''
    ),
    md(
        """
### 계획을 켤까?

| 상황 | 권장 |
|---|---|
| 10스텝 이상 장기 과제 | `planning_interval=3~5` |
| 단순 1~3스텝 | 끄기 (비용만 증가) |
| 도구가 많아 선택이 어려움 | 초반 1회만 (`planning_interval` 크게) |
"""
    ),
    md(
        """
## 7. 관찰 가능성 — `step_callbacks`와 `stream=True`

운영에서 필요한 것은 "끝난 뒤 로그"가 아니라 **실시간 신호**입니다.

`step_callbacks`는 스텝 타입별로 함수를 등록합니다. 콜백은 `ActionStep`을 인자로 받습니다.
"""
    ),
    code(
        '''
import time
import lab
from smolagents import CodeAgent

@tool
def get_price(product: str) -> int:
    """상품 단가를 반환합니다.

    Args:
        product: 상품명
    """
    return {"키보드": 89000}.get(product, 0)

events = []

def on_action(step, agent=None):
    events.append({
        "step": step.step_number,
        "code": (step.code_action or "")[:40],
        "error": bool(step.error),
        "seconds": round(step.timing.duration, 3) if step.timing else None,
    })
    print(f"  [콜백] step {step.step_number} 완료 ({events[-1]['seconds']}s, 오류={events[-1]['error']})")

m = lab.ScriptedCodeModel([
    "p = get_price(product='키보드')\\nprint(p)",
    "final_answer(p * 2)",
])
a = CodeAgent(tools=[get_price], model=m, max_steps=4,
              step_callbacks=[on_action], verbosity_level=0)
print("▶", a.run("키보드 2개 가격"))
print(events)
'''
    ),
    md(
        """
### 스트리밍 모드

`run(task, stream=True)`는 스텝이 끝날 때마다 이벤트를 `yield`합니다.
웹 UI에서 "지금 몇 번째 스텝인지" 보여줄 때 이 패턴을 씁니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

m = lab.ScriptedCodeModel([
    "import math\\nprint(math.factorial(5))",
    "final_answer(120)",
])
a = CodeAgent(tools=[], model=m, max_steps=4,
              additional_authorized_imports=["math"], verbosity_level=0)

for event in a.run("5! 계산", stream=True):
    name = type(event).__name__
    if name == "ToolCall":
        print(f"[스트림] 도구 호출: {event.name}")
    elif name == "ActionOutput":
        print(f"[스트림] 코드 실행 결과: {str(event.output)[:40]}")
    elif name == "ActionStep":
        print(f"[스트림] ActionStep {event.step_number} 종료 | 오류={bool(event.error)}")
    elif name == "PlanningStep":
        print("[스트림] PlanningStep")
    else:
        print(f"[스트림] {name} → {getattr(event, 'output', None)}")
'''
    ),
    md(
        """
## 8. 멀티턴 — `reset=False`

같은 에이전트와 대화를 이어가려면 `reset=False`. 기억이 유지되어 "그거 두 배로" 같은 지시가 통합니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

m = lab.ScriptedCodeModel([
    "x = 21\\nprint(x)",
    "final_answer(x)",
    "final_answer(x * 2)",   # 2턴: 기억 속 x 사용
])
a = CodeAgent(tools=[], model=m, max_steps=3, verbosity_level=0)
print("1턴:", a.run("21을 기억해 둬"))
print("2턴:", a.run("그 값의 두 배는?", reset=False))
print("기억에 남은 스텝 수:", len(a.memory.steps))
'''
    ),
    md(
        """
> **주의**: `reset=False`이면 이전 대화가 계속 누적되어 토큰이 늘어납니다.
> 챗봇에서는 오래된 스텝을 잘라내는 별도 정책이 필요합니다.
"""
    ),
    md(
        """
## 9. 전체 그림 다시 보기
"""
    ),
    code(
        """
import lab
lab.draw_agent_loop()
lab.plot_timeline(a)
"""
    ),
    md(
        """
## 정리 — 루프의 여섯 개 나사

| 나사 | 파라미터 | 하는 일 |
|---|---|---|
| 스텝 상한 | `max_steps` | 폭주·비용 차단 |
| 재계획 | `planning_interval` | 장기 과제 방향 유지 |
| 답 검증 | `final_answer_checks` | 형식·정책 강제 |
| 실시간 감시 | `step_callbacks` | 로그·메트릭·중단 |
| 스트리밍 | `run(stream=True)` | UI 진행 표시 |
| 기억 유지 | `run(reset=False)` | 멀티턴 |

### 다음 노트북

**04. CodeAgent vs ToolCallingAgent** — 같은 과제를 두 방식으로 풀고 수치로 비교합니다.
"""
    ),
]
write(OUT / "03_에이전트_루프_해부.ipynb", c)


# =============================================================================
# 04. CodeAgent vs ToolCallingAgent
# =============================================================================
c = []
c += [
    md(
        """
# 04. CodeAgent vs ToolCallingAgent — 액션 공간(Action Space)의 선택

| 항목 | 내용 |
|---|---|
| 학습 목표 | 두 패러다임의 비용·정확도·보안 차이를 측정하고, 과제별로 선택한다 |
| 소요 시간 | 40분 |
| 실행 조건 | API 키 없이 비교 실험 가능 (대본 모델) |

이미 함수 호출(Function Calling)을 배웠다면 `ToolCallingAgent`는 익숙할 것입니다.
smolagents의 차별점은 **액션을 코드로 쓰는** `CodeAgent`입니다. 무엇이 달라지는지 숫자로 봅니다.
"""
    ),
]
c += install_cells()
c += [
    md(
        """
---

## 1. 같은 과제, 두 가지 액션 표현

과제: *"키보드 2개 가격에서 10% 할인한 금액"*

**ToolCallingAgent (JSON)**
```json
{"name": "get_price", "arguments": {"product": "키보드"}}
```
→ 관찰 → `{"name": "apply_discount", ...}` → 관찰 → ... → 4번의 모델 호출

**CodeAgent (Python)**
```python
price = get_price(product="키보드") * 2
final_answer(apply_discount(price=price, rate=0.1))
```
→ 1번의 모델 호출로 끝
"""
    ),
    code(
        '''
from smolagents import CodeAgent, ToolCallingAgent, tool
import lab

@tool
def get_price(product: str) -> int:
    """상품 단가(원)를 반환합니다.

    Args:
        product: 상품명 (예: "키보드")
    """
    return {"키보드": 89000, "마우스": 32000}.get(product, 0)

@tool
def apply_discount(price: int, rate: float) -> int:
    """금액에 할인율을 적용한 최종 금액을 반환합니다.

    Args:
        price: 원래 금액(원)
        rate: 할인율 0~1 (0.1 = 10%)
    """
    return int(price * (1 - rate))
'''
    ),
    code(
        '''
import time

# (A) CodeAgent: 한 스텝에 도구 2개 호출 + 산술
code_model = lab.ScriptedCodeModel([
    "price = get_price(product='키보드') * 2\\n"
    "final_answer(apply_discount(price=price, rate=0.1))"
])
t0 = time.time()
agent_code = CodeAgent(tools=[get_price, apply_discount], model=code_model,
                       max_steps=4, verbosity_level=0)
ans_code = agent_code.run("키보드 2개에서 10% 할인")
code_metrics = {
    "model_calls": code_model.calls,
    "tool_calls": sum(len(s.tool_calls or []) for s in agent_code.memory.steps
                      if type(s).__name__ == "ActionStep"),
    "seconds": time.time() - t0,
}
print("CodeAgent      :", ans_code, code_metrics)
'''
    ),
    code(
        '''
# (B) ToolCallingAgent: 도구당 1스텝 + 최종 답변 스텝
tool_model = lab.ScriptedToolModel([
    ("get_price", {"product": "키보드"}),
    ("get_price", {"product": "키보드"}),
    ("apply_discount", {"price": 178000, "rate": 0.1}),
    ("final_answer", {"answer": "160200원"}),
])
t0 = time.time()
agent_tool = ToolCallingAgent(tools=[get_price, apply_discount], model=tool_model,
                              max_steps=6, verbosity_level=0)
ans_tool = agent_tool.run("키보드 2개에서 10% 할인")
tool_metrics = {
    "model_calls": tool_model.calls,
    "tool_calls": sum(len(s.tool_calls or []) for s in agent_tool.memory.steps
                      if type(s).__name__ == "ActionStep"),
    "seconds": time.time() - t0,
}
print("ToolCallingAgent:", ans_tool, tool_metrics)
'''
    ),
    code(
        """
lab.plot_paradigm_compare(code_metrics, tool_metrics)
"""
    ),
    md(
        """
### 관찰

| 지표 | CodeAgent | ToolCallingAgent |
|---|---|---|
| 모델 호출 | 1 | 4 |
| 도구 호출 | 2 | 3 (중간 계산을 도구로 대체) |
| 중간 결과 | 파이썬 변수(무료) | 대화 이력(토큰) |

핵심 차이는 **중간 결과를 어디에 두는가**입니다.
코드 에이전트는 중간값을 변수에 두고, LLM은 그 값을 다시 읽지 않아도 됩니다.
ToolCalling 에이전트는 모든 중간값을 컨텍스트에 다시 넣습니다.
"""
    ),
    md(
        """
## 2. 왜 코드가 유리한가 — 세 가지 메커니즘

```mermaid
flowchart LR
    subgraph JSON["ToolCalling: 정보가 대화에 누적"]
        J1["가격 89,000"] --> J2["×2 = 178,000"] --> J3["−10% = 160,200"]
    end
    subgraph CODE["CodeAgent: 정보가 변수에 누적"]
        C1["price = 178000"] --> C2["apply_discount(price, 0.1)"] --> C3["160200"]
    end
```

1. **합성(Composition)** — 도구 호출을 인자로 중첩 가능. `f(g(x))`를 한 줄에.
2. **제어 흐름(Control Flow)** — 반복·조건·예외처리를 코드로. "10개 상품 각각"을 루프 한 번에.
3. **중간값 재사용** — 계산 결과가 컨텍스트를 왕복하지 않음 → 토큰·지연 감소.

논문(CodeAct)에서는 같은 과제에서 코드 액션이 **스텝 수 30% 감소, 성공률 향상**을 보고합니다.
"""
    ),
    md(
        """
## 3. 시스템 프롬프트 크기 비교

도구 명세가 프롬프트에 들어가는 방식도 다릅니다. 실제 길이를 재 봅니다.
"""
    ),
    code(
        """
print(f"CodeAgent 시스템 프롬프트      : {len(agent_code.system_prompt):,}자")
print(f"ToolCallingAgent 시스템 프롬프트: {len(agent_tool.system_prompt):,}자")
print()
print("--- ToolCallingAgent가 모델에 주는 도구 스키마 일부 ---")
sp = agent_tool.system_prompt
i = sp.find("get_price")
print(sp[max(0, i-200): i+600])
"""
    ),
    md(
        """
## 4. ToolCallingAgent의 실행 흔적 — JSON이 남기는 것
"""
    ),
    code(
        """
for s in agent_tool.memory.steps:
    if type(s).__name__ == "ActionStep":
        calls = [tc.name for tc in (s.tool_calls or [])]
        print(f"step {s.step_number}: {calls} → 관찰 {str(s.observations)[:40]}")
"""
    ),
    md(
        """
관찰이 매 스텝 컨텍스트에 다시 들어가는 것이 눈에 보입니다(문자열 누적).
"""
    ),
    md(
        """
## 5. 선택 기준

```mermaid
flowchart TD
    S["과제 시작"] --> Q1{"도구 호출이 1~2회로<br/>끝나는 단순 조회?"}
    Q1 -->|예| T1["ToolCallingAgent<br/>(단순·예측 가능)"]
    Q1 -->|아니오| Q2{"계산·반복·조건·데이터<br/>가공이 필요한가?"}
    Q2 -->|예| T2["CodeAgent<br/>(합성·제어흐름)"]
    Q2 -->|아니오| Q3{"코드 실행을 허용할 수<br/>없는 환경인가?"}
    Q3 -->|예| T3["ToolCallingAgent<br/>+ 엄격한 스키마"]
    Q3 -->|아니오| T2
```

| 기준 | CodeAgent | ToolCallingAgent |
|---|---|---|
| 다단계 계산·집계 | ◎ | △ (도구를 계속 추가해야) |
| 단순 1회 조회 | ○ (약간 과함) | ◎ |
| 감사·재현성 (실행 전 검토) | △ (코드 검토 필요) | ◎ (JSON 스키마 검증) |
| 샌드박스 없는 환경 | ✗ | ◎ |
| 오픈소스 소형 모델 | △ (코드 작성 능력 필요) | ○ (JSON은 상대적으로 쉬움) |
| 토큰 비용 | ◎ | △ |

> **실무 팁**: 처음엔 `ToolCallingAgent`로 안전하게 시작하고, 병목이 보이면 해당 서브태스크만 `CodeAgent`로 바꾸는
> 혼합 구성이 현실적입니다. 두 에이전트를 관리자-부하로 묶는 방법은 05에서 다룹니다.
"""
    ),
    md(
        """
## 6. 진짜 LLM으로 비교하려면 (선택)

키가 있다면 아래 셀이 실제 모델로 두 방식을 비교합니다. 스텝 수·시간은 모델에 따라 크게 달라집니다.
"""
    ),
    code(
        '''
if lab.USE_REAL_LLM:
    import time
    from smolagents import CodeAgent, ToolCallingAgent
    import lab

    task = "키보드 2개 가격에서 10% 할인한 금액을 알려줘"

    t0 = time.time()
    ca = CodeAgent(tools=[get_price, apply_discount], model=lab.make_model(verbose=False), max_steps=6)
    out_ca = ca.run(task)
    sec_ca = time.time() - t0

    t0 = time.time()
    ta = ToolCallingAgent(tools=[get_price, apply_discount], model=lab.make_model(verbose=False), max_steps=8)
    out_ta = ta.run(task)
    sec_ta = time.time() - t0

    print("CodeAgent      :", out_ca, f"| {len(ca.memory.steps)-1}스텝, {sec_ca:.1f}s")
    print("ToolCallingAgent:", out_ta, f"| {len(ta.memory.steps)-1}스텝, {sec_ta:.1f}s")
else:
    print("API 키가 없어 건너뜁니다. (HF_TOKEN 또는 OPENAI_API_KEY 설정 후 재실행)")
'''
    ),
    md(
        """
## 7. 함정

| 함정 | 설명 |
|---|---|
| 코드가 조용히 틀림 | 코드는 실행되지만 로직이 틀릴 수 있음 → `final_answer_checks`로 수치 범위 검증 |
| 대본 모델 결과를 일반화 | 위 비교는 메커니즘 설명용. 실제 성능은 모델·과제 의존 |
| ToolCalling에서 계산을 도구로 | "곱하기 도구"를 만드는 순간 도구 수가 폭발 → 코드 에이전트가 나은 이유 |
| 코드 실행 환경 무시 | `LocalPythonExecutor`는 샌드박스가 아님 (07에서) |

### 다음 노트북

**05. 멀티에이전트** — 관리자와 부하 에이전트로 역할을 나누는 법.
"""
    ),
]
write(OUT / "04_두_가지_에이전트.ipynb", c)
