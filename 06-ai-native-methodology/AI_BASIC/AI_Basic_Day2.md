> **AI 기초 사전 과정 강의 교안** · [← Day 1 — AI는 어떻게 배우는가](AI_Basic_Day1.md) · [📚 목차](AI_Basic.md) · [Day 3 — AI Native 개발과 품질 자동화 입문 →](AI_Basic_Day3.md)

# Day 2 — GPT와 LLM 이해, API로 사용하기

> 오늘의 질문: **"ChatGPT와 Claude는 어떻게 대답을 만들어 내고, 내 프로그램에서는 어떻게 쓸까?"**

---

## 1교시. GPT와 LLM의 원리

### 🎯 학습 목표
- LLM이 "다음 토큰 예측"으로 글을 만든다는 것을 설명할 수 있다.
- 사전학습 → 지도 미세조정(SFT) → RLHF의 3단계 학습 과정을 설명할 수 있다.
- 컨텍스트 윈도우, 환각(Hallucination)의 의미와 주의점을 이해한다.

### 💡 1-1. LLM이란

**LLM(Large Language Model, 대규모 언어 모델)** = 엄청난 양의 글로 학습한, 파라미터가 매우 많은 Transformer 디코더 모델

| 이름 | 뜻 |
|---|---|
| **G**enerative | 생성형: 새 글을 만들어 냄 |
| **P**re-trained | 사전학습: 미리 방대한 글로 학습함 |
| **T**ransformer | Day 1에서 배운 모델 구조 |

### 💡 1-2. LLM이 하는 일은 단 하나: 다음 토큰 맞히기

```mermaid
flowchart TB
    IN(["입력: 대한민국의 수도는"]) --> M["모델: 다음 토큰 후보의 확률 계산"]
    M --> C1["서울 85%"]
    M --> C2["어디 5%"]
    M --> C3["세종 3%"]
    M --> C4["..."]
    C1 == "하나를 고름" ==> O1(["출력: 대한민국의 수도는 서울"])
    O1 -. "다시 입력으로 넣음 (반복)" .-> M
    O1 --> O2(["최종: 대한민국의 수도는 서울입니다."])
    classDef io fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef m fill:#f3e5f5,stroke:#6a1b9a,color:#4a148c
    classDef win fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef lose fill:#f5f5f5,stroke:#616161,color:#212121
    classDef out fill:#fce4ec,stroke:#c2185b,color:#880e4f
    class IN io
    class M m
    class C1 win
    class C2,C3,C4 lose
    class O1,O2 out
```

이렇게 **한 토큰씩 예측해서 붙이고, 다시 예측하는 과정을 반복**합니다. 이것을 **자기회귀(autoregressive) 생성**이라고 합니다. ChatGPT의 답이 한 글자씩 나타나는 것도 이 때문입니다.

> 💡 "다음 단어 맞히기"만으로 번역, 요약, 코딩이 가능한 이유: 다음 단어를 **정말 잘** 맞히려면 문법, 사실, 논리, 코드의 규칙까지 모두 알아야 하기 때문입니다.

### 🔧 1-3. 실습: 세상에서 가장 작은 언어 모델 만들기

수천억 개 파라미터 대신, **"어떤 단어 다음에 어떤 단어가 몇 번 나왔는지"를 세는 것**만으로 언어 모델을 만들어 봅니다(바이그램 모델).

`day2/tiny_lm.py`

```python
import random
from collections import defaultdict, Counter

corpus = """
나는 파이썬을 좋아한다
나는 인공지능을 공부한다
나는 인공지능을 좋아한다
인공지능은 데이터로 학습한다
파이썬은 인공지능 개발에 쓰인다
인공지능은 코드를 작성한다
나는 코드를 공부한다
"""

# 1) 학습: 각 단어 다음에 어떤 단어가 몇 번 나왔는지 센다
next_words = defaultdict(Counter)
for line in corpus.strip().splitlines():
    tokens = line.split() + ["<끝>"]
    for current, nxt in zip(tokens, tokens[1:]):
        next_words[current][nxt] += 1

# 2) 학습 결과 확인: "나는" 다음 단어의 확률
counts = next_words["나는"]
total = sum(counts.values())
print("'나는' 다음 단어 확률:")
for word, c in counts.most_common():
    print(f"  {word:8} {c / total:.0%}")


# 3) 생성: 확률에 따라 다음 단어를 뽑고, 다시 반복
def generate(start, max_len=10):
    words = [start]
    for _ in range(max_len):
        candidates = next_words.get(words[-1])
        if not candidates:
            break
        choice = random.choices(list(candidates), weights=list(candidates.values()))[0]
        if choice == "<끝>":
            break
        words.append(choice)
    return " ".join(words)


print("\n생성 결과:")
for _ in range(5):
    print("  ", generate("나는"))
```

실행할 때마다 결과가 달라집니다. 학습 데이터에 **없던 문장**도 만들어집니다(예: "나는 코드를 작성한다"). "코드를" 다음에 "작성한다"와 "공부한다"가 모두 나온 적이 있기 때문입니다.

| 이 장난감 모델 | GPT·Claude |
|---|---|
| 바로 앞 단어 1개만 봄 | 앞의 수십만~백만 토큰을 모두 봄 (어텐션) |
| 단어 횟수를 셈 | 수천억 개 파라미터를 경사하강법으로 학습 |
| 문장 6개로 학습 | 인터넷 규모의 글과 코드로 학습 |

**원리(다음 토큰 확률 → 하나 고르기 → 반복)는 같습니다.**

### 💡 1-4. GPT·Claude가 만들어지는 3단계

```mermaid
flowchart LR
    subgraph G1["① 사전학습 (Pre-training)"]
        direction TB
        P["인터넷의 방대한 글·책·코드로<br/>다음 토큰 맞히기 학습<br/><i>자기지도 학습</i>"]
        PR(["결과: 박식하지만<br/>말을 안 듣는 모델"])
        P --> PR
    end
    subgraph G2["② 지도 미세조정 (SFT)"]
        direction TB
        S["사람이 쓴 좋은 질문-답변<br/>예시로 대화법 학습<br/><i>지도학습</i>"]
        SR(["결과: 질문에<br/>답하는 비서"])
        S --> SR
    end
    subgraph G3["③ 인간 피드백 강화학습 (RLHF)"]
        direction TB
        R["사람이 답변에 순위를 매기면<br/>더 좋은 답변을 하도록 강화<br/><i>강화학습</i>"]
        RR(["결과: 도움이 되고 정직하고<br/>안전한 비서"])
        R --> RR
    end
    G1 ==> G2 ==> G3
    classDef p fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef s fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef r fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef res fill:#ffffff,stroke:#616161,color:#212121
    class P p
    class S s
    class R r
    class PR,SR,RR res
    style G1 fill:#f5faff,stroke:#1565c0,color:#0d47a1
    style G2 fill:#fffaf3,stroke:#ef6c00,color:#e65100
    style G3 fill:#f5fbf5,stroke:#2e7d32,color:#1b5e20
```

