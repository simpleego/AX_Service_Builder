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
