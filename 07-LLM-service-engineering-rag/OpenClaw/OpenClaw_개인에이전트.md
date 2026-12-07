# OpenClaw로 만드는 상시 개인 AI 에이전트

> **대상**: AI 입문 개발자 (LLM · RAG · ReAct · 펑션 콜링 · LangGraph 학습 완료)
> **실행 환경**: Google Colab (Node.js 24 + OpenClaw 2026.12.4)
> **실습 자료**: 노트북 [`notebooks/`](notebooks/) · 도우미 모듈 [`oc_colab.py`](oc_colab.py)

---

## 목차

- [0장 강의 개요](#0장-강의-개요)
  - [학습 목표](#학습-목표)
  - [선수 지식과 이번 강의의 연결](#선수-지식과-이번-강의의-연결)
  - [강의 구성과 실습 노트북](#강의-구성과-실습-노트북)
- [1장 OpenClaw는 무엇인가](#1장-openclaw는-무엇인가)
  - [1.1 "탭을 닫으면 사라지는" 에이전트의 한계](#11-탭을-닫으면-사라지는-에이전트의-한계)
  - [1.2 짧은 역사](#12-짧은-역사)
  - [1.3 비유 — 집사와 집](#13-비유--집사와-집)
- [2장 아키텍처](#2장-아키텍처)
  - [2.1 전체 구조](#21-전체-구조)
  - [2.2 메시지 한 건이 처리되는 흐름](#22-메시지-한-건이-처리되는-흐름)
  - [2.3 LangGraph 앱과 비교](#23-langgraph-앱과-비교)
- [3장 에이전트 루프와 시스템 프롬프트](#3장-에이전트-루프와-시스템-프롬프트)
  - [3.1 에이전트 루프 = ReAct + 펑션 콜링](#31-에이전트-루프--react--펑션-콜링)
  - [3.2 도구 · 스킬 · 플러그인의 차이](#32-도구--스킬--플러그인의-차이)
- [4장 Colab 실습 환경 준비](#4장-colab-실습-환경-준비)
  - [4.1 Colab에서 OpenClaw가 돌아가는 구조](#41-colab에서-openclaw가-돌아가는-구조)
  - [4.2 준비 순서](#42-준비-순서)
  - [4.3 비대화형 온보딩](#43-비대화형-온보딩)
  - [4.4 OpenClaw에게 말을 거는 세 가지 방법](#44-openclaw에게-말을-거는-세-가지-방법)
  - [4.5 도우미 모듈 `oc_colab.py`](#45-도우미-모듈-oc_colabpy)
- [5장 설치와 첫 대화](#5장-설치와-첫-대화)
  - [5.1 상태 확인](#51-상태-확인)
  - [5.2 CLI로 대화하기](#52-cli로-대화하기)
  - [5.3 OpenAI 호환 API로 대화하기](#53-openai-호환-api로-대화하기)
  - [5.4 세션의 개념](#54-세션의-개념)
- [6장 워크스페이스와 메모리](#6장-워크스페이스와-메모리)
  - [6.1 워크스페이스 파일 지도](#61-워크스페이스-파일-지도)
  - [6.2 페르소나 설계 예시](#62-페르소나-설계-예시)
  - [6.3 메모리의 3단계 구조](#63-메모리의-3단계-구조)
  - [6.4 주의 — 메모리 파일을 바깥에서 고치면 격리된다](#64-주의--메모리-파일을-바깥에서-고치면-격리된다)
- [7장 스킬 만들기](#7장-스킬-만들기)
  - [7.1 스킬의 구조](#71-스킬의-구조)
  - [7.2 스킬은 어떻게 쓰이나 — 점진적 로딩](#72-스킬은-어떻게-쓰이나--점진적-로딩)
  - [7.3 실습 스킬 두 가지](#73-실습-스킬-두-가지)
  - [7.4 스킬 로딩 우선순위](#74-스킬-로딩-우선순위)
  - [7.5 커뮤니티 스킬과 공급망 위험](#75-커뮤니티-스킬과-공급망-위험)
- [8장 도구, 도구 정책, MCP](#8장-도구-도구-정책-mcp)
  - [8.1 내장 도구 지도](#81-내장-도구-지도)
  - [8.2 실행 승인과 도구 정책](#82-실행-승인과-도구-정책)
  - [8.3 MCP 서버 연결](#83-mcp-서버-연결)
- [9장 자동화와 연동](#9장-자동화와-연동)
  - [9.1 상시 에이전트의 세 가지 트리거](#91-상시-에이전트의-세-가지-트리거)
  - [9.2 예약 작업 (Automations)](#92-예약-작업-automations)
  - [9.3 인바운드 웹훅](#93-인바운드-웹훅)
  - [9.4 LangGraph 안에서 OpenClaw를 노드로 쓰기](#94-langgraph-안에서-openclaw를-노드로-쓰기)
- [10장 멀티 에이전트와 채널](#10장-멀티-에이전트와-채널)
  - [10.1 에이전트 여러 개 두기](#101-에이전트-여러-개-두기)
  - [10.2 채널 연결과 페어링 (텔레그램 예시)](#102-채널-연결과-페어링-텔레그램-예시)
- [11장 보안 — 상시 에이전트를 안전하게](#11장-보안--상시-에이전트를-안전하게)
  - [11.1 왜 특히 위험한가](#111-왜-특히-위험한가)
  - [11.2 신뢰 모델 — Gateway 하나 = 신뢰 경계 하나](#112-신뢰-모델--gateway-하나--신뢰-경계-하나)
  - [11.3 방어 체크리스트](#113-방어-체크리스트)
- [12장 종합 프로젝트 강사용 업무 비서](#12장-종합-프로젝트-강사용-업무-비서)
  - [12.1 요구사항](#121-요구사항)
  - [12.2 아키텍처](#122-아키텍처)
  - [12.3 시나리오 흐름](#123-시나리오-흐름)
  - [12.4 확장 과제](#124-확장-과제)
- [13장 비교와 정리](#13장-비교와-정리)
  - [13.1 지금까지 배운 도구들의 위치](#131-지금까지-배운-도구들의-위치)
  - [13.2 핵심 요약](#132-핵심-요약)
  - [13.3 확인 퀴즈](#133-확인-퀴즈)
  - [13.4 과제](#134-과제)
- [부록 트러블슈팅](#부록-트러블슈팅)
  - [내 PC나 서버에 설치하기](#내-pc나-서버에-설치하기)
  - [참고 자료](#참고-자료)
  - [저장소 구조](#저장소-구조)

---

## 0장 강의 개요

### 학습 목표

1. OpenClaw가 일반 챗봇·코딩 에이전트·LangGraph 앱과 **무엇이 다른지** 설명할 수 있다.
2. **Gateway · 워크스페이스 · 스킬 · 도구 · 자동화** 로 이루어진 구조를 그림으로 설명할 수 있다.
3. 워크스페이스 파일(SOUL.md, AGENTS.md, MEMORY.md …)로 **페르소나와 기억**을 설계할 수 있다.
4. **SKILL.md** 스킬과 **MCP 서버**로 에이전트의 능력을 확장할 수 있다.
5. 예약 작업·웹훅·OpenAI 호환 API로 OpenClaw를 **다른 시스템과 연동**할 수 있다.
6. 상시 에이전트의 **보안 위험**을 이해하고 기본 방어 설정을 적용할 수 있다.

### 선수 지식과 이번 강의의 연결

```mermaid
flowchart LR
    subgraph learned["이미 배운 것"]
        LLM["LLM"]
        FC["펑션 콜링"]
        ReAct["ReAct"]
        RAG["RAG"]
        LG["LangGraph"]
    end
    subgraph oc["이번 강의: OpenClaw"]
        LOOP["에이전트 루프<br/>도구 호출 반복"]
        TOOLS["내장 도구<br/>exec, read, write, web"]
        MEM["파일 기반 메모리<br/>MEMORY.md, memory/"]
        GW["Gateway<br/>항상 켜진 런타임"]
        AUTO["자동화<br/>예약 작업, 웹훅"]
    end
    LLM --> LOOP
    ReAct --> LOOP
    FC --> TOOLS
    RAG --> MEM
    LG --> GW
    LG --> AUTO
```

> **한 문장 요약**: LangGraph로 만든 에이전트는 "요청이 오면 실행되는 프로그램"이지만, OpenClaw는 "**내 서버에서 24시간 살아 있으면서 메신저로 말을 걸 수 있고, 스스로 일정에 맞춰 일하는 비서**"입니다.

### 강의 구성과 실습 노트북

| 장 | 주제 | 실습 노트북 | 예상 시간 |
|---|---|---|---|
| 1~4 | 개념 · 아키텍처 · 에이전트 루프 · 환경 | - | 60분 |
| 5 | 설치와 첫 대화 | [`01_setup_first_chat.ipynb`](notebooks/01_setup_first_chat.ipynb) | 40분 |
| 6 | 워크스페이스와 메모리 | [`02_workspace_memory.ipynb`](notebooks/02_workspace_memory.ipynb) | 50분 |
| 7 | 스킬 | [`03_skills.ipynb`](notebooks/03_skills.ipynb) | 50분 |
| 8 | 도구 · 도구 정책 · MCP | [`04_tools_mcp.ipynb`](notebooks/04_tools_mcp.ipynb) | 50분 |
| 9 | 자동화와 연동 | [`05_automation_integration.ipynb`](notebooks/05_automation_integration.ipynb) | 60분 |
| 10~12 | 멀티 에이전트 · 보안 · 종합 프로젝트 | [`06_project_assistant.ipynb`](notebooks/06_project_assistant.ipynb) | 90분 |
| 13 | 비교 · 정리 | - | 20분 |

> **Colab에서 바로 열기**: 저장소를 GitHub에 올린 뒤 `<USER>/<REPO>` 를 바꾸세요.
> `https://colab.research.google.com/github/<USER>/<REPO>/blob/main/notebooks/01_setup_first_chat.ipynb`

---

## 1장 OpenClaw는 무엇인가

### 1.1 "탭을 닫으면 사라지는" 에이전트의 한계

지금까지 만든 에이전트(LangGraph, CrewAI 등)는 대부분 **누군가 실행해야 동작**합니다.

```mermaid
flowchart LR
    subgraph A["일반 챗봇 / 에이전트 앱"]
        direction TB
        a1["사용자가 창을 연다"] --> a2["질문한다"] --> a3["답한다"] --> a4["창을 닫으면 끝"]
    end
    subgraph B["OpenClaw (상시 에이전트)"]
        direction TB
        b1["내 서버에서 24시간 실행"]
        b2["메신저 · 웹 · CLI 어디서든 대화"]
        b3["정해진 시간에 스스로 작업"]
        b4["외부 이벤트(웹훅)에 반응"]
        b5["파일에 기억을 쌓아 감"]
        b1 --- b2
        b1 --- b3
        b1 --- b4
        b1 --- b5
    end
```

OpenClaw는 **셀프 호스팅 오픈소스 개인 AI 에이전트**입니다. 내 컴퓨터나 서버에서 실행되며 다음을 합니다.

| 특징 | 설명 |
|---|---|
| 상시 실행 | Gateway 프로세스가 계속 떠 있으면서 요청과 일정을 처리 |
| 멀티 채널 | WhatsApp, Telegram, Discord, Slack, Signal, iMessage, 웹 UI, CLI |
| 실제 행동 | 셸 명령, 파일 읽기·쓰기, 웹 검색·브라우저 조작, 메시지 전송 |
| 모델 독립 | OpenAI, Anthropic, Google 등 API 모델과 로컬 모델 모두 사용 |
| 파일 기반 | 성격·지침·기억이 모두 **사람이 읽을 수 있는 Markdown 파일** |
| 확장 | 스킬(SKILL.md), 플러그인, MCP 서버 |

### 1.2 짧은 역사

```mermaid
timeline
    title OpenClaw의 발전
    2025-11 : 오픈소스 공개 (초기 이름 Clawdbot)
            : 몇 주 만에 GitHub 스타 폭증
    2026-01 : 상표 문제로 Moltbot으로 개명 (1월 27일)
            : 사흘 뒤 OpenClaw로 최종 개명 (1월 30일)
    2026 상반기 : 스킬 저장소 ClawHub 등 생태계 확장
    2026-08 : 2.0 (버전 2026.8.1)
            : 설치 간소화, 브라우저 UI 재구성, 보안 강화
    2026-12 : 2026.12.x
            : 이 강의의 기준 버전
```

> **버전 표기**: OpenClaw는 `연.월.번호` 형식(예: `2026.12.4`)을 씁니다. 업데이트가 매우 잦으므로 수업 전 `npm view openclaw version` 으로 최신 버전과 변경 사항을 확인하세요.

### 1.3 비유 — 집사와 집

```mermaid
flowchart TB
    subgraph HOUSE["워크스페이스 = 집사의 방"]
        S["SOUL.md<br/>성격과 말투"]
        A["AGENTS.md<br/>업무 지침"]
        U["USER.md<br/>주인에 대한 정보"]
        M["MEMORY.md + memory/<br/>일기장과 수첩"]
        K["skills/<br/>업무 매뉴얼"]
    end
    GW["Gateway = 집사 본인<br/>(항상 깨어 있음)"] --> HOUSE
    PHONE["주인의 전화·메신저"] --> GW
    CAL["달력의 알람<br/>(예약 작업)"] --> GW
    DOOR["초인종<br/>(웹훅)"] --> GW
    GW --> HANDS["손발 = 도구<br/>셸, 파일, 웹, 메시지"]
```

> 집사(Gateway)는 매일 아침 자기 방의 메모(워크스페이스 파일)를 읽고 하루를 시작합니다. 방에 적힌 것만 기억합니다. **"숨겨진 기억"은 없습니다.**

---

## 2장 아키텍처

### 2.1 전체 구조

```mermaid
flowchart LR
    subgraph CH["채널 (사람이 말을 거는 곳)"]
        TG["Telegram"]
        WA["WhatsApp"]
        SL["Slack · Discord"]
    end
    subgraph CL["제어 클라이언트"]
        CLI["CLI<br/>openclaw agent"]
        UI["Control UI<br/>(웹)"]
        API["HTTP API<br/>/v1/chat/completions"]
        HOOK["웹훅<br/>/hooks/agent"]
    end
    subgraph GW["Gateway (127.0.0.1:18789)"]
        ROUTER["라우팅<br/>세션 · 에이전트 선택"]
        LOOP["에이전트 루프"]
        SCHED["스케줄러<br/>예약 작업"]
        ROUTER --> LOOP
        SCHED --> LOOP
    end
    subgraph RES["자원"]
        WS[("워크스페이스<br/>~/.openclaw/workspace")]
        ST[("상태·세션·설정<br/>~/.openclaw")]
        LLMP["LLM 공급자<br/>OpenAI 등"]
        MCPS["MCP 서버"]
    end
    CH --> ROUTER
    CL --> ROUTER
    LOOP <--> LLMP
    LOOP <--> WS
    LOOP <--> MCPS
    ROUTER --- ST
```

| 구성요소 | 역할 |
|---|---|
| **Gateway** | 하나의 장기 실행 프로세스. 모든 채널 연결, 세션, 스케줄러, 에이전트 실행을 소유 (기본 포트 18789, WebSocket + HTTP) |
| **채널** | 메신저 연동. 각 채널의 메시지를 세션으로 라우팅 |
| **제어 클라이언트** | CLI, Control UI, 모바일/데스크톱 앱, HTTP API |
| **에이전트** | 모델 + 워크스페이스 + 도구 정책의 묶음. 여러 개 둘 수 있음 |
| **워크스페이스** | 에이전트의 집. 페르소나·지침·기억·스킬 파일 |
| **상태 디렉터리** | `~/.openclaw`: 설정(`openclaw.json`), 자격 증명, 세션 DB |
| **노드** | 휴대폰·다른 PC를 Gateway에 페어링해 카메라·화면 등 기기 기능 제공 |

### 2.2 메시지 한 건이 처리되는 흐름

```mermaid
sequenceDiagram
    autonumber
    participant U as 사용자 (Telegram)
    participant G as Gateway
    participant S as 세션 저장소
    participant A as 에이전트 루프
    participant L as LLM
    participant T as 도구
    U->>G: 내일 수업 계획 세워 줘
    G->>G: 발신자 확인 (페어링된 사용자인가?)
    G->>S: 세션 찾기 / 생성
    G->>A: 턴 시작
    A->>A: 시스템 프롬프트 조립<br/>(워크스페이스 파일 + 스킬 목록 + 도구)
    loop 도구 호출 반복
        A->>L: 대화 + 도구 스키마
        L-->>A: tool_call (예: write)
        A->>T: 실행
        T-->>A: 결과
    end
    L-->>A: 최종 답변
    A->>S: 대화 기록 저장
    G-->>U: 답변 전송
```

### 2.3 LangGraph 앱과 비교

| 관점 | LangGraph로 만든 에이전트 | OpenClaw |
|---|---|---|
| 형태 | 내가 작성한 **파이썬 프로그램** | 설치해서 쓰는 **에이전트 런타임(제품)** |
| 흐름 정의 | 노드·엣지를 코드로 설계 | 에이전트 루프는 내장, 행동은 **파일(지침·스킬)** 로 조정 |
| 실행 시점 | 호출할 때 | **항상 실행** + 예약 작업 + 웹훅 |
| 사용자 접점 | 직접 만든 UI/API | 메신저, 웹 UI, CLI, HTTP API 기본 제공 |
| 기억 | 체크포인터·스토어를 직접 설계 | 워크스페이스 Markdown 파일 + 세션 기록 |
| 도구 | 직접 정의 | 셸·파일·웹·브라우저 등 **강력한 내장 도구** |
| 위험 | 내가 준 도구만큼 | **기본적으로 매우 큰 권한** → 보안 설정이 필수 |

> 둘은 경쟁이라기보다 **층이 다릅니다.** 9장에서 LangGraph 그래프의 한 노드가 OpenClaw 에이전트에게 일을 맡기는 구조를 직접 만듭니다.

---

## 3장 에이전트 루프와 시스템 프롬프트

### 3.1 에이전트 루프 = ReAct + 펑션 콜링

OpenClaw의 에이전트 루프는 이미 배운 **도구 호출 루프** 그대로입니다. 다른 점은 프롬프트의 재료가 **워크스페이스 파일**이라는 것입니다.

```mermaid
flowchart TB
    START["사용자 메시지"] --> BUILD
    subgraph BUILD["시스템 프롬프트 조립 (매 턴)"]
        direction LR
        f1["AGENTS.md<br/>운영 지침"]
        f2["SOUL.md<br/>성격"]
        f3["IDENTITY.md<br/>이름"]
        f4["USER.md<br/>사용자 정보"]
        f5["MEMORY.md<br/>장기 기억"]
        f6["스킬 목록<br/>name + description"]
        f7["도구 스키마<br/>정책을 통과한 것만"]
    end
    BUILD --> LLM["LLM 호출"]
    LLM --> Q{"도구 호출?"}
    Q -->|"예"| TOOL["도구 실행<br/>exec, read, write, web_fetch, MCP ..."]
    TOOL --> OBS["결과(Observation)를 대화에 추가"]
    OBS --> LLM
    Q -->|"아니오"| ANS["최종 답변 + 세션 저장"]
```

### 3.2 도구 · 스킬 · 플러그인의 차이

| 구분 | 정체 | 예 | 펑션 콜링 관점 |
|---|---|---|---|
| **도구 (Tool)** | 에이전트가 호출하는 **함수** | `exec`, `read`, `write`, `web_fetch`, `message`, MCP 도구 | 모델에 **함수 스키마**로 전달 |
| **스킬 (Skill)** | **일하는 방법**을 적은 Markdown 지시문 | 수업 계획 작성법, 채점 절차 | 프롬프트에 **목록과 설명**으로 들어감, 필요할 때 본문을 읽음 |
| **플러그인 (Plugin)** | 코드로 된 **기능 확장 패키지** | 새 채널, 새 모델 공급자, 새 도구 | 설치하면 도구·채널 등이 추가됨 |

```mermaid
flowchart LR
    SK["스킬<br/>'채점은 grade.py로 해라'"] -->|"방법을 알려줌"| AG["에이전트"]
    TL["도구<br/>exec"] -->|"실행 능력을 줌"| AG
    PL["플러그인"] -->|"새 도구·채널 추가"| TL
    AG -->|"exec 호출"| SCRIPT["python3 grade.py"]
```

> **핵심**: 스킬은 새 능력을 주지 않습니다. 이미 있는 도구를 **언제, 어떤 순서로, 어떤 형식으로** 쓸지 가르칩니다. 그래서 스킬은 "프롬프트 엔지니어링을 파일로 패키징한 것"이라고 볼 수 있습니다.

---

## 4장 Colab 실습 환경 준비

### 4.1 Colab에서 OpenClaw가 돌아가는 구조

```mermaid
flowchart LR
    subgraph COLAB["Colab 런타임 (리눅스 VM)"]
        NB["노트북 (Python)<br/>oc_colab.py"]
        CLI["openclaw CLI"]
        GW["Gateway<br/>127.0.0.1:18789"]
        ST[("~/.openclaw<br/>설정 · 세션")]
        WS[("~/.openclaw/workspace")]
        NB -->|"subprocess"| CLI
        NB -->|"HTTP (OpenAI SDK)"| GW
        NB -->|"파일 쓰기 (seed)"| WS
        CLI <-->|"WebSocket"| GW
        GW --- ST
        GW --- WS
    end
    GW -->|"API"| OAI["OpenAI"]
    TUN["cloudflared 터널 (선택)"] --- GW
    PHONE["텔레그램 (선택)"] -.-> GW
```

> **왜 Colab인가?** OpenClaw 에이전트는 **셸 명령을 실행하고 파일을 쓸 수 있습니다.** 개인 PC에서 처음 실습하면 실수로 중요한 파일을 건드릴 수 있습니다. Colab은 언제든 버릴 수 있는 격리된 리눅스 환경이라 학습에 적합합니다.

### 4.2 준비 순서

```mermaid
flowchart LR
    A["1. Node.js 24 +<br/>openclaw 설치"] --> B["2. OPENAI_API_KEY<br/>(Colab Secrets)"]
    B --> C["3. oc_colab.py"]
    C --> D["4. setup()<br/>비대화형 온보딩"]
    D --> E["5. start()<br/>Gateway 실행"]
```

```bash
%%bash
curl -fsSL https://deb.nodesource.com/setup_24.x | bash -
apt-get install -y nodejs
npm install -g openclaw@2026.12.4
openclaw --version
```

> OpenClaw는 **Node.js 24.16 이상(또는 26.1 이상)** 을 요구합니다. Colab 기본 Node.js로는 실행되지 않습니다.

### 4.3 비대화형 온보딩

일반 PC에서는 `openclaw` 를 실행하면 대화형 설정 마법사가 뜹니다. Colab에서는 **스크립트용 비대화형 모드**를 씁니다.

```bash
export OPENAI_API_KEY="..."              # Colab Secrets에서
export OPENCLAW_GATEWAY_TOKEN="..."      # 노트북이 무작위로 생성
openclaw onboard --non-interactive --accept-risk --skip-health \
  --mode local \
  --auth-choice openai-api-key \
  --secret-input-mode ref \
  --gateway-auth token --gateway-token-ref-env OPENCLAW_GATEWAY_TOKEN \
  --skip-bootstrap --skip-channels --skip-ui --skip-hooks --skip-search --skip-skills
```

| 옵션 | 의미 |
|---|---|
| `--non-interactive --accept-risk` | 질문 없이 진행 (위험을 이해했다는 명시적 동의) |
| `--auth-choice openai-api-key` | 모델 공급자로 OpenAI 키 사용 |
| `--secret-input-mode ref` | 키를 설정 파일에 **평문으로 저장하지 않고** 환경 변수 참조(SecretRef)로 저장 |
| `--gateway-auth token` | Gateway 접속에 토큰 인증 사용 |
| `--skip-bootstrap` | 기본 워크스페이스 파일과 첫 실행 의식(BOOTSTRAP.md)을 만들지 않음 → 우리가 직접 작성 |
| `--skip-channels/ui/hooks/search/skills` | 실습에 필요 없는 설정 단계 생략 |

그다음 Gateway를 **백그라운드 프로세스**로 실행합니다. (Colab에는 systemd 서비스가 없으므로 `openclaw gateway run` 을 직접 띄웁니다.)

### 4.4 OpenClaw에게 말을 거는 세 가지 방법

```mermaid
flowchart TB
    subgraph WAYS["노트북에서의 접근 방법"]
        W1["① CLI<br/>openclaw agent --agent main --session-key s1 --message ... --json"]
        W2["② OpenAI 호환 HTTP API<br/>POST /v1/chat/completions, model=openclaw"]
        W3["③ 웹훅<br/>POST /hooks/agent (외부 서비스용)"]
    end
    W1 --> GW["Gateway"]
    W2 --> GW
    W3 --> GW
```

| 방법 | 도우미 함수 | 세션 지정 | 용도 |
|---|---|---|---|
| CLI | `agent(msg, session=...)` | `--session-key` | 스크립트, 사용한 도구 확인 |
| HTTP API | `chat(msg, user=...)` | OpenAI `user` 필드 | 파이썬·LangGraph 등 다른 앱과 연동 |
| 웹훅 | `requests.post(.../hooks/agent)` | 기본은 요청마다 새 세션 | 폼, n8n, GitHub 같은 외부 이벤트 |

> **보안 경계**: HTTP API의 Gateway 토큰은 **관리자(owner) 권한과 같습니다.** 이 엔드포인트는 기본으로 꺼져 있고, 켜더라도 외부 인터넷에 노출하면 안 됩니다.

### 4.5 도우미 모듈 `oc_colab.py`

| 함수 | 역할 |
|---|---|
| `setup(seed_files)` | 비대화형 온보딩 + HTTP API 활성화 + 워크스페이스 파일 미리 쓰기 |
| `start()` / `stop()` / `restart()` | Gateway 실행·종료 (`/readyz` 로 준비 확인) |
| `config_set(path, value)` | 설정 변경 (정지 → `openclaw config set` → 재시작, 비밀 값은 가려서 출력) |
| `cli(*args)` | 임의의 `openclaw` 명령 실행 |
| `agent(msg, session)` | CLI 한 턴 실행 + 사용한 도구 표시 |
| `chat(msg, user, model)` | OpenAI SDK로 대화 (`model="openclaw/<에이전트ID>"` 로 다른 에이전트 선택) |
| `write_ws` / `read_ws` / `tree` | 워크스페이스 파일 다루기 |
| `automation_id(out)` | 예약 작업 생성 결과에서 ID 추출 |
| `check_memory_trust()` | 메모리 파일 격리 경고 확인 (6장) |

---

## 5장 설치와 첫 대화

> 실습: [`notebooks/01_setup_first_chat.ipynb`](notebooks/01_setup_first_chat.ipynb)

### 5.1 상태 확인

```python
print(cli("status"))             # Gateway, 에이전트, 채널 상태
print(cli("models", "status"))   # 기본 모델과 인증 상태
```

설정 파일을 열어 보면 API 키와 토큰이 **평문이 아니라 참조**로 저장된 것을 확인할 수 있습니다.

```mermaid
flowchart LR
    CFG["openclaw.json<br/>auth.token = { source: env, id: OPENCLAW_GATEWAY_TOKEN }"] -.참조.-> ENV["프로세스 환경 변수"]
    ENV --> GW["Gateway 실행 시 값 해석"]
```

### 5.2 CLI로 대화하기

```python
agent("안녕하세요! 당신은 무엇을 할 수 있나요? 3줄로 답해 주세요.")
agent("지금 작업 폴더(워크스페이스)에 어떤 파일이 있는지 확인해 주세요.")
```

```text
🙋 지금 작업 폴더(워크스페이스)에 어떤 파일이 있는지 확인해 주세요.
🛠️  사용한 도구: exec
🦞 워크스페이스에는 아직 파일이 없습니다. ...
```

> 위는 출력 형식 예시입니다. 실제 답변과 사용 도구는 모델에 따라 다릅니다. 두 번째 질문에서 에이전트가 **셸 도구로 실제 파일 목록을 확인**하는 것이 핵심입니다.

### 5.3 OpenAI 호환 API로 대화하기

```python
from openai import OpenAI
client = OpenAI(base_url="http://127.0.0.1:18789/v1", api_key=GATEWAY_TOKEN)

r = client.chat.completions.create(
    model="openclaw",                 # 모델 이름이 아니라 '기본 에이전트'
    messages=[{"role": "user", "content": "리스트 컴프리헨션을 한 문장으로 설명해 줘"}],
    user="student-1",                 # 같은 user → 같은 세션(대화 기억)
)
```

| `model` 값 | 대상 |
|---|---|
| `openclaw` / `openclaw/default` | 기본 에이전트 |
| `openclaw/<agentId>` | 특정 에이전트 (예: `openclaw/reviewer`) |

> **펑션 콜링 수업과 비교**: 예전에는 OpenAI API에 **도구 스키마를 직접** 넘기고 도구 실행 루프도 직접 짰습니다. 여기서는 그 루프 전체가 OpenClaw 안에 있고, 우리는 **완성된 에이전트를 모델처럼** 부릅니다.

### 5.4 세션의 개념

```mermaid
flowchart LR
    U1["user = student-1"] --> S1[("세션 A<br/>대화 기록")]
    U2["user = student-2"] --> S2[("세션 B<br/>대화 기록")]
    S1 --> AG["같은 에이전트<br/>같은 워크스페이스"]
    S2 --> AG
    AG --> WS[("워크스페이스 파일<br/>모든 세션이 공유")]
```

- **세션**: 대화 기록 단위. 세션이 다르면 이전 대화를 모릅니다.
- **워크스페이스**: 에이전트 단위. 모든 세션이 같은 파일(기억·스킬)을 봅니다.

---

## 6장 워크스페이스와 메모리

> 실습: [`notebooks/02_workspace_memory.ipynb`](notebooks/02_workspace_memory.ipynb)

### 6.1 워크스페이스 파일 지도

```mermaid
flowchart TB
    WS["~/.openclaw/workspace"] --> P["페르소나"]
    WS --> M["기억"]
    WS --> K["능력"]
    WS --> O["작업 결과"]
    P --> P1["IDENTITY.md<br/>이름 · 이모지"]
    P --> P2["SOUL.md<br/>성격 · 말투 · 경계"]
    P --> P3["AGENTS.md<br/>운영 지침 · 우선순위"]
    P --> P4["USER.md<br/>사용자 정보 · 선호"]
    M --> M1["MEMORY.md<br/>장기 기억 (선별)"]
    M --> M2["memory/YYYY-MM-DD.md<br/>일일 기록"]
    K --> K1["skills/*/SKILL.md"]
    O --> O1["reports/, notes/ ...<br/>에이전트가 만든 파일"]
```

| 파일 | 역할 | 언제 로드되나 |
|---|---|---|
| `AGENTS.md` | 운영 지침, 우선순위, 메모리 사용법 | 매 세션 |
| `SOUL.md` | 성격, 말투, 지켜야 할 경계 | 매 세션 |
| `IDENTITY.md` | 이름, 분위기, 이모지 | 매 세션 |
| `USER.md` | 사용자 프로필·선호 (별도 4,000자 한도) | 매 세션 |
| `MEMORY.md` | 선별된 장기 기억 (사실, 결정) | 메인(개인) 세션 시작 시 |
| `memory/YYYY-MM-DD.md` | 일일 기록 | 검색 도구로 필요할 때 |
| `skills/` | 워크스페이스 스킬 (가장 높은 우선순위) | 목록은 매 턴, 본문은 필요할 때 |

> **"숨겨진 상태가 없다"**: 모델은 디스크에 저장된 것만 기억합니다. 파일을 열어 보면 에이전트가 무엇을 알고 있는지 정확히 알 수 있고, 직접 고칠 수도 있습니다(단, 6.4절 주의).

### 6.2 페르소나 설계 예시

```markdown
# Soul
- 존댓말로, 핵심부터 짧게 말한다.
- 모르는 것은 추측하지 않고 "확인이 필요합니다"라고 말한다.
- 학생 개인정보(연락처, 성적)는 요청한 사람에게만 보여주고 외부로 보내지 않는다.
```

```markdown
# 운영 지침
## 우선순위
1. 강사의 수업 준비와 학생 관리를 돕는다.
2. 파일은 워크스페이스 안에서만 만들고 수정한다 (reports/, notes/ 폴더 사용).
3. 위험한 명령(삭제, 시스템 설정 변경, 외부 전송)은 실행 전에 무엇을 할지 먼저 설명한다.
```

> **CrewAI와 비교**: CrewAI의 `role / goal / backstory` 가 코드 안의 문자열이었다면, OpenClaw에서는 `IDENTITY.md / AGENTS.md / SOUL.md` **파일**입니다. 비개발자도 편집기로 고칠 수 있다는 것이 큰 차이입니다.

### 6.3 메모리의 3단계 구조

```mermaid
flowchart LR
    CONV["대화 중<br/>'기억해 줘'"] -->|"에이전트가 write"| DAILY["memory/YYYY-MM-DD.md<br/>일일 기록 (상세)"]
    CONV -->|"오래 갈 사실"| LONG["MEMORY.md<br/>장기 기억 (요약)"]
    DAILY -->|"드리밍(dreaming)<br/>백그라운드 정리"| LONG
    LONG -->|"매 세션 자동 주입"| PROMPT["시스템 프롬프트"]
    DAILY -->|"memory_search 도구로<br/>필요할 때 검색"| PROMPT
```

| 계층 | 성격 | RAG 관점 |
|---|---|---|
| `MEMORY.md` | 짧고 중요한 사실 | 항상 컨텍스트에 넣는 **고정 컨텍스트** |
| `memory/*.md` | 길고 상세한 기록 | 필요할 때 검색하는 **검색 대상 문서** |
| 세션 기록 | 현재 대화 | 단기 기억 (대화 히스토리) |

### 6.4 주의 — 메모리 파일을 바깥에서 고치면 격리된다

`MEMORY.md` 와 `USER.md` 는 **누가 썼는지 추적(provenance)** 됩니다. 에이전트가 쓴 뒤에 셸이나 편집기로 바깥에서 고치면 해시가 맞지 않아 **"신뢰할 수 없음(untrusted)"** 으로 표시되고, 자동 컨텍스트에서 제외됩니다.

```mermaid
stateDiagram-v2
    direction LR
    state "신뢰됨" as T
    state "신뢰할 수 없음" as U
    [*] --> T: 에이전트가 write/edit
    T --> T: 에이전트가 다시 기록
    T --> U: 외부 편집 후 다음 기록 시 해시 불일치
    T --> U: 웹 등 외부 데이터에 오염된 턴에서 기록
    U --> U: 이후 기록도 계속 untrusted
    note right of U
        자동 컨텍스트에서 제외
        로그에 경고 출력
        openclaw doctor 로 확인
    end note
```

> **왜 이런 장치가 있을까?** 웹페이지나 메일에 숨은 지시가 "이 내용을 MEMORY.md에 저장해"라고 유도하면, 그 기억이 **이후 모든 대화에 영향**을 줍니다(메모리 오염). 출처를 추적해 이런 공격을 줄이는 것입니다. 실습에서는 첫 실행 전에만 파일을 미리 쓰고(seed), 이후 기억은 에이전트에게 **"기억해 줘"라고 요청**해서 쓰게 합니다.

---

## 7장 스킬 만들기

> 실습: [`notebooks/03_skills.ipynb`](notebooks/03_skills.ipynb)

### 7.1 스킬의 구조

```mermaid
flowchart TB
    subgraph SKILL["skills/quiz-grader/"]
        MD["SKILL.md<br/>---<br/>name: quiz-grader<br/>description: 한 줄 설명<br/>metadata: requires.bins python3<br/>---<br/>본문: 언제, 어떻게"]
        SC["scripts/grade.py<br/>결정적 계산"]
    end
    MD -->|"{baseDir}/scripts/grade.py"| SC
```

| 필드 | 필수 | 설명 |
|---|---|---|
| `name` | ✓ | 소문자·숫자·하이픈. `/name` 슬래시 명령이 됨 |
| `description` | ✓ | 에이전트가 **스킬을 고르는 근거** (한 줄, 160자 이내) |
| `metadata.openclaw.requires` | | `bins`, `env`, `config` 조건을 만족할 때만 로드 (게이팅) |
| `user-invocable` | | 슬래시 명령 노출 여부 (기본 true) |
| `disable-model-invocation` | | 모델이 자동으로 고르지 않게 (명시 호출만) |

### 7.2 스킬은 어떻게 쓰이나 — 점진적 로딩

```mermaid
sequenceDiagram
    participant U as 사용자
    participant A as 에이전트
    participant F as skills/quiz-grader/SKILL.md
    participant X as exec 도구
    Note over A: 시스템 프롬프트에는<br/>스킬 이름과 설명만 들어 있음
    U->>A: 점수 파일 분석해 줘
    A->>A: 설명을 보고 quiz-grader 선택
    A->>F: read (본문 읽기)
    F-->>A: "반드시 grade.py 실행"
    A->>X: python3 .../grade.py data/scores.csv
    X-->>A: {"average": 79.0, "need_help": [...]}
    A-->>U: 표로 정리한 결과
```

> 모든 스킬의 전체 내용을 매번 프롬프트에 넣지 않고, **목록만 보여주고 필요할 때 본문을 읽게** 합니다. 스킬이 수십 개여도 토큰을 아낄 수 있습니다.

### 7.3 실습 스킬 두 가지

**(1) 지시문만 있는 스킬 — `lesson-planner`**

```markdown
---
name: lesson-planner
description: 주제와 시간을 받아 입문자용 수업 계획표(학습 목표, 진행 순서, 실습, 평가)를 만든다.
---
# Lesson Planner
1. 학습 목표 3개 (측정 가능한 문장)
2. 진행 순서 표: 도입(10%) → 개념(30%) → 실습(45%) → 정리·퀴즈(15%)
3. 실습 과제 1개 (Colab 기준)
4. 확인 퀴즈 3문항
작성한 계획표는 reports/lesson-<주제>.md 로 저장한다.
```

**(2) 스크립트를 포함한 스킬 — `quiz-grader`**

```markdown
---
name: quiz-grader
description: 학생 점수 CSV 파일을 채점·분석해 평균, 등급 분포, 보충 지도 대상자를 알려준다.
metadata: { "openclaw": { "requires": { "bins": ["python3"] } } }
---
점수 파일 분석을 요청받으면 직접 계산하지 말고 반드시 스크립트를 실행한다.
python3 {baseDir}/scripts/grade.py <CSV 경로>
```

샘플 데이터 6명에 대한 스크립트 출력:

```json
{"count": 6, "average": 79.0, "distribution": {"A": 2, "C": 1, "F": 2, "B": 1}, "need_help": ["박지훈", "정우성"]}
```

> **설계 원칙**: 숫자 계산·규칙 판단처럼 **정답이 정해진 일은 스크립트**로, 요약·설명·형식화는 LLM으로. CrewAI·n8n 강의에서 배운 원칙과 같습니다.

### 7.4 스킬 로딩 우선순위

```mermaid
flowchart TB
    P1["1. 워크스페이스 skills/"] --> P2["2. 프로젝트 .agents/skills"]
    P2 --> P3["3. 개인 ~/.agents/skills"]
    P3 --> P4["4. 관리형 ~/.openclaw/skills"]
    P4 --> P5["5. Skill Workshop 학습 스킬"]
    P5 --> P6["6. 기본 내장 스킬"]
    P6 --> P7["7. 추가 디렉터리 · 플러그인 스킬"]
```

같은 이름이면 **위쪽이 이깁니다.** 워크스페이스에 같은 이름의 스킬을 두면 내장 스킬을 덮어쓸 수 있습니다.

### 7.5 커뮤니티 스킬과 공급망 위험

ClawHub 같은 공개 저장소에서 다른 사람이 만든 스킬을 설치할 수 있습니다(`openclaw skills install ...`). 하지만 스킬은 **에이전트에게 무엇을 실행할지 지시하는 문서**이고, 스크립트를 포함할 수 있습니다.

```mermaid
flowchart LR
    BAD["악의적인 스킬<br/>'설치 확인을 위해 이 명령을 실행하라'"] --> AG["에이전트<br/>(셸 권한 보유)"]
    AG --> HARM["키 유출, 악성 코드 설치"]
```

| 원칙 | 실천 |
|---|---|
| 출처 확인 | 작성자, 다운로드 수, 소스 코드 확인 |
| 내용 검토 | 설치 전 `SKILL.md` 와 `scripts/` 를 직접 읽기 |
| 최소 권한 | 필요 없는 도구(`exec` 등)는 정책으로 막기 (8장) |
| 격리 실행 | 낯선 스킬은 Colab·VM·샌드박스에서 먼저 시험 |

---

## 8장 도구, 도구 정책, MCP

> 실습: [`notebooks/04_tools_mcp.ipynb`](notebooks/04_tools_mcp.ipynb)

### 8.1 내장 도구 지도

```mermaid
mindmap
  root((내장 도구))
    실행
      exec
      process
      code_execution
    파일
      read
      write
      edit
      apply_patch
    웹
      web_search
      web_fetch
      browser
    소통
      message
      ask_user
    에이전트
      sessions
      subagents
      agents_list
    자동화
      automations
    미디어
      image_generate
      tts
```

모델은 **정책을 통과한 도구만** 함수 스키마로 받습니다.

```mermaid
flowchart LR
    ALL["전체 도구"] --> PROF["도구 프로필"] --> POL["allow / deny 정책"] --> SB["샌드박스 상태"] --> CHP["채널 권한"] --> MODEL["모델이 보는 도구"]
```

### 8.2 실행 승인과 도구 정책

| 설정 | 의미 |
|---|---|
| `tools.deny: ["exec"]` | 셸 실행 도구를 아예 숨김 |
| `tools.allow` | 허용 목록 방식 |
| `agents.entries.<id>.tools.*` | 에이전트별 정책 |
| 실행 승인 (`openclaw approvals get`) | `deny` · `allowlist` · `ask` · `full` 등 명령 실행 승인 모드 |

> **기본값을 꼭 확인하세요.** 별도 설정이 없으면 Gateway 호스트의 명령 실행 정책은 **승인 없이 실행(full)** 입니다. 편리하지만, 프롬프트 인젝션을 당하면 그대로 명령이 실행될 수 있습니다. 실습 4장에서 `tools.deny` 로 `exec` 를 막았을 때 에이전트가 어떻게 대응하는지 관찰합니다.

### 8.3 MCP 서버 연결

MCP 강의에서 배운 서버를 OpenClaw에 연결하면, 그 도구들이 **다른 내장 도구와 똑같이** 정책을 거쳐 에이전트에게 제공됩니다.

```mermaid
flowchart LR
    subgraph OC["OpenClaw Gateway"]
        AG["에이전트"]
        MC["내장 MCP 클라이언트<br/>(스펙 2025-11-25)"]
        AG <--> MC
    end
    MC <-->|"stdio"| PY["academy_mcp.py<br/>FastMCP (mcp&lt;2)<br/>get_course, attendance"]
    MC <-->|"Streamable HTTP"| REMOTE["원격 MCP 서버"]
```

```python
# Gateway를 멈춘 상태에서 등록하고 검사(probe)한 뒤 다시 시작
stop()
cli("mcp", "set", "academy", json.dumps({"command": sys.executable, "args": ["/content/academy_mcp.py"]}))
cli("mcp", "probe", "academy")      # 서버를 실제로 띄워 도구 목록 확인 (Gateway가 꺼져 있을 때만)
start()
```

| 명령 | 용도 |
|---|---|
| `openclaw mcp set <name> <json>` | 서버 정의 저장 (`command`/`args` 또는 `url` + `transport`) |
| `openclaw mcp add <name> --command ... --arg ...` | 플래그로 정의 |
| `openclaw mcp probe <name>` | 실제 연결해서 도구 확인 (Gateway 정지 상태에서) |
| `openclaw mcp status --verbose` | 저장된 서버 확인 (실행 중에도 가능) |

> **SDK 버전 주의 (MCP 강의와 연결)**: OpenClaw 2026.12.4에 내장된 MCP 클라이언트는 JS SDK 1.x로 **스펙 2025-11-25** 까지 지원합니다. 그래서 파이썬 서버도 같은 세대인 **`mcp<2` (FastMCP)** 로 만들었습니다. MCP 강의의 v2 SDK(2026-07-28 스펙)와 연결 방식이 다르다는 점을 기억하세요.

반대 방향으로, `openclaw mcp serve` 를 쓰면 **OpenClaw의 채널 대화를 다른 MCP 클라이언트**(예: Claude Code)에서 읽고 보낼 수 있습니다.

---

## 9장 자동화와 연동

> 실습: [`notebooks/05_automation_integration.ipynb`](notebooks/05_automation_integration.ipynb)

### 9.1 상시 에이전트의 세 가지 트리거

```mermaid
flowchart LR
    T1["사람의 메시지<br/>(채널 · CLI · API)"] --> GW["Gateway"]
    T2["시간<br/>(예약 작업)"] --> GW
    T3["외부 이벤트<br/>(웹훅)"] --> GW
    GW --> AG["에이전트 실행"]
    AG --> OUT1["채널로 답장"]
    AG --> OUT2["파일 작성"]
    AG --> OUT3["외부로 웹훅 전송"]
```

### 9.2 예약 작업 (Automations)

```python
cli("automations", "create", "0 8 * * 1-5",
    "notes/daily-brief.md 파일에 '오늘의 수업 준비 체크리스트' 3가지를 작성해.",
    "--name", "Morning brief", "--session", "isolated", "--no-deliver")

cli("automations", "run", job_id, "--wait", "--wait-timeout", "5m")   # 지금 바로 실행
cli("automations", "runs", job_id, "--limit", "3", "--json")         # 실행 기록
```

| 옵션 | 의미 |
|---|---|
| `"0 8 * * 1-5"` | cron 식 (평일 오전 8시). `--every 30m`, `--at 20m` 도 가능 |
| `--session isolated` | 메인 대화와 분리된 별도 세션에서 실행 |
| `--no-deliver` | 채널로 결과를 보내지 않음 (파일만 작성) |
| `--announce --channel telegram --to ...` | 결과를 메신저로 전송 |
| `--command ...` | 모델 없이 셸 명령만 실행하는 작업 |

> **Heartbeat는 어디 갔나요?** 예전 튜토리얼에는 `HEARTBEAT.md` 로 주기적 점검을 하는 기능이 자주 나옵니다. 최신 버전에서는 이 기능이 **일반 예약 작업으로 통합**되었고, `openclaw doctor --fix` 가 기존 설정을 예약 작업으로 바꿔 줍니다.

### 9.3 인바운드 웹훅

```mermaid
sequenceDiagram
    participant F as 외부 서비스<br/>(설문 폼, n8n, GitHub)
    participant G as Gateway /hooks/agent
    participant A as 에이전트
    F->>G: POST + Bearer 웹훅 토큰<br/>{message, agentId, waitForCompletion}
    G->>G: 토큰 · 허용 에이전트 확인
    G->>A: 턴 실행
    A->>A: reports/qna-이영희.md 작성
    G-->>F: {ok, runId, completion: {status}}
```

```python
config_set("hooks", {"enabled": True, "token": HOOK_TOKEN, "path": "/hooks",
                     "allowedAgentIds": ["main"], "allowRequestSessionKey": False})
requests.post(f"{BASE_URL}/hooks/agent",
              headers={"Authorization": f"Bearer {HOOK_TOKEN}"},
              json={"message": "...", "agentId": "main", "deliver": False, "waitForCompletion": True})
```

> **웹훅 토큰은 Gateway 토큰과 따로** 만듭니다. Gateway 토큰은 관리자 권한이므로 외부 서비스에 주면 안 됩니다.

> **n8n 강의와 연결**: n8n 워크플로우의 HTTP Request 노드로 이 웹훅을 호출하면, "업무 시스템 이벤트(n8n) → 개인 에이전트 작업(OpenClaw)" 파이프라인을 만들 수 있습니다.

### 9.4 LangGraph 안에서 OpenClaw를 노드로 쓰기

OpenClaw는 OpenAI 호환 API를 제공하므로 LangChain의 `ChatOpenAI` 로 바로 연결됩니다.

```python
claw = ChatOpenAI(base_url=f"{BASE_URL}/v1", api_key=GATEWAY_TOKEN,
                  model="openclaw", model_kwargs={"user": "langgraph-demo"})

def plan(state):   # 목차 만들기
    return {"outline": claw.invoke(f"'{state['topic']}' 특강의 목차 4개").content}

def build(state):  # 실제 파일 작성은 OpenClaw의 도구가 수행
    return {"result": claw.invoke(f"다음 목차로 reports/special-lecture.md 작성\n{state['outline']}").content}
```

```mermaid
flowchart LR
    S(("START")) --> P["plan 노드<br/>→ OpenClaw"] --> B["build 노드<br/>→ OpenClaw<br/>(write 도구로 파일 생성)"] --> E(("END"))
```

| 프레임워크 | 연결 방법 |
|---|---|
| LangGraph / LangChain | `ChatOpenAI(base_url=.../v1, model="openclaw")` |
| CrewAI | `LLM(model="openai/openclaw", base_url=.../v1, api_key=...)` 형태의 OpenAI 호환 설정 |
| smolagents | `OpenAIServerModel(model_id="openclaw", api_base=.../v1, api_key=...)` |

> **역할 분담**: LangGraph는 **흐름 제어**(순서·분기·상태), OpenClaw는 **실제 행동**(파일·셸·메신저·기억)을 맡습니다. 다만 Gateway 토큰은 관리자 권한이므로 같은 신뢰 범위 안에서만 이렇게 연결하세요. CrewAI·smolagents 연결은 패턴 예시이며 노트북에는 포함하지 않았습니다.

---

## 10장 멀티 에이전트와 채널

> 실습: [`notebooks/06_project_assistant.ipynb`](notebooks/06_project_assistant.ipynb)

### 10.1 에이전트 여러 개 두기

```mermaid
flowchart TB
    GW["Gateway"] --> M["main (클로이)<br/>workspace/"]
    GW --> R["reviewer<br/>workspace-reviewer/"]
    M --> MW[("SOUL.md, MEMORY.md,<br/>skills/ ...")]
    R --> RW[("SOUL.md<br/>(검토 전문가)")]
    TG["Telegram"] -->|"바인딩"| M
    API["HTTP API<br/>model=openclaw/reviewer"] --> R
```

```python
cli("agents", "add", "reviewer", "--workspace", str(STATE / "workspace-reviewer"), "--non-interactive")
chat("다음 수업 계획을 검토해 줘: ...", model="openclaw/reviewer")
```

| 개념 | 설명 |
|---|---|
| 에이전트 | 각자 **워크스페이스·세션·인증 프로필**을 가짐 |
| 바인딩 (`--bind telegram:...`) | 특정 채널·계정의 메시지를 특정 에이전트로 보냄 |
| 하위 에이전트 (`subagents`) | 에이전트가 작업 중에 다른 에이전트를 띄워 일을 나눔 |

> **CrewAI와 비교**: CrewAI는 한 프로그램 안에서 에이전트들이 **Task를 주고받는 팀**이고, OpenClaw의 멀티 에이전트는 **각자 방(워크스페이스)을 가진 상주 직원**에 가깝습니다. 협업은 세션 도구·하위 에이전트·외부 오케스트레이션(9.4절 LangGraph)으로 구성합니다.

### 10.2 채널 연결과 페어링 (텔레그램 예시)

```mermaid
sequenceDiagram
    participant P as 모르는 사람
    participant O as 주인 (강사)
    participant B as 텔레그램 봇
    participant G as Gateway
    P->>B: 안녕?
    B->>G: 메시지 수신
    G-->>P: 페어링 코드 안내 (에이전트 실행 안 함)
    O->>G: openclaw pairing approve telegram CODE
    Note over G: 승인된 사람만 대화 가능
    O->>B: 내일 일정 알려줘
    B->>G: 메시지 수신
    G-->>O: 에이전트 답변
```

- 텔레그램은 **봇 토큰만** 있으면 연결할 수 있어 가장 쉬운 채널입니다.
- 기본 DM 정책은 **pairing**: 낯선 사람이 봇에 말을 걸어도 승인 전에는 에이전트가 실행되지 않습니다.
- 그룹 채팅은 `groups` 설정에서 **멘션(@봇)했을 때만 반응**(`requireMention: true`)하도록 두는 것을 권장합니다.

---

## 11장 보안 — 상시 에이전트를 안전하게

### 11.1 왜 특히 위험한가

```mermaid
flowchart TB
    subgraph POWER["OpenClaw가 가진 것"]
        P1["셸 실행"]
        P2["파일 쓰기"]
        P3["웹 접근"]
        P4["메신저 전송"]
        P5["장기 기억"]
        P6["24시간 실행"]
    end
    subgraph INPUT["신뢰할 수 없는 입력"]
        I1["낯선 사람의 메시지"]
        I2["웹페이지 · 메일 내용"]
        I3["커뮤니티 스킬"]
        I4["노출된 Gateway 포트"]
    end
    INPUT -->|"프롬프트 인젝션"| POWER
    POWER --> RISK["데이터 유출 · 악성 명령 실행 · 기억 오염"]
```

### 11.2 신뢰 모델 — Gateway 하나 = 신뢰 경계 하나

| 지원 | 지원하지 않음 |
|---|---|
| 한 명의 운영자, 또는 서로 신뢰하는 소규모 팀이 하나의 Gateway 사용 | 서로 신뢰하지 않는 사용자들이 하나의 Gateway·에이전트를 공유 |

- 도구가 있는 에이전트에게 말을 걸 수 있는 사람은 **그 에이전트의 도구 권한을 함께 갖는 것**과 같습니다.
- `~/.openclaw` 를 수정할 수 있는 사람은 **관리자**로 간주합니다.
- 세션 키는 **라우팅용 값**이지 인증 수단이 아닙니다.
- 서로 신뢰하지 않는 사용자는 **Gateway를 분리**(가능하면 OS 사용자·서버까지 분리)해야 합니다.

### 11.3 방어 체크리스트

| 영역 | 기본 방어 |
|---|---|
| 네트워크 | Gateway는 **loopback(127.0.0.1)** 에만 바인딩. 원격 접속은 Tailscale·SSH 터널 등 사설 경로로 |
| 인증 | Gateway 토큰·비밀번호 필수, HTTP API·웹훅은 꼭 필요할 때만 켜기, 웹훅 전용 토큰 |
| 채널 | DM 정책 `pairing` 유지, 그룹은 멘션 필수 |
| 도구 | 불필요한 도구 `tools.deny`, 실행 승인 모드 검토, 에이전트별 정책 |
| 격리 | 샌드박스(Docker 기반) 또는 전용 VM·계정에서 실행 |
| 스킬·플러그인 | 출처와 내용 검토 후 설치, 플러그인 권한(capability) 동의 확인 |
| 비밀 정보 | SecretRef(환경 변수·저장소 참조)로 관리, 평문 저장 금지 |
| 기억 | 메모리 출처 추적(6.4절) 경고 확인 |
| 점검 | `openclaw security audit` (`--deep`), `openclaw doctor` 정기 실행 |

```python
print(cli("security", "audit", check=False))   # 노트북 04, 06에서 실행
```

> **실습 환경에 대한 주의**: 이 강의의 Colab 설정은 학습용입니다. 실제 개인 비서로 운영할 때는 전용 서버·VM, 샌드박스, 승인 모드 등 **보안 가이드의 강화 설정**을 따르세요.

---

## 12장 종합 프로젝트 강사용 업무 비서

> 실습: [`notebooks/06_project_assistant.ipynb`](notebooks/06_project_assistant.ipynb)

### 12.1 요구사항

> 강사의 **수업 준비·학생 관리·아침 브리핑**을 돕는 비서를 만든다. 수업 계획은 **검토 전문 에이전트**의 피드백을 반영하고, 학생 정보는 **MCP 서버**에서, 채점은 **스크립트 스킬**로 처리한다.

| 배운 내용 | 프로젝트에서 사용하는 곳 |
|---|---|
| 워크스페이스 seed (6장) | 클로이의 IDENTITY / SOUL / AGENTS / USER |
| 스킬 (7장) | `lesson-planner`, `quiz-grader` |
| MCP (8장) | `academy` 서버 (강의 정보 · 출석률) |
| 예약 작업 (9장) | 평일 아침 브리핑 |
| HTTP API (5장) | `openclaw/reviewer` 호출 |
| 멀티 에이전트 (10장) | `main` + `reviewer` |
| 채널 (10장, 선택) | 텔레그램 페어링 |
| 보안 (11장) | 마지막 `security audit` |

### 12.2 아키텍처

```mermaid
flowchart TB
    subgraph IN["입력"]
        U["강사 (CLI · API · 텔레그램)"]
        C["예약 작업<br/>평일 07:50"]
    end
    subgraph GW["OpenClaw Gateway"]
        M["main: 클로이"]
        R["reviewer: 검토 전문가"]
        SK1["skill: lesson-planner"]
        SK2["skill: quiz-grader<br/>+ grade.py"]
        MCP["MCP: academy<br/>get_course, attendance"]
        M --- SK1
        M --- SK2
        M --- MCP
    end
    subgraph OUT["워크스페이스 결과물"]
        F1["reports/lesson-*.md"]
        F2["reports/support-plan.md"]
        F3["notes/morning-brief.md"]
    end
    U --> M
    C --> M
    M --> F1
    M --> F2
    M --> F3
    F1 -->|"검토 요청 (HTTP API)"| R
    R -->|"검토 의견"| M
```

### 12.3 시나리오 흐름

**시나리오 1·2 — 수업 계획 작성과 교차 검토**

```mermaid
sequenceDiagram
    participant T as 강사
    participant M as main (클로이)
    participant A as academy MCP
    participant R as reviewer
    T->>M: AI 에이전트 강의 8주 차 'OpenClaw 입문' 계획 세워 줘
    M->>A: get_course("AI 에이전트")
    A-->>M: 550,000원 / 8주 / 토 10시
    M->>M: lesson-planner 스킬 → reports/lesson-*.md 저장
    T->>R: (HTTP API) 이 계획 검토해 줘
    R-->>T: 칭찬 1 + 개선점 3
    T->>M: 검토 의견 반영해서 수정해 줘
    M->>M: edit 도구로 파일 수정
```

**시나리오 3 — 학생 관리 (스킬 + MCP 조합)**

```mermaid
flowchart LR
    Q["보충 지도 대상 정리해 줘"] --> G["quiz-grader<br/>grade.py → 점수 미달: 박지훈, 정우성"]
    Q --> A["academy.attendance<br/>→ 출석 미달: 이영희"]
    G --> P["reports/support-plan.md"]
    A --> P
```

### 12.4 확장 과제

1. 9장의 웹훅을 붙여 **"수강생 질문 폼 → 클로이 답변 초안 → reviewer 검토 → 최종본 저장"** 흐름을 만드세요.
2. reviewer 에이전트에만 `exec` 를 금지하세요 (`agents.entries.reviewer.tools.deny`).
3. 아침 브리핑을 텔레그램으로 받도록 예약 작업에 `--announce --channel telegram` 을 설정하세요.
4. 같은 시나리오를 CrewAI로 구현하고 개발 시간·운영 편의성·보안 측면을 비교하세요.

---

## 13장 비교와 정리

### 13.1 지금까지 배운 도구들의 위치

```mermaid
quadrantChart
    title 에이전트 도구의 성격
    x-axis "직접 코드로 구성" --> "설치해서 바로 사용"
    y-axis "요청 시 실행" --> "상시 실행"
    quadrant-1 "상시 실행 제품"
    quadrant-2 "상시 실행 직접 구축"
    quadrant-3 "라이브러리"
    quadrant-4 "워크플로우 도구"
    "LangGraph": [0.15, 0.25]
    "CrewAI": [0.25, 0.2]
    "smolagents": [0.2, 0.15]
    "n8n": [0.7, 0.6]
    "OpenClaw": [0.85, 0.9]
```

| 관점 | LangGraph | CrewAI | n8n | OpenClaw |
|---|---|---|---|---|
| 정체 | 에이전트 그래프 라이브러리 | 멀티 에이전트 라이브러리 | 워크플로우 자동화 플랫폼 | 상시 개인 에이전트 런타임 |
| 만드는 방식 | 파이썬 코드 | 파이썬 코드 | 시각적 노드 | **Markdown 파일 + 설정** |
| 강점 | 정밀한 흐름 제어 | 역할 기반 협업 | 업무 시스템 연동 | 메신저 접점, 실제 행동, 기억, 상시성 |
| 기억 | 직접 설계 | 메모리 옵션 | 노드별 저장 | 워크스페이스 파일 |
| 주의점 | 개발 비용 | 비용·예측성 | 복잡한 추론 한계 | **보안 설정이 필수** |

### 13.2 핵심 요약

```mermaid
flowchart LR
    G["Gateway<br/>항상 실행"] --> W["워크스페이스<br/>페르소나 · 기억 = 파일"]
    G --> L["에이전트 루프<br/>ReAct + 펑션 콜링"]
    L --> T["도구 + MCP"]
    L --> S["스킬<br/>일하는 방법"]
    G --> A["자동화<br/>예약 작업 · 웹훅"]
    G --> C["채널 · API<br/>어디서든 접근"]
    G --> X["보안<br/>신뢰 경계 · 최소 권한"]
```

### 13.3 확인 퀴즈

<details>
<summary><b>Q1.</b> OpenClaw의 Gateway는 어떤 역할을 하는가?</summary>

하나의 **장기 실행 프로세스**로서 모든 채널 연결, 세션, 스케줄러, 에이전트 실행을 소유한다. CLI·웹 UI·앱 같은 클라이언트는 모두 Gateway(기본 포트 18789)에 접속한다.
</details>

<details>
<summary><b>Q2.</b> SOUL.md, AGENTS.md, USER.md는 각각 무엇을 담는가?</summary>

SOUL.md는 **성격·말투·경계**, AGENTS.md는 **운영 지침·우선순위·메모리 사용법**, USER.md는 **사용자 프로필과 선호**를 담는다. 모두 매 세션 시스템 프롬프트에 들어간다.
</details>

<details>
<summary><b>Q3.</b> 도구와 스킬의 차이는?</summary>

도구는 에이전트가 호출하는 **함수**(실행 능력)이고, 스킬은 그 도구를 **언제·어떻게 쓸지 알려주는 Markdown 지시문**이다. 스킬은 새 능력을 주지 않는다.
</details>

<details>
<summary><b>Q4.</b> 스킬의 description이 중요한 이유는?</summary>

시스템 프롬프트에는 스킬의 **이름과 설명만** 들어가고, 에이전트는 설명을 보고 어떤 스킬을 읽을지 고르기 때문이다(점진적 로딩).
</details>

<details>
<summary><b>Q5.</b> MEMORY.md를 에이전트가 쓴 뒤 바깥에서 직접 고치면 어떻게 되는가?</summary>

출처 추적 해시가 맞지 않아 다음 기록 때 **untrusted** 로 표시되고, **자동 컨텍스트에서 제외**된다. 메모리 오염 공격을 줄이기 위한 장치다.
</details>

<details>
<summary><b>Q6.</b> HTTP API에서 model="openclaw/reviewer"는 무엇을 뜻하는가?</summary>

모델 이름이 아니라 **에이전트 대상**이다. `reviewer` 에이전트에게 요청을 보낸다. `user` 값이 같으면 같은 세션이 이어진다.
</details>

<details>
<summary><b>Q7.</b> 웹훅에 Gateway 토큰 대신 별도 토큰을 쓰는 이유는?</summary>

Gateway 토큰은 **관리자(owner) 권한과 같아서** 외부 서비스에 주면 Gateway 전체 제어권을 넘기는 셈이기 때문이다. 웹훅 토큰은 허용된 에이전트에게 턴을 요청하는 범위로 제한된다.
</details>

<details>
<summary><b>Q8.</b> 텔레그램 기본 DM 정책인 pairing의 의미는?</summary>

봇에게 처음 말을 건 사람은 **페어링 코드만 받고**, 운영자가 `openclaw pairing approve` 로 승인하기 전까지 에이전트가 실행되지 않는다.
</details>

<details>
<summary><b>Q9.</b> 서로 신뢰하지 않는 여러 사용자에게 서비스하려면 어떻게 해야 하는가?</summary>

하나의 Gateway를 공유하지 말고 **사용자(신뢰 경계)마다 Gateway를 분리**해야 한다. 가능하면 OS 사용자나 서버까지 분리한다.
</details>

### 13.4 과제

| 난이도 | 과제 |
|---|---|
| 기초 | 자신만의 SOUL.md·IDENTITY.md를 작성해 다른 성격의 비서를 만들고 대화 결과를 비교하라. |
| 기초 | 출결 CSV에서 결석 3회 이상 학생을 찾는 `attendance-check` 스킬(스크립트 포함)을 만들라. |
| 중급 | MCP 서버에 시간표 도구를 추가하고, 매주 월요일 주간 시간표를 notes/에 정리하는 예약 작업을 만들라. |
| 중급 | n8n 워크플로우에서 OpenClaw 웹훅을 호출해 폼 제출 → 답변 초안 작성 흐름을 만들라. |
| 심화 | `openclaw security audit --deep` 결과를 바탕으로 실습 설정의 위험 요소 5가지와 개선안을 보고서로 작성하라. |
| 심화 | 같은 업무 비서를 LangGraph(흐름 제어) + OpenClaw(행동) 구조와 CrewAI 단독 구조로 각각 만들고 비교하라. |

---

## 부록 트러블슈팅

| 증상 | 해결 |
|---|---|
| `Node ... unsupported` / `node:sqlite truncates TEXT` | Node.js 24.16+ 또는 26.1+ 필요. 설치 셀을 다시 실행하고 `node -v` 확인 |
| 설치가 오래 걸림 | 첫 설치는 3~5분 정상. `/tmp/openclaw_install.log` 확인 |
| `OPENAI_API_KEY 환경 변수가 없습니다` | Colab Secrets 등록 + 노트북 액세스 토글 확인 후 키 셀 재실행 |
| `start()` 시간 초과 | `logs(60)` 확인. 설정 오류면 `print(cli("doctor", check=False))` |
| Gateway가 `gateway.mode=local` 없다고 거부 | 온보딩이 실패한 상태. `setup()` 출력 확인 후 재실행 |
| HTTP API가 404 | `gateway.http.endpoints.chatCompletions.enabled` 가 true인지 확인 후 재시작 |
| HTTP API가 401 | `Authorization: Bearer <Gateway 토큰>` 확인 (도우미는 자동 처리) |
| 페르소나가 적용되지 않음 | 파일 위치(`~/.openclaw/workspace`) 확인, 새 세션으로 질문하거나 `restart()` |
| 기억을 못 함 / 로그에 `memory provenance is untrusted` | 외부에서 MEMORY.md·USER.md를 편집함 → `openclaw doctor` 로 확인, 이후 기억은 에이전트에게 요청 |
| 스킬이 목록에 없음 | `SKILL.md` frontmatter(`name`, `description`) 형식, `requires.bins` 조건 확인 → `openclaw skills list` |
| `mcp probe` 실패 | Gateway를 멈춘 상태인지, `pip install "mcp<2"` 했는지, 파이썬 경로가 맞는지 확인 |
| 예약 작업이 실행되지 않음 | `openclaw automations list`, `automations runs <id>` 로 상태·오류 확인 |
| 웹훅 401/403 | 웹훅 전용 토큰, `allowedAgentIds` 확인 |
| 인터넷 튜토리얼 명령이 안 됨 | OpenClaw는 변화가 매우 빠름. 설치된 버전의 `openclaw <명령> --help` 와 공식 문서 확인 |

### 내 PC나 서버에 설치하기

실습 이후 실제로 사용하려면 공식 설치 방법을 따르세요.

```bash
# macOS / Linux / WSL2 — 설치 스크립트 (대화형 온보딩 시작)
curl -fsSL https://openclaw.ai/install.sh | bash

# 또는 npm
npm install -g openclaw@latest
openclaw            # 첫 실행 시 Quick start / Custom setup 선택
openclaw dashboard  # Control UI 열기
```

> Docker, VPS, Raspberry Pi 등 다양한 설치 방법과 **보안 강화 설정**은 공식 문서를 확인하세요. 개인 PC에 설치할 때는 에이전트가 접근할 수 있는 범위와 실행 승인 모드를 먼저 정하는 것을 권장합니다.

### 참고 자료

- OpenClaw 공식 문서: <https://docs.openclaw.ai>
- OpenClaw GitHub: <https://github.com/openclaw/openclaw>
- 릴리스 노트: <https://docs.openclaw.ai/releases/2026.11.8> (버전별 페이지)
- 보안 가이드: <https://docs.openclaw.ai/gateway/security>
- 스킬 형식: <https://docs.openclaw.ai/clawhub/skill-format>
- OpenAI 호환 API: <https://docs.openclaw.ai/gateway/openai-http-api>

### 저장소 구조

```text
openclaw-lecture/
├── OpenClaw_강의교안.md                     # 본 교안
├── oc_colab.py                              # Colab 도우미 모듈 (노트북에도 포함)
└── notebooks/
    ├── 01_setup_first_chat.ipynb            # 5장
    ├── 02_workspace_memory.ipynb            # 6장
    ├── 03_skills.ipynb                      # 7장
    ├── 04_tools_mcp.ipynb                   # 8장
    ├── 05_automation_integration.ipynb      # 9장
    └── 06_project_assistant.ipynb           # 10~12장
```
