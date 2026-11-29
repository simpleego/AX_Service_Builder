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

# No-Streaming 요청
```python
# 2. Non-Streaming 요청(일반 요청-응답)
print("\nNon-Streaming 요청 전송...")

request = SendMessageRequest(
    id=str(uuid4()),
    params=MessageSendParams(
        message={
            "role": "user",
            "parts": [{"kind": "text", "text": "안녕하세요!"}],
            "messageId": str(uuid4()),
        }
    ),
)

response = await client.send_message(request)

# 응답 처리
if hasattr(response, 'result'):
    print("응답 수신:")
    # Message 또는 Task 형태로 응답이 올 수 있음
    result = response.result
    if hasattr(result, 'parts'):
        for part in result.parts:
            if part.kind == 'text':
                print(f"   {part.text}")
else:
    print(f"오류: {response}")
```
# Steeaming 요청
```python
# 3. Streaming 요청
print("\n📤 Streaming 요청 전송...")

streaming_request = SendStreamingMessageRequest(
    id=str(uuid4()),
    params=MessageSendParams(
        message={
            "role": "user",
            "parts": [{"kind": "text", "text": "스트리밍으로 인사해주세요!"}],
            "messageId": str(uuid4()),
        }
    ),
)

print("📥 스트리밍 응답 수신:")
async for chunk in client.send_message_streaming(streaming_request):
    # 각 chunk를 순차적으로 처리
    if hasattr(chunk, 'result') and chunk.result:
        result = chunk.result
        if hasattr(result, 'parts'):
            for part in result.parts:
                if part.kind == 'text':
                    print(f"   [chunk] {part.text}")

if __name__ == '__main__':
    asyncio.run(main())
```