> 💡 Day 1 3교시에서 배운 **세 가지 학습 방식이 모두** 사용됩니다.

### 💡 1-5. 스케일링 법칙: 크게 만들면 똑똑해진다

모델 크기(파라미터 수), 데이터 양, 연산량을 함께 늘리면 성능이 꾸준히 좋아집니다. 어느 규모를 넘으면 작은 모델에는 없던 능력(복잡한 추론, 코딩 등)이 나타나기도 합니다.

### 💡 1-6. 추론(Reasoning) 모델

최신 모델은 답하기 전에 **속으로 생각하는 단계**를 거칩니다.

```mermaid
flowchart LR
    Q(["질문"]) --> T["💭 생각 (thinking)<br/>문제를 나눠 보자 → A를 계산 → 검산"]
    T --> A(["최종 답변"])
    classDef q fill:#e3f2fd,stroke:#1565c0,color:#0d47a1
    classDef t fill:#fffde7,stroke:#f9a825,color:#f57f17
    classDef a fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    class Q q
    class T t
    class A a
```

- OpenAI의 GPT-5 계열, Anthropic의 최신 Claude 모델 등이 이 방식을 사용합니다.
- 생각을 많이 할수록 어려운 문제를 잘 풀지만, **토큰(비용)과 시간이 더 듭니다.**
- 생각의 양은 **effort(노력 수준)** 파라미터로 조절합니다(2교시, 5교시에서 실습).

### 💡 1-7. 컨텍스트 윈도우: 모델의 작업 기억

모델이 **한 번에 볼 수 있는 토큰의 최대량**입니다. 입력(질문 + 대화 기록 + 첨부 문서)과 출력이 모두 여기에 들어가야 합니다.

| 비유 | 설명 |
|---|---|
| 책상 크기 | 책상이 크면 자료를 많이 펼쳐 놓고 일할 수 있음 |
| 넘치면? | 오래된 대화나 문서를 잘라내야 함 |

> 최신 Claude 모델은 100만 토큰(책 몇 권 분량)까지 다룰 수 있습니다.

⚠️ **LLM은 기억이 없습니다.** API는 요청마다 독립적입니다. 대화를 이어가려면 **이전 대화 전체를 매번 다시 보내야** 합니다(5교시 실습).

### 💡 1-8. 환각 (Hallucination)

LLM은 "사실"을 찾아보는 것이 아니라 **"그럴듯한 다음 토큰"**을 만듭니다. 그래서 존재하지 않는 함수, 가짜 논문, 틀린 숫자를 **자신 있게** 말할 수 있습니다.

| 상황 | 예시 |
|---|---|
| 없는 API 만들기 | `pandas.read_magic()` 같은 존재하지 않는 함수 사용 |
| 틀린 사실 | 존재하지 않는 법 조항 인용 |
| 오래된 정보 | 학습 이후에 바뀐 라이브러리 사용법 |

**대응 방법**: 공식 문서로 확인, **테스트 코드로 검증**(Day 3), 근거 자료를 함께 제공(RAG, 7과정)

> 💡 이것이 AI Native 개발에서 **"AI가 만든 코드는 반드시 검증한다"**가 첫 번째 원칙인 이유입니다.

### ✍️ 과제
1. `tiny_lm.py`의 `corpus`에 여러분이 만든 문장 5개를 추가하고, 생성 결과가 어떻게 달라지는지 관찰하세요.
2. `generate("인공지능은")`을 실행해 보세요.

### ✅ 확인 퀴즈
16. LLM이 글을 생성하는 기본 원리를 한 문장으로 설명하세요.
17. 사전학습, SFT, RLHF는 각각 무엇을 배우는 단계인가요?
18. API로 대화를 이어가려면 왜 이전 대화를 매번 다시 보내야 하나요?

---

## 2교시. 모델 튜닝과 생성 파라미터

> 🔗 본 과정 **6-3. 모델 튜닝 개념 이해**의 사전 학습입니다.

### 🎯 학습 목표
- 프롬프트 엔지니어링, RAG, 파인튜닝의 차이와 사용 시점을 설명할 수 있다.
- temperature, top_p, max_tokens, effort의 의미를 설명할 수 있다.
- temperature가 확률 분포를 어떻게 바꾸는지 시뮬레이션으로 확인할 수 있다.

### 💡 2-1. 모델을 내 목적에 맞추는 세 가지 방법

| 방법 | 비유 | 하는 일 | 비용·난이도 | 언제 쓰나 |
|---|---|---|---|---|
| **프롬프트 엔지니어링** | 일을 시킬 때 지시를 잘 하기 | 질문과 지시문을 다듬음 | 매우 낮음 | **항상 가장 먼저** |
| **RAG** (검색 증강 생성) | 오픈북 시험 | 관련 문서를 찾아 질문과 함께 제공 | 중간 | 사내 문서, 최신 정보가 필요할 때 |
| **파인튜닝** | 직원 재교육 | 내 데이터로 모델을 추가 학습 | 높음 | 특정 말투·형식을 대량으로 일관되게 낼 때 |

```mermaid
flowchart LR
    P["① 프롬프트 개선<br/><small>비용·난이도 낮음</small>"] -- "부족하면" --> R["② RAG<br/><small>비용·난이도 중간</small>"] -- "그래도 부족하면" --> F["③ 파인튜닝<br/><small>비용·난이도 높음</small>"]
    classDef p fill:#e8f5e9,stroke:#2e7d32,color:#1b5e20
    classDef r fill:#fff3e0,stroke:#ef6c00,color:#e65100
    classDef f fill:#ffebee,stroke:#c62828,color:#b71c1c
    class P p
    class R r
    class F f
```

### 💡 2-2. 파인튜닝과 LoRA

**파인튜닝(Fine-tuning)**: 이미 학습된 모델에 내 데이터를 더 학습시켜 파라미터를 조금 바꿉니다.

| 방식 | 설명 | 비유 |
|---|---|---|
| 전체 파인튜닝 | 모든 파라미터를 다시 학습 | 교과서 전체를 새로 씀 |
| **LoRA** | 원래 파라미터는 그대로 두고, 작은 보조 파라미터만 추가로 학습 | 교과서에 **포스트잇**을 붙임 |

