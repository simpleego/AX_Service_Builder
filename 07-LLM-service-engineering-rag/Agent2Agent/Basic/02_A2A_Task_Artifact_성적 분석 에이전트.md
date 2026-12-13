# 예제 02. 성적 분석 에이전트 — Task와 Artifact

> 난이도: 하~중 | Google Colab | 공식 Python SDK | API 키 불필요

## 1. 학습 목표

점수 목록을 에이전트에게 보내면 총점, 평균, 학점을 계산합니다. 이번에는 단순 메시지 대신 Task로 작업 상태를 관리하고 Artifact에 구조화된 결과를 담아 반환합니다.

```mermaid
sequenceDiagram
    participant C as A2A 클라이언트
    participant A as 성적 분석 에이전트 (8762)
    C->>A: SendMessage (90, 80, 100)
    Note over A: Task 생성 → WORKING
    Note over A: Artifact 생성 → COMPLETED
    A-->>C: 완료된 Task와 Artifact (총점, 평균, 학점)
```

| 구성요소 | 역할 |
|---|---|
| Task | 식별자와 상태를 가진 작업 단위 |
| TaskStatus | 작업 진행 상태 (WORKING, COMPLETED 등) |
| Artifact | 작업 결과물 컨테이너 |
| Part (data) | Python 딕셔너리처럼 구조화된 결과 데이터 |

이 예제는 비스트리밍 요청입니다. 중간 상태는 서버에서 관리하며 클라이언트는 최종 Task를 받습니다. 새 노트북에서 셀 1~5를 순서대로 실행합니다.

## 2. Colab 실습 환경 설정 — 셀 1

새 Colab 노트북을 열고 CPU 런타임에서 아래 셀을 실행합니다. Python 3.10 이상이 필요합니다.

```python
%pip -q install "a2a-sdk[http-server]==1.3.0" uvicorn
```

패키지 설치 후 Colab에서 런타임 재시작을 요구하면 재시작하고 셀 2부터 실행합니다. SDK 버전은 실습 재현성을 위해 고정합니다. A2A 1.0 계열 인터페이스를 사용하므로 구형 0.3 예제의 import 문과 혼용하지 않습니다.

## 3. 공통 서버 실행 코드 — 셀 2

다음 코드는 에이전트의 소개서(Agent Card)를 만들고 A2A 서버를 Colab 내부에서 실행하는 공통 기반입니다. 처음에는 `make_app()`이 서버를 만들고, `run_server()`가 서버를 켜고 끈다는 것만 이해하면 됩니다.

```python
import asyncio
from contextlib import asynccontextmanager

import uvicorn
from starlette.applications import Starlette
from a2a.types import AgentCard, AgentCapabilities, AgentInterface, AgentSkill
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore


def make_app(executor, name, description, port):
    # Agent Card: 에이전트의 이름, 기능, 접속 주소를 등록
    skill = AgentSkill(
        id="main", name=name, description=description,
        tags=["education"]
    )
    card = AgentCard(
        name=name, description=description, version="1.0.0",
        default_input_modes=["text/plain"],
        default_output_modes=["application/json", "text/plain"],
        capabilities=AgentCapabilities(streaming=False),
        supported_interfaces=[AgentInterface(
            protocol_binding="JSONRPC",
            url=f"http://127.0.0.1:{port}/"
        )],
        skills=[skill]
    )

    # A2A SDK가 요청 처리와 작업 상태 관리를 담당
    handler = DefaultRequestHandler(
        agent_executor=executor,
        task_store=InMemoryTaskStore(),
        agent_card=card
    )
    routes = create_agent_card_routes(card)
    routes = list(routes) + list(create_jsonrpc_routes(handler, "/"))
    return Starlette(routes=routes)


@asynccontextmanager
async def run_server(app, port):
    # Colab의 이벤트 루프에서 서버를 동시에 실행
    config = uvicorn.Config(app, host="127.0.0.1", port=port,
                            log_level="warning")
    server = uvicorn.Server(config)
    job = asyncio.create_task(server.serve())
    try:
        # 서버가 준비될 때까지 최대 약 5초간 확인
        for _ in range(100):
            if server.started:
                break
            if job.done():
                await job
                raise RuntimeError("서버 시작 실패")
            await asyncio.sleep(0.05)
        else:
            raise RuntimeError("서버 시작 시간 초과")
        yield
    finally:
        # 실습 종료 시 서버도 종료하여 포트 충돌 방지
        server.should_exit = True
        await job
```

> `127.0.0.1`은 Colab 가상 머신 자체를 의미합니다. 외부에 서버를 공개할 필요가 없습니다. Colab은 이미 이벤트 루프를 사용하므로 `asyncio.run()` 대신 셀에서 `await` 또는 `async with`를 사용합니다.

## 4. 성적 분석 에이전트 구현 — 셀 3

