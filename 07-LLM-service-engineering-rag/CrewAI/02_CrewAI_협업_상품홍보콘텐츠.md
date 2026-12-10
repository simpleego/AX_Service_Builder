# 예제 2. CrewAI 초급 — 상품 홍보 콘텐츠 제작

> 실습 환경: Google Colab / 난이도: 초급

## 1. 학습 목표

- 여러 Agent와 Task를 구성한다.
- Process를 사용하여 순차적으로 작업을 처리한다.
- 이전 Task의 결과를 다음 Task에 전달한다.
- `inputs`를 활용하여 외부 데이터를 전달한다.

## 2. Colab 환경 설정

### 셀 1. 패키지 설치

```python
!pip install -q crewai
```

### 셀 2. API 키 및 공통 모듈 설정

Colab 왼쪽 열쇠 아이콘(보안 비밀)에 `OPENAI_API_KEY`를 등록하고 노트북 액세스를 허용한다. 예제 1과 같은 노트북에서 실습하는 경우 셀 1~2는 생략할 수 있다.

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
    U[신제품: 무선 이어폰] --> A
    subgraph C["Crew: Process.sequential"]
        A["Agent 1: 마케팅 분석가"] --> T1["Task 1: 판매 전략 분석"]
        T1 -->|분석 결과 전달| B["Agent 2: 카피라이터"]
        B --> T2["Task 2: 광고 문구 작성"]
    end
    T2 --> R[최종 홍보 콘텐츠]
```

## 4. 전체 코드

### 셀 3. 다중 Agent 및 Task 생성과 실행

```python
# 1. 에이전트 생성
analyst = Agent(
    role="마케팅 분석가",
    goal="상품의 효과적인 판매 전략을 분석한다.",
    backstory="소비자 행동 분석 전문가이다.",
    llm=llm,
    verbose=True
)

writer = Agent(
    role="카피라이터",
    goal="매력적인 광고 문구를 작성한다.",
    backstory="광고 콘텐츠 제작 전문가이다.",
    llm=llm,
    verbose=True
)

# 2. 작업 생성
task1 = Task(
    description="{product}의 판매 전략을 분석하라.",
    expected_output="주요 고객층과 판매 전략 3가지",
    agent=analyst
)

task2 = Task(
    description="분석 결과를 바탕으로 광고 문구를 작성하라.",
    expected_output="광고 제목과 SNS 홍보 문구 3개",
    agent=writer,
    context=[task1]
)

# 3. 크루 생성
crew = Crew(
    agents=[analyst, writer],
    tasks=[task1, task2],
    process=Process.sequential
)

# 4. 실행
result = await crew.kickoff_async(
    inputs={"product": "무선 이어폰"}
)

print(result.raw)
```

## 5. 실행 결과 예시

### Agent 1: 마케팅 분석가

- 주요 고객층: 20~30대 직장인 및 대학생
- 판매 전략: 휴대성, 편의성, 디자인 강조

### Agent 2: 카피라이터

**광고 제목: 선 없이 즐기는 자유로운 일상**

- 복잡한 일상, 음악만큼은 자유롭게!
- 출근길부터 운동까지 당신의 음악과 함께.
- 가볍게 착용하고 자유롭게 움직이세요.

## 6. 핵심 코드 이해

| 속성 및 함수 | 의미 |
| --- | --- |
| `agents=[analyst, writer]` | 복수의 에이전트 등록 |
| `tasks=[task1, task2]` | 복수의 작업 등록 |
| `context=[task1]` | 이전 작업의 결과를 현재 작업에 전달 |
| `Process.sequential` | 등록된 작업 순서대로 실행 |
| `inputs` | 실행 시 외부 데이터 전달 |
| `{product}` | 입력 데이터가 삽입되는 변수 위치 |

### Process의 종류

| 구분 | Sequential | Hierarchical |
| --- | --- | --- |
| 의미 | 순차적 처리 | 계층적 처리 |
| 작업 방식 | 지정된 순서로 실행 | 관리자가 작업을 조정 |
| 관리자 Agent | 불필요 | 필요(또는 관리자 LLM) |
| 적합한 작업 | 정해진 업무 절차 | 관리 및 조정이 필요한 업무 |

```mermaid
flowchart TD
    subgraph S[Sequential]
        S1[Task 1] --> S2[Task 2] --> S3[Task 3]
    end
    subgraph H[Hierarchical]
        M[Manager] --> A1[Agent 1]
        M --> A2[Agent 2]
        M --> A3[Agent 3]
    end
```

**핵심:** 여러 에이전트가 각자의 전문성을 바탕으로 작업을 수행하고, 앞선 작업의 결과를 다음 작업에서 활용한다.

## 7. 추가 실습 미션

검토 전문가 Agent와 Task를 추가하여 광고 문구를 평가하고 수정하도록 구성한다. `context=[task2]`를 활용해 본다.

## 8. 학습 체크리스트

- [ ] 복수의 Agent와 Task를 구성할 수 있다.
- [ ] Process의 순차적 처리 방식을 이해한다.
- [ ] 여러 Agent가 작업 결과를 공유하도록 구성할 수 있다.

> 참고: API 호출은 비용이 발생할 수 있다. 실행 결과는 설명용 예시이며 실제 Colab에서 API를 호출하여 검증하지 않았다.

공식 문서: [CrewAI Documentation](https://docs.crewai.com/)
