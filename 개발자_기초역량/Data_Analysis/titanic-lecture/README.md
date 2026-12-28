# 타이타닉 생존자 분석 강의교안 (for AI 입문 개발자)

> **주제:** 승객의 정보로 생존 여부를 예측합니다. 데이터 이해부터 모델 비교, 앙상블까지 한 흐름으로 실습합니다.
>
> **실행 환경:** Google Colab (CPU로 충분하며, 전체 실행에 몇 분 걸립니다)
>
> **참고한 노트북:** Manav Sehgal의 [Titanic Data Science Solutions](https://www.kaggle.com/startupsci/titanic-data-science-solutions). 분석 순서와 특성 아이디어를 참고했고, 코드와 설명은 수업용으로 새로 작성했습니다.

## 목차

- [0. 수업 안내](#0-수업-안내)
- [1. 문제 정의와 평가 지표](#1-문제-정의와-평가-지표)
- [2. 데이터 불러오기와 나누기](#2-데이터-불러오기와-나누기)
- [3. 정답(Survived)의 모양 살펴보기](#3-정답survived의-모양-살펴보기)
- [4. 탐색적 데이터 분석: 누가 살아남았나?](#4-탐색적-데이터-분석-누가-살아남았나)
- [5. 결측값: 빈칸에도 이유가 있다](#5-결측값-빈칸에도-이유가-있다)
- [6. 특성 공학: 모델이 이해하기 쉬운 정보 만들기](#6-특성-공학-모델이-이해하기-쉬운-정보-만들기)
- [7. 교차검증으로 모델 비교하기](#7-교차검증으로-모델-비교하기)
- [8. 앙상블: 여러 모델의 투표](#8-앙상블-여러-모델의-투표)
- [9. 최종 평가와 제출](#9-최종-평가와-제출)
- [10. 데이터 누수: 정확도 100%의 비밀](#10-데이터-누수-정확도-100의-비밀)
- [11. 연습문제](#11-연습문제)
- [12. 정리](#12-정리)

## 0. 수업 안내

### 학습 목표

이 수업을 마치면 다음을 할 수 있습니다.

1. 정확도만 보면 왜 속을 수 있는지 숫자로 설명한다.
2. 그래프로 가설을 세우고, 겉으로 보이는 관계를 의심해 본다.
3. 이름 같은 글자에서 쓸모 있는 특성을 꺼낸다.
4. 훈련 점수와 교차검증 점수의 차이로 **과적합**을 알아챈다.
5. 두 모델의 점수 차이가 의미 있는 차이인지, 우연인지 따져 본다.

### 4차시 구성 (차시당 50분)

| 차시 | 내용 | 해당 절 |
|:---:|---|:---:|
| 1 | 문제 정의, 평가 지표, 데이터 살펴보기 | 1-3 |
| 2 | 탐색적 분석, 결측값 | 4-5 |
| 3 | 특성 공학, 교차검증, 모델 비교 | 6-7 |
| 4 | 앙상블, 최종 평가, 데이터 누수 | 8-10 |

연습문제(11절)는 과제로 내거나 차시별로 나누어 쓸 수 있습니다.

### 이 수업 다음에는

| | 타이타닉 (이번 수업) | House Prices (다음 수업) |
|---|---|---|
| 문제 유형 | 분류 (생존 여부) | 회귀 (가격) |
| 정답의 형태 | 0 또는 1 | 연속된 숫자 |
| 평가 지표 | 정확도 (높을수록 좋음) | 로그 가격의 RMSE (낮을수록 좋음) |
| 앙상블 | 투표(Voting) | 평균과 스태킹 |

> 이 데이터의 한 줄 한 줄은 1912년에 실제로 배에 탔던 사람입니다. 숫자를 다루더라도 그 점을 기억하며 분석합시다.

### 전체 흐름

```mermaid
flowchart TD
    A[데이터 불러오기] --> B{데이터 나누기}
    B -->|80%| C[학습용 데이터]
    B -->|20%| D[(최종 시험지<br/>마지막까지 보지 않기)]
    C --> E[탐색적 분석<br/>가설 세우기]
    E --> F[결측값 처리]
    F --> G[특성 공학]
    G --> H[모델 비교<br/>교차검증]
    H --> I[앙상블<br/>투표]
    I --> J[최종 평가]
    D --> J
    J --> K[제출 파일 생성]
```

## 1. 문제 정의와 평가 지표

### 1-1. 무엇을 예측하나요?

승객의 객실 등급, 성별, 나이, 가족 수, 요금 등을 보고 **생존했으면 1, 사망했으면 0** 을 맞히는 문제입니다. 이렇게 정해진 답 중에서 고르는 문제를 **분류**라고 합니다.

### 1-2. 정확도를 작은 예로 이해하기

승객 10명 가운데 실제 생존자가 4명이라고 합시다.

| 승객 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| 실제 | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| 모델 A | 1 | 1 | 1 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| 모델 B | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

$$\text{정확도} = \frac{\text{맞힌 사람 수}}{\text{전체 사람 수}}$$

모델 A는 8명을 맞혀 정확도가 80%입니다. 그런데 모델 B는 **아무 생각 없이 모두 사망이라고 했는데도** 6명을 맞혀 60%입니다. 그래서 정확도는 혼자 보면 안 되고, 항상 이런 "출발선"과 비교해야 합니다.

### 1-3. 어떻게 틀렸는지도 보기

틀리는 방법은 두 가지입니다. 이를 표로 정리한 것이 **혼동 행렬**입니다. 모델 A의 결과를 넣어 보겠습니다.

| | 사망으로 예측 | 생존으로 예측 |
|---|:---:|:---:|
| **실제 사망** | 5 (맞음) | 1 (틀림) |
| **실제 생존** | 1 (틀림) | 3 (맞음) |

이 표에서 두 가지 지표가 나옵니다.

| 지표 | 질문 | 모델 A의 계산 | 결과 |
|---|---|:---:|:---:|
| 정밀도 (precision) | "생존"이라고 **예측한** 사람 중 진짜 생존자는? | $\frac{3}{3+1}$ | 75% |
| 재현율 (recall) | **실제** 생존자 중 모델이 찾아낸 사람은? | $\frac{3}{3+1}$ | 75% |

> **기억하는 법:** 정밀도는 "내가 한 말이 얼마나 믿을 만한가", 재현율은 "놓치지 않고 얼마나 찾았는가"입니다.

```python
# 그래프에 한글이 깨지지 않도록 한글 글꼴 패키지를 설치합니다.
%pip install -qq koreanize-matplotlib
```

```python
import warnings
warnings.filterwarnings("ignore")          # 수업 화면을 깔끔하게 하려고 경고를 숨깁니다

import numpy as np                         # 숫자 계산
import pandas as pd                        # 표 형태 데이터 처리
import matplotlib.pyplot as plt            # 그래프
import koreanize_matplotlib                # 그래프 한글 글꼴 설정
from sklearn.metrics import accuracy_score, precision_score, recall_score

SEED = 42                                  # 난수를 고정해 모두 같은 결과를 얻습니다
BLUE, ORANGE, GRAY = "#2a6fbb", "#e07b39", "#9aa3ad"   # 그래프 색을 통일합니다

actual  = [1, 1, 1, 1, 0, 0, 0, 0, 0, 0]
model_a = [1, 1, 1, 0, 1, 0, 0, 0, 0, 0]
model_b = [0] * 10                         # 모두 사망으로 예측

for name, pred in [("모델 A", model_a), ("모델 B", model_b)]:
    print(name,
          "| 정확도", accuracy_score(actual, pred),
          "| 정밀도", precision_score(actual, pred, zero_division=0),
          "| 재현율", recall_score(actual, pred))
```

실행 결과

```text
모델 A | 정확도 0.8 | 정밀도 0.75 | 재현율 0.75
모델 B | 정확도 0.6 | 정밀도 0.0 | 재현율 0.0
```

모델 B는 정확도가 60%이지만 재현율이 **0**입니다. 생존자를 한 명도 찾지 못했다는 사실이 바로 드러납니다.

## 2. 데이터 불러오기와 나누기

### 2-1. 데이터 불러오기

Colab에서 바로 실행되도록, 공개 GitHub 저장소에 올라와 있는 사본을 읽습니다. 직접 받으려면 [Kaggle 대회 페이지](https://www.kaggle.com/c/titanic/data)에서 `train.csv`와 `test.csv`를 내려받아 Colab 왼쪽 파일 창에 올리세요. 파일이 있으면 그 파일을 먼저 사용합니다.

```python
import os

BASE = "https://raw.githubusercontent.com/agconti/kaggle-titanic/master/data/"

def load(name):
    """직접 올린 파일이 있으면 그것을, 없으면 GitHub 사본을 읽습니다."""
    return pd.read_csv(name if os.path.exists(name) else BASE + name)

raw  = load("train.csv")    # 정답(Survived)이 있는 데이터
test = load("test.csv")     # 정답이 없는 제출용 데이터
assert "Survived" in raw.columns, "다른 수업의 train.csv가 올라와 있는지 확인하세요"

print("train:", raw.shape, "/ test:", test.shape)
raw[["PassengerId", "Survived", "Pclass", "Sex", "Age", "Fare", "Embarked"]].head()
```

실행 결과

```text
train: (891, 12) / test: (418, 11)
   PassengerId  Survived  Pclass     Sex   Age     Fare Embarked
0            1         0       3    male  22.0   7.2500        S
1            2         1       1  female  38.0  71.2833        C
2            3         1       3  female  26.0   7.9250        S
3            4         1       1  female  35.0  53.1000        S
4            5         0       3    male  35.0   8.0500        S
```

| 이름 | 의미 | 종류 |
|---|---|---|
| `Survived` | 생존 여부 (0 사망, 1 생존) | **정답** |
| `Pclass` | 객실 등급 (1, 2, 3등석) | 순서가 있는 범주 |
| `Name` | 이름 (호칭 포함) | 글자 |
| `Sex` | 성별 | 범주 |
| `Age` | 나이 | 숫자 |
| `SibSp` | 함께 탄 형제자매와 배우자 수 | 숫자 |
| `Parch` | 함께 탄 부모와 자녀 수 | 숫자 |
| `Ticket` | 승선권 번호 | 글자 |
| `Fare` | 요금 | 숫자 |
| `Cabin` | 객실 번호 | 글자 |
| `Embarked` | 승선 항구 (C 셰르부르, Q 퀸스타운, S 사우샘프턴) | 범주 |

### 2-2. 분석하기 전에 시험지부터 떼어 놓기

20%를 **최종 시험지**로 떼어 놓고 마지막까지 보지 않습니다. 시험 문제를 미리 보고 공부하면 점수가 좋아도 진짜 실력을 알 수 없는 것과 같습니다. 그래서 그래프를 그리는 탐색 단계보다 **먼저** 나눕니다.

```python
from sklearn.model_selection import train_test_split

# stratify: 생존자 비율이 양쪽에서 같아지도록 나눕니다
train, holdout = train_test_split(raw, test_size=0.2, random_state=SEED, stratify=raw["Survived"])

print(f"학습용     : {len(train)}명, 생존율 {train['Survived'].mean():.1%}")
print(f"최종 시험지: {len(holdout)}명, 생존율 {holdout['Survived'].mean():.1%}")
```

실행 결과

```text
학습용     : 712명, 생존율 38.3%
최종 시험지: 179명, 생존율 38.5%
```

`stratify`를 쓰지 않으면 우연히 한쪽에 생존자가 몰릴 수 있습니다. 분류 문제에서는 거의 항상 쓰는 옵션입니다.

## 3. 정답(Survived)의 모양 살펴보기

```python
count = train["Survived"].value_counts().sort_index()

plt.figure(figsize=(6, 2.6))
bars = plt.barh(["사망 (0)", "생존 (1)"], count.values, color=[GRAY, BLUE])
plt.bar_label(bars, [f"{v}명 ({v / len(train):.1%})" for v in count], padding=4)
plt.xlim(0, count.max() * 1.3); plt.xlabel("승객 수")
plt.title("학습용 데이터의 생존 여부")
plt.tight_layout(); plt.show()
```

![학습용 데이터의 생존 여부](images/fig01.png)

모두 사망으로 예측해도 정확도가 약 62%입니다. 이것이 우리의 **첫 번째 출발선**입니다. 앞으로 만드는 모델은 최소한 이보다 좋아야 합니다.

## 4. 탐색적 데이터 분석: 누가 살아남았나?

### 4-1. 가설부터 세우기

그래프를 그리기 전에 상식으로 먼저 추측해 봅시다. 가설이 있어야 그래프에서 무엇을 볼지 정해집니다.

| 가설 | 근거 | 확인할 특성 |
|---|---|---|
| 여성이 더 많이 살았을 것이다 | "여성과 어린이 먼저" 태웠다고 알려져 있다 | `Sex` |
| 어린이가 더 많이 살았을 것이다 | 위와 같다 | `Age` |
| 1등석 승객이 더 많이 살았을 것이다 | 구명정이 있는 갑판과 가까웠다 | `Pclass` |

### 4-2. 성별과 객실 등급

```python
fig, axes = plt.subplots(1, 3, figsize=(13, 3.8), sharey=True)
SEX = {"female": "여성", "male": "남성"}

def rate_bar(ax, rate, labels, title, colors):
    """생존율 막대그래프를 그리고 값을 표시합니다."""
    bars = ax.bar(labels, rate.values, color=colors)
    ax.bar_label(bars, [f"{v:.0%}" for v in rate], padding=3)
    ax.set_title(title); ax.set_ylim(0, 1.12)

by_sex = train.groupby("Sex")["Survived"].mean()
rate_bar(axes[0], by_sex, [SEX[s] for s in by_sex.index], "성별 생존율", [ORANGE, BLUE])
axes[0].set_ylabel("생존율")

by_class = train.groupby("Pclass")["Survived"].mean()
rate_bar(axes[1], by_class, [f"{p}등석" for p in by_class.index], "객실 등급별 생존율", GRAY)

both = train.groupby(["Pclass", "Sex"])["Survived"].mean().unstack()
for k, (sex, color) in enumerate([("female", ORANGE), ("male", BLUE)]):
    bars = axes[2].bar(np.arange(3) + (k - 0.5) * 0.4, both[sex], width=0.38, color=color, label=SEX[sex])
    axes[2].bar_label(bars, [f"{v:.0%}" for v in both[sex]], padding=3)
axes[2].set_xticks(range(3), ["1등석", "2등석", "3등석"])
axes[2].set_title("등급과 성별을 함께 보면"); axes[2].legend()

plt.tight_layout(); plt.show()
```

![등급과 성별을 함께 보면](images/fig02.png)

**그래프 읽기**

- 여성의 생존율은 74%, 남성은 19%입니다. 성별 하나만으로도 차이가 매우 큽니다.
- 등급이 높을수록 생존율이 높습니다.
- **두 특성을 함께 보면 새로운 사실이 보입니다.** 1, 2등석 여성은 90% 이상 살았지만 3등석 여성은 절반만 살았습니다. "여성이면 생존"이라는 규칙이 3등석에서는 잘 통하지 않습니다.

### 4-3. 나이

```python
bins = np.arange(0, 85, 5)
fig, axes = plt.subplots(1, 2, figsize=(12, 3.8))

axes[0].hist([train.loc[train["Survived"] == 0, "Age"].dropna(),
              train.loc[train["Survived"] == 1, "Age"].dropna()],
             bins=bins, stacked=True, color=[GRAY, BLUE], label=["사망", "생존"])
axes[0].set_xlabel("나이"); axes[0].set_ylabel("승객 수"); axes[0].legend()
axes[0].set_title("나이별 승객 수")

groups = pd.cut(train["Age"], [0, 10, 20, 30, 40, 50, 80],
                labels=["0-10", "11-20", "21-30", "31-40", "41-50", "51-80"])
age_rate = train.groupby(groups, observed=True)["Survived"].agg(["mean", "count"])
bars = axes[1].bar(age_rate.index.astype(str), age_rate["mean"], color=BLUE)
axes[1].bar_label(bars, [f"{m:.0%}\n({c}명)" for m, c in zip(age_rate["mean"], age_rate["count"])],
                  label_type="center", color="white")
axes[1].axhline(train["Survived"].mean(), color=ORANGE, ls="--", label="전체 평균")
axes[1].set_ylim(0, 0.75); axes[1].set_xlabel("나이대"); axes[1].set_ylabel("생존율")
axes[1].set_title("나이대별 생존율"); axes[1].legend()

plt.tight_layout(); plt.show()
```

![나이별 승객 수](images/fig03.png)

10세 이하 어린이의 생존율이 눈에 띄게 높습니다. 그 밖의 나이대는 큰 차이가 없습니다. 즉 나이는 "한 살 많아질수록 조금씩"이 아니라 **"어린이인가 아닌가"** 가 중요해 보입니다.

> **히스토그램 읽기:** 가로축은 나이, 세로축(막대 높이)이 승객 수입니다. 비율을 표시할 때는 사람 수도 함께 적어야 합니다. 5명 중 3명과 500명 중 300명은 똑같이 60%이지만 믿을 수 있는 정도가 다릅니다.

### 4-4. 겉으로 보이는 관계를 의심하기: 승선 항구

셰르부르(C)에서 탄 승객의 생존율이 유난히 높습니다. 항구가 생존에 영향을 주었을까요?

```python
PORT = {"C": "C 셰르부르", "Q": "Q 퀸스타운", "S": "S 사우샘프턴"}
fig, axes = plt.subplots(1, 2, figsize=(12, 3.6))

port_rate = train.groupby("Embarked")["Survived"].mean()
rate_bar(axes[0], port_rate, [PORT[p] for p in port_rate.index], "항구별 생존율", GRAY)
axes[0].set_ylabel("생존율"); axes[0].set_ylim(0, 0.75)

share = pd.crosstab(train["Embarked"], train["Pclass"], normalize="index")
left = np.zeros(len(share))
for p, color in zip([1, 2, 3], [BLUE, "#8fb6de", GRAY]):
    axes[1].barh([PORT[i] for i in share.index], share[p], left=left, color=color, label=f"{p}등석")
    for i, v in enumerate(share[p]):
        if v > 0.06:
            axes[1].text(left[i] + v / 2, i, f"{v:.0%}", ha="center", va="center",
                         color="white" if p == 1 else "black")
    left += share[p].values
axes[1].set_title("항구별 객실 등급 구성"); axes[1].set_xlabel("비율")
axes[1].legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=3, frameon=False)

plt.tight_layout(); plt.show()
```

![항구별 객실 등급 구성](images/fig04.png)

C 항구 승객은 절반 이상이 **1등석**입니다. 항구 자체의 효과라기보다 "부유한 승객이 많이 탄 항구"여서 생존율이 높아 보였을 가능성이 큽니다. 이처럼 뒤에 숨어서 두 값에 모두 영향을 주는 변수를 **교란 변수**라고 합니다.

```mermaid
flowchart LR
    P[객실 등급<br/>숨은 변수] --> E[승선 항구 구성]
    P --> S[생존율]
    E -.->|"겉으로 보이는 관계"| S
```

### 4-5. 그래프도 틀릴 수 있다

원본 노트북은 이 데이터에서 "C 항구에서는 남성의 생존율이 여성보다 높았다"고 관찰했습니다. 놀라운 발견일까요? 그래프 대신 **숫자로** 확인해 봅시다.

```python
table = train.pivot_table(index="Embarked", columns="Sex", values="Survived", aggfunc="mean")
print(table.rename(columns=SEX).map(lambda v: f"{v:.1%}").to_string())
```

실행 결과

```text
Sex          여성     남성
Embarked              
C         87.3%  30.3%
Q         77.8%  10.7%
S         68.3%  16.6%
```

C 항구에서도 여성의 생존율이 훨씬 높습니다. 원본의 관찰은 **그래프를 그리는 코드에서 생긴 착시**로 보입니다. `FacetGrid`로 그래프를 여러 칸에 나눠 그리면서 성별의 순서(`hue_order`)를 지정하지 않으면, 칸마다 데이터에 먼저 나온 성별이 첫 번째 색을 받아 색과 범례가 뒤바뀔 수 있습니다.

> **교훈:** 상식과 어긋나는 그래프가 나오면 새로운 발견이라고 기뻐하기 전에 `groupby`로 숫자를 확인하세요. 유명한 노트북도 틀릴 수 있습니다.

## 5. 결측값: 빈칸에도 이유가 있다

### 5-1. 얼마나 비어 있나요?

```python
missing = pd.DataFrame({"학습용": train.isna().mean(), "제출용(test)": test.isna().mean()})
missing = (missing[missing.max(axis=1) > 0] * 100).round(1)
print(missing.to_string())
```

실행 결과

```text
           학습용  제출용(test)
Age       19.2       20.6
Cabin     77.5       78.2
Embarked   0.3        0.0
Fare       0.0        0.2
```

| 특성 | 상황 | 처리 방법 | 이유 |
|---|---|---|---|
| `Age` | 약 19% 비어 있음 | 호칭별 중앙값 | 호칭이 나이대를 알려 준다 (5-2절) |
| `Embarked` | 두 명만 비어 있음 | 최빈값 | 몇 건뿐이라 영향이 작다 |
| `Fare` | `test`에서 한 명 비어 있음 | 중앙값 | 위와 같다 |
| `Cabin` | 약 78% 비어 있음 | 사용하지 않음 | 너무 많이 비었고, 다른 위험도 있다 (10-3절) |

`Fare`는 `train`에는 빈칸이 없지만 `test`에는 있습니다. **학습 데이터에 문제가 없다고 새 데이터에도 없는 것은 아닙니다.** 그래서 처리 과정에 미리 대비를 넣어 둡니다.

### 5-2. 이름에서 나이의 단서 찾기

이름은 쓸모없어 보이지만 모두 같은 규칙으로 적혀 있습니다.

`Braund, Mr. Owen Harris` → 성, **호칭.** 이름

쉼표와 마침표 사이의 호칭에는 성별, 나이대, 결혼 여부가 담겨 있습니다. 정규 표현식으로 꺼내 봅시다.

| 조각 | 의미 |
|:---:|---|
| `,\s*` | 쉼표와 그 뒤의 공백 |
| `([^.]+)` | 마침표가 아닌 글자들. **괄호 안이 우리가 꺼낼 부분** |
| `\.` | 진짜 마침표 |

```python
def get_title(name):
    """이름에서 호칭을 꺼내고 드문 호칭을 정리합니다."""
    title = name.str.extract(r",\s*([^.]+)\.", expand=False).str.strip()
    # 프랑스어 호칭과 표기가 다른 호칭을 하나로 합칩니다
    title = title.replace({"Mlle": "Miss", "Ms": "Miss", "Mme": "Mrs"})
    # 흔한 호칭 네 가지가 아니면 모두 'Rare'로 묶습니다
    return title.where(title.isin(["Mr", "Miss", "Mrs", "Master"]), "Rare")

title = get_title(train["Name"])
summary = train.groupby(title).agg(인원=("Age", "size"), 나이_중앙값=("Age", "median"),
                                   생존율=("Survived", "mean")).round(2)
summary.index.name = "호칭"
print(summary.to_string())
```

실행 결과

```text
         인원  나이_중앙값   생존율
호칭                       
Master   31     3.0  0.55
Miss    144    22.0  0.71
Mr      412    30.0  0.15
Mrs     107    35.0  0.79
Rare     18    49.0  0.39
```

- `Master`는 당시 **남자아이**에게 쓰던 호칭으로, 나이 중앙값이 한 자리입니다. 남성인데도 생존율이 `Mr`보다 훨씬 높습니다.
- 전체 중앙값 하나로 나이를 채우면 빈칸이 있는 `Master`도 청년이 되어 버립니다. 호칭별로 채우면 훨씬 자연스럽습니다.

이때 중앙값은 **학습 데이터에서만** 구해야 합니다. `fit`은 "학습 데이터에서 배우기", `transform`은 "배운 것을 적용하기"입니다. 이 둘을 나누어 두면 시험지 정보가 새어 들어가지 않습니다.

```python
from sklearn.base import BaseEstimator, TransformerMixin

class AgeByTitle(BaseEstimator, TransformerMixin):
    """Age의 빈칸을 같은 호칭의 중앙값으로 채웁니다."""

    def fit(self, X, y=None):
        self.by_title_ = X.groupby("Title")["Age"].median()   # 호칭별 중앙값을 기억
        self.overall_ = X["Age"].median()                     # 처음 보는 호칭에 대비
        return self

    def transform(self, X):
        X = X.copy()                                          # 원본을 바꾸지 않습니다
        guess = X["Title"].map(self.by_title_)
        X["Age"] = X["Age"].fillna(guess).fillna(self.overall_)
        return X

demo = train.assign(Title=title)
filled = AgeByTitle().fit(demo).transform(demo)
print("채우기 전:", demo["Age"].isna().sum(), "→ 채운 후:", filled["Age"].isna().sum())
```

실행 결과

```text
채우기 전: 137 → 채운 후: 0
```

## 6. 특성 공학: 모델이 이해하기 쉬운 정보 만들기

### 6-1. 가족 수: 많을수록 좋을까?

`SibSp`와 `Parch`를 더하고 본인(1)을 더하면 함께 탄 가족의 크기가 됩니다.

```python
size = train["SibSp"] + train["Parch"] + 1
fam = train.groupby(size)["Survived"].agg(["mean", "count"])

plt.figure(figsize=(8.5, 3.8))
colors = [GRAY if s == 1 else BLUE if s <= 4 else ORANGE for s in fam.index]
bars = plt.bar(fam.index.astype(str), fam["mean"], color=colors)
plt.bar_label(bars, [f"{m:.0%}\n({c}명)" for m, c in zip(fam["mean"], fam["count"])], padding=3)
plt.ylim(0, 0.95); plt.xlabel("가족 크기 (본인 포함)"); plt.ylabel("생존율")
plt.title("가족 크기별 생존율 (회색: 혼자, 파란색: 2-4명, 주황색: 5명 이상)")
plt.tight_layout(); plt.show()
```

![가족 크기별 생존율](images/fig05.png)

혼자인 사람과 대가족은 생존율이 낮고 **2-4명 가족이 가장 높습니다.** 산 모양의 관계입니다. "클수록 좋다" 또는 "작을수록 좋다"만 표현하는 선형 모델은 이런 모양을 배우지 못합니다. 그래서 `혼자 / 소가족 / 대가족` 세 묶음으로 나눠 줍니다. 다만 5명 이상은 인원이 적으므로 세부 숫자를 너무 믿지는 마세요.

### 6-2. 만들 특성 정리

| 특성 | 만드는 방법 | 아이디어 |
|---|---|---|
| `Title` | 이름에서 추출 | 성별, 나이대, 신분을 한 번에 담는다 |
| `FamilySize` | `SibSp + Parch + 1` | 흩어진 정보를 합친다 |
| `FamilyType` | 1명 / 2-4명 / 5명 이상 | 산 모양의 관계를 표현한다 |
| `Fare` | 로그 변환 | 몇 명의 아주 비싼 요금이 미치는 영향을 줄인다 |

```python
def basic(df):
    """새 특성 없이 원래 열만 사용합니다. (비교용)"""
    out = df[["Pclass", "Sex", "Age", "SibSp", "Parch", "Fare", "Embarked"]].copy()
    out["Pclass"] = out["Pclass"].astype(str)     # 등급은 크기가 아니라 종류로 다룹니다
    out["Fare"] = np.log1p(out["Fare"])           # log(1 + 요금): 0원도 안전합니다
    return out

def add_features(df):
    """상식을 담은 새 특성을 만듭니다."""
    out = basic(df)
    out["Title"] = get_title(df["Name"])
    out["FamilySize"] = df["SibSp"] + df["Parch"] + 1
    out["FamilyType"] = pd.cut(out["FamilySize"], [0, 1, 4, 99],
                               labels=["혼자", "소가족", "대가족"]).astype(str)
    return out.drop(columns=["SibSp", "Parch"])   # FamilySize로 합쳤으므로 뺍니다

add_features(train.sort_index()).head(3)
```

실행 결과

```text
  Pclass     Sex   Age      Fare Embarked Title  FamilySize FamilyType
0      3    male  22.0  2.110213        S    Mr           2        소가족
1      1  female  38.0  4.280593        C   Mrs           2        소가족
2      3  female  26.0  2.188856        S  Miss           1         혼자
```

### 6-3. 글자를 숫자로: 원-핫 인코딩

```python
toy = pd.DataFrame({"항구": ["S", "C", "Q", "S"]})
pd.get_dummies(toy, dtype=int)
```

실행 결과

```text
   항구_C  항구_Q  항구_S
0     0     0     1
1     1     0     0
2     0     1     0
3     0     0     1
```

항구를 S=0, C=1, Q=2로 바꾸면 "Q가 C의 2배"라는 엉뚱한 의미가 생깁니다. 원-핫 인코딩은 항구마다 열을 하나씩 만들고 해당하는 곳만 1로 표시해 이런 오해를 막습니다.

### 6-4. 모든 과정을 파이프라인으로 묶기

파이프라인은 여러 처리 단계를 **한 줄로 이은 컨베이어 벨트**입니다. 학습할 때와 예측할 때 똑같은 순서로 처리됩니다.

```mermaid
flowchart LR
    A[원본 데이터] --> B[add_features<br/>새 특성]
    B --> C[AgeByTitle<br/>호칭별 나이]
    C --> D{열의 종류}
    D -->|숫자| E[중앙값 채우기<br/>크기 맞추기]
    D -->|범주| F[최빈값 채우기<br/>원-핫 인코딩]
    E --> G[모델]
    F --> G
```

```python
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

def build(model, use_features=True):
    """전처리와 모델을 하나로 묶은 파이프라인을 만듭니다."""
    # 숫자형: 남은 빈칸은 중앙값으로 채우고 크기를 맞춥니다
    numeric = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())
    # 범주형: 남은 빈칸은 최빈값으로 채우고, 처음 보는 범주는 무시합니다
    category = make_pipeline(SimpleImputer(strategy="most_frequent"),
                             OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    columns = ColumnTransformer([
        ("숫자", numeric,  make_column_selector(dtype_include="number")),
        ("범주", category, make_column_selector(dtype_exclude="number")),
    ])
    if use_features:
        return make_pipeline(FunctionTransformer(add_features), AgeByTitle(), columns, model)
    return make_pipeline(FunctionTransformer(basic), columns, model)
```

**왜 크기를 맞추나요?** 나이는 0-80, 로그 요금은 0-6 정도입니다. KNN처럼 거리를 재는 모델에서는 단위가 큰 나이가 결과를 좌우해 버립니다. `StandardScaler`는 모든 숫자 특성을 평균 0, 표준편차 1로 맞춰 공평하게 만듭니다.

## 7. 교차검증으로 모델 비교하기

### 7-1. 교차검증이란?

모의고사를 한 번만 보면 운이 크게 작용합니다. 그래서 데이터를 5조각으로 나누고, **조각마다 한 번씩 돌아가며 시험지 역할**을 하게 한 뒤 평균을 냅니다.

```python
fig, ax = plt.subplots(figsize=(8, 3))
for r in range(5):
    for f in range(5):
        is_test = (r == f)
        ax.barh(r, 0.96, left=f, color=ORANGE if is_test else BLUE, alpha=1 if is_test else 0.35)
        ax.text(f + 0.48, r, "검증" if is_test else "학습", ha="center", va="center",
                color="white" if is_test else "black")
ax.set_yticks(range(5), [f"{i + 1}회차" for i in range(5)]); ax.invert_yaxis()
ax.set_xticks([f + 0.48 for f in range(5)], [f"조각 {f + 1}" for f in range(5)])
ax.set_title("5겹 교차검증: 모든 조각이 한 번씩 검증에 쓰인다")
for side in ax.spines.values(): side.set_visible(False)
ax.tick_params(length=0)
plt.tight_layout(); plt.show()
```

![5겹 교차검증: 모든 조각이 한 번씩 검증에 쓰인다](images/fig06.png)

우리 데이터는 712명뿐이라 조각 하나가 약 142명입니다. **한 명만 더 맞혀도 0.7%포인트**가 움직입니다. 그래서 나누는 방법을 바꿔 가며 5겹 교차검증을 5번 반복해 총 25번의 점수를 평균 냅니다.

### 7-2. 두 번째 출발선: 규칙 하나짜리 "모델"

머신러닝을 쓰기 전에 "여성이면 생존, 남성이면 사망"이라는 규칙만 써 보면 어떨까요?

```python
from sklearn.model_selection import RepeatedStratifiedKFold, cross_val_score

y = train["Survived"]
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=5, random_state=SEED)

history = []                                # 단계별 점수를 기록합니다
def record(name, scores):
    history.append((name, np.mean(scores), np.std(scores)))
    print(f"{name:<14} 정확도 {np.mean(scores):.3f}  (흔들림 ±{np.std(scores):.3f})")

def evaluate(model):
    """25번의 교차검증 점수를 돌려줍니다."""
    return cross_val_score(model, train, y, cv=cv, scoring="accuracy")

rule = (train["Sex"] == "female").astype(int)
folds = [idx for _, idx in cv.split(train, y)]       # 비교를 위해 같은 조각으로 채점합니다
record("모두 사망", [1 - y.iloc[i].mean() for i in folds])
record("여성이면 생존", [(rule.iloc[i] == y.iloc[i]).mean() for i in folds])
```

실행 결과

```text
모두 사망          정확도 0.617  (흔들림 ±0.003)
여성이면 생존        정확도 0.789  (흔들림 ±0.032)
```

규칙 한 줄로 약 79%가 나왔습니다. **이보다 못한 복잡한 모델은 쓸 이유가 없습니다.** 진짜 비교 대상은 62%가 아니라 79%입니다.

### 7-3. 로지스틱 회귀 이해하기

로지스틱 회귀는 두 단계로 생각하면 쉽습니다.

**1단계. 점수를 매긴다.** 여성이면 +, 3등석이면 - 처럼 특성마다 가산점과 감점을 주어 모두 더합니다. 이 점수를 $z$라고 합시다.

**2단계. 점수를 확률로 바꾼다.** 점수는 -100일 수도, +100일 수도 있지만 확률은 0과 1 사이여야 합니다. 이 변환을 시그모이드 함수가 합니다.

$$p = \frac{1}{1 + e^{-z}}$$

| 점수 $z$ | -4 | -2 | 0 | 2 | 4 |
|---|:---:|:---:|:---:|:---:|:---:|
| 생존 확률 $p$ | 2% | 12% | 50% | 88% | 98% |

점수가 0이면 반반이고, 커질수록 100%에, 작아질수록 0%에 가까워집니다. 확률이 50% 이상이면 "생존"으로 예측합니다.

```python
z = np.linspace(-6, 6, 200)
plt.figure(figsize=(7, 3.4))
plt.plot(z, 1 / (1 + np.exp(-z)), color=BLUE, lw=2.5)
for point in [-4, -2, 0, 2, 4]:
    p = 1 / (1 + np.exp(-point))
    plt.scatter(point, p, color=ORANGE, zorder=3)
    plt.annotate(f"{p:.0%}", (point, p), textcoords="offset points", xytext=(8, -12))
plt.axhline(0.5, color=GRAY, ls="--", lw=1)
plt.text(-6, 0.53, "50% 이상이면 생존으로 예측", fontsize=9)
plt.ylim(-0.14, 1.08); plt.xlabel("점수 z"); plt.ylabel("생존 확률 p"); plt.title("시그모이드: 점수를 확률로 바꾸는 함수")
plt.tight_layout(); plt.show()
```

![시그모이드: 점수를 확률로 바꾸는 함수](images/fig07.png)

```python
from sklearn.linear_model import LogisticRegression

logistic = LogisticRegression(max_iter=1000)
before = evaluate(build(logistic, use_features=False))
after  = evaluate(build(logistic))
record("로지스틱(기본)", before)
record("+ 특성 공학", after)

def versus(name, a, b):
    """같은 시험지(조각)끼리 짝을 지어 b가 a보다 나은지 비교합니다."""
    d = b - a
    print(f"{name}: 평균 {d.mean():+.3f}, 25번 중 {(d > 0).sum()}번 승 / {(d == 0).sum()}번 무 / {(d < 0).sum()}번 패")

versus("특성 공학의 효과", before, after)
```

실행 결과

```text
로지스틱(기본)       정확도 0.793  (흔들림 ±0.034)
+ 특성 공학        정확도 0.824  (흔들림 ±0.032)
특성 공학의 효과: 평균 +0.031, 25번 중 25번 승 / 0번 무 / 0번 패
```

원래 열만 넣은 로지스틱 회귀는 "여성이면 생존" 규칙과 거의 같습니다. 그런데 **같은 모델에 더 좋은 특성을 주자** 점수가 약 3%포인트 올랐습니다. 모델을 바꾸기 전에 특성을 먼저 고민해야 하는 이유입니다.

**흔들림이 ±3%포인트인데 3%포인트 오른 것을 믿어도 될까요?** 흔들림의 대부분은 "이번 시험지가 쉬웠나, 어려웠나"의 차이입니다. 그래서 평균만 비교하지 말고 **같은 시험지에서 누가 이겼는지** 짝지어 비교해야 합니다. 여기서는 25번 모두 이겼으므로 믿을 만한 개선입니다.

### 7-4. 과적합: 외운 것과 이해한 것의 차이

결정 트리는 스무고개처럼 질문을 이어 가며 답을 찾습니다. 질문을 몇 번까지 허용할지(`max_depth`)를 바꾸면서 두 점수를 비교해 봅시다.

- **훈련 점수:** 공부한 문제를 그대로 다시 풀었을 때의 점수
- **교차검증 점수:** 처음 보는 문제를 풀었을 때의 점수

```python
from sklearn.tree import DecisionTreeClassifier

depths = list(range(1, 16))
train_score, cv_score = [], []
for d in depths:
    tree = build(DecisionTreeClassifier(max_depth=d, random_state=SEED))
    train_score.append(tree.fit(train, y).score(train, y))
    cv_score.append(evaluate(tree).mean())

plt.figure(figsize=(8, 4))
plt.plot(depths, train_score, marker="o", color=GRAY, label="훈련 점수 (외운 문제)")
plt.plot(depths, cv_score, marker="o", color=BLUE, label="교차검증 점수 (처음 보는 문제)")
plt.fill_between(depths, cv_score, train_score, color=ORANGE, alpha=0.15)
plt.text(11, 0.87, "과적합", color=ORANGE, fontsize=13)
plt.xlabel("트리의 깊이 (질문 횟수)"); plt.ylabel("정확도"); plt.xticks(depths)
plt.title("깊어질수록 외우기만 잘한다"); plt.legend()
plt.tight_layout(); plt.show()

print(f"깊이  3: 훈련 {train_score[2]:.3f} / 교차검증 {cv_score[2]:.3f}")
print(f"깊이 15: 훈련 {train_score[14]:.3f} / 교차검증 {cv_score[14]:.3f}")
```

![깊어질수록 외우기만 잘한다](images/fig08.png)

실행 결과

```text
깊이  3: 훈련 0.840 / 교차검증 0.825
깊이 15: 훈련 0.982 / 교차검증 0.763
```

깊어질수록 훈련 점수는 계속 오르지만 교차검증 점수는 오히려 떨어집니다. 문제와 답을 통째로 외운 학생이 새로운 문제를 못 푸는 것과 같습니다.

> **원본 노트북 다시 보기:** 원본은 여러 모델을 **훈련 점수**로 순위 매겨, 86.76점으로 공동 1위인 결정 트리와 랜덤 포레스트 가운데 랜덤 포레스트를 골랐습니다. 하지만 훈련 점수로는 "잘 외우는 모델"이 유리합니다. 모델은 반드시 처음 보는 데이터의 점수로 비교해야 합니다.

얕은 트리는 사람이 읽을 수 있다는 장점도 있습니다.

```python
from sklearn.tree import plot_tree

small = build(DecisionTreeClassifier(max_depth=2, random_state=SEED)).fit(train, y)
names = [n.split("__")[1] for n in small[-2].get_feature_names_out()]

plt.figure(figsize=(11, 4.6))
plot_tree(small[-1], feature_names=names, class_names=["사망", "생존"], filled=True,
          impurity=False, proportion=True, rounded=True, fontsize=9)
plt.title("깊이 2 결정 트리 (조건이 참이면 왼쪽으로)")
plt.tight_layout(); plt.show()
```

![깊이 2 결정 트리](images/fig09.png)

**읽는 법:** 원-핫 인코딩한 열은 0 또는 1이므로 `Title_Mr <= 0.5`는 "Mr가 **아니다**"라는 뜻입니다. `value`는 그 칸에 있는 [사망 비율, 생존 비율]입니다. `Fare`의 기준값은 로그를 씌우고 크기를 맞춘 뒤의 값이라 실제 요금이 아닙니다.

### 7-5. 성격이 다른 모델 비교하기

| 모델 | 한 줄 설명 | 비유 |
|---|---|---|
| 로지스틱 회귀 | 가산점과 감점을 더해 확률로 바꿈 | 채점표로 평가하는 심사위원 |
| KNN | 가장 비슷한 승객 15명의 다수결 | 이웃에게 물어보는 사람 |
| SVM | 두 집단 사이에 가장 넓은 경계를 그림 | 두 마을 사이에 넓은 길을 내는 사람 |
| 결정 트리 | 질문을 이어 가며 분류 | 스무고개 |
| 랜덤 포레스트 | 서로 다른 트리 여러 개의 다수결 | 스무고개 동호회의 투표 |
| 그레이디언트 부스팅 | 앞 트리의 실수를 다음 트리가 보완 | 오답 노트를 반복하는 학생 |

```python
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier

models = {
    "로지스틱 회귀": logistic,
    "KNN": KNeighborsClassifier(n_neighbors=15),
    "SVM": SVC(random_state=SEED),
    "결정 트리(제한 없음)": DecisionTreeClassifier(random_state=SEED),
    # min_samples_leaf=3: 마지막 칸에 최소 3명은 남겨 과적합을 줄입니다
    "랜덤 포레스트": RandomForestClassifier(n_estimators=200, min_samples_leaf=3, random_state=SEED),
    "부스팅": GradientBoostingClassifier(n_estimators=100, learning_rate=0.05, max_depth=3,
                                       subsample=0.7, random_state=SEED),
}

# 모델마다 훈련 점수와 교차검증 점수를 구합니다 (1분 안팎 걸립니다)
rows, all_scores = {}, {}
for name, m in models.items():
    s = all_scores[name] = evaluate(build(m))
    rows[name] = {"훈련": build(m).fit(train, y).score(train, y), "교차검증": s.mean(), "흔들림": s.std()}
compare = pd.DataFrame(rows).T.sort_values("교차검증", ascending=False)
print(compare.round(3).to_string(), "\n")
versus("로지스틱 회귀 → 부스팅", all_scores["로지스틱 회귀"], all_scores["부스팅"])
versus("결정 트리 → 부스팅   ", all_scores["결정 트리(제한 없음)"], all_scores["부스팅"])
```

실행 결과

```text
                 훈련   교차검증    흔들림
부스팅           0.883  0.828  0.032
SVM           0.846  0.825  0.028
로지스틱 회귀       0.826  0.824  0.032
랜덤 포레스트       0.883  0.823  0.027
KNN           0.843  0.822  0.029
결정 트리(제한 없음)  0.985  0.765  0.032 

로지스틱 회귀 → 부스팅: 평균 +0.003, 25번 중 10번 승 / 5번 무 / 10번 패
결정 트리 → 부스팅   : 평균 +0.063, 25번 중 24번 승 / 0번 무 / 1번 패
```

```python
order = compare.iloc[::-1]
plt.figure(figsize=(9, 4))
plt.errorbar(order["교차검증"], order.index, xerr=order["흔들림"], fmt="o", color=BLUE,
             capsize=4, label="교차검증 (선은 흔들림의 폭)")
plt.scatter(order["훈련"], order.index, color=GRAY, marker="D", label="훈련 점수")
plt.axvline(history[1][1], color=ORANGE, ls="--", label="'여성이면 생존' 규칙")
plt.xlabel("정확도"); plt.title("모델 비교: 훈련 점수에 속지 말자")
plt.legend(loc="upper center", bbox_to_anchor=(0.45, -0.16), ncol=3, frameon=False)
plt.tight_layout(); plt.show()
```

![모델 비교: 훈련 점수에 속지 말자](images/fig10.png)

**그래프 읽기**

- 훈련 점수(회색)로는 제한 없는 결정 트리가 압도적인 1위지만, 교차검증(파란색)으로는 **꼴찌**이고 규칙 한 줄보다도 못합니다.
- 결정 트리를 뺀 나머지 다섯 모델의 차이는 1%포인트도 되지 않습니다. 짝지어 비교해도 부스팅과 로지스틱 회귀는 이기고 지기를 반복합니다. **1등과 5등을 자신 있게 가릴 수 없습니다.**
- 반면 부스팅과 제한 없는 결정 트리의 차이는 거의 모든 시험지에서 나타납니다. 이런 차이는 믿을 만합니다.

### 7-6. 로지스틱 회귀는 무엇을 중요하게 보았나?

```python
fitted = build(logistic).fit(train, y)
names = [n.split("__")[1] for n in fitted[-2].get_feature_names_out()]
coef = pd.Series(fitted[-1].coef_[0], index=names)
top = coef[coef.abs().sort_values(ascending=False).index[:12]].sort_values()

plt.figure(figsize=(8, 4.4))
plt.barh(top.index, top.values, color=[BLUE if v > 0 else ORANGE for v in top])
plt.axvline(0, color="black", lw=0.8)
plt.xlabel("계수 (파란색: 생존 점수를 올림, 주황색: 내림)")
plt.title("로지스틱 회귀 계수의 절댓값이 큰 특성 12개")
plt.tight_layout(); plt.show()
```

![로지스틱 회귀 계수의 절댓값이 큰 특성 12개](images/fig11.png)

4절에서 세운 가설과 비교해 보세요. 여성, 어린이(`Master`), 1등석은 점수를 올리고 `Mr`, 3등석, 대가족은 점수를 내립니다.

**이상한 점을 찾았나요?** 6-1절에서 혼자 탄 사람의 생존율은 30%로 낮았는데, 여기서는 `FamilyType_혼자`가 점수를 **올립니다.** 혼자 탄 사람 중에는 생존율이 낮은 성인 남성이 많습니다. 그 불리함은 이미 `Mr`와 `Sex_male`이 가져갔으므로, 계수는 "성별과 등급 등이 같은 사람끼리 비교했을 때"의 효과를 보여 줍니다. 4-4절의 승선 항구와 같은 원리입니다.

> **해석할 때 주의:** `Title`과 `Sex`는 정보가 겹치므로 하나의 중요도가 둘로 나뉘어 나타날 수 있습니다. 또 계수가 크다고 해서 그것이 생존의 **원인**이라는 뜻은 아닙니다.

## 8. 앙상블: 여러 모델의 투표

### 8-1. 다수결과 확률 평균

세 모델이 어떤 승객의 생존 확률을 이렇게 예측했다고 합시다.

| | 생존 확률 | 판정 |
|---|:---:|:---:|
| 모델 A | 90% | 생존 |
| 모델 B | 45% | 사망 |
| 모델 C | 40% | 사망 |
| **하드 보팅** (다수결) | - | **사망** (2 대 1) |
| **소프트 보팅** (확률 평균) | 58% | **생존** |

A는 매우 확신하고, B와 C는 애매하게 반대했습니다. 하드 보팅은 확신의 정도를 버리지만 **소프트 보팅은 확신까지 반영**합니다. 여기서는 계산 방식이 서로 다른 세 모델로 소프트 보팅을 하겠습니다.

```mermaid
flowchart LR
    X[승객 정보] --> A[로지스틱 회귀]
    X --> B[랜덤 포레스트]
    X --> C[부스팅]
    A -->|확률| M[확률 평균]
    B -->|확률| M
    C -->|확률| M
    M --> P{50% 이상?}
    P -->|예| S[생존]
    P -->|아니오| D[사망]
```

```python
from sklearn.ensemble import VotingClassifier

def make_vote():
    return VotingClassifier(
        estimators=[(n, build(models[n])) for n in ["로지스틱 회귀", "랜덤 포레스트", "부스팅"]],
        voting="soft")                      # 확률을 평균 냅니다

vote_scores = evaluate(make_vote())
record("소프트 보팅", vote_scores)
print(f"가장 좋은 단일 모델({compare.index[0]}): {compare['교차검증'].iloc[0]:.3f}")
```

실행 결과

```text
소프트 보팅         정확도 0.822  (흔들림 ±0.032)
가장 좋은 단일 모델(부스팅): 0.828
```

**결과를 정직하게 읽어 봅시다.** 앙상블이 가장 좋은 단일 모델을 이기지 못했습니다. 세 모델이 대부분 같은 승객을 틀리면 투표를 해도 나아지지 않습니다. 그래도 앙상블은 여러 모델 중 운 나쁘게 하나를 잘못 고를 위험을 줄여 줍니다. 이 수업에서는 소프트 보팅을 최종 모델로 정하고 시험지를 열겠습니다.

### 8-2. 지금까지의 여정

```python
hist = pd.DataFrame(history, columns=["단계", "정확도", "흔들림"])

plt.figure(figsize=(9, 4))
plt.errorbar(hist["단계"], hist["정확도"], yerr=hist["흔들림"], marker="o", color=BLUE,
             lw=2, capsize=4, ecolor=GRAY)
for i, v in enumerate(hist["정확도"]):
    plt.annotate(f"{v:.3f}", (i, v), textcoords="offset points", xytext=(9, -14))
plt.xlim(-0.3, len(hist) - 0.4); plt.ylim(0.55, 0.9)
plt.ylabel("교차검증 정확도 (높을수록 좋음)")
plt.title("단계별 점수 변화 (회색 선은 흔들림의 폭)")
plt.grid(axis="y", alpha=0.3); plt.tight_layout(); plt.show()
```

![단계별 점수 변화](images/fig12.png)

> 세로축을 0이 아닌 0.55에서 시작했습니다. 그래프를 읽을 때 축의 시작점을 확인하는 습관을 들이세요.

가장 큰 도약은 **성별이라는 정보 하나**에서, 그다음은 **특성 공학**에서 나왔습니다. 모델을 바꾸거나 섞은 효과는 작았습니다.

## 9. 최종 평가와 제출

### 9-1. 떼어 두었던 시험지 열기

```python
from sklearn.metrics import ConfusionMatrixDisplay, confusion_matrix

final = make_vote().fit(train, y)
y_hold = holdout["Survived"]
pred = final.predict(holdout)

acc = accuracy_score(y_hold, pred)
margin = 1.96 * np.sqrt(acc * (1 - acc) / len(holdout))     # 95% 오차 범위
print(f"'여성이면 생존' 규칙: {((holdout['Sex'] == 'female') == y_hold).mean():.3f}")
print(f"최종 모델 정확도    : {acc:.3f}  (95% 오차 범위 약 ±{margin:.3f})")
print(f"정밀도 {precision_score(y_hold, pred):.3f} / 재현율 {recall_score(y_hold, pred):.3f}")

cm = ConfusionMatrixDisplay(confusion_matrix(y_hold, pred), display_labels=["사망", "생존"])
fig, ax = plt.subplots(figsize=(4.4, 4))
cm.plot(cmap="Blues", colorbar=False, ax=ax)
plt.xlabel("예측"); plt.ylabel("실제"); plt.title("최종 시험지의 혼동 행렬")
plt.tight_layout(); plt.show()
```

실행 결과

```text
'여성이면 생존' 규칙: 0.777
최종 모델 정확도    : 0.855  (95% 오차 범위 약 ±0.052)
정밀도 0.841 / 재현율 0.768
```

![최종 시험지의 혼동 행렬](images/fig13.png)

**무엇을 배울 수 있나요?**

- 시험지가 179명뿐이라 오차 범위가 ±5%포인트 정도입니다. 소수점 셋째 자리까지 순위를 따지는 것은 의미가 없습니다.
- 정밀도가 재현율보다 높습니다. "생존"이라고 말하면 꽤 믿을 만하지만, 놓치는 생존자도 적지 않다는 뜻입니다.
- 이 결과를 보고 모델을 다시 고치면 시험지는 더 이상 시험지가 아닙니다.

### 9-2. 누구를 틀렸을까?

```python
check = holdout[["Pclass", "Sex", "Survived"]].copy()
check["틀림"] = (pred != y_hold).values
check["놓친 생존자"] = check["틀림"] & (check["Survived"] == 1)
check["잘못 예측한 사망자"] = check["틀림"] & (check["Survived"] == 0)

report = check.groupby(["Sex", "Pclass"]).agg(
    인원=("틀림", "size"), 틀림=("틀림", "sum"),
    놓친_생존자=("놓친 생존자", "sum"), 잘못_예측한_사망자=("잘못 예측한 사망자", "sum"))
print(report.rename(index=SEX).to_string())
```

실행 결과

```text
            인원  틀림  놓친_생존자  잘못_예측한_사망자
Sex Pclass                            
여성  1       15   1       0           1
    2       18   1       0           1
    3       28   7       1           6
남성  1       30   9       7           2
    2       16   2       2           0
    3       72   6       6           0
```

틀린 방식에 뚜렷한 패턴이 있습니다.

- **놓친 생존자 16명 중 15명이 남성**입니다. 모델이 "남성은 대부분 사망"이라고 배웠기 때문에 살아남은 남성을 잘 찾지 못합니다.
- **잘못 예측한 사망자는 3등석 여성이 가장 많습니다**(10명 중 6명). 4-2절에서 보았듯이 3등석 여성은 생존율이 반반이라 원래 맞히기 어려운 집단입니다.

모델은 다수의 패턴을 따르므로 예외인 사람에게서 틀립니다. 이런 분석은 정확도 하나만 볼 때는 알 수 없습니다.

### 9-3. 제출 파일 만들기

마지막에는 시험지까지 합친 전체 데이터로 다시 학습합니다. 데이터가 적을 때는 한 명이라도 더 배우게 하는 것이 유리하기 때문입니다.

```python
final_model = make_vote().fit(raw, raw["Survived"])

submission = pd.DataFrame({
    "PassengerId": test["PassengerId"],
    "Survived": final_model.predict(test).astype(int),
})
assert submission.shape == (418, 2) and submission["Survived"].isin([0, 1]).all()   # 제출 전 점검
submission.to_csv("submission.csv", index=False)
print(f"생존으로 예측한 비율: {submission['Survived'].mean():.1%}")
submission.head()
```

실행 결과

```text
생존으로 예측한 비율: 37.1%
   PassengerId  Survived
0          892         0
1          893         0
2          894         0
3          895         0
4          896         1
```

Colab 왼쪽 파일 창에서 `submission.csv`를 내려받아 [Kaggle 대회 페이지](https://www.kaggle.com/c/titanic)에 제출하면 실제 점수를 확인할 수 있습니다. 교차검증보다 낮게 나오더라도 놀라지 마세요. 데이터가 적어 점수가 크게 흔들리는 대회입니다.

## 10. 데이터 누수: 정확도 100%의 비밀

### 10-1. 리더보드 맨 위의 100%

이 대회의 리더보드 맨 위에는 정확도 **100%** 제출이 많습니다. 천재적인 모델이 아니라, 공개된 승객 명부에서 정답을 찾아 그대로 낸 것으로 여겨집니다. 역사적 사건이라 누가 살았는지 이미 알려져 있기 때문입니다.

### 10-2. 누수 실험

Kaggle 자료에는 빠져 있지만, 더 자세한 타이타닉 자료에는 **탑승한 구명정 번호**가 있습니다. 이 정보를 특성으로 쓰면 어떻게 될까요? 기록이 95% 정확하다고 가정한 **가상의 열**을 만들어 실험해 봅시다.

```python
rng = np.random.default_rng(SEED)
wrong = rng.random(len(train)) < 0.05                  # 5%는 기록이 잘못되었다고 가정
has_boat = np.where(wrong, 1 - y, y)                   # 구명정 기록이 있으면 1 (가상 데이터!)

leaky = add_features(train).assign(Boat=has_boat)
# 특성을 이미 만들었으므로 나머지 단계(나이 채우기 → 열 변환 → 모델)만 사용합니다
leaky_scores = cross_val_score(build(logistic)[1:], leaky, y, cv=cv)

print(f"정상 특성만 사용       : {history[3][1]:.3f}")
print(f"구명정 정보를 넣었을 때: {leaky_scores.mean():.3f}")
```

실행 결과

```text
정상 특성만 사용       : 0.824
구명정 정보를 넣었을 때: 0.952
```

점수가 놀랍게 좋아졌지만 이 모델은 쓸모가 없습니다. 구명정 탑승 여부는 **사고가 난 뒤에야 알 수 있는 값**이고, 사실상 정답을 다르게 적은 것입니다. 교차검증도 이 문제를 잡아내지 못했다는 점에 주목하세요.

### 10-3. 더 교묘한 경우: Cabin

`Cabin`(객실 번호)이 **적혀 있는지**만 봐도 생존율이 다릅니다. 같은 등급끼리 비교해 봅시다.

```python
known = train["Cabin"].notna().map({True: "객실 기록 있음", False: "객실 기록 없음"})
print(train.groupby(["Pclass", known])["Survived"].agg(생존율="mean", 인원="size").round(2).to_string())
```

실행 결과

```text
                  생존율   인원
Pclass Cabin              
1      객실 기록 없음  0.46   35
       객실 기록 있음  0.70  136
2      객실 기록 없음  0.41  135
       객실 기록 있음  0.80   15
3      객실 기록 없음  0.24  382
       객실 기록 있음  0.56    9
```

같은 1등석이어도 기록이 있는 쪽의 생존율이 높습니다. 왜일까요? 한 가지 가능성은 **살아남은 사람이 나중에 자신의 객실을 증언할 수 있었기 때문**입니다. 그렇다면 "기록이 있다"는 사실에 이미 생존 정보가 섞여 있는 셈입니다.

이 자료만으로는 확인할 수 없지만, 의심스러운 특성은 이유를 설명할 수 있을 때까지 쓰지 않는 편이 안전합니다. 그래서 이 교안의 모델에서는 뺐습니다. 다만 2, 3등석은 기록이 있는 사람이 매우 적다는 점도 함께 보세요.

**누수를 의심해야 하는 신호**

- 점수가 상식보다 지나치게 좋다.
- 특성 하나가 혼자서 압도적으로 중요하다.
- 예측하는 시점에 그 값을 알 수 있는지 설명하기 어렵다.
- 값이 비어 있는지 여부가 정답과 관련이 있다.
- 전체 데이터로 평균이나 중앙값을 구한 뒤에 데이터를 나누었다.

> **토론:** 이 모델을 오늘날의 여객선에 적용해도 될까요? 성별과 객실 등급으로 생존을 예측하는 모델을 "좋은 모델"이라고 부를 수 있을까요?

## 11. 연습문제

난이도: ★ 모두 / ★★ 비전공자 도전 / ★★★ 전공자

위의 코드를 모두 실행한 상태에서 풀어 보세요.

### 문제 1 (★) 지표 계산하기

모델이 100명을 예측한 결과가 다음과 같습니다. 정확도, 정밀도, 재현율을 손으로 계산하고 코드로 확인하세요.

| | 사망으로 예측 | 생존으로 예측 |
|---|:---:|:---:|
| **실제 사망** | 55 | 5 |
| **실제 생존** | 15 | 25 |

<details>
<summary>정답 보기</summary>

```python
tn, fp, fn, tp = 55, 5, 15, 25
print("정확도:", (tn + tp) / 100)              # 맞힌 80명 / 전체 100명
print("정밀도:", round(tp / (tp + fp), 3))     # 생존 예측 30명 중 25명이 진짜
print("재현율:", round(tp / (tp + fn), 3))     # 실제 생존자 40명 중 25명을 찾음
```

"생존"이라는 예측은 83%가 맞지만, 실제 생존자의 약 38%를 놓쳤습니다. 정확도 80%만 보면 이 사실을 알 수 없습니다.

</details>

### 문제 2 (★★) KNN의 이웃 수 바꾸기

KNN의 이웃 수를 1, 5, 15, 50, 200으로 바꾸며 훈련 점수와 교차검증 점수를 비교하세요. 이웃이 1명일 때와 200명일 때 각각 어떤 문제가 생기나요?

<details>
<summary>정답 보기</summary>

```python
for k in [1, 5, 15, 50, 200]:
    knn = build(KNeighborsClassifier(n_neighbors=k))
    fit_score = knn.fit(train, y).score(train, y)
    print(f"이웃 {k:>3}명: 훈련 {fit_score:.3f} / 교차검증 {evaluate(knn).mean():.3f}")
```

이웃이 1명이면 훈련 점수는 0.976이지만 교차검증은 0.752로 떨어집니다(과적합). 이웃이 200명이면 너무 많은 사람의 의견을 섞어 개인의 특징이 사라지므로 두 점수가 모두 낮습니다(과소적합). 중간인 15명에서 가장 좋습니다.

참고로 이웃이 1명이면 자기 자신이 가장 가까운 이웃인데도 훈련 점수가 1.0이 아닙니다. 특성이 똑같지만 생사가 갈린 승객들이 있기 때문입니다.

</details>

### 문제 3 (★★) 객실 기록 특성 추가하기

10-3절에서 뺀 "객실 기록이 있는지"를 `HasCabin` 특성으로 넣으면 로지스틱 회귀의 점수가 얼마나 달라지나요? 이 특성을 쓰겠습니까?

<details>
<summary>정답 보기</summary>

```python
def add_cabin(df):
    return add_features(df).assign(HasCabin=df["Cabin"].notna().astype(int))

pipe = build(logistic)
pipe.steps[0] = ("features", FunctionTransformer(add_cabin))   # 특성 단계만 교체
print("기존          :", round(history[3][1], 3))
print("HasCabin 추가 :", round(evaluate(pipe).mean(), 3))
```

0.824에서 0.828로 아주 조금 올랐습니다. 얻는 것은 작고, 생존 여부가 섞여 들어간 특성일 위험은 있습니다. 이럴 때는 쓰지 않는 쪽이 합리적입니다. 쓰겠다고 답했다면 누수가 아니라는 근거를 함께 제시해야 합니다.

</details>

### 문제 4 (★★★) 판정 기준 바꾸기

지금까지는 확률이 50% 이상이면 생존으로 판정했습니다. 기준을 30%부터 70%까지 바꾸면 정밀도와 재현율이 어떻게 변하나요? 구조 현장에서 "살아 있을 가능성이 있는 사람을 놓치면 안 되는" 상황이라면 기준을 어느 쪽으로 옮겨야 할까요?

<details>
<summary>정답 보기</summary>

```python
from sklearn.model_selection import StratifiedKFold, cross_val_predict

# 각 승객을 '보지 않고 배운 모델'이 예측한 생존 확률을 모읍니다
fold5 = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)
proba = cross_val_predict(make_vote(), train, y, cv=fold5, method="predict_proba")[:, 1]

for t in [0.3, 0.4, 0.5, 0.6, 0.7]:
    p = (proba >= t).astype(int)
    print(f"기준 {t:.0%}: 정확도 {accuracy_score(y, p):.3f} | "
          f"정밀도 {precision_score(y, p):.3f} | 재현율 {recall_score(y, p):.3f}")
```

기준을 낮추면 재현율이 오르고(30%에서 0.861) 정밀도가 떨어집니다(0.741). 기준을 높이면 반대가 됩니다. 놓치면 안 되는 상황에서는 **기준을 낮춰** 재현율을 높여야 합니다.

정확도는 어느 기준에서나 0.82 안팎으로 비슷하다는 점도 보세요. 정확도만 봤다면 이런 큰 차이를 몰랐을 것입니다.

</details>

## 12. 정리

### 핵심 요약

| 질문 | 답 |
|---|---|
| 정확도 80%면 좋은 모델인가요? | 출발선("모두 사망" 62%, "여성이면 생존" 79%)과 비교해야 안다 |
| 그래프에서 관계가 보이면 믿어도 되나요? | 숨은 변수가 없는지, 숫자로도 맞는지 확인한다 |
| 빈칸은 어떻게 채우나요? | 다른 특성에서 단서를 찾는다 (호칭 → 나이) |
| 훈련 점수가 높으면 좋은가요? | 외운 것일 수 있다. 처음 보는 데이터의 점수를 본다 |
| 1점 높은 모델이 더 좋은가요? | 같은 시험지끼리 짝지어 비교해 꾸준히 이기는지 본다 |
| 점수가 너무 좋으면? | 데이터 누수를 의심한다 |

### 원본 노트북과 다른 점

| | 원본 (Titanic Data Science Solutions) | 이 교안 |
|---|---|---|
| 모델 비교 기준 | 훈련 점수 | 반복 교차검증 점수와 흔들림 |
| 최종 검증 | Kaggle 제출 점수 | 떼어 둔 시험지 20% 추가 |
| 나이 채우기 | 성별과 등급별 중앙값 | 호칭별 중앙값 |
| 나이와 요금 | 구간으로 나누어 0, 1, 2, 3으로 변환 | 숫자 그대로 사용 (요금은 로그) |
| 추가 내용 | - | 교란 변수, 그래프 착시, 과적합 곡선, 앙상블, 데이터 누수 |

### 참고 자료

- [Kaggle: Titanic - Machine Learning from Disaster](https://www.kaggle.com/c/titanic)
- [Manav Sehgal, Titanic Data Science Solutions](https://www.kaggle.com/startupsci/titanic-data-science-solutions)
- [scikit-learn 사용자 안내서: Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
- [scikit-learn 사용자 안내서: Voting Classifier](https://scikit-learn.org/stable/modules/ensemble.html#voting-classifier)
