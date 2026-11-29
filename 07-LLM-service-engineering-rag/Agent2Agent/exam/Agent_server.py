import uvicorn
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)
from agent_executor import HelloWorldAgentExecutor

if __name__ == '__main__':
    # 1. Agent Skill 정의
    skill = AgentSkill(
        id='hello_world',
        name='Hello World 인사',
        description='간단한 인사말을 반환합니다.',
        tags=['hello', 'greeting'],
        examples=['안녕', 'hello'],
    )

    # 2. Agent Card 정의
    agent_card = AgentCard(
        name='Hello World Agent',
        description='간단한 Hello World 인사를 반환하는 에이전트입니다.',
        url='http://localhost:9999/',
        version='1.0.0',
        defaultInputModes=['text'],
        defaultOutputModes=['text'],
        capabilities=AgentCapabilities(
            streaming=True,
            pushNotifications=False
        ),
        skills=[skill],
    )

    # 3. Request Handler 생성
    request_handler = DefaultRequestHandler(
        agent_executor=HelloWorldAgentExecutor(),
        task_store=InMemoryTaskStore(),
    )

    # 4. A2A Starlette Application 생성
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )

    # 5. Uvicorn으로 서버 실행
    uvicorn.run(
        server.build(),
        host='0.0.0.0',
        port=9999
    )
```[cite: 3, 4, 5, 6, 7]

*(참고: 위 코드를 실행하려면 같은 경로에 `HelloWorldAgentExecutor` 클래스가 정의된 `agent_executor.py` 파일이 함께 있어야 합니다.)*[cite: 4]