```python
from a2a.server.agent_execution import AgentExecutor
from a2a.server.tasks import TaskUpdater
from a2a.helpers import (get_message_text, new_task_from_user_message,
                         new_data_artifact_update_event, new_text_message)
from a2a.types import TaskState


class GradeAgent(AgentExecutor):
    async def execute(self, context, event_queue):
        # 1. Task 생성 및 등록 (새 요청 기준)
        task = context.current_task
        if task is None:
            task = new_task_from_user_message(context.message)
            await event_queue.enqueue_event(task)

        updater = TaskUpdater(event_queue=event_queue,
                              task_id=task.id, context_id=task.context_id)
        # 2. 작업 중 상태로 변경
        await updater.update_status(state=TaskState.TASK_STATE_WORKING)
        print("서버: WORKING")

        # 3. 점수를 읽어 총점, 평균, 학점 계산
        try:
            text = get_message_text(context.message)
            scores = [int(x.strip()) for x in text.split(",")]
            if not all(0 <= score <= 100 for score in scores):
                raise ValueError("점수 범위 오류")
            total = sum(scores)
            average = total / len(scores)
            grade = ("A" if average >= 90 else "B" if average >= 80
                     else "C" if average >= 70 else "D" if average >= 60 else "F")
            result = {"total": total, "average": round(average, 2), "grade": grade}
        except ValueError:
            # 올바르지 않은 입력은 실패 상태로 마무리
            await updater.update_status(
                state=TaskState.TASK_STATE_FAILED,
                message=new_text_message("0~100의 정수를 쉼표로 구분하세요.")
            )
            return

        # 4. 구조화된 데이터를 Artifact로 등록
        await event_queue.enqueue_event(new_data_artifact_update_event(
            task_id=task.id, context_id=task.context_id,
            name="성적 분석 결과", data=result, media_type="application/json",
            last_chunk=True
        ))

        # 5. 작업 완료 상태로 변경
        await updater.update_status(state=TaskState.TASK_STATE_COMPLETED)
        print("서버: COMPLETED")

    async def cancel(self, context, event_queue):
        raise NotImplementedError("취소 기능 미지원")


app = make_app(GradeAgent(), "성적 분석 에이전트", "점수의 총점, 평균, 학점 계산", 8762)
```

## 5. Task를 받는 A2A 클라이언트 — 셀 4

```python
from a2a.client import ClientConfig, create_client
from a2a.helpers import new_text_message, get_data_parts, get_message_text
from a2a.types import Role, SendMessageRequest, TaskState


async def analyze_scores(text):
    client = await create_client("http://127.0.0.1:8762",
                                 client_config=ClientConfig(streaming=False))
    try:
        request = SendMessageRequest(message=new_text_message(
            text, role=Role.ROLE_USER
        ))
        async for response in client.send_message(request):
            if not response.HasField("task"):
                continue
            task = response.task
            print("Task ID:", task.id)
            print("상태:", TaskState.Name(task.status.state))
            if task.status.state != TaskState.TASK_STATE_COMPLETED:
                print("오류:", get_message_text(task.status.message))
                return None

            # Artifact의 data Part를 Python 객체로 변환
            for artifact in task.artifacts:
                print("Artifact 이름:", artifact.name)
                for data in get_data_parts(artifact.parts):
                    return data
        raise RuntimeError("Task 결과 없음")
    finally:
        await client.close()
```

## 6. 실행 및 확인 — 셀 5

```python
async with run_server(app, 8762):
    result = await analyze_scores("90, 80, 100")
    print("분석 결과:", result)
    assert result == {"total": 270, "average": 90, "grade": "A"}

    # 실패 상태도 확인
    assert await analyze_scores("90, 120") is None
```

### 예상 실행 결과

```text
서버: WORKING
서버: COMPLETED
Task ID: (실행할 때마다 달라지는 고유 ID)
상태: TASK_STATE_COMPLETED
Artifact 이름: 성적 분석 결과
분석 결과: {'total': 270.0, 'average': 90.0, 'grade': 'A'}
서버: WORKING
Task ID: (새로운 고유 ID)
상태: TASK_STATE_FAILED
오류: 0~100의 정수를 쉼표로 구분하세요.
```

> A2A 1.0 SDK의 데이터 Part는 protobuf Value를 사용하므로 정수가 실수로 복원될 수 있습니다. 딕셔너리의 필드 순서도 다를 수 있습니다. 의미는 동일합니다.

## 7. 핵심 정리 및 실습 미션

단순 인사 예제와 달리 이번에는 작업 ID와 상태가 존재하고, 결과를 메시지의 문자열이 아니라 구조화된 Artifact로 제공합니다. Task 생성과 결과 저장은 서버에서 이루어집니다.

- 입력을 `70, 75, 80`으로 바꾸고 학점이 C인지 확인합니다.
- `result`에 최고점과 최저점을 추가합니다.
- `task.context_id`와 `task.id`를 출력하고 두 식별자의 역할을 비교합니다.

## 참고 자료 및 실습 범위

- [A2A Python 공식 Quickstart](https://a2a-protocol.org/v1.0.1/tutorials/python/)
- [A2A SDK 1.0 마이그레이션 가이드](https://a2aproject.github.io/a2a-python/docs/migrations/v1_0/)
- [a2a-sdk 1.3.0 (PyPI)](https://pypi.org/project/a2a-sdk/1.3.0/)

이 예제는 A2A 통신을 학습하기 위한 로컬 교육용 코드입니다. LLM, API 키, 외부 서버, 인증은 사용하지 않습니다. 에이전트의 판단은 규칙 기반 Python 로직으로 단순화했지만, 통신 자체는 공식 A2A SDK의 HTTP/JSON-RPC를 사용합니다. 코드는 공식 API 문서에 맞춰 작성하고 Python 문법을 검사했으며, 실제 Colab 런타임에서의 종단 간 실행은 별도로 확인하지 못했습니다. 출력은 예상 예시입니다.

오류가 발생하면 설치한 SDK 버전을 `import importlib.metadata; print(importlib.metadata.version("a2a-sdk"))`로 확인하고, 포트 충돌 시 런타임을 재시작한 후 셀을 순서대로 실행합니다.
