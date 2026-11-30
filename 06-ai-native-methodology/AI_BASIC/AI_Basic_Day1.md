> **AI 기초 사전 과정 강의 교안** · [📚 목차](AI_Basic.md) · [Day 2 — GPT와 LLM 이해, API로 사용하기 →](AI_Basic_Day2.md)

# Day 1 — AI는 어떻게 배우는가

> 오늘의 질문: **"컴퓨터는 어떻게 스스로 규칙을 찾아낼까?"**

---

## 1교시. 오리엔테이션과 실습 환경 점검

### 🎯 학습 목표
- 3일 과정의 흐름과 본 과정(6과정)과의 관계를 설명할 수 있다.
- 가상환경을 만들고 실습에 필요한 라이브러리를 설치할 수 있다.

### 💡 1-1. 왜 이 과정이 필요한가

지금까지의 개발은 **사람이 모든 코드를 직접 작성**하는 방식이었습니다. 이제는 AI가 코드를 만들고, 리뷰하고, 테스트까지 돕습니다. 이런 방식을 **AI Native 개발**이라고 부릅니다.

```mermaid
flowchart LR
    subgraph OLD["기존 개발"]
        direction LR
        O1["사람이 설계"] --> O2["사람이 코딩"] --> O3["사람이 테스트"] --> O4["사람이 배포"]
    end
    subgraph NEW["AI Native 개발"]
        direction LR
        N1["사람이<br/>설계·지시"] --> N2["AI가<br/>초안 작성"] --> N3["사람이<br/>검토·수정"] --> N4["자동 테스트"] --> N5["자동 품질 검사<br/>(CI)"] --> N6{"배포 게이트<br/>통과?"} -- 예 --> N7["배포"]
    end
    OLD ~~~ NEW
    classDef h fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef ai fill:#fce4ec,stroke:#c2185b,color:#880e4f
    classDef auto fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef gate fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    class O1,O2,O3,O4,N1,N3 h
    class N2 ai
    class N4,N5,N7 auto
    class N6 gate
```

AI Native 개발에서 개발자에게 필요한 능력은 다음 세 가지입니다.

1. **AI를 이해하는 능력**: AI가 어떻게 동작하는지 알아야 잘 시키고, 실수를 알아챌 수 있습니다. → Day 1, Day 2
2. **AI를 다루는 능력**: 프로그램에서 AI 모델을 호출하고 결과를 활용합니다. → Day 2, Day 3
3. **품질을 지키는 능력**: AI가 만든 결과물을 테스트와 자동화로 검증합니다. → Day 3

### 🔧 1-2. 실습 환경 준비

**① Python 버전 확인**

