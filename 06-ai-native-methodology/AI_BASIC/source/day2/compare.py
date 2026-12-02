import os
import time
from dotenv import load_dotenv
import anthropic
from openai import OpenAI

load_dotenv()
claude = anthropic.Anthropic()
gpt = OpenAI()
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-5-mini")


def ask_claude(system: str, prompt: str, effort: str) -> dict:
    start = time.time()
    r = claude.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=16000,
        system=system,
        output_config={"effort": effort},
        messages=[{"role": "user", "content": prompt}],
    )
    return {
        "model": CLAUDE_MODEL,
        "text": "".join(b.text for b in r.content if b.type == "text"),
        "seconds": time.time() - start,
        "input_tokens": r.usage.input_tokens,
        "output_tokens": r.usage.output_tokens,
    }


def ask_gpt(system: str, prompt: str, effort: str) -> dict:
    start = time.time()
    r = gpt.responses.create(
        model=OPENAI_MODEL,
        instructions=system,
        reasoning={"effort": effort},
        input=prompt,
    )
    return {
        "model": OPENAI_MODEL,
        "text": r.output_text,
        "seconds": time.time() - start,
        "input_tokens": r.usage.input_tokens,
        "output_tokens": r.usage.output_tokens,
    }


def print_result(result: dict):
    print(f"\n■ {result['model']}  "
          f"({result['seconds']:.1f}초, 입력 {result['input_tokens']} / 출력 {result['output_tokens']} 토큰)")
    print(result["text"])


SYSTEM = "너는 입문 개발자를 가르치는 친절한 멘토야. 5문장 이내로 답해."
PROMPTS = [
    "REST API가 뭔지 식당에 비유해서 설명해 줘.",
    "다음 코드의 문제점을 찾아줘:\n\ndef avg(nums):\n    return sum(nums) / len(nums)",
]

for prompt in PROMPTS:
    for effort in ["low", "high"]:
        print("=" * 70)
        print(f"질문: {prompt.splitlines()[0]}  [effort={effort}]")
        print_result(ask_claude(SYSTEM, prompt, effort))
        print_result(ask_gpt(SYSTEM, prompt, effort))
