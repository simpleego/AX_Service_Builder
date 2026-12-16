앞서 안내해 드린 주요 에이전트 프로토콜을 최초 공개일(발표순) 기준으로 정렬했습니다.

주요 에이전트 프로토콜 비교 (발표순)


순서	프로토콜	최초 발표일	주도 기관/주체	핵심 역할 (연결 대상)	주요 특징 및 현황
1	ANP (Agent Network Protocol)	2024년 4월 (백서 2025년 5월)	오픈소스 커뮤니티 (W3C 커뮤니티 그룹 등)	개방형 네트워크 탐색	사전에 알지 못하는 에이전트들이 개방형 웹에서 DID 기반으로 서로를 탐색·연결하도록 설계됨.
2	MCP (Model Context Protocol)	2024년 11월 25일	앤스로픽 (리눅스 재단 AAIF 이관)	에이전트 ↔ 도구/데이터	에이전트가 DB, 파일, 외부 API 등 도구에 접근하는 방식을 표준화. A2A와 상호 보완적으로 쓰임.
3	ACP (Agent Communication Protocol)	2025년 3월 17일	IBM (BeeAI)	에이전트 ↔ 에이전트	REST 기반 에이전트 간 메시지 교환 규격으로 시작했으나, 2025년 8월 A2A로 통합됨.
4	A2A (Agent2Agent)	2025년 4월 9일	구글 (리눅스 재단 AAIF 이관)	에이전트 ↔ 에이전트	서로 다른 벤더나 프레임워크의 에이전트끼리 작업을 위임하고 협업하는 표준.
5	AG-UI (Agent-User Interaction)	2025년 5월 12일	CopilotKit 및 오픈소스 커뮤니티	에이전트 ↔ 사용자 UI	에이전트 백엔드의 상태 변화나 이벤트를 프론트엔드 화면(UI)으로 실시간 스트리밍하는 규격.


흐름 요약

• 초기 탐색 및 도구 연결 (2024년): 개방형 웹에서의 에이전트 식별·탐색을 다룬 ANP(1.0 초안 공개)와 에이전트-도구 연결의 표준이 된 MCP가 가장 먼저 등장했습니다. [1] (https://en.wikipedia.org/wiki/Model_Context_Protocol), [2] (https://www.ietf.org/archive/id/draft-zyyhl-agent-networks-framework-01.html)
• 에이전트 간 협업 본격화 (2025년 봄): 2025년 3~4월 IBM의 ACP와 구글의 A2A가 연달아 발표되며 멀티 에이전트 협업 표준 경쟁이 시작되었고, 이후 두 규격은 A2A로 단일화되었습니다. [1] (https://agentcommunicationprotocol.dev/about/mcp-and-a2a), [2] (https://safeguard.sh/resources/blog/agent-communication-protocol-explained-rest-based-agent-messaging-and-its-merge-into-a2a)
• 프론트엔드 확장 (2025년 5월): 백엔드 연결(MCP, A2A)에 이어 사용자 화면과의 실시간 상호작용을 표준화하기 위해 AG-UI가 발표되며 전체 에이전트 스택이 완성되었습니다. [1] (https://www.copilotkit.ai/blog/introducing-ag-ui-the-protocol-where-agents-meet-users), [2] (https://daily.dev/posts/getting-started-with-ag-ui-the-agent-user-interaction-protocol-wgmk2qkvb)
혹시 이 프로토콜들을 실제 서비스에 적용할 때 계층별로 어떻게 조합하는지(예: MCP + A2A + AG-UI 아키텍처) 구조도가 필요하신가요? 원하시면 간단히 정리해 드릴게요.
