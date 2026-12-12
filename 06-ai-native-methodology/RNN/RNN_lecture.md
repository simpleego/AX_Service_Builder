# RNN 입문: 순서를 기억하는 신경망

> **대상** 파이썬과 신경망 기초(퍼셉트론, 손실 함수, 경사하강법)를 아는 입문 개발자
> **소요 시간** 약 3시간 (이론 1시간 20분 · 실습 1시간 20분 · 정리 20분)
> **실습 환경** Python 3.10+ · NumPy · PyTorch 2.x · Matplotlib (Google Colab 권장, GPU 불필요)
> **함께 제공되는 파일** `rnn_practice.ipynb` (실습 노트북), `code/step1~7_*.py` (단계별 스크립트)

### 학습 목표

이 강의를 마치면 다음을 할 수 있습니다.

1. 순서가 있는 데이터에 왜 별도의 신경망이 필요한지 설명할 수 있다.
2. RNN의 은닉 상태(hidden state)가 "기억"으로 동작하는 원리를 그림과 수식으로 설명할 수 있다.
3. NumPy로 RNN을 직접 구현하고, PyTorch `nn.RNN`의 입출력 shape을 다룰 수 있다.
4. RNN으로 다음 글자 예측과 시계열 예측 모델을 학습시킬 수 있다.
5. RNN의 한계(장기 의존성, 기울기 소실·폭발)를 실험으로 확인하고, LSTM이 필요한 이유를 말할 수 있다.

---

## 목차

