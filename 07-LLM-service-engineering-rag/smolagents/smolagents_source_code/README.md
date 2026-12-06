# smolagents 강의자료 — 코드로 생각하는 에이전트

AI 입문 개발자를 위한 4시간 과정입니다. LLM·RAG·ReAct·함수 호출·LangGraph·CrewAI는
이미 학습했다고 가정하고, smolagents와 **연결하는 지점**에 집중합니다.

## 무엇이 들어 있나

| 파일 | 설명 |
|---|---|
| `smolagents_강의교안.md` | 전체 이론 + Mermaid 다이어그램 + 코드 + 과제 (본문) |
| `notebooks/01_첫_에이전트.ipynb` | 설치, 모델 연결, 12줄 에이전트 |
| `notebooks/02_도구_설계.ipynb` | docstring 3원칙, 입도, 도구 4종 |
| `notebooks/03_에이전트_루프_해부.ipynb` | memory.steps, max_steps, planning, 가드레일 |
| `notebooks/04_두_가지_에이전트.ipynb` | CodeAgent vs ToolCallingAgent 실측 비교 |
| `notebooks/05_멀티에이전트.ipynb` | managed_agents, supervisor, pipeline |
| `notebooks/06_RAG_하이브리드.ipynb` | RAG 3수준 + hit@k/MRR 평가 |
| `notebooks/07_보안_배포.ipynb` | import 차단, 실행기, GradioUI |
| `src/lab.py` | 공용 헬퍼(한글 폰트, 대본 모델, 다이어그램) |
| `src/capstone_app.py` | 캡스톤 배포 예시(GradioUI) |
| `src/requirements.txt` | 의존성 |

## Colab에서 여는 방법

1. [colab.research.google.com](https://colab.research.google.com) 접속
2. `파일 → 노트북 업로드`로 `notebooks/` 안의 `.ipynb` 선택
3. 위에서부터 실행 (`런타임 → 모두 실행`)

각 노트북의 첫 셀이 `smolagents==1.26.0`을 설치하고, 두 번째 셀이 `lab.py`를 작성합니다.
별도 파일 업로드는 필요 없습니다.

### API 키 넣기 (선택)

키가 없어도 모든 노트북이 끝까지 실행됩니다. 실제 LLM으로 돌려 보려면:

1. 왼쪽 열쇠 아이콘(Secrets) 클릭
2. `HF_TOKEN` 또는 `OPENAI_API_KEY` 추가, 노트북 액세스 허용
3. 런타임 재시작 후 처음부터 실행

`lab.py`는 `HF_TOKEN` → `OPENAI_API_KEY` → 대본 모델 순으로 자동 선택합니다.
어떤 모델을 쓰는지는 각 노트북이 출력합니다.

## 실행 환경

| 항목 | 값 |
|---|---|
| Python | 3.10 이상 (Colab 기본) |
| smolagents | 1.26.0 (고정) |
| 추가 패키지 | pandas, matplotlib, scikit-learn |

로컬에서 돌리려면:

```bash
pip install -r src/requirements.txt
jupyter lab
```

## 대본 모델(ScriptedCodeModel)이란

API 키 없이 실습하기 위한 장치입니다. 모델이 생성할 코드를 미리 정해 두고,
**에이전트의 루프·메모리·도구 호출·실행기·가드레일은 실제 그대로** 동작하게 합니다.
"모델은 교체 가능한 부품"이라는 이 과정의 메시지를 실행 환경으로 보여 주는 셈입니다.

실제 모델로 바꾸는 것은 한 줄입니다.

```python
model = lab.make_model()                    # 대본 모델
model = lab.make_model(verbose=False)       # 키가 있으면 실제 모델
```

## 학습 순서

```mermaid
flowchart LR
    A["01 첫 에이전트"] --> B["02 도구 설계"] --> C["03 루프 해부"]
    C --> D["04 두 가지 에이전트"]
    D --> E["05 멀티에이전트"]
    E --> F["06 RAG 하이브리드"]
    F --> G["07 보안·배포"]
    G --> H["캡스톤"]
```

## 라이선스·출처

예제 코드는 교육 목적으로 자유롭게 사용하세요. API 사용법은
[smolagents 공식 문서](https://huggingface.co/docs/smolagents/main/guided_tour)를 기준으로
2026년 12월 기준 1.26.0에서 직접 실행해 검증했습니다.
