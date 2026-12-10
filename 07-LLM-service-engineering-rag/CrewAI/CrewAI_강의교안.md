# CrewAI로 만드는 멀티 에이전트 시스템

> **대상**: AI 입문 개발자 (LLM · RAG · ReAct · 펑션 콜링 · LangGraph 학습 완료)
> **실행 환경**: Google Colab (Python 3)
> **기준 버전**: CrewAI 1.15.x (2026년 12월 기준 공식 문서) · 실습 노트북은 [`notebooks/`](notebooks/) 폴더

---
[CrewAI](https://github.com/simpleego/AX_Service_Builder/blob/main/07-LLM-service-engineering-rag/CrewAI/CrewAI_%EA%B5%AC%EC%A1%B0.md)
---

## 목차

- [0장 강의 개요](#0장-강의-개요)
  - [학습 목표](#학습-목표)
  - [선수 지식과 이번 강의의 연결](#선수-지식과-이번-강의의-연결)
  - [강의 구성과 실습 노트북](#강의-구성과-실습-노트북)
- [1장 왜 멀티 에이전트인가](#1장-왜-멀티-에이전트인가)
  - [1.1 한 명의 만능 직원 vs 전문가 팀](#11-한-명의-만능-직원-vs-전문가-팀)
  - [1.2 CrewAI vs LangGraph — 같은 문제, 다른 사고방식](#12-crewai-vs-langgraph--같은-문제-다른-사고방식)
- [2장 CrewAI 핵심 개념 한눈에 보기](#2장-crewai-핵심-개념-한눈에-보기)
  - [2.1 6대 구성요소](#21-6대-구성요소)
  - [2.2 전체 실행 구조](#22-전체-실행-구조)
  - [2.3 Agent 내부는 결국 ReAct + 펑션 콜링](#23-agent-내부는-결국-react--펑션-콜링)
- [3장 Colab 실습 환경 준비](#3장-colab-실습-환경-준비)
  - [3.1 준비 순서](#31-준비-순서)
  - [3.2 설치](#32-설치)
  - [3.3 공통 환경 설정 셀](#33-공통-환경-설정-셀)
  - [3.4 모델 선택](#34-모델-선택)
- [4장 첫 번째 Crew 만들기](#4장-첫-번째-crew-만들기)
  - [4.1 만들 것](#41-만들-것)
  - [4.2 워밍업: Agent 하나만 실행하기](#42-워밍업-agent-하나만-실행하기)
  - [4.3 에이전트 정의](#43-에이전트-정의)
  - [4.4 태스크 정의와 context](#44-태스크-정의와-context)
  - [4.5 Crew 구성과 실행](#45-crew-구성과-실행)
  - [4.6 결과 객체 해부](#46-결과-객체-해부)
  - [4.7 verbose 로그 읽는 법](#47-verbose-로그-읽는-법)
- [5장 Agent 깊이 이해하기](#5장-agent-깊이-이해하기)
  - [5.1 role · goal · backstory는 프롬프트다](#51-role--goal--backstory는-프롬프트다)
  - [5.2 주요 파라미터](#52-주요-파라미터)
  - [5.3 에이전트마다 다른 모델 쓰기](#53-에이전트마다-다른-모델-쓰기)
  - [5.4 Agent 단독 실행과 구조화 출력](#54-agent-단독-실행과-구조화-출력)
- [6장 Task 설계와 구조화 출력](#6장-task-설계와-구조화-출력)
  - [6.1 좋은 Task의 조건](#61-좋은-task의-조건)
  - [6.2 Task 주요 파라미터](#62-task-주요-파라미터)
  - [6.3 구조화 출력 — 펑션 콜링의 JSON 스키마 아이디어](#63-구조화-출력--펑션-콜링의-json-스키마-아이디어)
  - [6.4 가드레일 — 검증하고 다시 시키기](#64-가드레일--검증하고-다시-시키기)
  - [6.5 파일로 저장하기](#65-파일로-저장하기)
- [7장 Tools 에이전트에게 손발 달아주기](#7장-tools-에이전트에게-손발-달아주기)
  - [7.1 Tool = 펑션 콜링 + 실행기](#71-tool--펑션-콜링--실행기)
  - [7.2 도구를 만드는 세 가지 방법](#72-도구를-만드는-세-가지-방법)
  - [7.3 `@tool` 데코레이터](#73-tool-데코레이터)
  - [7.4 `BaseTool` 상속](#74-basetool-상속)
  - [7.5 내장 도구](#75-내장-도구)
  - [7.6 도구 설계 원칙](#76-도구-설계-원칙)
- [8장 RAG와 Knowledge 결합하기](#8장-rag와-knowledge-결합하기)
  - [8.1 CrewAI에서 RAG를 붙이는 두 가지 방법](#81-crewai에서-rag를-붙이는-두-가지-방법)
  - [8.2 방법 A — Knowledge Source](#82-방법-a--knowledge-source)
  - [8.3 방법 B — 직접 만든 검색 도구 (Agentic RAG)](#83-방법-b--직접-만든-검색-도구-agentic-rag)
- [9장 Process 협업 방식 설계](#9장-process-협업-방식-설계)
  - [9.1 Sequential vs Hierarchical](#91-sequential-vs-hierarchical)
  - [9.2 Sequential 예제](#92-sequential-예제)
  - [9.3 Hierarchical 예제](#93-hierarchical-예제)
  - [9.4 위임(Delegation)](#94-위임delegation)
  - [9.5 Planning — 실행 전 계획 세우기](#95-planning--실행-전-계획-세우기)
- [10장 Flows 이벤트 기반 워크플로우](#10장-flows-이벤트-기반-워크플로우)
  - [10.1 왜 Flow가 필요한가](#101-왜-flow가-필요한가)
  - [10.2 LangGraph와 대응 관계](#102-langgraph와-대응-관계)
  - [10.3 데코레이터 4종](#103-데코레이터-4종)
  - [10.4 첫 번째 Flow](#104-첫-번째-flow)
  - [10.5 라우터로 분기하기](#105-라우터로-분기하기)
  - [10.6 Flow 시각화](#106-flow-시각화)
  - [10.7 Flow 안에서 Crew 실행하기](#107-flow-안에서-crew-실행하기)
  - [10.8 Flow의 추가 기능 (참고)](#108-flow의-추가-기능-참고)
- [11장 종합 프로젝트 채용공고 기반 학습 로드맵 생성기](#11장-종합-프로젝트-채용공고-기반-학습-로드맵-생성기)
  - [11.1 요구사항](#111-요구사항)
  - [11.2 아키텍처](#112-아키텍처)
  - [11.3 상태 설계](#113-상태-설계)
  - [11.4 핵심 코드](#114-핵심-코드)
  - [11.5 설계 포인트 돌아보기](#115-설계-포인트-돌아보기)
  - [11.6 확장 과제](#116-확장-과제)
- [12장 운영 팁과 모범 사례](#12장-운영-팁과-모범-사례)
  - [12.1 비용 관리](#121-비용-관리)
  - [12.2 디버깅 체크리스트](#122-디버깅-체크리스트)
  - [12.3 설계 원칙 요약](#123-설계-원칙-요약)
  - [12.4 언제 CrewAI를, 언제 LangGraph를?](#124-언제-crewai를-언제-langgraph를)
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

이 강의를 마치면 다음을 할 수 있습니다.

1. 멀티 에이전트가 **왜** 필요한지, 단일 에이전트·LangGraph와 무엇이 다른지 설명할 수 있다.
2. CrewAI의 6대 구성요소(**Agent · Task · Crew · Process · Tool · Flow**)로 협업 시스템을 설계할 수 있다.
3. 이미 배운 **펑션 콜링·RAG·ReAct**가 CrewAI 내부에서 어떻게 쓰이는지 연결해 설명할 수 있다.
4. **Flow**로 결정적인 흐름과 자율적인 Crew를 섞은 실전 애플리케이션을 만들 수 있다.

### 선수 지식과 이번 강의의 연결

```mermaid
flowchart LR
    subgraph learned["이미 배운 것"]
        LLM["LLM<br/>텍스트 생성"]
        FC["펑션 콜링<br/>도구 호출 형식"]
        ReAct["ReAct<br/>생각-행동-관찰 루프"]
        RAG["RAG<br/>검색 후 생성"]
        LG["LangGraph<br/>상태 그래프"]
    end
    subgraph crewai["이번 강의: CrewAI"]
        Agent["Agent<br/>역할을 가진 ReAct 실행기"]
        Tool["Tool<br/>펑션 콜링 래퍼"]
        Know["Knowledge<br/>내장 RAG"]
        Crew["Crew<br/>에이전트 팀"]
        Flow["Flow<br/>이벤트 기반 워크플로우"]
    end
    LLM --> Agent
    ReAct --> Agent
    FC --> Tool
    RAG --> Know
    LG --> Flow
    Agent --> Crew
    Tool --> Agent
    Know --> Agent
    Crew --> Flow
```

### 강의 구성과 실습 노트북

| 장 | 주제 | 실습 노트북 | 예상 시간 |
|---|---|---|---|
| 1~3 | 개념 · 환경 설정 | - | 40분 |
| 4 | 첫 번째 Crew | [`01_first_crew.ipynb`](notebooks/01_first_crew.ipynb) | 40분 |
| 5~6 | Agent · Task 심화 | [`02_agent_task_deep_dive.ipynb`](notebooks/02_agent_task_deep_dive.ipynb) | 60분 |
| 7 | Tools | [`03_tools.ipynb`](notebooks/03_tools.ipynb) | 50분 |
| 8 | RAG · Knowledge | [`04_rag_knowledge.ipynb`](notebooks/04_rag_knowledge.ipynb) | 50분 |
| 9 | Process | [`05_process.ipynb`](notebooks/05_process.ipynb) | 50분 |
| 10 | Flows | [`06_flows.ipynb`](notebooks/06_flows.ipynb) | 60분 |
| 11 | 종합 프로젝트 | [`07_project_roadmap_flow.ipynb`](notebooks/07_project_roadmap_flow.ipynb) | 90분 |
| 12~13 | 운영 팁 · 정리 | - | 30분 |

> **Colab에서 바로 열기**: 이 저장소를 GitHub에 올린 뒤 아래 주소의 `<USER>/<REPO>` 를 바꾸면 노트북이 Colab에서 바로 열립니다.
> `https://colab.research.google.com/github/<USER>/<REPO>/blob/main/notebooks/01_first_crew.ipynb`

---

## 1장 왜 멀티 에이전트인가

### 1.1 한 명의 만능 직원 vs 전문가 팀

에이전트 하나에게 "자료 조사하고, 글 쓰고, 검토까지 해 줘"라고 시키면 어떻게 될까요?

```mermaid
flowchart TB
    subgraph single["단일 에이전트"]
        direction TB
        U1["사용자 요청"] --> A1["만능 에이전트<br/>조사 + 작성 + 검토"]
        A1 --> R1["결과"]
        A1 -. "프롬프트가 길어짐<br/>역할이 섞임<br/>자기 글을 자기가 검토" .-> X1["품질 저하"]
    end
    subgraph multi["멀티 에이전트"]
        direction TB
        U2["사용자 요청"] --> B1["리서처"]
        B1 --> B2["작가"]
        B2 --> B3["편집자"]
        B3 --> R2["결과"]
    end
```

| 문제 | 단일 에이전트 | 멀티 에이전트 |
|---|---|---|
| 프롬프트 | 모든 지시가 한 곳에 → 길고 복잡 | 역할별로 짧고 명확 |
| 전문성 | 하나의 페르소나 | 역할마다 다른 페르소나·도구·모델 |
| 검증 | 자기 결과를 자기가 검토 | 다른 에이전트가 교차 검토 |
| 유지보수 | 하나를 고치면 전체가 흔들림 | 역할 단위로 교체·개선 |

> **비유** — 회사에서 신입 한 명에게 기획·개발·QA를 다 맡기지 않습니다. 팀을 꾸리고 업무를 나눕니다. CrewAI는 **AI로 팀을 꾸리는 프레임워크**입니다. (Crew = 승무원, 팀)

### 1.2 CrewAI vs LangGraph — 같은 문제, 다른 사고방식

이미 LangGraph로 에이전트 워크플로우를 만들어 보았습니다. 두 도구는 **추상화 수준**이 다릅니다.

```mermaid
flowchart LR
    subgraph LG["LangGraph: 그래프를 그린다"]
        direction LR
        n1(("노드 A")) --> n2(("노드 B"))
        n2 -->|"조건"| n3(("노드 C"))
        n2 -->|"조건"| n4(("노드 D"))
    end
    subgraph CA["CrewAI: 팀을 꾸린다"]
        direction LR
        r1["리서처<br/>role / goal"] --> r2["작가<br/>role / goal"]
        r2 --> r3["편집자<br/>role / goal"]
    end
```

| 관점 | LangGraph | CrewAI |
|---|---|---|
| 핵심 질문 | "어떤 **상태**가 어떤 **노드**로 흐르는가?" | "**누가** 어떤 **일**을 하는가?" |
| 기본 단위 | Node, Edge, State | Agent, Task, Crew |
| 제어 방식 | 개발자가 그래프를 명시적으로 설계 | 역할·목표를 주면 에이전트가 자율 수행 |
| 결정적 흐름 | 기본 기능 | **Flow** 로 제공 |
| 장점 | 세밀한 제어, 복잡한 분기 | 빠른 프로토타이핑, 읽기 쉬운 코드 |
| 적합한 경우 | 정확한 상태 전이가 중요한 시스템 | 역할 분담이 자연스러운 협업 업무 |

> **핵심**: 둘은 경쟁이라기보다 **선택지**입니다. CrewAI의 **Flow**는 LangGraph와 비슷한 "결정적 뼈대"를, **Crew**는 "자율적인 팀"을 담당합니다. 10장에서 두 가지를 섞는 법을 배웁니다.

---

## 2장 CrewAI 핵심 개념 한눈에 보기

### 2.1 6대 구성요소

```mermaid
mindmap
  root((CrewAI))
    Agent
      role 역할
      goal 목표
      backstory 배경
      llm 두뇌
      tools 손발
    Task
      description 할 일
      expected_output 완료 기준
      agent 담당자
      context 선행 결과
    Crew
      agents 팀원
      tasks 업무 목록
      process 협업 방식
    Process
      sequential 순차
      hierarchical 계층
    Tool
      tool 데코레이터
      BaseTool 클래스
      crewai_tools 내장
    Flow
      start
      listen
      router
      state
```

| 구성요소 | 한 줄 정의 | 회사 비유 |
|---|---|---|
| **Agent** | 역할·목표·도구를 가진 자율 실행 단위 | 직원 |
| **Task** | 에이전트가 수행할 구체적인 업무와 완료 기준 | 업무 지시서 |
| **Crew** | 에이전트와 태스크를 묶은 팀 | 프로젝트 팀 |
| **Process** | 팀이 일하는 방식 (순차/계층) | 업무 프로세스 |
| **Tool** | 에이전트가 외부 세계와 상호작용하는 함수 | 업무 도구 (PC, 계산기) |
| **Flow** | 여러 단계·Crew를 이벤트로 연결하는 워크플로우 | 회사 전체 업무 흐름도 |

### 2.2 전체 실행 구조

```mermaid
flowchart TB
    IN["kickoff(inputs)"] --> CREW
    subgraph CREW["Crew"]
        direction TB
        P{"Process"}
        P -->|"sequential"| T1["Task 1"] --> T2["Task 2"] --> T3["Task 3"]
        P -->|"hierarchical"| M["Manager Agent"]
        M -.->|"위임"| T1
        M -.->|"위임"| T2
        M -.->|"위임"| T3
    end
    T1 --- A1["Agent: 리서처<br/>+ 검색 Tool"]
    T2 --- A2["Agent: 작가"]
    T3 --- A3["Agent: 편집자"]
    T3 --> OUT["CrewOutput<br/>raw / pydantic / tasks_output / token_usage"]
```

### 2.3 Agent 내부는 결국 ReAct + 펑션 콜링

CrewAI의 Agent가 Task를 받으면 내부에서는 **이미 배운 ReAct 루프**가 돌아갑니다.

```mermaid
sequenceDiagram
    autonumber
    participant T as Task
    participant A as Agent
    participant L as LLM
    participant TL as Tool
    T->>A: description + expected_output + context
    A->>L: 시스템 프롬프트(role, goal, backstory) + 도구 스키마 + 업무
    loop ReAct 루프 (최대 max_iter회)
        L-->>A: Thought: 정보가 더 필요하다<br/>Action: 도구 호출(펑션 콜링)
        A->>TL: 도구 실행
        TL-->>A: Observation: 결과
        A->>L: 관찰 결과 전달
    end
    L-->>A: Final Answer
    A-->>T: TaskOutput
```

> **연결 포인트**
> - `role / goal / backstory` → **시스템 프롬프트**로 변환됩니다.
> - `tools` → 펑션 콜링의 **도구 스키마**(이름, 설명, 인자)로 변환됩니다.
> - `max_iter` → ReAct 루프의 **최대 반복 횟수**입니다. (기본 20)
> - `verbose=True` 로그에서 Thought / Action / Observation 을 직접 볼 수 있습니다.

---

## 3장 Colab 실습 환경 준비

### 3.1 준비 순서

```mermaid
flowchart LR
    A["1. Colab 노트북 열기"] --> B["2. Secrets에<br/>API 키 등록"]
    B --> C["3. crewai 설치"]
    C --> D["4. 런타임 재시작<br/>(안내가 나오면)"]
    D --> E["5. 환경 설정 셀 실행"]
    E --> F["실습 시작"]
```

1. Colab 왼쪽 사이드바의 **열쇠 아이콘(Secrets)** 을 누르고 `OPENAI_API_KEY` 를 이름으로 키를 등록합니다.
2. **노트북 액세스** 토글을 켭니다.

### 3.2 설치

```python
!pip install -q "crewai[tools]"
# RAG(Knowledge) 실습에서는 벡터 DB가 추가로 필요합니다
# !pip install -q "crewai[tools,chromadb]" scikit-learn
```

> 설치 후 "런타임을 다시 시작하세요" 안내가 보이면 **런타임 → 세션 다시 시작** 후 다음 셀부터 실행합니다.

### 3.3 공통 환경 설정 셀

모든 실습 노트북의 두 번째 셀은 아래와 같습니다.

```python
import os
from google.colab import userdata

os.environ["OPENAI_API_KEY"] = userdata.get("OPENAI_API_KEY")
os.environ["CREWAI_TRACING_ENABLED"] = "false"   # 트레이싱 안내 끄기(선택)
os.environ["OTEL_SDK_DISABLED"] = "true"         # 익명 텔레메트리 끄기(선택)

MODEL = "openai/gpt-4o-mini"   # 모델 ID는 자주 바뀌므로 사용 가능한 모델로 교체

from crewai import LLM
llm = LLM(model=MODEL, temperature=0.3)
```

### 3.4 모델 선택

CrewAI는 `"공급자/모델명"` 형식의 문자열로 모델을 지정합니다.

| 공급자 | 모델 문자열 예시 | 환경 변수 | 추가 설치 |
|---|---|---|---|
| OpenAI | `openai/gpt-4o-mini` | `OPENAI_API_KEY` | 없음 |
| Google Gemini | `gemini/gemini-2.5-flash` | `GEMINI_API_KEY` | `crewai[google-genai]` |
| Anthropic | `anthropic/<모델명>` | `ANTHROPIC_API_KEY` | `crewai[anthropic]` |
| 로컬(Ollama) | `ollama/<모델명>` | - | Ollama 서버 |

> **주의**: 모델 ID는 자주 바뀝니다. 수업 전 공급자의 모델 목록에서 사용 가능한 ID를 확인하세요. 8장의 Knowledge 기능은 기본 임베딩으로 OpenAI를 사용합니다.

---

## 4장 첫 번째 Crew 만들기

> 실습: [`notebooks/01_first_crew.ipynb`](notebooks/01_first_crew.ipynb)

### 4.1 만들 것

"주제를 주면 리서처가 조사하고, 작가가 블로그 글을 쓰는" 2인 팀입니다.

```mermaid
flowchart LR
    IN["inputs<br/>topic = 멀티 에이전트 시스템"] --> T1
    subgraph Crew["Crew (sequential)"]
        T1["research_task<br/>담당: 리서처"] -->|"context"| T2["write_task<br/>담당: 작가"]
    end
    T2 --> OUT["블로그 글 (마크다운)"]
```

### 4.2 워밍업: Agent 하나만 실행하기

Task·Crew 없이 `agent.kickoff()` 로 에이전트를 바로 실행할 수 있습니다. **"LLM에 페르소나를 입힌 것"** 이 Agent라는 감을 잡아 봅시다.

```python
from crewai import Agent

tutor = Agent(
    role="친절한 파이썬 튜터",
    goal="입문자가 이해할 수 있도록 개념을 비유로 설명한다",
    backstory="10년간 비전공자에게 프로그래밍을 가르쳐 온 강사다.",
    llm=llm,
)
out = tutor.kickoff("파이썬의 리스트와 딕셔너리 차이를 3줄로 설명해줘")
print(out.raw)
```

### 4.3 에이전트 정의

```python
from crewai import Agent, Task, Crew, Process

researcher = Agent(
    role="AI 기술 리서처",
    goal="{topic}에 대해 입문 개발자가 꼭 알아야 할 핵심 사실을 정확하게 정리한다",
    backstory="기술 문서를 꼼꼼히 읽고 핵심만 뽑아내는 리서처다. 확실하지 않은 내용은 추측하지 않는다.",
    llm=llm,
    verbose=True,
)

writer = Agent(
    role="기술 블로그 작가",
    goal="리서치 결과를 바탕으로 입문자가 술술 읽히는 블로그 글을 쓴다",
    backstory="복잡한 기술을 일상의 비유로 풀어내는 인기 테크 블로거다.",
    llm=llm,
    verbose=True,
)
```

> `{topic}` 처럼 중괄호로 쓴 부분은 **템플릿 변수**입니다. `kickoff(inputs={"topic": ...})` 로 실행 시점에 채워집니다. Agent와 Task 모두에서 사용할 수 있습니다.

### 4.4 태스크 정의와 context

```python
research_task = Task(
    description="{topic}의 정의, 등장 배경, 대표 활용 사례, 장단점을 조사하라.",
    expected_output="항목별로 정리된 5개의 핵심 bullet point",
    agent=researcher,
)

write_task = Task(
    description="리서치 결과를 바탕으로 {topic}을 소개하는 블로그 글을 작성하라.",
    expected_output="제목, 도입, 본문(소제목 3개), 마무리로 구성된 마크다운 글",
    agent=writer,
    context=[research_task],   # research_task의 출력이 이 Task의 입력이 된다
)
```

`context` 는 **태스크 간 데이터 파이프**입니다.

```mermaid
flowchart LR
    subgraph T1["research_task"]
        d1["description"] --> o1["출력: 5개 bullet"]
    end
    subgraph T2["write_task"]
        d2["description"]
        c2["context ← research_task 출력"]
        d2 --> o2["출력: 블로그 글"]
        c2 --> o2
    end
    o1 ==> c2
```

> **팁**: `sequential` 프로세스에서는 `context` 를 생략해도 **바로 앞 Task의 출력**이 자동으로 전달됩니다. 여러 Task의 결과가 필요하거나, 의존 관계를 명확히 하고 싶을 때 `context` 를 명시합니다.

### 4.5 Crew 구성과 실행

```python
crew = Crew(
    agents=[researcher, writer],
    tasks=[research_task, write_task],
    process=Process.sequential,
    verbose=True,
)

result = crew.kickoff(inputs={"topic": "멀티 에이전트 시스템"})
```

### 4.6 결과 객체 해부

```mermaid
classDiagram
    class CrewOutput {
        +str raw
        +BaseModel pydantic
        +dict json_dict
        +list~TaskOutput~ tasks_output
        +UsageMetrics token_usage
    }
    class TaskOutput {
        +str description
        +str raw
        +BaseModel pydantic
        +str agent
    }
    CrewOutput "1" --> "*" TaskOutput
```

```python
from IPython.display import Markdown, display
display(Markdown(result.raw))        # 마지막 Task의 출력 = Crew의 최종 출력

for t in result.tasks_output:        # 중간 결과도 모두 확인 가능
    print(t.agent, "→", t.raw[:100])

print(result.token_usage)            # 비용 확인 습관!
```

### 4.7 verbose 로그 읽는 법

`verbose=True` 로 실행하면 아래와 비슷한 로그가 출력됩니다(모양은 버전마다 조금씩 다름). 도구를 쓰는 에이전트라면 **ReAct 루프가 그대로 보입니다.**

```text
🤖 Agent Started
   Agent: AI 기술 리서처
   Task: 멀티 에이전트 시스템의 정의, 등장 배경 ...
✅ Agent Final Answer
   - 정의: 여러 개의 자율 에이전트가 ...
🤖 Agent Started
   Agent: 기술 블로그 작가
   ...
```

> **실습 과제**: 세 번째 에이전트 **편집자** 를 추가해 맞춤법과 문장을 다듬는 Task를 만들어 보세요.

---

## 5장 Agent 깊이 이해하기

> 실습: [`notebooks/02_agent_task_deep_dive.ipynb`](notebooks/02_agent_task_deep_dive.ipynb)

### 5.1 role · goal · backstory는 프롬프트다

세 속성은 결국 **시스템 프롬프트**로 조립됩니다. 그래서 "잘 쓴 프롬프트"의 원칙이 그대로 적용됩니다.

```mermaid
flowchart LR
    R["role<br/>나는 누구인가"] --> SP
    G["goal<br/>무엇을 달성하는가"] --> SP
    B["backstory<br/>어떤 경험과 성향인가"] --> SP
    TL["tools<br/>무엇을 쓸 수 있는가"] --> SP
    SP["시스템 프롬프트"] --> LLM["LLM"]
    TK["Task description<br/>+ expected_output"] --> LLM
```

| 속성 | 나쁜 예 | 좋은 예 |
|---|---|---|
| role | `"작가"` | `"입문 개발자 대상 기술 블로그 작가"` |
| goal | `"글을 잘 쓴다"` | `"리서치 결과를 근거로 800자 내외의 읽기 쉬운 글을 쓴다"` |
| backstory | `"글을 많이 써 봤다"` | `"복잡한 기술을 일상 비유로 풀어내는 블로거. 근거 없는 주장은 하지 않는다."` |

> **원칙**: role은 **구체적으로**, goal은 **측정 가능하게**, backstory에는 **행동 규칙**(하지 말 것, 우선순위)을 넣으세요.

### 5.2 주요 파라미터

| 파라미터 | 기본값 | 설명 | 연결 개념 |
|---|---|---|---|
| `llm` | 환경 변수 모델 | 에이전트의 두뇌. 에이전트마다 다른 모델 가능 | LLM |
| `tools` | `[]` | 사용할 도구 목록 | 펑션 콜링 |
| `max_iter` | 20 | 최종 답 전 최대 추론 반복 횟수 | ReAct 루프 |
| `max_execution_time` | 없음 | 최대 실행 시간(초) | 안전장치 |
| `max_rpm` | 없음 | 분당 최대 요청 수 | 비용·속도 제한 |
| `allow_delegation` | False | 동료 에이전트에게 위임 가능 여부 | 9장 |
| `reasoning` | False | 실행 전 계획(추론) 단계 수행 | Plan-and-Execute |
| `knowledge_sources` | 없음 | 에이전트 전용 지식 | RAG (8장) |
| `memory` | - | 대화·실행 기억 사용 | 메모리 |
| `respect_context_window` | True | 컨텍스트 초과 시 요약으로 대응 | 컨텍스트 관리 |
| `inject_date` | False | 현재 날짜를 프롬프트에 주입 | - |
| `verbose` | False | 실행 로그 출력 | 디버깅 |

### 5.3 에이전트마다 다른 모델 쓰기

비싼 모델은 꼭 필요한 곳에만 씁니다.

```mermaid
flowchart LR
    subgraph Crew
        A1["리서처<br/>저렴한 모델"] --> A2["분석가<br/>추론 모델"] --> A3["작가<br/>저렴한 모델"]
    end
```

```python
cheap = LLM(model="openai/gpt-4o-mini", temperature=0.3)
smart = LLM(model="openai/gpt-4o", temperature=0.2)

analyst = Agent(role="데이터 분석가", goal="...", backstory="...", llm=smart)
writer  = Agent(role="작가",        goal="...", backstory="...", llm=cheap)
```

### 5.4 Agent 단독 실행과 구조화 출력

`agent.kickoff()` 는 Task·Crew 없이 에이전트를 실행하며, `response_format` 으로 **Pydantic 모델**을 지정하면 구조화된 결과를 받습니다.

```python
from typing import List
from pydantic import BaseModel

class Keywords(BaseModel):
    keywords: List[str]

out = quiz_maker.kickoff("RAG를 설명할 때 꼭 필요한 키워드 5개를 뽑아줘",
                         response_format=Keywords)
print(out.pydantic.keywords)
```

> **언제 쓰나?** 단계 하나짜리 작업, Flow 안의 한 단계(10장), 빠른 테스트에 적합합니다. 여러 단계 협업이 필요하면 Crew를 씁니다.

---

## 6장 Task 설계와 구조화 출력

> 실습: [`notebooks/02_agent_task_deep_dive.ipynb`](notebooks/02_agent_task_deep_dive.ipynb)

### 6.1 좋은 Task의 조건

```mermaid
flowchart TB
    T["좋은 Task"] --> D["description<br/>무엇을, 어떤 입력으로, 어떤 제약으로"]
    T --> E["expected_output<br/>완료 기준 = 형식 + 분량 + 필수 요소"]
    T --> A["agent<br/>가장 적합한 담당자"]
    T --> C["context<br/>필요한 선행 결과만"]
```

| 항목 | 나쁜 예 | 좋은 예 |
|---|---|---|
| description | `"퀴즈 만들어"` | `"'{topic}'에 대한 입문자용 객관식 문제 3개를 만들어라. 개념 확인 위주로."` |
| expected_output | `"퀴즈"` | `"문제, 보기 4개, 정답 번호, 해설을 포함한 3문항"` |

> **expected_output 은 에이전트의 '완료 판단 기준'** 입니다. 모호하면 에이전트는 언제 멈출지 모릅니다.

### 6.2 Task 주요 파라미터

| 파라미터 | 설명 |
|---|---|
| `description` | 할 일 (템플릿 변수 사용 가능) |
| `expected_output` | 완료 기준 |
| `agent` | 담당 에이전트 (hierarchical에서는 생략 가능) |
| `context` | 출력을 입력으로 받을 선행 Task 목록 |
| `tools` | 이 Task에서만 쓸 도구 (에이전트 도구보다 우선) |
| `output_pydantic` | Pydantic 모델로 출력 구조화 |
| `output_file` | 결과를 파일로 저장 |
| `markdown` | 마크다운 형식으로 답하도록 지시 |
| `guardrail` | 출력 검증 함수 또는 자연어 기준 |
| `guardrail_max_retries` | 검증 실패 시 최대 재시도 횟수 (기본 3) |
| `async_execution` | 비동기 실행 |
| `human_input` | 최종 답 전에 사람이 검토 |

### 6.3 구조화 출력 — 펑션 콜링의 JSON 스키마 아이디어

LLM의 자유 텍스트 대신 **파이썬 객체**를 받으면 다음 단계(코드, DB, API)에서 바로 쓸 수 있습니다.

```mermaid
flowchart LR
    S["Pydantic 모델<br/>Quiz"] -->|"JSON 스키마로 변환"| L["LLM"]
    L -->|"JSON 응답"| V["검증 및 파싱"]
    V --> O["result.pydantic<br/>Quiz 객체"]
```

```python
from typing import List
from pydantic import BaseModel, Field

class QuizItem(BaseModel):
    question: str = Field(description="문제")
    choices: List[str] = Field(description="보기 4개")
    answer_index: int = Field(description="정답 보기 번호(0~3)")
    explanation: str = Field(description="해설")

class Quiz(BaseModel):
    topic: str
    items: List[QuizItem]

quiz_task = Task(
    description="'{topic}'에 대한 입문자용 객관식 문제 3개를 만들어라.",
    expected_output="Quiz 스키마를 따르는 결과",
    agent=quiz_maker,
    output_pydantic=Quiz,
)

result = Crew(agents=[quiz_maker], tasks=[quiz_task]).kickoff(inputs={"topic": "파이썬 반복문"})
quiz: Quiz = result.pydantic
print(quiz.items[0].question)
```

> `Field(description=...)` 은 LLM에게 전달되는 **필드 설명서**입니다. 펑션 콜링에서 인자 설명을 잘 써야 했던 것과 같은 원리입니다.

### 6.4 가드레일 — 검증하고 다시 시키기

가드레일은 Task 출력을 **다음 단계로 넘기기 전에 검사**합니다. 실패하면 에러 메시지가 에이전트에게 피드백으로 전달되어 **자동 재작성**됩니다.

```mermaid
flowchart LR
    A["Agent 출력"] --> G{"guardrail 검사"}
    G -->|"(True, 결과)"| N["다음 Task로 전달"]
    G -->|"(False, 에러 메시지)"| F["피드백과 함께 재작성"]
    F --> A
    F -. "guardrail_max_retries 초과" .-> E["에러 발생"]
```

**함수형 가드레일** — `(bool, 값)` 튜플을 반환합니다.

```python
from typing import Any, Tuple
from crewai.tasks.task_output import TaskOutput

def one_line_under_60(result: TaskOutput) -> Tuple[bool, Any]:
    text = result.raw.strip()
    if "\n" in text:
        return (False, "반드시 한 줄로만 작성하세요.")
    if len(text) > 60:
        return (False, f"현재 {len(text)}자입니다. 60자 이내로 줄이세요.")
    return (True, text)

slogan_task = Task(
    description="'{course}' 강의의 홍보 문구를 작성하라.",
    expected_output="한 줄짜리 홍보 문구",
    agent=copywriter,
    guardrail=one_line_under_60,
    guardrail_max_retries=3,
)
```

**자연어 가드레일** — 규칙을 코드로 쓰기 어려울 때 문자열로 기준을 주면 LLM이 검사합니다.

```python
safe_task = Task(
    description="'{course}' 강의를 소개하는 문장 2개를 작성하라.",
    expected_output="소개 문장 2개",
    agent=copywriter,
    guardrail="과장 광고 표현(최고, 100% 보장 등)이 없어야 하며 정확히 2문장이어야 한다.",
)
```

| 구분 | 함수형 | 자연어 |
|---|---|---|
| 검사 주체 | 파이썬 코드 | LLM |
| 정확성 | 결정적, 100% 재현 | 확률적 |
| 비용 | 무료 | LLM 호출 비용 |
| 적합한 규칙 | 길이, 형식, 키워드, 숫자 범위 | 어조, 사실성, 정책 준수 |

> **팁**: 가드레일 함수는 LLM 없이 **단위 테스트**할 수 있습니다. 먼저 함수를 테스트하고 Task에 연결하세요.

### 6.5 파일로 저장하기

```python
summary_task = Task(
    description="'{topic}'의 핵심 개념을 정리한 학습 노트를 작성하라.",
    expected_output="제목과 소제목이 있는 마크다운 학습 노트",
    agent=quiz_maker,
    markdown=True,
    output_file="output/study_note.md",   # 폴더는 자동 생성
)
```

---

## 7장 Tools 에이전트에게 손발 달아주기

> 실습: [`notebooks/03_tools.ipynb`](notebooks/03_tools.ipynb)

### 7.1 Tool = 펑션 콜링 + 실행기

펑션 콜링을 직접 구현할 때는 스키마 작성, 응답 파싱, 함수 실행, 결과 재전달을 모두 직접 했습니다. CrewAI는 이것을 **데코레이터 하나**로 처리합니다.

```mermaid
flowchart TB
    subgraph manual["펑션 콜링 직접 구현"]
        direction TB
        s1["1. JSON 스키마 작성"] --> s2["2. LLM 응답에서 tool_call 파싱"]
        s2 --> s3["3. 함수 실행"]
        s3 --> s4["4. 결과를 메시지로 재전달"]
        s4 --> s5["5. 반복 여부 판단"]
    end
    subgraph crewtool["CrewAI Tool"]
        direction TB
        c1["@tool 데코레이터<br/>+ docstring + 타입 힌트"] --> c2["나머지는 Agent가 자동 처리"]
    end
```

### 7.2 도구를 만드는 세 가지 방법

| 방법 | 코드량 | 장점 | 사용 시점 |
|---|---|---|---|
| `@tool` 데코레이터 | 적음 | 함수 하나로 끝 | 간단한 기능 |
| `BaseTool` 상속 | 중간 | 입력 스키마 명시, 설정값 보관 | 재사용·배포용 도구 |
| `crewai_tools` 내장 | 최소 | 검색, 스크래핑, 파일 등 즉시 사용 | 일반적인 기능 |

### 7.3 `@tool` 데코레이터

```python
from crewai.tools import tool

COURSES = {
    "파이썬 기초": {"price": 300000, "weeks": 4, "level": "입문"},
    "AI 에이전트": {"price": 550000, "weeks": 8, "level": "중급"},
}

@tool("강의 정보 조회")
def get_course_info(course_name: str) -> str:
    """강의 이름을 받아 수강료(원), 기간(주), 난이도를 알려준다."""
    info = COURSES.get(course_name.strip())
    if not info:
        return f"'{course_name}' 강의를 찾을 수 없습니다. 등록된 강의: {list(COURSES)}"
    return f"{course_name}: 수강료 {info['price']:,}원, {info['weeks']}주, 난이도 {info['level']}"

@tool("할인 금액 계산기")
def calc_discount(price: int, rate_percent: float) -> str:
    """정가(원)와 할인율(%)을 받아 최종 결제 금액을 계산한다."""
    return f"{int(price * (1 - rate_percent / 100)):,}원"
```

도구의 각 부분이 LLM에게 어떻게 보이는지 확인해 봅시다.

```mermaid
flowchart LR
    N["@tool('강의 정보 조회')"] -->|"name"| SC["도구 스키마"]
    D["docstring"] -->|"description<br/>언제 쓸지 판단 근거"| SC
    H["타입 힌트<br/>course_name: str"] -->|"parameters"| SC
    SC --> LLM["LLM이 보고<br/>호출 여부 결정"]
```

> **가장 중요한 것은 docstring** 입니다. LLM은 코드를 보지 않고 **설명만 보고** 도구를 고릅니다. 무엇을 입력받아 무엇을 돌려주는지 구체적으로 쓰세요.

도구를 에이전트에게 연결합니다.

```python
counselor = Agent(
    role="학원 수강 상담사",
    goal="수강생 질문에 정확한 강의 정보와 금액으로 답변한다",
    backstory="숫자를 추측하지 않고 반드시 도구로 확인한 뒤 답하는 꼼꼼한 상담사다.",
    tools=[get_course_info, calc_discount],
    llm=llm,
    verbose=True,
)
```

질문 "AI 에이전트 강의를 20% 할인 받으면 얼마예요?" 에 대한 실행 흐름은 다음과 같습니다.

```mermaid
sequenceDiagram
    participant U as 수강생
    participant A as 상담사 Agent
    participant T1 as 강의 정보 조회
    participant T2 as 할인 금액 계산기
    U->>A: AI 에이전트 강의 20% 할인 금액은?
    Note over A: Thought: 정가를 먼저 확인해야 한다
    A->>T1: course_name="AI 에이전트"
    T1-->>A: 550,000원, 8주, 중급
    Note over A: Thought: 이제 할인 계산
    A->>T2: price=550000, rate_percent=20
    T2-->>A: 440,000원
    A-->>U: 할인 후 440,000원이며 기간은 8주입니다
```

### 7.4 `BaseTool` 상속

입력 스키마를 Pydantic으로 **명시**하면 잘못된 인자를 사전에 걸러낼 수 있습니다.

```python
from typing import Type
from pydantic import BaseModel, Field
from crewai.tools import BaseTool

class CodeStatsInput(BaseModel):
    code: str = Field(..., description="분석할 파이썬 소스 코드")

class CodeStatsTool(BaseTool):
    name: str = "파이썬 코드 통계"
    description: str = "파이썬 코드의 줄 수, 함수 개수, 주석 비율을 계산한다."
    args_schema: Type[BaseModel] = CodeStatsInput

    def _run(self, code: str) -> str:
        lines = [l for l in code.splitlines() if l.strip()]
        funcs = sum(1 for l in lines if l.strip().startswith("def "))
        comments = sum(1 for l in lines if l.strip().startswith("#"))
        ratio = comments / len(lines) * 100 if lines else 0
        return f"줄 수 {len(lines)}, 함수 {funcs}개, 주석 비율 {ratio:.0f}%"
```

> 도구는 `tool.run(인자=값)` 으로 **LLM 없이 직접 테스트**할 수 있습니다. 에이전트에 붙이기 전에 꼭 테스트하세요.

### 7.5 내장 도구

```python
from crewai_tools import ScrapeWebsiteTool   # 키 불필요
# from crewai_tools import SerperDevTool     # 웹 검색, SERPER_API_KEY 필요
# from crewai_tools import FileReadTool      # 파일 읽기

scrape = ScrapeWebsiteTool(website_url="https://docs.crewai.com/en/introduction")
```

| 분류 | 대표 도구 | 용도 |
|---|---|---|
| 웹 검색 | `SerperDevTool`, `ExaSearchTool` | 실시간 검색 |
| 웹 수집 | `ScrapeWebsiteTool` | 웹 페이지 본문 추출 |
| 파일 | `FileReadTool`, `DirectoryReadTool` | 로컬 파일 읽기 |
| 문서 RAG | `PDFSearchTool`, `CSVSearchTool` 등 | 문서 검색 |

### 7.6 도구 설계 원칙

```mermaid
flowchart LR
    P1["하나의 도구는<br/>하나의 일만"] --> P2["실패해도<br/>문자열로 이유 반환"]
    P2 --> P3["반환값은<br/>짧고 구조적으로"]
    P3 --> P4["위험한 작업은<br/>도구로 주지 않기"]
```

- **실패도 정보다**: 예외를 던지기보다 `"찾을 수 없습니다. 가능한 값: ..."` 처럼 반환하면 에이전트가 스스로 수정합니다.
- **반환값은 짧게**: 도구 결과는 다음 프롬프트에 그대로 들어가 **토큰 비용**이 됩니다.
- **권한 최소화**: 파일 삭제, 결제, 임의 코드 실행 같은 도구는 주지 않거나 사람 확인 단계를 둡니다.

---

## 8장 RAG와 Knowledge 결합하기

> 실습: [`notebooks/04_rag_knowledge.ipynb`](notebooks/04_rag_knowledge.ipynb)

### 8.1 CrewAI에서 RAG를 붙이는 두 가지 방법

```mermaid
flowchart TB
    subgraph A["방법 A: Knowledge (자동 RAG)"]
        direction LR
        K1["문서"] --> K2["청킹 + 임베딩<br/>(자동)"] --> K3[("벡터 DB")]
        Q1["Task 실행"] --> K4["관련 청크 자동 검색"]
        K3 --> K4 --> K5["프롬프트에 주입"] --> K6["Agent 답변"]
    end
    subgraph B["방법 B: 검색 도구 (Agentic RAG)"]
        direction LR
        B1["Agent"] -->|"필요하다고 판단할 때<br/>쿼리를 직접 작성"| B2["검색 Tool"]
        B2 --> B3[("인덱스")]
        B3 --> B2 -->|"Observation"| B1
        B1 --> B4["답변"]
    end
```

| 비교 | A. Knowledge | B. 검색 도구 |
|---|---|---|
| 검색 시점 | 매 실행마다 자동 | 에이전트가 판단 |
| 검색 쿼리 | Task 내용 기반 자동 생성 | 에이전트가 직접 작성, 여러 번 가능 |
| 구현 난이도 | 매우 쉬움 | 검색기를 직접 구현 |
| 제어 수준 | 낮음 | 높음 (청킹, 검색 알고리즘 자유) |
| 연결 개념 | 기본 RAG | ReAct + RAG = Agentic RAG |

### 8.2 방법 A — Knowledge Source

```python
from crewai.knowledge.source.string_knowledge_source import StringKnowledgeSource

ACADEMY_POLICY = """
[수강 규정]
1. 환불: 개강 전 전액 환불, 개강 후 1/3 경과 전 2/3 환불, 1/2 경과 전 1/2 환불, 1/2 경과 후 환불 불가.
2. 출석: 출석률 80% 미만이면 수료증이 발급되지 않는다. 지각 3회는 결석 1회로 처리한다.
3. 재수강: 수료자는 같은 강의를 재수강할 때 수강료 20% 할인을 받는다.
...
"""

policy_source = StringKnowledgeSource(content=ACADEMY_POLICY)

crew = Crew(
    agents=[policy_agent],
    tasks=[qa_task],
    knowledge_sources=[policy_source],   # Crew 전체가 공유
)
```

Knowledge는 **두 수준**에 붙일 수 있습니다.

```mermaid
flowchart TB
    CK["Crew knowledge_sources<br/>모든 에이전트 공유"] --> A1["Agent 1"]
    CK --> A2["Agent 2"]
    AK["Agent knowledge_sources<br/>해당 에이전트 전용"] --> A2
```

| 지식 소스 | 용도 |
|---|---|
| `StringKnowledgeSource` | 코드 안의 문자열 |
| `TextFileKnowledgeSource` | `.txt` 파일 |
| `PDFKnowledgeSource` | PDF 문서 |
| `CSVKnowledgeSource`, `ExcelKnowledgeSource`, `JSONKnowledgeSource` | 정형 데이터 |

> **설치**: Knowledge는 벡터 저장소가 필요하므로 `pip install "crewai[tools,chromadb]"` 로 설치합니다.
> **임베딩**: 기본은 OpenAI 임베딩입니다. 다른 공급자를 쓰려면 Crew 또는 Agent에 `embedder` 설정을 지정합니다. 설정 형식은 버전에 따라 바뀔 수 있으니 공식 문서의 Knowledge 페이지를 확인하세요.

### 8.3 방법 B — 직접 만든 검색 도구 (Agentic RAG)

RAG 수업에서 배운 **청킹 → 인덱싱 → 검색** 을 그대로 구현하고, 검색 함수를 **도구**로 감쌉니다. 이 예제는 외부 API 없이 TF-IDF를 사용합니다.

```mermaid
flowchart LR
    D["규정 문서"] -->|"1. 청킹<br/>조항 단위"| C["청크 목록"]
    C -->|"2. 인덱싱<br/>TF-IDF 벡터"| I[("행렬")]
    Q["질문"] -->|"3. 벡터화"| QV["질문 벡터"]
    QV -->|"4. 코사인 유사도"| I
    I -->|"5. Top-k"| R["관련 조항"]
    R -->|"@tool로 감싸기"| T["학원 규정 검색 Tool"]
```

```python
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from crewai.tools import tool

chunks = [l.strip() for l in ACADEMY_POLICY.strip().splitlines() if l.strip()[:1].isdigit()]
vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3))  # 한국어도 동작
matrix = vectorizer.fit_transform(chunks)

def retrieve(query: str, k: int = 2):
    scores = cosine_similarity(vectorizer.transform([query]), matrix)[0]
    top = scores.argsort()[::-1][:k]
    return [(chunks[i], round(float(scores[i]), 3)) for i in top]

@tool("학원 규정 검색")
def search_policy(query: str) -> str:
    """학원 수강 규정(환불, 출석, 재수강, 장비, 보강)에서 질문과 관련된 조항을 검색한다."""
    return "\n".join(f"- (유사도 {s}) {doc}" for doc, s in retrieve(query))
```

복합 질문에서 에이전트가 **검색을 여러 번** 하는 모습을 관찰해 보세요.

```mermaid
sequenceDiagram
    participant U as 질문
    participant A as 규정 안내 Agent
    participant S as 규정 검색 Tool
    U->>A: 지각 6번 했고 수료 후 재수강하려는데 할인 되나요?
    A->>S: query="지각 처리 기준"
    S-->>A: 2. 출석: 지각 3회 = 결석 1회 ...
    A->>S: query="재수강 할인"
    S-->>A: 3. 재수강: 수료자 20% 할인 ...
    A-->>U: 지각 6회는 결석 2회로 처리되며,<br/>수료했다면 20% 할인 대상입니다 (2조, 3조)
```

> **실전 팁**: 실무에서는 TF-IDF 대신 임베딩 모델 + 벡터 DB(Chroma, Qdrant 등)를 쓰고, 앞서 배운 LangChain 리트리버를 그대로 도구로 감싸도 됩니다. **"검색기를 도구로 감싼다"** 는 구조는 동일합니다.

---

## 9장 Process 협업 방식 설계

> 실습: [`notebooks/05_process.ipynb`](notebooks/05_process.ipynb)

### 9.1 Sequential vs Hierarchical

```mermaid
flowchart TB
    subgraph SEQ["Sequential: 릴레이 경주"]
        direction LR
        s1["기획자<br/>Task 1"] --> s2["개발자<br/>Task 2"] --> s3["검토자<br/>Task 3"]
    end
    subgraph HIER["Hierarchical: 팀장과 팀원"]
        direction TB
        M["매니저 Agent<br/>(자동 생성)"]
        M -->|"업무 배분"| h1["기획자"]
        M -->|"업무 배분"| h2["개발자"]
        M -->|"업무 배분"| h3["검토자"]
        h1 -.->|"결과 보고"| M
        h2 -.->|"결과 보고"| M
        h3 -.->|"결과 보고"| M
    end
```

| 비교 | Sequential | Hierarchical |
|---|---|---|
| 순서 결정 | 개발자가 tasks 순서로 지정 | 매니저 LLM이 동적으로 결정 |
| Task의 agent | 필수 | 생략 가능 (매니저가 배정) |
| 필수 설정 | 없음 | `manager_llm` 또는 `manager_agent` |
| 예측 가능성 | 높음 | 낮음 |
| 토큰 비용 | 낮음 | 높음 (매니저의 계획·검토 호출) |
| 적합한 경우 | 단계가 명확한 파이프라인 | 업무 분해 자체가 필요한 열린 문제 |

### 9.2 Sequential 예제

```python
plan  = Task(description="'{topic}' 주제로 입문자 실습 과제 1개를 기획하라.",
             expected_output="과제 제목, 요구사항 3개, 입력/출력 예시", agent=planner)
solve = Task(description="기획된 과제의 모범 답안 파이썬 코드를 작성하라.",
             expected_output="주석이 포함된 파이썬 코드", agent=developer, context=[plan])
check = Task(description="과제와 답안을 검토하고 개선된 최종본을 제시하라.",
             expected_output="검토 의견 + 최종 과제 + 최종 코드",
             agent=reviewer, context=[plan, solve])

seq_crew = Crew(agents=[planner, developer, reviewer],
                tasks=[plan, solve, check], process=Process.sequential)
```

### 9.3 Hierarchical 예제

```python
big_task = Task(
    description="'{topic}' 주제로 실습 과제를 기획하고, 모범 답안을 작성하고, 품질 검토까지 마친 최종본을 만들어라.",
    expected_output="최종 과제 설명 + 모범 답안 코드 + 검토 요약",
    # agent 생략 → 매니저가 배정
)

hier_crew = Crew(
    agents=[planner, developer, reviewer],
    tasks=[big_task],
    process=Process.hierarchical,
    manager_llm=llm,     # 필수
)
```

매니저 내부 동작을 시퀀스로 보면 다음과 같습니다.

```mermaid
sequenceDiagram
    participant M as 매니저
    participant P as 기획자
    participant D as 개발자
    participant R as 검토자
    M->>M: 업무 분석 및 분해
    M->>P: 과제 기획을 맡긴다
    P-->>M: 과제 초안
    M->>D: 이 과제의 답안 코드를 작성해 달라
    D-->>M: 코드
    M->>R: 과제와 코드를 검토해 달라
    R-->>M: 검토 의견
    M->>M: 결과 종합
    M-->>M: Final Answer
```

> **LangGraph와 비교**: LangGraph의 **Supervisor 패턴**과 같은 아이디어입니다. LangGraph에서는 supervisor 노드와 라우팅을 직접 그렸다면, CrewAI에서는 `process=Process.hierarchical` 한 줄입니다.

### 9.4 위임(Delegation)

`allow_delegation=True` 를 주면 에이전트에게 **"동료에게 일 맡기기"**, **"동료에게 질문하기"** 도구가 자동으로 추가됩니다.

```mermaid
flowchart LR
    L["수석 강사<br/>allow_delegation=True"] -->|"Delegate work"| D["개발자"]
    L -->|"Ask question"| D
    D -->|"결과 / 답변"| L
```

```python
lead = Agent(
    role="수석 강사",
    goal="수강생 질문에 최고의 답을 준다",
    backstory="모르는 세부 사항은 전문가 동료에게 물어본다.",
    allow_delegation=True,
    llm=llm,
)
```

> **주의**: 위임을 남발하면 에이전트끼리 일을 떠넘기며 **토큰이 폭증**할 수 있습니다. 위임은 필요한 에이전트에게만 허용하세요. (기본값 False)

### 9.5 Planning — 실행 전 계획 세우기

```python
crew = Crew(agents=[...], tasks=[...], planning=True, planning_llm=llm)
```

`planning=True` 이면 Crew 실행 전 **계획 수립 에이전트**가 모든 Task에 대한 단계별 계획을 만들고, 그 계획이 각 Task 설명에 추가됩니다. (Plan-and-Execute 패턴)

---

## 10장 Flows 이벤트 기반 워크플로우

> 실습: [`notebooks/06_flows.ipynb`](notebooks/06_flows.ipynb)

### 10.1 왜 Flow가 필요한가

Crew는 **자율적**입니다. 그런데 실제 서비스에는 **반드시 지켜야 하는 순서와 규칙**이 있습니다.

- 입력 검증은 항상 먼저 (LLM에게 맡기면 안 됨)
- 조건에 따라 다른 팀으로 분기
- 결과는 반드시 저장
- 일부 단계는 LLM 없이 일반 코드로

```mermaid
flowchart LR
    subgraph FLOW["Flow: 결정적인 뼈대 (코드가 제어)"]
        direction LR
        S["입력 검증<br/>(파이썬)"] --> R{"router"}
        R -->|"A"| C1["Crew A<br/>(자율)"]
        R -->|"B"| C2["Crew B<br/>(자율)"]
        C1 --> SV["저장<br/>(파이썬)"]
        C2 --> SV
    end
```

> **핵심 공식**: **Flow = 제어(Control)**, **Crew = 자율(Autonomy)**. 필요한 곳에만 자율성을 주는 것이 실전 설계의 핵심입니다.

### 10.2 LangGraph와 대응 관계

| LangGraph | CrewAI Flow | 설명 |
|---|---|---|
| `StateGraph(State)` | `class MyFlow(Flow[State])` | 상태를 가진 워크플로우 |
| `State` (TypedDict) | Pydantic `BaseModel` | 공유 상태 → `self.state` |
| `add_node` | 메서드 정의 | 각 단계 |
| `set_entry_point` | `@start()` | 시작 단계 |
| `add_edge(a, b)` | `@listen(a)` | a가 끝나면 b 실행 |
| `add_conditional_edges` | `@router(a)` + `@listen("라벨")` | 조건 분기 |
| 여러 노드 → 하나 | `@listen(and_(a, b))` / `or_(a, b)` | 합류 |
| `graph.invoke(input)` | `flow.kickoff(inputs=...)` | 실행 |
| `get_graph().draw_mermaid()` | `flow.plot()` | 시각화 |

### 10.3 데코레이터 4종

```mermaid
flowchart TB
    ST["@start()<br/>Flow 시작점"] --> L1["@listen(start_method)<br/>앞 단계 완료 시 실행"]
    L1 --> RT{"@router(method)<br/>문자열 라벨 반환"}
    RT -->|"'easy'"| E["@listen('easy')"]
    RT -->|"'hard'"| H["@listen('hard')"]
    E --> J["@listen(or_(E, H))<br/>둘 중 하나 완료 시"]
    H --> J
```

### 10.4 첫 번째 Flow

```python
from pydantic import BaseModel
from crewai.flow.flow import Flow, start, listen

class NoteState(BaseModel):
    topic: str = ""
    outline: str = ""
    note: str = ""

class StudyNoteFlow(Flow[NoteState]):

    @start()
    def make_outline(self):
        self.state.outline = llm.call(f"'{self.state.topic}' 학습 노트의 목차 3개만 써줘")
        return self.state.outline

    @listen(make_outline)
    def write_note(self, outline):     # 이전 단계의 반환값이 인자로 전달됨
        self.state.note = llm.call(f"다음 목차로 학습 노트를 써줘:\n{outline}")
        return self.state.note

flow = StudyNoteFlow()
result = await flow.kickoff_async(inputs={"topic": "파이썬 함수"})   # Colab
# result = flow.kickoff(inputs={"topic": "파이썬 함수"})           # 일반 .py 스크립트
```

> **Colab 주의**: 노트북에는 이미 이벤트 루프가 돌고 있습니다. Flow는 노트북에서 `await flow.kickoff_async(...)` 로 실행하세요.
> `inputs` 의 키는 **상태 모델의 필드**에 자동으로 채워집니다. `llm.call()` 은 Agent 없이 LLM을 직접 호출하는 가장 가벼운 방법입니다.

상태가 단계를 거치며 어떻게 채워지는지 보면 다음과 같습니다.

```mermaid
stateDiagram-v2
    direction LR
    state "시작" as S0
    state "목차 완료" as S1
    state "본문 완료" as S2
    [*] --> S0: kickoff(inputs)
    S0 --> S1: make_outline
    S1 --> S2: write_note
    S2 --> [*]
    note right of S0
        topic = 파이썬 함수
        outline = 빈 값
        note = 빈 값
    end note
    note right of S2
        topic, outline, note
        모두 채워짐
    end note
```

### 10.5 라우터로 분기하기

```python
from typing import Literal
from crewai.flow.flow import router, or_

class AdaptiveTutorFlow(Flow[LevelState]):

    @start()
    def classify(self):
        self.state.level = llm.call(
            f"입문자 질문이면 beginner, 아니면 advanced 라고 한 단어로만 답해.\n질문: {self.state.question}"
        ).strip().lower()

    @router(classify)
    def route(self) -> Literal["beginner", "advanced"]:     # Literal로 선언하면 plot에 분기가 표시됨
        return "beginner" if "beginner" in self.state.level else "advanced"

    @listen("beginner")
    def explain_easy(self):
        self.state.answer = llm.call(f"비유를 들어 쉽게 설명해줘: {self.state.question}")

    @listen("advanced")
    def explain_deep(self):
        self.state.answer = llm.call(f"내부 동작 원리 중심으로 설명해줘: {self.state.question}")

    @listen(or_(explain_easy, explain_deep))
    def finish(self):
        return self.state.answer
```

```mermaid
flowchart LR
    C["classify<br/>@start"] --> R{"route<br/>@router"}
    R -->|"beginner"| E["explain_easy"]
    R -->|"advanced"| D["explain_deep"]
    E --> F["finish<br/>or_"]
    D --> F
```

> **함정**: `@listen("reject")` 처럼 라벨을 받는 메서드의 이름을 라벨과 **똑같이(`def reject`)** 지으면, 자기 자신의 완료를 다시 듣는 무한 루프로 판단되어 Flow 생성 시 에러가 납니다. `reject_input` 처럼 다른 이름을 쓰세요.

### 10.6 Flow 시각화

```python
f.plot("adaptive_tutor_flow", show=False)   # 인터랙티브 HTML 생성, 경로 반환
```

`plot()` 은 HTML과 함께 CSS·JS 파일을 별도로 만들기 때문에, 실습 노트북에는 이를 한 파일로 합쳐 Colab 화면에 표시하는 `show_flow()` 도우미 함수를 넣어 두었습니다.

### 10.7 Flow 안에서 Crew 실행하기

```python
class CodeReviewFlow(Flow[CodeState]):

    @start()
    def validate(self):                                   # 결정적: 파이썬 코드
        self.state.is_python = "def " in self.state.code or "print(" in self.state.code

    @router(validate)
    def gate(self) -> Literal["ok", "reject"]:
        return "ok" if self.state.is_python else "reject"

    @listen("ok")
    def run_crew(self):                                   # 자율: Crew
        out = build_review_crew().kickoff(inputs={"code": self.state.code})
        self.state.result = out.raw
        return out.raw

    @listen("reject")
    def reject_input(self):
        self.state.result = "파이썬 코드가 아닌 것 같습니다."
        return self.state.result
```

```mermaid
flowchart LR
    V["validate<br/>파이썬 검사"] --> G{"gate"}
    G -->|"ok"| CR
    G -->|"reject"| RJ["reject_input<br/>안내 메시지"]
    subgraph CR["run_crew"]
        direction TB
        c1["리뷰어 Agent"] --> c2["리팩터링 Agent"]
    end
```

### 10.8 Flow의 추가 기능 (참고)

| 기능 | 설명 |
|---|---|
| `and_(a, b)` | a와 b가 **모두** 끝나야 실행 |
| `@persist` | 상태를 저장해 중단된 Flow를 재개 |
| `@human_feedback` | 사람의 승인·피드백 단계 (Human-in-the-loop) |
| `flow.usage_metrics` | Flow 안의 모든 Crew·LLM 호출 토큰 합계 |
| `kickoff_async()` | 비동기 실행 |

---

## 11장 종합 프로젝트 채용공고 기반 학습 로드맵 생성기

> 실습: [`notebooks/07_project_roadmap_flow.ipynb`](notebooks/07_project_roadmap_flow.ipynb)

### 11.1 요구사항

> 여러 채용공고를 분석해 요구 기술을 집계하고, 학습자가 이미 아는 기술과 비교해 **부족한 기술(gap)** 을 찾은 뒤, gap의 크기에 따라 **기초 트랙** 또는 **심화 트랙** 로드맵을 생성하고 파일로 저장한다.

| 배운 내용 | 프로젝트에서 사용하는 곳 |
|---|---|
| Agent 단독 실행 + 구조화 출력 | 채용공고에서 기술 집계 (`response_format=SkillReport`) |
| 파이썬 로직 | gap 계산 (LLM 불필요) |
| Router | gap 개수로 트랙 분기 |
| Crew (sequential, context) | 커리큘럼 설계자 → 현업 멘토 |
| Guardrail | 주차별 표 형식 검증 |
| Flow 상태 | 전 단계 데이터 공유 |

### 11.2 아키텍처

```mermaid
flowchart TB
    IN["inputs<br/>채용공고 3건 + 학습자 프로필"] --> E
    subgraph FLOW["RoadmapFlow"]
        E["extract_skills<br/>Agent + SkillReport 구조화 출력"] --> G["find_gaps<br/>파이썬: 아는 기술 제외"]
        G --> R{"choose_track<br/>gap 5개 이상?"}
        R -->|"foundation"| F1["design_foundation"]
        R -->|"advanced"| F2["design_advanced"]
        subgraph CREW["로드맵 Crew"]
            direction LR
            D1["커리큘럼 설계자<br/>초안"] -->|"context"| D2["현업 멘토<br/>검토 + 가드레일"]
        end
        F1 --> CREW
        F2 --> CREW
        CREW --> S["save<br/>output/learning_roadmap.md"]
    end
```

### 11.3 상태 설계

```python
class SkillDemand(BaseModel):
    skill: str = Field(description="기술 이름(표준 표기)")
    count: int = Field(description="언급된 공고 수")

class SkillReport(BaseModel):
    skills: List[SkillDemand]

class RoadmapState(BaseModel):
    job_posts: List[str] = []
    known_skills: List[str] = []
    weekly_hours: int = 10
    target: str = ""
    demand: List[SkillDemand] = []
    gaps: List[str] = []
    track: str = ""
    roadmap: str = ""
```

```mermaid
flowchart LR
    subgraph inp["입력으로 채워짐"]
        a1["job_posts"]
        a2["known_skills"]
        a3["weekly_hours"]
        a4["target"]
    end
    subgraph steps["단계별로 채워짐"]
        b1["demand ← extract_skills"]
        b2["gaps ← find_gaps"]
        b3["track ← choose_track"]
        b4["roadmap ← design_*"]
    end
    inp --> steps
```

### 11.4 핵심 코드

**(1) 가드레일** — 최소 4주 이상의 주차별 표인지 검증

```python
def has_weekly_plan(result: TaskOutput) -> Tuple[bool, Any]:
    text = result.raw
    weeks = sum(1 for w in range(1, 13) if f"{w}주" in text)
    if weeks < 4:
        return (False, "주차별(1주, 2주, ...) 계획이 최소 4주 이상 포함되어야 합니다.")
    if "|" not in text:
        return (False, "주차별 계획을 마크다운 표로 작성하세요.")
    return (True, text)
```

**(2) Flow 본체**

```python
class RoadmapFlow(Flow[RoadmapState]):

    @start()
    def extract_skills(self):
        posts = "\n".join(self.state.job_posts)
        out = analyst.kickoff(f"다음 채용공고들에서 기술별 언급 공고 수를 집계해줘:\n{posts}",
                              response_format=SkillReport)
        self.state.demand = sorted(out.pydantic.skills, key=lambda s: -s.count)

    @listen(extract_skills)
    def find_gaps(self):
        known = {k.lower() for k in self.state.known_skills}
        self.state.gaps = [s.skill for s in self.state.demand if s.skill.lower() not in known]

    @router(find_gaps)
    def choose_track(self) -> Literal["foundation", "advanced"]:
        self.state.track = "foundation" if len(self.state.gaps) >= 5 else "advanced"
        return self.state.track

    @listen("foundation")
    def design_foundation(self):
        self._design()

    @listen("advanced")
    def design_advanced(self):
        self._design()

    @listen(or_(design_foundation, design_advanced))
    def save(self):
        ...
```

**(3) 실행**

```python
flow = RoadmapFlow()
path = await flow.kickoff_async(inputs={
    "job_posts": JOB_POSTS,
    "known_skills": ["Python", "Git"],
    "weekly_hours": 10,
    "target": "AI 서비스 개발자",
})
```

### 11.5 설계 포인트 돌아보기

```mermaid
quadrantChart
    title 단계별 LLM 의존도와 예측 가능성
    x-axis "낮은 LLM 의존" --> "높은 LLM 의존"
    y-axis "낮은 예측 가능성" --> "높은 예측 가능성"
    quadrant-1 "구조화로 통제"
    quadrant-2 "코드로 처리"
    quadrant-3 "검토 필요"
    quadrant-4 "가드레일 필수"
    "find_gaps": [0.1, 0.95]
    "choose_track": [0.15, 0.9]
    "save": [0.05, 0.98]
    "extract_skills": [0.6, 0.7]
    "로드맵 Crew": [0.9, 0.35]
```

- **계산·분기·저장은 코드로** — 비용 0, 100% 재현
- **추출은 구조화 출력으로** — LLM을 쓰되 형식을 강제
- **창의적인 설계는 Crew로** — 대신 가드레일로 최소 품질 보장

### 11.6 확장 과제

1. 학습자 프로필을 바꿔 `advanced` 트랙이 선택되게 해 보세요.
2. 8장의 검색 도구처럼 **학원 강의 카탈로그 검색 도구**를 만들어 설계자에게 연결하세요. ("우리 학원 강의로 로드맵 구성")
3. 최종 로드맵을 `output_pydantic` 으로 구조화해 CSV로 저장해 보세요.
4. `@human_feedback` 을 사용해 저장 전 강사 승인 단계를 추가해 보세요.

---

## 12장 운영 팁과 모범 사례

### 12.1 비용 관리

```mermaid
flowchart LR
    C["토큰 비용"] --> C1["에이전트 수<br/>필요한 만큼만"]
    C --> C2["Process<br/>hierarchical은 비쌈"]
    C --> C3["max_iter<br/>무한 루프 방지"]
    C --> C4["도구 반환값<br/>짧게"]
    C --> C5["모델 분리<br/>단순 작업은 저렴한 모델"]
```

| 습관 | 방법 |
|---|---|
| 실행마다 사용량 확인 | `result.token_usage`, `flow.usage_metrics` |
| 반복 상한 설정 | `max_iter`, `max_execution_time`, `max_rpm` |
| 결정적 단계는 코드로 | Flow에서 LLM 없이 처리 |
| 개발 중에는 작은 입력 | 짧은 문서, 적은 문항 수로 먼저 테스트 |

### 12.2 디버깅 체크리스트

| 증상 | 원인 후보 | 해결 |
|---|---|---|
| 에이전트가 도구를 안 씀 | docstring이 모호, backstory에 지시 없음 | 도구 설명 구체화, "반드시 도구로 확인" 규칙 추가 |
| 같은 도구를 계속 호출 | 도구 결과가 불명확 | 실패 시 이유와 가능한 값을 반환 |
| 결과 형식이 매번 다름 | expected_output이 모호 | 형식·분량 명시, `output_pydantic`, 가드레일 |
| 엉뚱한 답(환각) | 근거 자료 없음 | Knowledge 또는 검색 도구 연결, "모르면 모른다고" 규칙 |
| 너무 느리고 비쌈 | hierarchical, 위임 남발 | sequential로 전환, 위임 제한 |
| Flow에서 asyncio 에러 | 노트북 이벤트 루프 충돌 | `await flow.kickoff_async()` 사용 |

### 12.3 설계 원칙 요약

```mermaid
flowchart TB
    P1["1. 단순하게 시작<br/>에이전트 1~2명, sequential"] --> P2["2. 역할을 명확히<br/>한 에이전트 = 한 전문성"]
    P2 --> P3["3. 완료 기준을 명시<br/>expected_output + 가드레일"]
    P3 --> P4["4. 근거를 연결<br/>도구 · Knowledge"]
    P4 --> P5["5. 제어는 Flow로<br/>자율은 꼭 필요한 곳에만"]
    P5 --> P6["6. 측정하며 개선<br/>토큰 · 품질 · 실패 사례"]
```

### 12.4 언제 CrewAI를, 언제 LangGraph를?

```mermaid
flowchart TB
    Q1{"업무가 역할 분담으로<br/>자연스럽게 나뉘는가?"}
    Q1 -->|"예"| Q2{"세밀한 상태 전이 제어가<br/>핵심 요구사항인가?"}
    Q1 -->|"아니오"| LG["LangGraph 또는<br/>단일 에이전트"]
    Q2 -->|"아니오"| CA["CrewAI Crew"]
    Q2 -->|"예, 일부 구간만"| CF["CrewAI Flow + Crew"]
    Q2 -->|"예, 전체적으로"| LG2["LangGraph"]
```

---

## 13장 정리 퀴즈와 과제

### 13.1 핵심 요약

```mermaid
flowchart LR
    A["Agent<br/>누가"] --> T["Task<br/>무엇을"]
    T --> C["Crew<br/>함께"]
    C --> P["Process<br/>어떻게 협업"]
    TL["Tool<br/>무엇으로"] --> A
    K["Knowledge<br/>무엇을 근거로"] --> A
    C --> F["Flow<br/>어떤 흐름 속에서"]
```

### 13.2 확인 퀴즈

<details>
<summary><b>Q1.</b> Agent의 role, goal, backstory는 내부적으로 무엇으로 변환되는가?</summary>

**시스템 프롬프트**. 그래서 프롬프트 엔지니어링 원칙(구체성, 행동 규칙 명시)이 그대로 적용된다.
</details>

<details>
<summary><b>Q2.</b> 도구를 만들 때 LLM이 도구 선택에 가장 크게 참고하는 것은?</summary>

**도구 이름과 docstring(description)**. LLM은 코드를 보지 않고 설명만 보고 도구를 선택한다.
</details>

<details>
<summary><b>Q3.</b> Task의 context 파라미터의 역할은?</summary>

지정한 선행 Task들의 **출력을 현재 Task의 입력으로 전달**한다. sequential에서는 생략 시 바로 앞 Task의 출력이 전달된다.
</details>

<details>
<summary><b>Q4.</b> 함수형 가드레일의 반환 형식과 실패 시 동작은?</summary>

`(True, 결과)` 또는 `(False, 에러 메시지)` 튜플. 실패하면 에러 메시지가 에이전트에게 피드백되어 `guardrail_max_retries` 횟수까지 재작성한다.
</details>

<details>
<summary><b>Q5.</b> Hierarchical Process에서 반드시 지정해야 하는 것은?</summary>

`manager_llm` (또는 직접 만든 `manager_agent`). Task에 agent를 지정하지 않으면 매니저가 배정한다.
</details>

<details>
<summary><b>Q6.</b> Knowledge와 검색 도구 방식(Agentic RAG)의 가장 큰 차이는?</summary>

Knowledge는 **매 실행마다 자동 검색**해 프롬프트에 주입하고, 검색 도구 방식은 **에이전트가 검색 시점과 쿼리를 스스로 결정**하며 여러 번 검색할 수 있다.
</details>

<details>
<summary><b>Q7.</b> LangGraph의 add_conditional_edges에 대응하는 Flow 기능은?</summary>

`@router(메서드)` 가 문자열 라벨을 반환하고, `@listen("라벨")` 메서드가 해당 분기를 처리한다.
</details>

<details>
<summary><b>Q8.</b> Colab에서 Flow를 실행할 때 kickoff 대신 무엇을 써야 하는가? 그 이유는?</summary>

`await flow.kickoff_async(...)`. 노트북에는 이미 이벤트 루프가 실행 중이라 내부에서 새 루프를 만드는 동기 실행과 충돌할 수 있다.
</details>

### 13.3 과제

| 난이도 | 과제 |
|---|---|
| 기초 | 4장의 Crew에 편집자 에이전트를 추가하고, 결과를 `output_file` 로 저장하라. |
| 기초 | 퀴즈 Task에 "보기가 정확히 4개인지" 검사하는 가드레일을 작성하라. |
| 중급 | 자기 학원(또는 회사)의 FAQ 문서로 Knowledge 기반 상담 Crew를 만들고, 규정에 없는 질문에 환각 없이 답하는지 테스트하라. |
| 중급 | 같은 업무를 sequential / hierarchical로 각각 실행하고 결과 품질과 토큰 사용량을 비교하는 보고서를 작성하라. |
| 심화 | 11장 프로젝트에 강의 카탈로그 검색 도구와 `@human_feedback` 승인 단계를 추가하라. |
| 심화 | 같은 기능(리서치 → 작성 → 검토)을 LangGraph와 CrewAI로 각각 구현하고 코드량·제어성·비용을 비교하라. |

---

## 부록 트러블슈팅

| 증상 | 해결 |
|---|---|
| `pip install` 후 import 에러 | **런타임 → 세션 다시 시작** 후 설치 셀을 건너뛰고 실행 |
| `OPENAI_API_KEY` 관련 인증 에러 | Colab Secrets에 키 등록 + **노트북 액세스** 토글 켜기 |
| 모델을 찾을 수 없다는 에러 | `MODEL` 을 공급자 모델 목록에 있는 ID로 교체 |
| Gemini 사용 시 공급자 에러 | `pip install "crewai[google-genai]"` 후 `GEMINI_API_KEY` 설정 |
| Knowledge 사용 시 벡터 DB 관련 에러 | `pip install "crewai[tools,chromadb]"` |
| Knowledge 사용 시 임베딩 인증 에러 | 기본 임베딩은 OpenAI. OpenAI 키를 설정하거나 `embedder` 설정 |
| `asyncio.run() cannot be called from a running event loop` | 노트북에서는 `await flow.kickoff_async(...)` |
| Flow 생성 시 `references the handler name` 에러 | 라벨과 같은 이름의 메서드를 다른 이름으로 변경 |
| `RateLimitError` | `max_rpm` 설정, 잠시 후 재실행, 저렴한 모델로 개발 |
| 실행이 끝나지 않음 | `max_iter`, `max_execution_time` 설정, `verbose=True` 로 반복 지점 확인 |

### 참고 자료

- CrewAI 공식 문서: <https://docs.crewai.com>
- CrewAI GitHub: <https://github.com/crewAIInc/crewAI>
- CrewAI 변경 이력(버전별 변경 사항): <https://docs.crewai.com/en/changelog>

### 저장소 구조

```text
crewai-lecture/
├── CrewAI_강의교안.md                  # 본 교안
└── notebooks/
    ├── 01_first_crew.ipynb             # 4장
    ├── 02_agent_task_deep_dive.ipynb   # 5~6장
    ├── 03_tools.ipynb                  # 7장
    ├── 04_rag_knowledge.ipynb          # 8장
    ├── 05_process.ipynb                # 9장
    ├── 06_flows.ipynb                  # 10장
    └── 07_project_roadmap_flow.ipynb   # 11장
```
