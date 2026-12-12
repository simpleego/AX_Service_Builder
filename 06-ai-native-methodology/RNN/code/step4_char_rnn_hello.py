# ============================================================
# Step 4. 다음 글자 맞히기 — "hell" 을 보고 "ello" 를 예측 (다대다, many-to-many)
# ============================================================
import torch
import torch.nn as nn
import matplotlib.pyplot as plt

torch.manual_seed(0)

# ---------- 1) 데이터 준비 ----------
text = "hello"
chars = sorted(set(text))                      # ['e', 'h', 'l', 'o']
char2idx = {c: i for i, c in enumerate(chars)}  # 글자 → 번호
idx2char = {i: c for c, i in char2idx.items()}  # 번호 → 글자
vocab_size = len(chars)

input_str, target_str = text[:-1], text[1:]    # "hell" → "ello"
x_idx = torch.tensor([char2idx[c] for c in input_str])
y_idx = torch.tensor([char2idx[c] for c in target_str])

# 원-핫 인코딩: (1, 4, vocab_size) = (batch, seq_len, input_size)
x = torch.eye(vocab_size)[x_idx].unsqueeze(0)
y = y_idx                                      # 정답은 글자 번호 (CrossEntropyLoss용)
print("글자 사전:", char2idx)
print("입력:", input_str, "→ 정답:", target_str, "| x shape:", tuple(x.shape))


# ---------- 2) 모델 정의 ----------
class CharRNN(nn.Module):
    def __init__(self, vocab_size, hidden_size):
        super().__init__()
        self.rnn = nn.RNN(vocab_size, hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, vocab_size)   # 은닉 상태 → 각 글자 점수

    def forward(self, x):
        out, _ = self.rnn(x)        # out: (batch, seq_len, hidden)
        return self.fc(out), out    # 모든 시점마다 '다음 글자' 점수 출력


model = CharRNN(vocab_size, hidden_size=8)
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.05)


def predict():
    logits, _ = model(x)
    pred = logits.argmax(dim=-1).squeeze(0)
    return "".join(idx2char[i.item()] for i in pred)


# ---------- 3) 학습 ----------
losses = []
for epoch in range(1, 101):
    logits, _ = model(x)                                  # (1, 4, vocab)
    loss = criterion(logits.view(-1, vocab_size), y)      # (4, vocab) vs (4,)
    optimizer.zero_grad()
    loss.backward()        # 시간을 거슬러 기울기 계산 (BPTT)
    optimizer.step()
    losses.append(loss.item())
    if epoch in (1, 5, 10, 20, 50, 100):
        print(f"epoch {epoch:3d} | loss {loss.item():.4f} | 'hell' → '{predict()}'")

# ---------- 4) 시각화: 손실 곡선 + 은닉 상태 히트맵 ----------
_, hidden = model(x)
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6))
axes[0].plot(losses)
axes[0].set_title("Training loss")
axes[0].set_xlabel("epoch")
axes[0].set_ylabel("cross-entropy")

im = axes[1].imshow(hidden.squeeze(0).detach().T, cmap="coolwarm", vmin=-1, vmax=1, aspect="auto")
axes[1].set_xticks(range(len(input_str)))
axes[1].set_xticklabels([f"t={t}\n'{c}'" for t, c in enumerate(input_str)])
axes[1].set_ylabel("hidden unit")
axes[1].set_title("Hidden state h_t over time")
fig.colorbar(im, ax=axes[1])
plt.tight_layout()
plt.savefig("step4_hello.png", dpi=120)
plt.show()
