# 예제 1. CrewAI 기초 — 여행 일정 추천 서비스

> 실습 환경: Google Colab / 난이도: 기초

## 1. 학습 목표

- Agent, Task, Crew의 관계를 이해한다.
- 하나의 에이전트에게 작업을 할당하고 실행한다.
- LLM의 실행 결과를 확인한다.

## 2. Colab 환경 설정

### 셀 1. 패키지 설치

```python
!pip install -q crewai
```

### 셀 2. API 키 및 공통 모듈 설정

Colab 왼쪽 열쇠 아이콘(보안 비밀)에 `OPENAI_API_KEY`를 등록하고 노트북 액세스를 허용한다. 별도의 GPU는 필요하지 않다.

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
    U[사용자 요청: 제주도 1박 2일 여행] --> A
    subgraph C["Crew: 여행 기획팀"]
        A["Agent: 여행 전문가"] --> T["Task: 여행 일정 작성"]
    end
    T --> R[여행 일정표 출력]
```

## 4. 전체 코드

### 셀 3. Agent, Task, Crew 생성 및 실행

```python
# 1. 에이전트 생성
agent = Agent(
    role="여행 전문가",
    goal="사용자에게 최적의 여행 일정을 추천한다.",
    backstory="국내 여행 전문 가이드이다.",
    llm=llm,
    verbose=True
)

# 2. 작업 생성
task = Task(
    description="제주도 1박 2일 여행 일정을 작성하라.",
    expected_output="날짜별 관광지와 식사 일정",
    agent=agent
)

# 3. 크루 생성
crew = Crew(
    agents=[agent],
    tasks=[task]
)

# 4. 실행
result = await crew.kickoff_async()

print(result.raw)
```

## 5. 실행 결과 예시

### 1일 차

| 시간 | 일정 |
| --- | --- |
| 09:00 | 제주공항 도착 |
| 10:30 | 함덕해수욕장 |
| 12:00 | 고기국수 식사 |
| 14:00 | 성산일출봉 |
| 18:00 | 흑돼지 저녁 식사 |

### 2일 차

| 시간 | 일정 |
| --- | --- |
| 09:00 | 숙소 출발 |
| 10:00 | 오설록 티뮤지엄 |
| 12:00 | 갈치조림 식사 |
| 14:00 | 협재해수욕장 |
| 17:00 | 제주공항 이동 |

## 6. 핵심 코드 이해

| 속성 및 함수 | 의미 |
| --- | --- |
| `role` | 에이전트의 역할 |
| `goal` | 에이전트의 목표 |
| `backstory` | 에이전트의 배경 및 전문성 |
| `description` | 수행해야 하는 작업 |
| `expected_output` | 기대하는 결과물 |
| `agent` | 작업을 담당하는 에이전트 |
| `agents` | 작업에 참여할 에이전트 목록 |
| `tasks` | 수행할 작업 목록 |
| `kickoff_async()` | 비동기 방식으로 작업 실행 |
| `verbose=True` | 작업 진행 과정 출력 |
| `result.raw` | 최종 결과의 원문 |

**핵심:** Agent는 일을 수행하는 사람이고, Task는 수행할 업무이며, Crew는 사람과 업무를 결합한 팀이다.

## 7. 추가 실습 미션

여행 전문가를 헬스 트레이너로 변경하여 일주일 운동 계획을 작성하도록 수정한다.

## 8. 학습 체크리스트

- [ ] Agent의 role, goal, backstory를 이해한다.
- [ ] Task를 생성하고 Agent에게 할당할 수 있다.
- [ ] Crew를 생성하고 실행할 수 있다.

> 참고: Colab 환경을 고려하여 `await`를 사용한다. API 호출은 비용이 발생할 수 있다. 실행 결과는 설명용 예시이며 실제 Colab에서 API를 호출하여 검증하지 않았다. 실시간 여행 정보는 조회하지 않는다.

공식 문서: [CrewAI Documentation](https://docs.crewai.com/)
