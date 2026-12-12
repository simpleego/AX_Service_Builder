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
