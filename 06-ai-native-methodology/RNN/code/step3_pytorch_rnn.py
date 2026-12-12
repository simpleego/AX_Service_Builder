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