VS Code를 열고 터미널(`` Ctrl + ` ``)에서 입력합니다.

```powershell
python --version
```

`Python 3.10` 이상이면 됩니다. Claude의 Python SDK(`anthropic` 1.x)는 3.10 이상을 요구합니다.

**② 실습 폴더와 가상환경 만들기**

가상환경(venv)은 **프로젝트마다 따로 쓰는 Python 상자**입니다. 이 상자 안에 설치한 라이브러리는 다른 프로젝트에 영향을 주지 않습니다.

```powershell
mkdir ai_basic
cd ai_basic
python -m venv .venv
.venv\Scripts\Activate.ps1
```

프롬프트 앞에 `(.venv)`가 보이면 가상환경이 켜진 것입니다.

> ⚠️ **"스크립트를 실행할 수 없습니다"** 오류가 나면 [부록 B](AI_Basic_Appendix.md#부록-b-자주-나는-오류-해결-가이드)의 B-1을 보세요.

**③ 라이브러리 설치**

`requirements.txt` 파일을 만들고 다음 내용을 적습니다.

```text
openai
anthropic
python-dotenv
requests
tiktoken
pytest
```

| 라이브러리 | 용도 |
|---|---|
| `openai` | GPT 모델을 호출하는 공식 SDK |
| `anthropic` | Claude 모델을 호출하는 공식 SDK |
| `python-dotenv` | `.env` 파일에서 API 키를 읽어옴 |
| `requests` | HTTP 요청을 직접 보낼 때 사용 |
| `tiktoken` | GPT 계열의 토큰 수를 세는 도구 |
| `pytest` | 테스트 자동화 도구 |

```powershell
pip install -r requirements.txt
```

**④ 환경 점검 스크립트**

`day1/check_env.py`

```python
import sys
import importlib

print(f"Python 버전: {sys.version.split()[0]}")

if sys.version_info < (3, 10):
    print("⚠️ Python 3.10 이상이 필요합니다.")

packages = ["openai", "anthropic", "dotenv", "requests", "tiktoken", "pytest"]

for name in packages:
    try:
        module = importlib.import_module(name)
        version = getattr(module, "__version__", "버전 정보 없음")
        print(f"  ✅ {name:10} {version}")
    except ImportError:
        print(f"  ❌ {name:10} 설치되지 않음 → pip install -r requirements.txt")
```

```powershell
python day1/check_env.py
```

모든 항목에 ✅가 나오면 준비 완료입니다.

### ✅ 확인 퀴즈
1. 가상환경을 사용하는 이유를 한 문장으로 설명하세요.
2. AI Native 개발에서 "사람의 역할"은 무엇으로 바뀌나요?

---

## 2교시. AI의 발전사

### 🎯 학습 목표
- AI 발전의 주요 사건을 시대 순으로 설명할 수 있다.
- "규칙 기반 AI"와 "학습 기반 AI"의 차이를 설명할 수 있다.
- 오늘날의 GPT와 Claude가 어떤 흐름에서 나왔는지 이해한다.

### 💡 2-1. 한눈에 보는 AI 연대표

```mermaid
flowchart TB
    subgraph E1["① 탄생과 첫 번째 겨울 (1950~1969)"]
        direction LR
        E1_0["<b>1950</b><br/>튜링 테스트<br/><small>기계가 생각할 수 있는가?</small>"]
        E1_1["<b>1956</b><br/>다트머스 회의<br/><small>인공지능 용어 탄생</small>"]
        E1_2["<b>1958</b><br/>퍼셉트론<br/><small>최초의 학습하는 인공 신경</small>"]
        E1_3["<b>1969</b><br/>퍼셉트론의 한계<br/><small>XOR 문제 → 1차 AI 겨울</small>"]
        E1_0 --> E1_1 --> E1_2 --> E1_3
    end
    subgraph E2["② 규칙 기반 AI와 두 번째 겨울 (1980s~1990s)"]
        direction LR
        E2_0["<b>1980s</b><br/>전문가 시스템<br/><small>사람이 규칙을 직접 입력</small>"]
        E2_1["<b>1986</b><br/>역전파 보급<br/><small>여러 층 신경망 학습 가능</small>"]
        E2_2["<b>1990s</b><br/>2차 AI 겨울<br/><small>규칙 유지보수의 한계</small>"]
        E2_3["<b>1997</b><br/>딥블루<br/><small>체스 세계 챔피언에게 승리</small>"]
        E2_0 --> E2_1 --> E2_2 --> E2_3
    end
    subgraph E3["③ 머신러닝과 딥러닝 (2000s~2016)"]
        direction LR
        E3_0["<b>2000s</b><br/>머신러닝 확산<br/><small>인터넷 데이터 + 통계적 학습</small>"]
        E3_1["<b>2012</b><br/>AlexNet<br/><small>딥러닝 시대 개막</small>"]
        E3_2["<b>2016</b><br/>알파고<br/><small>바둑 최정상급 기사에게 승리</small>"]
        E3_0 --> E3_1 --> E3_2
    end
    subgraph E4["④ Transformer와 생성형 AI (2017~)"]
        direction LR
        E4_0["<b>2017</b><br/>Transformer<br/><small>Attention Is All You Need</small>"]
        E4_1["<b>2018</b><br/>GPT-1, BERT<br/><small>대규모 사전학습</small>"]
        E4_2["<b>2020</b><br/>GPT-3<br/><small>스케일링으로 새 능력</small>"]
        E4_3["<b>2022</b><br/>ChatGPT<br/><small>대화형 AI 대중화</small>"]
        E4_4["<b>2023</b><br/>GPT-4, Claude<br/><small>멀티모달, 긴 문맥</small>"]
        E4_5["<b>2024~</b><br/>AI 에이전트·코딩 도구<br/><small>AI Native 개발</small>"]
        E4_0 --> E4_1 --> E4_2 --> E4_3 --> E4_4 --> E4_5
    end
    E1 --> E2 --> E3 --> E4
    classDef era1 fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef era2 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef era3 fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef era4 fill:#fce4ec,stroke:#c2185b,color:#880e4f
    class E1_0,E1_1,E1_2,E1_3 era1
    class E2_0,E2_1,E2_2,E2_3 era2
    class E3_0,E3_1,E3_2 era3
    class E4_0,E4_1,E4_2,E4_3,E4_4,E4_5 era4
    classDef winter fill:#eceff1,stroke:#455a64,color:#263238,stroke-dasharray:4 3
    class E1_3,E2_2 winter
    style E1 fill:#ffffff,stroke:#9e9e9e,color:#212121
    style E2 fill:#ffffff,stroke:#9e9e9e,color:#212121
    style E3 fill:#ffffff,stroke:#9e9e9e,color:#212121
    style E4 fill:#ffffff,stroke:#9e9e9e,color:#212121
```

### 💡 2-2. 세 번의 큰 흐름

**① 규칙 기반 AI (1950~1980년대)**

사람이 지식을 `if ... then ...` 규칙으로 직접 입력했습니다.

```python
# 규칙 기반 "스팸 메일 판별기"
def is_spam(mail):
    if "무료" in mail and "당첨" in mail:
        return True
    if "광고" in mail:
        return True
    return False
```

- 장점: 동작 이유를 정확히 알 수 있습니다.
- 한계: 세상의 모든 규칙을 사람이 적을 수는 없습니다. "무.료"처럼 살짝만 바꿔도 통과합니다.

**② 머신러닝 (1990~2010년대)**

규칙을 사람이 적지 않고, **데이터를 보여 주면 컴퓨터가 규칙을 찾게** 합니다.

```mermaid
flowchart LR
    subgraph RULE["규칙 기반"]
        direction LR
        RD["데이터"] --> RP["프로그램"]
        RR["규칙<br/>(사람이 작성)"] --> RP
        RP --> RA["답"]
    end
    subgraph ML["머신러닝"]
        direction LR
        MD["데이터"] --> MT["학습"]
        MA["정답<br/>(사람이 제공)"] --> MT
        MT --> MM["규칙 = 모델<br/>(컴퓨터가 찾음)"]
        NEW["새 데이터"] --> MM --> MO["답"]
    end
    RULE ~~~ ML
    classDef human fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef comp fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef out fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    class RR,MA human
    class RP,MT,MM comp
    class RA,MO out
```

**③ 딥러닝과 생성형 AI (2012년 ~ 현재)**

- **딥러닝**: 인공 신경망을 여러 층(deep)으로 쌓아, 사람이 특징을 알려주지 않아도 데이터에서 스스로 특징을 뽑아냅니다.
- **생성형 AI**: 정답을 고르는 것을 넘어 **새로운 글, 이미지, 코드를 만들어** 냅니다. GPT와 Claude가 여기에 속합니다.

### 💡 2-3. AI 용어의 포함 관계

```mermaid
flowchart TB
    subgraph AI["인공지능 (AI) — 사람처럼 생각·판단하는 기계"]
        subgraph ML["머신러닝 (ML) — 데이터로 학습하는 AI"]
            subgraph DL["딥러닝 (DL) — 여러 층의 신경망"]
                subgraph GEN["생성형 AI / LLM"]
                    LLM["GPT, Claude 등"]
                end
            end
        end
    end

    style AI fill:#e3f2fd,stroke:#1565c0,stroke-width:2px,color:#0d47a1
    style ML fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
    style DL fill:#fff3e0,stroke:#ef6c00,stroke-width:2px,color:#e65100
    style GEN fill:#fce4ec,stroke:#c2185b,stroke-width:2px,color:#880e4f
    style LLM fill:#ffffff,stroke:#c2185b,color:#880e4f
```

> 바깥 상자일수록 넓은 개념이고, 안쪽 상자는 바깥 상자에 포함됩니다. 생성형 AI는 딥러닝의 한 종류이고, 딥러닝은 머신러닝의 한 종류입니다.

### 💡 2-4. 왜 지금 AI가 폭발적으로 발전했나

세 가지가 동시에 갖춰졌기 때문입니다.

| 요소 | 내용 |
|---|---|
| **데이터** | 인터넷에 쌓인 엄청난 양의 글, 이미지, 코드 |
| **연산 능력** | GPU(그래픽 카드)로 수많은 계산을 동시에 처리 |
| **알고리즘** | 역전파, Transformer 같은 효율적인 학습 방법 |

### 💡 2-5. 오늘날의 대표 모델

| 회사 | 모델 계열 | 특징 |
|---|---|---|
| OpenAI | GPT | ChatGPT로 대중화. 텍스트·이미지·음성을 다루는 범용 모델 |
| Anthropic | Claude | 긴 문맥 처리, 코딩, 안전성에 강점. Opus(최고 성능), Sonnet(균형), Haiku(빠르고 저렴) 등급 |
| Google | Gemini | 검색·구글 서비스와 연동 |
| Meta 등 | Llama 등 오픈 모델 | 모델을 내려받아 직접 실행할 수 있음 |

> 이 과정의 실습은 **GPT와 Claude**를 사용합니다.

### ✍️ 과제
1. 위의 `is_spam` 함수를 통과하는 스팸 문장을 3개 만들어 보세요. 규칙 기반 방식의 한계를 느껴 봅시다.
2. 연대표에서 "AI 겨울"이 두 번 온 이유를 각각 한 줄로 정리하세요.

### ✅ 확인 퀴즈
3. 규칙 기반 AI와 머신러닝의 가장 큰 차이는 무엇인가요?
4. 2017년에 발표되어 GPT와 Claude의 바탕이 된 모델 구조의 이름은?
5. AI가 최근 급격히 발전한 세 가지 요소는?

---

## 3교시. 학습이란 무엇인가

### 🎯 학습 목표
- 지도학습, 비지도학습, 강화학습을 구분할 수 있다.
- 모델, 파라미터, 손실함수, 경사하강법의 뜻을 설명할 수 있다.
- 경사하강법을 Python으로 직접 구현해 직선을 찾을 수 있다.

### 💡 3-1. 학습의 세 가지 방식

| 방식 | 비유 | 데이터 | 예시 |
|---|---|---|---|
| **지도학습** | 정답지가 있는 문제집으로 공부 | 입력 + 정답 | 스팸 분류, 집값 예측 |
| **비지도학습** | 정답 없이 비슷한 것끼리 묶어 보기 | 입력만 | 고객 그룹 나누기 |
| **강화학습** | 칭찬과 벌점으로 행동을 익히기 | 행동 + 보상 | 알파고, 게임 AI |

> 💡 GPT와 Claude는 이 세 가지를 **모두** 사용합니다. 자세한 내용은 Day 2 1교시에서 다룹니다.

### 💡 3-2. 학습의 핵심 용어

예제로 이해해 봅시다. **공부 시간(x)으로 시험 점수(y)를 예측**하고 싶습니다.

| 공부 시간(x) | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| 점수(y) | 3 | 5 | 7 | 9 | 11 |

사람은 금방 `y = 2x + 1` 이라는 규칙을 찾습니다. 컴퓨터는 어떻게 찾을까요?

| 용어 | 뜻 | 이 예제에서 |
|---|---|---|
| **모델** | 입력을 출력으로 바꾸는 식 | $y = wx + b$ |
| **파라미터** | 모델 안의 조절 가능한 숫자 | `w`(기울기), `b`(절편) |
| **예측값** | 모델이 계산한 답 | $\hat{y} = wx + b$ ($\hat{y}$: 와이 햇) |
| **손실(loss)** | 예측이 정답과 얼마나 틀렸는지 | $(\hat{y} - y)^2$ 의 평균 |
| **학습** | 손실이 작아지도록 파라미터를 고치는 과정 | `w`, `b`를 조금씩 수정 |

> 💡 GPT, Claude 같은 거대 모델도 원리는 같습니다. 다만 파라미터가 2개가 아니라 **수천억 개**입니다.

### 💡 3-3. 손실함수: 얼마나 틀렸나

`w = 1`, `b = 0` 으로 시작하면 예측은 `y = x` 입니다.

| x | 정답 y | 예측 | 오차 | 오차² |
|---|---|---|---|---|
| 1 | 3 | 1 | -2 | 4 |
| 2 | 5 | 2 | -3 | 9 |
| 3 | 7 | 3 | -4 | 16 |
| 4 | 9 | 4 | -5 | 25 |
| 5 | 11 | 5 | -6 | 36 |

손실은 **평균제곱오차(MSE, Mean Squared Error)**로 계산합니다.

$$
L = \frac{1}{n}\sum_{i=1}^{n}\left(\hat{y}_i - y_i\right)^2
$$

| 기호 | 뜻 |
|---|---|
| $n$ | 데이터 개수 (여기서는 5) |
| $\hat{y}_i$ | $i$ 번째 예측값 |
| $y_i$ | $i$ 번째 정답 |
| $\sum$ | 모두 더하기 |

표의 값을 넣으면 다음과 같습니다.

$$
L = \frac{4 + 9 + 16 + 25 + 36}{5} = \frac{90}{5} = 18
$$

오차를 제곱하는 이유는 두 가지입니다. 음수와 양수가 서로 지워지지 않게 하고, 크게 틀린 것에 더 큰 벌점을 주기 위해서입니다.

### 💡 3-4. 경사하강법: 안개 낀 산에서 내려오기

안개가 짙은 산 위에 서 있다고 상상해 보세요. 앞이 보이지 않습니다. 가장 낮은 골짜기(손실이 최소인 곳)로 가려면 어떻게 할까요?

> **발밑의 경사를 느끼고, 내리막 방향으로 한 걸음씩 내려간다.**

**① 손실이라는 "산"의 모양**

3-2의 예제에서 `b = 1`로 고정하고 `w`만 바꿔 가며 손실을 계산하면 아래와 같은 골짜기 모양이 됩니다. 가장 낮은 곳은 정답인 `w = 2`입니다. 파란 점선은 경사하강법이 실제로 지나가는 길입니다.

![경사하강법: 시작점(w=0, 손실 44)에서 중간점(w=1.37, 손실 4.33)을 거쳐 최소점(w=2, 손실 0)까지 손실 곡선을 따라 내려가는 그림](images/gradient_descent.svg)

| 표시 | 위치 | 의미 |
|---|---|---|
| 🔴 ① 시작점 | w = 0, 손실 44 | 아무것도 모르는 상태. 경사가 가파르므로 크게 이동 |
| 🟡 ② 중간점 | w = 1.37, 손실 4.33 | 2걸음 만에 손실이 1/10로 줄어듦. 경사가 완만해져 걸음이 작아짐 |
| 🟢 ③ 최소점 | w = 2, 손실 0 | 골짜기의 바닥 = 정답 `y = 2x + 1` |

**② 한 걸음씩 내려가기**

`w = 0`에서 출발해 학습률 0.02로 내려가면 다음과 같이 움직입니다. 경사가 가파를 때는 크게, 바닥에 가까워질수록 작게 움직입니다.

```mermaid
flowchart LR
    S0(["🧗 출발<br/>w = 0.00<br/>손실 44.0"])
    S1["1걸음<br/>w = 0.88<br/>손실 13.8"]
    S2["2걸음<br/>w = 1.37<br/>손실 4.33"]
    S3["3걸음<br/>w = 1.65<br/>손실 1.36"]
    S4["4걸음<br/>w = 1.80<br/>손실 0.43"]
    G(["🏁 최소점<br/>w = 2.00<br/>손실 0"])

    S0 -- "기울기 −44<br/>큰 걸음" --> S1
    S1 -- "기울기 −24.6" --> S2
    S2 -- "기울기 −13.8" --> S3
    S3 -- "기울기 −7.7" --> S4
    S4 -. "점점 작은 걸음" .-> G

    style S0 fill:#ffebee,stroke:#c62828,stroke-width:2px,color:#b71c1c
    style S1 fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style S2 fill:#fff8e1,stroke:#f9a825,color:#f57f17
    style S3 fill:#f9fbe7,stroke:#9e9d24,color:#827717
    style S4 fill:#f1f8e9,stroke:#558b2f,color:#33691e
    style G fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
```

**③ 이 과정을 반복하는 학습 루프**

```mermaid
flowchart TD
    A["① 예측<br/>y' = w·x + b"] --> B["② 손실 계산<br/>얼마나 틀렸나?"]
    B --> C["③ 기울기 계산<br/>어느 쪽이 내리막인가?"]
    C --> D["④ 파라미터 수정<br/>w ← w − 학습률 × 기울기"]
    D --> E{"손실이 충분히<br/>작아졌나?"}
    E -- "아니오 → 다음 에포크" --> A
    E -- "예" --> F(["✅ 학습 완료"])

    style A fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    style B fill:#fce4ec,stroke:#c2185b,color:#880e4f
    style C fill:#fff3e0,stroke:#ef6c00,color:#e65100
    style D fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    style E fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    style F fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px,color:#1b5e20
```

| 산 비유 | 경사하강법 |
|---|---|
| 현재 위치 | 현재 파라미터 값 |
| 높이 | 손실 |
| 발밑의 경사 | **기울기(gradient)**: 파라미터를 바꾸면 손실이 얼마나 변하는지 |
| 한 걸음의 크기 | **학습률(learning rate)** |
| 걸음 수 | **에포크(epoch)**: 전체 데이터를 한 번 훑는 횟수 |

파라미터를 고치는 공식은 이것 하나입니다.

$$
\text{새 파라미터} = \text{현재 파라미터} - \text{학습률} \times \text{기울기}
$$

기호로 쓰면 다음과 같습니다. ($\eta$ 는 "에타"라고 읽으며 학습률을 뜻합니다.)

$$
w \leftarrow w - \eta \, \frac{\partial L}{\partial w}
\qquad\qquad
b \leftarrow b - \eta \, \frac{\partial L}{\partial b}
$$

> 💡 $\frac{\partial L}{\partial w}$ 는 "$w$ 를 아주 조금 바꿨을 때 손실 $L$ 이 얼마나 변하는가", 즉 **기울기**입니다. 기울기가 양수면 $w$ 를 줄이고, 음수면 $w$ 를 늘립니다. 그래서 항상 **내리막 방향**으로 움직입니다.

- 학습률이 **너무 크면**: 골짜기를 지나쳐 반대편으로 튀어 오릅니다(발산).
- 학습률이 **너무 작으면**: 내려가는 데 시간이 너무 오래 걸립니다.

**④ 함정: 지역 최소점과 전역 최소점**

위의 예제는 골짜기가 하나뿐이라 어디서 출발해도 정답에 도착합니다. 하지만 실제 신경망의 손실은 **골짜기가 여러 개인 울퉁불퉁한 산맥**에 가깝습니다.

![손실 곡선에 골짜기가 두 개 있다. 왼쪽에서 출발한 A는 얕은 지역 최소점(손실 19.8)에 갇히고, 언덕 오른쪽에서 출발한 B는 더 깊은 전역 최소점(손실 7.2)에 도착한다](images/local_global_minima.svg)

| 용어 | 뜻 | 그림에서 |
|---|---|---|
| **지역 최소점** (Local Minimum) | 주변보다는 낮지만 **전체에서 가장 낮지는 않은** 곳 | 🟠 A가 멈춘 곳 (손실 19.8) |
| **전역 최소점** (Global Minimum) | 전체에서 **가장 낮은** 곳 | 🟢 B가 도착한 곳 (손실 7.2) |

경사하강법은 **발밑의 경사만 보고** 움직이기 때문에, 주변이 모두 오르막이면 "여기가 바닥이구나" 하고 멈춥니다. 안개 속에서는 언덕 너머에 더 깊은 골짜기가 있는지 알 수 없습니다.

**지역 최소점에 갇히지 않게 하는 방법 (개념만)**

| 방법 | 아이디어 | 산 비유 |
|---|---|---|
| 여러 번 출발하기 | 시작 위치를 바꿔 여러 번 학습하고 가장 좋은 결과를 고름 | 여러 사람이 다른 곳에서 출발 |
| 모멘텀 (Momentum) | 내려오던 속도(관성)를 유지해 작은 언덕을 넘음 | 굴러 내려오던 공이 작은 턱을 넘어감 |
| 확률적 경사하강법 (SGD) | 데이터 일부만 보고 계산해 생기는 "흔들림"이 얕은 골짜기를 빠져나오게 도움 | 조금씩 비틀거리며 걷기 |
| 학습률 조절 | 처음엔 크게, 나중엔 작게 움직임 | 처음엔 성큼성큼, 바닥 근처에선 조심조심 |

> 💡 다행히 GPT, Claude 같은 거대 모델은 파라미터가 수천억 개라서 손실 지형이 2차원 그림과 매우 다릅니다. 연구에 따르면 이런 고차원에서는 "나쁜 지역 최소점"에 갇히는 일이 생각보다 드물고, 대부분의 골짜기가 충분히 좋은 성능을 냅니다. 그래도 **"경사하강법은 가장 좋은 답을 보장하지 않는다"**는 점은 꼭 기억하세요.

### 🔧 3-5. 실습: 경사하강법으로 직선 찾기

`day1/gradient_descent.py`

```python
# 공부 시간(x)과 점수(y). 정답 규칙은 y = 2x + 1
xs = [1, 2, 3, 4, 5]
ys = [3, 5, 7, 9, 11]

w = 0.0              # 기울기 (처음엔 아무것도 모름)
b = 0.0              # 절편
learning_rate = 0.05
epochs = 2000
n = len(xs)

for epoch in range(epochs + 1):
    # 1) 예측
    preds = [w * x + b for x in xs]

    # 2) 손실 계산 (평균제곱오차)
    errors = [p - y for p, y in zip(preds, ys)]
    loss = sum(e ** 2 for e in errors) / n

    # 3) 기울기 계산 (손실을 w, b로 미분한 값)
    grad_w = 2 * sum(e * x for e, x in zip(errors, xs)) / n
    grad_b = 2 * sum(errors) / n

    # 4) 파라미터 수정 (내리막 방향으로 한 걸음)
    w = w - learning_rate * grad_w
    b = b - learning_rate * grad_b

    if epoch % 200 == 0:
        print(f"epoch {epoch:4d} | loss {loss:10.6f} | w {w:.4f} | b {b:.4f}")

print(f"\n학습 결과: y = {w:.2f}x + {b:.2f}")
print(f"공부 6시간이면 예상 점수: {w * 6 + b:.1f}")
```

실행 결과 (일부):

```
epoch    0 | loss  57.000000 | w 2.5000 | b 0.7000
epoch  200 | loss   0.000034 | w 2.0037 | b 0.9865
epoch  400 | loss   0.000000 | w 2.0001 | b 0.9996
...
epoch 2000 | loss   0.000000 | w 2.0000 | b 1.0000

학습 결과: y = 2.00x + 1.00
공부 6시간이면 예상 점수: 13.0
```

**규칙(`y = 2x + 1`)을 한 번도 알려주지 않았는데** 컴퓨터가 데이터만 보고 찾아냈습니다. 이것이 **학습**입니다.

> 💡 **기울기 공식이 어려워도 괜찮습니다.** 실제 개발에서는 PyTorch 같은 라이브러리가 기울기를 자동으로 계산합니다. 중요한 것은 "**틀린 만큼, 틀린 방향의 반대로 조금씩 고친다**"는 생각입니다.

### 💡 3-6. 과적합: 문제집만 외운 학생

| 상태 | 비유 | 결과 |
|---|---|---|
| **과소적합** | 공부를 덜 함 | 연습 문제도, 시험도 못 품 |
| **적절한 학습** | 원리를 이해함 | 처음 보는 시험 문제도 잘 품 |
| **과적합** | 문제집 답만 외움 | 연습 문제는 만점, 처음 보는 문제는 틀림 |

과적합을 막기 위해 데이터를 **학습용(train)**과 **검증용(validation)**으로 나눕니다. 모델은 학습용으로만 공부하고, 처음 보는 검증용 데이터로 실력을 확인합니다.

### 💡 3-7. 학습과 추론

| 단계 | 하는 일 | 비용 | 누가 하나 |
|---|---|---|---|
| **학습 (Training)** | 데이터로 파라미터를 찾음 | 매우 큼 (수개월, 수천 대의 GPU) | OpenAI, Anthropic 같은 AI 회사 |
| **추론 (Inference)** | 학습된 모델에 질문하고 답을 받음 | 작음 (요청 1건에 몇 원~몇십 원) | **우리** (API 호출) |

> 💡 이 과정에서 우리가 API로 하는 일은 모두 **추론**입니다. 모델을 처음부터 학습시키지 않고, 이미 학습된 모델을 **빌려 씁니다**.

### ✍️ 과제
1. `learning_rate`를 `0.2`로 바꿔 실행해 보세요. 어떤 일이 일어나나요?
2. `learning_rate`를 `0.001`로 바꾸면 2000 에포크 후 `w`, `b`는 어떻게 되나요?
3. `ys`를 `[2, 4, 6, 8, 10]`으로 바꾸면 어떤 식을 찾아내나요?

### ✅ 확인 퀴즈
6. 모델 $y = wx + b$ 에서 "파라미터"는 무엇인가요?
7. 경사하강법에서 학습률이 너무 크면 어떤 문제가 생기나요?
8. 연습 문제는 잘 맞히지만 새로운 문제는 못 맞히는 상태를 무엇이라 하나요?

---

## 4교시. 신경망과 딥러닝

### 🎯 학습 목표
- 퍼셉트론의 구조(입력, 가중치, 편향, 활성화 함수)를 설명할 수 있다.
- 퍼셉트론을 직접 학습시켜 AND, OR 논리를 익히게 할 수 있다.
- 층을 쌓으면(딥러닝) 왜 더 어려운 문제를 풀 수 있는지 이해한다.

### 💡 4-1. 뇌의 뉴런을 흉내 낸 퍼셉트론

```mermaid
flowchart LR
    X1(["입력 x1"]) -- "× 가중치 w1" --> S["합계<br/>x1·w1 + x2·w2 + b"]
    X2(["입력 x2"]) -- "× 가중치 w2" --> S
    B(["편향 b"]) -.-> S
    S --> F{"활성화 함수<br/>0보다 크면 1"}
    F --> Y(["출력"])
    classDef inp fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef sum fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef act fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef out fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef bias fill:#f5f5f5,stroke:#616161,color:#212121
    class X1,X2 inp
    class S sum
    class F act
    class Y out
    class B bias
```

수식으로 쓰면 다음과 같습니다.

$$
z = w_1 x_1 + w_2 x_2 + b
\qquad\qquad
\text{출력} = \begin{cases} 1 & (z > 0) \\ 0 & (z \le 0) \end{cases}
$$

| 구성 요소 | 뜻 | 비유 (점심 메뉴 정하기) |
|---|---|---|
| 입력 x | 판단에 쓰는 정보 | 배고픔 정도, 날씨 |
| 가중치 w | 각 입력이 얼마나 중요한지 | "배고픔이 날씨보다 3배 중요해" |
| 편향 b | 기본 성향 | "원래 밖에 나가는 걸 좋아해" |
| 활성화 함수 | 합계를 보고 최종 결정 | 점수가 0보다 크면 "외식", 아니면 "도시락" |

### 🔧 4-2. 실습: 퍼셉트론으로 AND·OR 학습하기

`day1/perceptron.py`

```python
def step(z):
    """활성화 함수: 0보다 크면 1, 아니면 0"""
    return 1 if z > 0 else 0


def train_perceptron(data, epochs=20, lr=0.1):
    w1, w2, b = 0.0, 0.0, 0.0
    for epoch in range(epochs):
        mistakes = 0
        for (x1, x2), target in data:
            pred = step(x1 * w1 + x2 * w2 + b)
            error = target - pred          # 맞으면 0, 틀리면 +1 또는 -1
            if error != 0:
                mistakes += 1
                # 틀린 만큼 가중치를 고친다 (퍼셉트론 학습 규칙)
                w1 += lr * error * x1
                w2 += lr * error * x2
                b += lr * error
        if mistakes == 0:
            print(f"  {epoch + 1}번째 에포크에 학습 완료!")
            break
    return w1, w2, b


def test(name, data, params):
    w1, w2, b = params
    print(f"[{name}] w1={w1:.1f}, w2={w2:.1f}, b={b:.1f}")
    for (x1, x2), target in data:
        pred = step(x1 * w1 + x2 * w2 + b)
        mark = "✅" if pred == target else "❌"
        print(f"  {x1} {x2} → 예측 {pred} (정답 {target}) {mark}")


AND_DATA = [((0, 0), 0), ((0, 1), 0), ((1, 0), 0), ((1, 1), 1)]
OR_DATA  = [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 1)]
XOR_DATA = [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 0)]

