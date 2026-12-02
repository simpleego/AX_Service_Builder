# 공부 시간(x)과 점수(y). 정답 규칙은 y = 2x + 1
xs = [1, 2, 3, 4, 5]
ys = [3, 5, 7, 9, 11]

w = 0.0              # 기울기 (처음엔 아무것도 모름)
b = 0.0              # 절편
learning_rate = 0.05
epochs = 2000
n = len(xs)

for epoch in range(epochs + 1):
    # 1) 예측
    preds = [w * x + b for x in xs]

    # 2) 손실 계산 (평균제곱오차)
    errors = [p - y for p, y in zip(preds, ys)]
    loss = sum(e ** 2 for e in errors) / n

    # 3) 기울기 계산 (손실을 w, b로 미분한 값)
    grad_w = 2 * sum(e * x for e, x in zip(errors, xs)) / n
    grad_b = 2 * sum(errors) / n

    # 4) 파라미터 수정 (내리막 방향으로 한 걸음)
    w = w - learning_rate * grad_w
    b = b - learning_rate * grad_b

    if epoch % 200 == 0:
        print(f"epoch {epoch:4d} | loss {loss:10.6f} | w {w:.4f} | b {b:.4f}")

print(f"\n학습 결과: y = {w:.2f}x + {b:.2f}")
print(f"공부 6시간이면 예상 점수: {w * 6 + b:.1f}")
