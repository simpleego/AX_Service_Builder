# AI 프로그래밍 생태계 5계층 구조

<img width="1319" height="736" alt="image" src="https://github.com/user-attachments/assets/9f79f947-8f69-4749-9e3e-be7d7690af99" />


| 계층 (Layer) | 세부 분류 | 기술 / 표준 명칭 | 주요 역할 및 특징 |
| --- | --- | --- | --- |
| **5층: 개발 방식**<br>

<br>(코딩 에이전트와 저코드) | **코딩 에이전트 / AI IDE** | **Claude Code** | 터미널 기반 자율 코딩 및 코드베이스 제어 에이전트 |
|  |  | **Cursor** | AI 네이티브 코드 에디터 |
|  |  | **GitHub Copilot** | 코드 자동완성 및 워크스페이스 에이전트 |
|  |  | **Windsurf / Cascade** | 에이전트 기반 풀스택 협업형 AI IDE |
|  |  | **Aider** | Git 연동 커맨드라인 AI 페어 프로그래밍 도구 |
|  | **저코드 / 워크플로우** | **Dify** | 오픈소스 LLM 앱 및 에이전트 시각적 빌더 |
|  |  | **n8n** | AI 노드 통합형 워크플로우 자동화 툴 |
|  | **AI UI 생성** | **v0 / Lovable** | 프롬프트 기반 프론트엔드 UI 및 웹 앱 자동 생성 |
| **4층: 운영**<br>

<br>(LLMOps & AgentOps) | **관측성 / 트레이싱** | **Langfuse** | 오픈소스 LLM 트레이싱, 프롬프트 관리 및 비용 분석 |
|  |  | **OpenTelemetry** | 분산 시스템 및 에이전트 실행 흐름 표준 텔레메트리 |
|  |  | **Arize Phoenix / W&B** | 모델·에이전트 성능 모니터링, 드리프트 감지 및 실험 추적 |
|  |  | **LangSmith** | LangChain 생태계 전용 디버깅, 트레이싱 및 운영 플랫폼 |
|  | **평가 (Evaluation)** | **RAGAS** | RAG 파이프라인의 검색·생성 품질 정량 평가 프레임워크 |
|  |  | **Promptfoo** | 프롬프트·모델 응답 자동화 테스트 및 레드티밍(보안 검증) |
|  | **가드레일 / 보안** | **Guardrails AI** | 입출력 검증, 환각 억제 및 정책 준수 필터링 |
|  | **서빙 API / 배포** | **FastAPI / Benthos** | 고성능 비동기 API 서버 및 데이터 스트리밍 파이프라인 배포 |
| **3층: 데이터**<br>

<br>(검색과 기억) | **벡터 데이터베이스** | **pgvector** | PostgreSQL 기반 벡터 유사도 검색 확장 |
|  |  | **Qdrant** | 고성능 필터링 및 하이브리드 검색 지원 전용 벡터 DB |
|  |  | **Pinecone** | 완전 관리형 클라우드 네이티브 벡터 데이터베이스 |
|  |  | **Milvus** | 대규모 엔터프라이즈 분산 벡터 데이터베이스 |
|  | **문서 파싱 / 전처리** | **Docling** | PDF·복잡한 문서를 LLM 친화적 마크다운/JSON으로 변환 |
|  | **검색 전략 / 그래프** | **GraphRAG** (Microsoft/Neo4j) | 지식 그래프 기반 다중 홉(Multi-hop) 추론 및 전역 검색 |
|  |  | **Hybrid Search / BM25** | 키워드(희소) 검색과 벡터(밀집) 검색의 결합 |
|  | **에이전트 메모리** | **Mem0** | 사용자·세션별 장기 기억을 추출 및 관리하는 메모리 레이어 |
|  |  | **Zep** | 대화 이력 요약 및 시간적 지식 그래프 기반 에이전트 메모리 |
| **2층: 조립**<br>

<br>(에이전트 런타임과 표준) | **에이전트 프레임워크** | **LangGraph** | 상태(State) 기반 순환형 멀티에이전트 워크플로우 오케스트레이션 |
|  |  | **CrewAI** | 역할(Role) 기반 자율 협업 멀티에이전트 프레임워크 |
|  |  | **AutoGen (v0.4+)** | 비동기 이벤트 기반 분산 멀티에이전트 런타임 |
|  | **SDK 및 스킬** | **Agent SDKs / Agent Skills** | 벤더 공식 경량 에이전트 SDK 및 재사용 가능한 모듈형 스킬 |
|  | **표준 및 프로토콜** | **MCP** (Model Context Protocol) | LLM과 외부 도구·데이터 소스 간 수직 연결 표준 프로토콜 |
|  |  | **A2A** (Agents-to-Agents) | 이기종 에이전트 간 작업 위임 및 수평 통신 프로토콜 |
|  |  | **AGENTS.md** | 프로젝트별 코딩 에이전트 행동 지침 및 규칙 표준 명세 |
|  | **배포 및 워크플로우** | **LlamaIndex Workflows** | 이벤트 드리븐 방식의 에이전트·RAG 파이프라인 오케스트레이션 |
|  |  | **LangGraph Cloud** | 장기 실행 및 상태 유지형 에이전트 전용 매니지드 호스팅 |
| **1층: 기반**<br>

<br>(모델·서빙·게이트웨이) | **상용 / 프론티어 API** | **LLM APIs** (OpenAI, Anthropic, Gemini, DeepSeek) | 클라우드 기반 고성능 추론 및 멀티모달 파운데이션 모델 API |
|  | **고성능 추론 엔진** | **vLLM** | PagedAttention 기반 고처리량 오픈소스 LLM 추론 서버 |
|  |  | **SGLang** | 구조화 출력 및 프리픽스 캐싱에 최적화된 고속 추론 런타임 |
|  |  | **TGI** (Text Generation Inference) | Hugging Face 기반 프로덕션 LLM 서빙 엔진 |
|  | **로컬 경량 런타임** | **Ollama** | 로컬 PC 및 엣지 환경에서 양자화 모델을 간편하게 실행하는 도구 |
|  | **AI 게이트웨이 / 라우팅** | **LiteLLM** | 100개 이상의 LLM API를 OpenAI 포맷으로 통합하는 프록시 게이트웨이 |
|  |  | **OpenRouter** | 단일 API로 다양한 모델 간 동적 라우팅 및 폴백을 지원하는 라우터

 |
