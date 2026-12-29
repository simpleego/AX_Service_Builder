# House Prices 데이터 분석 강의교안 (for AI 입문 개발자)

> **주제:** 집의 특징 79가지로 판매 가격을 예측합니다. 데이터 이해부터 스태킹 앙상블까지 한 흐름으로 실습합니다.
>
> **실행 환경:** Google Colab (CPU로 충분하며, 전체 실행에 몇 분 걸립니다)
>
> **참고한 노트북:** Serigne의 [Stacked Regressions : Top 4% on LeaderBoard](https://www.kaggle.com/serigne/stacked-regressions-top-4-on-leaderboard). 분석 순서와 스태킹 아이디어를 참고했고, 코드와 설명은 수업용으로 새로 작성했습니다.

## 목차

- [0. 수업 안내](#0-수업-안내)
- [1. 문제 정의와 평가 지표](#1-문제-정의와-평가-지표)
- [2. 데이터 불러오기와 나누기](#2-데이터-불러오기와-나누기)
- [3. 정답(SalePrice)의 모양 살펴보기](#3-정답saleprice의-모양-살펴보기)
- [4. 탐색적 데이터 분석과 이상치](#4-탐색적-데이터-분석과-이상치)
- [5. 결측값: "모르는 값"과 "원래 없는 것"](#5-결측값-모르는-값과-원래-없는-것)
- [6. 특성 공학: 모델이 이해하기 쉬운 정보 만들기](#6-특성-공학-모델이-이해하기-쉬운-정보-만들기)
- [7. 교차검증으로 모델 비교하기](#7-교차검증으로-모델-비교하기)
- [8. 앙상블: 여러 모델의 의견 모으기](#8-앙상블-여러-모델의-의견-모으기)
- [9. 최종 평가와 제출](#9-최종-평가와-제출)
- [10. 데이터 누수: 0.00000점의 비밀](#10-데이터-누수-000000점의-비밀)
- [11. 연습문제](#11-연습문제)
- [12. 정리](#12-정리)

## 0. 수업 안내

### 학습 목표

이 수업을 마치면 다음을 할 수 있습니다.

1. 가격 예측에서 왜 **로그**를 쓰는지 숫자로 설명한다.
2. 결측값이 "모르는 값"인지 "원래 없는 것"인지 구분해서 처리한다.
3. 교차검증으로 모델을 공정하게 비교한다.
4. 평균 앙상블과 스태킹의 원리를 설명하고 직접 구현한다.
5. 점수가 지나치게 좋을 때 **데이터 누수**를 의심한다.

### 4차시 구성 (차시당 50분)

| 차시 | 내용 | 해당 절 |
|:---:|---|:---:|
| 1 | 문제 정의, 평가 지표, 데이터 살펴보기 | 1-3 |
| 2 | 탐색적 분석, 이상치, 결측값 | 4-5 |
| 3 | 특성 공학, 교차검증, 모델 비교 | 6-7 |
| 4 | 앙상블, 최종 평가, 데이터 누수 | 8-10 |

연습문제(11절)는 과제로 내거나 차시별로 나누어 쓸 수 있습니다.

### 타이타닉 수업과 비교

| | 타이타닉 | House Prices |
|---|---|---|
| 문제 유형 | 분류 (생존 여부) | 회귀 (가격) |
| 정답의 형태 | 0 또는 1 | 34,900달러에서 755,000달러 사이의 숫자 |
| 평가 지표 | 정확도 (높을수록 좋음) | 로그 가격의 RMSE (낮을수록 좋음) |
| 입력 특성 수 | 10개 안팎 | 79개 |
| 새로 배우는 것 | - | 로그 변환, 파이프라인, 교차검증, 스태킹 |

### 전체 흐름

```mermaid
flowchart TD
    A[데이터 불러오기] --> B{데이터 나누기}
    B -->|80%| C[학습용 데이터]
    B -->|20%| D[(최종 시험지<br/>마지막까지 보지 않기)]
    C --> E[탐색적 분석<br/>이상치 확인]
    E --> F[결측값 처리]
    F --> G[특성 공학]
    G --> H[모델 비교<br/>교차검증]
    H --> I[앙상블<br/>평균, 스태킹]
    I --> J[최종 평가]
    D --> J
    J --> K[제출 파일 생성]
```

## 1. 문제 정의와 평가 지표

### 1-1. 무엇을 예측하나요?

미국 아이오와주 에임스(Ames)에서 팔린 집의 정보를 보고 **판매 가격(SalePrice)** 을 맞히는 문제입니다. 면적, 품질 등급, 지어진 해, 동네 같은 정보가 주어집니다.

### 1-2. 어떤 예측이 더 나쁜 예측일까요?

가장 단순한 예로 집 두 채를 생각해 봅시다.

| 집 | 실제 가격 | 예측 가격 | 차이 | 비율로 보면 |
|:---:|---:|---:|---:|:---:|
| A | 1억 | 1억 1천만 | 1천만 | 10% 높음 |
| B | 10억 | 11억 | 1억 | 10% 높음 |

차이만 보면 B가 10배 더 나쁩니다. 하지만 둘 다 "10% 높게" 예측했으니 **똑같은 정도로 틀렸다**고 보는 편이 자연스럽습니다. 그러려면 차이가 아니라 **비율**을 재야 합니다.

로그가 바로 그 일을 합니다. 로그에는 나눗셈을 뺄셈으로 바꾸는 성질이 있기 때문입니다.

$$\log(\text{예측}) - \log(\text{실제}) = \log\left(\frac{\text{예측}}{\text{실제}}\right)$$

왼쪽은 "로그를 씌운 뒤의 차이"이고, 오른쪽은 "비율의 로그"입니다. 즉 로그를 씌우고 빼면 저절로 비율을 비교하게 됩니다. 코드로 확인해 봅시다.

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

SEED = 42                                  # 난수를 고정해 모두 같은 결과를 얻습니다
BLUE, ORANGE, GRAY = "#2a6fbb", "#e07b39", "#9aa3ad"   # 그래프 색을 통일합니다

actual = np.array([1.0, 10.0])             # 실제 가격 (단위: 억)
pred   = np.array([1.1, 11.0])             # 예측 가격 (단위: 억)

print("그냥 뺀 차이  :", (pred - actual).round(4))
print("로그 후의 차이:", (np.log(pred) - np.log(actual)).round(4))
```

실행 결과

```text
그냥 뺀 차이  : [0.1 1. ]
로그 후의 차이: [0.0953 0.0953]
```

그냥 빼면 0.1과 1.0으로 10배 차이가 나지만, 로그를 씌우고 빼면 **둘 다 0.0953**으로 같습니다.

### 1-3. RMSE를 한 단계씩 이해하기

이 대회의 점수는 로그 가격의 RMSE입니다. 이름은 어렵지만 거꾸로 읽으면 계산 순서가 됩니다.

$$\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(\hat{y}_i - y_i)^2}$$

| 순서 | 이름 | 수식 부분 | 왜 하나요? |
|:---:|---|:---:|---|
| 1 | Error (오차) | $\hat{y}_i - y_i$ | 예측이 얼마나 벗어났는지 잽니다 |
| 2 | Squared (제곱) | $(\cdot)^2$ | +와 -가 서로 지워지지 않게 하고, 큰 실수에 더 큰 벌점을 줍니다 |
| 3 | Mean (평균) | $\frac{1}{n}\sum$ | 집 한 채당 평균 벌점을 구합니다 |
| 4 | Root (제곱근) | $\sqrt{\cdot}$ | 제곱했던 단위를 원래대로 되돌립니다 |

여기서 $y_i$는 실제 가격의 로그, $\hat{y}_i$는 예측 가격의 로그입니다.

> **점수 읽는 법:** 로그 RMSE가 0.12이면 $e^{0.12} \approx 1.13$이므로, 예측이 대략 12-13% 정도 빗나간다고 이해하면 됩니다.

```python
def rmse(y_true, y_pred):
    """RMSE: 오차 → 제곱 → 평균 → 제곱근 순서로 계산합니다."""
    error = np.asarray(y_pred) - np.asarray(y_true)   # 1) 오차
    squared = error ** 2                              # 2) 제곱
    mean = squared.mean()                             # 3) 평균
    return float(np.sqrt(mean))                       # 4) 제곱근

print("두 집의 로그 RMSE:", round(rmse(np.log(actual), np.log(pred)), 4))
print("점수 0.12의 의미 : 약", round((np.exp(0.12) - 1) * 100, 1), "% 오차")
```

실행 결과

```text
두 집의 로그 RMSE: 0.0953
점수 0.12의 의미 : 약 12.7 % 오차
```

## 2. 데이터 불러오기와 나누기

### 2-1. 데이터 불러오기

Colab에서 바로 실행되도록, 공개 GitHub 저장소에 올라와 있는 사본을 읽습니다. 직접 받으려면 [Kaggle 대회 페이지](https://www.kaggle.com/c/house-prices-advanced-regression-techniques/data)에서 `train.csv`와 `test.csv`를 내려받아 Colab 왼쪽 파일 창에 올리세요. 파일이 있으면 그 파일을 먼저 사용합니다.

```python
import os

BASE = ("https://raw.githubusercontent.com/data-doctors/"
        "kaggle-house-prices-advanced-regression-techniques/master/data/")

def load(name):
    """직접 올린 파일이 있으면 그것을, 없으면 GitHub 사본을 읽습니다."""
    return pd.read_csv(name if os.path.exists(name) else BASE + name)

raw  = load("train.csv")    # 정답(SalePrice)이 있는 데이터
test = load("test.csv")     # 정답이 없는 제출용 데이터

print("train:", raw.shape, "/ test:", test.shape)
raw[["Id", "Neighborhood", "OverallQual", "GrLivArea", "YearBuilt", "SalePrice"]].head()
```

실행 결과

```text
train: (1460, 81) / test: (1459, 80)
   Id Neighborhood  OverallQual  GrLivArea  YearBuilt  SalePrice
0   1      CollgCr            7       1710       2003     208500
1   2      Veenker            6       1262       1976     181500
2   3      CollgCr            7       1786       2001     223500
3   4      Crawfor            7       1717       1915     140000
4   5      NoRidge            8       2198       2000     250000
```

`train`은 81열, `test`는 80열입니다. 차이 나는 한 열이 우리가 맞혀야 할 `SalePrice`입니다.

자주 쓰는 특성은 다음과 같습니다.

| 이름 | 의미 |
|---|---|
| `OverallQual` | 자재와 마감의 전반적인 품질 (1-10점) |
| `GrLivArea` | 지상층 주거 면적 (제곱피트) |
| `TotalBsmtSF` | 지하실 전체 면적 (제곱피트) |
| `GarageCars` | 차고에 들어가는 차량 수 |
| `YearBuilt` | 지어진 해 |
| `Neighborhood` | 동네 이름 |

### 2-2. 분석하기 전에 시험지부터 떼어 놓기

20%를 **최종 시험지**로 떼어 놓고 마지막까지 보지 않습니다. 시험 문제를 미리 보고 공부하면 점수가 좋아도 진짜 실력을 알 수 없는 것과 같습니다. 그래서 그래프를 그리는 탐색 단계보다 **먼저** 나눕니다.

```python
from sklearn.model_selection import train_test_split

train, holdout = train_test_split(raw, test_size=0.2, random_state=SEED)
print("학습용:", train.shape[0], "채 / 최종 시험지:", holdout.shape[0], "채")
```

실행 결과

```text
학습용: 1168 채 / 최종 시험지: 292 채
```

## 3. 정답(SalePrice)의 모양 살펴보기

로그가 분포를 어떻게 바꾸는지 작은 예로 먼저 봅시다.

| 원래 값 | 1 | 10 | 100 | 1000 |
|---|:---:|:---:|:---:|:---:|
| 상용로그 | 0 | 1 | 2 | 3 |

원래 값은 간격이 9, 90, 900으로 벌어지지만 로그를 씌우면 간격이 모두 1이 됩니다. **큰 값 쪽의 넓은 간격을 좁혀 주는 것**입니다. 집값도 비싼 쪽으로 꼬리가 길어서 같은 효과를 기대할 수 있습니다.

```python
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))

axes[0].hist(train["SalePrice"] / 1000, bins=40, color=BLUE)
axes[0].set_title(f"원래 가격 (왜도 {train['SalePrice'].skew():.2f})")
axes[0].set_xlabel("판매 가격 (천 달러)"); axes[0].set_ylabel("집의 수")

log_price = np.log1p(train["SalePrice"])     # log1p(x) = log(1 + x)
axes[1].hist(log_price, bins=40, color=ORANGE)
axes[1].set_title(f"로그 가격 (왜도 {log_price.skew():.2f})")
axes[1].set_xlabel("log(1 + 판매 가격)"); axes[1].set_ylabel("집의 수")

plt.tight_layout(); plt.show()
```

![원래 가격](images/fig01.png)

**그래프 읽기**

- 왼쪽은 오른쪽으로 꼬리가 깁니다. 비싼 집 몇 채가 멀리 떨어져 있다는 뜻입니다.
- 오른쪽은 좌우가 거의 대칭인 종 모양입니다.
- **왜도(skewness)** 는 분포가 한쪽으로 치우친 정도입니다. 0이면 대칭이고, 양수가 클수록 오른쪽 꼬리가 깁니다.

**왜 `log`가 아니라 `log1p`인가요?** `log(0)`은 계산할 수 없습니다. 1을 더하면 0도 안전하게 처리됩니다. 집값처럼 큰 수에서는 두 결과가 거의 같습니다. 되돌릴 때는 짝이 되는 `expm1`을 씁니다.

앞으로 모델은 로그 가격을 예측합니다. 그러면 모델이 줄이려는 오차와 대회의 점수가 같은 기준이 됩니다.

## 4. 탐색적 데이터 분석과 이상치

### 4-1. 가격과 가장 관련 깊은 특성 찾기

상관계수는 두 숫자가 함께 움직이는 정도를 -1에서 1 사이로 나타냅니다. 1에 가까우면 "하나가 커질 때 다른 하나도 커진다"는 뜻입니다.

```python
# 숫자형 특성만 골라 SalePrice와의 상관계수를 구합니다
corr = (train.drop(columns="Id").corr(numeric_only=True)["SalePrice"]
        .drop("SalePrice").sort_values(ascending=False).head(10))

plt.figure(figsize=(8, 4))
bars = plt.barh(corr.index[::-1], corr.values[::-1], color=BLUE)
plt.bar_label(bars, fmt="%.2f", padding=3)
plt.xlim(0, 0.95); plt.xlabel("상관계수")
plt.title("판매 가격과 상관계수가 높은 특성 10개")
plt.tight_layout(); plt.show()
```

![판매 가격과 상관계수가 높은 특성 10개](images/fig02.png)

전반적 품질(`OverallQual`)과 면적(`GrLivArea`)이 가장 위에 있습니다. "좋은 자재로 지은 넓은 집이 비싸다"는 상식과 맞습니다.

> **주의:** 상관관계는 원인을 뜻하지 않습니다. 또 `GarageCars`와 `GarageArea`처럼 사실상 같은 정보를 담은 특성도 있습니다.

### 4-2. 이상치 찾기

```python
fig, axes = plt.subplots(1, 2, figsize=(12, 4.2))

# 왼쪽: 품질 등급별 가격 분포
levels = sorted(train["OverallQual"].unique())
axes[0].boxplot([train.loc[train["OverallQual"] == q, "SalePrice"] / 1000 for q in levels])
axes[0].set_xticks(range(1, len(levels) + 1), levels)
axes[0].set_xlabel("OverallQual (품질)"); axes[0].set_ylabel("판매 가격 (천 달러)")
axes[0].set_title("품질이 좋을수록 비싸다")

# 오른쪽: 면적과 가격, 이상치 강조
is_outlier = (train["GrLivArea"] > 4000) & (train["SalePrice"] < 300000)
axes[1].scatter(train.loc[~is_outlier, "GrLivArea"], train.loc[~is_outlier, "SalePrice"] / 1000,
                s=12, alpha=0.5, color=BLUE, label="일반적인 집")
axes[1].scatter(train.loc[is_outlier, "GrLivArea"], train.loc[is_outlier, "SalePrice"] / 1000,
                s=90, color=ORANGE, marker="X", label="이상치")
axes[1].set_xlabel("GrLivArea (지상 면적, 제곱피트)"); axes[1].set_ylabel("판매 가격 (천 달러)")
axes[1].set_title("넓은데 유난히 싼 집 두 채"); axes[1].legend(loc="upper left")

plt.tight_layout(); plt.show()
train.loc[is_outlier, ["Id", "GrLivArea", "OverallQual", "SalePrice"]]
```

![품질이 좋을수록 비싸다](images/fig03.png)

실행 결과

```text
        Id  GrLivArea  OverallQual  SalePrice
523    524       4676           10     184750
1298  1299       5642           10     160000
```

주황색 두 집은 면적이 아주 넓고 품질도 최고 등급(10)인데 가격이 낮습니다. 이런 점은 모델, 특히 선형 모델의 직선을 크게 끌어당깁니다. 제곱 오차는 큰 실수에 큰 벌점을 주기 때문입니다.

**그렇다고 마음에 안 드는 점을 다 지우면 안 됩니다.** 판단 기준은 다음과 같습니다.

- 일반적인 패턴에서 뚜렷하게 벗어났는가?
- 극소수인가?
- 지웠을 때 정말 나아지는지 **공정하게** 확인했는가? (7-3절에서 확인합니다)

최종 시험지에서는 이상치를 지우지 않습니다. 실제 서비스에서는 이상한 집이라고 예측을 거부할 수 없기 때문입니다.

## 5. 결측값: "모르는 값"과 "원래 없는 것"

### 5-1. 얼마나 비어 있나요?

```python
missing = train.isna().sum()
missing = missing[missing > 0].sort_values()
percent = missing / len(train) * 100

plt.figure(figsize=(8, 5.4))
bars = plt.barh(percent.index, percent.values, color=[ORANGE if p > 40 else BLUE for p in percent])
plt.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=9)
plt.xlim(0, 112); plt.xlabel("비어 있는 비율 (%)")
plt.title("특성별 결측 비율 (주황색: 40% 초과)")
plt.tight_layout(); plt.show()
```

![특성별 결측 비율](images/fig04.png)

`PoolQC`(수영장 품질)는 99% 이상 비어 있습니다. 쓸모없으니 버려야 할까요? 다음 표에서 **수영장 면적**을 함께 확인해 봅시다.

```python
no_pool = train["PoolQC"].isna()
print("PoolQC가 빈 집 가운데 수영장 면적이 0인 집:",
      (train.loc[no_pool, "PoolArea"] == 0).sum(), "/", no_pool.sum())

no_garage = train["GarageType"].isna()
print("GarageType이 빈 집 가운데 차고 면적이 0인 집:",
      (train.loc[no_garage, "GarageArea"] == 0).sum(), "/", no_garage.sum())
```

실행 결과

```text
PoolQC가 빈 집 가운데 수영장 면적이 0인 집: 1162 / 1162
GarageType이 빈 집 가운데 차고 면적이 0인 집: 64 / 64
```

빈칸은 "조사를 못 했다"가 아니라 **"수영장이 없다", "차고가 없다"** 는 뜻이었습니다. 데이터 설명서(`data_description.txt`)에도 NA가 "시설 없음"이라고 적혀 있습니다. 그래서 종류에 따라 다르게 채웁니다.

| 종류 | 예 | 채우는 방법 | 이유 |
|---|---|---|---|
| 시설이 없음 (범주형) | `PoolQC`, `GarageType`, `BsmtQual` | `"None"` | "없음"도 하나의 정보입니다 |
| 시설이 없음 (숫자) | `GarageArea`, `TotalBsmtSF` | `0` | 없는 차고의 면적은 0입니다 |
| 정말 모르는 값 | `LotFrontage` | 같은 동네의 중앙값 | 같은 동네는 땅 모양이 비슷합니다 |
| 드물게 빠진 값 | `Electrical` | 최빈값 | 몇 건뿐이라 영향이 작습니다 |

```mermaid
flowchart TD
    A[빈칸 발견] --> B{시설이 없어서<br/>비어 있나?}
    B -->|예| C{숫자인가?}
    C -->|예| D[0으로 채우기]
    C -->|아니오| E["None으로 채우기"]
    B -->|아니오| F{비슷한 집단이<br/>있나?}
    F -->|예| G[동네별 중앙값]
    F -->|아니오| H[전체 중앙값 / 최빈값]
```

> **pandas의 함정:** `MasVnrType`(벽돌 장식 종류)은 원본 파일에 `None`이라는 글자가 실제로 적혀 있습니다. 그런데 최신 pandas는 `None`이라는 글자를 결측값으로 읽습니다. 그래서 예전 자료보다 결측 수가 훨씬 많아 보입니다. 우리는 `"None"`으로 다시 채우므로 문제가 없습니다.

### 5-2. 행 하나만 보고 채울 수 있는 것부터 처리하기

```python
# 비어 있으면 "시설 없음"을 뜻하는 범주형 특성
NONE_COLS = ["PoolQC", "MiscFeature", "Alley", "Fence", "FireplaceQu",
             "GarageType", "GarageFinish", "GarageQual", "GarageCond",
             "BsmtQual", "BsmtCond", "BsmtExposure", "BsmtFinType1", "BsmtFinType2",
             "MasVnrType"]
# 비어 있으면 0을 뜻하는 숫자형 특성
ZERO_COLS = ["GarageArea", "GarageCars", "MasVnrArea", "TotalBsmtSF",
             "BsmtFinSF1", "BsmtFinSF2", "BsmtUnfSF", "BsmtFullBath", "BsmtHalfBath"]

def clean(df):
    """결측값의 의미에 맞게 채우고, 필요 없는 열을 뺍니다."""
    df = df.copy()                                   # 원본을 바꾸지 않습니다
    df[NONE_COLS] = df[NONE_COLS].astype(object).fillna("None")
    df[ZERO_COLS] = df[ZERO_COLS].fillna(0)

    # 차고 연도가 없거나 판매 연도보다 미래이면(입력 오류) 집을 지은 해로 대신합니다
    wrong = df["GarageYrBlt"].isna() | (df["GarageYrBlt"] > df["YrSold"])
    df["GarageYrBlt"] = df["GarageYrBlt"].where(~wrong, df["YearBuilt"])

    # 20, 60 같은 숫자지만 크기가 아니라 '주택 유형 번호'이므로 문자로 바꿉니다
    df["MSSubClass"] = df["MSSubClass"].astype(str)

    # Id는 일련번호, Utilities는 거의 모든 집이 같은 값이라 도움이 되지 않습니다
    return df.drop(columns=["Id", "Utilities", "SalePrice"], errors="ignore")

left = clean(train).isna().sum()
print("아직 남은 결측값:", left[left > 0].to_dict())
print("test의 이상한 차고 연도:", test.loc[test["GarageYrBlt"] > 2010, "GarageYrBlt"].tolist())
```

실행 결과

```text
아직 남은 결측값: {'LotFrontage': 217, 'Electrical': 1}
test의 이상한 차고 연도: [2207.0]
```

**핵심 줄 설명**

- `df.copy()`가 없으면 함수 밖의 원본까지 바뀔 수 있습니다.
- `MSSubClass`를 숫자로 두면 모델은 "60번 유형이 20번 유형의 3배"라고 오해합니다. 번호와 크기를 구분해야 합니다.
- `test`에는 차고 연도가 **2207년**인 집이 있습니다. 2007년을 잘못 적은 것으로 보입니다. 실제 데이터에는 이런 오타가 흔합니다.

### 5-3. 다른 집을 참고해야 하는 값: LotFrontage

`LotFrontage`(도로와 맞닿은 길이)는 같은 동네의 중앙값으로 채웁니다. 이때는 **학습 데이터에서만** 중앙값을 구해야 합니다. 시험지까지 섞어 중앙값을 구하면 시험지 정보가 새어 들어가기 때문입니다.

`fit`은 "학습 데이터에서 배우기", `transform`은 "배운 것을 적용하기"입니다. 이 둘을 나누어 두면 규칙이 저절로 지켜집니다.

```python
from sklearn.base import BaseEstimator, TransformerMixin

class FrontageByNeighborhood(BaseEstimator, TransformerMixin):
    """LotFrontage의 빈칸을 같은 동네의 중앙값으로 채웁니다."""

    def fit(self, X, y=None):
        # 학습 데이터에서만 동네별 중앙값을 구해 기억합니다
        self.by_area_ = X.groupby("Neighborhood")["LotFrontage"].median()
        self.overall_ = X["LotFrontage"].median()      # 처음 보는 동네에 대비합니다
        return self

    def transform(self, X):
        X = X.copy()
        guess = X["Neighborhood"].map(self.by_area_)   # 각 집의 동네 중앙값
        X["LotFrontage"] = X["LotFrontage"].fillna(guess).fillna(self.overall_)
        return X

filled = FrontageByNeighborhood().fit(train).transform(train)
print("채우기 전:", train["LotFrontage"].isna().sum(), "→ 채운 후:", filled["LotFrontage"].isna().sum())
```

실행 결과

```text
채우기 전: 217 → 채운 후: 0
```

## 6. 특성 공학: 모델이 이해하기 쉬운 정보 만들기

사람은 집을 볼 때 "1층 면적, 2층 면적, 지하 면적"을 따로 외우지 않고 **"전부 합쳐서 얼마나 넓은가"** 를 봅니다. 이런 상식을 새 열로 만들어 주는 것이 특성 공학입니다.

| 만들 특성 | 계산 | 아이디어 |
|---|---|---|
| `TotalSF` | 지하 + 1층 + 2층 면적 | 전체 넓이가 가격을 좌우한다 |
| `TotalBath` | 욕실 수 (반 욕실은 0.5) | 욕실은 합쳐서 센다 |
| `HouseAge` | 판매 연도 - 지은 해 | 연도보다 "몇 년 된 집인지"가 중요하다 |
| `RemodAge` | 판매 연도 - 리모델링한 해 | 최근에 고친 집이 비싸다 |

### 6-1. 순서가 있는 등급은 숫자로

품질 등급은 `Po < Fa < TA < Gd < Ex` 순서가 있습니다. 순서를 살려 0에서 5까지의 숫자로 바꿉니다. 반대로 동네 이름처럼 순서가 없는 값은 원-핫 인코딩을 씁니다.

```python
QUALITY = {"None": 0, "Po": 1, "Fa": 2, "TA": 3, "Gd": 4, "Ex": 5}
QUALITY_COLS = ["ExterQual", "ExterCond", "BsmtQual", "BsmtCond", "HeatingQC",
                "KitchenQual", "FireplaceQu", "GarageQual", "GarageCond", "PoolQC"]
# 오른쪽 꼬리가 긴 면적 특성: 정답과 같은 이유로 로그를 씌웁니다
LOG_COLS = ["LotArea", "LotFrontage", "GrLivArea", "TotalSF", "1stFlrSF",
            "MasVnrArea", "OpenPorchSF", "WoodDeckSF", "BsmtUnfSF"]

def add_features(df):
    """상식을 담은 새 특성을 만들고 등급과 면적을 변환합니다."""
    df = df.copy()
    for col in QUALITY_COLS:
        df[col] = df[col].map(QUALITY)                 # 등급 → 숫자

    df["TotalSF"]   = df["TotalBsmtSF"] + df["1stFlrSF"] + df["2ndFlrSF"]
    df["TotalBath"] = (df["FullBath"] + 0.5 * df["HalfBath"]
                       + df["BsmtFullBath"] + 0.5 * df["BsmtHalfBath"])
    df["HouseAge"]  = (df["YrSold"] - df["YearBuilt"]).clip(lower=0)      # 음수 방지
    df["RemodAge"]  = (df["YrSold"] - df["YearRemodAdd"]).clip(lower=0)

    for col in LOG_COLS:
        df[col] = np.log1p(df[col])                    # 긴 꼬리 줄이기
    return df

made = add_features(clean(train))
new_cols = ["TotalSF", "TotalBath", "HouseAge", "RemodAge"]
print("로그 가격과의 상관계수")
print(made[new_cols + ["GrLivArea"]].corrwith(np.log1p(train["SalePrice"])).round(3).to_string())
```

실행 결과

```text
로그 가격과의 상관계수
TotalSF      0.801
TotalBath    0.659
HouseAge    -0.577
RemodAge    -0.564
GrLivArea    0.724
```

`TotalSF`는 원래 있던 `GrLivArea`보다 상관계수가 높습니다. 더하기 한 번으로 더 좋은 특성을 얻은 셈입니다. `HouseAge`와 `RemodAge`는 음수인데, 오래될수록 싸다는 뜻이므로 상식과 맞습니다.

### 6-2. 원-핫 인코딩을 작은 예로 이해하기

```python
toy = pd.DataFrame({"동네": ["가", "나", "다", "가"]})
pd.get_dummies(toy, dtype=int)
```

실행 결과

```text
   동네_가  동네_나  동네_다
0     1     0     0
1     0     1     0
2     0     0     1
3     1     0     0
```

동네를 1, 2, 3으로 바꾸면 "다 동네가 가 동네의 3배"라는 엉뚱한 의미가 생깁니다. 원-핫 인코딩은 동네마다 열을 하나씩 만들고 해당하는 곳만 1로 표시해 이런 오해를 막습니다.

### 6-3. 모든 과정을 파이프라인으로 묶기

파이프라인은 여러 처리 단계를 **한 줄로 이은 컨베이어 벨트**입니다. 학습할 때와 예측할 때 똑같은 순서로 처리되고, 교차검증을 할 때마다 `fit`이 학습 부분에만 적용됩니다.

```mermaid
flowchart LR
    A[원본 데이터] --> B[clean<br/>의미에 맞게 채우기]
    B --> C[FrontageByNeighborhood<br/>동네 중앙값]
    C --> D[add_features<br/>새 특성]
    D --> E{열의 종류}
    E -->|숫자| F[중앙값 채우기<br/>크기 맞추기]
    E -->|범주| G[최빈값 채우기<br/>원-핫 인코딩]
    F --> H[모델]
    G --> H
```

```python
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer, make_column_selector
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, RobustScaler

def build(model, use_features=True):
    """전처리와 모델을 하나로 묶은 파이프라인을 만듭니다."""
    # 숫자형: 남은 빈칸은 중앙값으로, 크기는 이상치에 강한 RobustScaler로 맞춥니다
    numeric = make_pipeline(SimpleImputer(strategy="median"), RobustScaler())
    # 범주형: 남은 빈칸은 최빈값으로, 처음 보는 범주는 무시합니다
    category = make_pipeline(SimpleImputer(strategy="most_frequent"),
                             OneHotEncoder(handle_unknown="ignore", sparse_output=False))
    columns = ColumnTransformer([
        ("숫자", numeric,  make_column_selector(dtype_include="number")),
        ("범주", category, make_column_selector(dtype_exclude="number")),
    ])
    steps = [FunctionTransformer(clean), FrontageByNeighborhood()]
    if use_features:
        steps.append(FunctionTransformer(add_features))
    return make_pipeline(*steps, columns, model)
```

**왜 크기를 맞추나요?** 면적은 수천, 욕실 수는 한 자리입니다. 선형 모델은 계수의 크기에 벌점을 주는데, 단위가 제각각이면 벌점이 불공평해집니다. `RobustScaler`는 평균 대신 중앙값을 쓰므로 이상치의 영향을 덜 받습니다.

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

![5겹 교차검증: 모든 조각이 한 번씩 검증에 쓰인다](images/fig05.png)

### 7-2. 출발선 정하기

아무것도 배우지 않은 모델의 점수를 먼저 알아야 합니다. 모든 집을 **평균 가격**으로만 예측해 봅시다. 앞으로 만드는 모델은 최소한 이보다 좋아야 합니다.

다음으로 단순한 선형 모델인 **릿지(Ridge)** 를 써 봅니다. 선형 회귀는 `가격 = 계수1 × 면적 + 계수2 × 품질 + ...` 형태로 예측하는데, 특성이 많으면 계수가 제멋대로 커지기 쉽습니다. 릿지는 이를 막기 위해 벌점을 더합니다.

$$\text{릿지가 줄이려는 값} = \underbrace{\sum(\hat{y}_i - y_i)^2}_{\text{예측 오차}} + \underbrace{\alpha\sum w_j^2}_{\text{계수가 커지면 받는 벌점}}$$

$w_j$는 특성 j의 계수이고, $\alpha$는 벌점의 세기입니다. $\alpha$가 0이면 일반 선형 회귀와 같고, 클수록 계수가 작아집니다.

```python
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge

cv = KFold(n_splits=5, shuffle=True, random_state=SEED)
y_all = np.log1p(train["SalePrice"])
normal = ~is_outlier.values                 # 이상치가 아닌 집의 위치

history = []                                # 단계별 점수를 기록합니다
def record(name, score):
    history.append((name, score))
    print(f"{name:<18} RMSE = {score:.4f}")

pred_mean = cross_val_predict(DummyRegressor(), train, y_all, cv=cv)
record("평균으로만 예측", rmse(y_all[normal], pred_mean[normal]))

pred_ridge = cross_val_predict(build(Ridge(alpha=10), use_features=False), train, y_all, cv=cv)
record("릿지", rmse(y_all[normal], pred_ridge[normal]))
```

실행 결과

```text
평균으로만 예측           RMSE = 0.3909
릿지                 RMSE = 0.1213
```

`cross_val_predict`는 각 집이 **검증 조각에 있을 때의 예측**을 모아 돌려줍니다. 즉 모든 예측이 "그 집을 보지 않고 배운 모델"에서 나옵니다. 이 성질은 8절의 스태킹에서 핵심이 됩니다.

### 7-3. 이상치를 빼면 정말 좋아질까?

여기에 흔한 함정이 있습니다. 이상치를 빼고 교차검증을 하면 **시험 문제에서도 어려운 두 문제가 사라져** 점수가 저절로 좋아 보입니다. 공정하게 비교하려면 **두 경우 모두 똑같은 집들로 채점**해야 합니다.

```python
data = train[normal]                        # 이상치 두 채를 뺀 학습 데이터
y = np.log1p(data["SalePrice"])

unfair_before = rmse(y_all, pred_ridge)     # 이상치까지 포함해 채점한 점수
pred_clean = cross_val_predict(build(Ridge(alpha=10), use_features=False), data, y, cv=cv)

print(f"불공정한 비교: {unfair_before:.4f} → {rmse(y, pred_clean):.4f}  (채점한 집이 다름)")
record("+ 이상치 제거", rmse(y, pred_clean))
print(f"공정한 비교  : {history[1][1]:.4f} → {history[2][1]:.4f}  (같은 집으로 채점)")
```

실행 결과

```text
불공정한 비교: 0.1427 → 0.1118  (채점한 집이 다름)
+ 이상치 제거           RMSE = 0.1118
공정한 비교  : 0.1213 → 0.1118  (같은 집으로 채점)
```

불공정한 비교에서는 효과가 부풀려 보입니다. 공정하게 비교하면 개선 폭은 작아지지만, 그래도 좋아졌습니다. 겨우 두 채가 나머지 천여 채의 예측을 흔들고 있었던 것입니다.

> **토론:** 이상치를 뺀 근거를 다른 사람에게 어떻게 설명하겠습니까? "점수가 좋아져서"만으로 충분할까요?

### 7-4. 특성 공학의 효과

```python
pred_feat = cross_val_predict(build(Ridge(alpha=10)), data, y, cv=cv)
record("+ 특성 공학", rmse(y, pred_feat))
```

실행 결과

```text
+ 특성 공학            RMSE = 0.1094
```

### 7-5. 성격이 다른 모델 다섯 가지

| 모델 | 한 줄 설명 | 비유 |
|---|---|---|
| Ridge | 모든 계수를 골고루 줄인 선형 모델 | 모든 의견을 조금씩 듣는 사람 |
| Lasso | 덜 중요한 계수를 0으로 만드는 선형 모델 | 핵심만 듣는 사람 |
| GradientBoosting | 앞 트리의 실수를 다음 트리가 보완 | 오답 노트를 반복하는 학생 |
| XGBoost | 규제를 더한 빠른 부스팅 | 오답 노트에 규칙을 더한 학생 |
| LightGBM | 오차를 많이 줄이는 잎부터 키우는 부스팅 | 급한 오답부터 고치는 학생 |

앞의 둘은 **직선적인 관계**를, 뒤의 셋은 **"만약 ~이면"으로 나뉘는 관계**를 잘 잡습니다. 이 차이가 앙상블의 재료가 됩니다.

```python
from sklearn.linear_model import Lasso
from sklearn.ensemble import GradientBoostingRegressor
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor

models = {
    "Ridge": Ridge(alpha=10),
    "Lasso": Lasso(alpha=0.0005, max_iter=20000),
    # loss="huber": 큰 오차에 덜 민감해서 이상치에 강합니다
    "GradientBoosting": GradientBoostingRegressor(
        n_estimators=500, learning_rate=0.05, max_depth=3, max_features="sqrt",
        min_samples_leaf=10, loss="huber", random_state=SEED),
    # 나무를 얕게, 조금씩, 여러 번 학습시켜 과적합을 줄입니다
    "XGBoost": XGBRegressor(
        n_estimators=700, learning_rate=0.03, max_depth=3,
        subsample=0.7, colsample_bytree=0.4, random_state=SEED),
    "LightGBM": LGBMRegressor(
        n_estimators=700, learning_rate=0.03, num_leaves=8, subsample=0.7,
        subsample_freq=1, colsample_bytree=0.3, random_state=SEED, verbose=-1),
}

# 모델마다 '그 집을 보지 않고 만든 예측'을 모읍니다 (1분 안팎 걸립니다)
oof = pd.DataFrame({name: cross_val_predict(build(m), data, y, cv=cv)
                    for name, m in models.items()}, index=data.index)

scores = oof.apply(lambda p: rmse(y, p)).sort_values()
print(scores.round(4).to_string())
```

실행 결과

```text
Ridge               0.1094
Lasso               0.1095
GradientBoosting    0.1117
XGBoost             0.1130
LightGBM            0.1138
```

흔히 "부스팅이 항상 최고"라고 생각하지만 여기서는 단순한 선형 모델이 앞섭니다. 데이터가 천여 채로 적고, 로그 변환과 특성 공학으로 관계를 **직선에 가깝게** 만들어 두었기 때문으로 볼 수 있습니다. 다만 차이가 작으므로 데이터를 다르게 나누면 순위가 바뀔 수 있습니다.

### 7-6. Lasso는 무엇을 중요하게 보았나?

Lasso의 벌점은 계수의 제곱이 아니라 절댓값의 합입니다. 이 차이 때문에 덜 중요한 계수가 **정확히 0**이 되어 특성을 골라내는 효과가 있습니다.

```python
lasso = build(models["Lasso"]).fit(data, y)
names = [n.split("__")[1] for n in lasso[-2].get_feature_names_out()]
coef = pd.Series(lasso[-1].coef_, index=names)

print(f"전체 {len(coef)}개 가운데 0이 된 계수: {(coef == 0).sum()}개")
top = coef[coef.abs().sort_values(ascending=False).index[:12]].sort_values()

plt.figure(figsize=(8, 4.4))
plt.barh(top.index, top.values, color=[BLUE if v > 0 else ORANGE for v in top])
plt.axvline(0, color="black", lw=0.8)
plt.xlabel("계수 (파란색: 가격을 올림, 주황색: 가격을 내림)")
plt.title("Lasso 계수의 절댓값이 큰 특성 12개")
plt.tight_layout(); plt.show()
```

실행 결과

```text
전체 275개 가운데 0이 된 계수: 156개
```

![Lasso 계수의 절댓값이 큰 특성 12개](images/fig06.png)

> **해석할 때 주의:** 계수는 "다른 특성이 모두 같을 때"의 효과입니다. 또 해당하는 집이 몇 채뿐인 범주는 계수가 크더라도 믿기 어렵습니다.

## 8. 앙상블: 여러 모델의 의견 모으기

### 8-1. 왜 섞으면 좋아질까?

실제 값이 100인데 모델 A는 110, 모델 B는 94라고 예측했다고 합시다.

| | 예측 | 오차 |
|---|:---:|:---:|
| 모델 A | 110 | +10 |
| 모델 B | 94 | -6 |
| **평균** | **102** | **+2** |

서로 **반대 방향으로 틀렸기 때문에** 실수가 지워졌습니다. 두 모델이 똑같이 틀린다면 평균을 내도 소용이 없습니다. 그래서 좋은 앙상블의 조건은 "각자 잘하면서 서로 다르게 틀리는 것"입니다. 우리 모델들의 오차가 얼마나 비슷한지 확인해 봅시다.

```python
errors = oof.sub(y, axis=0)                 # 모델별 오차
c = errors.corr()

plt.figure(figsize=(6, 4.8))
plt.imshow(c, cmap="Blues", vmin=0.5, vmax=1)
plt.xticks(range(5), c.columns, rotation=30, ha="right"); plt.yticks(range(5), c.index)
for i in range(5):
    for j in range(5):
        plt.text(j, i, f"{c.iloc[i, j]:.2f}", ha="center", va="center",
                 color="white" if c.iloc[i, j] > 0.8 else "black")
plt.colorbar(label="오차의 상관계수"); plt.title("모델끼리 얼마나 비슷하게 틀리나?")
plt.tight_layout(); plt.show()
```

![모델끼리 얼마나 비슷하게 틀리나?](images/fig07.png)

같은 계열끼리는 오차가 매우 비슷하고, 선형 모델과 부스팅 모델 사이는 상관이 더 낮습니다. **계열이 다른 모델을 섞을 때** 얻을 것이 더 많다는 뜻입니다.

### 8-2. 방법 1: 단순 평균

```python
record("평균 앙상블", rmse(y, oof.mean(axis=1)))
print(f"가장 좋은 단일 모델({scores.index[0]}): {scores.iloc[0]:.4f}")
```

실행 결과

```text
평균 앙상블             RMSE = 0.1067
가장 좋은 단일 모델(Ridge): 0.1094
```

특별한 기술 없이 평균만 냈는데도 가장 좋은 단일 모델보다 좋아졌습니다.

### 8-3. 방법 2: 스태킹

평균은 모든 모델을 똑같이 믿습니다. **스태킹**은 "누구를 얼마나 믿을지"도 모델이 배우게 합니다. 이 심판 역할을 하는 모델을 **메타 모델**이라고 합니다.

여기서 가장 중요한 규칙이 있습니다. 심판에게는 반드시 **각 모델이 보지 않은 집에 대한 예측**을 보여 주어야 합니다. 이미 답을 외운 집의 예측을 보여 주면, 심판은 가장 잘 외운 모델을 실력 있는 모델로 착각합니다. 이렇게 만든 예측을 **OOF(Out-Of-Fold) 예측**이라고 하며, 7-5절에서 만든 `oof`가 바로 그것입니다.

```mermaid
flowchart LR
    X[학습 데이터] --> R[Ridge]
    X --> L[Lasso]
    X --> G[GradientBoosting]
    X --> B[XGBoost]
    X --> M[LightGBM]
    R --> O[(OOF 예측 5열)]
    L --> O
    G --> O
    B --> O
    M --> O
    O --> META[메타 모델<br/>누구를 얼마나 믿을까?]
    META --> P[최종 예측]
```

```python
from sklearn.linear_model import RidgeCV

# 메타 모델의 입력은 집의 특성이 아니라 '다섯 모델의 예측값'입니다
meta = RidgeCV(alphas=np.logspace(-3, 3, 20))
pred_stack = cross_val_predict(meta, oof, y, cv=cv)     # 심판도 교차검증으로 채점합니다
record("스태킹", rmse(y, pred_stack))

weights = pd.Series(meta.fit(oof, y).coef_, index=oof.columns)
print("\n메타 모델이 정한 가중치")
print(weights.round(3).to_string())
```

실행 결과

```text
스태킹                RMSE = 0.1065

메타 모델이 정한 가중치
Ridge               0.273
Lasso               0.240
GradientBoosting    0.327
XGBoost             0.100
LightGBM            0.075
```

**결과를 정직하게 읽어 봅시다.** 스태킹과 단순 평균의 차이는 아주 작습니다. 더 복잡한 방법이 항상 크게 이기는 것은 아닙니다. 실무라면 관리하기 쉬운 평균을 고르는 것도 합리적인 판단입니다.

### 8-4. 지금까지의 여정

```python
hist = pd.DataFrame(history, columns=["단계", "RMSE"]).iloc[1:]    # 출발선(평균 예측)은 따로 표시

plt.figure(figsize=(9, 4))
plt.plot(hist["단계"], hist["RMSE"], marker="o", color=BLUE, lw=2)
for i, v in enumerate(hist["RMSE"]):
    plt.annotate(f"{v:.4f}", (i, v), textcoords="offset points", xytext=(6, 9), ha="left")
plt.xlim(-0.2, len(hist) - 0.5)
plt.ylim(hist["RMSE"].min() - 0.002, hist["RMSE"].max() + 0.003)
plt.ylabel("교차검증 RMSE (낮을수록 좋음)")
plt.title(f"단계별 점수 변화 (평균으로만 예측했을 때: {history[0][1]:.4f})")
plt.grid(axis="y", alpha=0.3); plt.tight_layout(); plt.show()
```

![단계별 점수 변화](images/fig08.png)

> 차이가 잘 보이도록 세로축을 0이 아닌 값에서 시작했습니다. 그래프를 읽을 때 축의 시작점을 확인하는 습관을 들이세요.

## 9. 최종 평가와 제출

### 9-1. 떼어 두었던 시험지 열기

이제 처음으로 `holdout`을 사용합니다. scikit-learn의 `StackingRegressor`는 8-3절에서 손으로 한 과정(OOF 예측 만들기 → 메타 모델 학습 → 전체 데이터로 재학습)을 자동으로 해 줍니다.

```python
from sklearn.ensemble import StackingRegressor

def make_stack():
    return StackingRegressor(
        estimators=[(name, build(m)) for name, m in models.items()],
        final_estimator=RidgeCV(alphas=np.logspace(-3, 3, 20)), cv=cv)

y_hold = np.log1p(holdout["SalePrice"])
result = {}
preds = {}
for name, m in models.items():
    preds[name] = build(m).fit(data, y).predict(holdout)
    result[name] = rmse(y_hold, preds[name])
result["평균 앙상블"] = rmse(y_hold, pd.DataFrame(preds).mean(axis=1))
pred_final = make_stack().fit(data, y).predict(holdout)
result["스태킹"] = rmse(y_hold, pred_final)

print(pd.Series(result).sort_values().round(4).to_string())
```

실행 결과

```text
Lasso               0.1220
스태킹                 0.1223
평균 앙상블              0.1227
XGBoost             0.1233
Ridge               0.1246
LightGBM            0.1310
GradientBoosting    0.1319
```

**무엇을 배울 수 있나요?**

- 시험지 점수가 교차검증 점수보다 나쁩니다. 학습 데이터에서는 이상치를 뺐지만 시험지에는 까다로운 집이 그대로 있고, 시험지가 292채뿐이라 몇 채만 크게 틀려도 점수가 흔들립니다.
- 앙상블이 단일 모델을 압도하지는 않습니다. 하지만 어떤 단일 모델이 새 데이터에서 잘할지는 미리 알 수 없습니다. 앙상블은 **나쁜 모델을 고를 위험을 줄여 주는** 안전한 선택입니다.
- 이 결과를 보고 모델을 다시 고치면 시험지는 더 이상 시험지가 아닙니다.

### 9-2. 어떤 집을 크게 틀렸을까?

```python
fig, ax = plt.subplots(figsize=(6, 5.2))
real, guess = holdout["SalePrice"] / 1000, np.expm1(pred_final) / 1000
ax.scatter(real, guess, s=16, alpha=0.6, color=BLUE)
lim = [0, max(real.max(), guess.max()) * 1.05]
ax.plot(lim, lim, color=ORANGE, lw=1.5, label="완벽한 예측")
ax.set_xlabel("실제 가격 (천 달러)"); ax.set_ylabel("예측 가격 (천 달러)")
ax.set_title("실제 가격과 예측 가격"); ax.legend()
plt.tight_layout(); plt.show()

check = holdout[["Id", "GrLivArea", "OverallQual", "YearBuilt", "SaleCondition", "SalePrice"]].copy()
check["예측"] = np.expm1(pred_final).round(-2).astype(int)
check["오차(%)"] = ((check["예측"] / check["SalePrice"] - 1) * 100).round(1)
worst = check.loc[check["오차(%)"].abs().sort_values(ascending=False).index[:5]]
print(worst.to_string(index=False))
```

![실제 가격과 예측 가격](images/fig09.png)

실행 결과

```text
  Id  GrLivArea  OverallQual  YearBuilt SaleCondition  SalePrice     예측  오차(%)
  31       1317            4       1920        Normal      40000  92600  131.5
 589       1473            5       1968       Partial     143000 241900   69.2
 917        480            2       1949       Abnorml      35311  59200   67.7
 813       1044            5       1952        Alloca      55993  93000   66.1
1433        968            4       1927        Normal      64500 103000   59.7
```

다섯 채 모두 실제보다 **비싸게** 예측했습니다. 크게 틀린 집을 직접 들여다보는 것이 점수 하나보다 더 많은 것을 알려 줍니다. `SaleCondition`이 `Abnorml`(압류 등 비정상 거래)이나 `Family`(가족 간 거래)이면 시세와 다르게 팔렸을 수 있습니다.

### 9-3. 제출 파일 만들기

마지막에는 시험지까지 합친 전체 데이터로 다시 학습합니다. 로그로 예측했으므로 `expm1`로 **반드시 원래 가격으로 되돌려야** 합니다. 가장 흔한 실수입니다.

```python
full = raw[~((raw["GrLivArea"] > 4000) & (raw["SalePrice"] < 300000))]     # 이상치 제외
final_model = make_stack().fit(full, np.log1p(full["SalePrice"]))

submission = pd.DataFrame({
    "Id": test["Id"],
    "SalePrice": np.expm1(final_model.predict(test)),    # 로그 → 원래 가격
})
assert submission.shape == (1459, 2) and submission["SalePrice"].gt(0).all()   # 제출 전 점검
submission.to_csv("submission.csv", index=False)
submission.head()
```

실행 결과

```text
     Id      SalePrice
0  1461  122014.568961
1  1462  156343.121769
2  1463  182289.669797
3  1464  196203.848477
4  1465  192666.192460
```

Colab 왼쪽 파일 창에서 `submission.csv`를 내려받아 Kaggle 대회 페이지에 제출하면 실제 점수를 확인할 수 있습니다.

## 10. 데이터 누수: 0.00000점의 비밀

이 대회의 리더보드 맨 위에는 오차가 정확히 **0점**인 제출이 많습니다. 천재적인 모델이 아닙니다. 이 데이터는 공개된 논문 자료여서 원본에서 정답을 찾아 그대로 낸 것입니다.

정답이 특성에 섞여 들어가면 어떤 일이 생기는지 실험해 봅시다. 실수로 **중개 수수료(판매 가격의 3%)** 를 특성에 넣었다고 가정합니다.

```python
leaky = data.copy()
leaky["Commission"] = np.log1p(leaky["SalePrice"] * 0.03)    # 집이 팔린 뒤에야 알 수 있는 값!

pred_leak = cross_val_predict(build(Ridge(alpha=10)), leaky, y, cv=cv)
print(f"정상 특성만 사용 : {history[3][1]:.4f}")
print(f"수수료를 넣었을 때: {rmse(y, pred_leak):.4f}")
```

실행 결과

```text
정상 특성만 사용 : 0.1094
수수료를 넣었을 때: 0.0241
```

점수가 놀랍게 좋아졌지만 이 모델은 쓸모가 없습니다. 수수료는 **집이 팔린 뒤에야 알 수 있는 값**이라, 정작 가격을 예측해야 할 때는 존재하지 않습니다. 교차검증도 이 문제를 잡아내지 못했다는 점에 주목하세요.

**누수를 의심해야 하는 신호**

- 점수가 상식보다 지나치게 좋다.
- 특성 하나가 혼자서 압도적으로 중요하다.
- 예측하는 시점에 그 값을 알 수 있는지 설명하기 어렵다.
- 전체 데이터로 평균이나 중앙값을 구한 뒤에 데이터를 나누었다.

> **토론:** 0점 제출은 "좋은 모델"일까요? 점수 말고 무엇을 확인해야 좋은 모델인지 판단할 수 있을까요?

## 11. 연습문제

난이도: ★ 모두 / ★★ 비전공자 도전 / ★★★ 전공자

위의 코드를 모두 실행한 상태에서 풀어 보세요.

### 문제 1 (★) 점수 해석하기

실제 가격이 2억, 5억인 집을 각각 2억 2천만, 4억 5천만으로 예측했습니다. 로그 RMSE를 계산하고 "대략 몇 % 빗나갔는지" 말해 보세요.

<details>
<summary>정답 보기</summary>

```python
real = np.array([2.0, 5.0])      # 실제 가격 (억)
guess = np.array([2.2, 4.5])     # 예측 가격 (억)
score = rmse(np.log(real), np.log(guess))
print(round(score, 4), "→ 약", round((np.exp(score) - 1) * 100, 1), "%")
```

약 0.10이므로 대략 10% 정도 빗나갔습니다.

</details>

### 문제 2 (★★) 나만의 특성 만들기

`OverallQual`(품질)과 `TotalSF`(전체 면적)를 곱한 `QualSF` 특성을 추가하고, Ridge의 교차검증 점수가 좋아지는지 확인하세요.

<details>
<summary>정답 보기</summary>

```python
def add_qualsf(df):
    df = add_features(df)
    # TotalSF에는 이미 로그가 씌워져 있으므로 expm1로 되돌린 뒤 곱합니다
    df["QualSF"] = np.log1p(df["OverallQual"] * np.expm1(df["TotalSF"]))
    return df

pipe = build(Ridge(alpha=10))
pipe.steps[2] = ("features", FunctionTransformer(add_qualsf))   # 특성 단계만 교체
print("기존  :", round(rmse(y, pred_feat), 4))
print("추가 후:", round(rmse(y, cross_val_predict(pipe, data, y, cv=cv)), 4))
```

점수가 0.1094에서 0.1095로 거의 변하지 않습니다. 로그를 씌우면 곱셈이 덧셈으로 바뀌므로, `QualSF`는 이미 있는 품질과 면적 정보를 다시 합친 것에 가깝기 때문입니다. **그럴듯한 특성이 항상 도움이 되는 것은 아니며, 반드시 점수로 확인해야 한다**는 점이 이 문제의 핵심입니다.

</details>

### 문제 3 (★★) 벌점의 세기 바꾸기

Ridge의 `alpha`를 0.1, 1, 10, 100, 1000으로 바꾸며 점수를 비교하세요. 너무 작거나 너무 크면 어떤 일이 생기나요?

<details>
<summary>정답 보기</summary>

```python
for alpha in [0.1, 1, 10, 100, 1000]:
    p = cross_val_predict(build(Ridge(alpha=alpha)), data, y, cv=cv)
    print(f"alpha={alpha:<6} RMSE={rmse(y, p):.4f}")
```

너무 작으면 계수를 거의 규제하지 않아 과적합되고, 너무 크면 계수가 지나치게 작아져 중요한 특성까지 무시합니다. 중간의 적당한 값이 가장 좋습니다.

</details>

### 문제 4 (★★★) 잘못된 스태킹의 함정

OOF 예측 대신 **학습에 쓴 데이터를 그대로 예측한 값**을 메타 모델에 넣어 보세요. 메타 모델의 가중치와 최종 시험지 점수를 올바른 스태킹과 비교하고 이유를 설명하세요.

<details>
<summary>정답 보기</summary>

```python
# 잘못된 방법: 이미 답을 본 집을 다시 예측한 값으로 심판을 학습시킵니다
fitted = {name: build(m).fit(data, y) for name, m in models.items()}
seen = pd.DataFrame({name: p.predict(data) for name, p in fitted.items()})
bad_meta = RidgeCV(alphas=np.logspace(-3, 3, 20)).fit(seen, y.values)

hold_preds = pd.DataFrame({name: p.predict(holdout) for name, p in fitted.items()})
print("잘못된 가중치:", pd.Series(bad_meta.coef_, index=list(models)).round(2).to_dict())
print("올바른 가중치:", weights.round(2).to_dict())
print("시험지 점수 - 잘못된 스태킹:", round(rmse(y_hold, bad_meta.predict(hold_preds)), 4))
print("시험지 점수 - 올바른 스태킹:", round(rmse(y_hold, meta.predict(hold_preds)), 4))
```

잘못된 스태킹은 XGBoost(0.98)와 LightGBM(0.64)에 큰 가중치를 주고 Lasso에는 음수(-0.57)를 줍니다. 부스팅 모델이 **학습 데이터를 더 잘 외우기** 때문에 심판이 실력으로 착각한 것입니다. 그 결과 시험지 점수가 0.1223에서 0.1336으로 나빠졌습니다.

</details>

## 12. 정리

### 핵심 요약

| 질문 | 답 |
|---|---|
| 왜 로그를 쓰나요? | 차이가 아니라 비율로 오차를 재기 위해서 |
| 빈칸은 어떻게 채우나요? | "원래 없음"인지 "모름"인지 먼저 구분한 뒤에 |
| 이상치는 지워도 되나요? | 근거가 있고, 같은 데이터로 채점해 효과를 확인했을 때 |
| 왜 파이프라인을 쓰나요? | 순서를 지키고 데이터 누수를 막기 위해서 |
| 앙상블은 왜 좋아지나요? | 서로 다르게 틀린 실수가 지워지기 때문에 |
| 점수가 너무 좋으면? | 데이터 누수를 의심한다 |

### 원본 노트북과 다른 점

| | 원본 (Serigne) | 이 교안 |
|---|---|---|
| 전처리 시점 | train과 test를 합쳐서 처리 | 파이프라인으로 학습 데이터에서만 `fit` |
| 최종 검증 | 교차검증과 리더보드 | 떼어 둔 시험지 20% 추가 |
| 스태킹 구현 | 클래스를 직접 작성 | OOF로 원리를 익힌 뒤 `StackingRegressor` 사용 |
| 추가 내용 | - | 이상치의 공정한 비교, 데이터 누수 실험 |

### 참고 자료

- [Kaggle: House Prices - Advanced Regression Techniques](https://www.kaggle.com/c/house-prices-advanced-regression-techniques)
- [Serigne, Stacked Regressions : Top 4% on LeaderBoard](https://www.kaggle.com/serigne/stacked-regressions-top-4-on-leaderboard)
- 데이터 출처: Dean De Cock (2011), "Ames, Iowa: Alternative to the Boston Housing Data as an End of Semester Regression Project", *Journal of Statistics Education*, 19(3)
- [scikit-learn 사용자 안내서: Stacked generalization](https://scikit-learn.org/stable/modules/ensemble.html#stacked-generalization)
