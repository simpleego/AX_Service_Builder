# Colab 호환 수정본 (machine-learning 노트북)

> 원본: [wikibook/machine-learning](https://github.com/wikibook/machine-learning) `jupyter_notebook` 폴더 (Python 3.6, TensorFlow 1.x, Keras 2.1, pandas 0.22 기준)
> 수정일: 2026-12-03

## 목차

- [요약](#요약)
- [Colab에서 실행하는 방법](#colab에서-실행하는-방법)
- [오류 유형별 수정 방법](#오류-유형별-수정-방법)
- [노트북별 수정 내역](#노트북별-수정-내역)
- [남아 있는 경고](#남아-있는-경고)
- [검증 방법](#검증-방법)

## 요약

- 전체 25개 노트북 중 **21개를 수정**했고, 4개는 수정 없이 그대로 동작합니다.
- 수정본 25개 모두 Colab과 같은 구성의 두 환경에서 **처음부터 끝까지 오류 없이 실행**되는 것을 확인했습니다.
- 수업 내용이 바뀌지 않도록 최소한으로 고쳤습니다. TensorFlow 1.x 코드(placeholder, Session)는 TF2 문법으로 다시 쓰지 않고 `tf.compat.v1`로 실행합니다.
- 각 노트북 맨 위에 수정 요약 셀을 넣었고, 고친 줄에는 `# [Colab 수정]` 주석을 달았습니다.

## Colab에서 실행하는 방법

1. 노트북을 Colab에서 엽니다. (GitHub에 올렸다면 `https://colab.research.google.com/github/<계정>/<저장소>/blob/<브랜치>/<경로>.ipynb` 형식으로 바로 열 수 있습니다.)
2. **6.2, 6.3 노트북은 첫 번째 코드 셀을 반드시 먼저 실행**하세요. 레거시 Keras(`tf_keras`)를 쓰도록 설정하는 셀이며, TensorFlow를 import한 뒤에 실행하면 효과가 없습니다. 이미 TensorFlow를 import했다면 `런타임 > 세션 다시 시작` 후 처음부터 실행하세요.
3. 4.2 kNN, 4.3 SVM 노트북은 `../data` 폴더가 없으면 GitHub 원본에서 데이터를 자동으로 읽습니다. 따로 업로드할 필요가 없습니다.

## 오류 유형별 수정 방법

| 오류 원인 | 증상 | 수정 방법 | 해당 노트북 |
| --- | --- | --- | --- |
| TensorFlow 1.x API 제거 | `module 'tensorflow' has no attribute 'placeholder'` / `'Session'` | `import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()` | 5.x, 6.x (10개) |
| Keras 3에서 `tf.layers`, `tf.nn.rnn_cell` 제거 | `` `dense` is not available with Keras 3 `` | 첫 셀에서 `TF_USE_LEGACY_KERAS=1` 설정 (Colab 기본 설치된 `tf_keras` 사용) | 6.2 (3개), 6.3 |
| `tf.contrib`, `tf.to_float`, `tensorflow.examples` 제거 | `AttributeError` / `ModuleNotFoundError` | `tf.nn.rnn_cell.*`, `tf.cast(...)`로 변경, 미사용 import 삭제 | 5.퍼셉트론 (2개), 6.2 RNN, 6.3 |
| 구버전 pandas pickle | `No module named 'pandas.core.indexes.numeric'` | `pickle.load()` → `pd.read_pickle()` | 4.2 kNN, 4.3 SVM |
| seaborn 0.12+ 위치 인자 금지 | `lmplot() takes 0 positional arguments` | `sns.lmplot(x=..., y=..., ...)` | 4.4, 4.7, 4.10 |
| Keras 3 API 변경 | `SGD(lr=...)` 오류, `model.predict(list)` 오류 | `learning_rate=...`, `np.array(...)` 전달 | 4.8, 4.9 단일입력 |
| scikit-learn 1.x 변경 | `get_feature_names_out` NameError, `inverse_transform` 1차원 입력 오류 | `cv.get_feature_names_out()`, `.reshape(1,-1)` | 4.5 (2개) |
| pandas 2.x 변경 | set을 DataFrame으로 변환 불가, `np.where` tuple 인덱싱 오류 | dict/list로 변경, 인덱스 배열 사용 | 4.4, 4.6 랜덤포레스트, 6.4 |
| matplotlib 3.6+ 변경 | `Axes3D(fig)`가 빈 그림이 됨 | `fig.add_subplot(projection='3d')` | 6.3 |

## 노트북별 수정 내역

| 노트북 | 수정 내용 | Colab 2025 구성 | 최신 버전 |
| --- | --- | --- | --- |
| `4.10_주성분분석.ipynb` | seaborn `lmplot`의 x, y 위치 인자를 키워드 인자로 변경<br>DataFrame을 열에 대입하던 코드를 1차원 값 대입으로 변경<br>`np.linalg.eig` 결과를 실수부로 변환 (복소수 경고 및 그래프 오류 방지) | 통과 | 통과 |
| `4.2_knn_농구선수_포지션_예측_실습.ipynb` | 구버전 pandas pickle을 `pd.read_pickle()`로 읽도록 변경 (`pickle.load()`는 `No module named 'pandas.core.indexes.numeric'` 오류)<br>로컬 `../data` 폴더가 없으면 GitHub 원본 URL에서 데이터를 읽도록 변경 | 통과 | 통과 |
| `4.2_농구선수_데이터분석.ipynb` | 폐지 예정인 `drop(..., inplace=True)`를 결과 재대입 방식으로 변경 (현재 Colab에서는 경고 없이 동작하지만 이후 pandas에서 제거 예정) | 통과 | 통과 |
| `4.3_svm_농구선수_포지션_예측_실습.ipynb` | 구버전 pandas pickle을 `pd.read_pickle()`로 읽도록 변경<br>로컬 `../data` 폴더가 없으면 GitHub 원본 URL에서 데이터를 읽도록 변경 | 통과 | 통과 |
| `4.4_의사결정트리_서울지역분류_실습.ipynb` | 커널 정보를 Python 2 → Python 3으로 변경<br>seaborn `lmplot`의 x, y 위치 인자를 키워드 인자로 변경<br>`np.where` 결과(tuple)로 `.loc` 인덱싱하던 코드를 인덱스 배열로 변경<br>`LabelEncoder`에 1차원 배열을 전달하도록 변경, `plt.scatter`의 불필요한 `cmap` 인자 제거<br>폐지 예정인 `drop(..., inplace=True)`를 결과 재대입 방식으로 변경 | 통과 | 통과 |
| `4.5_가우시안_나이브베이즈_아이리스_분류_실습.ipynb` | 수정 없음 (그대로 동작) | 통과 | 통과 |
| `4.5_다항분포_나이브베이즈_영화리뷰_감정분류_실습.ipynb` | `get_feature_names_out()`을 `cv.get_feature_names_out()`로 수정 (NameError) | 통과 | 통과 |
| `4.5_베르누이_나이브베이즈_스팸필터_실습.ipynb` | `inverse_transform`에 2차원 배열을 전달하도록 변경 (1차원 입력은 오류) | 통과 | 통과 |
| `4.6_랜덤포레스트_손글씨분류.ipynb` | `cv_list`를 set이 아닌 dict로 작성 (`pd.DataFrame.from_dict` 오류) | 통과 | 통과 |
| `4.6_보팅_앙상블_손글씨분류.ipynb` | 수정 없음 (그대로 동작) | 통과 | 통과 |
| `4.7_k평균_군집화_실습.ipynb` | seaborn `lmplot`의 x, y 위치 인자를 키워드 인자로 변경<br>object 타입 DataFrame을 숫자형으로 변환, `KMeans(n_init=10)` 명시 | 통과 | 통과 |
| `4.8_선형회귀_실습.ipynb` | `optimizers.SGD(lr=...)`를 `learning_rate=...`로 변경 (Keras 3) | 통과 | 통과 |
| `4.9_다중입력_로지스틱회귀_실습.ipynb` | 수정 없음 (그대로 동작) | 통과 | 통과 |
| `4.9_단일입력_로지스틱회귀_실습.ipynb` | `model.predict()`에 리스트 대신 numpy 배열 전달 (Keras 3) | 통과 | 통과 |
| `4.9_소프트맥스_실습.ipynb` | 수정 없음 (그대로 동작) | 통과 | 통과 |
| `5.다층퍼셉트론_MNIST_손글씨_예측모델.ipynb` | `import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행<br>모델 저장 폴더(`model/`)를 미리 생성 | 통과 | 통과 |
| `5.다층퍼셉트론_XOR_실습.ipynb` | `import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행 | 통과 | 통과 |
| `5.퍼셉트론_AND_연산.ipynb` | `import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행<br>`tf.to_float()`를 `tf.cast(..., tf.float32)`로 변경 | 통과 | 통과 |
| `5.퍼셉트론_XOR_연산.ipynb` | `import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행<br>`tf.to_float()`를 `tf.cast(..., tf.float32)`로 변경 | 통과 | 통과 |
| `6.1_CNN_MNIST_손글씨_예측모델.ipynb` | `import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행 | 통과 | 통과 |
| `6.2_LSTM_지문을_읽고_주제_분류하기.ipynb` | 맨 앞에 레거시 Keras(`tf_keras`) 설정 셀 추가 (`tf.layers.dense`, `LSTMCell`이 Keras 3에서 제거됨)<br>`import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행 | 통과 | 통과 |
| `6.2_LSTM_텐서플로우.ipynb` | 맨 앞에 레거시 Keras(`tf_keras`) 설정 셀 추가 (`LSTMCell`이 Keras 3에서 제거됨)<br>`import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행 | 통과 | 통과 |
| `6.2_RNN_기초_텐서플로우_실습.ipynb` | 맨 앞에 레거시 Keras(`tf_keras`) 설정 셀 추가 (`BasicRNNCell`이 Keras 3에서 제거됨)<br>`import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행<br>`tf.contrib.rnn.BasicRNNCell`을 `tf.nn.rnn_cell.BasicRNNCell`로 변경 | 통과 | 통과 |
| `6.3_오토인코더.ipynb` | 맨 앞에 레거시 Keras(`tf_keras`) 설정 셀 추가 (`tf.layers.dense`가 Keras 3에서 제거됨)<br>`import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행<br>제거된 `tensorflow.examples.tutorials.mnist` import 삭제<br>3D 그래프를 `fig.add_subplot(projection='3d')`로 생성 | 통과 | 통과 |
| `6.4_word2vec_텐서플로우.ipynb` | `import tensorflow.compat.v1 as tf` + `tf.disable_v2_behavior()`로 TF1 코드 실행<br>set을 DataFrame 열에 대입하던 코드를 `word2int` 순서의 리스트로 변경 (`'set' type is unordered` 오류) | 통과 | 통과 |
## 남아 있는 경고

아래 경고는 실행을 막지 않아서 원본 코드를 그대로 두었습니다.

- **Keras `input_dim` 경고** (4.8, 4.9): `Dense(input_dim=...)` 대신 `keras.Input(shape=...)`을 쓰라는 안내입니다. 동작에는 문제가 없습니다.
- **`tf.layers.dense` 등 deprecated 경고** (6.2, 6.3): 레거시 Keras로 동작하므로 경고가 출력됩니다. 장기적으로는 TF2/Keras 방식으로 다시 작성하는 것을 권장합니다.
- **scikit-learn feature names 경고** (4.3, 4.4): DataFrame으로 학습한 모델에 numpy 배열로 예측할 때 나오는 안내입니다.
- **`SVC(probability=True)` 폐지 예정** (4.6 보팅): scikit-learn 1.9부터 경고가 나오고 1.11에서 제거될 예정입니다. 현재 Colab 버전에서는 경고 없이 동작합니다.

## 검증 방법

수정본 25개를 `nbclient`로 처음부터 끝까지 실행해 확인했습니다.

| 환경 | Python | TensorFlow / Keras | pandas | scikit-learn | numpy | 결과 |
| --- | --- | --- | --- | --- | --- | --- |
| Colab 2025 구성 | 3.12 | 2.19 / 3.8 (+ tf_keras 2.19) | 2.2.2 | 1.6.1 | 2.0.2 | 25개 통과 |
| 최신 버전 | 3.12 | 2.22 / 3.15 (+ tf_keras 2.22) | 3.1.2 | 1.9.1 | 2.5.5 | 25개 통과 |

- 검증 환경에서는 MNIST 다운로드 서버에 접속할 수 없어 같은 형태(28×28, 10개 클래스)의 대체 데이터로 실행했습니다. 코드가 오류 없이 도는 것까지 확인한 것이며, MNIST 노트북의 정확도 수치는 Colab에서 실제 데이터로 실행해 확인하세요.
- 수정본에는 원본 노트북의 출력 결과가 그대로 남아 있습니다. Colab에서 다시 실행하면 새 결과로 바뀝니다.
