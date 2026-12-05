# -*- coding: utf-8 -*-
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import *
import svgkit as K

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def cap(b, x, y, s, size=19):
    b.append(txt(x, y, s, size=size, weight=700))


def sub(b, x, y, s, size=13):
    b.append(txt(x, y, s, size=size, fill=MUTED))


# ---------------------------------------------------------------- Figure 1
def fig1():
    W, H = 1060, 458
    set_canvas(W, H)
    b = []
    cap(b, 40, 44, "LLM 애플리케이션의 3단계")
    sub(b, 40, 70, "지식의 범위는 파라미터 → 검색된 문서 → 실행 중 얻은 관찰로 확장된다")

    cards = [
        (40, "1", "LLM 단독", "blue", "학습된 지식만으로 답한다",
         ["질문", "LLM · 내부 파라미터", "답변"],
         ["학습 시점 이후 정보와", "사내 문서는 알지 못한다."]),
        (380, "2", "RAG", "green", "관련 문서를 찾아 프롬프트에 넣는다",
         ["질문", "벡터 검색 → 관련 문서", "LLM + 문서 → 답변"],
         ["근거 있는 답변이 가능하지만", "검색은 한 번, 순서가 고정이다."]),
        (720, "3", "Agent", "purple", "도구를 골라 여러 번 시도한다",
         ["질문", "LLM이 계획을 세운다", "도구 실행 → 관찰 → 재판단"],
         ["검색·계산·조회를 조합해", "복합적인 요청을 처리한다."]),
    ]
    for (x, st, title, tone, s2, chips, foot) in cards:
        b.append(rect(x, 96, 300, 336, fill=WHITE, stroke=BORDER, rx=16, shadow=True))
        b.append(rect(x, 96, 300, 5, fill=COLORS[tone], stroke=None, rx=2.5))
        b.append(txt(x + 22, 134, f"STAGE {st}", size=11.5, weight=700, fill=COLORS[tone], ls=1.2))
        b.append(txt(x + 22, 168, title, size=21, weight=700))
        b.append(txt(x + 22, 192, s2, size=12.5, fill=MUTED))

        cy = 216
        for j, label in enumerate(chips):
            ct = tone if j == 1 else "ink"
            fill = LIGHTS[ct]
            stroke = COLORS[ct] if ct != "ink" else BORDER
            b.append(rect(x + 22, cy, 256, 36, fill=fill, stroke=stroke, rx=9, sw=1.2))
            b.append(tc(x + 22, cy + 23, 256, label, 13, 600,
                        COLORS[ct] if ct != "ink" else INK))
            if j < len(chips) - 1:
                b.append(arrow(x + 150, cy + 38, x + 150, cy + 52, color="muted", sw=1.5))
            cy += 54
        b.append(para(x + 22, 392, foot, size=11.8, lh=17, fill=FAINT))

    b.append(arrow(346, 264, 374, 264, color="muted", sw=1.6))
    b.append(arrow(686, 264, 714, 264, color="muted", sw=1.6))
    save(os.path.join(OUT, "fig01_llm_stages.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 2
def fig2():
    W, H = 1080, 402
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "ReAct = Reason + Act")
    sub(b, 40, 68, "생각하고(Thought) → 행동하고(Action) → 결과를 보고(Observation) 다시 생각한다")

    y = 118
    boxes = [
        (40, 240, "Thought", ["지금 무엇을 해야 하나?", "계획을 세운다"], "blue"),
        (320, 240, "Action", ["도구를 고르고 인자를 정한다", "search_docs(\"반품 규정\")"], "amber"),
        (600, 240, "Observation", ["도구가 돌려준 결과를 읽는다", "\"반품은 7일 이내...\""], "green"),
    ]
    for (x, w, t, d, tone) in boxes:
        b.append(rect(x, y, w, 118, fill=LIGHTS[tone], stroke=COLORS[tone], rx=14, shadow=True, sw=1.6))
        b.append(txt(x + 20, y + 32, t, size=17, weight=700, fill=COLORS[tone]))
        b.append(para(x + 20, y + 58, d, size=12.3, lh=18, fill=MUTED))

    b.append(arrow(283, y + 59, 317, y + 59, color="amber"))
    b.append(arrow(563, y + 59, 597, y + 59, color="green"))

    # final answer box
    fx = 872
    b.append(rect(fx, y + 26, 168, 66, fill=INK, stroke=INK, rx=12))
    b.append(txt(fx + 84, y + 52, "Final", size=13.5, weight=700, fill=WHITE, anchor="middle"))
    b.append(txt(fx + 84, y + 72, "Answer", size=13.5, weight=700, fill=WHITE, anchor="middle"))
    b.append(arrow(843, y + 59, 869, y + 59, color="ink"))
    b.append(txt(856, y + 40, "충분하면", size=10.5, fill=MUTED, anchor="middle"))

    # return loop
    b.append(path(f"M 720 {y+121} L 720 300 L 160 300 L 160 {y+121}", color="purple", sw=2.2))
    b.append(txt(440, 292, "결과가 부족하면 다시 추론한다 (루프)", size=12.3, weight=600, fill=PURPLE, anchor="middle"))

    # legend
    b.append(rect(40, 336, 1000, 48, fill=PANEL, stroke=BORDER, rx=10, sw=1.1))
    b.append(txt(60, 365, "LLM은 이 세 줄을 한 번에 생성한다. Observation만 외부 도구가 채워 넣는다.", size=12.3, fill=MUTED))
    save(os.path.join(OUT, "fig02_react_loop.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 3
def fig3():
    W, H = 1060, 476
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "같은 질문, 다른 사고 과정")
    sub(b, 40, 68, "질문: \"우리 회사 반품 규정 알려줘. 그리고 3만원짜리 2개 주문하면 얼마지?\"")

    cols = [
        (40, "표준 프롬프트", "blue",
         [("입력", ["질문 그대로"]), ("LLM", ["한 번에 답을 생성"]), ("출력", ["그럴듯하지만 근거 없음"])],
         ["환불은 보통 7일입니다.", "총 6만원입니다."], "환각(hallucination) 위험"),
        (380, "Chain-of-Thought", "green",
         [("입력", ["질문 + \"단계별로 생각해\""]), ("LLM", ["추론 과정을 길게 서술"]),
          ("출력", ["계산은 맞지만", "사내 규정은 여전히 모른다"])],
         ["3만원 × 2 = 6만원.", "규정은 확인 불가"], "추론만 개선, 정보 부족"),
        (720, "ReAct", "purple",
         [("입력", ["질문 + 도구 목록 + 형식"]), ("LLM", ["Thought → Action", "→ Observation 반복"]),
          ("출력", ["검색 결과에 근거한 답"])],
         ["search_docs(\"반품 규정\")", "→ 7일 이내 / 배송비 부담"], "근거와 계산 모두 확보"),
    ]
    for x, title, tone, rows, out, note in cols:
        b.append(rect(x, 96, 300, 352, fill=WHITE, stroke=BORDER, rx=16, shadow=True))
        b.append(txt(x + 20, 128, title, size=16.5, weight=700, fill=COLORS[tone]))
        yy = 150
        for lab, vals in rows:
            hh = 40 if len(vals) == 1 else 52
            b.append(rect(x + 16, yy, 268, hh, fill="#FAFBFD", stroke=BORDER, rx=9, sw=1))
            b.append(txt(x + 28, yy + 17, lab, size=10.5, weight=700, fill=FAINT, ls=0.6))
            b.append(para(x + 28, yy + 34, vals, size=11.6, lh=14.5, fill=INK))
            yy += hh + 6
        b.append(rect(x + 16, 322, 268, 52, fill=LIGHTS[tone], stroke=COLORS[tone], rx=9, sw=1.2, dash="4 3"))
        b.append(para(x + 28, 342, out, size=11.4, lh=14.5, fill=COLORS[tone]))
        b.append(txt(x + 16, 404, "→ " + note, size=11.6, weight=600, fill=MUTED))

    save(os.path.join(OUT, "fig03_prompt_compare.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 4
def fig4():
    W, H = 1060, 490
    set_canvas(W, H)
    b = []
    cap(b, 40, 40, "RAG 파이프라인: 인덱싱과 질의")

    b.append(rect(40, 64, 980, 152, fill="#FAFBFD", stroke=BORDER, rx=14, sw=1.2))
    b.append(txt(60, 90, "① 오프라인 인덱싱 — 한 번만 하면 되는 준비 작업", size=13, weight=700, fill=GREEN))
    items1 = [("원본 문서", ["PDF · TXT · CSV"]), ("로더", ["텍스트 추출"]), ("청킹", ["500자 단위", "오버랩 100자"]),
              ("임베딩", ["text-embedding", "-3-small"]), ("벡터 DB", ["FAISS · Chroma"])]
    x = 60
    for i, (t, d) in enumerate(items1):
        b.append(rect(x, 108, 150, 88, fill=WHITE, stroke=GREEN, rx=10, sw=1.4, shadow=True))
        b.append(tc(x, 136, 150, t, 13.5, 700))
        b.append(para(x + 75, 158, d, size=10.3, lh=14, fill=MUTED, anchor="middle"))
        if i < len(items1) - 1:
            b.append(arrow(x + 154, 152, x + 180, 152, color="green", sw=1.6))
        x += 186

    b.append(rect(40, 236, 980, 152, fill="#FAFBFD", stroke=BORDER, rx=14, sw=1.2))
    b.append(txt(60, 262, "② 온라인 질의 — 사용자가 물을 때마다 실행", size=13, weight=700, fill=BLUE))
    items2 = [("질문", ["\"반품 며칠?\""]), ("질문 임베딩", ["같은 공간에 매핑"]), ("유사도 검색", ["top-k = 3"]),
              ("프롬프트 조립", ["문서 + 질문"]), ("LLM 생성", ["근거 기반 답변"])]
    x = 60
    for i, (t, d) in enumerate(items2):
        b.append(rect(x, 280, 150, 88, fill=WHITE, stroke=BLUE, rx=10, sw=1.4, shadow=True))
        b.append(tc(x, 308, 150, t, 13.5, 700))
        b.append(para(x + 75, 330, d, size=10.3, lh=14, fill=MUTED, anchor="middle"))
        if i < len(items2) - 1:
            b.append(arrow(x + 154, 324, x + 180, 324, color="blue", sw=1.6))
        x += 186

    b.append(path("M 962 196 L 962 214 Q 962 224 952 224 L 250 224 Q 240 224 240 236", color="green", sw=1.4, dash="5 4"))
    b.append(txt(596, 218, "인덱싱과 질의는 같은 임베딩 모델을 써야 벡터 공간이 일치한다", size=11.3, fill=MUTED, anchor="middle"))

    b.append(rect(40, 406, 980, 58, fill=BLUE_L, stroke=BLUE, rx=12, sw=1.2))
    b.append(txt(60, 430, "핵심: 검색 결과를 \"읽을 수 있는 텍스트\"로 만들어 프롬프트에 넣는다", size=13, weight=700, fill=BLUE))
    b.append(txt(60, 451, "RAG 품질은 ① 청킹 ② 임베딩 모델 ③ top-k ④ 프롬프트 조립, 네 지점에서 결정된다.", size=11.6, fill=MUTED))

    save(os.path.join(OUT, "fig04_rag_pipeline.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 5
def fig5():
    W, H = 1000, 440
    set_canvas(W, H)
    b = []
    cap(b, 40, 40, "임베딩 공간에서의 유사도 검색")
    sub(b, 40, 66, "의미가 비슷한 문장은 가까운 벡터가 된다. 검색은 가장 가까운 이웃 찾기다.")

    ox, oy = 120, 372
    b.append(arrow(ox, oy, 566, oy, color="muted", sw=1.2))
    b.append(arrow(ox, oy, ox, 112, color="muted", sw=1.2))
    b.append(txt(566, 372, "차원 1", size=10.5, fill=FAINT, anchor="end"))
    b.append(txt(ox - 10, 112, "차원 2", size=10.5, fill=FAINT, anchor="end"))

    docs = [("문서 A", "\"반품은 7일 이내\"", 0.86, 0.50), ("문서 B", "\"교환 배송비\"", 0.62, 0.74),
            ("문서 C", "\"회원 등급 혜택\"", 0.30, 0.32)]
    qx, qy = 0.82, 0.58
    b.append(arrow(ox, oy, ox + qx * 360, oy - qy * 360, color="red", sw=2.4))
    b.append(txt(ox + qx * 360 - 8, oy - qy * 360 - 10, "질문 벡터", size=12, weight=700, fill=RED, anchor="end"))

    for name, note, dx, dy in docs:
        ex, ey = ox + dx * 360, oy - dy * 360
        b.append(arrow(ox, oy, ex, ey, color="blue", sw=1.6, opacity=0.5))
        b.append(circle(ex, ey, 7, fill=BLUE, stroke=WHITE, sw=2))

    b.append(para(ox + 0.86 * 360 + 16, oy - 0.50 * 360 + 2, ["문서 A", "반품은 7일 이내"], size=11.3, lh=15, fill=INK))
    b.append(para(ox + 0.62 * 360 + 12, oy - 0.74 * 360 - 14, ["문서 B", "교환 배송비"], size=11.3, lh=15, fill=INK))
    b.append(para(ox + 0.30 * 360 + 12, oy - 0.32 * 360 - 6, ["문서 C", "회원 등급"], size=11.3, lh=15, fill=INK))

    ang = math.atan2(qy, qx)
    b.append(f'<path d="M {ox+54} {oy} A 54 54 0 0 0 {ox+54*math.cos(ang):.2f} {oy-54*math.sin(ang):.2f}" fill="none" stroke="{AMBER}" stroke-width="1.4"/>')
    b.append(txt(ox + 60, oy - 12, "θ", size=12, weight=700, fill=AMBER))

    b.append(rect(600, 96, 360, 276, fill=PANEL, stroke=BORDER, rx=14, sw=1.2))
    b.append(txt(620, 126, "코사인 유사도", size=14, weight=700))
    b.append(txt(620, 154, "cos(θ) = (A·B) / (|A||B|)", size=12.5, mono=True))
    b.append(para(620, 186, ["· 값이 1에 가까울수록 의미가 유사하다", "· 길이가 아니라 방향을 비교한다",
                             "· 벡터를 정규화하면 내적과 같아진다"], size=11.6, lh=18, fill=MUTED))

    b.append(rect(620, 248, 320, 104, fill=WHITE, stroke=BORDER, rx=10, sw=1.1))
    b.append(txt(636, 272, "검색 결과 (top-3)", size=10.5, weight=700, fill=FAINT))
    b.append(txt(636, 296, "1. 문서 A      0.94", size=12, mono=True))
    b.append(txt(636, 318, "2. 문서 B      0.81", size=12, mono=True))
    b.append(txt(636, 340, "3. 문서 C      0.42", size=12, mono=True, fill=FAINT))

    save(os.path.join(OUT, "fig05_vector_space.svg"), W, H, b)


fig1(); fig2(); fig3(); fig4(); fig5()
