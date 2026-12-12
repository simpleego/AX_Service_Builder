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
