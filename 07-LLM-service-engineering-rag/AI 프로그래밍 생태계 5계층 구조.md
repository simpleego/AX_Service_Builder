# AI 프로그래밍 생태계 5계층 구조

<img width="1319" height="736" alt="image" src="https://github.com/user-attachments/assets/9f79f947-8f69-4749-9e3e-be7d7690af99" />

### 1층 기반: 모델·서빙·게이트웨이

> 모델 액세스, 추론, 라우팅 및 양자화를 담당하는 최하위 인프라 계층입니다.

| 세부 분류 | 기술 / 모델 명칭 | 주요 역할 및 특징 |
| --- | --- | --- |
| **상용 / 프론티어 API** | **LLM APIs** (OpenAI, Anthropic, Gemini, DeepSeek) | 클라우드 기반 고성능 추론 및 멀티모달 파운데이션 모델 API |
| **고성능 추론 엔진** | **vLLM** | PagedAttention 기반 고처리량 오픈소스 LLM 추론 서버 |
| **고성능 추론 엔진** | **SGLang** | 구조화 출력 및 프리픽스 캐싱에 최적화된 고속 추론 런타임 |
| **고성능 추론 엔진** | **TGI** (Text Generation Inference) | Hugging Face 기반 프로덕션 LLM 서빙 엔진 |
| **로컬 경량 런타임** | **Ollama** | 로컬 PC 및 엣지 환경에서 양자화 모델을 간편하게 실행하는 도구 |
| **AI 게이트웨이 / 라우팅** | **LiteLLM** | 100개 이상의 LLM API를 OpenAI 포맷으로 통합하는 프록시 게이트웨이 |
| **AI 게이트웨이 / 라우팅** | **OpenRouter** | 단일 API로 다양한 모델 간 동적 라우팅 및 폴백을 지원하는 라우터 |

---

### 2층 조립: 에이전트 런타임과 표준

> 에이전트 조립, 멀티에이전트 오케스트레이션, 도구 및 에이전트 간 연결 표준을 다루는 계층입니다.

| 세부 분류 | 기술 / 표준 명칭 | 주요 역할 및 특징 |
| --- | --- | --- |
| **에이전트 프레임워크** | **LangGraph** | 상태(State) 기반 순환형 멀티에이전트 워크플로우 오케스트레이션 |
| **에이전트 프레임워크** | **CrewAI** | 역할(Role) 기반 자율 협업 멀티에이전트 프레임워크 |
| **에이전트 프레임워크** | **AutoGen (v0.4+)** | 비동기 이벤트 기반 분산 멀티에이전트 런타임 |
| **SDK 및 스킬** | **Agent SDKs / Agent Skills** | 벤더 공식 경량 에이전트 SDK 및 재사용 가능한 모듈형 스킬 |
| **표준 및 프로토콜** | **MCP** (Model Context Protocol) | LLM과 외부 도구·데이터 소스 간 수직 연결 표준 프로토콜 |
| **표준 및 프로토콜** | **A2A** (Agents-to-Agents) | 이기종 에이전트 간 작업 위임 및 수평 통신 프로토콜 |
| **표준 및 프로토콜** | **AGENTS.md** | 프로젝트별 코딩 에이전트 행동 지침 및 규칙 표준 명세 |
| **배포 및 워크플로우** | **LlamaIndex Workflows** | 이벤트 드리븐 방식의 에이전트·RAG 파이프라인 오케스트레이션 |
| **배포 및 워크플로우** | **LangGraph Cloud** | 장기 실행 및 상태 유지형 에이전트 전용 매니지드 호스팅 |

---

### 3층 데이터: 검색과 기억 (Memory & Knowledge)

> Vector DB, GraphRAG, 하이브리드 검색, 동적 기억 등 컨텍스트·기억·지식 공급을 담당하는 계층입니다.

| 세부 분류 | 기술 / 전략 명칭 | 주요 역할 및 특징 |
| --- | --- | --- |
| **벡터 데이터베이스** | **pgvector** | PostgreSQL 기반 벡터 유사도 검색 확장 |
| **벡터 데이터베이스** | **Qdrant** | 고성능 필터링 및 하이브리드 검색 지원 전용 벡터 DB |
| **벡터 데이터베이스** | **Pinecone** | 완전 관리형 클라우드 네이티브 벡터 데이터베이스 |
| **벡터 데이터베이스** | **Milvus** | 대규모 엔터프라이즈 분산 벡터 데이터베이스 |
| **문서 파싱 / 전처리** | **Docling** | PDF·복잡한 문서를 LLM 친화적 마크다운/JSON으로 변환 |
| **검색 전략 / 그래프** | **GraphRAG** (Microsoft/Neo4j) | 지식 그래프 기반 다중 홉(Multi-hop) 추론 및 전역 검색 |
| **검색 전략 / 그래프** | **Hybrid Search / BM25** | 키워드(희소) 검색과 벡터(밀집) 검색의 결합 |
| **에이전트 메모리** | **Mem0** | 사용자·세션별 장기 기억을 추출 및 관리하는 메모리 레이어 |
| **에이전트 메모리** | **Zep** | 대화 이력 요약 및 시간적 지식 그래프 기반 에이전트 메모리 |