LoRA는 필요한 메모리와 비용이 훨씬 적어 오픈 모델을 튜닝할 때 널리 쓰입니다.

> ⚠️ "튜닝"이라는 말은 두 가지 뜻으로 쓰입니다.
> - **모델 튜닝**: 파인튜닝처럼 모델 자체를 다시 학습시키는 것
> - **파라미터 조정**: 모델은 그대로 두고, 호출할 때 **생성 옵션**을 조절하는 것 ← 아래에서 다룸

### 💡 2-3. 생성 파라미터 한눈에 보기

| 파라미터 | 의미 | 작게 하면 | 크게 하면 |
|---|---|---|---|
| **temperature** | 답변의 무작위성 | 항상 비슷한, 안정적인 답 | 다양하고 창의적이지만 엉뚱할 수 있음 |
| **top_p** | 확률 상위 몇 %의 후보 안에서만 고를지 | 무난한 후보만 | 드문 후보도 허용 |
| **max_tokens** | 최대 출력 토큰 수 | 짧게 끊김(비용 절약) | 길게 답할 여유 |
| **effort** | 추론 모델이 생각하는 양 | 빠르고 저렴 | 깊이 생각, 느리고 비쌈 |

### 💡 2-4. temperature의 원리: Softmax 다시 보기

모델은 각 후보 토큰에 **점수(logit)**를 매기고, Softmax로 확률을 만듭니다. temperature(T)는 **점수를 T로 나눈 다음** Softmax를 적용합니다.

$$
p_i = \text{softmax}\!\left(\frac{z_i}{T}\right) = \frac{e^{z_i / T}}{\sum_{j} e^{z_j / T}}
$$

| 기호 | 뜻 |
|---|---|
| $z_i$ | $i$ 번째 후보 토큰의 점수 (logit) |
| $T$ | temperature |
| $e^{x}$ | 지수 함수 (`math.exp(x)`). 값이 클수록 훨씬 크게 키워 줌 |
| $p_i$ | $i$ 번째 후보가 뽑힐 확률 (모두 더하면 1) |

| temperature | 효과 | 결과 |
|---|---|---|
| $T < 1$ | 점수 차이가 커짐 | 1등 후보에 확률이 몰림 (안정적) |
| $T = 1$ | 원래 점수 그대로 | 원래 확률 |
| $T > 1$ | 점수 차이가 줄어듦 | 확률이 고르게 퍼짐 (다양함) |

### 🔧 2-5. 실습: temperature와 top_p 시뮬레이션

`day2/sampling.py`

```python
import math
import random

# "오늘 점심은" 다음에 올 토큰 후보와 모델이 매긴 점수(logit)
candidates = ["김치찌개", "라면", "샐러드", "피자", "우주식량"]
logits = [3.0, 2.5, 1.5, 1.0, -1.0]


def softmax_with_temperature(logits, temperature):
    scaled = [x / temperature for x in logits]
    max_v = max(scaled)                       # 숫자가 너무 커지지 않게 하는 요령
    exps = [math.exp(x - max_v) for x in scaled]
    total = sum(exps)
    return [e / total for e in exps]


def top_p_filter(probs, top_p):
    """확률이 높은 순서로 더해서 top_p를 넘을 때까지만 후보로 남긴다"""
    order = sorted(range(len(probs)), key=lambda i: probs[i], reverse=True)
    kept, cumulative = [], 0.0
    for i in order:
        kept.append(i)
        cumulative += probs[i]
        if cumulative >= top_p:
            break
    return [p if i in kept else 0.0 for i, p in enumerate(probs)]


def show(probs, title):
    print(title)
    for word, p in zip(candidates, probs):
        print(f"  {word:6} {p:6.1%} {'█' * int(p * 40)}")


for t in [0.2, 1.0, 2.0]:
    show(softmax_with_temperature(logits, t), f"\n[temperature = {t}]")

probs = softmax_with_temperature(logits, 1.0)
show(top_p_filter(probs, 0.8), "\n[temperature = 1.0, top_p = 0.8] (남은 후보 안에서만 뽑음)")

# 실제로 10번 뽑아 보기
random.seed(42)
for t in [0.2, 2.0]:
    p = softmax_with_temperature(logits, t)
    picks = random.choices(candidates, weights=p, k=10)
    print(f"\nT={t} 로 10번 생성: {picks}")
```

실행 결과 (일부):

```
[temperature = 0.2]
  김치찌개  92.4% ████████████████████████████████████
  라면       7.6% ███
  ...
[temperature = 2.0]
  김치찌개  36.3% ██████████████
  라면      28.3% ███████████
  샐러드    17.1% ██████
  피자      13.4% █████
  우주식량   4.9% █

T=0.2 로 10번 생성: ['김치찌개', '김치찌개', '김치찌개', ... 10번 모두 김치찌개]
T=2.0 로 10번 생성: ['김치찌개', '라면', '김치찌개', '김치찌개', '샐러드', '라면', ...]
```

- T = 0.2: 거의 항상 "김치찌개" → **코드 생성, 데이터 추출**처럼 정확해야 할 때
- T = 2.0: 여러 메뉴가 고르게 나오고, "우주식량"도 약 5% 확률로 나올 수 있음 → 아이디어 브레인스토밍에는 좋지만 엉뚱한 답의 위험

### 💡 2-6. ⚠️ 최신 모델의 변화: temperature 대신 effort

| 모델 | temperature / top_p | 조절 수단 |
|---|---|---|
| 이전 세대 GPT, Claude | 사용 가능 | temperature, top_p |
| **GPT-5 계열 등 OpenAI 추론 모델** | 지원하지 않음 | `reasoning.effort` |
| **최신 Claude 모델** (Opus 5.5, Sonnet 5.5, Haiku 5.5 등) | **보내면 오류(400)** | `output_config.effort` |

추론 모델은 내부적으로 생각하는 과정이 있어 샘플링 설정을 사용자가 바꾸지 못하게 하고, 대신 **얼마나 깊이 생각할지(effort)**를 조절하게 합니다.

> 💡 그래서 이 교안의 API 실습은 **effort와 max_tokens**로 동작을 조절합니다. temperature는 위 시뮬레이션으로 원리를 이해해 두세요. 원리는 오픈 모델이나 이전 세대 모델을 쓸 때, 그리고 6-3에서 그대로 쓰입니다.

| effort 값 | 적합한 작업 |
|---|---|
| `low` | 간단한 질문, 분류, 짧은 대화 |
| `medium` | 일반적인 작업 |
| `high` | 코드 작성, 복잡한 분석 |
| `xhigh`, `max` | 매우 어려운 문제 (Claude 전용 값, 비용 큼) |

