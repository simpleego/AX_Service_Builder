# 예제 3. CrewAI 응용 — 쇼핑몰 할인 금액 계산 서비스

> 실습 환경: Google Colab / 난이도: 응용

## 1. 학습 목표

- Python 함수를 사용자 정의 Tool로 등록한다.
- Agent가 필요한 Tool을 호출하는 과정을 이해한다.
- Flow를 이용하여 Crew 실행 전후의 전체 업무 흐름을 제어한다.

LLM이 직접 할인 금액을 계산하는 대신 Python 함수를 호출하도록 지시한다.

## 2. Colab 환경 설정

### 셀 1. 패키지 설치

```python
!pip install -q crewai
```

### 셀 2. API 키 및 공통 모듈 설정

Colab 왼쪽 열쇠 아이콘(보안 비밀)에 `OPENAI_API_KEY`를 등록하고 노트북 액세스를 허용한다. 앞선 예제와 같은 노트북에서 실습하는 경우 셀 1~2는 생략할 수 있다.

```python
import os
from google.colab import userdata
from crewai import Agent, Task, Crew, Process, LLM

os.environ["OPENAI_API_KEY"] = userdata.get("OPENAI_API_KEY")

llm = LLM(
    model="openai/gpt-4o-mini",
    temperature=0.3
)
```

## 3. 실행 구조

```mermaid
flowchart TD
    subgraph F["Flow: 전체 업무 흐름"]
        S["@start: 상품 정보 준비<br/>50,000원 / 20% 할인"] --> A
        subgraph C["@listen: Crew 실행"]
            A["Agent: 쇼핑몰 상담원"] --- T["Task: 최종 결제 금액 안내"]
            A -->|도구 호출| D["Tool: 할인 계산기"]
            D -->|계산 결과 반환| A
        end
        T --> R["@listen: 최종 결과 출력<br/>결제 금액 40,000원"]
    end
```

## 4. 전체 코드

### 셀 3. Tool, Agent, Task, Crew 생성

```python
from crewai.tools import tool

# 1. 사용자 정의 도구 생성
@tool("할인 계산기")
def discount(price: int, rate: int) -> int:
    """상품 가격과 할인율을 받아 최종 가격을 계산한다."""
    return price * (100 - rate) // 100

# 2. 에이전트 생성
agent = Agent(
    role="쇼핑몰 상담원",
    goal="정확한 결제 금액을 안내한다.",
    backstory="쇼핑몰 고객 상담 전문가이다.",
    tools=[discount],
    llm=llm,
    verbose=True
)

# 3. 작업 생성
task = Task(
    description=(
        "{price}원 상품에 {rate}% 할인을 적용하라. "
        "반드시 할인 계산기 도구를 사용하라."
    ),
    expected_output="정상 가격, 할인 금액, 최종 결제 금액",
    agent=agent
)

# 4. 크루 생성
crew = Crew(
    agents=[agent],
    tasks=[task]
)
```

### 셀 4. Flow 생성 및 실행

```python
from crewai.flow.flow import Flow, start, listen

class ShoppingFlow(Flow):

    # 1단계: 상품 정보 준비
    @start()
    def get_product(self):
        return {"price": 50000, "rate": 20}

    # 2단계: 크루 실행
    @listen(get_product)
    async def calculate(self, data):
        result = await crew.kickoff_async(inputs=data)
        return result.raw

    # 3단계: 결과 출력
    @listen(calculate)
    def show_result(self, result):
        print(result)
        return result

# Flow 실행
flow = ShoppingFlow()
await flow.kickoff_async()
```

## 5. 실행 결과 예시

| 항목 | 금액 |
| --- | ---: |
| 정상 가격 | 50,000원 |
| 할인율 | 20% |
| 할인 금액 | 10,000원 |
| 최종 결제 금액 | 40,000원 |

계산식: `50000 * (100 - 20) // 100 = 40000`

