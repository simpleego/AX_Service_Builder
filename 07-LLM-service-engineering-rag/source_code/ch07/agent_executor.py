from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events.event_queue import EventQueue
from a2a.types import (
    TaskState,
    TaskStatus,
    TaskStatusUpdateEvent,
    TaskArtifactUpdateEvent,
)
from a2a.utils import new_agent_text_message, new_task
from agent import AnalyzerAgent


class AnalyzerAgentExecutor(AgentExecutor):
    """
    분석 에이전트의 A2A 프로토콜 처리기.
    사용자 질문을 받아 분석 결과를 DataPart가 포함된 Artifact로 반환합니다.
    """

    def __init__(self):
        self.agent = AnalyzerAgent()

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ) -> None:
        """클라이언트 요청을 처리합니다."""

        # 1. 사용자 입력 추출
        user_input = context.get_user_input()

        if not user_input:
            error_message = new_agent_text_message(
                "분석할 질문이 제공되지 않았습니다."
            )
            await event_queue.enqueue_event(error_message)
            return

        # 2. Task 생성 및 상태 업데이트
        task = context.current_task

        if not task and context.message:
            task = new_task(context.message)
            await event_queue.enqueue_event(task)

        # Task 생성 여부 확인
        if task is None:
            error_message = new_agent_text_message(
                "작업을 생성할 수 없습니다."
            )
            await event_queue.enqueue_event(error_message)
            return

        # 작업 시작 상태 알림
        await event_queue.enqueue_event(
            TaskStatusUpdateEvent(
                task_id=task.id,
                context_id=task.context_id,
                status=TaskStatus(
                    state=TaskState.working,
                    message=new_agent_text_message(
                        "질문을 분석 중입니다...",
                        context_id=task.context_id,
                        task_id=task.id
                    )
                ),
                final=False
            )
        )

        # 3. 비즈니스 로직 실행 - 질문 분석
        analysis_result = await self.agent.analyze(user_input)

        # 4. 분석 결과를 Artifact로 생성
        #    DataPart를 사용하여 구조화된 데이터 전달
        await event_queue.enqueue_event(
            TaskArtifactUpdateEvent(
                task_id=task.id,
                context_id=task.context_id,
                artifact={
                    "artifact_id": f"analysis-{task.id}",
                    "name": "question-analysis",
                    "description": "질문 분석 결과",
                    "parts": [
                        {
                            "kind": "text",
                            "text": (
                                f"질문이 '{analysis_result['category']}' "
                                f"카테고리로 분류되었습니다. "
                                f"(신뢰도: {analysis_result['confidence']:.0%})"
                            )
                        },
                        {
                            "kind": "data",
                            "data": analysis_result
                        }
                    ]
                }
            )
        )

        # 5. 작업 완료 상태 알림
        await event_queue.enqueue_event(
            TaskStatusUpdateEvent(
                task_id=task.id,
                context_id=task.context_id,
                status=TaskStatus(
                    state=TaskState.completed,
                    message=new_agent_text_message(
                        "분석이 완료되었습니다.",
                        context_id=task.context_id,
                        task_id=task.id
                    )
                ),
                final=True
            )
        )

    async def cancel(
        self,
        context: RequestContext,
        event_queue: EventQueue
    ) -> None:
        """작업 취소를 처리합니다."""
        raise Exception("Cancel not supported")