### ✍️ 과제
1. `sampling.py`에서 temperature를 0.5, 1.5로도 실행해 표로 정리하세요.
2. top_p를 0.5로 바꾸면 몇 개의 후보가 남나요?

### ✅ 확인 퀴즈
19. 사내 규정 문서에 대해 답하는 챗봇을 만들 때, 파인튜닝보다 먼저 고려할 방법 두 가지는?
20. temperature를 낮추면 출력이 어떻게 바뀌나요? 어떤 작업에 적합한가요?
21. 최신 Claude 모델에 temperature를 보내면 어떻게 되며, 대신 무엇으로 조절하나요?

---

## 3교시. API 기초와 보안

### 🎯 학습 목표
- HTTP 요청과 응답, REST API, JSON의 구조를 설명할 수 있다.
- API 키를 발급받고 `.env` 파일로 안전하게 관리할 수 있다.
- SDK 없이 `requests`로 GPT와 Claude API를 직접 호출할 수 있다.

### 💡 3-1. API란: 식당의 주문서

```mermaid
sequenceDiagram
    participant C as 🧑 손님 (내 프로그램)
    participant K as 🍳 주방 (AI 회사 서버)
    C->>K: 주문서 (요청 · Request)
    Note right of K: 요리 중... (모델 추론)
    K-->>C: 요리 (응답 · Response)
```

**API(Application Programming Interface)** = 프로그램끼리 약속된 형식으로 요청하고 응답하는 창구

### 💡 3-2. HTTP 요청의 구성

| 구성 | 의미 | 예시 |
|---|---|---|
| **메서드** | 무엇을 할지 | `GET`(조회), `POST`(생성·처리 요청) |
| **URL** | 어디에 | `https://api.anthropic.com/v1/messages` |
| **헤더** | 부가 정보 (인증 등) | `x-api-key: sk-ant-...` |
| **바디** | 보낼 데이터 (JSON) | `{"model": "...", "messages": [...]}` |

응답에는 **상태 코드**가 함께 옵니다.

| 상태 코드 | 의미 | LLM API에서 흔한 원인 |
|---|---|---|
| 200 | 성공 | — |
| 400 | 요청 형식 오류 | 잘못된 파라미터 (예: 최신 Claude에 temperature 전송) |
| 401 | 인증 실패 | API 키가 틀림 또는 없음 |
| 404 | 없음 | 모델 이름 오타 |
| 429 | 요청이 너무 많음 | 사용량 한도 초과 → 잠시 후 재시도 |
| 500번대 | 서버 오류 | 잠시 후 재시도 |

### 💡 3-3. JSON: 데이터를 주고받는 형식

Python의 딕셔너리, 리스트와 거의 같습니다.

```json
{
  "model": "claude-opus-5-5",
  "max_tokens": 1000,
  "messages": [
    {"role": "user", "content": "안녕하세요"}
  ]
}
```

| Python | JSON 변환 |
|---|---|
| `json.dumps(dict)` | 딕셔너리 → JSON 문자열 |
| `json.loads(str)` | JSON 문자열 → 딕셔너리 |
| `response.json()` | (requests) 응답 바디를 바로 딕셔너리로 |

### 💡 3-4. API 키 발급

| 서비스 | 발급 위치 | 키 형태 |
|---|---|---|
| OpenAI | platform.openai.com → API keys | `sk-...` |
| Anthropic | platform.claude.com (Console) → API Keys | `sk-ant-...` |

> 두 서비스 모두 **사용한 토큰만큼 요금이 부과**됩니다. 결제 수단 등록 또는 크레딧 충전이 필요합니다. 실습 전에 콘솔에서 **월 사용 한도(limit)**를 꼭 설정하세요.

### 💡 3-5. ⚠️ API 키 보안: 절대 규칙

API 키는 **신용카드 번호**와 같습니다. 유출되면 다른 사람이 내 돈으로 AI를 씁니다.

| ❌ 하면 안 되는 것 | ✅ 해야 하는 것 |
|---|---|
| 코드에 키를 직접 적기 `api_key="sk-..."` | `.env` 파일이나 환경변수에 저장 |
| `.env`를 GitHub에 올리기 | `.gitignore`에 `.env` 추가 |
| 채팅, 메일, 화면 공유에 키 노출 | 노출되면 **즉시 콘솔에서 키 폐기** 후 재발급 |
| 모든 프로젝트에 같은 키 사용 | 프로젝트별로 키 분리 |

### 🔧 3-6. 실습: `.env`로 키 관리하기

`ai_basic/.env` (프로젝트 최상위 폴더)

```text
OPENAI_API_KEY=sk-여기에-발급받은-키
ANTHROPIC_API_KEY=sk-ant-여기에-발급받은-키

# 사용할 모델 (바꾸고 싶으면 여기만 수정)
OPENAI_MODEL=gpt-5-mini
CLAUDE_MODEL=claude-opus-5-5

# 1로 바꾸면 실제 API를 호출하지 않는 연습 모드 (Day 3에서 사용)
MOCK_MODE=0
```

> 💡 **모델 이름**은 계속 새로 나옵니다. 위 값은 이 교안 작성 시점(2026년 11월)의 예시입니다. 최신 모델 이름은 각 회사의 모델 문서에서 확인하세요. 실습 비용을 줄이고 싶다면 Claude는 `claude-haiku-5-5`(가장 빠르고 저렴), `claude-sonnet-5-5`(균형)로 바꿀 수 있습니다.

`ai_basic/.gitignore`

```text
.env
.venv/
__pycache__/
```

`day2/load_keys.py`

```python
import os
from dotenv import load_dotenv

load_dotenv()  # .env 파일의 내용을 환경변수로 불러옴

for name in ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]:
    key = os.getenv(name)
    if key:
        # 키 전체를 출력하지 않는다! 앞 7자리만 확인
        print(f"✅ {name}: {key[:7]}... (길이 {len(key)})")
    else:
        print(f"❌ {name}: 설정되지 않음")
```

### 🔧 3-7. 실습: SDK 없이 HTTP로 직접 호출하기

SDK가 내부에서 하는 일을 이해하기 위해, `requests`로 HTTP 요청을 직접 만들어 봅니다.

**Claude API (Messages API)**

`day2/raw_claude.py`

