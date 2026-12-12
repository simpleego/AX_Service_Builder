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