### 추가 확인: 할인 계산 함수 테스트

```python
print(discount.run(price=50000, rate=20))  # 40000
print(discount.run(price=80000, rate=25))  # 60000
```

실습에서는 가격이 음수가 아니고 할인율이 0~100인 정수라고 가정한다. `verbose=True` 로그에서 실제 Tool 호출 여부를 확인한다. LLM에게 도구 사용을 지시하는 것만으로 호출을 항상 보장하지는 않는다.

## 6. 핵심 코드 이해

| 속성 및 함수 | 의미 |
| --- | --- |
| `@tool()` | 일반 Python 함수를 에이전트가 사용할 수 있는 도구로 등록 |
| `tools=[discount]` | 에이전트에게 도구 사용 권한 부여 |
| `Flow` | 전체 워크플로를 관리하는 클래스 |
| `@start()` | 워크플로의 시작 지점 |
| `@listen()` | 지정된 작업의 완료를 감지하여 다음 작업 실행 |
| `flow.kickoff_async()` | 전체 워크플로 실행 |

### Process와 Flow의 차이

```mermaid
flowchart TD
    subgraph F["Flow: 전체 애플리케이션 업무 흐름"]
        I[사용자 입력 및 데이터 준비] --> A
        subgraph C["Crew 내부의 Process"]
            A[Agent 1 / Task 1] --> B[Agent 2 / Task 2] --> D[Agent 3 / Task 3]
        end
        D --> O[결과 저장 및 사용자 출력]
    end
```

| 구분 | Process | Flow |
| --- | --- | --- |
| 제어 범위 | Crew 내부 | 전체 애플리케이션 |
| 주요 목적 | 에이전트의 작업 조정 | 업무 흐름 전체 제어 |
| 제어 대상 | Agent, Task | Crew, 함수, 데이터, 이벤트 |
| 처리 방식 | 순차적, 계층적 | 순차적, 이벤트 기반, 조건 분기 |
| 비유 | 주방 내부의 업무 절차 | 레스토랑 전체 운영 절차 |

Flow는 Crew 실행 외에도 일반 Python 함수 실행, 상태 관리, 조건 분기 등을 처리할 수 있다.

## 7. CrewAI 6대 핵심 구성요소 총정리

| 구성요소 | 핵심 역할 | 레스토랑 비유 | 코드 |
| --- | --- | --- | --- |
| Agent | 작업 수행 주체 | 요리사 | `Agent()` |
| Task | 수행할 작업 | 주문받은 요리 | `Task()` |
| Tool | 작업에 필요한 도구 | 칼, 오븐 | `@tool()` |
| Process | 팀 내부 작업 방식 | 조리 순서 | `Process.sequential` |
| Crew | 협업하는 조직 | 주방 요리팀 | `Crew()` |
| Flow | 전체 업무 흐름 | 주문부터 결제까지 | `Flow` |

## 8. 추가 실습 미션

부가세 계산 Tool을 추가하여 할인과 부가세가 적용된 결제 금액을 계산하도록 수정한다.

## 9. 학습 체크리스트

- [ ] Agent의 role, goal, backstory를 이해한다.
- [ ] Task를 생성하고 Agent에게 할당할 수 있다.
- [ ] Crew를 생성하고 실행할 수 있다.
- [ ] 여러 Agent가 작업 결과를 공유하도록 구성할 수 있다.
- [ ] Process의 순차적 처리 방식을 이해한다.
- [ ] Python 함수를 Tool로 등록할 수 있다.
- [ ] Agent가 필요한 Tool을 호출하는 과정을 이해한다.
- [ ] Flow를 이용하여 전체 업무 흐름을 제어할 수 있다.

> 참고: API 호출은 비용이 발생할 수 있다. 실행 결과는 설명용 예시이며 실제 Colab에서 API를 호출하여 검증하지 않았다.

공식 문서: [CrewAI Documentation](https://docs.crewai.com/)
