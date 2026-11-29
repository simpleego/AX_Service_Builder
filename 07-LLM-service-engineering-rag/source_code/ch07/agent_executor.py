from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events.event_queue import EventQueue
from a2a.types import (
    TaskState,
    TaskStatus,
    TaskStatusUpdateEvent,
    TaskArtifactUpdateEvent,
)
from a2a.utils import new_agent_text_message, new_task, new_data_artifact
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
