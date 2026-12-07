# LLM 서비스 엔지니어링 & RAG

LLM API를 서비스에 통합하고, 문서 기반 RAG와 도구 호출을 활용한 AI 기능을 설계·구현하는 과정을 정리한 학습 자료입니다. 교과목 계획은 **56시간(7일)** 기준입니다.

## 학습 목표

- LLM API 호출 구조와 토큰·비용 최적화 방법 이해
- LangChain을 활용한 RAG 파이프라인 구성
- 문서 청킹, 임베딩, 벡터 DB 검색 및 검색 품질 평가
- Function Calling과 Tool Use를 적용한 에이전트 설계
- SSE 기반 스트리밍 응답을 서비스에 통합
- ReAct 및 멀티 에이전트 프레임워크의 특징 비교

## 학습 자료

- [AI_에이전트_개발](https://github.com/ai-agent-kr/agent-tutorial)

| 자료 | 주요 내용 |
|---|---|
| [LLM 서비스 엔지니어링 & RAG 파이프라인](0_LLM-service-engineering-rag.md) | LLM API와 토큰 최적화, RAG 구조와 청킹, 벡터 DB, 검색 평가, Function Calling, 스트리밍, 강의 계획 및 프로젝트 안내 |
| [ReAct란?](<0_ReAct란?.md>) | 추론과 행동을 반복하며 도구를 사용하는 ReAct 에이전트 개념 |
| [멀티 에이전트 AI 프레임워크](1.%20멀티%20에이전트%20AI%20프레임워크.md) | LangGraph, CrewAI, AutoGen의 구조와 선택 기준 비교 |

- [자연어처리_참고사이트](https://wikidocs.net/book/2155)
## 실습 및 과제

`exam/` 폴더에서 기차 예매 시나리오를 활용한 예제 자료를 확인할 수 있습니다.

- [기차 예매 예제](exam/1.%20기차예매.md)
- [기차 예매 예제 1-1](exam/1-1.%20기차예매.md)

주요 과제는 검색 품질 평가 보고서와 Function Calling 도구 스키마 설계입니다. 미니 프로젝트에서는 도메인 문서를 활용한 RAG 챗봇을 만들고, 출처 표시·도구 호출·SSE 스트리밍·비용 관리 등을 다룹니다.

## 권장 학습 순서

1. 기본 문서에서 LLM API 통합, 토큰 최적화와 RAG 구성 요소를 학습합니다.
2. 청킹과 벡터 검색을 익히고, 평가 질문을 사용해 검색 품질을 비교합니다.
3. Function Calling과 스트리밍을 적용해 서비스 흐름을 완성합니다.
4. ReAct 및 멀티 에이전트 자료를 읽고 에이전트 구성 방식과 사용 목적을 비교합니다.
5. 예제 자료를 참고해 과제와 도메인 RAG 챗봇 프로젝트를 진행합니다.

## 참고 자료

- [강의 소스 코드 참고 사이트](https://github.com/ai-agent-kr/agent-tutorial)
