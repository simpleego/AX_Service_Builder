def step(z):
    """활성화 함수: 0보다 크면 1, 아니면 0"""
    return 1 if z > 0 else 0


def train_perceptron(data, epochs=20, lr=0.1):
    w1, w2, b = 0.0, 0.0, 0.0
    for epoch in range(epochs):
        mistakes = 0
        for (x1, x2), target in data:
            pred = step(x1 * w1 + x2 * w2 + b)
            error = target - pred          # 맞으면 0, 틀리면 +1 또는 -1
            if error != 0:
                mistakes += 1
                # 틀린 만큼 가중치를 고친다 (퍼셉트론 학습 규칙)
                w1 += lr * error * x1
                w2 += lr * error * x2
                b += lr * error
        if mistakes == 0:
            print(f"  {epoch + 1}번째 에포크에 학습 완료!")
            break
    return w1, w2, b


def test(name, data, params):
    w1, w2, b = params
    print(f"[{name}] w1={w1:.1f}, w2={w2:.1f}, b={b:.1f}")
    for (x1, x2), target in data:
        pred = step(x1 * w1 + x2 * w2 + b)
        mark = "✅" if pred == target else "❌"
        print(f"  {x1} {x2} → 예측 {pred} (정답 {target}) {mark}")


AND_DATA = [((0, 0), 0), ((0, 1), 0), ((1, 0), 0), ((1, 1), 1)]
OR_DATA  = [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 1)]
XOR_DATA = [((0, 0), 0), ((0, 1), 1), ((1, 0), 1), ((1, 1), 0)]

for name, data in [("AND", AND_DATA), ("OR", OR_DATA), ("XOR", XOR_DATA)]:
    params = train_perceptron(data)
    test(name, data, params)
    print()


def neuron(x1, x2, w1, w2, b):
    return step(x1 * w1 + x2 * w2 + b)

def xor_network(x1, x2):
    h1 = neuron(x1, x2, 1, 1, -0.5)     # OR
    h2 = neuron(x1, x2, -1, -1, 1.5)    # NAND
    return neuron(h1, h2, 1, 1, -1.5)   # AND

print("[2층 신경망으로 푼 XOR]")
for (x1, x2), target in XOR_DATA:
    print(f"  {x1} {x2} → {xor_network(x1, x2)} (정답 {target})")
