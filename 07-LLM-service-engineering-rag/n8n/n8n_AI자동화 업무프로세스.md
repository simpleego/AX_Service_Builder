# n8n으로 만드는 AI 자동화 워크플로우

> **대상**: AI 입문 개발자 (RAG · ReAct · 펑션 콜링 · LangGraph · CrewAI · smolagents · A2A 학습 완료)
> **실행 환경**: Google Colab (n8n 2.49.x를 npm으로 실행) · 로컬/운영은 Docker(n8n 3.x)
> **실습 자료**: 노트북 [`notebooks/`](notebooks/) · 워크플로우 JSON [`workflows/`](workflows/) · 도우미 모듈 [`n8n_colab.py`](n8n_colab.py)

---

## 목차

- [0장 강의 개요](#0장-강의-개요)
  - [학습 목표](#학습-목표)
  - [선수 지식과 이번 강의의 연결](#선수-지식과-이번-강의의-연결)
  - [강의 구성과 실습 노트북](#강의-구성과-실습-노트북)
- [1장 n8n은 무엇이고 언제 쓰나](#1장-n8n은-무엇이고-언제-쓰나)
  - [1.1 자동화 도구의 스펙트럼](#11-자동화-도구의-스펙트럼)
  - [1.2 비유 — 공장의 컨베이어 벨트](#12-비유--공장의-컨베이어-벨트)
  - [1.3 n8n vs 코드 에이전트 프레임워크](#13-n8n-vs-코드-에이전트-프레임워크)
- [2장 핵심 개념 한눈에 보기](#2장-핵심-개념-한눈에-보기)
  - [2.1 구성요소](#21-구성요소)
  - [2.2 노드의 종류](#22-노드의-종류)
  - [2.3 AI 노드는 "클러스터"로 동작한다](#23-ai-노드는-클러스터로-동작한다)
  - [2.4 n8n 2.x의 Save와 Publish](#24-n8n-2x의-save와-publish)
- [3장 버전과 실행 환경](#3장-버전과-실행-환경)
  - [3.1 n8n 3.x와 이 강의의 선택](#31-n8n-3x와-이-강의의-선택)
  - [3.2 Colab에서 n8n이 돌아가는 구조](#32-colab에서-n8n이-돌아가는-구조)
  - [3.3 Workflow as Code — 이 강의의 실습 방식](#33-workflow-as-code--이-강의의-실습-방식)
- [4장 Colab 실습 환경 준비](#4장-colab-실습-환경-준비)
  - [4.1 준비 순서](#41-준비-순서)
  - [4.2 설치 셀](#42-설치-셀)
  - [4.3 도우미 모듈 `n8n_colab.py`](#43-도우미-모듈-n8n_colabpy)
  - [4.4 편집기(UI) 열기](#44-편집기ui-열기)
- [5장 첫 워크플로우 만들기](#5장-첫-워크플로우-만들기)
  - [5.1 Webhook → Set → Respond](#51-webhook--set--respond)
  - [5.2 Webhook 노드가 만드는 item](#52-webhook-노드가-만드는-item)
  - [5.3 표현식(Expression) 기초](#53-표현식expression-기초)
  - [5.4 IF 노드로 분기하기](#54-if-노드로-분기하기)
  - [5.5 워크플로우 JSON 구조](#55-워크플로우-json-구조)
- [6장 데이터 흐름 이해하기](#6장-데이터-흐름-이해하기)
  - [6.1 n8n의 가장 중요한 규칙 — item 배열](#61-n8n의-가장-중요한-규칙--item-배열)
  - [6.2 학생 목록 처리 파이프라인](#62-학생-목록-처리-파이프라인)
  - [6.3 외부 API 호출](#63-외부-api-호출)
  - [6.4 자주 쓰는 데이터 노드](#64-자주-쓰는-데이터-노드)
- [7장 LLM 노드 — 요약, 분류, 추출](#7장-llm-노드--요약-분류-추출)
  - [7.1 자격 증명(Credential)](#71-자격-증명credential)
  - [7.2 Basic LLM Chain + 구조화 출력](#72-basic-llm-chain--구조화-출력)
  - [7.3 Text Classifier — LLM으로 라우팅하기](#73-text-classifier--llm으로-라우팅하기)
  - [7.4 Information Extractor — 자유 텍스트를 구조화](#74-information-extractor--자유-텍스트를-구조화)
  - [7.5 LLM 노드 고르기](#75-llm-노드-고르기)
- [8장 AI Agent 노드](#8장-ai-agent-노드)
  - [8.1 AI Agent = ReAct + 펑션 콜링](#81-ai-agent--react--펑션-콜링)
  - [8.2 실습 에이전트 구조](#82-실습-에이전트-구조)
  - [8.3 세 가지 도구 만들기](#83-세-가지-도구-만들기)
  - [8.4 에이전트의 사고 과정 보기](#84-에이전트의-사고-과정-보기)
  - [8.5 도구 노드 정리](#85-도구-노드-정리)
- [9장 RAG 워크플로우](#9장-rag-워크플로우)
  - [9.1 적재와 검색, 두 개의 워크플로우](#91-적재와-검색-두-개의-워크플로우)
  - [9.2 벡터 저장소 노드의 4가지 모드](#92-벡터-저장소-노드의-4가지-모드)
  - [9.3 근거를 인용하는 답변](#93-근거를-인용하는-답변)
- [10장 연동 — MCP, 외부 에이전트, A2A](#10장-연동--mcp-외부-에이전트-a2a)
  - [10.1 n8n이 연동에서 맡는 세 가지 역할](#101-n8n이-연동에서-맡는-세-가지-역할)
  - [10.2 n8n을 MCP 서버로](#102-n8n을-mcp-서버로)
  - [10.3 n8n을 외부 파이썬 에이전트의 도구로](#103-n8n을-외부-파이썬-에이전트의-도구로)
  - [10.4 n8n 에이전트를 A2A 스타일로 공개](#104-n8n-에이전트를-a2a-스타일로-공개)
- [11장 종합 프로젝트 학원 문의 자동 처리 시스템](#11장-종합-프로젝트-학원-문의-자동-처리-시스템)
  - [11.1 요구사항](#111-요구사항)
  - [11.2 아키텍처](#112-아키텍처)
  - [11.3 설계 포인트 — LLM에게 맡길 것과 코드에 맡길 것](#113-설계-포인트--llm에게-맡길-것과-코드에-맡길-것)
  - [11.4 확장 과제](#114-확장-과제)
- [12장 운영 팁과 모범 사례](#12장-운영-팁과-모범-사례)
  - [12.1 오류 처리](#121-오류-처리)
  - [12.2 보안 체크리스트](#122-보안-체크리스트)
  - [12.3 비용과 성능](#123-비용과-성능)
  - [12.4 워크플로우 버전 관리](#124-워크플로우-버전-관리)
  - [12.5 내 PC에서 n8n 3.x 실행하기 (Docker)](#125-내-pc에서-n8n-3x-실행하기-docker)
- [13장 정리 퀴즈와 과제](#13장-정리-퀴즈와-과제)
  - [13.1 핵심 요약](#131-핵심-요약)
  - [13.2 확인 퀴즈](#132-확인-퀴즈)
  - [13.3 과제](#133-과제)
- [부록 트러블슈팅](#부록-트러블슈팅)
  - [참고 자료](#참고-자료)
  - [저장소 구조](#저장소-구조)

---

## 0장 강의 개요

### 학습 목표

1. n8n이 **어떤 문제에 적합한지**, 코드 기반 에이전트 프레임워크(LangGraph·CrewAI·smolagents)와 무엇이 다른지 설명할 수 있다.
2. **Workflow · Node · Item · Expression · Credential** 개념으로 자동화 흐름을 설계할 수 있다.
3. LLM 노드와 **AI Agent 노드**로 분류·추출·RAG·도구 사용 에이전트를 만들 수 있다.
4. n8n을 **MCP 서버**, 외부 에이전트의 **도구 API**, **A2A 에이전트**로 연동할 수 있다.
5. 워크플로우를 **코드로 생성하고 배포**하는 방법(Workflow as Code)을 이해한다.

### 선수 지식과 이번 강의의 연결

```mermaid
flowchart LR
    subgraph learned["이미 배운 것"]
        FC["펑션 콜링"]
        ReAct["ReAct"]
        RAG["RAG"]
        LG["LangGraph<br/>상태 그래프"]
        CA["CrewAI / smolagents<br/>코드 에이전트"]
        MCP["MCP"]
        A2A["A2A"]
    end
    subgraph n8n["이번 강의: n8n"]
        WF["워크플로우<br/>노드 + 연결"]
        AG["AI Agent 노드"]
        VS["벡터 저장소 노드"]
        MS["MCP Server Trigger"]
        WH["Webhook API"]
    end
    LG --> WF
    FC --> AG
    ReAct --> AG
    RAG --> VS
    MCP --> MS
    A2A --> WH
    CA --> WH
```

> **한 문장 요약**: LangGraph가 "코드로 그리는 그래프"라면, n8n은 "**화면으로 그리는 그래프 + 수백 개의 업무 시스템 연결**"입니다. 이 강의에서는 Colab에서 실습하기 위해 그 그래프를 **파이썬 코드로 생성**하고, 편집기(UI)로 눈으로 확인합니다.

### 강의 구성과 실습 노트북

| 장 | 주제 | 실습 노트북 | 예상 시간 |
|---|---|---|---|
| 1~4 | 개념 · 버전 · 환경 | - | 60분 |
| 5 | 첫 워크플로우 | [`01_n8n_basics.ipynb`](notebooks/01_n8n_basics.ipynb) | 50분 |
| 6 | 데이터 흐름 | [`02_data_flow.ipynb`](notebooks/02_data_flow.ipynb) | 50분 |
| 7 | LLM 노드 | [`03_llm_nodes.ipynb`](notebooks/03_llm_nodes.ipynb) | 50분 |
| 8 | AI Agent | [`04_ai_agent.ipynb`](notebooks/04_ai_agent.ipynb) | 60분 |
| 9 | RAG | [`05_rag.ipynb`](notebooks/05_rag.ipynb) | 50분 |
| 10 | 연동 (MCP · 외부 에이전트 · A2A) | [`06_integration.ipynb`](notebooks/06_integration.ipynb) | 70분 |
| 11 | 종합 프로젝트 | [`07_project.ipynb`](notebooks/07_project.ipynb) | 90분 |
| 12~13 | 운영 · 정리 | - | 30분 |

> **Colab에서 바로 열기**: 저장소를 GitHub에 올린 뒤 `<USER>/<REPO>` 를 바꾸세요.
> `https://colab.research.google.com/github/<USER>/<REPO>/blob/main/notebooks/01_n8n_basics.ipynb`

---

## 1장 n8n은 무엇이고 언제 쓰나

### 1.1 자동화 도구의 스펙트럼

```mermaid
flowchart LR
    A["노코드<br/>Zapier, Make"] --- B["로우코드 + 코드 확장<br/>n8n"] --- C["코드 프레임워크<br/>LangGraph, CrewAI, smolagents"]
    A -.- A1["빠름, 제약 많음"]
    B -.- B1["시각적 설계 + JS/Python 코드<br/>셀프 호스팅 가능"]
    C -.- C1["자유도 최고, 개발 비용 높음"]
```

n8n(엔에잇엔, "nodemation")은 **노드를 연결해 워크플로우를 만드는** 자동화 플랫폼입니다.

| 특징 | 설명 |
|---|---|
| 시각적 편집기 | 노드를 끌어다 놓고 연결해 흐름을 설계 |
| 수백 개의 통합 노드 | Gmail, Slack, Google Sheets, Notion, DB, HTTP API 등 |
| 코드 확장 | Code 노드에서 JavaScript(·Python) 작성 |
| AI 노드 | LLM, AI Agent, 벡터 저장소, 임베딩, MCP 등 LangChain 기반 노드 |
| 셀프 호스팅 | 내 서버에서 실행 → 데이터 통제 (fair-code 라이선스) |

### 1.2 비유 — 공장의 컨베이어 벨트

```mermaid
flowchart LR
    T["트리거<br/>주문 접수"] --> S1["작업대 1<br/>분류"] --> S2["작업대 2<br/>가공"] --> S3["작업대 3<br/>포장"] --> O["출고<br/>응답·알림"]
    S2 -. "AI 작업자" .-> AI["LLM / Agent"]
```

- **트리거**: 벨트를 움직이게 하는 이벤트 (웹훅 요청, 일정, 메일 수신 …)
- **노드**: 각 작업대 — 들어온 물건(**item**)을 처리해서 다음으로 넘김
- **AI 노드**: 판단이 필요한 작업대에 배치된 AI 작업자

### 1.3 n8n vs 코드 에이전트 프레임워크

| 관점 | n8n | LangGraph | CrewAI / smolagents |
|---|---|---|---|
| 설계 방식 | 시각적 노드 연결 | 코드로 상태 그래프 | 코드로 역할·도구 정의 |
| 강점 | **업무 시스템 연동**, 트리거, 운영 | 세밀한 상태 제어 | 멀티 에이전트 협업, 빠른 실험 |
| AI 역할 | 흐름 속 한 단계 (노드) | 그래프의 노드 | 에이전트가 중심 |
| 운영 기능 | 실행 기록, 재시도, 스케줄, 자격 증명 관리 내장 | 직접 구현 / LangSmith 등 | 직접 구현 |
| 협업 | 비개발자도 읽고 수정 가능 | 개발자 중심 | 개발자 중심 |

> **실전 조합**: "추론이 복잡한 부분은 파이썬 에이전트, 메일·DB·알림 같은 업무 연동은 n8n" 으로 나누는 경우가 많습니다. 10장에서 이 분업 구조를 직접 만듭니다.

```mermaid
flowchart TB
    Q{"무엇이 핵심인가?"}
    Q -->|"여러 서비스 연동, 트리거, 운영"| N["n8n"]
    Q -->|"복잡한 추론 흐름, 세밀한 상태 제어"| L["LangGraph"]
    Q -->|"역할 기반 멀티 에이전트"| C["CrewAI"]
    Q -->|"둘 다"| M["파이썬 에이전트 + n8n 도구 API<br/>(10장)"]
```

---

## 2장 핵심 개념 한눈에 보기

### 2.1 구성요소

```mermaid
mindmap
  root((n8n))
    Workflow
      노드와 연결의 그래프
      게시 Publish 해야 운영 실행
    Node
      Trigger 시작
      Action 작업
      Logic 분기 변환
      AI Root 노드
      AI Sub 노드
    Item
      노드 사이로 흐르는 데이터 배열
      json 필드
    Expression
      중괄호 두 겹 문법
      json 변수
      다른 노드 참조
    Credential
      API 키 암호화 보관
    Execution
      실행 기록
      재실행 디버깅
```

| 개념 | 정의 | LangGraph 대응 |
|---|---|---|
| **Workflow** | 노드와 연결로 이루어진 자동화 흐름 | `StateGraph` |
| **Node** | 한 가지 일을 하는 단위 | 노드 함수 |
| **Connection** | 노드 출력 → 다음 노드 입력 | 엣지 |
| **Item** | 노드 사이를 흐르는 데이터 한 건 (`{json: {...}}`) | 상태(State) |
| **Expression** | `={{ $json.name }}` 처럼 데이터를 참조하는 식 | 상태 읽기 |
| **Credential** | API 키 등 비밀 정보 (암호화 저장) | 환경 변수 |
| **Execution** | 워크플로우 한 번의 실행 기록 | 실행 트레이스 |

### 2.2 노드의 종류

```mermaid
flowchart LR
    subgraph TR["Trigger"]
        t1["Webhook"]
        t2["Schedule"]
        t3["Chat / Form"]
        t4["Execute Workflow Trigger"]
        t5["MCP Server Trigger"]
    end
    subgraph LO["Logic / Data"]
        l1["IF · Switch"]
        l2["Set · Filter · Sort"]
        l3["Split Out · Aggregate · Merge"]
        l4["Code"]
    end
    subgraph AC["Action"]
        a1["HTTP Request"]
        a2["Gmail · Slack · Sheets ..."]
        a3["Respond to Webhook"]
    end
    subgraph AI["AI"]
        r1["Root: LLM Chain, Agent,<br/>Classifier, Extractor, Vector Store"]
        s1["Sub: Model, Memory, Tool,<br/>Embeddings, Parser, Loader"]
    end
    TR --> LO --> AC
    LO --> AI
    s1 -.-> r1
```

### 2.3 AI 노드는 "클러스터"로 동작한다

AI 노드는 **루트 노드**(무엇을 할지)와 **하위 노드**(어떤 부품을 쓸지)의 묶음입니다.

```mermaid
flowchart TB
    IN["이전 노드 (item)"] --> AG["AI Agent<br/>(루트 노드)"]
    AG --> OUT["다음 노드"]
    M["OpenAI Chat Model"] -->|"ai_languageModel"| AG
    MEM["Simple Memory"] -->|"ai_memory"| AG
    T1["Code Tool"] -->|"ai_tool"| AG
    T2["Workflow Tool"] -->|"ai_tool"| AG
    T3["Vector Store Tool"] -->|"ai_tool"| AG
    E["Embeddings"] -->|"ai_embedding"| T3
```

| 연결 종류 | 하위 노드 예 | 역할 |
|---|---|---|
| `ai_languageModel` | OpenAI / Gemini / Ollama Chat Model | 두뇌 |
| `ai_memory` | Simple Memory, Postgres/Redis Memory | 대화 기억 |
| `ai_tool` | Code Tool, Workflow Tool, HTTP Request Tool, Vector Store, MCP Client Tool | 펑션 콜링 도구 |
| `ai_outputParser` | Structured Output Parser | JSON 형식 강제 |
| `ai_embedding` | OpenAI Embeddings | 벡터화 |
| `ai_document` / `ai_textSplitter` | Default Data Loader / Text Splitter | 문서 적재 |

> **LangChain을 아는 사람에게**: n8n의 AI 노드는 내부적으로 LangChain(JS)을 사용합니다. 루트 노드 = Chain/Agent, 하위 노드 = LLM·Memory·Tool 객체라고 생각하면 됩니다.

### 2.4 n8n 2.x의 Save와 Publish

n8n 2.0부터 **저장(Save)** 과 **게시(Publish)** 가 분리되었습니다.

```mermaid
stateDiagram-v2
    direction LR
    state "초안 편집" as D
    state "저장됨 (Saved)" as S
    state "게시됨 (Published)" as P
    [*] --> D
    D --> S: Save
    S --> D: 계속 편집
    S --> P: Publish
    P --> S: 새 버전 편집 후 Save
    note right of P
        웹훅·스케줄 등 운영 트리거는
        게시된 버전으로 실행
    end note
```

> 1.x에서는 활성화된 워크플로우를 저장하면 즉시 운영에 반영됐습니다. 2.x에서는 **Publish 해야** 운영 트리거(프로덕션 웹훅 등)가 새 버전으로 동작합니다. 실습의 `deploy()` 함수도 내부에서 `n8n publish:workflow` 명령을 사용합니다.

---

## 3장 버전과 실행 환경

### 3.1 n8n 3.x와 이 강의의 선택

2026년 12월 기준 n8n의 최신 안정 버전은 **3.x** 이며, 3.0부터 **셀프 호스팅은 Docker 기반 설치만 지원**합니다. npm/npx로 실행하는 방식은 3.0에서 지원이 끝났고, npm 패키지는 2.x 계열의 보안 수정만 받습니다.

그런데 **Colab에서는 Docker를 쓸 수 없습니다.** 그래서 이 강의는 다음처럼 나눕니다.

```mermaid
flowchart TB
    subgraph LEARN["학습 (이 강의)"]
        C["Google Colab<br/>n8n 2.49.x (npm)<br/>+ Node.js 24"]
    end
    subgraph REAL["실제 사용 / 운영"]
        D["내 PC · 서버<br/>Docker로 n8n 3.x"]
        CL["n8n Cloud<br/>(관리형 서비스)"]
    end
    C -->|"워크플로우 JSON 그대로 가져오기"| D
    C -->|"워크플로우 JSON 그대로 가져오기"| CL
```

| 환경 | 버전 | 장점 | 한계 |
|---|---|---|---|
| **Colab (이 강의)** | 2.49.x (npm) | 설치 없이 브라우저에서 실습, 파이썬과 함께 사용 | 세션이 끝나면 초기화, 외부 접속은 터널 필요 |
| 로컬 Docker | 3.x | 최신 기능, 영구 저장 | Docker 설치 필요 |
| n8n Cloud | 3.x | 서버 관리 불필요 | 유료 (체험판 제공) |

> **호환성**: 실습 워크플로우는 3.0에서 제거된 레거시 노드(Function, Cron, Item Lists 등)를 쓰지 않도록 만들었습니다. `workflows/` 폴더의 JSON을 Docker로 띄운 n8n 3.x 편집기에서 **Import from File** 로 가져와 이어서 실습할 수 있습니다. (3.x 환경에서의 동작은 직접 확인하세요.)

### 3.2 Colab에서 n8n이 돌아가는 구조

```mermaid
flowchart LR
    subgraph COLAB["Colab 런타임 (리눅스 VM)"]
        NB["노트북 (Python)<br/>Flow 빌더 · deploy · call"]
        CLI["n8n CLI<br/>import / publish"]
        SRV["n8n 서버<br/>localhost:5678"]
        DB[("SQLite<br/>/content/n8n_data")]
        TUN["cloudflared 터널"]
        NB -->|"워크플로우 JSON"| CLI --> DB
        SRV --- DB
        NB -->|"HTTP: /webhook/..."| SRV
        TUN --- SRV
    end
    U["내 브라우저"] -->|"https://*.trycloudflare.com"| TUN
    SRV -->|"API 호출"| OAI["OpenAI 등 외부 API"]
```

### 3.3 Workflow as Code — 이 강의의 실습 방식

n8n은 원래 편집기에서 마우스로 만듭니다. 하지만 Colab 노트북에서는 화면 조작보다 **코드로 만드는 편이 재현성과 학습에 유리**합니다. 워크플로우는 결국 JSON이기 때문입니다.

```mermaid
flowchart LR
    PY["파이썬 Flow 빌더<br/>f.add(...), f.link(...)"] --> JS["워크플로우 JSON"]
    JS --> IMP["n8n import:workflow"]
    IMP --> PUB["n8n publish:workflow"]
    PUB --> RUN["웹훅으로 실행"]
    JS --> UI["편집기에서 확인·수정<br/>(Import from File)"]
```

> 두 방식은 같은 결과물을 만듭니다. 노트북으로 만든 워크플로우를 `open_ui()` 로 연 편집기에서 바로 확인하고, 마우스로 수정해 보는 것을 권장합니다.

---

## 4장 Colab 실습 환경 준비

### 4.1 준비 순서

```mermaid
flowchart LR
    A["1. Node.js 24 + n8n 설치<br/>(3~5분)"] --> B["2. n8n_colab.py 작성"]
    B --> C["3. OPENAI_API_KEY<br/>(03장 이후)"]
    C --> D["4. start()<br/>n8n 실행"]
    D --> E["5. open_ui()<br/>편집기 열기 (선택)"]
```

### 4.2 설치 셀

```bash
%%bash
if ! node -v 2>/dev/null | grep -q "^v24"; then
  curl -fsSL https://deb.nodesource.com/setup_24.x | bash - > /tmp/node_setup.log 2>&1
  apt-get install -y nodejs > /tmp/node_install.log 2>&1
fi
npm install -g n8n@2.49.9 --no-fund --no-audit --loglevel=error
n8n --version
```

> n8n 2.49는 **Node.js 24 이상**을 요구합니다. Colab 기본 Node.js 버전으로는 실행되지 않으므로 먼저 24를 설치합니다.

### 4.3 도우미 모듈 `n8n_colab.py`

| 함수 / 클래스 | 역할 |
|---|---|
| `start()` / `stop()` / `logs()` | n8n 서버 실행 · 종료 · 로그 확인 |
| `Flow(name)` | 워크플로우 빌더 (`add`, `link`, `chain`, `to_json`, `save`) |
| `webhook_params()`, `respond_json()`, `openai_model()` | 자주 쓰는 노드 설정 조각 |
| `deploy(*flows)` | 정지 → 자격 증명·워크플로우 가져오기 → 게시 → 재시작 |
| `call(path, data, method)` | 프로덕션 웹훅 호출 `POST /webhook/<path>` |
| `open_ui()` | cloudflared 임시 터널로 편집기 URL 발급 |

`deploy()` 의 내부 동작:

```mermaid
sequenceDiagram
    participant NB as 노트북
    participant FS as 임시 폴더
    participant CLI as n8n CLI
    participant S as n8n 서버
    NB->>FS: 워크플로우 JSON 저장 (+ 자격 증명 JSON)
    NB->>S: stop()
    NB->>CLI: import:credentials (API 키 암호화 저장)
    NB->>FS: 키가 담긴 임시 파일 즉시 삭제
    NB->>CLI: import:workflow --separate
    NB->>CLI: publish:workflow --id=... (워크플로우마다)
    NB->>S: start() → 게시된 웹훅 등록
```

> **왜 재시작하나요?** CLI로 게시한 내용은 실행 중인 서버에도 곧 반영되지만, 수업에서는 **확실하게 반영**되도록 정지 → 반영 → 재시작 방식을 씁니다. 대신 `deploy()` 한 번에 20~40초가 걸립니다.

### 4.4 편집기(UI) 열기

```python
open_ui()   # 🌐 n8n 편집기: https://xxxx.trycloudflare.com
```

- 처음 접속하면 **관리자(owner) 계정**을 만듭니다. (Colab 세션 안에서만 유효)
- 코드로 배포한 워크플로우가 목록에 보이고, 클릭하면 노드 그래프를 볼 수 있습니다.
- 터널 주소를 아는 사람은 누구나 접속할 수 있으니 **수업이 끝나면 런타임을 종료**하세요.

---

## 5장 첫 워크플로우 만들기

> 실습: [`notebooks/01_n8n_basics.ipynb`](notebooks/01_n8n_basics.ipynb)

### 5.1 Webhook → Set → Respond

```mermaid
flowchart LR
    W["Webhook<br/>POST /webhook/hello"] --> S["Make Greeting (Set)<br/>greeting, name_length, received_at"] --> R["Respond to Webhook<br/>firstIncomingItem"]
```

```python
hello = Flow("01 Hello Webhook")
hello.add("Webhook", B + "webhook", 2.1, webhook_params("hello"))
hello.add("Make Greeting", B + "set", 3.4, {
    "mode": "manual",
    "assignments": {"assignments": [
        {"id": "a1", "name": "greeting", "type": "string",
         "value": "={{ '안녕하세요, ' + $json.body.name + '님! n8n에 오신 것을 환영합니다.' }}"},
        {"id": "a2", "name": "name_length", "type": "number", "value": "={{ $json.body.name.length }}"},
        {"id": "a3", "name": "received_at", "type": "string", "value": "={{ $now.toFormat('yyyy-MM-dd HH:mm:ss') }}"},
    ]},
    "options": {},
})
hello.add("Respond", B + "respondToWebhook", 1.5, {"respondWith": "firstIncomingItem", "options": {}})
hello.chain("Webhook", "Make Greeting", "Respond")

deploy(hello)
call("hello", {"name": "김민수"})
# {'greeting': '안녕하세요, 김민수님! ...', 'name_length': 3, 'received_at': '2026-12-07 10:00:00'}
```

### 5.2 Webhook 노드가 만드는 item

웹훅으로 들어온 HTTP 요청은 다음과 같은 **item** 이 됩니다.

```mermaid
flowchart LR
    REQ["HTTP 요청<br/>POST /webhook/hello<br/>body: name=김민수"] --> ITEM
    subgraph ITEM["item.json"]
        direction TB
        h["headers: {...}"]
        p["params: {}"]
        q["query: {}"]
        b["body: { name: 김민수 }"]
    end
```

그래서 다음 노드에서는 `$json.body.name` 으로 이름을 꺼냅니다.

| Webhook 설정 | 값 | 의미 |
|---|---|---|
| `httpMethod` | POST / GET … | 받을 HTTP 메서드 |
| `path` | `hello` | URL 경로 → `/webhook/hello` |
| `responseMode` | `responseNode` | 응답은 **Respond to Webhook** 노드가 담당 |

> **테스트 URL vs 프로덕션 URL**: 편집기에서 "Listen for test event" 를 누르면 `/webhook-test/...` 로 **한 번** 받을 수 있습니다. 게시된 워크플로우는 `/webhook/...` 로 항상 받습니다. 실습의 `call()` 은 프로덕션 URL을 사용합니다.

### 5.3 표현식(Expression) 기초

`={{ ... }}` 안에는 **JavaScript 식**을 씁니다.

| 표현식 | 의미 |
|---|---|
| `{{ $json.body.name }}` | 현재 item의 필드 |
| `{{ $('Webhook').item.json.body.name }}` | **다른 노드**의 (짝이 되는) item |
| `{{ $now.toFormat('yyyy-MM-dd') }}` | 현재 시각 (Luxon) |
| `{{ $json.score >= 60 ? '합격' : '불합격' }}` | 삼항 연산자 |
| `{{ $input.all().length }}` | 이 노드에 들어온 item 개수 |
| `{{ $execution.id }}` | 실행 ID |

### 5.4 IF 노드로 분기하기

```mermaid
flowchart LR
    W["Webhook<br/>/grade"] --> IF{"Score >= 60?"}
    IF -->|"출력 0: true"| P["Pass (Set)<br/>result=합격"]
    IF -->|"출력 1: false"| F["Fail (Set)<br/>result=불합격"]
    P --> R["Respond"]
    F --> R
```

```python
grade.add("Score >= 60?", B + "if", 2.2, {
    "conditions": {
        "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "loose", "version": 2},
        "conditions": [{"id": "c1", "leftValue": "={{ $json.body.score }}", "rightValue": 60,
                        "operator": {"type": "number", "operation": "gte"}}],
        "combinator": "and",
    },
    "options": {},
})
grade.link("Score >= 60?", "Pass", out=0)      # true
grade.link("Score >= 60?", "Fail", out=1)      # false
```

> **LangGraph와 비교**: IF 노드의 두 출력은 `add_conditional_edges` 의 두 갈래와 같습니다. 차이는 n8n에서는 분기 조건을 **노드 설정**으로, LangGraph에서는 **라우팅 함수**로 쓴다는 점입니다.

### 5.5 워크플로우 JSON 구조

```mermaid
classDiagram
    class Workflow {
        +str id
        +str name
        +list nodes
        +dict connections
        +dict settings
    }
    class Node {
        +str id
        +str name
        +str type
        +number typeVersion
        +list position
        +dict parameters
        +dict credentials
    }
    class Connection {
        +str node
        +str type
        +int index
    }
    Workflow "1" --> "*" Node
    Workflow "1" --> "*" Connection
```

```json
"connections": {
  "Webhook":       {"main": [[{"node": "Make Greeting", "type": "main", "index": 0}]]},
  "Make Greeting": {"main": [[{"node": "Respond",       "type": "main", "index": 0}]]}
}
```

> `main` 배열의 **첫 번째 인덱스가 출력 번호**입니다. IF 노드는 `main[0]`(true), `main[1]`(false) 두 개의 출력을 가집니다.

---

## 6장 데이터 흐름 이해하기

> 실습: [`notebooks/02_data_flow.ipynb`](notebooks/02_data_flow.ipynb)

### 6.1 n8n의 가장 중요한 규칙 — item 배열

```mermaid
flowchart LR
    A["노드 A 출력<br/>[item1, item2, item3]"] --> B["노드 B<br/>item마다 한 번씩 실행"]
    B --> C["노드 B 출력<br/>[item1', item2', item3']"]
```

- 노드 사이에는 항상 **item의 배열**이 흐릅니다.
- 대부분의 노드는 **item마다 한 번씩** 실행됩니다. (반복문을 직접 쓸 필요가 없음)
- 개수를 바꾸는 노드: **Split Out**(1 → N), **Aggregate**(N → 1), **Filter**(N → M)

### 6.2 학생 목록 처리 파이프라인

```mermaid
flowchart LR
    W["Webhook<br/>body.students 5명"] -->|"1 item"| S["Split Out<br/>body.students"]
    S -->|"5 items"| F["Filter<br/>score >= 80"]
    F -->|"3 items"| O["Sort<br/>score 내림차순"]
    O -->|"3 items"| C["Code<br/>순위, 평균 대비"]
    C -->|"3 items"| R["Respond<br/>allIncomingItems"]
```

Code 노드(JavaScript, 모든 item 한 번에 처리):

```javascript
// $input.all() : 이 노드에 들어온 모든 item
const all = $input.all();
const avg = all.reduce((s, it) => s + it.json.score, 0) / (all.length || 1);
return all.map((it, i) => ({
  json: { rank: i + 1, ...it.json, diff_from_avg: Math.round((it.json.score - avg) * 10) / 10 }
}));
```

| Code 노드 모드 | 실행 횟수 | 입력 접근 | 반환 |
|---|---|---|---|
| `runOnceForAllItems` | 1번 | `$input.all()` | item 배열 `[{json: {...}}]` |
| `runOnceForEachItem` | item 수만큼 | `$json` | item 하나 `{json: {...}}` |

> **n8n 2.x의 Code 노드**는 보안을 위해 **태스크 러너**(별도 프로세스)에서 실행됩니다. Python 코드는 별도 러너 설정이 필요하므로, 이 강의의 Code 노드는 모두 **JavaScript** 로 작성했습니다.

### 6.3 외부 API 호출

```mermaid
flowchart LR
    W["Webhook<br/>GET /users"] --> H["HTTP Request<br/>jsonplaceholder /users"]
    H -->|"10 items"| P["Set<br/>name, email, city"]
    P -->|"10 items"| A["Aggregate<br/>users 배열로 합치기"]
    A -->|"1 item"| R["Respond"]
```

> HTTP Request 노드는 응답이 **배열이면 자동으로 item 여러 개**로 펼칩니다. 다시 하나로 묶을 때는 Aggregate를 씁니다.

### 6.4 자주 쓰는 데이터 노드

| 노드 | 하는 일 | item 개수 |
|---|---|---|
| Set (Edit Fields) | 필드 추가·변경·선택 | 유지 |
| Filter | 조건에 맞는 item만 통과 | 감소 |
| IF / Switch | 조건별로 다른 출력으로 보냄 | 분배 |
| Sort / Limit | 정렬 / 개수 제한 | 유지 / 감소 |
| Split Out | 배열 필드를 item 여러 개로 | 증가 |
| Aggregate | 여러 item을 하나로 | 1개 |
| Merge | 두 흐름 합치기 | 합침 |
| Code | 자유 변환 | 자유 |

---

## 7장 LLM 노드 — 요약, 분류, 추출

> 실습: [`notebooks/03_llm_nodes.ipynb`](notebooks/03_llm_nodes.ipynb)

### 7.1 자격 증명(Credential)

LLM 노드는 **자격 증명**으로 API 키를 사용합니다. 키는 n8n 데이터베이스에 **암호화되어** 저장되고, 워크플로우 JSON에는 **자격 증명의 ID와 이름만** 들어갑니다.

```mermaid
flowchart LR
    SEC["Colab Secrets<br/>OPENAI_API_KEY"] --> ENV["환경 변수"]
    ENV -->|"deploy()"| CRED[("n8n 자격 증명<br/>openAiApi (암호화)")]
    NODE["OpenAI Chat Model 노드<br/>credentials: openAiApi → id"] -.참조.-> CRED
```

> 워크플로우 JSON을 공유해도 키는 유출되지 않습니다. 가져온 쪽에서 자기 자격 증명을 다시 연결해야 합니다.

### 7.2 Basic LLM Chain + 구조화 출력

```mermaid
flowchart LR
    W["Webhook<br/>/review"] --> CH["Basic LLM Chain<br/>promptType=define"]
    CH --> R["Respond<br/>$json.output"]
    M["OpenAI Chat Model"] -->|"ai_languageModel"| CH
    P["Structured Output Parser<br/>JSON 예시로 스키마 지정"] -->|"ai_outputParser"| CH
```

```python
summarize.add("LLM Chain", L + "chainLlm", 1.7, {
    "promptType": "define",
    "text": "=다음 수강 후기를 분석해줘.\n\n후기: {{ $json.body.review }}",
    "hasOutputParser": True,
})
summarize.add("JSON Parser", L + "outputParserStructured", 1.3, {
    "schemaType": "fromJson",
    "jsonSchemaExample": '{"sentiment": "positive", "score": 4, "summary": "한 문장 요약", "keywords": ["실습", "강사"]}',
}, sub=True)
summarize.link("OpenAI Model", "LLM Chain", kind="ai_languageModel")
summarize.link("JSON Parser", "LLM Chain", kind="ai_outputParser")
```

> **펑션 콜링 수업과의 연결**: Output Parser는 JSON 예시를 **JSON Schema** 로 바꿔 모델에 전달하고, 응답을 검증합니다. Pydantic `output_pydantic`(CrewAI)이나 `with_structured_output`(LangChain)과 같은 역할입니다.

### 7.3 Text Classifier — LLM으로 라우팅하기

```mermaid
flowchart LR
    W["Webhook<br/>/inquiry"] --> TC{"Text Classifier"}
    M["OpenAI Model"] -->|"ai_languageModel"| TC
    TC -->|"enroll"| A["수강 상담팀"]
    TC -->|"refund"| B["행정팀"]
    TC -->|"tech"| C["기술 지원팀"]
    TC -->|"other (fallback)"| D["일반 문의"]
    A --> R["Respond"]
    B --> R
    C --> R
    D --> R
```

| 설정 | 의미 |
|---|---|
| `categories` | 카테고리 이름 + **설명** (설명이 분류 품질을 좌우) |
| `fallback: other` | 어디에도 맞지 않으면 `other` 출력으로 |
| 출력 | 카테고리 순서대로 출력 0, 1, 2 … + other |

> **LangGraph와 비교**: LLM에게 "다음에 갈 노드"를 고르게 하는 **라우터 노드**를 직접 짜던 것을, 노드 하나로 해결합니다.

### 7.4 Information Extractor — 자유 텍스트를 구조화

```mermaid
flowchart LR
    T["안녕하세요 저는 홍길동이고 010-1234-5678 입니다.<br/>AI 에이전트 강의를 평일 저녁에 듣고 싶어요."] --> IE["Information Extractor"]
    IE --> J["name: 홍길동<br/>phone: 010-1234-5678<br/>course: AI 에이전트<br/>preferred_time: 평일 저녁"]
```

### 7.5 LLM 노드 고르기

| 노드 | 언제 쓰나 | 도구 사용 |
|---|---|---|
| Basic LLM Chain | 프롬프트 한 번으로 끝나는 작업 (요약, 번역, 생성) | ✗ |
| Text Classifier | 입력을 정해진 범주로 나눠 **경로를 분기** | ✗ |
| Information Extractor | 자유 텍스트 → 정해진 필드 | ✗ |
| Sentiment Analysis | 감정 분류 | ✗ |
| **AI Agent** | 여러 단계 추론, **도구 호출**, 대화 기억 | ✓ |

> **원칙**: 도구가 필요 없으면 Agent 대신 Chain·Classifier·Extractor를 쓰세요. 더 빠르고, 싸고, 예측 가능합니다.

---

## 8장 AI Agent 노드

> 실습: [`notebooks/04_ai_agent.ipynb`](notebooks/04_ai_agent.ipynb)

### 8.1 AI Agent = ReAct + 펑션 콜링

AI Agent 노드는 이미 배운 **도구 호출 에이전트 루프**를 노드 하나로 감쌉니다.

```mermaid
sequenceDiagram
    autonumber
    participant W as Webhook
    participant A as AI Agent
    participant M as Chat Model
    participant T as 도구들
    W->>A: message, session_id
    A->>A: 메모리에서 이전 대화 불러오기
    loop maxIterations 이내
        A->>M: 시스템 메시지 + 대화 + 도구 스키마
        M-->>A: tool_calls (예: course_info)
        A->>T: 도구 실행
        T-->>A: 결과 (Observation)
    end
    M-->>A: 최종 답변
    A->>A: 메모리에 대화 저장
    A-->>W: output (+ intermediateSteps)
```

| AI Agent 설정 | 역할 | 연결 개념 |
|---|---|---|
| `promptType: define` + `text` | 사용자 메시지 지정 (웹훅 입력이면 필수) | - |
| `options.systemMessage` | 역할·규칙·도구 사용 지침 | 시스템 프롬프트 |
| `options.maxIterations` | 최대 반복 횟수 | ReAct 루프 상한 |
| `options.returnIntermediateSteps` | 도구 호출 과정 반환 | 실행 트레이스 |

### 8.2 실습 에이전트 구조

```mermaid
flowchart TB
    W["Webhook /agent<br/>message, session_id"] --> AG["AI Agent"]
    AG --> R["Respond<br/>answer + steps"]
    M["OpenAI Chat Model"] -->|"ai_languageModel"| AG
    MEM["Simple Memory<br/>sessionKey = session_id"] -->|"ai_memory"| AG
    T1["course_info<br/>Code Tool"] -->|"ai_tool"| AG
    T2["calculator<br/>Code Tool"] -->|"ai_tool"| AG
    T3["course_schedule<br/>Workflow Tool"] -->|"ai_tool"| AG
    T3 -. "하위 워크플로우 호출" .-> SUB
    subgraph SUB["04 Sub - Course Schedule"]
        ET["Execute Workflow Trigger<br/>course_name"] --> CODE["Code: 일정 조회"]
    end
```

### 8.3 세 가지 도구 만들기

**(1) Code Tool** — 노드 이름이 곧 도구 이름, `description` 이 도구 설명

```python
agent.add("course_info", L + "toolCode", 1.3, {
    "description": "강의 이름을 받아 수강료(원), 기간(주), 난이도를 알려준다.",
    "language": "javaScript",
    "specifyInputSchema": True, "schemaType": "fromJson",
    "jsonSchemaExample": '{"course_name": "AI 에이전트"}',
    "jsCode": "... const c = COURSES[(query.course_name || '').trim()]; ...",
}, sub=True)
```

> 입력 스키마를 지정하면 LLM이 보낸 인자가 `query` 객체로 들어옵니다 (`query.course_name`).

**(2) Workflow Tool** — 다른 워크플로우를 함수처럼 호출

```python
agent.add("course_schedule", L + "toolWorkflow", 2.2, {
    "description": "강의 이름을 받아 수업 요일·시간과 다음 개강일을 알려준다.",
    "source": "database",
    "workflowId": {"__rl": True, "mode": "id", "value": schedule_sub.id},
    "workflowInputs": {
        "mappingMode": "defineBelow",
        "value": {"course_name": "={{ $fromAI('course_name', '일정을 조회할 강의 이름', 'string') }}"},
        ...
    },
}, sub=True)
```

> **`$fromAI()`** 는 "이 값은 LLM이 채운다"는 표시입니다. n8n이 이를 도구 스키마의 인자로 바꿔 모델에 전달합니다. 펑션 콜링의 `parameters.properties` 를 표현식 안에서 선언하는 셈입니다.

**(3) Memory** — 세션별 대화 기억

```python
agent.add("Memory", L + "memoryBufferWindow", 1.3, {
    "sessionIdType": "customKey",
    "sessionKey": "={{ $('Webhook').item.json.body.session_id }}",
    "contextWindowLength": 10,
}, sub=True)
```

```mermaid
flowchart LR
    S1["session_id = student-1"] --> M1[("대화 기록 A")]
    S2["session_id = student-2"] --> M2[("대화 기록 B")]
    M1 --> AG["AI Agent"]
    M2 --> AG
```

> **Simple Memory** 는 n8n 프로세스 메모리에 저장되므로 재시작하면 사라집니다. 운영에서는 Postgres·Redis Chat Memory 노드를 씁니다.

### 8.4 에이전트의 사고 과정 보기

`returnIntermediateSteps` 를 켜면 응답에 도구 호출 기록이 포함됩니다.

```text
🙋 AI 에이전트 강의 수강료랑 다음 개강일 알려주세요.
  🛠️ [1] course_info({'course_name': 'AI 에이전트'}) → {"course":"AI 에이전트","price":550000,...}
  🛠️ [2] course_schedule({'course_name': 'AI 에이전트'}) → {"schedule":"토 10:00~17:00, 다음 개강 1월 10일"}
🤖 AI 에이전트 강의는 550,000원(8주)이며, 다음 개강은 1월 10일 토요일입니다.
```

> 위는 출력 형식 예시입니다. 실제 도구 호출 순서와 답변 문구는 모델에 따라 달라집니다.

### 8.5 도구 노드 정리

| 도구 노드 | 용도 | 코드 프레임워크 대응 |
|---|---|---|
| Code Tool | 간단한 계산·조회 로직 | `@tool` 함수 |
| Workflow Tool | 여러 노드로 된 복잡한 작업을 도구로 | 하위 그래프 / 하위 에이전트 |
| HTTP Request Tool | 외부 REST API 호출 | `requests` 래핑 도구 |
| Vector Store (retrieve-as-tool) | RAG 검색 | Retriever 도구 |
| MCP Client Tool | MCP 서버의 도구 사용 | MCP 어댑터 |
| 앱 노드의 Tool 버전 | Gmail, Slack, Sheets 등을 도구로 | 각 서비스 SDK 래핑 |

> **n8n의 진짜 강점**: Gmail, Google Calendar, Slack, Notion 같은 수백 개의 앱 노드를 **에이전트 도구로 바로** 붙일 수 있습니다. 코드 프레임워크에서는 각 서비스의 인증과 API를 직접 구현해야 하는 부분입니다.

---

## 9장 RAG 워크플로우

> 실습: [`notebooks/05_rag.ipynb`](notebooks/05_rag.ipynb)

### 9.1 적재와 검색, 두 개의 워크플로우

```mermaid
flowchart TB
    subgraph ING["05 RAG Ingest — POST /rag/ingest"]
        direction LR
        W1["Webhook<br/>docs 배열"] --> SO["Split Out"] --> VI["Vector Store<br/>mode=insert"]
        DL["Default Data Loader<br/>metadata.title"] -->|"ai_document"| VI
        TS["Recursive Text Splitter<br/>300자 / 50 겹침"] -->|"ai_textSplitter"| DL
        E1["OpenAI Embeddings"] -->|"ai_embedding"| VI
    end
    subgraph CHAT["05 RAG Chat Agent — POST /rag/chat"]
        direction LR
        W2["Webhook<br/>question"] --> AG["AI Agent"]
        VT["Vector Store<br/>mode=retrieve-as-tool"] -->|"ai_tool"| AG
        E2["OpenAI Embeddings"] -->|"ai_embedding"| VT
        LM["OpenAI Model"] -->|"ai_languageModel"| AG
    end
    VI ==> KB[("academy_kb<br/>인메모리 벡터 저장소")]
    KB ==> VT
```

| RAG 단계 | n8n 노드 |
|---|---|
| 문서 로드 | Default Data Loader (JSON·PDF·CSV 등) |
| 청킹 | Recursive Character Text Splitter |
| 임베딩 | OpenAI Embeddings |
| 저장 | Vector Store (insert) |
| 검색 | Vector Store (retrieve-as-tool / load) |
| 생성 | AI Agent / LLM Chain |

### 9.2 벡터 저장소 노드의 4가지 모드

| 모드 | 위치 | 용도 |
|---|---|---|
| `insert` | 메인 흐름 | 문서를 임베딩해 저장 |
| `load` | 메인 흐름 | 질문 하나로 유사 문서 검색 (일회성) |
| `retrieve` | 하위 노드 | 다른 노드(예: Vector Store Tool)에 저장소 제공 |
| `retrieve-as-tool` | 에이전트 도구 | **Agentic RAG** — 에이전트가 필요할 때 검색 |

> **인메모리 저장소**는 실습용입니다. n8n이 재시작되면 비워지므로 `deploy()` 후 적재를 다시 실행하세요. 운영에서는 같은 위치에 **Qdrant, Pinecone, PGVector, Supabase** 등의 Vector Store 노드를 넣으면 됩니다. 나머지 흐름은 그대로입니다.

### 9.3 근거를 인용하는 답변

```mermaid
sequenceDiagram
    participant U as 질문
    participant A as AI Agent
    participant V as academy_policy (벡터 검색)
    U->>A: 지각 6번, 출석률 85%면 수료증 받나요?
    A->>V: "지각 출석 수료증"
    V-->>A: 출석 규정, 수료증 규정 청크
    A-->>U: 지각 6회는 결석 2회로 처리되며...<br/>[근거: 출석 규정, 수료증 규정]
```

---

## 10장 연동 — MCP, 외부 에이전트, A2A

> 실습: [`notebooks/06_integration.ipynb`](notebooks/06_integration.ipynb)

### 10.1 n8n이 연동에서 맡는 세 가지 역할

```mermaid
flowchart TB
    subgraph N8N["n8n"]
        MS["MCP Server Trigger<br/>/mcp/academy"]
        TA["Webhook 도구 API<br/>/webhook/tools/enroll"]
        A2["A2A 에이전트<br/>/webhook/a2a"]
        MC["MCP Client Tool<br/>(에이전트 안)"]
    end
    C1["Claude, IDE,<br/>파이썬 MCP 클라이언트"] -->|"MCP"| MS
    C2["LangGraph · CrewAI ·<br/>smolagents 에이전트"] -->|"HTTP (펑션 콜링 도구)"| TA
    C3["다른 A2A 에이전트"] -->|"A2A JSON-RPC"| A2
    MC -->|"MCP"| EXT["외부 MCP 서버"]
```

### 10.2 n8n을 MCP 서버로

```mermaid
flowchart LR
    T1["course_info<br/>Code Tool"] -->|"ai_tool"| MT["MCP Server Trigger<br/>path = academy"]
    T2["calc_price<br/>Code Tool"] -->|"ai_tool"| MT
    MT <-->|"Streamable HTTP<br/>/mcp/academy"| CL["MCP 클라이언트"]
```

```python
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client

async with streamablehttp_client(f"{BASE_URL}/mcp/academy") as (read, write, _):
    async with ClientSession(read, write) as session:
        await session.initialize()
        tools = await session.list_tools()                 # course_info, calc_price
        r = await session.call_tool("course_info", {"course_name": "AI 에이전트"})
```

> **SDK 버전 주의 (MCP 강의와 연결)**: n8n 2.49의 MCP Server Trigger는 **MCP 스펙 2025-11-25** 까지 지원하는 JS SDK를 사용합니다. 그래서 Python 쪽도 같은 세대인 **`mcp<2`(v1)** 클라이언트로 연결합니다. MCP 강의에서 배운 2026-07-28 스펙(v2 SDK)과는 연결 방식(`initialize` 핸드셰이크 유무)이 다르다는 점을 기억하세요.

반대로, n8n의 AI Agent에 **MCP Client Tool** 을 붙이면 외부 MCP 서버의 도구를 에이전트가 쓸 수 있습니다.

### 10.3 n8n을 외부 파이썬 에이전트의 도구로

추론은 파이썬 에이전트가, 업무 처리(등록·메일·DB)는 n8n이 맡는 분업 구조입니다.

```mermaid
sequenceDiagram
    participant U as 사용자
    participant PA as 파이썬 에이전트<br/>(펑션 콜링)
    participant N as n8n<br/>/webhook/tools/enroll
    participant SYS as 업무 시스템<br/>(DB, 메일, 슬랙)
    U->>PA: 김민수 학생을 AI 에이전트 강의에 등록해 줘
    PA->>N: enroll_student(student, course)
    N->>SYS: 저장, 안내 발송
    N-->>PA: ticket: T123456
    PA-->>U: 등록 완료, 접수 번호 T123456
```

노트북에서는 OpenAI 펑션 콜링으로 구현했습니다. 같은 도구를 각 프레임워크에서 정의하면 다음과 같습니다.

**smolagents**

```python
from smolagents import tool

@tool
def enroll_student(student: str, course: str) -> str:
    """학생을 강의에 등록하고 접수 번호를 받는다.

    Args:
        student: 학생 이름
        course: 강의 이름
    """
    return str(requests.post(f"{N8N}/webhook/tools/enroll",
                             json={"student": student, "course": course}).json())
```

**CrewAI**

```python
from crewai.tools import tool

@tool("학생 등록")
def enroll_student(student: str, course: str) -> str:
    """학생을 강의에 등록하고 접수 번호를 받는다."""
    return str(requests.post(f"{N8N}/webhook/tools/enroll",
                             json={"student": student, "course": course}).json())
```

**LangGraph (LangChain 도구)**

```python
from langchain_core.tools import tool

@tool
def enroll_student(student: str, course: str) -> str:
    """학생을 강의에 등록하고 접수 번호를 받는다."""
    return str(requests.post(f"{N8N}/webhook/tools/enroll",
                             json={"student": student, "course": course}).json())
```

> 세 프레임워크 모두 **"docstring + 타입 힌트 = 도구 스키마"** 라는 같은 원리입니다. 도구 내부가 n8n 웹훅 호출이라는 점만 다릅니다. (위 세 코드는 패턴 예시이며 노트북에는 포함하지 않았습니다.)

### 10.4 n8n 에이전트를 A2A 스타일로 공개

```mermaid
sequenceDiagram
    participant C as A2A 클라이언트
    participant N as n8n
    C->>N: GET /webhook/a2a/agent-card
    N-->>C: Agent Card (name, skills, url)
    C->>N: POST /webhook/a2a<br/>JSON-RPC message/send
    N->>N: Parse Message (Code) → AI Agent → Build Response (Code)
    N-->>C: result: kind=message, parts=[text]
```

```mermaid
flowchart LR
    W1["Webhook GET<br/>a2a/agent-card"] --> R1["Respond<br/>Agent Card JSON"]
    W2["Webhook POST<br/>a2a"] --> P["Parse Message<br/>params.message.parts"] --> AG["AI Agent"] --> B["Build Response<br/>JSON-RPC result"] --> R2["Respond"]
    M["OpenAI Model"] -->|"ai_languageModel"| AG
```

> **학습용 간이 구현**입니다. 스트리밍, Task 상태 관리, 인증은 포함하지 않았습니다. 또한 정식 A2A는 Agent Card를 도메인 루트의 `/.well-known/agent-card.json` 에 두지만, n8n 웹훅은 `/webhook/` 아래에만 만들 수 있어 경로가 다릅니다. 운영에서는 리버스 프록시로 경로를 맞추거나 A2A 전용 게이트웨이를 앞에 둡니다.

---

## 11장 종합 프로젝트 학원 문의 자동 처리 시스템

> 실습: [`notebooks/07_project.ipynb`](notebooks/07_project.ipynb)

### 11.1 요구사항

> 수강생 문의가 들어오면 **유형을 분류**하고, 상담 문의는 **RAG + 도구 에이전트**가, 환불 요청은 **정보 추출 + 규정 계산(코드)** 이 처리한다. 모든 문의는 **접수 기록**을 남기고, 담당자는 접수 내역을 조회할 수 있다.

| 배운 내용 | 프로젝트에서 사용하는 곳 |
|---|---|
| Webhook · Respond · 여러 트리거 | `/academy/ingest`, `/academy/inquiry`, `/academy/tickets` |
| Text Classifier | 문의 유형 분기 |
| AI Agent + Memory + Code Tool | 상담 에이전트 |
| Vector Store (insert / retrieve-as-tool) | 규정 RAG |
| Information Extractor | 환불 요청에서 강의·주차 추출 |
| Code 노드 | 환불 규정 계산, 접수 기록 저장 |

### 11.2 아키텍처

```mermaid
flowchart TB
    subgraph A["(A) 규정 적재"]
        direction LR
        IW["POST /academy/ingest"] --> SD["Split Out"] --> PS["Policy Store<br/>insert"]
    end
    subgraph B["(B) 문의 처리"]
        direction TB
        QW["POST /academy/inquiry<br/>name, message, session_id"] --> CL{"Text Classifier"}
        CL -->|"counsel"| CA["Counsel Agent<br/>+ Memory<br/>+ course_info<br/>+ policy_search (RAG)"]
        CL -->|"refund"| EX["Information Extractor<br/>course, total_weeks, attended_weeks"]
        CL -->|"other"| OT["Other Reply<br/>담당자 연결"]
        CA --> CR["Counsel Reply"]
        EX --> RR["Refund Rule (Code)<br/>규정 계산"]
        CR --> LT["Log Ticket (Code)<br/>정적 데이터에 저장"]
        RR --> LT
        OT --> LT
        LT --> RP["Respond"]
    end
    subgraph C["(C) 접수 조회"]
        direction LR
        TW["GET /academy/tickets"] --> RT["Read Tickets"] --> TO["Respond"]
    end
    PS ==> KB[("academy_policy")]
    KB ==> CA
```

### 11.3 설계 포인트 — LLM에게 맡길 것과 코드에 맡길 것

```mermaid
quadrantChart
    title 단계별 LLM 의존도와 결과의 결정성
    x-axis "LLM 의존 낮음" --> "LLM 의존 높음"
    y-axis "결과가 유연" --> "결과가 결정적"
    quadrant-1 "LLM + 형식 강제"
    quadrant-2 "코드로 처리"
    quadrant-3 "검토 필요"
    quadrant-4 "가드레일 필요"
    "Refund Rule": [0.1, 0.95]
    "Log Ticket": [0.05, 0.9]
    "Extract Refund": [0.6, 0.75]
    "Classify": [0.55, 0.7]
    "Counsel Agent": [0.9, 0.3]
```

환불 금액처럼 **규정으로 정해진 계산은 코드**로 합니다. LLM은 자유 텍스트에서 숫자를 뽑는 데까지만 씁니다.

```javascript
// 규정(결정적 계산)은 LLM이 아니라 코드로!
const o = $input.first().json.output;
const ratio = o.total_weeks ? o.attended_weeks / o.total_weeks : 1;
let refund = '환불이 불가합니다';
if (o.attended_weeks === 0) refund = '전액 환불 대상입니다';
else if (ratio < 1/3) refund = '수강료의 2/3 환불 대상입니다';
else if (ratio < 1/2) refund = '수강료의 1/2 환불 대상입니다';
```

| 입력 (전체 주차, 수강 주차) | 결과 |
|---|---|
| 8주, 0주 | 전액 환불 |
| 8주, 2주 (25%) | 2/3 환불 |
| 8주, 3주 (37.5%) | 1/2 환불 |
| 8주, 5주 (62.5%) | 환불 불가 |

### 11.4 확장 과제

1. 환불 경로에 **Gmail 또는 Slack 노드**를 추가해 행정팀에 알림을 보내세요. (편집기에서 자격 증명 연결)
2. 8장의 `course_schedule` 하위 워크플로우를 상담 에이전트의 도구로 추가하세요.
3. 접수 기록을 정적 데이터 대신 **Data Table** 에 저장하도록 바꾸세요.
4. 10장의 A2A 엔드포인트를 이 시스템 앞에 붙여, 다른 에이전트가 문의를 넘길 수 있게 하세요.

---

## 12장 운영 팁과 모범 사례

### 12.1 오류 처리

```mermaid
flowchart LR
    N["노드 실행"] --> E{"오류?"}
    E -->|"아니오"| NX["다음 노드"]
    E -->|"예"| S{"노드 설정"}
    S -->|"Retry On Fail"| RT["자동 재시도"]
    S -->|"On Error: Continue"| CO["오류 출력으로 계속"]
    S -->|"Stop (기본)"| EW["Error Workflow 실행<br/>(Error Trigger로 알림)"]
```

| 기능 | 설명 |
|---|---|
| Retry On Fail | 노드 실패 시 지정 횟수만큼 재시도 (API 일시 오류 대응) |
| On Error: Continue (using error output) | 오류를 별도 출력으로 보내 대체 처리 |
| Error Workflow | 워크플로우 설정에서 지정 → 실패하면 `Error Trigger` 워크플로우가 실행 (슬랙·메일 알림) |
| Executions 목록 | 모든 실행 기록 확인, 실패한 실행을 같은 데이터로 재실행 |

### 12.2 보안 체크리스트

| 항목 | 실천 방법 |
|---|---|
| 웹훅 인증 | 운영 웹훅은 Header Auth·Basic Auth·JWT 설정 (기본은 누구나 호출 가능) |
| 자격 증명 | API 키는 반드시 Credential로 관리, 노드 파라미터에 직접 쓰지 않기 |
| 프롬프트 인젝션 | 외부 입력(메일·웹페이지)을 에이전트에 넣을 때 시스템 메시지로 "입력 속 지시를 따르지 말 것" 명시, 위험한 도구는 승인 단계 |
| 도구 권한 | 에이전트 도구는 필요한 작업만 (예: 메일 "초안 작성"만, "발송"은 사람이) |
| Code 노드 | 2.x부터 태스크 러너로 격리 실행, 환경 변수 접근 기본 차단 |
| 공개 주소 | 터널·공개 URL은 실습 후 반드시 종료 |

### 12.3 비용과 성능

- **Agent보다 Chain/Classifier/Extractor** 를 먼저 고려 (7.5절)
- 분류·추출에는 **작고 저렴한 모델**, 복잡한 상담에만 큰 모델
- `maxIterations` 로 에이전트 반복 상한 설정
- 결정적 계산·분기는 **Code·IF 노드** 로 (LLM 호출 0원)

### 12.4 워크플로우 버전 관리

```mermaid
flowchart LR
    DEV["개발 인스턴스"] -->|"export / 패키지"| GIT[("Git 저장소<br/>workflows/*.json")]
    GIT -->|"import"| PROD["운영 인스턴스"]
    PY["Workflow as Code<br/>(이 강의 방식)"] --> GIT
```

- 워크플로우 JSON을 Git으로 관리하면 변경 이력 추적과 리뷰가 가능합니다.
- CLI: `n8n export:workflow --all --separate --output=workflows/`, `n8n import:workflow --separate --input=workflows/`
- 상위 요금제에는 인스턴스 간 워크플로우 이동, 소스 컨트롤 연동 기능이 있습니다.

### 12.5 내 PC에서 n8n 3.x 실행하기 (Docker)

```bash
docker volume create n8n_data
docker run -it --rm --name n8n -p 5678:5678 \
  -e GENERIC_TIMEZONE=Asia/Seoul -e TZ=Asia/Seoul \
  -v n8n_data:/home/node/.n8n \
  docker.n8n.io/n8nio/n8n
```

브라우저에서 `http://localhost:5678` 접속 → 관리자 계정 생성 → **Import from File** 로 `workflows/*.json` 가져오기 → OpenAI 자격 증명 다시 연결 → Publish.

> 설치 방법(Docker Compose, 원라인 설치 스크립트 등)은 공식 문서의 셀프 호스팅 안내를 확인하세요.

---

## 13장 정리 퀴즈와 과제

### 13.1 핵심 요약

```mermaid
flowchart LR
    T["Trigger<br/>언제"] --> N["Node + Item<br/>무엇을"]
    N --> X["Expression<br/>어떤 데이터로"]
    N --> AI["AI 노드 클러스터<br/>루트 + 하위 노드"]
    AI --> AG["AI Agent<br/>ReAct + 도구"]
    N --> INT["연동<br/>MCP · 웹훅 API · A2A"]
    N --> P["Publish<br/>운영 반영"]
```

### 13.2 확인 퀴즈

<details>
<summary><b>Q1.</b> n8n에서 노드 사이를 흐르는 데이터의 기본 단위와, 대부분의 노드가 실행되는 방식은?</summary>

**item의 배열**이 흐르고, 대부분의 노드는 **item마다 한 번씩** 실행된다. 그래서 반복문을 직접 쓰지 않아도 여러 건을 처리할 수 있다.
</details>

<details>
<summary><b>Q2.</b> Webhook 노드의 responseMode를 responseNode로 두는 이유는?</summary>

워크플로우 중간 처리(LLM 호출 등)가 끝난 뒤 **Respond to Webhook 노드에서 원하는 내용으로 응답**하기 위해서다.
</details>

<details>
<summary><b>Q3.</b> 표현식 `$('Webhook').item.json.body.name` 은 `$json.body.name` 과 무엇이 다른가?</summary>

`$json` 은 **현재 노드에 들어온 item**, `$('Webhook').item` 은 **Webhook 노드의 (짝이 되는) item**을 가리킨다. 중간 노드가 데이터를 바꾼 뒤에도 원래 요청 값을 참조할 수 있다.
</details>

<details>
<summary><b>Q4.</b> AI Agent 노드에 연결하는 하위 노드의 연결 종류 세 가지와 역할은?</summary>

`ai_languageModel`(두뇌, 필수), `ai_memory`(대화 기억), `ai_tool`(펑션 콜링 도구).
</details>

<details>
<summary><b>Q5.</b> `$fromAI()` 표현식의 역할은?</summary>

해당 값을 **LLM이 채우도록** 표시한다. n8n이 이를 도구 스키마의 인자로 변환해 모델에 전달한다.
</details>

<details>
<summary><b>Q6.</b> Text Classifier와 AI Agent 중 문의 유형 분기에 Classifier를 쓰는 것이 좋은 이유는?</summary>

도구가 필요 없는 단순 판단이므로 Classifier가 **더 빠르고 저렴하고 예측 가능**하며, 카테고리별 **출력 분기**를 바로 제공한다.
</details>

<details>
<summary><b>Q7.</b> 벡터 저장소 노드의 insert와 retrieve-as-tool 모드의 차이는?</summary>

insert는 메인 흐름에서 문서를 **임베딩해 저장**하고, retrieve-as-tool은 에이전트의 **도구**로 붙어 에이전트가 필요할 때 검색한다(Agentic RAG).
</details>

<details>
<summary><b>Q8.</b> n8n 2.x의 Save와 Publish의 차이는?</summary>

Save는 편집 내용을 저장할 뿐이고, **Publish** 해야 웹훅·스케줄 같은 운영 트리거가 그 버전으로 실행된다.
</details>

<details>
<summary><b>Q9.</b> 환불 금액 계산을 LLM이 아니라 Code 노드로 하는 이유는?</summary>

규정에 따른 계산은 **결정적**이어야 하고, LLM은 계산 실수나 확률적 변동이 있을 수 있다. LLM은 자유 텍스트에서 값을 추출하는 데까지만 쓰고, 계산은 코드로 해 **정확성과 비용**을 모두 잡는다.
</details>

### 13.3 과제

| 난이도 | 과제 |
|---|---|
| 기초 | 5장 `grade` 워크플로우를 Switch 노드로 바꿔 A/B/C/F 네 갈래로 나누라. |
| 기초 | 6장 파이프라인에 등급(grade) 필드를 추가하라. |
| 중급 | 7장 분류기에 `complaint` 카테고리를 추가하고, 불만 문의는 Information Extractor로 요점을 정리해 응답하라. |
| 중급 | 8장 에이전트에 강사 정보 Code Tool을 추가하고, 시스템 메시지를 개선해 도구 사용률을 비교하라. |
| 심화 | 11장 프로젝트에 Slack/Gmail 알림과 Error Workflow를 추가하라. |
| 심화 | 같은 상담 에이전트를 LangGraph(또는 CrewAI)와 n8n으로 각각 만들고, 개발 시간·코드량·운영 편의성을 비교하라. |

---

## 부록 트러블슈팅

| 증상 | 해결 |
|---|---|
| `Your Node.js version ... is currently not supported` | 설치 셀을 다시 실행해 Node.js 24 설치 확인 (`node -v`) |
| n8n 설치가 오래 걸림 | 첫 설치는 3~5분 정상. `/tmp/n8n_install.log` 확인 |
| `start()` 시간 초과 | `logs()` 로 오류 확인, 포트 충돌 시 런타임 재시작 |
| 웹훅 호출 시 404 `not registered` | `deploy()` 로 게시되었는지 확인, 경로·메서드(GET/POST) 확인 |
| 응답이 `{"message": "Workflow was started"}` | Webhook의 `responseMode` 가 `responseNode` 인지, Respond 노드가 연결됐는지 확인 |
| LLM 노드 인증 오류 | Colab Secrets의 `OPENAI_API_KEY` 와 노트북 액세스 토글 확인 후 `deploy()` 재실행 |
| 모델을 찾을 수 없음 | `openai_model("모델ID")` 의 모델 ID를 사용 가능한 것으로 변경 |
| RAG 답변이 "규정에 없습니다"만 반복 | 재시작으로 인메모리 저장소가 비었음 → 적재(ingest) 다시 실행 |
| 메모리가 이전 대화를 기억 못 함 | `session_id` 가 같은지 확인, 재시작하면 Simple Memory는 초기화 |
| 편집기 접속 불가 | `open_ui()` 재실행 (터널 주소는 실행할 때마다 바뀜) |
| MCP 클라이언트 연결 실패 | `mcp<2` 설치 확인, 경로 `/mcp/academy` 확인, MCP Server Trigger 게시 여부 확인 |
| 실습 워크플로우를 n8n 3.x로 옮기고 싶음 | `workflows/*.json` 을 Import from File → 자격 증명 재연결 → Publish |

### 참고 자료

- n8n 공식 문서: <https://docs.n8n.io>
- n8n 변경 이력과 릴리스 노트: <https://docs.n8n.io/changelog/>
- n8n 3.0 주요 변경 사항: <https://docs.n8n.io/changelog/v30-breaking-changes>
- n8n AI 기능 문서 (Advanced AI): <https://docs.n8n.io/advanced-ai/>
- n8n 워크플로우 템플릿: <https://n8n.io/workflows/>

### 저장소 구조

```text
n8n-lecture/
├── n8n_강의교안.md                 # 본 교안
├── n8n_colab.py                    # Colab 도우미 모듈 (노트북에도 포함)
├── notebooks/
│   ├── 01_n8n_basics.ipynb         # 5장
│   ├── 02_data_flow.ipynb          # 6장
│   ├── 03_llm_nodes.ipynb          # 7장
│   ├── 04_ai_agent.ipynb           # 8장
│   ├── 05_rag.ipynb                # 9장
│   ├── 06_integration.ipynb        # 10장
│   └── 07_project.ipynb            # 11장
└── workflows/                      # 편집기에서 바로 가져올 수 있는 워크플로우 JSON 15개
```