- [1. 왜 RNN이 필요할까](#1-왜-rnn이-필요할까)
- [2. RNN의 핵심 아이디어](#2-rnn의-핵심-아이디어)
- [3. RNN의 입출력 유형](#3-rnn의-입출력-유형)
- [4. RNN은 어떻게 학습할까 BPTT](#4-rnn은-어떻게-학습할까-bptt)
- [5. 실습 환경 준비](#5-실습-환경-준비)
- [6. 단계별 실습](#6-단계별-실습)
  - [Step 1. NumPy로 RNN 셀 한 칸 만들기](#step-1-numpy로-rnn-셀-한-칸-만들기)
  - [Step 2. 시퀀스 전체 처리하기](#step-2-시퀀스-전체-처리하기)
  - [Step 3. PyTorch nn.RNN과 shape](#step-3-pytorch-nnrnn과-shape)
  - [Step 4. 다음 글자 맞히기](#step-4-다음-글자-맞히기)
  - [Step 5. 사인파 다음 값 예측](#step-5-사인파-다음-값-예측)
- [7. RNN의 한계](#7-rnn의-한계)
- [8. 해결책을 향해 LSTM의 필요성](#8-해결책을-향해-lstm의-필요성)
- [9. 정리와 확인 문제](#9-정리와-확인-문제)
- [참고 자료](#참고-자료)

---

## 1. 왜 RNN이 필요할까

### 1-1. 순서가 의미를 만드는 데이터

다음 두 문장은 같은 단어로 이루어져 있지만 뜻이 정반대입니다.

- "개가 **사람을** 물었다"
- "사람이 **개를** 물었다"

이처럼 **순서가 바뀌면 의미가 바뀌는 데이터**를 **시퀀스(sequence) 데이터**라고 합니다. 우리 주변에는 시퀀스 데이터가 아주 많습니다.

| 분야 | 예시 | 순서가 중요한 이유 |
|---|---|---|
| 자연어 | 문장, 채팅, 리뷰 | 단어의 순서가 문법과 의미를 결정 |
| 시계열 | 주가, 기온, 센서 값, 전력 사용량 | 과거의 흐름이 미래를 예측하는 단서 |
| 음성 | 음성 인식, 음악 | 소리는 시간 순서대로 이어진 신호 |
| 로그 | 사용자 클릭 이력, 서버 로그 | 행동의 순서가 다음 행동을 암시 |

### 1-2. 일반 신경망(MLP)으로는 왜 부족할까

지금까지 배운 완전연결 신경망(MLP)은 입력을 **한 번에, 고정된 크기로** 받습니다. 시퀀스 데이터에 쓰면 세 가지 문제가 생깁니다.

| 문제 | 설명 |
|---|---|
| **입력 길이가 고정** | 5단어짜리 문장용 모델에 7단어 문장을 넣을 수 없다 |
| **순서 개념이 없음** | 입력을 한 줄로 이어 붙이면 "첫 번째 칸"과 "두 번째 칸"은 그저 다른 입력일 뿐, 앞뒤 관계를 알지 못한다 |
| **패턴 재사용 불가** | 문장 앞에서 배운 "not → 부정" 패턴을 문장 뒤에서는 따로 다시 배워야 한다 |

### 1-3. 사람은 어떻게 읽을까

우리가 책을 읽을 때를 떠올려 봅시다. 한 단어씩 읽으면서 **앞에서 읽은 내용을 머릿속에 요약해 두고**, 그 요약을 바탕으로 다음 단어를 이해합니다.

> **RNN(Recurrent Neural Network, 순환 신경망)의 아이디어는 바로 이것입니다.**
> 데이터를 한 칸씩 읽으면서, 지금까지 읽은 내용을 **은닉 상태(hidden state)** 라는 "메모"에 요약해 다음 칸으로 넘긴다.

---

## 2. RNN의 핵심 아이디어

### 2-1. 순환 구조: 자기 자신에게 돌아가는 화살표

RNN 셀은 입력 `x_t`를 받아 은닉 상태 `h_t`를 만들고, 그 `h_t`를 **다음 시점의 자기 자신에게 다시 입력**합니다. 이 되돌아가는 화살표가 "순환(Recurrent)"이라는 이름의 이유입니다.

```mermaid
flowchart LR
    X["입력 x_t"] --> R(("RNN 셀"))
    R --> Y["출력 y_t"]
    R -- "은닉 상태 h_t<br/>(다음 시점으로 전달)" --> R
```

### 2-2. 시간 펼치기(Unrolling): 같은 셀을 옆으로 늘어놓기

위 그림의 순환 화살표를 시간 순서대로 펼치면 아래처럼 됩니다. **그림에는 셀이 4개 있지만 실제로는 같은 셀 하나(같은 가중치)를 4번 재사용**하는 것입니다.

```mermaid
flowchart LR
    H0["h_0<br/>(빈 기억)"] --> C1
    X1["x_1<br/>'나는'"] --> C1(("RNN"))
    C1 -- "h_1" --> C2(("RNN"))
    X2["x_2<br/>'밥을'"] --> C2
    C2 -- "h_2" --> C3(("RNN"))
    X3["x_3<br/>'맛있게'"] --> C3
    C3 -- "h_3" --> C4(("RNN"))
    X4["x_4<br/>'먹었다'"] --> C4
    C4 --> H4["h_4<br/>문장 전체의 요약"]
```

- `h_1`은 "나는"까지의 요약
- `h_2`는 "나는 밥을"까지의 요약
- `h_4`는 문장 전체의 요약 → 이것으로 감정 분류 같은 작업을 할 수 있습니다.

### 2-3. 수식은 딱 한 줄

RNN이 매 시점 하는 일은 다음 한 줄이 전부입니다.

$$
h_t = \tanh\left(W_{xh}\,x_t + W_{hh}\,h_{t-1} + b_h\right)
$$

| 기호 | 의미 | 비유 |
|---|---|---|
| `x_t` | 시점 t의 입력 | 지금 읽은 단어 |
| `h_{t-1}` | 이전 시점의 은닉 상태 | 지금까지의 메모 |
| `W_xh` | 입력 → 은닉 가중치 | 새 단어를 얼마나 반영할지 |
| `W_hh` | 은닉 → 은닉 가중치 | 이전 메모를 얼마나 이어갈지 |
| `tanh` | 활성화 함수 (-1 ~ 1) | 메모가 너무 커지지 않게 눌러 줌 |
| `h_t` | 새 은닉 상태 | 갱신된 메모 |

필요하면 출력은 `y_t = W_hy · h_t + b_y` 로 따로 계산합니다.

### 2-4. 가중치 공유: RNN의 가장 중요한 특징

모든 시점에서 **같은 `W_xh`, `W_hh`, `b_h`를 사용**합니다. 그 덕분에

- 시퀀스 길이가 5든 500이든 **파라미터 수가 같고**,
- 문장 앞에서 배운 패턴을 뒤에서도 **그대로 재사용**할 수 있습니다.

### 2-5. 손으로 따라가 보기

벡터 대신 숫자 하나로 계산해 봅시다. `W_xh = 0.5`, `W_hh = 0.8`, `b_h = 0` 이고, 입력은 처음에만 1이고 이후는 0입니다.

| 시점 t | 입력 x_t | 계산식 0.5·x_t + 0.8·h_(t-1) | h_t = tanh(…) |
|:---:|:---:|:---:|:---:|
| 1 | 1 | 0.5 + 0.8 × 0 = 0.500 | **0.462** |
| 2 | 0 | 0 + 0.8 × 0.462 = 0.370 | **0.354** |
| 3 | 0 | 0 + 0.8 × 0.354 = 0.283 | **0.276** |
| 4 | 0 | 0 + 0.8 × 0.276 = 0.221 | **0.217** |
| 5 | 0 | 0 + 0.8 × 0.217 = 0.174 | **0.172** |

입력이 없어진 뒤에도 `h_t`에 첫 입력의 흔적이 남아 있습니다. 이것이 **RNN의 기억**입니다.

> **잠깐, 눈치채셨나요?** 시간이 지날수록 기억이 0.462 → 0.172로 **점점 희미해지고 있습니다.** 매 시점 0.8을 곱하고 tanh로 눌러 주기 때문입니다. 이 현상은 7장에서 RNN의 가장 큰 약점으로 다시 등장합니다.

---

## 3. RNN의 입출력 유형

RNN은 "어느 시점에서 입력을 받고, 어느 시점에서 출력을 내느냐"에 따라 다양한 문제에 쓰입니다.

**① 일대다 (one-to-many)**: 입력 1개로 여러 개를 생성

```mermaid
flowchart LR
    a1["이미지"] --> ar1((RNN)) --> ar2((RNN)) --> ar3((RNN))
    ar1 --> ay1["단어1"]
    ar2 --> ay2["단어2"]
    ar3 --> ay3["단어3"]
```

**② 다대일 (many-to-one)**: 시퀀스 전체를 읽고 마지막에 1개 출력

```mermaid
flowchart LR
    b1["단어1"] --> br1((RNN))
    b2["단어2"] --> br2((RNN))
    b3["단어3"] --> br3((RNN))
    br1 --> br2 --> br3 --> by["긍정/부정"]
```

**③ 다대다 (many-to-many)**: 매 시점마다 출력

```mermaid
flowchart LR
    c1["'h'"] --> cr1((RNN))
    c2["'e'"] --> cr2((RNN))
    c3["'l'"] --> cr3((RNN))
    cr1 --> cr2 --> cr3
    cr1 --> cy1["'e'"]
    cr2 --> cy2["'l'"]
    cr3 --> cy3["'l'"]
```

| 유형 | 입력 → 출력 | 대표 예시 | 이번 실습 |
|---|---|---|---|
| 일대다 | 1개 → 여러 개 | 이미지 캡셔닝, 음악 생성 | |
| 다대일 | 여러 개 → 1개 | 감정 분석, 다음 값 예측 | **Step 5** 사인파 예측 |
| 다대다 (동시) | 여러 개 → 여러 개 | 품사 태깅, 다음 글자 예측 | **Step 4** hello 예측 |
| 다대다 (인코더-디코더) | 여러 개 → 다른 길이 여러 개 | 번역, 요약 | (이후 Seq2Seq에서) |

---

## 4. RNN은 어떻게 학습할까 BPTT

### 4-1. 펼친 그림 그대로 역전파한다

RNN을 시간 방향으로 펼치면 **아주 깊은 일반 신경망**처럼 보입니다. 그래서 학습도 일반 역전파와 같습니다. 다만 기울기가 **시간을 거슬러** 흘러가기 때문에 **BPTT(Backpropagation Through Time)** 라고 부릅니다.

```mermaid
flowchart LR
    C1(("h_1")) -- "순전파 →" --> C2(("h_2")) -- "순전파 →" --> C3(("h_3")) -- "순전파 →" --> C4(("h_4")) --> L["손실 L"]
    L -. "← 역전파" .-> C4
    C4 -. "← ∂h_4/∂h_3" .-> C3
    C3 -. "← ∂h_3/∂h_2" .-> C2
    C2 -. "← ∂h_2/∂h_1" .-> C1
```

### 4-2. 기울기는 곱셈으로 전달된다

마지막 손실이 맨 앞 시점 `h_1`에 주는 영향은 연쇄 법칙에 의해 **각 시점의 기울기를 모두 곱한 값**이 됩니다.

$$
\frac{\partial L}{\partial h_1}
= \frac{\partial L}{\partial h_T}\cdot
\frac{\partial h_T}{\partial h_{T-1}}\cdot
\frac{\partial h_{T-1}}{\partial h_{T-2}}\cdots
\frac{\partial h_2}{\partial h_1},
\qquad
\frac{\partial h_t}{\partial h_{t-1}} = \tanh'(\cdot)\cdot W_{hh}
$$

같은 `W_hh`와 `tanh'`가 **시퀀스 길이만큼 반복해서 곱해진다**는 점을 기억해 두세요. 7장의 핵심 열쇠입니다.

> PyTorch에서는 `loss.backward()` 한 줄이 BPTT를 자동으로 처리합니다.

---

## 5. 실습 환경 준비

**Google Colab** 사용을 권장합니다. 새 노트북을 열면 PyTorch, NumPy, Matplotlib이 이미 설치되어 있습니다. 로컬에서 실행한다면 다음을 설치합니다.

```bash
pip install torch numpy matplotlib
```

설치 확인:

```python
import torch, numpy as np
print(torch.__version__, np.__version__)
```

> 모든 실습 코드는 **CPU만으로 각각 수 초 안에** 실행되도록 크기를 조절했습니다. 그래프 제목은 한글 폰트 문제를 피하기 위해 영어로 표기했습니다.

---

## 6. 단계별 실습

실습은 "직접 만들어 보고 → 도구로 바꾸고 → 문제에 적용하는" 순서로 진행합니다.

```mermaid
flowchart LR
    S1["Step 1<br/>셀 한 칸<br/>(NumPy)"] --> S2["Step 2<br/>시퀀스 처리<br/>(NumPy)"] --> S3["Step 3<br/>nn.RNN<br/>(PyTorch)"] --> S4["Step 4<br/>글자 예측<br/>다대다"] --> S5["Step 5<br/>시계열 예측<br/>다대일"] --> S6["Step 6<br/>한계 실험"] --> S7["Step 7<br/>LSTM 맛보기"]
```

### Step 1. NumPy로 RNN 셀 한 칸 만들기

2-3절의 수식을 그대로 코드로 옮깁니다.

```python
# ============================================================
# Step 1. NumPy로 RNN 셀 한 칸 만들기
#   h_t = tanh(W_xh · x_t + W_hh · h_(t-1) + b_h)
# ============================================================
import numpy as np

np.random.seed(42)  # 실행할 때마다 같은 결과가 나오도록 고정

input_size = 3   # 입력 벡터 크기 (예: 단어 하나를 3차원으로 표현)
hidden_size = 4  # 은닉 상태(메모리) 크기

# 학습될 가중치 3종 세트 — 모든 시점에서 "같은 가중치"를 재사용한다는 점이 핵심!
W_xh = np.random.randn(hidden_size, input_size) * 0.5   # 입력 → 은닉
W_hh = np.random.randn(hidden_size, hidden_size) * 0.5  # 이전 은닉 → 현재 은닉
b_h = np.zeros(hidden_size)                              # 편향


def rnn_cell(x_t, h_prev):
    """현재 입력 x_t와 이전 기억 h_prev를 섞어 새로운 기억 h_t를 만든다."""
    return np.tanh(W_xh @ x_t + W_hh @ h_prev + b_h)


x_1 = np.array([1.0, 0.0, 0.0])  # 첫 번째 입력
h_0 = np.zeros(hidden_size)       # 처음에는 기억이 비어 있음

h_1 = rnn_cell(x_1, h_0)
print("x_1 :", x_1)
print("h_0 :", h_0)
print("h_1 :", np.round(h_1, 3))
print("h_1 shape:", h_1.shape)
```

**실행 결과**

```text
x_1 : [1. 0. 0.]
h_0 : [0. 0. 0. 0.]
h_1 : [0.243 0.642 0.658 0.265]
h_1 shape: (4,)
```

**포인트**
- `rnn_cell` 함수 한 줄이 2-3절 수식과 정확히 같습니다.
- 4개의 은닉 값이 모두 -1 ~ 1 사이에 있는 것은 `tanh` 덕분입니다.

### Step 2. 시퀀스 전체 처리하기

같은 셀을 `for` 문으로 반복 호출하면 그것이 RNN입니다. 마지막 입력은 똑같이 `B`인데 앞에 무엇이 왔는지에 따라 결과가 달라지는지 확인해 봅니다.

```python
# ============================================================
# Step 2. 시퀀스 전체를 순서대로 처리하기 (시간 펼치기, Unrolling)
#   같은 셀을 for 문으로 반복 호출하면 그것이 RNN이다.
# ============================================================
import numpy as np

np.random.seed(42)
input_size, hidden_size = 3, 4
W_xh = np.random.randn(hidden_size, input_size) * 0.5
W_hh = np.random.randn(hidden_size, hidden_size) * 0.5
b_h = np.zeros(hidden_size)


def rnn_cell(x_t, h_prev):
    return np.tanh(W_xh @ x_t + W_hh @ h_prev + b_h)


def rnn_forward(xs):
    """xs: (시퀀스 길이, input_size) → 모든 시점의 은닉 상태 반환"""
    h = np.zeros(hidden_size)
    hs = []
    for t, x_t in enumerate(xs):
        h = rnn_cell(x_t, h)          # 이전 h를 다음 시점으로 전달(기억 전달)
        hs.append(h)
        print(f"  t={t}  x={x_t}  →  h={np.round(h, 3)}")
    return np.array(hs)


# 원-핫 벡터로 표현한 세 개의 '단어'
A = np.array([1.0, 0.0, 0.0])
B = np.array([0.0, 1.0, 0.0])
C = np.array([0.0, 0.0, 1.0])

print("시퀀스 1: [A, B]")
hs1 = rnn_forward([A, B])
print("시퀀스 2: [C, B]")
hs2 = rnn_forward([C, B])

# 마지막 입력은 둘 다 B인데, 최종 은닉 상태는 다르다 → '앞에서 본 것'을 기억하고 있다!
print("\n마지막 입력이 같아도 최종 기억은 다르다:")
print("  [A,B] 최종 h:", np.round(hs1[-1], 3))
print("  [C,B] 최종 h:", np.round(hs2[-1], 3))
```

**실행 결과**

```text
시퀀스 1: [A, B]
  t=0  x=[1. 0. 0.]  →  h=[0.243 0.642 0.658 0.265]
  t=1  x=[0. 1. 0.]  →  h=[-0.861 -0.555  0.312 -0.531]
시퀀스 2: [C, B]
  t=0  x=[0. 0. 1.]  →  h=[ 0.313 -0.117 -0.231 -0.229]
  t=1  x=[0. 1. 0.]  →  h=[ 0.33  -0.028  0.654 -0.23 ]

마지막 입력이 같아도 최종 기억은 다르다:
  [A,B] 최종 h: [-0.861 -0.555  0.312 -0.531]
  [C,B] 최종 h: [ 0.33  -0.028  0.654 -0.23 ]
```

**포인트**
- 마지막 입력이 똑같이 `B`인데도 최종 `h`가 완전히 다릅니다. **은닉 상태가 앞의 입력(A인지 C인지)을 기억**하고 있기 때문입니다.
- 일반 신경망이라면 같은 입력 `B`에 대해 항상 같은 출력을 냅니다.

### Step 3. PyTorch nn.RNN과 shape

실무에서는 `nn.RNN`을 사용합니다. 입문자가 가장 많이 헷갈리는 부분이 **텐서의 shape**이므로 꼼꼼히 확인합니다.

```python
# ============================================================
# Step 3. PyTorch nn.RNN 사용하기 — 입출력 shape 완전 정복
# ============================================================
import torch
import torch.nn as nn

torch.manual_seed(42)

batch_size = 2   # 한 번에 처리할 시퀀스 개수
seq_len = 5      # 시퀀스 길이 (시점 수)
input_size = 3   # 각 시점 입력 벡터 크기
hidden_size = 4  # 은닉 상태 크기

# batch_first=True → 입력 shape을 (배치, 시퀀스, 특성) 순서로 사용 (입문자에게 직관적)
rnn = nn.RNN(input_size=input_size, hidden_size=hidden_size, batch_first=True)

x = torch.randn(batch_size, seq_len, input_size)
output, h_n = rnn(x)

print("입력 x       :", tuple(x.shape), " (batch, seq_len, input_size)")
print("output       :", tuple(output.shape), " (batch, seq_len, hidden_size) ← 모든 시점의 h")
print("h_n          :", tuple(h_n.shape), " (num_layers, batch, hidden_size) ← 마지막 시점의 h")

# output의 마지막 시점 == h_n 인지 확인
print("output[:, -1] == h_n[0] ?", torch.allclose(output[:, -1], h_n[0]))

# 학습 파라미터 확인 — Step 1에서 직접 만든 W_xh, W_hh, b와 같은 역할
for name, p in rnn.named_parameters():
    print(f"  {name:12s} {tuple(p.shape)}")

# ---- 직접 구현한 RNN과 결과가 같은지 검증 ----
W_ih, W_hh = rnn.weight_ih_l0, rnn.weight_hh_l0
b = rnn.bias_ih_l0 + rnn.bias_hh_l0     # PyTorch는 편향이 2개(합쳐서 사용)
h = torch.zeros(batch_size, hidden_size)
for t in range(seq_len):
    h = torch.tanh(x[:, t] @ W_ih.T + h @ W_hh.T + b)
print("직접 계산한 h == nn.RNN의 h_n ?", torch.allclose(h, h_n[0], atol=1e-6))
```

**실행 결과**

```text
입력 x       : (2, 5, 3)  (batch, seq_len, input_size)
output       : (2, 5, 4)  (batch, seq_len, hidden_size) ← 모든 시점의 h
h_n          : (1, 2, 4)  (num_layers, batch, hidden_size) ← 마지막 시점의 h
output[:, -1] == h_n[0] ? True
  weight_ih_l0 (4, 3)
  weight_hh_l0 (4, 4)
  bias_ih_l0   (4,)
  bias_hh_l0   (4,)
직접 계산한 h == nn.RNN의 h_n ? True
```

**shape 정리 (`batch_first=True` 기준)**

| 텐서 | shape | 의미 |
|---|---|---|
| 입력 `x` | `(batch, seq_len, input_size)` | 시퀀스 묶음 |
| `output` | `(batch, seq_len, hidden_size)` | **모든 시점**의 은닉 상태 → 다대다 문제에 사용 |
| `h_n` | `(num_layers, batch, hidden_size)` | **마지막 시점**의 은닉 상태 → 다대일 문제에 사용 |

> 마지막 검증 결과가 `True`이므로 `nn.RNN` 내부에서도 Step 1~2에서 만든 계산이 그대로 일어나고 있음을 확인했습니다.

### Step 4. 다음 글자 맞히기

`"hell"`을 한 글자씩 입력하면 매 시점 다음 글자를 맞혀 `"ello"`를 출력하도록 학습시킵니다. (다대다 유형)

```mermaid
flowchart LR
    h["'h'"] --> R1((RNN)) --> o1["'e'"]
    e["'e'"] --> R2((RNN)) --> o2["'l'"]
    l1["'l'"] --> R3((RNN)) --> o3["'l'"]
    l2["'l'"] --> R4((RNN)) --> o4["'o'"]
    R1 --> R2 --> R3 --> R4
```

```python
# ============================================================
# Step 4. 다음 글자 맞히기 — "hell" 을 보고 "ello" 를 예측 (다대다, many-to-many)
# ============================================================
import torch
import torch.nn as nn
import matplotlib.pyplot as plt

torch.manual_seed(0)

# ---------- 1) 데이터 준비 ----------
text = "hello"
chars = sorted(set(text))                      # ['e', 'h', 'l', 'o']
char2idx = {c: i for i, c in enumerate(chars)}  # 글자 → 번호
idx2char = {i: c for c, i in char2idx.items()}  # 번호 → 글자
vocab_size = len(chars)

input_str, target_str = text[:-1], text[1:]    # "hell" → "ello"
x_idx = torch.tensor([char2idx[c] for c in input_str])
y_idx = torch.tensor([char2idx[c] for c in target_str])

# 원-핫 인코딩: (1, 4, vocab_size) = (batch, seq_len, input_size)
x = torch.eye(vocab_size)[x_idx].unsqueeze(0)
y = y_idx                                      # 정답은 글자 번호 (CrossEntropyLoss용)
print("글자 사전:", char2idx)
print("입력:", input_str, "→ 정답:", target_str, "| x shape:", tuple(x.shape))


# ---------- 2) 모델 정의 ----------
class CharRNN(nn.Module):
    def __init__(self, vocab_size, hidden_size):
        super().__init__()
        self.rnn = nn.RNN(vocab_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, vocab_size)   # 은닉 상태 → 각 글자 점수

    def forward(self, x):
        out, _ = self.rnn(x)        # out: (batch, seq_len, hidden)
        return self.fc(out), out    # 모든 시점마다 '다음 글자' 점수 출력


model = CharRNN(vocab_size, hidden_size=8)
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.05)


def predict():
    logits, _ = model(x)
    pred = logits.argmax(dim=-1).squeeze(0)
    return "".join(idx2char[i.item()] for i in pred)


# ---------- 3) 학습 ----------
losses = []
for epoch in range(1, 101):
    logits, _ = model(x)                                  # (1, 4, vocab)
    loss = criterion(logits.view(-1, vocab_size), y)      # (4, vocab) vs (4,)
    optimizer.zero_grad()
    loss.backward()        # 시간을 거슬러 기울기 계산 (BPTT)
    optimizer.step()
    losses.append(loss.item())
    if epoch in (1, 5, 10, 20, 50, 100):
        print(f"epoch {epoch:3d} | loss {loss.item():.4f} | 'hell' → '{predict()}'")

# ---------- 4) 시각화: 손실 곡선 + 은닉 상태 히트맵 ----------
_, hidden = model(x)
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
axes[0].plot(losses)
axes[0].set_title("Training loss")
axes[0].set_xlabel("epoch")
axes[0].set_ylabel("cross-entropy")

im = axes[1].imshow(hidden.squeeze(0).detach().T, cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
axes[1].set_xticks(range(len(input_str)))
axes[1].set_xticklabels([f"t={t}\n'{c}'" for t, c in enumerate(input_str)])
axes[1].set_ylabel("hidden unit")
axes[1].set_title("Hidden state h_t over time")
fig.colorbar(im, ax=axes[1])
plt.tight_layout()
plt.savefig("step4_hello.png", dpi=120)
plt.show()
```

**실행 결과**

```text
글자 사전: {'e': 0, 'h': 1, 'l': 2, 'o': 3}
입력: hell → 정답: ello | x shape: (1, 4, 4)
epoch   1 | loss 1.2898 | 'hell' → 'llll'
epoch   5 | loss 0.7131 | 'hell' → 'elll'
epoch  10 | loss 0.3380 | 'hell' → 'ello'
epoch  20 | loss 0.0357 | 'hell' → 'ello'
epoch  50 | loss 0.0009 | 'hell' → 'ello'
epoch 100 | loss 0.0005 | 'hell' → 'ello'
```

![hello 학습 결과](images/step4_hello.png)

**포인트**
- 세 번째와 네 번째 입력은 **똑같이 `'l'`** 인데 정답은 각각 `'l'`과 `'o'`입니다. 입력만 보고는 절대 구분할 수 없고, **앞에 `'l'`이 이미 나왔는지를 기억해야** 맞힐 수 있습니다.
- 오른쪽 히트맵에서 t=2와 t=3의 은닉 상태 색 패턴이 다릅니다. 같은 글자를 보고도 서로 다른 "기억"을 가지고 있다는 뜻입니다.

### Step 5. 사인파 다음 값 예측

과거 20개 값을 보고 다음 1개 값을 예측합니다. 마지막 은닉 상태 `h_n`만 사용하는 **다대일** 유형입니다.

```python
# ============================================================
# Step 5. 시계열 예측 — 사인파의 과거 20개 값으로 다음 값 예측 (다대일, many-to-one)
# ============================================================
import numpy as np
import torch
import torch.nn as nn
import matplotlib.pyplot as plt

torch.manual_seed(0)
np.random.seed(0)

# ---------- 1) 데이터 만들기 ----------
t = np.linspace(0, 40 * np.pi, 2000)
series = np.sin(t) + 0.1 * np.random.randn(len(t))   # 약간의 잡음을 섞은 사인파

window = 20  # 과거 20개를 보고


def make_windows(data, window):
    xs, ys = [], []
    for i in range(len(data) - window):
        xs.append(data[i:i + window])   # 입력: 20개 구간
        ys.append(data[i + window])     # 정답: 바로 다음 값 1개
    return np.array(xs), np.array(ys)


X, Y = make_windows(series, window)
X = torch.tensor(X, dtype=torch.float32).unsqueeze(-1)   # (N, 20, 1)
Y = torch.tensor(Y, dtype=torch.float32).unsqueeze(-1)   # (N, 1)

split = int(len(X) * 0.8)                                 # 앞 80% 학습, 뒤 20% 테스트
X_train, Y_train = X[:split], Y[:split]
X_test, Y_test = X[split:], Y[split:]
print("X_train:", tuple(X_train.shape), "Y_train:", tuple(Y_train.shape))


# ---------- 2) 모델 ----------
class SineRNN(nn.Module):
    def __init__(self, hidden_size=32):
        super().__init__()
        self.rnn = nn.RNN(1, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        _, h_n = self.rnn(x)        # 마지막 시점의 은닉 상태만 사용 (다대일)
        return self.fc(h_n[-1])     # (batch, 1)


model = SineRNN()
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)

# ---------- 3) 미니배치 학습 ----------
batch_size = 64
for epoch in range(1, 21):
    perm = torch.randperm(len(X_train))
    for i in range(0, len(X_train), batch_size):
        idx = perm[i:i + batch_size]
        loss = criterion(model(X_train[idx]), Y_train[idx])
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    if epoch % 5 == 0:
        with torch.no_grad():
            test_loss = criterion(model(X_test), Y_test).item()
        print(f"epoch {epoch:2d} | train {loss.item():.4f} | test {test_loss:.4f}")

# ---------- 4) 시각화 ----------
with torch.no_grad():
    pred = model(X_test).squeeze().numpy()

plt.figure(figsize=(11, 3.6))
plt.plot(Y_test.squeeze().numpy()[:200], label="actual", alpha=0.6)
plt.plot(pred[:200], label="RNN prediction", linewidth=2)
plt.title("Sine wave: next-value prediction on test data (first 200 points)")
plt.xlabel("time step")
plt.legend()
plt.tight_layout()
plt.savefig("step5_sine.png", dpi=120)
plt.show()
```

**실행 결과**

```text
X_train: (1584, 20, 1) Y_train: (1584, 1)
epoch  5 | train 0.0141 | test 0.0143
epoch 10 | train 0.0137 | test 0.0136
epoch 15 | train 0.0107 | test 0.0149
epoch 20 | train 0.0164 | test 0.0141
```

![사인파 예측 결과](images/step5_sine.png)

**포인트**
- 잡음이 섞인 데이터인데도 RNN은 **사인파의 흐름 자체를 학습**해 매끄러운 예측을 합니다.
- `window`(과거 몇 개를 볼지)를 바꿔 보는 것은 아래 도전 과제에서 해 봅니다.

> **도전 과제**
> 1. Step 4의 단어를 `"hello world"`로 바꿔 학습시켜 보세요. (공백도 한 글자입니다)
> 2. Step 5의 `window`를 5, 50으로 바꿔 테스트 손실을 비교해 보세요.
> 3. Step 5의 `hidden_size`를 4로 줄이면 예측 그래프가 어떻게 변하나요?

---

## 7. RNN의 한계

지금까지 RNN은 잘 동작했습니다. 그런데 두 실습 모두 **짧은 시퀀스**(4글자, 20개 값)였다는 점에 주목하세요. 시퀀스가 길어지면 어떻게 될까요?

### 7-1. 장기 의존성 문제

다음 문장의 빈칸을 채워 봅시다.

> "나는 **프랑스**에서 태어나 그곳에서 어린 시절을 보냈고, 이후 여러 나라를 옮겨 다니며 다양한 일을 했다. … (중략) … 그래서 나는 지금도 ___를 유창하게 말한다."

정답 "프랑스어"를 맞히려면 **아주 앞에 나온 "프랑스"를 끝까지 기억**해야 합니다. 이렇게 멀리 떨어진 정보에 의존하는 관계를 **장기 의존성(long-term dependency)** 이라고 합니다. RNN은 이것에 매우 약합니다.

```mermaid
flowchart LR
    A["'프랑스'"] --> R1((RNN)) --> R2((RNN)) --> R3((…)) --> R4((RNN)) --> R5((RNN)) --> Q["___ ?"]
    style A fill:#ffd6d6,stroke:#d62728
    style Q fill:#ffd6d6,stroke:#d62728
    R1 -. "정보가 매 시점마다<br/>조금씩 희미해짐" .-> R5
```

### 7-2. 원인: 기울기 소실과 기울기 폭발

4-2절에서 본 것처럼 BPTT에서는 **같은 값이 시퀀스 길이만큼 반복해서 곱해집니다.** 1보다 조금만 작거나 커도 반복해서 곱하면 결과가 극단적으로 변합니다.

![반복 곱셈의 효과](images/concept_repeated_multiply.png)

| 곱하는 값 | 50번 곱하면 | 일어나는 일 |
|---|---|---|
| 0.9 | 약 0.005 | **기울기 소실(vanishing gradient)**: 앞쪽 시점까지 학습 신호가 거의 전달되지 않아, 먼 과거를 기억하는 법을 배우지 못함 |
| 1.1 | 약 117 | **기울기 폭발(exploding gradient)**: 가중치가 크게 튀어 학습이 불안정해지고 `NaN`이 발생 |

여기에 `tanh`의 기울기도 매번 곱해집니다. `tanh`의 기울기는 **최대 1이고, 값이 조금만 커져도 0에 가까워집니다.** 그래서 RNN에서는 기울기 **소실** 쪽이 훨씬 자주 일어납니다.

![tanh와 그 기울기](images/concept_tanh.png)

### 7-3. 실습 Step 6. 한계를 눈으로 확인하기

두 가지 실험을 합니다.

- **6-1)** 마지막 시점에서 계산한 손실의 기울기가 앞쪽 시점까지 얼마나 전달되는지 측정
- **6-2)** 시퀀스의 **첫 번째 값의 부호(+1/-1)** 만 기억하면 되는 아주 쉬운 문제를 시퀀스 길이를 늘려 가며 풀게 하기 (첫 값 뒤는 의미 없는 잡음)

```python
# ============================================================
# Step 6. RNN의 한계를 눈으로 확인하기
#   6-1) 기울기 소실: 뒤쪽 손실의 기울기가 앞쪽 시점까지 얼마나 전달되는가?
#   6-2) 장기 의존성: "맨 처음 본 값"을 시퀀스 끝까지 기억할 수 있는가?
# ============================================================
import torch
import torch.nn as nn
import matplotlib.pyplot as plt

torch.manual_seed(0)

# ------------------------------------------------------------
# 6-1) 시점별 기울기 크기 측정
# ------------------------------------------------------------
seq_len, hidden_size = 50, 32
cell = nn.RNNCell(1, hidden_size)   # 한 칸짜리 셀을 직접 반복 → 시점별 h_t에 접근 가능
fc = nn.Linear(hidden_size, 1)

x = torch.randn(16, seq_len, 1)
h = torch.zeros(16, hidden_size)
hs = []
for t in range(seq_len):
    h = cell(x[:, t], h)
    h.retain_grad()                 # 중간 결과 h_t의 기울기도 저장해 달라고 요청
    hs.append(h)

loss = fc(hs[-1]).pow(2).mean()     # 손실은 '마지막 시점'에서만 계산
loss.backward()                     # BPTT: 기울기가 t=49 → t=0 방향으로 거슬러 전달

# dLoss/dh_t 의 크기: t가 앞쪽일수록 얼마나 작아지는지 확인
grad_norms = torch.stack([h_t.grad.norm(dim=-1).mean() for h_t in hs])   # (seq_len,)
for t in [49, 40, 30, 20, 10, 0]:
    print(f"t={t:2d} 시점 기울기 크기: {grad_norms[t].item():.2e}")

plt.figure(figsize=(10, 3.6))
plt.semilogy(range(seq_len), grad_norms.numpy(), marker="o", markersize=3)
plt.title("Vanilla RNN: gradient norm |dL/dh_t| (loss at last step only)")
plt.xlabel("time step t  (0 = oldest input)")
plt.ylabel("gradient norm (log scale)")
plt.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("step6_gradient_vanishing.png", dpi=120)
plt.show()


# ------------------------------------------------------------
# 6-2) 장기 기억 테스트: 첫 번째 값의 부호(+1/-1)를 끝에서 맞히기
#      첫 값 이후는 의미 없는 잡음 → 길어질수록 첫 값을 기억하기 어렵다
# ------------------------------------------------------------
def make_memory_task(n, seq_len):
    label = torch.randint(0, 2, (n,))                  # 정답: 0 또는 1
    x = torch.randn(n, seq_len, 1)                     # 잡음 (평균 0, 표준편차 1)
    x[:, 0, 0] = label.float() * 2 - 1                 # 첫 값만 정답 신호(+1 / -1)
    return x, label


class Classifier(nn.Module):
    def __init__(self, hidden_size=32):
        super().__init__()
        self.rnn = nn.RNN(1, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, 2)

    def forward(self, x):
        out, _ = self.rnn(x)
        return self.fc(out[:, -1])     # 마지막 시점에서 판단


def train_and_eval(seq_len, steps=500):
    torch.manual_seed(0)
    model = Classifier()
    opt = torch.optim.Adam(model.parameters(), lr=0.005)
    for _ in range(steps):
        x, y = make_memory_task(64, seq_len)
        loss = nn.functional.cross_entropy(model(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    x, y = make_memory_task(1000, seq_len)
    with torch.no_grad():
        acc = (model(x).argmax(-1) == y).float().mean().item()
    return acc


lengths = [5, 10, 20, 50, 100]
rnn_acc = []
for L in lengths:
    acc = train_and_eval(L)
    rnn_acc.append(acc)
    print(f"시퀀스 길이 {L:3d} → RNN 정확도 {acc:.1%}")

plt.figure(figsize=(8, 3.6))
plt.bar([str(L) for L in lengths], rnn_acc, color="tab:blue")
plt.axhline(0.5, color="red", linestyle="--", label="random guess (50%)")
plt.ylim(0, 1.05)
plt.title("Vanilla RNN: remember the FIRST value until the end")
plt.xlabel("sequence length")
plt.ylabel("test accuracy")
plt.legend()
plt.tight_layout()
plt.savefig("step6_long_term_rnn.png", dpi=120)
plt.show()
```

**실행 결과**

```text
t=49 시점 기울기 크기: 3.23e-03
t=40 시점 기울기 크기: 3.71e-05
t=30 시점 기울기 크기: 1.76e-07
t=20 시점 기울기 크기: 1.12e-09
t=10 시점 기울기 크기: 6.50e-12
t= 0 시점 기울기 크기: 3.95e-14
시퀀스 길이   5 → RNN 정확도 100.0%
시퀀스 길이  10 → RNN 정확도 100.0%
시퀀스 길이  20 → RNN 정확도 99.9%
시퀀스 길이  50 → RNN 정확도 48.9%
시퀀스 길이 100 → RNN 정확도 49.1%
```

![시점별 기울기 크기](images/step6_gradient_vanishing.png)

![시퀀스 길이별 정확도](images/step6_long_term_rnn.png)

**결과 해석**
- **6-1**: 마지막 시점(t=49)의 기울기는 약 10⁻³인데, 첫 시점(t=0)에서는 약 10⁻¹⁴입니다. **약 100억 배 작아졌습니다.** 그래프에서 로그 스케일 직선이 내려가는 것은 매 시점 일정한 비율로 곱해져 줄어든다는 뜻이며, 7-2절의 0.9ⁿ 그래프와 같은 모양입니다.
- **6-2**: 길이 20까지는 거의 100%이지만, 길이 50부터는 **약 50%, 즉 동전 던지기 수준**으로 떨어집니다. 문제는 똑같이 쉬운데 단지 거리가 멀어졌을 뿐입니다. 첫 값에서 출발한 학습 신호가 끝까지 도달하지 못하는 것입니다.

> 학습을 훨씬 오래 시키면 RNN이 길이 50 정도는 풀어내기도 합니다. 하지만 거리가 멀수록 필요한 학습량이 급격히 늘고 결과도 불안정합니다. **같은 학습 조건에서 비교한다**는 점이 이 실험의 핵심입니다.

### 7-4. RNN을 고쳐 보려는 시도들과 그 한계

| 방법 | 아이디어 | 효과 | 한계 |
|---|---|---|---|
| **그래디언트 클리핑**<br/>`clip_grad_norm_` | 기울기가 너무 크면 잘라 냄 | 기울기 **폭발**은 막음 | 기울기 **소실**은 해결 못 함 |
| **Truncated BPTT** | 일정 길이까지만 거슬러 역전파 | 계산량과 불안정성 감소 | 그 길이보다 먼 의존성은 아예 배우지 못함 |
| **ReLU 활성화, 가중치 초기화 조정** | 곱해지는 값을 1에 가깝게 유지 | 일부 개선 | 학습 중 쉽게 다시 불안정해짐 |

```python
# 참고: 그래디언트 클리핑은 이렇게 한 줄로 쓴다 (loss.backward()와 optimizer.step() 사이)
torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
```

이 방법들은 모두 **증상을 완화**할 뿐입니다. 근본 원인은 RNN의 구조 자체, 즉 **기억이 매 시점 "곱셈과 tanh"를 통과해야만 다음으로 전달된다는 점**에 있습니다.

### 7-5. RNN 한계 정리

| 한계 | 원인 | 결과 |
|---|---|---|
| 장기 의존성 학습 실패 | 기울기 소실 | 먼 과거 정보를 활용하지 못함 |
| 학습 불안정 | 기울기 폭발 | 손실이 튀거나 `NaN` 발생 |
| 기억의 덮어쓰기 | 매 시점 은닉 상태 전체를 새로 계산 | 중요한 정보와 불필요한 정보를 구분해 보관할 수 없음 |
| 느린 학습 | 시점을 순서대로 계산해야 함 | 병렬화가 어려움 (→ 이후 Transformer의 등장 배경) |

---

## 8. 해결책을 향해 LSTM의 필요성

### 8-1. 필요한 것은 "구조의 변화"

7장의 결론을 뒤집어 보면 해결책의 방향이 보입니다.

> **문제** 기억이 매 시점 곱셈과 tanh를 통과하면서 희미해진다.
> **해결 방향** 기억을 **곱셈 대신 덧셈으로 이어지는 별도의 통로**로 전달하고, 무엇을 **기억하고, 지우고, 꺼내 쓸지** 네트워크가 스스로 **선택**하게 하자.

이 아이디어를 구현한 것이 **LSTM(Long Short-Term Memory)** 입니다. (Hochreiter & Schmidhuber, 1997)

**Vanilla RNN**: 기억이 매 시점 곱셈과 tanh를 통과하며 변형됨

```mermaid
flowchart LR
    r1["h_1"] -- "× W, tanh" --> r2["h_2"] -- "× W, tanh" --> r3["h_3"] -- "× W, tanh" --> r4["h_4"]
```

**LSTM**: 기억 전용 고속도로(셀 상태)에서 필요한 만큼만 지우고 더함

```mermaid
flowchart LR
    c1["c_1"] -- "일부 지우기 + 새 정보 더하기" --> c2["c_2"] -- "일부 지우기 + 새 정보 더하기" --> c3["c_3"] -- "일부 지우기 + 새 정보 더하기" --> c4["c_4"]
```

**비유**로 정리하면 이렇습니다.

| | Vanilla RNN | LSTM |
|---|---|---|
| 기억 방식 | 매 시점 **메모지 전체를 다시 쓰는** 사람 | **노트에 필요한 줄만 지우고 추가**하는 사람 |
| 오래된 정보 | 다시 쓸 때마다 조금씩 왜곡되어 사라짐 | 지우라는 결정이 없으면 그대로 유지 |
| 선택 장치 | 없음 | **게이트(gate)**: 망각·입력·출력 게이트 |

### 8-2. 실습 Step 7. LSTM 맛보기

Step 6의 "첫 값 기억하기" 문제에서 `nn.RNN`을 `nn.LSTM`으로 바꿔 봅니다. LSTM의 내부 구조는 다음 강의에서 다루고, 여기서는 **결과의 차이만** 확인합니다.

```python
# ============================================================
# Step 7. (다음 시간 예고) 같은 문제를 LSTM에게 맡기면?
#   Step 6의 '첫 값 기억하기' 문제에서 nn.RNN → nn.LSTM 으로 한 줄만 바꿔 본다.
#   LSTM 내부 구조는 다음 강의에서 다루고, 여기서는 "결과 차이"만 확인한다.
# ============================================================
import torch
import torch.nn as nn
import matplotlib.pyplot as plt


def make_memory_task(n, seq_len):
    label = torch.randint(0, 2, (n,))
    x = torch.randn(n, seq_len, 1)                 # 잡음
    x[:, 0, 0] = label.float() * 2 - 1
    return x, label


class Classifier(nn.Module):
    def __init__(self, cell="rnn", hidden_size=32):
        super().__init__()
        rnn_cls = {"rnn": nn.RNN, "lstm": nn.LSTM}[cell]   # ← 바뀌는 곳은 여기뿐!
        self.rnn = rnn_cls(1, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, 2)
        if cell == "lstm":
            # [LSTM 팁] 망각 게이트(forget gate) 편향을 크게 잡아 "처음엔 기억을 지우지 않도록" 시작
            #  PyTorch LSTM 편향은 [입력 게이트 | 망각 게이트 | 후보 | 출력 게이트] 순서로 4등분되어 있다.
            #  (게이트의 의미는 다음 강의에서 자세히 다룬다)
            with torch.no_grad():
                self.rnn.bias_ih_l0[hidden_size:2 * hidden_size].fill_(3.0)

    def forward(self, x):
        out, _ = self.rnn(x)
        return self.fc(out[:, -1])


def train_and_eval(cell, seq_len, steps=500):
    torch.manual_seed(0)
    model = Classifier(cell)
    opt = torch.optim.Adam(model.parameters(), lr=0.005)
    for _ in range(steps):
        x, y = make_memory_task(64, seq_len)
        loss = nn.functional.cross_entropy(model(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    x, y = make_memory_task(1000, seq_len)
    with torch.no_grad():
        return (model(x).argmax(-1) == y).float().mean().item()


lengths = [5, 10, 20, 50, 100]
results = {"rnn": [], "lstm": []}
for L in lengths:
    for cell in results:
        results[cell].append(train_and_eval(cell, L))
    print(f"길이 {L:3d} | RNN {results['rnn'][-1]:6.1%} | LSTM {results['lstm'][-1]:6.1%}")

# ---------- 시각화: 나란히 막대 그래프 ----------
import numpy as np
pos = np.arange(len(lengths))
plt.figure(figsize=(8, 3.6))
plt.bar(pos - 0.2, results["rnn"], width=0.4, label="Vanilla RNN")
plt.bar(pos + 0.2, results["lstm"], width=0.4, label="LSTM")
plt.axhline(0.5, color="red", linestyle="--", label="random guess")
plt.xticks(pos, [str(L) for L in lengths])
plt.ylim(0, 1.3)
plt.xlabel("sequence length")
plt.ylabel("test accuracy")
plt.title("Remember the FIRST value: RNN vs LSTM")
plt.legend(loc="upper center", ncol=3)
plt.tight_layout()
plt.savefig("step7_rnn_vs_lstm.png", dpi=120)
plt.show()
```

**실행 결과**

```text
길이   5 | RNN 100.0% | LSTM 100.0%
길이  10 | RNN 100.0% | LSTM 100.0%
길이  20 | RNN  99.9% | LSTM 100.0%
길이  50 | RNN  48.9% | LSTM  98.2%
길이 100 | RNN  49.1% | LSTM 100.0%
```

![RNN vs LSTM](images/step7_rnn_vs_lstm.png)

**결과 해석**
- 같은 학습 조건에서 RNN은 길이 50, 100에서 동전 던지기 수준이지만, **LSTM은 길이 100에서도 첫 값을 정확히 기억**합니다.
- 코드에서 망각 게이트 편향을 3으로 초기화한 부분이 있습니다. "처음에는 기억을 지우지 말고 유지하라"는 뜻인데, 왜 이것이 효과적인지는 다음 시간에 게이트 구조를 배우면 자연스럽게 이해할 수 있습니다.

### 8-3. 다음 강의 예고: LSTM 완전 정복

다음 시간에는 다음 질문에 답하며 LSTM의 내부를 열어 봅니다.

1. **셀 상태(cell state)** 는 어떻게 기억을 오래 보존할까?
2. **망각 게이트, 입력 게이트, 출력 게이트**는 각각 무엇을 결정할까?
3. 왜 "덧셈" 구조가 기울기 소실을 막아 줄까?
4. LSTM을 단순화한 **GRU**는 무엇이 다를까?

> **오늘의 한 문장**
> RNN은 은닉 상태로 순서를 기억하지만, 그 기억이 매 시점 곱셈을 통과하며 사라지기 때문에 먼 과거를 배우지 못한다. **LSTM은 기억을 지키는 별도의 통로와 게이트를 추가해 이 문제를 구조적으로 해결한다.**

---

## 9. 정리와 확인 문제

### 9-1. 핵심 정리

| 주제 | 핵심 내용 |
|---|---|
| RNN의 아이디어 | 은닉 상태 `h_t`에 지금까지의 정보를 요약해 다음 시점으로 전달 |
| 수식 | `h_t = tanh(W_xh·x_t + W_hh·h_(t-1) + b)` |
| 가중치 공유 | 모든 시점에서 같은 가중치 사용 → 길이와 무관한 파라미터 수 |
| 입출력 유형 | 일대다, 다대일, 다대다 |
| 학습 | BPTT: 시간을 거슬러 역전파, 기울기가 반복해서 곱해짐 |
| 한계 | 기울기 소실·폭발 → 장기 의존성 학습 실패 |
| 해결 방향 | 기억 전용 통로 + 게이트 → **LSTM** |

### 9-2. 확인 문제

**Q1.** 일반 신경망(MLP)이 시퀀스 데이터를 다루기 어려운 이유 두 가지를 쓰시오.

<details>
<summary>정답 보기</summary>

입력 길이가 고정되어 있어 길이가 다른 시퀀스를 처리할 수 없고, 입력의 순서(앞뒤 관계) 개념이 없다. 또한 위치마다 같은 패턴을 따로 학습해야 한다.

</details>

**Q2.** `nn.RNN(input_size=10, hidden_size=20, batch_first=True)`에 shape이 `(32, 15, 10)`인 텐서를 넣었다. `output`과 `h_n`의 shape은?

<details>
<summary>정답 보기</summary>

`output`: `(32, 15, 20)`, `h_n`: `(1, 32, 20)`

</details>

**Q3.** Step 4에서 같은 입력 `'l'`에 대해 모델이 한 번은 `'l'`, 한 번은 `'o'`를 출력할 수 있는 이유는?

<details>
<summary>정답 보기</summary>

출력은 현재 입력뿐 아니라 이전 은닉 상태(기억)에도 의존한다. 두 시점의 은닉 상태가 다르므로("l이 이미 나왔는가"를 기억) 같은 입력에도 다른 출력을 낸다.

</details>

**Q4.** RNN에서 기울기 소실이 일어나는 이유를 "곱셈"이라는 단어를 넣어 설명하시오.

<details>
<summary>정답 보기</summary>

BPTT에서 앞쪽 시점의 기울기는 각 시점의 기울기(`tanh'` × `W_hh`)를 시퀀스 길이만큼 반복해서 곱한 값이다. 이 값이 1보다 작으면 반복 곱셈으로 지수적으로 작아져 앞쪽 시점에 학습 신호가 전달되지 않는다.

</details>

**Q5.** 그래디언트 클리핑으로 해결할 수 있는 문제와 해결할 수 없는 문제는?

<details>
<summary>정답 보기</summary>

기울기 폭발은 해결할 수 있지만(큰 기울기를 잘라냄), 기울기 소실은 해결할 수 없다(이미 작은 기울기를 키워 주지 않음).

</details>

**Q6.** LSTM이 RNN의 장기 의존성 문제를 해결하기 위해 도입한 두 가지 구조적 아이디어는?

<details>
<summary>정답 보기</summary>

(1) 곱셈 대신 덧셈 위주로 정보가 이어지는 기억 전용 통로인 셀 상태(cell state), (2) 무엇을 지우고, 저장하고, 출력할지 선택하는 게이트(망각·입력·출력 게이트).

</details>

---

## 참고 자료

- PyTorch 공식 문서, [torch.nn.RNN](https://pytorch.org/docs/stable/generated/torch.nn.RNN.html)
- PyTorch 공식 문서, [torch.nn.LSTM](https://pytorch.org/docs/stable/generated/torch.nn.LSTM.html)
- Andrej Karpathy, [The Unreasonable Effectiveness of Recurrent Neural Networks](http://karpathy.github.io/2015/05/21/rnn-effectiveness/)
- Christopher Olah, [Understanding LSTM Networks](https://colah.github.io/posts/2015-08-Understanding-LSTMs/) (다음 강의 예습 자료)
- Hochreiter & Schmidhuber (1997), *Long Short-Term Memory*, Neural Computation 9(8)
