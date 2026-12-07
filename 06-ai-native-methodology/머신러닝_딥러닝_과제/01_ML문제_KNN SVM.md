# 1차시: KNN · SVM

권장 실습 시간: 4시간

## 실습 환경

Python 3 / Google Colab 또는 로컬 환경에서 실행합니다.

```bash
pip install numpy pandas matplotlib scikit-learn
```

각 미션의 기본 코드를 실행한 후 TODO 부분을 직접 구현합니다. 미션별로 독립된 노트북 또는 실행 환경을 권장합니다.

# 1. K-최근접 이웃 (KNN)

가장 가까운 K개 이웃의 정보를 이용해 분류한다.

---

## 1-1. 붓꽃 품종 예측

**난이도: 하**

### 문제

붓꽃의 네 가지 특성으로 품종을 예측하시오.

### 수행 조건

- Iris 데이터셋 사용
- 8:2 분할
- K=3
- 정확도 및 신규 데이터 예측

### 기본 코드 및 데이터셋

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score
iris = load_iris()
X, y = iris.data, iris.target
print(X.shape, iris.target_names)
# TODO: 데이터 분리, 학습, 평가, 신규 예측
```

### 핵심 학습 포인트

KNN 모델의 학습, 예측 및 정확도 평가.

---

## 1-2. 최적 K 탐색

**난이도: 중**

### 문제

K=1~20에서 교차검증 정확도가 가장 높은 K를 찾으시오.

### 수행 조건

- Iris 사용
- 5-Fold 교차검증
- 정확도 그래프
- 최적 K 출력

### 기본 코드 및 데이터셋

```python
import matplotlib.pyplot as plt
from sklearn.datasets import load_iris
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import cross_val_score
X, y = load_iris(return_X_y=True)
k_values = range(1, 21)
scores = []
# TODO: K 반복, 교차검증, 최적값 및 그래프
```

### 핵심 학습 포인트

K값에 따른 교차검증 성능 변화 분석.

---

## 1-3. 표준화와 KNN 최적화

**난이도: 상**

### 문제

와인 성분 데이터의 스케일 차이를 고려해 분류 모델을 최적화하시오.

### 수행 조건

- Wine 데이터 사용
- 표준화 전후 비교
- Pipeline과 GridSearchCV
- K, 거리, 가중치 탐색

### 기본 코드 및 데이터셋

```python
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
X, y = load_wine(return_X_y=True)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
# TODO: 기본 모델, 표준화 모델, 탐색, 평가
```

### 핵심 학습 포인트

특성 스케일과 거리 기반 모델의 관계 분석.

# 2. 서포트 벡터 머신 (SVM)

클래스 사이의 마진을 최대화하는 결정 경계를 학습한다.

---

## 2-1. 유방암 데이터 분류

**난이도: 하**

### 문제

종양의 특성으로 양성/악성을 분류하시오. 교육용이며 의료 진단용은 아니다.

### 수행 조건

- Breast Cancer 사용
- StandardScaler
- linear 커널
- 정확도와 혼동행렬

### 기본 코드 및 데이터셋

```python
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, confusion_matrix
X, y = load_breast_cancer(return_X_y=True)
# TODO: 분리, 표준화, 학습, 평가
```

### 핵심 학습 포인트

표준화와 혼동행렬 활용.

---

## 2-2. 커널별 성능 비교

**난이도: 중**

### 문제

반달 형태의 비선형 데이터에서 네 가지 커널을 비교하시오.

### 수행 조건

- make_moons 사용
- linear, poly, rbf, sigmoid 비교
- 정확도 막대그래프

### 기본 코드 및 데이터셋

```python
import matplotlib.pyplot as plt
from sklearn.datasets import make_moons
from sklearn.model_selection import train_test_split
from sklearn.svm import SVC
X, y = make_moons(n_samples=500, noise=0.15, random_state=42)
plt.scatter(X[:, 0], X[:, 1], c=y, cmap='coolwarm'); plt.show()
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
kernels = ['linear', 'poly', 'rbf', 'sigmoid']
# TODO: 커널별 학습 및 평가, 그래프
```

### 핵심 학습 포인트

커널별 분류 성능 비교.

---

## 2-3. SVM 하이퍼파라미터 최적화

**난이도: 상**

### 문제

노이즈가 포함된 동심원 데이터에서 C와 gamma를 최적화하시오.

### 수행 조건

- make_circles
- Pipeline
- GridSearchCV 5-Fold
- 최종 테스트 평가

### 기본 코드 및 데이터셋

```python
from sklearn.datasets import make_circles
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
X, y = make_circles(n_samples=1000, noise=0.12, factor=0.4, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
# TODO: Pipeline, 탐색 범위, 학습 및 평가
```

### 핵심 학습 포인트

C와 gamma의 영향 분석.