for name, data in [("AND", AND_DATA), ("OR", OR_DATA), ("XOR", XOR_DATA)]:
    params = train_perceptron(data)
    test(name, data, params)
    print()
```

실행해 보면 AND와 OR은 금방 학습되지만, **XOR은 아무리 학습해도 ❌가 남습니다.**

### 💡 4-3. XOR 문제와 첫 번째 AI 겨울

퍼셉트론 하나는 **직선 하나로 영역을 나누는 것**밖에 못 합니다.

**XOR의 네 가지 입력과 출력** — 🟢 초록 = 출력 1, 🔴 빨강 = 출력 0

```mermaid
---
config:
  quadrantChart:
    chartWidth: 520
    chartHeight: 420
    xAxisLabelFontSize: 15
    yAxisLabelFontSize: 15
    xAxisLabelPadding: 14
    yAxisLabelPadding: 24
    pointLabelFontSize: 14
    pointTextPadding: 10
    pointRadius: 12
    quadrantPadding: 20
  themeVariables:
    quadrant1Fill: "#ffebee"
    quadrant2Fill: "#e8f5e9"
    quadrant3Fill: "#ffebee"
    quadrant4Fill: "#e8f5e9"
    quadrantPointTextFill: "#212121"
    quadrantXAxisTextFill: "#212121"
    quadrantYAxisTextFill: "#212121"
