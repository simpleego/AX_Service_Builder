import math
import random

# "오늘 점심은" 다음에 올 토큰 후보와 모델이 매긴 점수(logit)
candidates = ["김치찌개", "라면", "샐러드", "피자", "우주식량"]
logits = [3.0, 2.5, 1.5, 1.0, -1.0]


def softmax_with_temperature(logits, temperature):
    scaled = [x / temperature for x in logits]
    max_v = max(scaled)                       # 숫자가 너무 커지지 않게 하는 요령
    exps = [math.exp(x - max_v) for x in scaled]
    total = sum(exps)
    return [e / total for e in exps]


def top_p_filter(probs, top_p):
    """확률이 높은 순서로 더해서 top_p를 넘을 때까지만 후보로 남긴다"""
    order = sorted(range(len(probs)), key=lambda i: probs[i], reverse=True)
    kept, cumulative = [], 0.0
    for i in order:
        kept.append(i)
        cumulative += probs[i]
        if cumulative >= top_p:
            break
    return [p if i in kept else 0.0 for i, p in enumerate(probs)]


def show(probs, title):
    print(title)
    for word, p in zip(candidates, probs):
        print(f"  {word:6} {p:6.1%} {'█' * int(p * 40)}")


for t in [0.2, 1.0, 2.0]:
    show(softmax_with_temperature(logits, t), f"\n[temperature = {t}]")

probs = softmax_with_temperature(logits, 1.0)
show(top_p_filter(probs, 0.8), "\n[temperature = 1.0, top_p = 0.8] (남은 후보 안에서만 뽑음)")

# 실제로 10번 뽑아 보기
random.seed(42)
for t in [0.2, 2.0]:
    p = softmax_with_temperature(logits, t)
    picks = random.choices(candidates, weights=p, k=10)
    print(f"\nT={t} 로 10번 생성: {picks}")
