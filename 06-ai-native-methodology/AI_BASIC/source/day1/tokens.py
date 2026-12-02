import tiktoken

# o200k_base: 최신 GPT 모델들이 사용하는 토크나이저
enc = tiktoken.get_encoding("o200k_base")

samples = [
    "Hello, world!",
    "안녕하세요, 세계!",
    "Artificial intelligence is changing software development.",
    "인공지능이 소프트웨어 개발 방식을 바꾸고 있습니다.",
    "def add(a, b):\n    return a + b",
]

for text in samples:
    ids = enc.encode(text)
    pieces = [enc.decode([i]) for i in ids]
    print(f"[{len(ids):2d} 토큰] {text!r}")
    print(f"         ID   : {ids}")
    print(f"         조각 : {pieces}\n")
