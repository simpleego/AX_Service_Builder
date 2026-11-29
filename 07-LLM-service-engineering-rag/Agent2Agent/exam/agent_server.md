
# A2A 서버와 클라이언트 간 요청 처리 아키텍쳐

<img width="1200" height="896" alt="image" src="https://github.com/user-attachments/assets/33063eb3-fa02-4d14-8c67-ca511f9bd986" />

<img width="1200" height="896" alt="image" src="https://github.com/user-attachments/assets/63aac0ab-ddee-4643-b606-c4cda36c5a27" />



```python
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
```


```python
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
```

```python
# 3. Request Handler 생성
request_handler = DefaultRequestHandler(
    agent_executor=HelloWorldAgentExecutor(),
    task_store=InMemoryTaskStore(),
)
```

```python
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
```


```python
if __name__ == '__main__':
    # 1. Agent Skill 정의
    skill = AgentSkill(
        id='hello_world',
        name='Hello World 인사',
        description='간단한 인사말을 반환합니다.',
        tags=['hello', 'greeting'],
        examples=['안녕', 'hello'],
    )
```

```python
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
```

제공된 이미지는 앞서 작성한 A2A(Agent-to-Agent) 서버를 실행하고, **Agent Card가 정상적으로 노출되는지 확인하는 방법**을 안내하고 있습니다.

주요 내용은 다음과 같습니다.

* **서버 실행 명령어:** 터미널에서 다음 명령을 실행해 Uvicorn 서버를 구동합니다.
```bash
python __main__.py

```


* **정상 실행 로그 확인:** 서버가 정상적으로 시작되면 `Uvicorn running on [http://0.0.0.0:9999](http://0.0.0.0:9999)` 메시지가 출력됩니다.
* **Agent Card 조회:** 브라우저에서 `http://localhost:9999/.well-known/agent.json` 경로로 접속하면 코드에서 정의한 에이전트의 메타데이터(이름, 설명, 지원 기능, 스킬 목록 등)가 JSON 형식으로 반환됩니다.



### 추출된 Agent Card JSON

```json
{
  "name": "Hello World Agent",
  "description": "간단한 Hello World 인사를 반환하는 에이전트입니다.",
  "url": "http://localhost:9999/",
  "version": "1.0.0",
  "defaultInputModes": ["text"],
  "defaultOutputModes": ["text"],
  "capabilities": {
    "streaming": true,
    "pushNotifications": false
  },
  "skills": [
    {
      "id": "hello_world",
      "name": "Hello World 인사",
      "examples": ["안녕", "hello"],
      "description": "간단한 인사말을 반환합니다.",
      "tags": ["hello", "greeting"]
    }
  ]
}
```[cite: 9]

서버 구동 후 클라이언트(`test_client.py`)를 실행해 실제 메시지를 주고받는 테스트나 전체 통합 코드가 필요하시면 말씀해 주세요.

```
