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
