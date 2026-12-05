# 3장. ReAct와 펑션 콜링 에이전트

> **AI 입문 개발자를 위한 3시간 30분 실습 교안**
> 대상: 파이썬 기초 문법을 아는 주니어 개발자 · 비전공 전환자
> 선수 지식: 변수·함수·리스트·딕셔너리, `pip` 사용 경험 (LLM 경험은 없어도 됩니다)

| 항목 | 내용 |
|---|---|
| 학습 형태 | 강의 40% + 실습 60% (2인 1조 권장) |
| 최종 산출물 | ① ReAct 방식 RAG 에이전트 ② 펑션 콜링 에이전트 ③ 두 에이전트의 웹 데모 |
| 준비물 | OpenAI API 키, 웹 브라우저(코랩) 또는 노트북(VSCode) |
| 예상 API 비용 | 1인당 1,000원 이내 (`text-embedding-3-small` + `gpt-4.1-mini` 기준) |

---

## 0. 이 장에서 만드는 것

"반품은 며칠 이내인가요? 그리고 3만원짜리 상품 2개를 사면 배송비 포함 얼마인가요?"

이 질문 하나에 답하려면 **문서 검색**과 **계산**이라는 두 가지 일이 필요합니다. 2장까지 만든 RAG는 검색을 한 번만 하고 끝났습니다. 3장에서는 LLM이 **스스로 도구를 골라 여러 번 시도하는** 구조를 만듭니다.

```
👤 반품은 며칠 이내인가요? 3만원짜리 2개면 배송비 포함 얼마죠?

🤖 (1) 반품 규정을 먼저 확인하겠습니다.
   → search_docs("반품 기간")
   ← [D01] 반품 규정: 수령 후 7일 이내...

🤖 (2) 이제 금액을 계산하겠습니다.
   → calculate("30000 * 2")
   ← 60000

🤖 반품은 수령 후 7일 이내에 가능합니다[D01].
   2개 구매 시 60,000원이고, 3만원 이상이므로 배송비는 무료입니다[D04].
```

### 학습 목표

이 장을 마치면 다음을 **말로 설명할 수 있고, 코드로 만들 수 있습니다.**

1. ReAct의 세 요소(Thought · Action · Observation)가 왜 그 순서인지 설명한다.
2. 벡터 검색을 "가장 가까운 이웃 찾기"로 구현한다.
3. LLM의 자유 텍스트 출력을 정규식으로 파싱해 도구 호출로 바꾼다.
4. 펑션 콜링의 `tool_calls` → `role="tool"` 왕복 구조를 구현한다.
5. 두 방식 중 무엇을 언제 쓸지 근거를 들어 고른다.

### 왜 이 장이 중요한가

LLM 단독 → RAG → 에이전트로 갈수록 **지식의 범위**가 넓어집니다. 2장의 RAG는 "문서를 프롬프트에 넣는" 기술이었고, 3장의 에이전트는 "**무엇을 넣을지 스스로 결정하는**" 기술입니다.

![LLM 애플리케이션의 3단계](assets/fig01_llm_stages.svg)

*그림 1. 같은 LLM이라도 무엇을 붙이느냐에 따라 할 수 있는 일이 달라진다.*

### 시간 배분

| 구간 | 내용 | 시간 |
|---|---|---|
| 3.1 | 환경 구축 | 20분 |
| 3.2 | ReAct RAG 에이전트 | 100분 |
| — 휴식 — | | 10분 |
| 3.3 | 펑션 콜링 에이전트 | 55분 |
| 3.4 | 비교·정리·연습문제 | 25분 |

> **강사 팁.** 3.2는 코드가 길어서 중간에 지치기 쉽습니다. 3.2.4(도구)와 3.2.8(루프)에서 "지금 우리가 만든 게 무엇인지"를 그림 9로 계속 되돌아가 확인시켜 주세요.

---

## 3.1 실습 환경 구축하기

### 3.1.1 프로젝트 폴더 생성하기

폴더 구조는 **나중에 코드를 찾기 쉽게** 만드는 것이 전부입니다. 이 장에서는 다음 구조를 씁니다.

```
nuri-agent/
├── .env                  ← API 키 (절대 깃에 올리지 않는다)
├── requirements.txt
├── data/
│   ├── docs.json         ← 사내 문서 12건
│   └── orders.csv        ← 주문 8건 (가상 DB)
├── nuri_agent.py         ← 에이전트 본체 (도구 + 프롬프트 + 루프)
└── app.py                ← 웹 데모
```

터미널에서 아래를 실행합니다.

```bash
mkdir nuri-agent && cd nuri-agent
mkdir data
```

```bash
# .env 파일 만들기
echo "OPENAI_API_KEY=sk-여기에_본인_키" > .env
echo ".env" > .gitignore
```

> **자주 하는 실수.** `.gitignore`를 만들기 전에 커밋해서 키가 GitHub에 올라가는 사고가 가장 흔합니다. **키를 만든 직후 30초 안에** `.gitignore`를 만드는 습관을 들이세요. 이미 올렸다면 키를 즉시 폐기하고 재발급합니다.

### 3.1.2 가상 환경 생성하기

가상 환경은 "이 프로젝트 전용 파이썬 방"입니다. 프로젝트마다 패키지 버전이 달라도 서로 부딪히지 않습니다.

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

활성화되면 프롬프트 앞에 `(.venv)`가 붙습니다. 이제 패키지를 설치합니다.

```bash
pip install -U openai gradio numpy python-dotenv
pip freeze > requirements.txt
```

| 패키지 | 역할 |
|---|---|
| `openai` | LLM 호출 + 임베딩 |
| `gradio` | 웹 데모 UI |
| `numpy` | 벡터 행렬 연산 |
| `python-dotenv` | `.env` 파일 읽기 |

> **확인 포인트.** `pip list | grep openai` 로 버전이 1.x 이상인지 확인하세요. 0.x대가 설치되어 있으면 `client.chat.completions.create(...)` 코드가 동작하지 않습니다.

### 3.1.3 VSCode에서 프로젝트 폴더 선택하기

1. VSCode 실행 → `File > Open Folder` → `nuri-agent` 선택
2. `Ctrl+Shift+P` (mac은 `Cmd+Shift+P`) → **Python: Select Interpreter**
3. 목록에서 `./.venv/bin/python` (Windows는 `.venv\Scripts\python.exe`) 선택
4. 왼쪽 아래 상태 표시줄에 `.venv`가 보이면 성공

인터프리터를 잘못 고르면 `ModuleNotFoundError: No module named 'openai'`가 납니다. **이 오류의 90%는 인터프리터 선택 문제**입니다.

### 3.1.4 코랩으로 하는 경우 (환경 구축 생략)