---
quadrantChart
    x-axis "x1 = 0" --> "x1 = 1"
    y-axis "x2 = 0" --> "x2 = 1"
    "(0,1) → 1": [0.25, 0.75] color: #2e7d32
    "(1,0) → 1": [0.75, 0.25] color: #2e7d32
    "(0,0) → 0": [0.25, 0.25] color: #c62828
    "(1,1) → 0": [0.75, 0.75] color: #c62828
```

초록 두 칸과 빨강 두 칸이 **대각선으로 엇갈려** 있어서, 어떤 직선을 그어도 초록과 빨강을 한쪽씩 나눌 수 없습니다. 반면 AND는 (1,1)만 1이고, OR은 (0,0)만 0이라서 직선 하나로 나눌 수 있습니다.

1969년 이 한계가 수학적으로 증명되자 신경망 연구는 한동안 멈췄습니다(1차 AI 겨울).

### 💡 4-4. 해결책: 층을 쌓는다 (딥러닝)

퍼셉트론을 **여러 층으로 연결**하면 직선 여러 개를 조합해 복잡한 경계를 만들 수 있습니다.

```mermaid
flowchart LR
    subgraph IN["입력층"]
        X1(["x1"])
        X2(["x2"])
    end
    subgraph HID["은닉층"]
        H1["OR 뉴런"]
        H2["NAND 뉴런"]
    end
    subgraph OUT["출력층"]
        O["AND 뉴런"]
    end
    X1 --> H1 & H2
    X2 --> H1 & H2
    H1 --> O
    H2 --> O
    O --> R(["XOR 결과"])
    classDef inp fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef hid fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef out fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    class X1,X2 inp
    class H1,H2 hid
    class O,R out
