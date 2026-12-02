import math

words = ["고양이가", "생선을", "먹었다"]

# 실제 모델에서는 학습으로 정해지는 값. 여기서는 예시로 직접 정함
Q = {"고양이가": [1.0, 0.0], "생선을": [0.0, 1.0], "먹었다": [1.0, 1.0]}
K = {"고양이가": [1.0, 0.2], "생선을": [0.2, 1.0], "먹었다": [0.5, 0.5]}
V = {"고양이가": [1.0, 0.0], "생선을": [0.0, 1.0], "먹었다": [0.5, 0.5]}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def softmax(scores):
    exps = [math.exp(s) for s in scores]
    total = sum(exps)
    return [e / total for e in exps]


d = 2  # 벡터 차원 수

for word in words:
    # ①② 점수 계산 후 √d로 나누기
    scores = [dot(Q[word], K[other]) / math.sqrt(d) for other in words]
    # ③ softmax로 비율 만들기
    weights = softmax(scores)
    # ④ 가중치만큼 Value를 섞기
    output = [sum(w * V[other][i] for w, other in zip(weights, words))
              for i in range(d)]

    print(f"[{word}] 가 각 단어를 주목하는 정도")
    for other, w in zip(words, weights):
        bar = "█" * int(w * 30)
        print(f"   {other:5} {w:.2f} {bar}")
    print(f"   → 문맥이 반영된 새 벡터: {[round(v, 2) for v in output]}\n")
