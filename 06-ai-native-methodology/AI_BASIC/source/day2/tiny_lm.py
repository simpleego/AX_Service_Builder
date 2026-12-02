import random
from collections import defaultdict, Counter

corpus = """
나는 파이썬을 좋아한다
나는 인공지능을 공부한다
나는 인공지능을 좋아한다
인공지능은 데이터로 학습한다
파이썬은 인공지능 개발에 쓰인다
인공지능은 코드를 작성한다
나는 코드를 공부한다
"""

# 1) 학습: 각 단어 다음에 어떤 단어가 몇 번 나왔는지 센다
next_words = defaultdict(Counter)
for line in corpus.strip().splitlines():
    tokens = line.split() + ["<끝>"]
    for current, nxt in zip(tokens, tokens[1:]):
        next_words[current][nxt] += 1

# 2) 학습 결과 확인: "나는" 다음 단어의 확률
counts = next_words["나는"]
total = sum(counts.values())
print("'나는' 다음 단어 확률:")
for word, c in counts.most_common():
    print(f"  {word:8} {c / total:.0%}")


# 3) 생성: 확률에 따라 다음 단어를 뽑고, 다시 반복
def generate(start, max_len=10):
    words = [start]
    for _ in range(max_len):
        candidates = next_words.get(words[-1])
        if not candidates:
            break
        choice = random.choices(list(candidates), weights=list(candidates.values()))[0]
        if choice == "<끝>":
            break
        words.append(choice)
    return " ".join(words)


print("\n생성 결과:")
for _ in range(5):
    print("  ", generate("나는"))
