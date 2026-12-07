# Ch05 (CrewAI) — Colab 수정 내역

점검 기준: 2026-12-07, 최신 crewai / crewai-tools **1.15.50**을 설치해 모든 셀을 실행해 봤습니다.
OpenAI·Serper 실제 호출(네트워크)과 PDF 파일 경로를 뺀 나머지 셀은 오류 없이 통과했습니다. 수정한 곳은 `# [Colab 수정]` 주석으로 표시했고, 출력 결과는 지웠습니다(원본 노트북 2MB 중 대부분이 출력).

| 위치 | 문제 | 수정 |
|---|---|---|
| 설치 셀 | `crewai_tools`만 설치하면 RagTool(chromadb)·Knowledge(qdrant) 실행에 필요한 extra가 빠짐. yfinance는 노트북 뒤쪽에서야 설치함 | `crewai crewai-tools "crewai[chromadb,qdrant]" yfinance python-dotenv`를 한 번에 설치 |
| (추가) 키 설정 셀 | Colab에는 `.env`가 없음 | 🔑 보안 비밀 → 환경변수 → 입력 순으로 `OPENAI_API_KEY`, `SERPER_API_KEY` 설정 |
| (추가) 데이터 준비 셀 | Colab에 `knowledge/` 폴더(KB 주택시장 리뷰 PDF)가 없어 `FileNotFoundError` | 공개 저장소(github.com/ai-agent-kr/agent-tutorial)를 clone해서 `/content/knowledge`로 복사. macOS에서 만든 한글 파일명(NFD)을 NFC로 정규화 |
| RagTool `config` | 현재 RagTool 설정은 `embedding_model`, `vectordb` 두 키만 받습니다. `chunker`는 오류 없이 **무시**됨 | `chunker`는 주석 처리하고 이유를 적어 둠 |
| 투자 추천 Task | `ouput_file=` 오타. 오류 없이 무시되어 **파일이 저장되지 않음** | `output_file=`로 수정 |
| 메모리 확인 셀 | 최신 CrewAI는 메모리를 통합 `Memory`(LanceDB, `CREWAI_STORAGE_DIR/memory`)로 바꿨습니다. ChromaDB `long_term_memory`를 열어도 내용이 없음 | 저장 폴더 구조를 출력하도록 변경 |
| `crewai.utilities.paths` | deprecated(→ `crewai_core.paths`) | `crewai_core.paths` 우선 import, 구버전이면 예전 경로 사용 |
| Knowledge 저장소 확인 셀 | Knowledge 기본 저장소가 ChromaDB → Qdrant로 바뀜 | 저장 폴더 목록을 출력하도록 변경 |

## 그대로 둔 것 (참고)
- `llm="gpt-4o"`, `manager_llm="gpt-4o"`: 지금은 동작합니다. 다만 OpenAI가 **2027-01-14 종료 예정**이라고 공지했으니, 그 뒤에는 현재 제공되는 모델명으로 바꿔야 합니다.
- Agent 생성 때 나오는 `function_calling_llm is deprecated` 경고는 CrewAI 내부에서 나는 것이라 실행에는 영향이 없습니다.
- `5.11 CLI로 Flow 프로젝트 생성` 셀은 터미널용 설명이라 Colab에서는 실행하지 않습니다.

## 실행 방법
설치 셀 실행 → (세션 다시 시작 안내가 나오면 다시 시작) → 키 설정 셀 → 데이터 준비 셀 → 나머지를 순서대로 실행
