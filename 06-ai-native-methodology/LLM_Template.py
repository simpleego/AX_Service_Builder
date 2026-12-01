"""
LLM_Template.py
콘솔 메뉴에서 1.GPT / 2.Claude / 3.Gemini 중 하나를 골라 같은 질문으로 테스트하는 템플릿.

필요 패키지 : pip install openai anthropic google-genai python-dotenv
필요 API 키  : .env 파일에 아래 값을 넣어 두세요 (사용할 것만 있으면 됨)
    OPENAI_API_KEY=...
    ANTHROPIC_API_KEY=...
    GEMINI_API_KEY=...
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── 공통 프롬프트 ───────────────────────────────────────────
INSTRUCTIONS = "너는 초등학생에게 설명하는 친절한 과학 선생님이야. 비유를 꼭 사용해."
DEFAULT_QUESTION = "파이썬이란을 30자로 간단하게 설명해줘"

# ── 모델 고정 (가장 많이 쓰이는 범용 모델) ─────────────────
GPT_MODEL = "gpt-5-mini"
CLAUDE_MODEL = "claude-sonnet-5-5"
GEMINI_MODEL = "gemini-2.5-flash"


def print_result(text, model, input_tokens, output_tokens):
    print(text)
    print("-" * 40)
    print("모델        :", model)
    print("입력 토큰    :", input_tokens)
    print("출력 토큰    :", output_tokens)


# ── 1. GPT (OpenAI) ────────────────────────────────────────
def run_gpt(question):
    from openai import OpenAI

    client = OpenAI()  # OPENAI_API_KEY 자동 사용
    response = client.responses.create(
        model=GPT_MODEL,
        instructions=INSTRUCTIONS,
        input=question,
    )
    print_result(
        response.output_text,
        response.model,
        response.usage.input_tokens,
        response.usage.output_tokens,
    )


# ── 2. Claude (Anthropic) ──────────────────────────────────
def run_claude(question):
    import anthropic

    client = anthropic.Anthropic()  # ANTHROPIC_API_KEY 자동 사용
    response = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=1024,
        system=INSTRUCTIONS,
        messages=[{"role": "user", "content": question}],
    )
    text = "".join(block.text for block in response.content if block.type == "text")
    print_result(
        text,
        response.model,
        response.usage.input_tokens,
        response.usage.output_tokens,
    )


# ── 3. Gemini (Google) ─────────────────────────────────────
def run_gemini(question):
    from google import genai
    from google.genai import types

    client = genai.Client()  # GEMINI_API_KEY (또는 GOOGLE_API_KEY) 자동 사용
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=question,
        config=types.GenerateContentConfig(system_instruction=INSTRUCTIONS),
    )
    usage = response.usage_metadata
    print_result(
        response.text,
        GEMINI_MODEL,
        usage.prompt_token_count,
        usage.candidates_token_count,
    )


MENU = {
    "1": ("GPT", GPT_MODEL, run_gpt),
    "2": ("Claude", CLAUDE_MODEL, run_claude),
    "3": ("Gemini", GEMINI_MODEL, run_gemini),
}


def main():
    while True:
        # 1단계: 모델 선택
        print("\n========== LLM 테스트 ==========")
        for key, (name, model, _) in MENU.items():
            print(f" {key}. {name:<7} ({model})")
        print(" 0. 종료")
        choice = input("[1단계] 모델 번호를 선택하세요 > ").strip()

        if choice == "0":
            print("종료합니다.")
            break
        if choice not in MENU:
            print("잘못된 입력입니다. 0~3 중에서 선택하세요.")
            continue

        name, model, func = MENU[choice]

        # 2단계: 질문 입력 (그냥 Enter 시 기본 질문 사용)
        print(f"\n(Enter만 누르면 기본 질문: \"{DEFAULT_QUESTION}\")")
        question = input("[2단계] 질문을 입력하세요 > ").strip() or DEFAULT_QUESTION

        print(f"\n[{name}] 질문: {question}\n")
        try:
            func(question)
        except ImportError as e:
            print(f"패키지가 설치되지 않았습니다: {e}")
        except Exception as e:
            print(f"[{name}] 호출 중 오류: {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