```

XOR = (x1 OR x2) AND NOT(x1 AND x2) 이므로, 뉴런 3개로 풀 수 있습니다.

```python
# day1/perceptron.py 아래에 추가
def neuron(x1, x2, w1, w2, b):
    return step(x1 * w1 + x2 * w2 + b)

def xor_network(x1, x2):
    h1 = neuron(x1, x2, 1, 1, -0.5)     # OR
    h2 = neuron(x1, x2, -1, -1, 1.5)    # NAND
    return neuron(h1, h2, 1, 1, -1.5)   # AND

print("[2층 신경망으로 푼 XOR]")
for (x1, x2), target in XOR_DATA:
    print(f"  {x1} {x2} → {xor_network(x1, x2)} (정답 {target})")
```

> 여기서는 가중치를 사람이 직접 정했습니다. 실제 딥러닝에서는 **역전파(Backpropagation)**가 여러 층의 가중치를 자동으로 학습합니다.

### 💡 4-5. 역전파: 책임을 거꾸로 나누기

```mermaid
flowchart LR
    I(["입력"]) == "순전파 (예측)" ==> L1["1층"] ==> L2["2층"] ==> O["출력"] ==> LOSS{"손실 계산<br/>얼마나 틀렸나?"}
    LOSS -. "역전파 (학습)<br/>오차의 책임을 나눔" .-> O
    O -.-> L2 -.-> L1
    classDef f fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef loss fill:#ffebee,stroke:#c62828,color:#b71c1c
    class I,L1,L2,O f
    class LOSS loss
    linkStyle 0,1,2,3 stroke:#1565c0,stroke-width:2px
    linkStyle 4,5,6 stroke:#c62828,stroke-width:2px