---

### 4층 운영: 평가·관측·안전·배포 (LLMOps & AgentOps)

> 모니터링, 트레이싱, 가드레일, 에이전트 평가 및 배포 파이프라인을 담당하는 운영 계층입니다.

| 세부 분류 | 기술 / 플랫폼 명칭 | 주요 역할 및 특징 |
| --- | --- | --- |
| **관측성 / 트레이싱** | **Langfuse** | 오픈소스 LLM 트레이싱, 프롬프트 관리 및 비용 분석 |
| **관측성 / 트레이싱** | **OpenTelemetry** | 분산 시스템 및 에이전트 실행 흐름 표준 텔레메트리 |
| **관측성 / 트레이싱** | **Arize Phoenix / Weights & Biases** | 모델·에이전트 성능 모니터링, 드리프트 감지 및 실험 추적 |
| **관측성 / 트레이싱** | **LangSmith** | LangChain 생태계 전용 디버깅, 트레이싱 및 운영 플랫폼 |
| **평가 (Evaluation)** | **RAGAS** | RAG 파이프라인의 검색·생성 품질 정량 평가 프레임워크 |
| **평가 (Evaluation)** | **Promptfoo** | 프롬프트·모델 응답 자동화 테스트 및 레드티밍(보안 검증) |
| **가드레일 / 보안** | **Guardrails AI** | 입출력 검증, 환각 억제 및 정책 준수 필터링 |
| **서빙 API / 배포** | **FastAPI / Benthos** | 고성능 비동기 API 서버 및 데이터 스트리밍 파이프라인 배포 |

---

### 5층 개발 방식: 코딩 에이전트와 저코드

> 개발자 및 오케스트레이션, 에이전트 인터페이스를 제공하는 최상위 개발 계층입니다.

| 세부 분류 | 기술 / 도구 명칭 | 주요 역할 및 특징 |
| --- | --- | --- |
| **코딩 에이전트 / AI IDE** | **Claude Code** | 터미널 기반 자율 코딩 및 코드베이스 제어 에이전트 |
| **코딩 에이전트 / AI IDE** | **Cursor** | AI 네이티브 코드 에디터 |
| **코딩 에이전트 / AI IDE** | **Copilot** (GitHub Copilot) | 코드 자동완성 및 워크스페이스 에이전트 |
| **코딩 에이전트 / AI IDE** | **Windsurf / Cascade** | 에이전트 기반 풀스택 협업형 AI IDE |
| **코딩 에이전트 / AI IDE** | **Aider** | Git 연동 커맨드라인 AI 페어 프로그래밍 도구 |
| **저코드 / 워크플로우** | **Dify** | 오픈소스 LLM 앱 및 에이전트 시각적 빌더 |
| **저코드 / 워크플로우** | **n8n** | AI 노드 통합형 워크플로우 자동화 툴 |
| **AI UI 생성** | **v0 / Lovable** | 프롬프트 기반 프론트엔드 UI 및 웹 앱 자동 생성 |

GitHub 마크다운(README 등)에 바로 복사해 붙여넣을 수 있도록 `rowspan`으로 중복 카테고리를 병합한 **HTML `<table>` 코드**입니다.

