import asyncio
import httpx

from uuid import uuid4
from a2a.client import A2ACardResolver, A2AClient
from a2a.types import (
    MessageSendParams,
    SendMessageRequest,
    SendStreamingMessageRequest,
)


# 응답 메시지의 텍스트를 출력하는 공통 함수
def print_parts(parts, prefix=""):
    for part in parts:
        part = getattr(part, "root", part)

        if part.kind == "text":
            print(f"   {prefix}{part.text}")


async def main():

    async with httpx.AsyncClient(timeout=60.0) as httpx_client:

        # ==========================================
        # 1. Agent Card 조회 및 A2A 클라이언트 초기화
        # ==========================================

        resolver = A2ACardResolver(
            httpx_client,
            "http://localhost:9999"
        )

        agent_card = await resolver.get_agent_card()

        client = A2AClient(
            httpx_client,
            agent_card=agent_card
        )

        print("A2A 클라이언트 초기화 완료")
        print(f"   에이전트 이름: {agent_card.name}")
        print(f"   에이전트 설명: {agent_card.description}")

        # ==========================================
        # 2. Non-Streaming 요청 (일반 요청·응답)
        # ==========================================

        print("\nNon-Streaming 요청 전송...")

        request = SendMessageRequest(
            id=str(uuid4()),
            params=MessageSendParams(
                message={
                    "role": "user",
                    "parts": [
                        {
                            "kind": "text",
                            "text": "안녕하세요!"
                        }
                    ],
                    "messageId": str(uuid4()),
                }
            ),
        )

        # 서버의 응답이 반환될 때까지 대기
        response = await client.send_message(request)

        # Pydantic RootModel 내부의 실제 응답 추출
        response = getattr(response, "root", response)

        if hasattr(response, "result"):
            print("응답 수신:")

            result = response.result

            # Message 형태의 응답 처리
            if hasattr(result, "parts"):
                print_parts(result.parts)

            # Task 형태의 응답 처리
            elif hasattr(result, "artifacts"):
                for artifact in result.artifacts or []:
                    print_parts(artifact.parts)

                if result.status.message:
                    print_parts(result.status.message.parts)

        else:
            print(f"오류: {response}")

        # ==========================================
        # 3. Streaming 요청 (스트리밍 요청·응답)
        # ==========================================

        # 서버의 스트리밍 지원 여부 확인
        if not agent_card.capabilities.streaming:
            print("\n서버가 스트리밍을 지원하지 않습니다.")
            return

        print("\nStreaming 요청 전송...")

        streaming_request = SendStreamingMessageRequest(
            id=str(uuid4()),
            params=MessageSendParams(
                message={
                    "role": "user",
                    "parts": [
                        {
                            "kind": "text",
                            "text": "스트리밍으로 인사해주세요!"
                        }
                    ],
                    "messageId": str(uuid4()),
                }
            ),
        )

        print("스트리밍 응답 수신:")

        # 서버가 전달하는 이벤트를 순차적으로 수신
        async for chunk in client.send_message_streaming(
            streaming_request
        ):

            chunk = getattr(chunk, "root", chunk)

            if hasattr(chunk, "result") and chunk.result:

                result = chunk.result

                # Message 형태
                if hasattr(result, "parts"):
                    print_parts(result.parts, "[chunk] ")

                # TaskArtifactUpdateEvent 형태
                elif hasattr(result, "artifact"):
                    print_parts(
                        result.artifact.parts,
                        "[artifact] "
                    )

                # Task 또는 TaskStatusUpdateEvent 형태
                elif hasattr(result, "status"):
                    if result.status.message:
                        print_parts(
                            result.status.message.parts,
                            "[status] "
                        )

            else:
                print(f"오류: {chunk}")


# ==========================================
# 4. 프로그램 실행
# ==========================================

if __name__ == "__main__":
    asyncio.run(main())