```

출력이 틀렸을 때 **"이 오차는 각 가중치 책임이 얼마인가"**를 출력층부터 거꾸로 계산해, 책임만큼 가중치를 고칩니다. 3교시의 경사하강법을 여러 층에 적용하는 방법입니다.

### 💡 4-6. 활성화 함수

| 함수 | 모양 | 쓰임 |
|---|---|---|
| Step | 0 또는 1 | 초기 퍼셉트론 (미분이 안 되어 역전파에 부적합) |
| Sigmoid | 0~1 사이의 부드러운 S자 | 확률 출력 |
| ReLU | 0보다 작으면 0, 크면 그대로 | 현대 딥러닝의 기본 |
| Softmax | 여러 값을 합이 1인 확률로 변환 | **다음 단어 고르기** (GPT, Claude의 출력층) |

> 💡 Softmax는 Day 2에서 temperature를 배울 때 다시 나옵니다.

### 💡 4-7. "깊다(Deep)"의 의미

층이 깊어질수록 더 추상적인 특징을 스스로 배웁니다. 이미지 인식을 예로 들면 다음과 같습니다.

```mermaid
flowchart LR
    A["1층<br/>선, 모서리"] --> B["2층<br/>동그라미, 네모"] --> C["3층<br/>눈, 코, 바퀴"] --> D["4층<br/>얼굴, 자동차"]
    classDef a fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef b fill:#bbdefb,stroke:#1565c0,color:#0d47a1
    classDef c fill:#90caf9,stroke:#0d47a1,color:#0d47a1
    classDef d fill:#64b5f6,stroke:#0d47a1,color:#0d2a5c
    class A a
    class B b
    class C c
    class D d
```

사람이 "눈은 이렇게 생겼다"고 알려주지 않아도 됩니다. 이것이 2012년 이후 딥러닝이 기존 방식을 압도한 이유입니다.

### ✍️ 과제
1. NAND(AND의 반대) 데이터를 만들어 `train_perceptron`으로 학습시켜 보세요.
2. `xor_network`의 가중치 중 하나를 바꾸면 결과가 어떻게 달라지는지 관찰하세요.

### ✅ 확인 퀴즈
9. 퍼셉트론 하나로 XOR 문제를 풀 수 없는 이유는?
10. 여러 층 신경망의 가중치를 학습시키는 알고리즘의 이름은?

---

## 5교시. 언어를 숫자로: 토큰과 임베딩

### 🎯 학습 목표
- 토큰과 토크나이저가 무엇인지 설명하고, 텍스트의 토큰 수를 셀 수 있다.
- 토큰 수가 API 비용과 어떤 관계인지 이해한다.
- 임베딩과 코사인 유사도의 의미를 이해하고 직접 계산할 수 있다.

### 💡 5-1. 컴퓨터는 숫자만 안다

신경망은 숫자만 계산할 수 있습니다. 그래서 글을 숫자로 바꾸는 두 단계를 거칩니다.

```mermaid
flowchart LR
    T(["#quot;안녕하세요#quot;<br/><small>글자</small>"]) --> TK["토큰화<br/><small>조각으로 자름</small>"]
    TK --> ID["[12345, 678]<br/><small>토큰 번호(ID)</small>"]
    ID --> EM["임베딩<br/><small>숫자 벡터로 변환</small>"]
    EM --> V(["[[0.12, -0.5, ...], ...]<br/><small>의미를 담은 숫자 벡터</small>"])
    classDef t fill:#f5f5f5,stroke:#616161,color:#212121
    classDef step fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef data fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef v fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    class T t
    class TK,EM step
    class ID data
    class V v
```

### 💡 5-2. 토큰이란

**토큰**은 모델이 글을 처리하는 **최소 단위 조각**입니다. 단어 하나일 수도, 단어의 일부일 수도 있습니다.

```
"I love programming"   →  ["I", " love", " programming"]           3 토큰
"unbelievable"         →  ["un", "bel", "ievable"]                   단어 일부로 쪼개짐
"인공지능을 배웁니다"     →  ["인공", "지능", "을", " 배", "웁", "니다"]  (예시)
```

> 실제 조각은 모델의 **토크나이저**에 따라 다릅니다. GPT와 Claude는 서로 다른 토크나이저를 씁니다.

**토큰이 중요한 이유**

| 항목 | 토큰과의 관계 |
|---|---|
| **비용** | API 요금은 "입력 토큰 수 + 출력 토큰 수"로 계산 |
| **길이 제한** | 모델이 한 번에 볼 수 있는 양(컨텍스트 윈도우)도 토큰 단위 |
| **속도** | 출력 토큰이 많을수록 응답이 느려짐 |

### 🔧 5-3. 실습: 토큰 수 세어 보기

`tiktoken`은 OpenAI가 공개한 GPT 계열 토크나이저입니다.

`day1/tokens.py`

```python
import tiktoken

# o200k_base: 최신 GPT 모델들이 사용하는 토크나이저
enc = tiktoken.get_encoding("o200k_base")

samples = [
    "Hello, world!",
    "안녕하세요, 세계!",
    "Artificial intelligence is changing software development.",
    "인공지능이 소프트웨어 개발 방식을 바꾸고 있습니다.",
    "def add(a, b):\n    return a + b",
]

for text in samples:
    ids = enc.encode(text)
    pieces = [enc.decode([i]) for i in ids]
    print(f"[{len(ids):2d} 토큰] {text!r}")
    print(f"         ID   : {ids}")
    print(f"         조각 : {pieces}\n")
```

관찰할 점:
- 같은 뜻이라도 언어에 따라 토큰 수가 다릅니다.
- 한글 한 글자가 여러 토큰(또는 깨진 조각)으로 쪼개지기도 합니다.
- 코드의 공백과 줄바꿈도 토큰입니다.

> 💡 **Claude의 토큰 수**는 tiktoken으로 셀 수 없습니다. Claude는 API의 `count_tokens` 기능으로 정확히 셉니다. Day 2 5교시에서 실습합니다.

### 💡 5-4. 임베딩: 의미를 좌표로

토큰 ID는 그냥 번호일 뿐, 의미가 없습니다(12345번과 12346번이 비슷한 뜻은 아닙니다). 그래서 각 토큰을 **의미를 담은 숫자 목록(벡터)**으로 바꿉니다. 이것을 **임베딩**이라 합니다.

**지도 비유**: 모든 단어를 의미 지도 위의 한 점으로 놓습니다. 뜻이 비슷한 단어는 가까이 놓입니다.

**의미 지도** — 뜻이 비슷한 단어는 가까이 놓인다

```mermaid
---
config:
  quadrantChart:
    chartWidth: 520
    chartHeight: 420
    xAxisLabelFontSize: 15
    yAxisLabelFontSize: 15
    xAxisLabelPadding: 14
    yAxisLabelPadding: 24
    quadrantLabelFontSize: 14
    pointLabelFontSize: 14
    pointTextPadding: 8
    pointRadius: 8
    quadrantPadding: 20
  themeVariables:
    quadrant1Fill: "#fce4ec"
    quadrant2Fill: "#e3f2fd"
    quadrant3Fill: "#f5f5f5"
    quadrant4Fill: "#fdf2f6"
    quadrant1TextFill: "#880e4f"
    quadrant2TextFill: "#0d47a1"
    quadrant3TextFill: "#424242"
    quadrant4TextFill: "#880e4f"
    quadrantPointTextFill: "#212121"
    quadrantXAxisTextFill: "#212121"
    quadrantYAxisTextFill: "#212121"
