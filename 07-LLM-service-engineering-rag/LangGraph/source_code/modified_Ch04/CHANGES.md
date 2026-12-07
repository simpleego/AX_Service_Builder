# Ch04 (LangGraph) — Colab 수정 내역

점검 기준: 2026-12-07, Google Colab, 최신 패키지(langgraph 1.2, langchain 1.5, langchain-openai 1.8, langchain-tavily 0.2, langchain-community 0.4, langchain-experimental 0.4)를 설치해 모든 셀을 실행해 봤습니다.
OpenAI·Tavily 실제 호출(네트워크)을 뺀 나머지 셀(import, 도구 정의, 그래프 구성·컴파일 등)은 오류 없이 통과했습니다.
수정한 곳은 노트북 안에 `# [Colab 수정]` 주석으로 표시했습니다. 출력 결과는 지웠습니다.

## 모든 노트북 공통
| 문제 | 수정 |
|---|---|
| Colab에는 `.env` 파일이 없어서 `load_dotenv()`로 키를 읽지 못함 → 인증 오류 | 맨 앞에 **0번 셀(환경 준비)** 추가. Colab 🔑 보안 비밀 → 환경변수 → `getpass` 입력 순으로 `OPENAI_API_KEY`, `TAVILY_API_KEY` 설정 |
| 일부 노트북(HITL, TIME_TRAVEL, ARCHITECTURE, PROJECT)에 패키지 설치 셀이 없음 → 새 런타임에서 `ModuleNotFoundError` | 노트북마다 필요한 패키지를 설치하는 `!pip install` 셀 추가 |
| 모델명 `gpt-4.1` 하드코딩. OpenAI가 **2027-01-14 종료 예정**이라고 공지 | `MODEL` 변수 하나로 모았습니다(현재 값 `openai:gpt-4.1`, 지금은 동작). 종료 후에는 이 값만 바꾸면 됩니다 |

## 노트북별
- **ch04_PROJECT.ipynb**
  - `plt.rcParams['font.family']='AppleGothic'`: Colab에는 이 폰트가 없어 차트의 한글이 깨짐 → Colab에서는 `fonts-nanum`을 설치해 NanumGothic을 쓰고, mac·Windows에서는 각자의 폰트를 고르도록 변경
  - `from __future__ import annotations` 제거: 노트북에서는 이후 모든 셀의 타입 힌트가 문자열로 바뀌어 State나 도구 스키마 해석이 실패할 수 있음
  - `Literal[*options]` → `Literal[tuple(options)]`: Python 3.11 이상에서만 되는 문법이라 모든 버전에서 되는 형태로 바꿈
  - `USER_AGENT` 환경변수 설정 추가(WebBaseLoader 경고 제거)
  - 참고: `langchain-experimental`·`langchain-community`는 유지보수 종료(sunset) 예정이라 DeprecationWarning이 나오지만, 현재 동작에는 문제가 없습니다
- **ch04_LANGGRAPH_ARCHITECTURE.ipynb**
  - `display(Image(...draw_mermaid_png()))`를 try/except로 감쌈: 외부 mermaid.ink API가 실패하면 **같은 셀의 워크플로 실행까지 멈추는** 문제 방지. 실패하면 mermaid 텍스트를 대신 출력
  - 라우팅 스키마 `Route.step`의 기본값 `None` 제거(필수 필드로 변경): 구조화 출력에서 값이 비어 라우팅이 실패하는 것을 막기 위함
  - `should_continue` 타입 힌트 `Literal["environment", END]`를 실제 반환값에 맞춰 `Literal["Action", END]`로 변경
- **ch04_CUSTOMIZED_STATE_AND_TIME_TRAVEL.ipynb**
  - 주석 "메시지가 6개"를 코드(`== 3`)와 맞춤
  - `to_replay`가 `None`이면 다음 셀에서 `AttributeError`가 나므로 assert로 원인을 먼저 알려주도록 함
- **ch04_TOOL_AND_MEMORY.ipynb**
  - 직접 만든 `route_tools`와 `tools_condition`을 둘 다 실행하면 분기가 중복 등록된다는 안내 주석 추가(오류는 아님, 코드는 그대로)
- **ch04_STATE_NODE_EDGE.ipynb, ch04_HUMAN_IN_THE_LOOP.ipynb**: 공통 수정만 적용

## 실행 방법
1. Colab에서 노트북 열기 → 2. 0번 셀 두 개 실행 → 3. 위에서부터 순서대로 실행
- `input()` 반복 셀은 `q`를 입력해 끝냅니다.
- PROJECT의 PythonREPL은 LLM이 만든 코드를 실제로 실행하므로 Colab처럼 격리된 환경에서만 실행하세요.
