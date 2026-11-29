```python
import asyncio
import httpx
from a2a.client import A2ACardResolver, A2AClient
from a2a.types import (
    MessageSendParams,
    SendMessageRequest,
    SendStreamingMessageRequest,
)
from uuid import uuid4

async def main():
    async with httpx.AsyncClient() as httpx_client:
        # 1. Agent Card를 가져와 A2A 클라이언트를 초기화
        resolver = A2ACardResolver(httpx_client, 'http://localhost:9999')
        agent_card = await resolver.get_agent_card()
        client = A2AClient(httpx_client, agent_card=agent_card)
        print("A2A 클라이언트 초기화 완료")
        print(f"   에이전트 이름: {client.agent_card.name}")
        print(f"   에이전트 설명: {client.agent_card.description}")
```