---
quadrantChart
    x-axis "남성적" --> "여성적"
    y-axis "평범" --> "왕족"
    quadrant-1 "여성 · 왕족"
    quadrant-2 "남성 · 왕족"
    quadrant-3 "남성 · 평범"
    quadrant-4 "여성 · 평범"
    "왕": [0.2, 0.7] color: #1565c0
    "여왕": [0.8, 0.7] color: #c2185b
    "남자": [0.2, 0.3] color: #1565c0
    "여자": [0.8, 0.3] color: #c2185b
    "사과": [0.55, 0.1] color: #2e7d32
```

실제 모델의 임베딩은 2차원이 아니라 **수백~수천 차원**입니다.

### 💡 5-5. 코사인 유사도: 방향이 얼마나 비슷한가

두 벡터가 가리키는 **방향이 얼마나 비슷한지**를 -1 ~ 1 사이 숫자로 나타냅니다.

| 값 | 의미 |
|---|---|
| 1에 가까움 | 거의 같은 방향 (의미가 비슷) |
| 0 근처 | 관계없음 |
| -1에 가까움 | 반대 방향 |

$$
\text{코사인 유사도}(A, B) = \frac{A \cdot B}{\lVert A \rVert \, \lVert B \rVert}
= \frac{\sum_{i} a_i b_i}{\sqrt{\sum_{i} a_i^2}\;\sqrt{\sum_{i} b_i^2}}
$$

| 기호 | 뜻 | 코드 (`embedding.py`) |
|---|---|---|
| $A \cdot B$ | 내적: 같은 위치끼리 곱해서 모두 더한 값 | `dot(a, b)` |
| $\lVert A \rVert$ | 벡터의 길이 | `norm(a)` |

### 🔧 5-6. 실습: 장난감 임베딩으로 유사도 계산

실제 임베딩 대신, 이해를 돕기 위해 사람이 만든 3차원 벡터를 씁니다. 각 차원은 [왕족성, 여성성, 과일성]을 뜻한다고 가정합니다.

`day1/embedding.py`

```python
import math