```html
<html>
<head></head>
<body>
<h3>1층 기반: 모델·서빙·게이트웨이</h3>
<p>모델 액세스, 추론, 라우팅 및 양자화를 담당하는 최하위 인프라 계층입니다.</p>

<table>
  <thead>
    <tr>
      <th>세부 분류</th>
      <th>기술 / 모델 명칭</th>
      <th>주요 역할 및 특징</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>상용 / 프론티어 API</b></td>
      <td><b>LLM APIs</b> (OpenAI, Anthropic, Gemini, DeepSeek)</td>
      <td>클라우드 기반 고성능 추론 및 멀티모달 파운데이션 모델 API</td>
    </tr>
    <tr>
      <td rowspan="3"><b>고성능 추론 엔진</b></td>
      <td><b>vLLM</b></td>
      <td>PagedAttention 기반 고처리량 오픈소스 LLM 추론 서버</td>
    </tr>
    <tr>
      <td><b>SGLang</b></td>
      <td>구조화 출력 및 프리픽스 캐싱에 최적화된 고속 추론 런타임</td>
    </tr>
    <tr>
      <td><b>TGI</b> (Text Generation Inference)</td>
      <td>Hugging Face 기반 프로덕션 LLM 서빙 엔진</td>
    </tr>
    <tr>
      <td><b>로컬 경량 런타임</b></td>
      <td><b>Ollama</b></td>
      <td>로컬 PC 및 엣지 환경에서 양자화 모델을 간편하게 실행하는 도구</td>
    </tr>
    <tr>
      <td rowspan="2"><b>AI 게이트웨이 / 라우팅</b></td>
      <td><b>LiteLLM</b></td>
      <td>100개 이상의 LLM API를 OpenAI 포맷으로 통합하는 프록시 게이트웨이</td>
    </tr>
    <tr>
      <td><b>OpenRouter</b></td>
      <td>단일 API로 다양한 모델 간 동적 라우팅 및 폴백을 지원하는 라우터</td>
    </tr>
  </tbody>
</table>

<hr>

<h3>2층 조립: 에이전트 런타임과 표준</h3>
<p>에이전트 조립, 멀티에이전트 오케스트레이션, 도구 및 에이전트 간 연결 표준을 다루는 계층입니다.</p>

<table>
  <thead>
    <tr>
      <th>세부 분류</th>
      <th>기술 / 표준 명칭</th>
      <th>주요 역할 및 특징</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="3"><b>에이전트 프레임워크</b></td>
      <td><b>LangGraph</b></td>
      <td>상태(State) 기반 순환형 멀티에이전트 워크플로우 오케스트레이션</td>
    </tr>
    <tr>
      <td><b>CrewAI</b></td>
      <td>역할(Role) 기반 자율 협업 멀티에이전트 프레임워크</td>
    </tr>
    <tr>
      <td><b>AutoGen (v0.4+)</b></td>
      <td>비동기 이벤트 기반 분산 멀티에이전트 런타임</td>
    </tr>
    <tr>
      <td><b>SDK 및 스킬</b></td>
      <td><b>Agent SDKs / Agent Skills</b></td>
      <td>벤더 공식 경량 에이전트 SDK 및 재사용 가능한 모듈형 스킬</td>
    </tr>
    <tr>
      <td rowspan="3"><b>표준 및 프로토콜</b></td>
      <td><b>MCP</b> (Model Context Protocol)</td>
      <td>LLM과 외부 도구·데이터 소스 간 수직 연결 표준 프로토콜</td>
    </tr>
    <tr>
      <td><b>A2A</b> (Agents-to-Agents)</td>
      <td>이기종 에이전트 간 작업 위임 및 수평 통신 프로토콜</td>
    </tr>
    <tr>
      <td><b>AGENTS.md</b></td>
      <td>프로젝트별 코딩 에이전트 행동 지침 및 규칙 표준 명세</td>
    </tr>
    <tr>
      <td rowspan="2"><b>배포 및 워크플로우</b></td>
      <td><b>LlamaIndex Workflows</b></td>
      <td>이벤트 드리븐 방식의 에이전트·RAG 파이프라인 오케스트레이션</td>
    </tr>
    <tr>
      <td><b>LangGraph Cloud</b></td>
      <td>장기 실행 및 상태 유지형 에이전트 전용 매니지드 호스팅</td>
    </tr>
  </tbody>
</table>

<hr>

<h3>3층 데이터: 검색과 기억 (Memory &amp; Knowledge)</h3>
<p>Vector DB, GraphRAG, 하이브리드 검색, 동적 기억 등 컨텍스트·기억·지식 공급을 담당하는 계층입니다.</p>

<table>
  <thead>
    <tr>
      <th>세부 분류</th>
      <th>기술 / 전략 명칭</th>
      <th>주요 역할 및 특징</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="4"><b>벡터 데이터베이스</b></td>
      <td><b>pgvector</b></td>
      <td>PostgreSQL 기반 벡터 유사도 검색 확장</td>
    </tr>
    <tr>
      <td><b>Qdrant</b></td>
      <td>고성능 필터링 및 하이브리드 검색 지원 전용 벡터 DB</td>
    </tr>
    <tr>
      <td><b>Pinecone</b></td>
      <td>완전 관리형 클라우드 네이티브 벡터 데이터베이스</td>
    </tr>
    <tr>
      <td><b>Milvus</b></td>
      <td>대규모 엔터프라이즈 분산 벡터 데이터베이스</td>
    </tr>
    <tr>
      <td><b>문서 파싱 / 전처리</b></td>
      <td><b>Docling</b></td>
      <td>PDF·복잡한 문서를 LLM 친화적 마크다운/JSON으로 변환</td>
    </tr>
    <tr>
      <td rowspan="2"><b>검색 전략 / 그래프</b></td>
      <td><b>GraphRAG</b> (Microsoft/Neo4j)</td>
      <td>지식 그래프 기반 다중 홉(Multi-hop) 추론 및 전역 검색</td>
    </tr>
    <tr>
      <td><b>Hybrid Search / BM25</b></td>
      <td>키워드(희소) 검색과 벡터(밀집) 검색의 결합</td>
    </tr>
    <tr>
      <td rowspan="2"><b>에이전트 메모리</b></td>
      <td><b>Mem0</b></td>
      <td>사용자·세션별 장기 기억을 추출 및 관리하는 메모리 레이어</td>
    </tr>
    <tr>
      <td><b>Zep</b></td>
      <td>대화 이력 요약 및 시간적 지식 그래프 기반 에이전트 메모리</td>
    </tr>
  </tbody>
</table>

<hr>

<h3>4층 운영: 평가·관측·안전·배포 (LLMOps &amp; AgentOps)</h3>
<p>모니터링, 트레이싱, 가드레일, 에이전트 평가 및 배포 파이프라인을 담당하는 운영 계층입니다.</p>

<table>
  <thead>
    <tr>
      <th>세부 분류</th>
      <th>기술 / 플랫폼 명칭</th>
      <th>주요 역할 및 특징</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="4"><b>관측성 / 트레이싱</b></td>
      <td><b>Langfuse</b></td>
      <td>오픈소스 LLM 트레이싱, 프롬프트 관리 및 비용 분석</td>
    </tr>
    <tr>
      <td><b>OpenTelemetry</b></td>
      <td>분산 시스템 및 에이전트 실행 흐름 표준 텔레메트리</td>
    </tr>
    <tr>
      <td><b>Arize Phoenix / Weights &amp; Biases</b></td>
      <td>모델·에이전트 성능 모니터링, 드리프트 감지 및 실험 추적</td>
    </tr>
    <tr>
      <td><b>LangSmith</b></td>
      <td>LangChain 생태계 전용 디버깅, 트레이싱 및 운영 플랫폼</td>
    </tr>
    <tr>
      <td rowspan="2"><b>평가 (Evaluation)</b></td>
      <td><b>RAGAS</b></td>
      <td>RAG 파이프라인의 검색·생성 품질 정량 평가 프레임워크</td>
    </tr>
    <tr>
      <td><b>Promptfoo</b></td>
      <td>프롬프트·모델 응답 자동화 테스트 및 레드티밍(보안 검증)</td>
    </tr>
    <tr>
      <td><b>가드레일 / 보안</b></td>
      <td><b>Guardrails AI</b></td>
      <td>입출력 검증, 환각 억제 및 정책 준수 필터링</td>
    </tr>
    <tr>
      <td><b>서빙 API / 배포</b></td>
      <td><b>FastAPI / Benthos</b></td>
      <td>고성능 비동기 API 서버 및 데이터 스트리밍 파이프라인 배포</td>
    </tr>
  </tbody>
</table>

<hr>

<h3>5층 개발 방식: 코딩 에이전트와 저코드</h3>
<p>개발자 및 오케스트레이션, 에이전트 인터페이스를 제공하는 최상위 개발 계층입니다.</p>

<table>
  <thead>
    <tr>
      <th>세부 분류</th>
      <th>기술 / 도구 명칭</th>
      <th>주요 역할 및 특징</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td rowspan="5"><b>코딩 에이전트 / AI IDE</b></td>
      <td><b>Claude Code</b></td>
      <td>터미널 기반 자율 코딩 및 코드베이스 제어 에이전트</td>
    </tr>
    <tr>
      <td><b>Cursor</b></td>
      <td>AI 네이티브 코드 에디터</td>
    </tr>
    <tr>
      <td><b>Copilot</b> (GitHub Copilot)</td>
      <td>코드 자동완성 및 워크스페이스 에이전트</td>
    </tr>
    <tr>
      <td><b>Windsurf / Cascade</b></td>
      <td>에이전트 기반 풀스택 협업형 AI IDE</td>
    </tr>
    <tr>
      <td><b>Aider</b></td>
      <td>Git 연동 커맨드라인 AI 페어 프로그래밍 도구</td>
    </tr>
    <tr>
      <td rowspan="2"><b>저코드 / 워크플로우</b></td>
      <td><b>Dify</b></td>
      <td>오픈소스 LLM 앱 및 에이전트 시각적 빌더</td>
    </tr>
    <tr>
      <td><b>n8n</b></td>
      <td>AI 노드 통합형 워크플로우 자동화 툴</td>
    </tr>
    <tr>
      <td><b>AI UI 생성</b></td>
      <td><b>v0 / Lovable</b></td>
      <td>프롬프트 기반 프론트엔드 UI 및 웹 앱 자동 생성</td>
    </tr>
  </tbody>
</table>
</body>
</html>
```
