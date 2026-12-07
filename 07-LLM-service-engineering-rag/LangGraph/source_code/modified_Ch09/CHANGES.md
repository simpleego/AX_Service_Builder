# Ch09 (MCP) — Colab 수정 내역

점검 기준: 2026-12-07, 최신 패키지(**mcp 2.3.0**, llama-index-core 0.14, llama-index-tools-mcp 0.7)를 설치해 직접 실행했습니다.
최소 서버와 날씨 서버를 띄운 뒤 `list_tools.py`로 도구 목록을 받고, 실제 도구 호출까지 성공하는 것을 확인했습니다.

## 반드시 고쳐야 했던 오류
| 파일 | 문제 | 수정 |
|---|---|---|
| server.py, document_search/server.py, weather/weather-server.py | `pip install mcp`를 하면 2.x가 설치되는데, 2.x에서는 `from mcp.server.fastmcp import FastMCP`가 **ModuleNotFoundError**로 실패함(FastMCP → MCPServer로 이름 변경) | `from mcp.server.mcpserver import MCPServer`, `mcp = MCPServer("...")`로 변경. host/port는 `mcp.run(transport="sse", host="127.0.0.1", port=8000)`으로 전달 |

## 안정성 개선
- **weather-server.py**
  - 서버 시작 전에 하는 시연 호출이 실패하면(키 미설정·네트워크 오류) 서버가 아예 뜨지 않음 → try/except로 감싸서 서버는 계속 시작
  - `datetime.utcnow()`(Python 3.12부터 deprecated) → `datetime.now(timezone.utc)`
  - 도시를 못 찾거나 키가 틀렸을 때 `KeyError`/`IndexError` 대신 이유를 담은 메시지를 돌려주도록 처리, 도구 함수에도 예외 처리 추가
  - 내일 예보 목록이 비었을 때 `IndexError` 방지
- **document_search/server.py**: 실행 위치(cwd)와 상관없이 파일 옆의 `llamaindex_docs`, `github_docs`를 읽도록 경로 고정
- client.py, list_tools.py, weather-client.py, decorater_sample.py: 수정 없이 그대로 동작(복사본)

## Colab에서 실행하기
Colab에는 터미널이 없어서 "터미널 1에서 서버, 터미널 2에서 클라이언트" 방식을 그대로 쓸 수 없습니다.
**`ch09_colab_실행.ipynb`** 를 Colab에서 열면 다음을 자동으로 처리합니다.
1. 패키지 설치(PDF를 읽는 데 필요한 `llama-index-readers-file`, `pypdf` 포함)
2. 키 설정(`OPENAI_API_KEY`, `WEATHER_API_KEY`)
3. 문서 검색용 PDF를 공개 저장소에서 내려받기
4. 수정된 .py 파일을 `%%writefile`로 생성
5. 서버를 백그라운드로 띄우고 포트가 열리면 클라이언트 실행, 끝나면 서버 종료

로컬 PC에서는 `pip install -r requirements.txt` 후 기존처럼 터미널 2개로 실행하면 됩니다.

## 참고
- 모델 `gpt-4o-mini`는 지금은 동작하지만 OpenAI가 **2027-01-14 종료 예정**이라고 공지했습니다. 그 뒤에는 client/server의 모델명을 바꿔야 합니다.
- SSE 전송 방식은 MCP 표준에서 Streamable HTTP로 대체되는 추세지만 mcp 2.x에서도 지원하므로 책의 구조(`/sse`)를 그대로 유지했습니다.
- 원본 Ch09 폴더의 `.env`(API 키 파일)는 복사하지 않았습니다.