embeddings = {
    "왕":   [0.9, 0.1, 0.0],
    "여왕": [0.9, 0.9, 0.0],
    "남자": [0.1, 0.1, 0.0],
    "여자": [0.1, 0.9, 0.0],
    "사과": [0.0, 0.2, 0.9],
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def cosine_similarity(a, b):
    return dot(a, b) / (norm(a) * norm(b))


# 1) 단어 쌍의 유사도
pairs = [("왕", "여왕"), ("남자", "여자"), ("왕", "사과"), ("여왕", "여자")]
for w1, w2 in pairs:
    sim = cosine_similarity(embeddings[w1], embeddings[w2])
    print(f"{w1:3} ↔ {w2:3} : {sim:.3f}")

# 2) 단어 연산: 왕 - 남자 + 여자 = ?
result = [k - m + w for k, m, w in
          zip(embeddings["왕"], embeddings["남자"], embeddings["여자"])]
print(f"\n왕 - 남자 + 여자 = {[round(v, 2) for v in result]}")

best = max(embeddings, key=lambda word: cosine_similarity(result, embeddings[word]))
print(f"가장 가까운 단어: {best}")
```

실행 결과:

```
왕   ↔ 여왕  : 0.781
남자  ↔ 여자  : 0.781
왕   ↔ 사과  : 0.024
여왕  ↔ 여자  : 0.781

왕 - 남자 + 여자 = [0.9, 0.9, 0.0]
가장 가까운 단어: 여왕
```

"왕 − 남자 + 여자 = 여왕"처럼 **의미를 계산**할 수 있다는 것이 임베딩의 힘입니다.

> 💡 **본 과정 미리 보기**: 임베딩은 7과정의 **RAG**와 **벡터 DB**의 핵심입니다. "질문과 의미가 가장 비슷한 문서"를 코사인 유사도로 찾습니다.

### ✍️ 과제
1. `"바나나": [0.0, 0.1, 0.95]`를 추가하고 `"사과"`와의 유사도를 구하세요.
2. `tokens.py`에 여러분의 자기소개 문장을 한글과 영어로 넣어 토큰 수를 비교하세요.

### ✅ 확인 퀴즈
11. API 비용은 어떤 단위로 계산되나요?
12. 코사인 유사도가 1에 가깝다는 것은 무슨 뜻인가요?

---

## 6교시. Transformer와 어텐션

### 🎯 학습 목표
- Transformer 이전 방식(RNN)의 한계를 설명할 수 있다.
- 셀프 어텐션의 직관(Query, Key, Value)을 설명할 수 있다.
- 작은 숫자로 어텐션 가중치를 직접 계산해 볼 수 있다.

### 💡 6-1. Transformer 이전: 한 단어씩 차례로 읽기 (RNN)

```mermaid
flowchart LR
    W1["나는"] --> W2["어제"] --> W3["친구와"] --> W4["영화를"] --> W5["봤는데"] --> W6["그것은"] --> W7["..."]
    W4 -. "기억이 점점 흐려짐 😵" .-> W6
    classDef w fill:#f5f5f5,stroke:#616161,color:#212121
    classDef key fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef q fill:#ffebee,stroke:#c62828,color:#b71c1c
    class W1,W2,W3,W5,W7 w
    class W4 key
    class W6 q
```

| 문제 | 설명 |
|---|---|
| 느림 | 앞 단어를 다 읽어야 다음으로 넘어가므로 **병렬 처리가 불가능** |
| 잊어버림 | 문장이 길어지면 앞부분 정보가 흐려짐 ("그것은"이 무엇인지 잊음) |

### 💡 6-2. Transformer: 모든 단어를 한 번에 보며 관계를 계산

2017년 논문 **"Attention Is All You Need"**는 순서대로 읽는 대신, **모든 단어가 서로를 동시에 쳐다보게** 했습니다.

**"그것은"이 각 단어를 주목하는 정도 (어텐션 가중치)** → "영화를"에 집중

```mermaid
---
config:
  xyChart:
    width: 760
    height: 380
    titleFontSize: 16
    titlePadding: 14
    yAxis:
      labelPadding: 10
  themeVariables:
    xyChart:
      plotColorPalette: "#ef6c00"
---
xychart-beta
    title "어텐션 가중치"
    x-axis ["나는", "어제", "친구와", "영화를", "봤는데", "그것은", "정말", "재미있었다"]
    y-axis 0 --> 0.8
    bar [0.02, 0.03, 0.05, 0.70, 0.10, 0.05, 0.02, 0.03]
```

| 장점 | 이유 |
|---|---|
| 빠름 | 모든 단어를 동시에 계산 → GPU로 병렬 처리 |
| 긴 문맥 | 멀리 떨어진 단어와도 직접 연결 |
| 확장성 | 모델을 키울수록 성능이 계속 좋아짐 → GPT, Claude 탄생 |

### 💡 6-3. 셀프 어텐션: 도서관 검색 비유

각 단어는 세 가지 역할을 동시에 가집니다.

| 역할 | 비유 | 의미 |
|---|---|---|
| **Query (질문)** | 내가 찾는 책의 검색어 | "나는 어떤 정보가 필요한가?" |
| **Key (색인)** | 각 책의 표지 제목 | "나는 이런 정보를 가지고 있다" |
| **Value (내용)** | 책의 실제 내용 | "선택되면 전달할 정보" |

**계산 순서**

```mermaid
flowchart LR
    Q(["Query<br/>내 질문"]) --> S1
    K(["Key<br/>각 단어의 색인"]) --> S1
    S1["① 점수<br/>Query · Key"] --> S2["② 조정<br/>점수 ÷ √차원수"]
    S2 --> S3["③ 가중치<br/>softmax → 합이 1"]
    S3 --> S4["④ 결과<br/>Σ 가중치 × Value"]
    V(["Value<br/>각 단어의 내용"]) --> S4
    S4 --> OUT(["문맥이 반영된<br/>새 벡터"])
    classDef q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef k fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef v fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef step fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef out fill:#fce4ec,stroke:#c2185b,color:#880e4f
    class Q q
    class K k
    class V v
    class S1,S2,S3,S4 step
    class OUT out
```

①~④를 한 줄로 쓰면 Transformer 논문의 유명한 수식이 됩니다.

$$
\text{Attention}(Q, K, V) = \text{softmax}\!\left(\frac{QK^{\top}}{\sqrt{d}}\right) V
$$

| 기호 | 뜻 | 계산 순서 |
|---|---|---|
| $QK^{\top}$ | 모든 Query와 Key의 내적 | ① 점수 |
| $\sqrt{d}$ | 벡터 차원 수 $d$ 의 제곱근으로 나눔 | ② 조정 |
| $\text{softmax}$ | 합이 1인 비율로 변환 | ③ 가중치 |
| $\times V$ | 비율만큼 Value를 섞음 | ④ 결과 |

### 🔧 6-4. 실습: 어텐션 가중치 직접 계산하기

단어 3개("고양이가", "생선을", "먹었다")에 대해 2차원 Q, K, V 벡터를 정해 두고 계산합니다.

`day1/attention.py`

```python
import math

words = ["고양이가", "생선을", "먹었다"]

# 실제 모델에서는 학습으로 정해지는 값. 여기서는 예시로 직접 정함
Q = {"고양이가": [1.0, 0.0], "생선을": [0.0, 1.0], "먹었다": [1.0, 1.0]}
K = {"고양이가": [1.0, 0.2], "생선을": [0.2, 1.0], "먹었다": [0.5, 0.5]}
V = {"고양이가": [1.0, 0.0], "생선을": [0.0, 1.0], "먹었다": [0.5, 0.5]}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def softmax(scores):
    exps = [math.exp(s) for s in scores]
    total = sum(exps)
    return [e / total for e in exps]


d = 2  # 벡터 차원 수

for word in words:
    # ①② 점수 계산 후 √d로 나누기
    scores = [dot(Q[word], K[other]) / math.sqrt(d) for other in words]
    # ③ softmax로 비율 만들기
    weights = softmax(scores)
    # ④ 가중치만큼 Value를 섞기
    output = [sum(w * V[other][i] for w, other in zip(weights, words))
              for i in range(d)]

    print(f"[{word}] 가 각 단어를 주목하는 정도")
    for other, w in zip(words, weights):
        bar = "█" * int(w * 30)
        print(f"   {other:5} {w:.2f} {bar}")
    print(f"   → 문맥이 반영된 새 벡터: {[round(v, 2) for v in output]}\n")
```

실행 결과 (일부):

```
[고양이가] 가 각 단어를 주목하는 정도
   고양이가  0.44 █████████████
   생선을   0.25 ███████
   먹었다   0.31 █████████
   → 문맥이 반영된 새 벡터: [0.6, 0.4]
...
[먹었다] 가 각 단어를 주목하는 정도
   고양이가  0.35 ██████████
   생선을   0.35 ██████████
   먹었다   0.30 █████████
   → 문맥이 반영된 새 벡터: [0.5, 0.5]
```

"먹었다"의 결과를 보면 "고양이가"(누가)와 "생선을"(무엇을)에 고르게 주목합니다. 이렇게 어텐션을 거친 각 단어의 벡터에는 **주변 문맥 정보가 섞여 들어갑니다.**

### 💡 6-5. Transformer의 전체 구조 (간단히)

```mermaid
flowchart TB
    IN(["입력 문장"]) --> EMB["토큰화 + 임베딩<br/>+ 위치 정보 (단어 순서)"]
    subgraph BLOCK["Transformer 블록 × N층 (대형 모델은 수십~100층 이상)"]
        direction TB
        ATT["셀프 어텐션<br/>단어끼리 관계 파악"] --> FF["피드포워드 신경망<br/>각 단어 정보를 가공"]
    end
    EMB --> ATT
    FF --> OUT["출력층 + Softmax"]
    OUT --> P(["다음 토큰의 확률"])
    classDef io fill:#f5f5f5,stroke:#616161,color:#212121
    classDef emb fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef att fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef ff fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef out fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    class IN,P io
    class EMB emb
    class ATT att
    class FF ff
    class OUT out
    style BLOCK fill:#fafafa,stroke:#9e9e9e,stroke-dasharray:5 5,color:#424242
```

| 구조 | 대표 모델 | 잘하는 일 |
|---|---|---|
| **인코더** 중심 | BERT | 문장 이해, 분류 |
| **디코더** 중심 | **GPT, Claude** | 다음 토큰을 이어 쓰며 **글 생성** |
| 인코더 + 디코더 | T5, 초기 번역기 | 번역, 요약 |

### 💡 6-6. 멀티헤드 어텐션

어텐션을 **여러 개(헤드)** 동시에 돌려 서로 다른 관계를 봅니다.

- 헤드 1: 문법 관계 (주어-동사)
- 헤드 2: 지시 관계 ("그것" → "영화")
- 헤드 3: 의미 관계 ("생선" ↔ "먹다")

### 📝 Day 1 정리

| 교시 | 핵심 한 줄 |
|---|---|
| 1 | AI Native 개발 = AI가 초안, 사람이 검토, 자동화가 검증 |
| 2 | 규칙 기반 → 머신러닝 → 딥러닝 → Transformer → 생성형 AI |
| 3 | 학습 = 손실이 줄어드는 방향으로 파라미터를 조금씩 고치는 것 |
| 4 | 층을 쌓으면 복잡한 문제를 풀 수 있고, 역전파로 학습한다 |
| 5 | 글은 토큰 → 임베딩(의미 벡터)으로 바뀌고, 비용은 토큰 단위 |
| 6 | 어텐션은 모든 단어가 서로를 보며 문맥을 섞는 계산 |

### ✍️ 과제
1. `attention.py`에서 `Q["먹었다"]`를 `[1.0, 0.0]`으로 바꾸면 가중치가 어떻게 달라지나요? 이유를 설명해 보세요.
2. RNN과 Transformer의 차이를 친구에게 설명하듯 3문장으로 써 보세요.

### ✅ 확인 퀴즈
13. Transformer가 RNN보다 학습이 빠른 이유는?
14. 셀프 어텐션의 Query, Key, Value를 도서관에 비유해 설명하세요.
15. GPT와 Claude는 Transformer의 어떤 부분(인코더/디코더)을 중심으로 만든 모델인가요?

---

[📚 목차](AI_Basic.md) · [Day 2 — GPT와 LLM 이해, API로 사용하기 →](AI_Basic_Day2.md)
