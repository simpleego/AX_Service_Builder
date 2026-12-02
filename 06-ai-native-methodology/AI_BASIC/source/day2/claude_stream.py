"""교안 Day 2 5-6. 스트리밍"""
import math
import os
from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")


def get_text(response) -> str:
    """Claude 응답에서 text 블록만 이어 붙여 반환"""
    return "".join(block.text for block in response.content if block.type == "text")

embeddings = {
    "왕":   [0.9, 0.1, 0.0],
    "여왕": [0.9, 0.9, 0.0],
    "남자": [0.1, 0.1, 0.0],
    "여자": [0.1, 0.9, 0.0],
    "사과": [0.0, 0.2, 0.9],
}


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def cosine_similarity(a, b):
    return dot(a, b) / (norm(a) * norm(b))


# 1) 단어 쌍의 유사도
pairs = [("왕", "여왕"), ("남자", "여자"), ("왕", "사과"), ("여왕", "여자")]
for w1, w2 in pairs:
    sim = cosine_similarity(embeddings[w1], embeddings[w2])
    print(f"{w1:3} ↔ {w2:3} : {sim:.3f}")

# 2) 단어 연산: 왕 - 남자 + 여자 = ?
result = [k - m + w for k, m, w in
          zip(embeddings["왕"], embeddings["남자"], embeddings["여자"])]
print(f"\n왕 - 남자 + 여자 = {[round(v, 2) for v in result]}")

best = max(embeddings, key=lambda word: cosine_similarity(result, embeddings[word]))
print(f"가장 가까운 단어: {best}")
