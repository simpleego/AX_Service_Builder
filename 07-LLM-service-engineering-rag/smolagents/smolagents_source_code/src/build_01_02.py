from pathlib import Path

from nbgen import code, install_cells, md, write

OUT = Path(__file__).resolve().parent.parent / "notebooks"
OUT.mkdir(exist_ok=True)

# =============================================================================
# 01. 첫 에이전트
# =============================================================================
c = []
c += [
    md(
        """
# 01. 첫 에이전트 — 12줄로 끝내는 코드 에이전트

| 항목 | 내용 |
|---|---|
| 학습 목표 | `CodeAgent`를 만들고 실행하며, 실행 로그에서 **생각 → 코드 → 관찰**의 흐름을 읽는다 |
| 선수 지식 | LLM API 호출, 함수 정의, ReAct 개념 |
| 소요 시간 | 25분 |
| 실행 조건 | API 키 없이 실행 가능(대본 모델) / 키가 있으면 진짜 LLM으로 동일 코드 실행 |
"""
    ),
]
c += install_cells()
c += [
    md(
        """
---

## 1. 모델 연결 — smolagents는 '두뇌'를 갈아 끼운다

에이전트의 성능은 결국 `Model` 객체가 결정합니다. smolagents는 모델을 **얇은 어댑터**로 감싸서,
같은 에이전트 코드로 HF Inference, OpenAI, Anthropic, Ollama, 로컬 모델을 모두 쓸 수 있습니다.

| 경로 | 클래스 | 준비물 | 특징 |
|---|---|---|---|
| Hugging Face Inference Providers | `InferenceClientModel` | `HF_TOKEN` | 설치 기본값, 무료 크레딧, 모델 교체 쉬움 |
| OpenAI 호환 서버 | `OpenAIModel` / `OpenAIServerModel` | `OPENAI_API_KEY` | `smolagents[openai]`, vLLM·Together 등 호환 |
| 100+ 프로바이더 | `LiteLLMModel` | 각 프로바이더 키 | `smolagents[litellm]`, Anthropic/Gemini/Ollama |
| 로컬 추론 | `TransformersModel`, `MLXModel` | GPU/Apple Silicon | 비용 0, 속도 느림 |

`lab.make_model()`은 위 경로를 자동으로 골라 줍니다. 키가 하나도 없으면 **대본 모델**로 떨어집니다.
"""
    ),
    code(
        """
import lab

print("HF_TOKEN 있음      :", bool(lab.HF_TOKEN))
print("OPENAI_API_KEY 있음 :", bool(lab.OPENAI_API_KEY))
print("실제 LLM 사용       :", lab.USE_REAL_LLM)
"""
    ),
    md(
        """
> **Colab에서 키 넣는 법(권장)**
> 1. 왼쪽 사이드바의 열쇠 아이콘(Secrets) 클릭
> 2. `HF_TOKEN` 이름으로 토큰 저장 → 해당 노트북 접근 허용
> 3. 위 셀을 다시 실행
>
> 코드에 키를 직접 쓰지 마세요. 노트북을 공유하면 키도 함께 공유됩니다.
"""
    ),
    md(
        """
## 2. 도구 하나, 에이전트 하나

에이전트의 최소 구성은 **모델 + 도구 목록**입니다. 여기에 '무엇을 하는 에이전트인지' 설명을 붙이면 됩니다.

아래 셀은 세 가지를 한 번에 보여줍니다.
1. `@tool` 데코레이터로 파이썬 함수를 도구로 승격
2. `CodeAgent` 생성 (`max_steps`로 폭주 방지)
3. `agent.run()` 호출

키가 없을 때는 `script=`에 **모델이 뱉었을 코드**를 미리 적어 둡니다. 즉 "LLM이 이런 코드를 쓴다고 치자"로
루프를 재현하는 것이고, 키가 있으면 `script`는 무시되고 진짜 모델이 판단합니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent, tool

@tool
def add(a: int, b: int) -> int:
    """두 정수를 더합니다.

    Args:
        a: 첫 번째 정수
        b: 두 번째 정수
    """
    return a + b

model = lab.make_model(script=[
    "total = add(a=3, b=4)\\nprint('중간 합:', total)",
    "final_answer(total * 2)",
])

agent = CodeAgent(tools=[add], model=model, max_steps=5)
result = agent.run("3과 4를 더한 뒤 2배로 만들어 줘")
print("\\n▶ 최종 답:", result)
'''
    ),
    md(
        """
### 방금 무슨 일이 일어났나

`agent.run()`은 내부적으로 다음을 반복합니다.

1. 지금까지의 대화(기억)를 프롬프트로 조립
2. 모델에게 "다음 코드를 써라" 요청
3. 코드 블록을 파싱해 **파이썬 실행기**에서 실행
4. 실행 결과(표준출력, 마지막 값, 오류)를 **관찰**로 기억에 추가
5. `final_answer(...)`가 호출되면 종료

`ToolCallingAgent`는 3번이 "JSON 도구 호출"이라는 점만 다릅니다.
"""
    ),
    md(
        """
## 3. 에이전트가 보는 세계 — 시스템 프롬프트 엿보기

모델은 여러분의 도구를 **텍스트 명세**로만 압니다. 아래를 보면 "도구 docstring이 왜 중요한가"가 바로 이해됩니다.
"""
    ),
    code(
        """
sp = agent.system_prompt
print(f"시스템 프롬프트 길이: {len(sp):,}자\\n")
print(sp[:2600])
print("\\n... (이하 생략) ...")
"""
    ),
    md(
        """
## 4. 실행 흔적 읽기 — 디버깅의 90%는 여기서 끝난다

`agent.memory.steps`에 모든 스텝이 남습니다. 표로 뽑아 봅니다.
"""
    ),
    code(
        """
import lab

print("스텝 종류:", [type(s).__name__ for s in agent.memory.steps])
print()
lab.print_trace(agent)
"""
    ),
    code(
        """
lab.steps_table(agent)
"""
    ),
    md(
        """
### 로그 해석 치트시트

| 증상 | 원인 | 처방 |
|---|---|---|
| `InterpreterError: The variable x is not defined` | 앞 스텝에서 변수를 만들지 않았거나 이름이 다름 | 스텝을 잘게 쪼개고, 첫 스텝에서 변수 생성 |
| `Import of os is not allowed` | 허용 목록에 없는 모듈 | `additional_authorized_imports=['os']` (신중히) |
| 같은 코드 반복 | 관찰이 오류인데 모델이 학습하지 못함 | 도구 에러 메시지를 친절하게, `max_steps` 축소 |
| `Reached max steps` | 종료 조건 미충족 | `final_answer` 유도 문구, 스텝 한도 상향 |
| 답이 영어로 나옴 | 시스템 프롬프트 기본값 | `instructions="항상 한국어로 답하세요"` |
"""
    ),
    md(
        """
## 5. 루프를 그림으로

숫자와 로그만 보면 감이 안 옵니다. 구조를 그려 봅니다.
"""
    ),
    code("lab.draw_agent_loop()"),
    md(
        """
## 6. 연습 문제

1. `multiply(a, b)` 도구를 추가하고 "6 곱하기 7"을 시켜 보세요.
2. `max_steps=2`로 줄이고, 일부러 3스텝이 필요한 작업을 시켜 보세요. 어떤 결과가 돌아오나요?
3. `CodeAgent(..., instructions="항상 한국어로, 숫자는 천 단위 콤마로 답하세요")`를 붙여 차이를 확인하세요.

아래는 참고 구현입니다(대본 모델 기준으로도 실행됩니다).
"""
    ),
    code(
        '''
from smolagents import CodeAgent, tool
import lab

@tool
def multiply(a: int, b: int) -> int:
    """두 정수를 곱합니다.

    Args:
        a: 첫 번째 정수
        b: 두 번째 정수
    """
    return a * b

model2 = lab.make_model(script=[
    "answer = multiply(a=6, b=7)\\nprint(answer)",
    "final_answer(answer)",
])
agent2 = CodeAgent(
    tools=[multiply],
    model=model2,
    max_steps=5,
    instructions="항상 한국어로, 숫자는 천 단위 콤마로 답하세요.",
    verbosity_level=0,
)
print("▶", agent2.run("6 곱하기 7은?"))
'''
    ),
    md(
        """
### max_steps 실험 (2번 문제)
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

# 일부러 3스텝이 필요한 대본: 3번째에야 final_answer 호출
stubborn = lab.make_model(script=[
    "a = 1",
    "b = a + 1",
    "final_answer(a + b)",
])
agent3 = CodeAgent(tools=[], model=stubborn, max_steps=2, verbosity_level=0)
res = agent3.run("1+2", return_full_result=True)
print("state  :", res.state)
print("output :", repr(res.output))
'''
    ),
    md(
        """
`max_steps`를 넘기면 예외 대신 **마지막 코드 문자열이 그대로 반환**되고, `state`는 `"max_steps_error"`가 됩니다.
운영 코드에서는 `return_full_result=True`로 받아 상태를 반드시 확인하세요.
"""
    ),
    md(
        """
---
### 다음 노트북

**02. 도구 설계** — 에이전트의 성능은 도구 설계에서 갈립니다.
"""
    ),
]
write(OUT / "01_첫_에이전트.ipynb", c)


# =============================================================================
# 02. 도구 설계
# =============================================================================
c = []
c += [
    md(
        """
# 02. 도구 설계 — 에이전트의 손

| 항목 | 내용 |
|---|---|
| 학습 목표 | `@tool` / `Tool` 서브클래스 / 출력 스키마를 상황에 맞게 쓰고, 도구 입도를 설계한다 |
| 소요 시간 | 35분 |
| 핵심 명제 | **모델이 도구를 잘못 쓰는 원인의 80%는 도구 설명과 입도에 있다** |
"""
    ),
]
c += install_cells()
c += [
    md(
        """
---

## 1. 도구의 최소 요건

`@tool`은 함수를 `Tool` 객체로 감쌉니다. 이때 **네 가지**가 프롬프트에 들어갑니다.

| 요소 | 어디서 오나 | 없으면 |
|---|---|---|
| 이름 | 함수명 | `tool` 생성 실패 또는 의미 없는 이름 |
| 설명 | docstring 첫 부분 | 모델이 언제 써야 할지 모름 |
| 입력 | 타입힌트 + `Args:` | 인자 형식을 추측 → 오류 |
| 출력 | 반환 타입힌트 | 관찰 형식이 불안정 |

아래처럼 **일부러 나쁜 도구**를 만들어 차이를 확인합니다.
"""
    ),
    code(
        '''
from smolagents import tool

try:
    @tool
    def t1(x) -> str:
        """검색"""
        return str(x)
except Exception as e:
    print("도구 생성 실패:", type(e).__name__)
    print("사유:", e)
'''
    ),
    md(
        """
`TypeHintParsingException: Argument x is missing a type hint` — smolagents는 타입힌트를 **필수**로 요구합니다.
(스키마를 만들 수 없으면 모델에게 도구를 설명할 방법이 없기 때문입니다.)
아래처럼 고치면 스펙이 생성됩니다.
"""
    ),
    code(
        '''
from smolagents import tool

@tool
def search_faq(keyword: str) -> str:
    """사내 FAQ에서 키워드가 포함된 항목을 찾아 반환합니다. 정책·절차 질문에 사용하세요.

    Args:
        keyword: 찾을 키워드 (예: "환불", "배송", "멤버십")
    """
    faq = {
        "환불": "구매 후 14일 이내 전액 환불, 이후 50% 환불.",
        "배송": "평일 14시 이전 결제 시 당일 출고, 도서산간 2일 추가.",
        "멤버십": "연 39,000원, 무료배송 5회 및 5% 상시 할인.",
    }
    hits = [f"{k}: {v}" for k, v in faq.items() if keyword in k]
    return "\\n".join(hits) if hits else "일치하는 FAQ가 없습니다."

print(search_faq.inputs)
print(search_faq("환불"))
'''
    ),
    md(
        """
## 2. `Tool` 서브클래스 — 상태·스키마·재사용이 필요할 때

`@tool`은 간단하지만 (1) 인스턴스 상태를 가질 수 없고 (2) 출력 스키마를 세밀하게 못 정합니다.
그럴 때는 `Tool`을 상속합니다. 특히 **`output_schema`**는 모델이 관찰 결과를 구조적으로 이해하게 만듭니다.
"""
    ),
    code(
        '''
from smolagents import Tool

class SalesTool(Tool):
    name = "sales_summary"
    description = "월별 매출 데이터를 집계합니다. 매출·건수·평균 단가를 구조화된 JSON으로 반환합니다."
    inputs = {
        "month": {"type": "string", "description": "조회 월 (형식: YYYY-MM, 예: 2026-11)"}
    }
    output_type = "object"
    output_schema = {
        "type": "object",
        "properties": {
            "month": {"type": "string"},
            "orders": {"type": "integer"},
            "revenue": {"type": "number"},
            "avg_price": {"type": "number"},
        },
        "required": ["month", "orders", "revenue"],
    }

    def __init__(self, data: dict):
        self.data = data          # 인스턴스 상태를 가질 수 있음
        super().__init__()

    def forward(self, month: str) -> dict:
        rows = [r for r in self.data["rows"] if r["month"] == month]
        revenue = sum(r["price"] * r["qty"] for r in rows)
        orders = sum(r["qty"] for r in rows)
        return {
            "month": month,
            "orders": orders,
            "revenue": revenue,
            "avg_price": round(revenue / orders, 1) if orders else 0.0,
        }

DATA = {"rows": [
    {"month": "2026-11", "price": 12000, "qty": 3},
    {"month": "2026-11", "price": 8000, "qty": 2},
    {"month": "2026-10", "price": 15000, "qty": 1},
]}

sales = SalesTool(DATA)
print(sales("2026-11"))
'''
    ),
    md(
        """
> **주의**: `Tool` 서브클래스는 `super().__init__()`을 반드시 호출해야 합니다.
> 그래야 입력 검증기와 이름/설명 검증이 세팅됩니다.
"""
    ),
    md(
        """
## 3. 실전 도구 3종 세트

에이전트용 도구는 대체로 세 부류입니다. **조회(Retrieval) · 계산(Computation) · 행동(Action)**.
앞의 두 개를 만들어 에이전트에 붙입니다(행동 도구는 06·07에서).
"""
    ),
    code(
        '''
import pandas as pd

# 실습용 매출 CSV 만들기
df = pd.DataFrame({
    "order_id": [1001, 1002, 1003, 1004, 1005],
    "month": ["2026-11", "2026-11", "2026-11", "2026-10", "2026-10"],
    "product": ["키보드", "마우스", "모니터", "키보드", "케이블"],
    "unit_price": [89000, 32000, 310000, 89000, 9000],
    "qty": [1, 2, 1, 3, 5],
    "customer": ["A", "B", "C", "A", "D"],
})
df.to_csv("sales.csv", index=False)
df
'''
    ),
    code(
        '''
from decimal import Decimal
from smolagents import tool

@tool
def calc_revenue(unit_price: float, qty: int, discount_rate: float = 0.0) -> str:
    """단가·수량·할인율로 매출액을 계산합니다. 부동소수점 오차를 피하기 위해 Decimal을 사용합니다.

    Args:
        unit_price: 단가(원)
        qty: 수량
        discount_rate: 할인율 0~1 (예: 0.1은 10% 할인)
    """
    total = Decimal(str(unit_price)) * Decimal(qty) * (Decimal("1") - Decimal(str(discount_rate)))
    return f"{total.quantize(Decimal('1')):,}원"

@tool
def query_sales(month: str, product: str = "") -> str:
    """매출 CSV에서 조건에 맞는 주문 내역을 조회해 표 형태의 문자열로 반환합니다.

    Args:
        month: 조회 월 (YYYY-MM)
        product: 상품명 필터. 빈 문자열이면 전체 상품
    """
    d = pd.read_csv("sales.csv")
    d = d[d["month"] == month]
    if product:
        d = d[d["product"] == product]
    if d.empty:
        return "조건에 맞는 주문이 없습니다."
    d["amount"] = d["unit_price"] * d["qty"]
    return d[["order_id", "product", "qty", "amount"]].to_string(index=False)

print(calc_revenue(unit_price=89000, qty=3, discount_rate=0.1))
print(query_sales(month="2026-11"))
'''
    ),
    md(
        """
### 도구를 에이전트에 붙이기

여기서 주목할 점: **모델은 표를 직접 계산하지 않습니다.** `query_sales`가 만든 문자열을 코드에서 `sum()`으로 집계합니다.
이것이 코드 에이전트의 핵심 이점입니다(04에서 자세히).
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent

model = lab.make_model(script=[
    "d = query_sales(month='2026-11')\\nprint(d)",
    "total = sum([89000*1, 32000*2, 310000*1])\\nprint('합계', total)\\nfinal_answer(f'2026-11 매출 합계는 {total:,}원입니다.')",
])
agent = CodeAgent(tools=[query_sales, calc_revenue], model=model, max_steps=6)
print("▶", agent.run("2026년 11월 매출 합계를 구해 줘"))
'''
    ),
    md(
        """
## 4. 모델이 실제로 보는 도구 명세

`CodeAgent`는 도구를 **파이썬 함수 시그니처 + docstring** 형태로 보여줍니다.
(참고: `ToolCallingAgent`는 같은 정보를 JSON 스키마로 보여줍니다.)
**이 텍스트만 보고 모델이 도구를 고릅니다.**
"""
    ),
    code(
        """
sp = agent.system_prompt
start = sp.find("you only have access to these tools")
print(sp[start:start + 1500])
"""
    ),
    md(
        """
### 관찰: 설명이 곧 인터페이스

- `description`은 "무엇을 하는가" + **"언제 쓰는가"**를 함께 써야 합니다.
- 인자 설명에는 **형식 예시**를 넣으세요(`YYYY-MM`). 형식 오류의 대부분이 여기서 줄어듭니다.
- 반환값이 길면 잘라서 주세요. 관찰이 길면 컨텍스트가 터집니다(도구가 `[:2000]` 등으로 절단).
"""
    ),
    md(
        """
## 5. 도구 입도(Granularity) — 굵게 vs 잘게

같은 일을 하는 두 설계를 비교합니다.

| 설계 | 도구 | 장점 | 단점 |
|---|---|---|---|
| 굵게 (coarse) | `monthly_report(month)` | 스텝·토큰 절약, 재현성 | 유연성 낮음, 새 요구마다 도구 추가 |
| 잘게 (fine) | `load_sales`, `filter_month`, `sum_amount` | 조합 자유 | 스텝 증가, 모델 실수 여지 |

코드 에이전트에서는 **잘게 만든 도구를 코드로 조합**하는 쪽이 대체로 유리합니다.
모델 호출 없이 파이썬이 루프·조건·집계를 처리하기 때문입니다. 실제로 세어 봅니다.
"""
    ),
    code(
        '''
import lab
from smolagents import CodeAgent, tool

@tool
def monthly_report(month: str) -> str:
    """해당 월의 매출 요약(건수·합계·평균)을 반환합니다.

    Args:
        month: 조회 월 (YYYY-MM)
    """
    d = pd.read_csv("sales.csv")
    d = d[d["month"] == month]
    total = int((d["unit_price"] * d["qty"]).sum())
    return f"건수 {int(d['qty'].sum())}건, 합계 {total:,}원, 평균단가 {int(total/max(d['qty'].sum(),1)):,}원"

coarse_script = ["r = monthly_report(month='2026-11')\\nprint(r)", "final_answer(r)"]
agent_coarse = CodeAgent(
    tools=[monthly_report],
    model=lab.make_model(script=coarse_script, verbose=False),
    max_steps=5,
)
agent_coarse.run("2026-11 매출 요약")
print("굵은 도구 → 모델 호출:", agent_coarse.model.calls, "회")
'''
    ),
    code(
        '''
fine_script = [
    "d = query_sales(month='2026-11')\\nprint(d)",
    "total = sum([89000*1, 32000*2, 310000*1])\\nprint(total)",
    "final_answer(f'{total:,}원')",
]
agent_fine = CodeAgent(
    tools=[query_sales, calc_revenue],
    model=lab.make_model(script=fine_script, verbose=False),
    max_steps=6,
)
agent_fine.run("2026-11 매출 합계")
print("잘게 만든 도구 → 모델 호출:", agent_fine.model.calls, "회")
print()
print("※ 대본 모델은 스텝 수를 사람이 정하므로, 실제 LLM에서는 '코드로 묶는 능력'이 차이를 만듭니다.")
print("   진짜 비교는 04에서 CodeAgent vs ToolCallingAgent로 합니다.")
'''
    ),
    md(
        """
## 6. 도구 설계 체크리스트

- [ ] 이름이 동사+명사인가 (`search_faq`, `calc_revenue`)
- [ ] docstring에 **언제 쓰는지**가 있는가
- [ ] 인자에 형식 예시가 있는가
- [ ] 실패 시 빈 문자열 대신 **이유가 담긴 문자열**을 반환하는가
- [ ] 반환값 길이를 상한으로 자르는가
- [ ] 부작용(쓰기·전송·결제) 도구는 별도 이름으로 분리했는가
- [ ] 같은 일을 하는 도구가 두 개 있지 않은가 (모델이 헷갈린다)
- [ ] 타입힌트가 실제 반환과 일치하는가 (`-> dict`인데 `str` 반환 금지)

### 안티패턴

| 안티패턴 | 왜 나쁜가 |
|---|---|
| `do_everything(query)` 하나만 제공 | 모델이 인자에 모든 의도를 욱여넣어 실패 |
| 예외를 그대로 던짐 | 관찰이 스택트레이스로 가득 차 컨텍스트 낭비 |
| 도구가 LLM을 다시 호출 | 지연·비용 폭증, 디버깅 불가 |
| 인증키를 도구 인자로 받음 | 프롬프트에 비밀키가 노출 |
"""
    ),
    md(
        """
---
### 다음 노트북

**03. 에이전트 루프 해부** — 대본 모델로 루프를 완전히 통제하며 내부를 뜯어봅니다.
"""
    ),
]
write(OUT / "02_도구_설계.ipynb", c)
