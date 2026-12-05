# ReAct

ReAct(Reasoning + Acting)와 펑션 콜링(Function Calling)의 원리를 비교하고, LangChain과 OpenAI를 활용해 RAG 에이전트를 구현하는 실습 자료입니다.

## 학습 내용

- ReAct의 **Thought → Action → Observation** 실행 루프 이해
- FAISS 벡터 검색을 연결한 RAG 도구 만들기
- 프롬프트 작성, 모델 출력 파싱, 에이전트 실행 루프 구현
- 구조화된 도구 호출을 사용하는 펑션 콜링 에이전트 구현
- 두 방식의 제어 흐름과 활용 상황 비교

## 실습 자료

- [ReAct와 펑션 콜링 에이전트 강의 교안](01.%20ReAct.md)

교안에는 Google Colab 기준의 환경 설정, 예제 코드, 실행 흐름 설명과 Gradio 데모가 포함되어 있습니다.

## 실습 환경 및 준비 사항

- Google Colab 또는 Python 로컬 환경
- OpenAI API 키 — 임베딩과 LLM 호출 실습에 필요
- 주요 라이브러리: `langchain`, `langchain-community`, `langchain-openai`, `faiss-cpu`, `tiktoken`, `gradio`

API 키가 없는 경우 교안의 더미 LLM 예제로 ReAct 루프의 기본 흐름을 살펴볼 수 있습니다. 더미 예제는 실제 검색이나 LLM 응답을 수행하지 않습니다.

## 핵심 비교

| 구분 | ReAct | 펑션 콜링 |
|---|---|---|
| 도구 호출 표현 | 프롬프트에 작성된 텍스트를 파싱 | 구조화된 도구 호출 데이터 사용 |
| 주요 학습 포인트 | 에이전트의 사고·행동 루프 | 안정적인 도구 연결과 실행 |
| 주의할 점 | 프롬프트 형식과 파싱 오류 관리 | 도구 스키마와 호출 결과 관리 |

자세한 설명과 코드는 [강의 교안](01.%20ReAct.md)을 참고하세요.