```python
import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = "https://api.anthropic.com/v1/messages"
headers = {
    "x-api-key": os.getenv("ANTHROPIC_API_KEY"),   # 인증
    "anthropic-version": "2026-10-21",              # API 버전
    "content-type": "application/json",
}
body = {
    "model": os.getenv("CLAUDE_MODEL", "claude-opus-5-5"),
    "max_tokens": 16000,
    "messages": [
        {"role": "user", "content": "인공지능을 한 문장으로 설명해 주세요."}
    ],
}

response = requests.post(url, headers=headers, json=body, timeout=120)
print("상태 코드:", response.status_code)

data = response.json()
if response.status_code != 200:
    print("오류:", data)
else:
    # content는 블록의 리스트. type이 "text"인 블록에 답변이 있음
    for block in data["content"]:
        if block["type"] == "text":
            print("답변:", block["text"])
    print("사용 토큰:", data["usage"])
```

**GPT API (Responses API)**

`day2/raw_gpt.py`

```python
import os
import requests
from dotenv import load_dotenv

load_dotenv()

url = "https://api.openai.com/v1/responses"
headers = {
    "Authorization": f"Bearer {os.getenv('OPENAI_API_KEY')}",  # 인증 방식이 Claude와 다름
    "Content-Type": "application/json",
}
body = {
    "model": os.getenv("OPENAI_MODEL", "gpt-5-mini"),
    "input": "인공지능을 한 문장으로 설명해 주세요.",
}

response = requests.post(url, headers=headers, json=body, timeout=120)
print("상태 코드:", response.status_code)

data = response.json()
if response.status_code != 200:
    print("오류:", data)
else:
    # output 리스트에서 type이 "message"인 항목의 텍스트를 찾음
    for item in data["output"]:
        if item["type"] == "message":
            for content in item["content"]:
                if content["type"] == "output_text":
                    print("답변:", content["text"])
    print("사용 토큰:", data["usage"])
```

### 💡 3-8. 두 API 비교

| 항목 | Claude (Anthropic) | GPT (OpenAI) |
|---|---|---|
| 주소 | `/v1/messages` | `/v1/responses` |
| 인증 헤더 | `x-api-key: 키` | `Authorization: Bearer 키` |
| 버전 헤더 | `anthropic-version` 필수 | 없음 |
| 입력 | `messages` 리스트 (필수) + `max_tokens` (필수) | `input` (문자열 또는 리스트) |
| 답변 위치 | `content[]` 안의 `text` 블록 | `output[]` 안의 `message` → `output_text` |

> 💡 응답 JSON을 직접 파헤치는 것은 번거롭습니다. 그래서 다음 교시부터는 **공식 SDK**를 사용합니다. SDK는 인증, 재시도, 오류 처리, 응답 파싱을 대신 해 줍니다.

### 💡 3-9. 비용 계산

$$
\text{비용} = \frac{(\text{입력 토큰 수} \times \text{입력 단가}) + (\text{출력 토큰 수} \times \text{출력 단가})}{1{,}000{,}000}
$$

예: 입력 1,000 토큰, 출력 500 토큰, 단가가 100만 토큰당 입력 \$4 · 출력 \$20 이라면

$$
\frac{1{,}000 \times 4 + 500 \times 20}{1{,}000{,}000} = \frac{14{,}000}{1{,}000{,}000} = \$0.014
$$

- 단가는 보통 **100만 토큰(1M tokens)당 달러**로 표시됩니다.
- **출력 토큰이 입력 토큰보다 몇 배 비쌉니다.**
- 추론 모델의 **"생각" 토큰도 출력 토큰으로 과금**됩니다.
- 최신 단가는 각 회사의 가격 페이지에서 확인하세요.

### ✅ 확인 퀴즈
22. API 키가 GitHub에 올라간 것을 발견했습니다. 가장 먼저 해야 할 일은?
23. 상태 코드 401과 429는 각각 무슨 뜻인가요?

---

## 4교시. GPT API 실습

### 🎯 학습 목표
- OpenAI Python SDK로 GPT 모델을 호출할 수 있다.
- 지시문(instructions)으로 모델의 역할을 정하고, 응답 구조와 사용량을 확인할 수 있다.
- 대화 기록을 이어 붙여 멀티턴 대화를 만들 수 있다.

### 🔧 4-1. 첫 번째 호출

`day2/gpt_hello.py`

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()  # OPENAI_API_KEY 환경변수를 자동으로 읽음
MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

response = client.responses.create(
    model=MODEL,
    input="파이썬의 장점 3가지를 짧게 알려줘.",
)

print(response.output_text)          # 답변 텍스트만 바로 꺼내는 편의 속성
print("-" * 40)
print("응답 ID     :", response.id)
print("모델        :", response.model)
print("입력 토큰    :", response.usage.input_tokens)
print("출력 토큰    :", response.usage.output_tokens)
```

### 🔧 4-2. 역할 부여: instructions

`instructions`는 모델에게 주는 **기본 지침(시스템 프롬프트)**입니다. 질문(`input`)보다 우선해서 따릅니다.

```python
response = client.responses.create(
    model=MODEL,
    instructions="너는 초등학생에게 설명하는 친절한 과학 선생님이야. 비유를 꼭 사용해.",
    input="인공지능은 어떻게 공부해?",
)
print(response.output_text)
```

### 🔧 4-3. 메시지 역할로 대화 구성

`input`에 리스트를 넣으면 역할별 메시지로 대화를 구성할 수 있습니다.

| 역할 | 의미 |
|---|---|
| `developer` (또는 `system`) | 개발자의 지침 |
| `user` | 사용자의 말 |
| `assistant` | 모델이 이전에 한 말 |

`day2/gpt_chat.py`

```python
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")

history = [
    {"role": "developer", "content": "너는 간결하게 답하는 코딩 도우미야."},
]

print("GPT와 대화를 시작합니다. (종료: quit)")
while True:
    user_input = input("\n나: ")
    if user_input.strip().lower() == "quit":
        break

    history.append({"role": "user", "content": user_input})

    response = client.responses.create(model=MODEL, input=history)
    answer = response.output_text

    # 모델의 답도 기록에 추가해야 다음 질문에서 기억함
    history.append({"role": "assistant", "content": answer})
    print(f"GPT: {answer}")
    print(f"   (누적 입력 토큰: {response.usage.input_tokens})")
```

대화를 이어갈수록 **입력 토큰이 계속 늘어나는 것**을 확인하세요. 이전 대화 전체를 매번 다시 보내기 때문입니다.

### 🔧 4-4. 추론 노력 조절: reasoning effort

GPT-5 계열 같은 추론 모델은 `reasoning={"effort": ...}`로 생각의 양을 조절합니다.

```python
import time

question = "1부터 100까지 숫자 중 3의 배수이면서 5의 배수가 아닌 수의 합은?"

for effort in ["low", "high"]:
    start = time.time()
    response = client.responses.create(
        model=MODEL,
        reasoning={"effort": effort},
        input=question,
    )
    elapsed = time.time() - start
    print(f"[effort={effort}] {elapsed:.1f}초, 출력 토큰 {response.usage.output_tokens}")
    print("  ", response.output_text[:200])