로컬 설치가 부담스러우면 [colab.research.google.com](https://colab.research.google.com)에서 `code/react_agent_lab.ipynb`를 열면 됩니다. 노트북은 이 교안의 코드를 셀 단위로 그대로 담고 있습니다.

![코랩 실습 준비 5단계](assets/fig13_colab_setup.svg)

*그림 2. 코랩에서는 폴더·가상환경 대신 시크릿(Secrets)에 키를 넣는다.*

> **강사 팁.** 코랩은 세션이 끊기면 파일이 사라집니다. `data/` 폴더를 만드는 셀은 **매 세션마다 다시 실행**해야 한다고 미리 알려 주세요.

---

## 3.2 ReAct를 이용한 RAG 에이전트

### ReAct란 무엇인가

ReAct는 2022년 Yao 등이 제안한 프롬프팅 방식입니다. 핵심은 한 문장입니다.

> **"추론(reasoning)과 행동(acting)을 번갈아 출력하게 하면, 모델이 계획을 세우고 외부 정보를 가져와 스스로 수정한다."** ([Yao et al., 2022](https://arxiv.org/abs/2210.03629))

모델은 세 가지를 번갈아 씁니다.

| 요소 | 누가 쓰나 | 내용 |
|---|---|---|
| **Thought** | LLM | "지금 무엇을 해야 하나"에 대한 판단 |
| **Action** | LLM | 어떤 도구를, 어떤 인자로 부를지 |
| **Observation** | **도구(내 코드)** | 실행 결과. LLM은 이걸 읽기만 한다 |

![ReAct 루프](assets/fig02_react_loop.svg)

*그림 3. LLM은 세 줄을 한 번에 생성하고, Observation만 외부에서 채워진다. 이 "외부에서 채워진다"는 점이 ReAct의 전부다.*

여기서 가장 많이 나오는 오해가 있습니다. **LLM은 도구를 실행하지 않습니다.** LLM은 `Action: search_docs`라는 **텍스트**를 쓸 뿐이고, 실제 실행은 우리가 짠 `execute_tool()` 함수가 합니다. 그래서 3.2.7의 파서가 필요합니다.

### 3.2.1 환경 설정 및 필수 라이브러리 설치

```python
# config.py
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()                    # .env 파일을 환경변수로 올린다
client = OpenAI()                # OPENAI_API_KEY 를 자동으로 읽는다

MODEL = "gpt-4.1-mini"           # 2026년 기준 가성비 모델. 더 큰 모델로 바꿔도 코드는 동일
EMBED_MODEL = "text-embedding-3-small"
```

키를 코드에 직접 쓰지 않는 이유는 세 가지입니다. ① 깃에 올라간다 ② 화면 공유 때 노출된다 ③ 노트북을 공유하면 함께 배포된다. 코랩에서는 `google.colab.userdata.get("OPENAI_API_KEY")`를 씁니다.

> **모델을 바꾸고 싶다면.** `MODEL` 변수만 바꾸면 됩니다. 다만 모델마다 프롬프트 형식 준수 능력이 다르므로, 아주 작은 모델에서는 ReAct 형식이 자주 깨질 수 있습니다. 그때는 3.3의 펑션 콜링으로 넘어가세요.

### 3.2.2 실습 데이터 다운로드

#### 데이터를 구하는 3단계 전략

교안용 예제는 **재현 가능성**이 생명입니다. 그래서 아래 순서로 시도합니다.

| 순서 | 방법 | 이 실습에서 |
|---|---|---|
| 1 | 공개 데이터셋 | AI Hub, 공공데이터포털, Hugging Face, Kaggle |
| 2 | API | 위키백과 API, 금융/날씨/공공 API |
| 3 | **더미 데이터 생성** | 사내 규정·주문처럼 **외부에 없는 데이터**는 이 방법이 정답 |

이 장의 주제는 "사내 문서 Q&A"입니다. 사내 규정은 공개 데이터셋에 존재할 수 없으므로, **3번(더미 데이터)**을 쓰는 것이 오히려 현실적입니다. 실제 회사에서는 이 자리에 사내 위키나 PDF가 들어갑니다.

#### 더미 데이터 만들기

문서 12건과 주문 8건을 만듭니다. 문서에는 서로 다른 카테고리(정책·물류·멤버십·요금·인사)를 섞어야 **검색이 진짜로 동작하는지** 확인할 수 있습니다.

```python
import json, csv, os

os.makedirs("data", exist_ok=True)

DOCS = [
    {"id": "D01", "title": "반품 규정", "category": "정책",
     "text": "반품은 상품 수령 후 7일 이내에 신청할 수 있습니다. 단순 변심인 경우 왕복 배송비 5,000원을 고객이 부담하고, 상품 하자나 오배송인 경우 누리테크가 부담합니다. 개봉 후 사용 흔적이 있거나 주문 제작된 상품은 반품이 제한됩니다."},
    {"id": "D02", "title": "교환 규정", "category": "정책",
     "text": "교환은 수령 후 14일 이내에 신청할 수 있으며, 동일 상품의 색상과 사이즈 교환만 가능합니다. 교환할 재고가 없으면 반품 후 재주문으로 처리됩니다."},
    {"id": "D03", "title": "배송 정책", "category": "물류",
     "text": "평일 오후 2시 이전 결제 건은 당일 출고되고, 이후 결제 건은 다음 영업일에 출고됩니다. 제주와 도서산간 지역은 1~2일이 추가로 소요됩니다."},
    {"id": "D04", "title": "배송비 정책", "category": "물류",
     "text": "결제 금액이 30,000원 이상이면 배송비가 무료이고, 30,000원 미만이면 3,000원이 부과됩니다. 제주 및 도서산간은 3,000원이 추가됩니다."},
    {"id": "D05", "title": "회원 등급", "category": "멤버십",
     "text": "최근 12개월 누적 구매액이 20만원 이상이면 실버, 50만원 이상이면 골드, 100만원 이상이면 VIP 등급이 됩니다. 등급은 매월 1일에 갱신됩니다."},
    {"id": "D06", "title": "적립금 정책", "category": "멤버십",
     "text": "구매 확정 후 7일이 지나면 결제 금액의 1%가 적립됩니다. 적립금의 유효기간은 지급일로부터 1년이며 1,000원 단위로 사용할 수 있습니다."},
    {"id": "D07", "title": "A/S 및 보증", "category": "정책",
     "text": "전자제품의 무상 보증 기간은 구매일로부터 1년입니다. 보증 기간 내 제품 하자는 무상 수리하며, 고객 과실로 인한 손상은 유상으로 처리됩니다."},
    {"id": "D08", "title": "구독 요금제", "category": "요금",
     "text": "베이직은 월 9,900원, 프로는 월 19,900원, 팀은 월 49,000원입니다. 연간 결제 시 2개월분을 할인하고, 요금제 변경은 다음 결제일부터 적용됩니다."},
    {"id": "D09", "title": "API 사용 안내", "category": "개발",
     "text": "누리테크 오픈 API는 REST 방식이며 초당 10회까지 호출할 수 있습니다. API 키는 마이페이지에서 발급하고, 키가 유출되면 즉시 재발급해야 합니다."},
    {"id": "D10", "title": "개인정보 처리방침", "category": "법무",
     "text": "이름, 연락처, 배송지를 수집하며 보유 기간은 회원 탈퇴 후 5년입니다. 수집 목적은 주문 처리와 고객 응대이며 제3자에게 판매하지 않습니다."},
    {"id": "D11", "title": "연차 휴가 규정", "category": "인사",
     "text": "입사 1년 미만 직원은 매월 1일의 연차가 발생하고, 1년 이상 직원은 15일이 부여됩니다. 3년 이상 근속 시 2년마다 1일이 추가됩니다."},
    {"id": "D12", "title": "재택근무 규정", "category": "인사",
     "text": "재택근무는 주 2회까지 가능하며, 전일 18시까지 팀장의 승인을 받아야 합니다. 고객 응대가 많은 주간에는 사무실 근무를 원칙으로 합니다."},
]

with open("data/docs.json", "w", encoding="utf-8") as f:
    json.dump(DOCS, f, ensure_ascii=False, indent=2)

ORDERS = [
    {"order_id": "O-1001", "customer": "김하늘", "product": "무선이어폰", "qty": 1,
     "unit_price": 59000, "status": "배송완료", "ordered_at": "2026-11-20", "delivered_at": "2026-11-22"},
    {"order_id": "O-1002", "customer": "이준호", "product": "노트북거치대", "qty": 2,
     "unit_price": 25000, "status": "배송중", "ordered_at": "2026-11-28", "delivered_at": ""},
    {"order_id": "O-1003", "customer": "박서연", "product": "스마트워치", "qty": 1,
     "unit_price": 139000, "status": "배송완료", "ordered_at": "2026-11-10", "delivered_at": "2026-11-12"},
    {"order_id": "O-1004", "customer": "최민지", "product": "USB허브", "qty": 3,
     "unit_price": 18000, "status": "결제완료", "ordered_at": "2026-12-03", "delivered_at": ""},
    {"order_id": "O-1005", "customer": "정도윤", "product": "기계식키보드", "qty": 1,
     "unit_price": 89000, "status": "반품접수", "ordered_at": "2026-11-15", "delivered_at": "2026-11-17"},
    {"order_id": "O-1006", "customer": "강예린", "product": "모니터암", "qty": 1,
     "unit_price": 45000, "status": "배송완료", "ordered_at": "2026-11-25", "delivered_at": "2026-11-27"},
    {"order_id": "O-1007", "customer": "윤지훈", "product": "무선마우스", "qty": 2,
     "unit_price": 32000, "status": "배송완료", "ordered_at": "2026-11-05", "delivered_at": "2026-11-07"},
    {"order_id": "O-1008", "customer": "임다은", "product": "노트북파우치", "qty": 1,
     "unit_price": 27000, "status": "배송중", "ordered_at": "2026-12-01", "delivered_at": ""},
]

with open("data/orders.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(ORDERS[0]))
    writer.writeheader()
    writer.writerows(ORDERS)

print(f"문서 {len(DOCS)}건, 주문 {len(ORDERS)}건 준비 완료")
```

```
문서 12건, 주문 8건 준비 완료
```

> **설계 의도.** 주문 데이터를 굳이 CSV로 분리한 이유는, 문서 검색(비정형)과 DB 조회(정형)가 **다른 종류의 도구**임을 보여주기 위해서입니다. 둘을 같은 도구로 처리하면 "언제 무엇을 써야 하는가"라는 에이전트의 핵심 판단을 연습할 수 없습니다.

#### 실제 데이터로 바꾸고 싶다면

위키백과 API로 진짜 문서를 가져오는 코드입니다. 12건을 자동으로 모을 수 있습니다.

```python
import requests

def wiki_docs(titles):
    docs = []
    for i, t in enumerate(titles, 1):
        r = requests.get("https://ko.wikipedia.org/w/api.php", params={
            "action": "query", "prop": "extracts", "explaintext": 1,
            "format": "json", "titles": t, "redirects": 1,
        }, timeout=10).json()
        page = next(iter(r["query"]["pages"].values()))
        text = page.get("extract", "")[:800]
        if text:
            docs.append({"id": f"W{i:02d}", "title": page["title"], "category": "위키", "text": text})
    return docs

DOCS = wiki_docs(["검색 증강 생성", "대화형 인공지능", "벡터 데이터베이스"])
```

그 밖의 출처: [AI Hub](https://www.aihub.or.kr), [공공데이터포털](https://www.data.go.kr), [Hugging Face Datasets](https://huggingface.co/datasets). 한국어 문서 검색 과제라면 KorQuAD, KLUE-MRC 계열이 무난합니다.

### 3.2.3 벡터 데이터베이스 저장소

#### 개념: 검색은 "가장 가까운 이웃 찾기"

텍스트를 숫자 벡터로 바꾸면, "의미가 비슷하다"는 것이 "**벡터 사이의 각도가 작다**"는 기하학 문제가 됩니다. 검색은 결국 전체 문서 벡터와 질문 벡터의 유사도를 재서 상위 k개를 고르는 일입니다.

![벡터 공간에서의 유사도 검색](assets/fig05_vector_space.svg)

*그림 4. 코사인 유사도는 벡터의 길이가 아니라 방향을 비교한다. 정규화해 두면 내적 한 번으로 계산된다.*

전체 파이프라인은 **오프라인 인덱싱**과 **온라인 질의** 두 줄로 나뉩니다.

![RAG 파이프라인](assets/fig04_rag_pipeline.svg)

*그림 5. 인덱싱은 한 번, 질의는 매번. 두 줄이 만나는 지점이 "같은 임베딩 모델"이라는 약속이다.*

#### 코드: 임베딩과 저장소

```python
import numpy as np

def embed(texts):
    """문장 리스트 -> L2 정규화된 벡터 행렬 (n, 1536)"""
    if isinstance(texts, str):
        texts = [texts]
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    vecs = np.array([d.embedding for d in resp.data], dtype="float32")
    return vecs / np.linalg.norm(vecs, axis=1, keepdims=True)


class VectorStore:
    """아주 작은 벡터 저장소. add() 로 넣고 search() 로 꺼낸다."""

    def __init__(self):
        self.docs = []
        self.mat = None

    def add(self, docs):
        self.docs = docs
        # 제목까지 함께 임베딩하면 "반품" 같은 단어 매칭이 좋아진다
        self.mat = embed([d["title"] + "\n" + d["text"] for d in docs])

    def search(self, query, k=3):
        q = embed(query)[0]
        scores = self.mat @ q                       # 정규화했으므로 내적 = 코사인 유사도
        order = scores.argsort()[::-1][:k]
        return [(self.docs[i], float(scores[i])) for i in order]


store = VectorStore()
store.add(json.load(open("data/docs.json", encoding="utf-8")))
print("인덱싱 완료:", store.mat.shape)
```

```
인덱싱 완료: (12, 1536)
```

검색이 실제로 되는지 먼저 확인합니다. **여기서 안 되면 뒤는 전부 안 됩니다.**

```python
for d, s in store.search("반품 며칠 이내", k=3):
    print(f"{s:.3f}  [{d['id']}] {d['title']}")
```

```
0.612  [D01] 반품 규정
0.487  [D02] 교환 규정
0.331  [D07] A/S 및 보증
```

> **왜 FAISS를 쓰지 않나요?** 문서 12건에서는 `12 × 1536` 행렬 곱 한 번이면 끝납니다. FAISS·Chroma는 수만 건을 넘어갈 때 필요해집니다. **도구는 문제 크기에 맞춰** 고르세요. 실무에서 수만 건이 되면 `VectorStore` 내부만 바꾸면 되도록 인터페이스를 유지했습니다.

> **청킹(chunking) 이야기.** 지금은 문서 1건 = 청크 1개입니다. 실무에서는 500~1,000자로 자르고 10~20%를 겹칩니다. 문서가 길어지면 반드시 청킹을 넣고, `metadata`에 원문 id를 남겨 출처 표기가 가능하게 하세요.

### 3.2.4 ReAct 에이전트용 도구 생성

![ReAct RAG 에이전트의 구성 요소](assets/fig06_rag_agent_arch.svg)

*그림 6. 지능은 LLM에, 능력은 도구에, 기억은 메시지 리스트에 있다.*

#### 도구 설계 3원칙

LLM은 도구를 **이름과 설명만 보고** 고릅니다. 그래서 함수 본문보다 시그니처가 중요합니다.

| 원칙 | 나쁜 예 | 좋은 예 |
|---|---|---|
| ① 이름은 동사+목적어 | `func1` | `search_docs`, `lookup_order` |
| ② 설명에 **언제 쓰는지** | "문서를 검색한다" | "사내 규정·매뉴얼을 검색한다. 배송·반품·요금 질문에 사용" |
| ③ 인자는 원시 타입 | `def f(doc: dict)` | `def f(query: str, k: int = 3)` |

#### 코드: 도구 4개

```python
import ast, csv, inspect

def search_docs(query: str, k: int = 3) -> str:
    """사내 문서에서 query와 관련된 내용을 검색합니다."""
    hits = store.search(query, k=int(k))
    return "\n\n".join(f"[{d['id']}] {d['title']}\n{d['text']}" for d, s in hits)


def lookup_order(order_id: str) -> str:
    """주문번호로 주문 상세를 조회합니다. 예: O-1004"""
    oid = order_id.strip().upper()
    with open("data/orders.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["order_id"] == oid:
                return json.dumps(row, ensure_ascii=False)
    return f"주문 {oid}를 찾을 수 없습니다."


def calculate(expression: str) -> str:
    """사칙연산을 계산합니다. 예: 30000 * 2"""
    node = ast.parse(expression, mode="eval")
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod,
               ast.USub, ast.UAdd, ast.FloorDiv)
    for n in ast.walk(node):
        if not isinstance(n, allowed):
            raise ValueError("허용되지 않은 식입니다")
    return str(eval(compile(node, "<calc>", "eval")))


def get_today() -> str:
    """오늘 날짜를 YYYY-MM-DD 형식으로 반환합니다."""
    import datetime as dt
    return dt.date.today().isoformat()
```

> **보안 포인트.** `calculate`에 `eval()`을 그냥 쓰면 `__import__("os").system("rm -rf /")` 같은 입력이 실행됩니다. `ast`로 허용된 노드만 통과시키는 것이 **최소 방어선**입니다. LLM이 만든 인자를 실행하는 코드는 항상 이렇게 검증하세요.

#### 코드: 실행 디스패처

LLM은 `Action Input`을 `반품 기간`처럼 값만 줄 때도 있고 `{"query": "반품 기간"}`처럼 JSON으로 줄 때도 있습니다. 둘 다 받아 주는 것이 실습의 안정성을 크게 올립니다.

```python
TOOLS = {
    "search_docs": search_docs,
    "lookup_order": lookup_order,
    "calculate": calculate,
    "get_today": get_today,
}


def execute_tool(name, raw_input):
    """도구 이름 + 인자 문자열을 받아 실행하고, 결과를 문자열로 돌려준다."""
    fn = TOOLS.get(name)
    if fn is None:
        return f"오류: 등록되지 않은 도구 '{name}'. 사용 가능: {', '.join(TOOLS)}"

    raw = str(raw_input).strip().strip('"').strip("`")

    args = None
    if raw.startswith("{"):
        try:
            args = json.loads(raw)
        except json.JSONDecodeError:
            args = None
    if args is None:                    # "반품 규정" 처럼 값만 온 경우
        first = list(inspect.signature(fn).parameters)[0]
        args = {first: raw}

    try:
        return str(fn(**args))
    except Exception as e:
        return f"오류: {type(e).__name__}: {e}"      # 오류도 "관찰"이다
```

```
>>> execute_tool("calculate", "30000 * 2")
'60000'
>>> execute_tool("nope", "x")
"오류: 등록되지 않은 도구 'nope'. 사용 가능: search_docs, lookup_order, calculate, get_today"
```

> **핵심 설계.** 도구에서 예외가 나도 **절대 프로그램을 죽이지 않고 문자열로 반환**합니다. 이 문자열이 그대로 Observation이 되어 LLM이 "아, 인자가 틀렸구나" 하고 다음 스텝에서 고칩니다. 이것이 에이전트의 자기 수정(self-correction)입니다.

### 3.2.5 ReAct 에이전트를 위한 프롬프트 작성

#### 먼저, 프롬프팅 3종 비교

같은 질문을 세 가지 방식으로 물어보면 결과가 어떻게 달라지는지 먼저 봅니다.

![프롬프팅 방식 비교](assets/fig03_prompt_compare.svg)

*그림 7. CoT는 "생각을 길게" 하지만 정보는 늘지 않는다. ReAct는 생각과 정보 획득을 번갈아 한다.*

**Chain-of-Thought와 ReAct의 결정적 차이**는 정보의 출처입니다. CoT는 모델이 이미 아는 것만으로 추론을 늘립니다. ReAct는 추론 중간에 **외부에서 새 정보를 주입**받습니다. 그래서 사내 규정처럼 모델이 모르는 내용도 정확히 답할 수 있습니다.

#### 프롬프트의 4개 블록

![ReAct 프롬프트의 해부](assets/fig08_prompt_anatomy.svg)

*그림 8. 시스템 프롬프트는 ① 역할 ② 도구 ③ 형식 ④ 질문 트리거로 구성된다.*

```python
SYSTEM_PROMPT = """당신은 누리테크의 사내 도우미입니다. 주어진 도구로 확인한 사실만 답합니다.

사용 가능한 도구:
- search_docs(query: str) : 사내 규정과 매뉴얼을 검색합니다.
- lookup_order(order_id: str) : 주문번호로 주문 상세를 조회합니다. 예) O-1004
- calculate(expression: str) : 사칙연산을 계산합니다. 예) 30000 * 2
- get_today() : 오늘 날짜를 반환합니다.

반드시 아래 형식만 사용하세요.

Thought: 무엇을 해야 하는지 한 문장으로 적습니다.
Action: 도구 이름
Action Input: 도구에 넘길 값

충분한 정보를 얻었으면 아래 형식으로 끝냅니다.
Thought: 답을 알겠습니다.
Final Answer: 사용자에게 보여줄 최종 답변 (근거가 된 문서 id를 함께 표기)

규칙
1. 한 번에 도구 하나만 호출합니다.
2. Action Input에는 값만 씁니다.
3. 문서에 없는 내용은 추측하지 말고 확인할 수 없다고 답합니다.
"""
```

각 블록이 없으면 어떻게 되는지가 실습에서 가장 중요한 포인트입니다.

| 빠뜨리면 | 증상 |
|---|---|
| ① 역할·"추측하지 마라" | 문서에 없는 내용을 자신 있게 지어낸다 |
| ② 도구 목록 | `Action: google_search` 처럼 없는 도구를 부른다 |
| ③ 출력 형식 | `Action`과 `Action Input`을 한 줄에 섞어 써서 파싱이 깨진다 |
| ④ `Thought:` 트리거 | 곧바로 답을 쓰거나, 형식을 무시하고 설명문을 늘어놓는다 |

> **강사 팁.** 3번(형식)을 일부러 지운 프롬프트로 한 번 실행해 보게 하세요. 파서가 `None`을 반환하고 재시도 루프를 도는 모습을 보면 "파서가 왜 필요한가"가 몸으로 이해됩니다.

#### 왜 `stop` 시퀀스가 필요한가

모델은 `Observation:`까지 이어서 쓰고 싶어 합니다. 학습 데이터에 그런 패턴이 많기 때문입니다. 그대로 두면 **도구를 실행하지도 않고 결과를 지어냅니다.**

```python
stop=["\nObservation:", "\n관찰:"]
```

이 한 줄이 "관찰은 네가 쓰는 게 아니다"를 강제합니다. ReAct 구현에서 가장 쉽게 빠지는 함정입니다.

### 3.2.6 프롬프트 렌더링 구현 함수

ReAct 원논문은 **하나의 긴 문자열**에 `Question / Thought / Action / Observation`을 계속 이어 붙입니다. 반면 채팅 API는 `system` / `user` / `assistant` 역할로 나눠야 합니다. 이 차이를 흡수하는 함수가 렌더러입니다.

```python
def render_prompt(question, scratchpad=""):
    """ReAct 원논문 형식의 한 덩어리 프롬프트를 만듭니다."""
    text = f"Question: {question}\n"
    if scratchpad:
        text += scratchpad.rstrip() + "\n"
    return text + "Thought:"
```

호출 결과는 이렇게 생겼습니다.

```
Question: 반품은 며칠 이내에 가능한가요?
Thought:
```

마지막 `Thought:`가 **손잡이**입니다. 모델은 문장을 완성하려는 습성이 있으므로, `Thought:`로 끝내 두면 반드시 추론부터 이어 씁니다. 이 트릭 하나로 형식 준수율이 눈에 띄게 올라갑니다.

> **실무 참고.** LangChain 같은 프레임워크는 이 렌더링과 파싱을 `AgentExecutor`가 대신합니다. 하지만 내부에서 벌어지는 일은 지금 작성하는 이 20줄과 같습니다. 원리를 알고 나면 프레임워크 디버깅이 훨씬 쉬워집니다.

### 3.2.7 LLM 초기화 및 ReAct 파서 구현

#### LLM 초기화

```python
resp = client.chat.completions.create(
    model=MODEL,
    messages=messages,
    temperature=0,                  # 형식 준수를 위해 창의성은 끈다
    max_completion_tokens=500,      # 한 스텝이 길어지지 않게 제한
    stop=["\nObservation:", "\n관찰:"],
)
```

`temperature=0`은 "같은 입력에 같은 출력"을 최대한 보장합니다. 에이전트는 **재현성**이 생명이므로 실습에서는 0을 씁니다.

#### 파서

```python
import re

def parse_react(text):
    """LLM 출력에서 Thought / Action / Action Input / Final Answer를 꺼냅니다."""
    out = {"thought": "", "action": None, "action_input": None, "final": None}

    # Final Answer가 있으면 그것으로 끝난다 (본문에 여러 줄이 올 수 있어 DOTALL)
    m = re.search(r"Final\s*Answer\s*:\s*(.+)", text, re.S)
    if m:
        out["final"] = m.group(1).strip()
        return out

    m = re.search(r"Thought\s*:\s*(.*?)(?=\n\s*(?:Action|Final)\s*:|$)", text, re.S)
    if m:
        out["thought"] = m.group(1).strip()

    m = re.search(r"Action\s*:\s*([A-Za-z_][A-Za-z0-9_]*)", text)
    if m:
        out["action"] = m.group(1)

    m = re.search(r"Action\s*Input\s*:\s*(.+)", text)
    if m:
        out["action_input"] = m.group(1).strip()

    return out
```

```python
>>> parse_react("""Thought: 반품 기간을 먼저 확인해야 한다.
... Action: search_docs
... Action Input: 반품 기간""")
{'thought': '반품 기간을 먼저 확인해야 한다.', 'action': 'search_docs',
 'action_input': '반품 기간', 'final': None}
```

정규식이 낯설다면 딱 세 가지만 기억하면 됩니다.

| 기호 | 의미 | 이 코드에서 |
|---|---|---|
| `\s*` | 공백 0개 이상 | `Action :` 처럼 띄어 써도 잡는다 |
| `(.+)` | 한 줄 이상 | Action Input의 값 |
| `re.S` | 줄바꿈도 `.`에 포함 | 여러 줄짜리 Final Answer |

#### 파싱 실패 유형과 대응

| 유형 | 실제 출력 예 | 대응 |
|---|---|---|
| 키워드 오타 | `Acton: search_docs` | `action`이 `None` → 재시도 메시지 |
| 한 줄에 몰아 씀 | `Action: search_docs("반품")` | 이름만 파싱되고 인자 누락 → 도구가 오류 반환 |
| 없는 도구 | `Action: web_search` | `execute_tool`이 "등록되지 않은 도구" 반환 |
| 관찰을 지어냄 | `Observation: 7일입니다` | `stop` 시퀀스로 차단 (3.2.5) |

> **중요.** 파서는 **완벽할 필요가 없습니다.** 실패해도 오류를 Observation으로 돌려주고 한 번 더 기회를 주면 대부분 고쳐집니다. 이 "실패를 정상 흐름으로 취급하는" 태도가 에이전트 설계의 핵심입니다.

### 3.2.8 ReAct 실행 루프 구현

![ReAct 실행 루프 플로우차트](assets/fig07_react_flow.svg)

*그림 9. while 문 하나와 if 문 두 개가 전부다. 오른쪽 두 갈래(종료·오류)를 빠뜨리면 무한 루프가 된다.*

```python
def run_react(question, max_steps=6, verbose=True):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": render_prompt(question)},
    ]
    trace = []

    for step in range(1, max_steps + 1):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0,
            max_completion_tokens=500,
            stop=["\nObservation:", "\n관찰:"],   # 모델이 관찰을 지어내지 못하게 자른다
        )
        text = (resp.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": text})

        parsed = parse_react(text)
        if verbose:
            print(f"\n--- step {step} ---\n{text}")

        # ① 종료 조건
        if parsed["final"]:
            trace.append({"step": step, "type": "final", "text": parsed["final"]})
            return parsed["final"], trace

        # ② 형식 이탈 → 한 번 더 기회
        if not parsed["action"]:
            trace.append({"step": step, "type": "format_error", "text": text})
            messages.append({"role": "user",
                             "content": "형식이 어긋났습니다. Thought / Action / Action Input 형식으로 다시 작성하세요."})
            continue

        # ③ 도구 실행 → 관찰 주입
        observation = execute_tool(parsed["action"], parsed["action_input"] or "")
        messages.append({"role": "user", "content": f"Observation: {observation}"})
        trace.append({"step": step, "type": "tool", "tool": parsed["action"],
                      "input": parsed["action_input"], "observation": observation})
        if verbose:
            print("Observation:", observation[:200].replace("\n", " "))

    # ④ 스텝 초과
    return "최대 스텝에 도달해 답을 확정하지 못했습니다.", trace
```

#### Observation을 `user` 역할로 넣는 이유

역할은 세 가지 선택지가 있습니다.

| 방식 | 장점 | 단점 |
|---|---|---|
| `role="user"` (이 실습) | 모든 모델에서 동작, 구현 단순 | 사용자 발화와 구분이 안 됨 |
| `role="assistant"`로 이어 쓰기 | 원논문과 가장 유사 | 모델이 관찰을 조작할 여지 |
| `role="tool"` | 의미가 정확 | ReAct 형식과 섞으면 파싱이 복잡 |

3.3의 펑션 콜링은 `role="tool"`을 **표준으로** 씁니다. 두 방식의 차이를 몸으로 느끼는 것이 이 장의 목표 중 하나입니다.

#### 스텝이 늘어나면 무슨 일이 생기나

![실행 트레이스 읽는 법](assets/fig09_trace.svg)

*그림 10. 스텝마다 이전 대화 전체가 다시 들어간다. 그래서 프롬프트가 선형으로 길어진다.*

세 가지 대응이 있습니다.

1. **`max_steps`** — 6~8이 실습에 적당합니다. 무한 루프의 마지막 방어선입니다.
2. **관찰 요약** — Observation이 500자를 넘으면 앞 500자만 넣습니다.
3. **오래된 턴 잘라내기** — 최근 3스텝만 남기고 시스템 프롬프트는 유지합니다.

> **비용 감각.** `gpt-4.1-mini` 기준 6스텝 대화는 대략 3,000~5,000 토큰입니다. 한 번의 질문에 1원 안팎입니다. 하지만 100명이 동시에 쓰는 서비스라면 이야기가 달라집니다. 스텝 수와 관찰 길이를 **처음부터 제한**하는 습관을 들이세요.

### 3.2.9 에이전트 실행

```python
question = "반품은 며칠 이내에 가능한가요? 그리고 3만원짜리 상품 2개를 사면 배송비 포함 얼마인가요?"
answer, trace = run_react(question)
print("\n=== 최종 답변 ===")
print(answer)
```

실행하면 이런 흐름이 출력됩니다. (문장은 모델에 따라 조금씩 달라집니다.)

```
--- step 1 ---
Thought: 반품 기간을 먼저 확인해야 한다.
Action: search_docs
Action Input: 반품 기간
Observation: [D01] 반품 규정 반품은 상품 수령 후 7일 이내에 신청할 수 있습니다...

--- step 2 ---
Thought: 기간을 확인했다. 이제 금액을 계산해야 한다.
Action: calculate
Action Input: 30000 * 2
Observation: 60000

--- step 3 ---
Thought: 두 가지 정보를 모두 얻었다.
Final Answer: 반품은 수령 후 7일 이내에 가능합니다[D01]. 3만원짜리 상품
2개는 총 60,000원이며, 30,000원 이상이므로 배송비는 무료입니다[D04].

=== 최종 답변 ===
반품은 수령 후 7일 이내에 가능합니다[D01]. ...
```

#### 디버깅 체크포인트

답이 이상할 때 **위에서부터** 확인합니다. 대부분 앞 단계에서 이미 어긋나 있습니다.

| 순서 | 확인 | 정상 신호 |
|---|---|---|
| 1 | `store.search("반품")` | D01이 1위로 나오는가 |
| 2 | `execute_tool("search_docs", "반품")` | 문서 본문이 문자열로 나오는가 |
| 3 | step 1의 `Action` | `search_docs`인가 (없는 도구가 아닌가) |
| 4 | `stop` 파라미터 | Observation을 지어내지 않는가 |
| 5 | 3스텝 이상 반복 | 같은 도구를 같은 인자로 부르고 있지 않은가 |

> **자주 하는 실수.** 5번(같은 호출 반복)은 대개 Observation이 너무 길어서 모델이 핵심을 놓쳤을 때 생깁니다. `search_docs` 반환값을 500자로 자르면 대부분 해결됩니다.

### 3.2.10 에이전트 웹 데모

```python
import gradio as gr


def trace_to_md(trace):
    rows = ["| # | 단계 | 도구 | 관찰 (앞부분) |", "|---|---|---|---|"]
    for i, t in enumerate(trace, 1):
        if t.get("type") in ("final", "format_error"):
            step = "Final Answer" if t["type"] == "final" else "형식 오류 → 재시도"
            tool, obs = "-", t.get("text", "")
        else:
            step = "Action" if t.get("type") == "tool" else "tool_call"
            tool = f"{t.get('tool', '')}({t.get('input', '')})"
            obs = t.get("observation", "")
        obs = str(obs).replace("|", "/").replace("\n", " ")[:70]
        rows.append(f"| {i} | {step} | `{tool}` | {obs} |")
    return "\n".join(rows)


def build_demo(runner, title):
    def respond(message, history):
        history = (history or []) + [{"role": "user", "content": message}]
        answer, trace = runner(message, verbose=False)
        history = history + [{"role": "assistant", "content": answer}]
        return history, trace_to_md(trace)

    with gr.Blocks(title=title) as demo:
        gr.Markdown(f"### {title}\n반품·배송·주문·요금제를 물어보세요.")
        with gr.Row():
            with gr.Column(scale=3):
                chatbot = gr.Chatbot(height=380, label="대화")
                msg = gr.Textbox(label="질문", placeholder="예: O-1005 주문 지금 반품할 수 있나요?")
                with gr.Row():
                    send = gr.Button("보내기", variant="primary")
                    clear = gr.Button("지우기")
            with gr.Column(scale=2):
                trace_box = gr.Markdown("실행 트레이스가 여기에 표시됩니다.")
        send.click(respond, [msg, chatbot], [chatbot, trace_box]).then(lambda: "", None, msg)
        msg.submit(respond, [msg, chatbot], [chatbot, trace_box]).then(lambda: "", None, msg)
        clear.click(lambda: ([], "실행 트레이스가 여기에 표시됩니다."), None, [chatbot, trace_box])
    return demo


demo = build_demo(run_react, "누리테크 ReAct 도우미")
demo.launch(share=True, debug=False)
```

실행하면 `Running on public URL: https://xxxx.gradio.live` 형태의 주소가 나옵니다.

| 옵션 | 의미 |
|---|---|
| `share=True` | 72시간 유효한 외부 접속 링크 생성 (코랩 필수) |
| `debug=False` | 데모에서는 상세 오류 숨김 |
| `server_name="0.0.0.0"` | 같은 네트워크의 다른 기기에서 접속 (로컬) |

> **Gradio 6 주의.** 6.x부터 채팅 메시지는 `{"role": ..., "content": ...}` 딕셔너리 형식만 지원합니다. 예전 교재의 `(user_msg, bot_msg)` 튜플 방식은 동작하지 않습니다 ([Gradio 마이그레이션 가이드](https://gradio.app/api/markdown/guide/gradio-6-migration-guide)).

> **강사 팁.** 오른쪽 트레이스 패널을 **끄지 마세요.** 수강생이 "왜 답이 이상하지"라고 물을 때, 트레이스를 보면 90%는 스스로 답을 찾습니다. 데모는 결과물이 아니라 **디버깅 도구**입니다.

---

## 3.3 펑션 콜링 에이전트

### ReAct와 무엇이 다른가

ReAct는 모델이 **자유 텍스트**로 `Action:`을 씁니다. 펑션 콜링(Function Calling)은 모델이 **JSON 스키마에 맞는 구조화된 호출**을 만듭니다. 목적은 같고, **계약(contract)의 형식**이 다릅니다.

| | ReAct | 펑션 콜링 |
|---|---|---|
| 호출 형식 | 자유 텍스트 (`Action: search_docs`) | JSON (`{"name": ..., "arguments": ...}`) |
| 실행 주체 | 내가 짠 정규식 파서 | API가 구조를 보장 |
| 실패 양상 | 형식 이탈 → 파싱 실패 | 인자 타입 오류 → 검증 실패 |
| 다중 호출 | 한 번에 하나 (순차) | 여러 개 동시 (병렬) |
| 추론 노출 | Thought가 그대로 보임 | 내부 추론은 보이지 않음 |

> 2026년 기준 OpenAI의 Chat Completions API는 `tools` 파라미터로 이 구조를 표준 지원합니다 ([OpenAI Function calling 가이드](https://developers.openai.com/api/docs/guides/function-calling)).

### 3.3.1 환경 설정 및 필수 라이브러리

**추가 설치 없음.** `openai` 패키지에 이미 들어 있습니다. 3.2에서 만든 `client`, `execute_tool`, `TOOLS`를 그대로 재사용합니다.

```python
# 3.2와 동일
MODEL = "gpt-4.1-mini"
```

### 3.3.2 실습 데이터 준비

**같은 데이터를 씁니다.** 이유는 결과를 비교하기 위해서입니다. 데이터가 다르면 "ReAct가 나은지 펑션 콜링이 나은지" 판단할 수 없습니다.

| 자산 | 3.2에서 만든 것 | 3.3에서 하는 일 |
|---|---|---|
| `data/docs.json` | 문서 12건 | 그대로 |
| `data/orders.csv` | 주문 8건 | 그대로 |
| `store` | 벡터 인덱스 | 그대로 |
| `TOOLS` | 파이썬 함수 4개 | **그대로 (핵심)** |

즉 3.3에서 새로 쓰는 것은 **함수를 설명하는 JSON 스키마**뿐입니다.

### 3.3.3 에이전트 도구 정의

![펑션 콜링 시퀀스](assets/fig10_function_calling.svg)

*그림 11. 모델은 실행하지 않는다. "무엇을 어떤 인자로 부를지"만 JSON으로 알려준다.*

#### 스키마의 각 필드

| 필드 | 의미 | 놓쳤을 때 |
|---|---|---|
| `name` | 함수 이름. `TOOLS` 딕셔너리의 키와 **정확히** 일치해야 함 | 매핑 실패 |
| `description` | **언제** 이 도구를 쓰는지. 모델의 선택 기준 | 엉뚱한 도구 호출 |
| `parameters` | JSON Schema 형식의 인자 정의 | 인자 누락·타입 오류 |
| `required` | 반드시 있어야 하는 인자 | 빈 값으로 실행 |
| `strict: true` | 스키마를 강제 (선택) | 여분 인자·형식 위반 |

```python
TOOLS_SCHEMA = [
    {"type": "function", "function": {
        "name": "search_docs",
        "description": "사내 규정과 매뉴얼을 검색합니다. 배송, 반품, 회원 등급, 요금제 같은 회사 정책 질문에 사용하세요.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "검색어. 예: 반품 기간"},
                "k": {"type": "integer", "description": "가져올 문서 수. 기본 3"},
            },
            "required": ["query"],
        },
    }},
    {"type": "function", "function": {
        "name": "lookup_order",
        "description": "주문번호로 주문 상세를 조회합니다. 주문 상태, 금액, 배송일 확인에 사용하세요.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "주문번호. 예: O-1004"}},
            "required": ["order_id"],
        },
    }},
    {"type": "function", "function": {
        "name": "calculate",
        "description": "사칙연산을 정확히 계산합니다. 금액 합계나 할인 계산에 사용하세요.",
        "parameters": {
            "type": "object",
            "properties": {"expression": {"type": "string", "description": "계산식. 예: 30000 * 2"}},
            "required": ["expression"],
        },
    }},
    {"type": "function", "function": {
        "name": "get_today",
        "description": "오늘 날짜를 YYYY-MM-DD 형식으로 반환합니다. 기간 계산의 기준일로 사용하세요.",
        "parameters": {"type": "object", "properties": {}},
    }},
]
```

> **description이 곧 성능입니다.** `"문서를 검색한다"`라고만 쓰면 모델은 인사말에도 검색을 시도합니다. `"배송, 반품, 회원 등급, 요금제 같은 회사 정책 질문에 사용하세요"`처럼 **부정 조건과 긍정 조건을 함께** 적으면 호출 정확도가 크게 올라갑니다.

### 3.3.4 에이전트 생성

루프의 골격은 ReAct와 똑같습니다. **파싱을 내가 하지 않는다**는 점만 다릅니다.

```python
def run_fc(question, max_rounds=6, verbose=True):
    messages = [
        {"role": "system", "content": "당신은 누리테크의 사내 도우미입니다. 필요한 정보는 반드시 도구로 확인하고, 확인한 내용만 답하세요."},
        {"role": "user", "content": question},
    ]
    trace = []

    for _ in range(max_rounds):
        resp = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOLS_SCHEMA, tool_choice="auto",
        )
        msg = resp.choices[0].message

        # 도구 호출이 없으면 = 최종 답변
        if not msg.tool_calls:
            return (msg.content or "").strip(), trace

        # ① 모델이 만든 tool_calls 를 그대로 대화에 남긴다
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {"id": tc.id, "type": "function",
                 "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                for tc in msg.tool_calls
            ],
        })

        # ② 각 호출을 실행하고 결과를 role=tool 로 돌려준다
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments or "{}")
            result = execute_tool(tc.function.name, json.dumps(args, ensure_ascii=False))
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
            trace.append({"tool": tc.function.name, "input": args, "observation": result})
            if verbose:
                print(f"[tool] {tc.function.name}({args}) -> {result[:160]}")

    return "도구 호출 한도를 넘었습니다.", trace
```

```python
answer_fc, trace_fc = run_fc("O-1005 주문 지금 반품할 수 있나요? 반품되면 얼마 돌려받나요?")
print(answer_fc)
```

```
[tool] lookup_order({'order_id': 'O-1005'}) -> {"order_id": "O-1005", "customer": "정도윤", ...}
[tool] get_today({}) -> 2026-12-05
[tool] calculate({'expression': '89000'}) -> 89000

O-1005는 2026-11-17에 배송 완료되어 반품 기한(7일)이 지났습니다.
현재 상태는 '반품접수'이며, 접수된 건은 89,000원이 환불됩니다.
```

#### 반드시 지켜야 하는 두 가지

1. **`tool_calls`가 담긴 assistant 메시지를 반드시 append** — 이걸 빠뜨리면 다음 요청에서 `400: messages with role 'tool' must be a response to a preceding message with 'tool_calls'` 오류가 납니다.
2. **`tool_call_id`를 정확히 맞추기** — 여러 도구를 동시에 부를 때 id가 어긋나면 결과가 엉뚱한 호출에 붙습니다.

#### 두 방식의 최종 비교

![ReAct vs 펑션 콜링](assets/fig11_react_vs_fc.svg)

*그림 12. 같은 일을 하는 두 코드. 왼쪽은 텍스트를 파싱하고, 오른쪽은 JSON을 받는다.*

| 상황 | 추천 |
|---|---|
| 모델을 가리지 않고 돌려야 한다 (오픈소스 LLM 포함) | ReAct |
| 사고 과정을 사용자에게 보여 줘야 한다 (설명 가능성) | ReAct |
| 도구가 많고(10개+) 인자가 복잡하다 | 펑션 콜링 |
| 여러 도구를 동시에 불러 지연을 줄여야 한다 | 펑션 콜링 |
| 프로덕션 안정성이 최우선 | 펑션 콜링 |

> **실무 결론.** 2026년 기준으로 새로 만드는 서비스라면 **펑션 콜링이 기본값**입니다. ReAct는 ① 오픈소스 모델을 써야 할 때 ② 에이전트의 사고 과정을 그대로 노출하는 제품(교육·디버깅 도구)을 만들 때 씁니다. 다만 ReAct를 직접 구현해 본 사람은 프레임워크가 뭘 해 주는지 알기 때문에, 디버깅 속도가 다릅니다.

### 3.3.5 에이전트 웹 데모

`build_demo`를 그대로 재사용합니다. **실행 함수만 바꿔 끼우면** 같은 UI가 됩니다. 이것이 "도구와 UI를 분리"해 둔 이유입니다.

```python
build_demo(run_fc, "누리테크 펑션콜링 도우미").launch(share=True, debug=False)
```

두 데모를 나란히 띄워 같은 질문을 던져 보면 차이가 바로 보입니다.

> **선택: 한 화면 비교 앱.** 두 탭을 오가는 게 번거로우면 `code/app.py`를 쓰세요. 상단 라디오 버튼으로 ReAct와 펑션 콜링을 바꾸면서 같은 대화창과 같은 트레이스 패널에서 비교할 수 있습니다.
>
> ```bash
> python app.py     # http://127.0.0.1:7860
> ```

| 관찰 포인트 | ReAct | 펑션 콜링 |
|---|---|---|
| 응답 속도 | 스텝마다 1회 호출 (느림) | 병렬 호출 시 더 빠름 |
| 트레이스 모양 | Thought 문장이 남는다 | `tool_calls` JSON이 남는다 |
| 실패했을 때 | 재시도 문장이 대화에 남는다 | 조용히 재호출한다 |

---

## 3.4 마무리

### 어떤 방식을 선택할까

![선택 가이드](assets/fig12_decision.svg)

*그림 13. 두 질문이면 대부분 결정된다.*

### 자주 하는 실수 8가지

| # | 증상 | 원인 | 해결 |
|---|---|---|---|
| 1 | `ModuleNotFoundError: openai` | VSCode 인터프리터가 `.venv`가 아님 | 3.1.3 다시 |
| 2 | `AuthenticationError` | `.env` 미로드 / 키 오타 | `load_dotenv()` 위치 확인 |
| 3 | 검색 결과가 엉뚱함 | 인덱싱과 질의의 임베딩 모델이 다름 | 같은 `EMBED_MODEL` 사용 |
| 4 | Observation을 지어냄 | `stop` 파라미터 누락 | `["\nObservation:"]` 추가 |
| 5 | 무한 루프 | `max_steps` 없음 / 종료 조건 누락 | for + Final Answer 검사 |
| 6 | `400 tool_calls` 오류 | assistant 메시지 append 누락 | 3.3.4 ① 단계 확인 |
| 7 | 답이 매번 다름 | `temperature` 미설정 | `temperature=0` |
| 8 | 데모 링크가 안 열림 | `share=False` 또는 방화벽 | `share=True` |

### 연습문제

| 난이도 | 문제 | 힌트 |
|---|---|---|
| ★ | "O-1003은 지금 반품 가능한가요?"에 답하게 만들기 | `get_today` + `lookup_order` + 날짜 비교 |
| ★★ | 도구 설명을 일부러 모호하게 바꾸고 호출 정확도 비교 | 3.3.3의 description만 수정 |
| ★★ | `search_docs` 반환값을 300자로 잘라 토큰 사용량 비교 | `resp.usage.total_tokens` 출력 |
| ★★★ | 도구 호출 실패 시 1회 재시도하는 로직 추가 | `execute_tool` 반환값이 "오류:"로 시작하는지 |
| ★★★ | 두 방식의 정답률을 10문항으로 측정하는 평가 스크립트 | 질문·정답 리스트를 만들고 자동 채점 |

### 평가 루브릭 (강사용)

| 수준 | 기준 |
|---|---|
| A | 두 에이전트 모두 동작 + 트레이스를 읽고 오류 원인을 스스로 찾음 |
| B | 한쪽 에이전트 동작 + 파서/`tool_calls` 구조를 설명 |
| C | 코드는 따라왔으나 오류 발생 시 원인 진단이 어려움 |
| D | 벡터 검색 단계에서 막힘 (3.2.3 재실습 권장) |

### 핵심 정리

1. **에이전트 = LLM + 도구 + 루프 + 메모리.** 넷 중 하나라도 없으면 그냥 챗봇이다.
2. **LLM은 실행하지 않는다.** 텍스트(ReAct) 또는 JSON(펑션 콜링)으로 **요청**만 한다.
3. **Observation은 외부에서 주입된다.** 이 한 줄이 RAG와 에이전트를 가른다.
4. **실패는 정상 흐름이다.** 오류를 Observation으로 돌려주면 모델이 고친다.
5. **형식이 성능이다.** 프롬프트의 형식 블록과 도구의 description이 정확도를 좌우한다.

### 참고 자료

| 자료 | 링크 |
|---|---|
| ReAct 원논문 (Yao et al., 2022) | https://arxiv.org/abs/2210.03629 |
| RAG 원논문 (Lewis et al., 2020) | https://arxiv.org/abs/2005.11401 |
| OpenAI Function calling 가이드 | https://developers.openai.com/api/docs/guides/function-calling |
| OpenAI 임베딩 가이드 | https://developers.openai.com/api/docs/guides/embeddings |
| OpenAI Chat Completions 레퍼런스 | https://developers.openai.com/api/reference/python/resources/chat/subresources/completions/methods/create |
| Gradio 6 마이그레이션 가이드 | https://gradio.app/api/markdown/guide/gradio-6-migration-guide |

### 부록: 실습 산출물 체크리스트

- [ ] `data/docs.json`, `data/orders.csv` 생성됨
- [ ] `store.search("반품")` 1위가 D01
- [ ] `run_react()`가 3스텝 안에 `Final Answer` 도달
- [ ] `run_fc()`가 `tool_calls` → `role="tool"` 왕복 수행
- [ ] 두 데모 모두 `share=True`로 접속 가능
- [ ] `.env`가 `.gitignore`에 포함됨

---

*이 교안의 코드는 `code/react_agent_lab.ipynb`(코랩)와 `code/nuri_agent.py`(로컬)에 동일하게 들어 있습니다.*
