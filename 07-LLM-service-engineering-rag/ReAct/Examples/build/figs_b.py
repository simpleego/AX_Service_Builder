# -*- coding: utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import *
import svgkit as K

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def cap(b, x, y, s, size=19):
    b.append(txt(x, y, s, size=size, weight=700))


def sub(b, x, y, s, size=13):
    b.append(txt(x, y, s, size=size, fill=MUTED))


def node(x, y, w, h, label, tone="ink", fill=None, size=13.5, weight=700, tcol=None):
    return (rect(x, y, w, h, fill=fill or LIGHTS[tone], stroke=COLORS[tone], rx=11, sw=1.5, shadow=True)
            + tc(x, y + h / 2 + size * 0.36, w, label, size, weight, tcol or INK))


# ---------------------------------------------------------------- Figure 6
def fig6():
    W, H = 1060, 676
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "ReAct RAG 에이전트의 구성 요소")
    sub(b, 40, 68, "판단은 LLM이, 실행은 Python 함수가, 기억은 메시지 리스트가 담당한다.")

    # user
    b.append(rect(40, 118, 132, 68, fill=WHITE, stroke=BORDER, rx=12, sw=1.4, shadow=True))
    b.append(txt(106, 146, "사용자", size=13.5, weight=700, anchor="middle"))
    b.append(txt(106, 166, "Gradio UI", size=11.5, fill=MUTED, anchor="middle"))

    # core panel
    b.append(rect(240, 80, 452, 400, fill="#FAFBFD", stroke=BORDER, rx=16, sw=1.4))
    b.append(txt(262, 108, "에이전트 코어 (Python)", size=13.5, weight=700, fill=INK))

    b.append(node(262, 124, 180, 56, "① 프롬프트 조립", "blue"))
    b.append(node(262, 204, 180, 56, "② LLM 호출", "blue"))
    b.append(node(262, 284, 180, 56, "③ ReAct 파서", "purple"))
    b.append(node(262, 364, 180, 56, "④ 루프 제어", "purple"))

    b.append(arrow(352, 182, 352, 202, color="blue", sw=1.6))
    b.append(arrow(352, 262, 352, 282, color="blue", sw=1.6))
    b.append(arrow(352, 342, 352, 362, color="purple", sw=1.6))
    b.append(path("M 442 392 L 456 392 L 456 152 L 444 152", color="purple", sw=1.6))

    b.append(rect(470, 124, 198, 150, fill=WHITE, stroke=BORDER, rx=12, sw=1.2))
    b.append(txt(486, 148, "메시지 이력", size=12, weight=700, fill=MUTED))
    b.append(para(486, 172, ["system", "user: 질문", "assistant: Thought…", "user: Observation…"], size=10.4, lh=15, mono=True, fill=FAINT))

    b.append(arrow(174, 152, 256, 152, color="ink", sw=1.8))
    b.append(txt(215, 144, "질문", size=10.5, fill=MUTED, anchor="middle"))

    # tools
    b.append(rect(720, 240, 300, 180, fill=AMBER_L, stroke=AMBER, rx=14, sw=1.4))
    b.append(txt(738, 266, "도구 (Tools)", size=12.5, weight=700, fill=AMBER))
    tools = ["search_docs(query)", "lookup_order(order_id)", "calculate(expr)"]
    ty = 278
    for t in tools:
        b.append(rect(736, ty, 268, 34, fill=WHITE, stroke=BORDER, rx=8, sw=1))
        b.append(txt(748, ty + 22, t, size=11.4, mono=True))
        ty += 40

    b.append(arrow(444, 312, 716, 312, color="amber", sw=1.8))
    b.append(txt(580, 304, "Action: 도구 호출", size=10.8, weight=600, fill=AMBER, anchor="middle"))

    b.append(arrow(718, 266, 672, 266, color="green", sw=1.6, dash="5 4"))
    b.append(txt(676, 258, "Obs", size=9.5, fill=GREEN, anchor="end"))

    # resources
    b.append(rect(720, 444, 300, 148, fill=GREEN_L, stroke=GREEN, rx=14, sw=1.4))
    b.append(txt(738, 470, "리소스", size=12.5, weight=700, fill=GREEN))
    res = ["벡터 DB (문서 청크)", "주문 CSV (가상 DB)", "Python ast (안전 계산)"]
    ry = 482
    for r in res:
        b.append(rect(736, ry, 268, 30, fill=WHITE, stroke=BORDER, rx=8, sw=1))
        b.append(txt(748, ry + 20, r, size=11.2, fill=INK))
        ry += 36

    b.append(arrow(870, 422, 870, 440, color="green", sw=1.6))
    b.append(rect(40, 612, 980, 62, fill=PANEL, stroke=BORDER, rx=12, sw=1.1))
    b.append(txt(60, 638, "실선 = 요청이 흘러가는 방향     점선 = 결과(Observation)가 되돌아오는 방향", size=12, fill=MUTED))
    b.append(txt(60, 660, "에이전트의 \"지능\"은 ② LLM에, \"능력\"은 도구에, \"기억\"은 메시지 리스트에 있다.", size=12, weight=600, fill=INK))

    save(os.path.join(OUT, "fig06_rag_agent_arch.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 7
def fig7():
    W, H = 940, 772
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "ReAct 실행 루프: 의사코드를 그림으로")
    sub(b, 40, 68, "while 문 하나와 if 문 두 개가 전부다.")

    cx = 470
    # start
    b.append(rect(340, 92, 260, 50, fill=INK, stroke=INK, rx=10))
    b.append(tc(340, 123, 260, "시작: 질문 + 도구 목록", 13, 700, WHITE))
    b.append(arrow(cx, 144, cx, 164, color="ink", sw=1.6))

    # prompt
    b.append(node(340, 166, 260, 54, "프롬프트 구성 (system + 이력)", "blue", WHITE, 12.6))
    b.append(arrow(cx, 222, cx, 242, color="blue", sw=1.6))

    # llm
    b.append(node(340, 244, 260, 54, "LLM 호출", "blue", WHITE, 13.5))
    b.append(arrow(cx, 300, cx, 320, color="blue", sw=1.6))

    # diamond 1
    d1y = 322
    b.append(path(f"M {cx} {d1y} L {cx+140} {d1y+46} L {cx} {d1y+92} L {cx-140} {d1y+46} Z",
                  color="purple", sw=1.6, fill=PURPLE_L))
    b.append(txt(cx, d1y + 42, "Final Answer", size=12, weight=700, anchor="middle"))
    b.append(txt(cx, d1y + 60, "가 포함됐나?", size=11, fill=MUTED, anchor="middle"))

    b.append(arrow(cx + 142, d1y + 46, 686, d1y + 46, color="green", sw=1.6))
    b.append(txt(cx + 160, d1y + 36, "예", size=10.5, weight=700, fill=GREEN))
    b.append(rect(690, d1y + 18, 210, 56, fill=INK, stroke=INK, rx=10))
    b.append(tc(690, d1y + 42, 210, "종료 · 답변 반환", 12.5, 700, WHITE))
    b.append(tc(690, d1y + 62, 210, "사용자에게 출력", 10.5, 400, "#C9CFDC"))

    b.append(arrow(cx, d1y + 94, cx, 448, color="amber", sw=1.6))
    b.append(txt(cx + 10, d1y + 112, "아니오", size=10.5, weight=700, fill=AMBER))

    # parse
    b.append(node(340, 450, 260, 54, "Action / Action Input 파싱", "amber", WHITE, 12.4))
    b.append(arrow(cx, 506, cx, 526, color="amber", sw=1.6))

    # diamond 2
    d2y = 528
    b.append(path(f"M {cx} {d2y} L {cx+140} {d2y+46} L {cx} {d2y+92} L {cx-140} {d2y+46} Z",
                  color="amber", sw=1.6, fill=AMBER_L))
    b.append(txt(cx, d2y + 42, "도구 이름이", size=12, weight=700, anchor="middle"))
    b.append(txt(cx, d2y + 60, "등록되어 있나?", size=11, fill=MUTED, anchor="middle"))

    b.append(arrow(cx + 142, d2y + 46, 686, d2y + 46, color="red", sw=1.6))
    b.append(txt(cx + 160, d2y + 36, "아니오", size=10.5, weight=700, fill=RED))
    b.append(rect(690, d2y + 18, 210, 56, fill=RED_L, stroke=RED, rx=10))
    b.append(tc(690, d2y + 42, 210, "오류를 Observation", 11.8, 700, RED))
    b.append(tc(690, d2y + 62, 210, "문자열로 반환", 10.5, 400, MUTED))

    b.append(arrow(cx, d2y + 94, cx, 644, color="green", sw=1.6))
    b.append(txt(cx + 10, d2y + 112, "예", size=10.5, weight=700, fill=GREEN))

    b.append(node(340, 646, 260, 54, "도구 실행 → Observation", "green", WHITE, 12.6))
    b.append(arrow(cx, 702, cx, 720, color="green", sw=1.6))

    # loop back
    b.append(path(f"M {cx} 720 L 110 720 L 110 193 L 336 193", color="purple", sw=2.0))
    b.append(txt(126, 706, "max_steps 까지 반복", size=11, weight=600, fill=PURPLE))

    # error return path
    b.append(path(f"M 795 {d2y+76} L 795 673 L 606 673", color="red", sw=1.4, dash="5 4"))
    save(os.path.join(OUT, "fig07_react_flow.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 8
def fig8():
    W, H = 1060, 626
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "ReAct 프롬프트의 해부")
    sub(b, 40, 68, "LLM에게 \"어떤 도구가 있고, 어떤 형식으로 답할지\"를 한 번에 알려준다.")

    b.append(rect(40, 88, 560, 500, fill=WHITE, stroke=BORDER, rx=14, sw=1.4, shadow=True))

    def band(y, h, tag, tone, lines):
        out = [rect(52, y, 536, h, fill=LIGHTS[tone], stroke=COLORS[tone], rx=9, sw=1.1)]
        out.append(txt(66, y + 20, tag, size=10.2, weight=700, fill=COLORS[tone], ls=0.8))
        yy = y + 40
        for ln in lines:
            out.append(txt(66, yy, ln, size=10.4, mono=True, fill=INK))
            yy += 15.5
        return "".join(out)

    b.append(band(100, 94, "① SYSTEM", "blue",
                  ["너는 사내 문서를 검색해 답하는 에이전트다.", "모르면 도구를 사용하고, 추측하지 마라."]))
    b.append(band(202, 132, "② TOOLS", "amber",
                  ["search_docs(query: str) -> str", "  사내 규정·매뉴얼 검색", "lookup_order(order_id: str) -> str",
                   "  주문 상태 조회", "calculate(expr: str) -> str"]))
    b.append(band(342, 122, "③ FORMAT", "purple",
                  ["Thought: 지금 필요한 판단", "Action: 도구 이름", "Action Input: 도구에 넘길 값",
                   "Observation: (도구가 채움)", "Final Answer: 최종 답변"]))
    b.append(band(472, 100, "④ QUESTION", "green",
                  ["Question: 반품은 며칠 이내에 가능한가요?", "", "Thought:"]))
    b.append(txt(66, 578, "↑ 마지막 \"Thought:\" 는 모델이 이어서 쓰도록 남겨 둔 손잡이다.", size=10.8, fill=FAINT))

    ann = [
        (143, "1", "역할과 제약", "환각을 막는 문장.", "도구를 쓸지 말지의 기준이 된다."),
        (268, "2", "도구 목록", "이름·설명·인자 형식.", "설명이 곧 선택 기준이라", "한 줄 설명이 성능을 바꾼다."),
        (403, "3", "출력 형식", "파서가 읽을 수 있는", "고정된 5개 키워드.", "형식이 흔들리면 파싱이 깨진다."),
        (522, "4", "질문 + 트리거", "\"Thought:\"로 시작하게 만들어", "첫 추론을 강제한다."),
    ]
    for (y, n, t, l1, l2, *rest) in ann:
        b.append(badge(650, y - 4, n, "ink", 11, 10.5))
        b.append(txt(670, y, t, size=12.6, weight=700))
        b.append(para(670, y + 22, [l1, l2] + list(rest), size=11.2, lh=16, fill=MUTED))

    b.append(rect(640, 560, 380, 40, fill=PANEL, stroke=BORDER, rx=9, sw=1))
    b.append(txt(656, 585, "이 4개가 한 덩어리의 문자열로 합쳐져 LLM에 들어간다.", size=11.2, fill=MUTED))

    save(os.path.join(OUT, "fig08_prompt_anatomy.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 9
def fig9():
    W, H = 1060, 660
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "실행 트레이스 읽는 법")
    sub(b, 40, 68, "같은 질문도 스텝마다 프롬프트가 길어진다. 로그를 읽을 줄 알면 디버깅이 쉬워진다.")

    rows = [
        ("1", "blue", "Thought", "질문이 두 개로 나뉜다. 먼저 반품 규정을 찾자.",
         "Action: search_docs(\"반품 규정\")", "Observation: 반품은 수령 후 7일 이내…"),
        ("2", "blue", "Thought", "규정은 확인했다. 이제 금액 계산이 필요하다.",
         "Action: calculate(\"30000 * 2\")", "Observation: 60000"),
        ("3", "green", "Final", "두 가지 모두 확인했다.", "Final Answer: 반품은 7일 이내이며,", "총액은 60,000원입니다."),
    ]
    y = 96
    for (n, tone, tag, thought, *rest) in rows:
        h = 118
        b.append(rect(40, y, 580, h, fill=WHITE, stroke=BORDER, rx=13, sw=1.3, shadow=True))
        b.append(rect(40, y, 4, h, fill=COLORS[tone], stroke=None, rx=2))
        b.append(badge(72, y + 26, n, tone, 12, 11.5))
        b.append(txt(94, y + 31, tag, size=12.4, weight=700, fill=COLORS[tone]))
        b.append(txt(70, y + 58, thought, size=11.4, fill=INK))
        b.append(txt(70, y + 80, rest[0], size=10.8, mono=True, fill=AMBER))
        if len(rest) > 1:
            b.append(txt(70, y + 100, rest[1], size=10.8, mono=True, fill=GREEN if "Observation" in rest[1] else MUTED))
        y += h + 12

    # chart
    b.append(rect(650, 96, 370, 500, fill="#FAFBFD", stroke=BORDER, rx=14, sw=1.2))
    b.append(txt(670, 124, "스텝별 프롬프트 토큰 (누적)", size=12.4, weight=700))
    b.append(txt(670, 144, "system + 이력 + 관찰이 모두 다시 들어간다", size=10.4, fill=MUTED))

    base_y = 520
    vals = [("1", 420), ("2", 690), ("3", 880), ("4", 1080)]
    maxv = 1200
    for i, (lab, v) in enumerate(vals):
        bh = v / maxv * 300
        x = 700 + i * 76
        b.append(rect(x, base_y - bh, 52, bh, fill=BLUE if i < 3 else PURPLE, stroke=None, rx=6, opacity=0.85))
        b.append(txt(x + 26, base_y - bh - 8, str(v), size=10.5, weight=700, anchor="middle", fill=MUTED))
        b.append(txt(x + 26, base_y + 18, f"step {lab}", size=10.2, fill=FAINT, anchor="middle"))
    b.append(arrow(700, base_y, 990, base_y, color="muted", sw=1.2))
    b.append(path("M 700 250 L 990 250", color="red", sw=1.2, dash="4 4", marker_end=False))
    b.append(txt(994, 254, "한도", size=10, fill=RED, anchor="end"))

    b.append(txt(670, 570, "관찰이 쌓일수록 비용과 지연이 늘어난다.", size=11, fill=MUTED))
    b.append(txt(670, 588, "→ max_steps, 관찰 요약, 오래된 턴 잘라내기가 필요하다.", size=11, weight=600, fill=INK))

    save(os.path.join(OUT, "fig09_trace.svg"), W, H, b)


fig6(); fig7(); fig8(); fig9()