```

> ⚠️ 모델마다 지원하는 effort 값이 다를 수 있고, 추론 기능이 없는 모델에 `reasoning`을 보내면 오류가 납니다. 오류 메시지를 읽고 모델 문서를 확인하는 습관을 들이세요.

### 🔧 4-5. 스트리밍: 답변을 실시간으로 받기

```python
stream = client.responses.create(
    model=MODEL,
    input="AI Native 개발에 대해 5문장으로 설명해 줘.",
    stream=True,
)

for event in stream:
    if event.type == "response.output_text.delta":
        print(event.delta, end="", flush=True)
print()
```

### 🔧 4-6. 오류 처리

```python
import openai

try:
    response = client.responses.create(model=MODEL, input="안녕")
    print(response.output_text)
except openai.AuthenticationError:
    print("API 키가 올바르지 않습니다. .env 파일을 확인하세요.")
except openai.RateLimitError:
    print("요청이 너무 많거나 크레딧이 부족합니다. 잠시 후 다시 시도하세요.")
except openai.NotFoundError:
    print("모델 이름을 확인하세요.")
except openai.APIConnectionError:
    print("인터넷 연결을 확인하세요.")
except openai.APIStatusError as e:
    print(f"API 오류 ({e.status_code}): {e.message}")
```

### ✍️ 과제
1. `gpt_chat.py`에서 지침을 "너는 해적 말투로 말하는 도우미야"로 바꿔 보세요.
2. 대화 5번을 주고받은 뒤의 누적 입력 토큰 수를 기록하세요.

### ✅ 확인 퀴즈
24. OpenAI SDK에서 답변 텍스트만 바로 꺼내는 속성은?
25. 멀티턴 대화에서 모델의 답변을 `history`에 추가하지 않으면 어떻게 되나요?

---

## 5교시. Claude API 실습

### 🎯 학습 목표
- Anthropic Python SDK로 Claude 모델을 호출할 수 있다.
- system 프롬프트, 멀티턴 대화, 스트리밍, effort 조절을 사용할 수 있다.
- 응답의 `stop_reason`을 확인하고 토큰 수를 미리 셀 수 있다.

### 🔧 5-1. 첫 번째 호출

`day2/claude_hello.py`

```python
import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()  # ANTHROPIC_API_KEY 환경변수를 자동으로 읽음
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")

response = client.messages.create(
    model=MODEL,
    max_tokens=16000,              # Claude는 max_tokens가 필수
    messages=[
        {"role": "user", "content": "파이썬의 장점 3가지를 짧게 알려줘."}
    ],
)

# content는 블록의 리스트. text 블록만 골라 출력
for block in response.content:
    if block.type == "text":
        print(block.text)

print("-" * 40)
print("응답 ID     :", response.id)
print("모델        :", response.model)
print("멈춘 이유    :", response.stop_reason)
print("입력 토큰    :", response.usage.input_tokens)
print("출력 토큰    :", response.usage.output_tokens)
```

**GPT 코드와 비교**

| 항목 | GPT (OpenAI SDK) | Claude (Anthropic SDK) |
|---|---|---|
| 클라이언트 | `OpenAI()` | `anthropic.Anthropic()` |
| 호출 | `client.responses.create()` | `client.messages.create()` |
| 지침 | `instructions=` | `system=` |
| 입력 | `input=` | `messages=` |
| 최대 출력 | `max_output_tokens=` (선택) | `max_tokens=` (**필수**) |
| 답변 꺼내기 | `response.output_text` | `response.content` 중 `text` 블록 |

### 💡 5-2. 응답 블록과 stop_reason

최신 Claude 모델은 답하기 전에 생각(thinking)을 하므로, `content`에 `text` 외의 블록이 함께 올 수 있습니다. 그래서 **항상 `block.type`을 확인**하고 꺼냅니다.

| stop_reason | 의미 | 대응 |
|---|---|---|
| `end_turn` | 정상적으로 답을 마침 | — |
| `max_tokens` | `max_tokens`에 걸려 **중간에 잘림** | `max_tokens`를 늘리거나 스트리밍 사용 |
| `refusal` | 안전상의 이유로 응답을 거절 | 요청 내용을 확인 |
| `tool_use` | 도구 호출을 요청 (7과정 Function Calling) | — |

> ⚠️ `max_tokens`를 너무 작게 잡으면 생각하는 데 토큰을 다 써서 답이 잘릴 수 있습니다. 일반 요청은 16000 정도로 넉넉히 두세요. 실제로 쓴 만큼만 과금됩니다.

### 🔧 5-3. 텍스트 꺼내기 함수 만들기

매번 반복문을 쓰기 번거로우니 함수로 만들어 둡니다.

```python
def get_text(response) -> str:
    """Claude 응답에서 text 블록만 이어 붙여 반환"""
    return "".join(block.text for block in response.content if block.type == "text")
```

### 🔧 5-4. system 프롬프트

```python
response = client.messages.create(
    model=MODEL,
    max_tokens=16000,
    system="너는 초등학생에게 설명하는 친절한 과학 선생님이야. 비유를 꼭 사용해.",
    messages=[{"role": "user", "content": "인공지능은 어떻게 공부해?"}],
)
print(get_text(response))
```

### 🔧 5-5. 멀티턴 대화

`day2/claude_chat.py`

```python
import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
SYSTEM = "너는 간결하게 답하는 코딩 도우미야."


def get_text(response) -> str:
    return "".join(block.text for block in response.content if block.type == "text")


messages = []  # Claude는 system을 messages 밖에 따로 둠

print("Claude와 대화를 시작합니다. (종료: quit)")
while True:
    user_input = input("\n나: ")
    if user_input.strip().lower() == "quit":
        break

    messages.append({"role": "user", "content": user_input})

    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        messages=messages,
    )

    # 응답 내용 전체를 그대로 기록에 추가 (생각 블록 포함)
    messages.append({"role": "assistant", "content": response.content})

    print(f"Claude: {get_text(response)}")
    print(f"   (누적 입력 토큰: {response.usage.input_tokens})")
```

> 💡 assistant 메시지에 텍스트만 넣지 않고 `response.content`를 **그대로** 넣는 것이 권장 방식입니다. 모델의 생각 블록 같은 정보가 보존되어 다음 턴에서 더 일관되게 답합니다.

규칙:
- 첫 메시지는 반드시 `user`
- `user`와 `assistant`가 번갈아 오는 것이 기본

### 🔧 5-6. 스트리밍

```python
with client.messages.stream(
    model=MODEL,
    max_tokens=64000,
    messages=[{"role": "user", "content": "AI Native 개발에 대해 5문장으로 설명해 줘."}],
) as stream:
    for text in stream.text_stream:
        print(text, end="", flush=True)
    final = stream.get_final_message()   # 스트림이 끝난 뒤 전체 응답

print(f"\n\n출력 토큰: {final.usage.output_tokens}")
```

> 💡 답이 길어질 수 있는 요청(긴 문서 작성, 코드 생성)은 **스트리밍을 기본**으로 사용하세요. 사용자는 기다리는 동안 결과를 볼 수 있고, 요청 시간 초과도 막을 수 있습니다.

### 🔧 5-7. effort로 생각의 양 조절

Claude는 `output_config`의 `effort`로 조절합니다. 값은 `low`, `medium`, `high`, `xhigh`, `max`입니다.

```python
import time

question = "1부터 100까지 숫자 중 3의 배수이면서 5의 배수가 아닌 수의 합은?"

for effort in ["low", "high"]:
    start = time.time()
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": question}],
    )
    elapsed = time.time() - start
    print(f"[effort={effort}] {elapsed:.1f}초, 출력 토큰 {response.usage.output_tokens}")
    print("  ", get_text(response)[:200])
```

> ⚠️ 최신 Claude 모델에 `temperature`, `top_p`, `top_k`를 넣으면 **400 오류**가 납니다. 인터넷의 오래된 예제 코드를 그대로 따라 하지 마세요. AI가 만든 코드에도 이런 옛날 방식이 섞여 있을 수 있습니다. **환각과 오래된 정보를 검증해야 하는 대표적인 예**입니다.

### 🔧 5-8. 요청 전에 토큰 수 세기

비싼 요청을 보내기 전에 입력 토큰 수와 비용을 미리 계산할 수 있습니다.

```python
messages = [{"role": "user", "content": "인공지능의 역사를 자세히 설명해 줘."}]

count = client.messages.count_tokens(model=MODEL, messages=messages)
print("입력 토큰 수:", count.input_tokens)

price_per_million = 4.00   # 예: 입력 100만 토큰당 $4 (모델·시점마다 다름, 가격표 확인)
print(f"예상 입력 비용: ${count.input_tokens * price_per_million / 1_000_000:.6f}")
```

### 🔧 5-9. 오류 처리

```python
try:
    response = client.messages.create(
        model=MODEL,
        max_tokens=16000,
        messages=[{"role": "user", "content": "안녕"}],
    )
    if response.stop_reason == "refusal":
        print("모델이 응답을 거절했습니다.")
    else:
        print(get_text(response))
except anthropic.AuthenticationError:
    print("API 키가 올바르지 않습니다. .env 파일을 확인하세요.")
except anthropic.BadRequestError as e:
    print(f"요청 형식 오류: {e.message}")
except anthropic.NotFoundError:
    print("모델 이름을 확인하세요.")
except anthropic.RateLimitError:
    print("요청이 너무 많습니다. 잠시 후 다시 시도하세요.")
except anthropic.APIConnectionError:
    print("인터넷 연결을 확인하세요.")
except anthropic.APIStatusError as e:
    print(f"API 오류 ({e.status_code}): {e.message}")
```

> 💡 SDK는 429와 500번대 오류를 기본적으로 **2번 자동 재시도**합니다. 위 코드는 재시도까지 실패했을 때 실행됩니다.

### ✍️ 과제
1. `claude_chat.py`에 `/reset` 명령을 넣어 대화 기록을 지우는 기능을 추가하세요.
2. `/tokens` 명령을 입력하면 지금까지의 대화 기록을 `count_tokens`로 세어 출력하게 해 보세요.

### ✅ 확인 퀴즈
26. GPT API에서는 선택이지만 Claude API에서는 반드시 넣어야 하는 파라미터는?
27. `stop_reason`이 `max_tokens`라면 무슨 일이 일어난 것이고, 어떻게 해야 하나요?

---

## 6교시. 프롬프트 엔지니어링과 GPT·Claude 비교 실험

### 🎯 학습 목표
- 좋은 프롬프트의 구성 요소(역할, 맥락, 지시, 형식, 예시)를 적용할 수 있다.
- 모델이 정해진 JSON 형식으로 답하게 만들 수 있다(구조화 출력).
- 같은 프롬프트로 GPT와 Claude를 비교하는 실험 프로그램을 만들 수 있다.

### 💡 6-1. 좋은 프롬프트의 5요소

| 요소 | 질문 | 예시 |
|---|---|---|
| **역할** | 누구로서 답할까? | "너는 10년 차 파이썬 백엔드 개발자야." |
| **맥락** | 어떤 상황인가? | "입문자 팀이 FastAPI로 첫 프로젝트를 한다." |
| **지시** | 무엇을 할까? | "아래 코드의 버그와 개선점을 찾아줘." |
| **형식** | 어떤 모양으로? | "표로, 심각도(높음/중간/낮음)를 포함해서." |
| **예시** | 어떤 답이 좋은가? | "예: | 3행 | 높음 | 0으로 나눌 수 있음 |" |

**나쁜 프롬프트 vs 좋은 프롬프트**

```
❌ "이 코드 봐줘"

✅ "너는 꼼꼼한 파이썬 코드 리뷰어야.
    입문자가 작성한 아래 함수를 리뷰해 줘.
    1) 버그 2) 예외 상황 3) 가독성 순서로 확인하고,
    각 항목을 '문제 - 이유 - 수정 코드' 형식으로 써 줘.
    문제가 없으면 '문제 없음'이라고 써.

    ```python
    def divide(a, b):
        return a / b
    ```"
```

### 💡 6-2. 프롬프트 작성 팁

1. **구체적으로**: "짧게" 대신 "3문장 이내로"
2. **이유를 함께**: "목록을 쓰지 마" 대신 "음성으로 읽어 줄 글이니 목록 없이 문장으로 써 줘"
3. **구분하기**: 지시와 데이터를 `<code>...</code>` 같은 태그나 ``` 로 구분
4. **해도 되는 것을 말하기**: "~하지 마"보다 "~해 줘"가 잘 통함
5. **모르면 모른다고 하게**: "확실하지 않으면 '확인 필요'라고 표시해 줘" (환각 줄이기)

### 🔧 6-3. 구조화 출력: JSON으로 받기

프로그램에서 AI의 답을 쓰려면 **정해진 형식(JSON)**으로 받아야 합니다. 두 API 모두 **JSON 스키마**를 주면 그 형식을 지켜서 답합니다.

`day2/structured.py`

```python
import json
import os
from dotenv import load_dotenv
import anthropic
from openai import OpenAI

load_dotenv()

# 받고 싶은 JSON의 모양 (JSON Schema)
schema = {
    "type": "object",
    "properties": {
        "language": {"type": "string"},
        "difficulty": {"type": "string", "enum": ["입문", "중급", "고급"]},
        "keywords": {"type": "array", "items": {"type": "string"}},
        "summary": {"type": "string"},
    },
    "required": ["language", "difficulty", "keywords", "summary"],
    "additionalProperties": False,
}

text = "FastAPI는 파이썬으로 빠르게 REST API를 만들 수 있는 웹 프레임워크로, 타입 힌트와 비동기를 지원한다."
prompt = f"다음 글을 분석해 줘.\n\n<text>{text}</text>"

# --- Claude ---
claude = anthropic.Anthropic()
response = claude.messages.create(
    model=os.getenv("CLAUDE_MODEL", "claude-opus-5-5"),
    max_tokens=16000,
    output_config={"format": {"type": "json_schema", "schema": schema}},
    messages=[{"role": "user", "content": prompt}],
)
claude_text = next(b.text for b in response.content if b.type == "text")
claude_data = json.loads(claude_text)       # 문자열 → 딕셔너리
print("Claude:", claude_data)
print("  키워드:", claude_data["keywords"])

# --- GPT ---
gpt = OpenAI()
response = gpt.responses.create(
    model=os.getenv("OPENAI_MODEL", "gpt-5-mini"),
    input=prompt,
    text={"format": {"type": "json_schema", "name": "analysis", "schema": schema, "strict": True}},
)
gpt_data = json.loads(response.output_text)
print("GPT   :", gpt_data)
print("  키워드:", gpt_data["keywords"])
```

> 💡 구조화 출력은 Day 3의 **AI 코드 리뷰어**와 본 과정의 **배포 게이트**(리뷰 결과에 따라 자동으로 통과·차단)에서 핵심으로 쓰입니다.

### 🔧 6-4. 실습: GPT vs Claude 비교 실험기

같은 질문을 두 모델에 보내 **답변, 응답 시간, 토큰 수**를 나란히 비교합니다.

`day2/compare.py`

```python
import os
import time
from dotenv import load_dotenv
import anthropic
from openai import OpenAI

load_dotenv()
claude = anthropic.Anthropic()
gpt = OpenAI()
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")


def ask_claude(system: str, prompt: str, effort: str) -> dict:
    start = time.time()
    r = claude.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=16000,
        system=system,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": prompt}],
    )
    return {
        "model": CLAUDE_MODEL,
        "text": "".join(b.text for b in r.content if b.type == "text"),
        "seconds": time.time() - start,
        "input_tokens": r.usage.input_tokens,
        "output_tokens": r.usage.output_tokens,
    }


def ask_gpt(system: str, prompt: str, effort: str) -> dict:
    start = time.time()
    r = gpt.responses.create(
        model=OPENAI_MODEL,
        instructions=system,
        reasoning={"effort": effort},
        input=prompt,
    )
    return {
        "model": OPENAI_MODEL,
        "text": r.output_text,
        "seconds": time.time() - start,
        "input_tokens": r.usage.input_tokens,
        "output_tokens": r.usage.output_tokens,
    }


def print_result(result: dict):
    print(f"\n■ {result['model']}  "
          f"({result['seconds']:.1f}초, 입력 {result['input_tokens']} / 출력 {result['output_tokens']} 토큰)")
    print(result["text"])


SYSTEM = "너는 입문 개발자를 가르치는 친절한 멘토야. 5문장 이내로 답해."
PROMPTS = [
    "REST API가 뭔지 식당에 비유해서 설명해 줘.",
    "다음 코드의 문제점을 찾아줘:\n\ndef avg(nums):\n    return sum(nums) / len(nums)",
]

for prompt in PROMPTS:
    for effort in ["low", "high"]:
        print("=" * 70)
        print(f"질문: {prompt.splitlines()[0]}  [effort={effort}]")
        print_result(ask_claude(SYSTEM, prompt, effort))
        print_result(ask_gpt(SYSTEM, prompt, effort))
```

> ⚠️ 이 실험은 요청을 8번 보냅니다. 실행 전에 콘솔에서 사용 한도를 확인하세요.

### 📊 실험 기록표

실행 결과를 아래 표에 기록하고 팀원과 비교해 보세요.

| 질문 | 모델 | effort | 시간(초) | 출력 토큰 | 정확성 (1~5) | 이해하기 쉬움 (1~5) |
|---|---|---|---|---|---|---|
| REST 비유 | Claude | low | | | | |
| REST 비유 | Claude | high | | | | |
| REST 비유 | GPT | low | | | | |
| REST 비유 | GPT | high | | | | |
| avg 버그 | Claude | low | | | | |
| ... | | | | | | |

> 💡 "빈 리스트를 넣으면 0으로 나누는 오류(`ZeroDivisionError`)"를 두 모델이 모두 찾았나요? 이렇게 **AI의 답을 기준에 따라 평가하는 것**이 본 과정 7-5 「검색 품질 평가」와 6-2 「AI 코드 리뷰 심화」의 출발점입니다.

### 📝 Day 2 정리

| 교시 | 핵심 한 줄 |
|---|---|
| 1 | LLM = 다음 토큰 예측의 반복. 사전학습 → SFT → RLHF로 만들어짐 |
| 2 | 프롬프트 → RAG → 파인튜닝 순서로 고려. 최신 모델은 temperature 대신 effort |
| 3 | API = 약속된 HTTP 요청. API 키는 `.env`에, 절대 Git에 올리지 않음 |
| 4 | GPT: `client.responses.create(model, instructions, input)` |
| 5 | Claude: `client.messages.create(model, max_tokens, system, messages)` |
| 6 | 좋은 프롬프트 = 역할 + 맥락 + 지시 + 형식 + 예시. JSON 스키마로 형식 고정 |

### ✍️ 과제
1. `PROMPTS`에 여러분이 궁금한 질문 2개를 추가해 실험하고 기록표를 채우세요.
2. 6-1의 "나쁜 프롬프트"와 "좋은 프롬프트"를 각각 Claude에 보내 결과를 비교하세요.

### ✅ 확인 퀴즈
28. 좋은 프롬프트의 5요소를 쓰세요.
29. AI의 응답을 프로그램에서 안정적으로 쓰려면 어떤 기능을 사용해야 하나요?

---

[← Day 1 — AI는 어떻게 배우는가](AI_Basic_Day1.md) · [📚 목차](AI_Basic.md) · [Day 3 — AI Native 개발과 품질 자동화 입문 →](AI_Basic_Day3.md)
