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


# ---------------------------------------------------------------- Figure 10
def fig10():
    W, H = 980, 648
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "펑션 콜링: 누가 무엇을 하는가")
    sub(b, 40, 68, "모델은 \"함수를 부르겠다\"는 JSON만 만들고, 실제 실행은 내 코드가 한다.")

    heads = [(110, "앱 코드 (Python)", "messages 관리"), (410, "LLM", "tool_calls 생성"),
             (740, "도구 함수", "실제 실행")]
    xa, xl, xt = 110, 470, 800
    for (x, t, s2) in heads:
        b.append(rect(x - 100, 84, 200, 62, fill=WHITE, stroke=BORDER, rx=11, sw=1.4, shadow=True))
        b.append(tc(x - 100, 106, 200, t, 12.6, 700))
        b.append(tc(x - 100, 126, 200, s2, 10.4, 400, MUTED))
        b.append(path(f"M {x} 146 L {x} 596", color="muted", sw=1.2, dash="4 5", marker_end=False))

    def msg(y, x1, x2, label, color="blue", dashed=False, anchor="start"):
        out = [arrow(x1, y, x2, y, color=color, sw=1.8, dash="6 4" if dashed else None)]
        ax = (x1 + x2) / 2
        out.append(txt(ax, y - 9, label, size=11.2, weight=600, fill=COLORS[color], anchor="middle"))
        return "".join(out)

    b.append(msg(186, xa + 4, xl - 6, "① 요청 + tools 스키마"))
    b.append(msg(242, xl - 4, xa + 6, "② tool_calls [ {name, arguments} ]", "green", True))
    b.append(msg(298, xa + 4, xt - 6, "③ json.loads → 함수 실행", "amber"))
    b.append(msg(348, xt - 4, xa + 6, "④ 반환값 (str/dict)", "green", True))
    b.append(msg(412, xa + 4, xl - 6, "⑤ role=tool 메시지 추가 후 재요청"))
    b.append(msg(474, xl - 4, xa + 6, "⑥ 최종 답변 (tool_calls 없음)", "green", True))

    # self loop
    b.append(path(f"M {xa-8} 512 L {xa-46} 512 L {xa-46} 556 L {xa-8} 556", color="purple", sw=1.6))
    b.append(txt(40, 536, "tool_calls가", size=10.2, fill=PURPLE))
    b.append(txt(40, 550, "빈 배열이면 종료", size=10.2, fill=PURPLE))

    b.append(rect(40, 604, 900, 30, fill=PANEL, stroke=BORDER, rx=8, sw=1))
    b.append(txt(56, 624, "핵심: 모델은 실행하지 않는다. 모델은 \"무엇을 어떤 인자로 부를지\"만 JSON으로 알려준다.", size=11.4, fill=MUTED))

    save(os.path.join(OUT, "fig10_function_calling.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 11
def fig11():
    W, H = 1060, 626
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "ReAct vs 펑션 콜링: 같은 일, 다른 계약")
    sub(b, 40, 68, "둘 다 \"도구를 골라 호출\"한다. 차이는 호출을 어떤 형식으로 주고받는가다.")

    # left card
    b.append(rect(40, 90, 480, 300, fill=WHITE, stroke=PURPLE, rx=16, sw=1.5, shadow=True))
    b.append(rect(40, 90, 480, 5, fill=PURPLE, stroke=None, rx=2.5))
    b.append(txt(62, 126, "ReAct · 자유 텍스트", size=15.5, weight=700, fill=PURPLE))
    b.append(txt(62, 148, "모델이 정해진 키워드로 사고와 행동을 함께 쓴다", size=11.4, fill=MUTED))
    code = ['Thought: 반품 규정을 먼저 찾자.',
            'Action: search_docs',
            'Action Input: 반품 규정',
            'Observation: 반품은 7일 이내…',
            'Thought: 이제 금액을 계산하자.']
    yy = 176
    b.append(rect(58, 164, 444, 128, fill="#201F2E", stroke=None, rx=10))
    for ln in code:
        b.append(txt(74, yy + 4, ln, size=10.8, mono=True, fill="#E6E3F7"))
        yy += 21
    b.append(txt(62, 316, "+ 모델을 가리지 않는다 · 사고 과정이 그대로 보인다", size=11, fill=GREEN))
    b.append(txt(62, 340, "− 형식이 깨지면 파싱 실패, 재시도·후처리 필요", size=11, fill=RED))

    # right card
    b.append(rect(540, 90, 480, 300, fill=WHITE, stroke=BLUE, rx=16, sw=1.5, shadow=True))
    b.append(rect(540, 90, 480, 5, fill=BLUE, stroke=None, rx=2.5))
    b.append(txt(562, 126, "Function Calling · JSON 스키마", size=15.5, weight=700, fill=BLUE))
    b.append(txt(562, 148, "모델이 스키마에 맞는 JSON 인자를 만들어 준다", size=11.4, fill=MUTED))
    code2 = ['{ "name": "search_docs",',
             '  "arguments": {',
             '    "query": "반품 규정" } }',
             '→ 결과를 role="tool" 로 반환',
             '→ 모델이 최종 답변 생성']
    yy = 176
    b.append(rect(558, 164, 444, 128, fill="#0F1B33", stroke=None, rx=10))
    for ln in code2:
        b.append(txt(574, yy + 4, ln, size=10.8, mono=True, fill="#D8E4FF"))
        yy += 21
    b.append(txt(562, 316, "+ 인자 검증 · 병렬 호출 · 안정적인 파싱", size=11, fill=GREEN))
    b.append(txt(562, 340, "− 모델 지원 필요, 내부 추론은 보이지 않는다", size=11, fill=RED))

    # table
    rows = [("호출 형식", "자유 텍스트 · 정규식 파싱", "JSON 스키마 · 구조화"),
            ("실패 양상", "형식 이탈 → 파싱 실패", "타입 오류 → 검증 실패"),
            ("다중 호출", "한 번에 하나 (순차)", "여러 개 동시 (병렬)"),
            ("추론 가시성", "Thought가 그대로 노출", "내부 추론은 감춰짐")]
    ty = 414
    b.append(rect(40, ty, 980, 34, fill=INK, stroke=INK, rx=8))
    b.append(txt(60, ty + 22, "구분", size=11.4, weight=700, fill=WHITE))
    b.append(txt(300, ty + 22, "ReAct", size=11.4, weight=700, fill=WHITE))
    b.append(txt(660, ty + 22, "Function Calling", size=11.4, weight=700, fill=WHITE))
    ty += 38
    for i, (a, r1, r2) in enumerate(rows):
        b.append(rect(40, ty, 980, 38, fill=WHITE if i % 2 == 0 else "#F7F9FD", stroke=BORDER, rx=0, sw=1))
        b.append(txt(60, ty + 24, a, size=11.4, weight=600))
        b.append(txt(300, ty + 24, r1, size=11.4, fill=MUTED))
        b.append(txt(660, ty + 24, r2, size=11.4, fill=MUTED))
        ty += 38
    b.append(rect(40, 414, 980, 38 * 4 + 34, fill="none", stroke=BORDER, rx=8, sw=1.2))

    save(os.path.join(OUT, "fig11_react_vs_fc.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 12
def fig12():
    W, H = 1000, 452
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "무엇을 쓸지 고르는 기준")
    sub(b, 40, 68, "\"정답이 DB에 있나?\" → \"여러 단계가 필요한가?\" 순서로 물으면 대부분 정해진다.")

    b.append(rect(40, 150, 120, 160, fill=INK, stroke=INK, rx=12))
    b.append(txt(100, 200, "사용자", size=12.5, weight=700, fill=WHITE, anchor="middle"))
    b.append(txt(100, 220, "요청", size=12.5, weight=700, fill=WHITE, anchor="middle"))
    b.append(txt(100, 250, "분류", size=10.5, fill="#B9C1D2", anchor="middle"))

    lanes = [
        (108, "정형 데이터 조회·API 호출", "Function Calling", "blue", "주문 조회, 예약, 결제"),
        (214, "문서 검색 + 여러 단계 추론", "ReAct", "purple", "규정 문의 + 계산 + 비교"),
        (320, "문서 1회 검색으로 충분", "단순 RAG 체인", "green", "FAQ, 매뉴얼 한 줄 답변"),
    ]
    for (y, cond, rec, tone, ex) in lanes:
        b.append(arrow(162, y + 26, 196, y + 26, color="muted", sw=1.6))
        b.append(rect(200, y, 350, 56, fill=WHITE, stroke=BORDER, rx=11, sw=1.4))
        b.append(txt(216, y + 24, cond, size=12.2, weight=700))
        b.append(txt(216, y + 43, ex, size=10.8, fill=MUTED))
        b.append(arrow(554, y + 26, 596, y + 26, color=tone, sw=1.8))
        b.append(rect(600, y - 4, 360, 64, fill=LIGHTS[tone], stroke=COLORS[tone], rx=11, sw=1.5, shadow=True))
        b.append(txt(620, y + 24, rec, size=13.5, weight=700, fill=COLORS[tone]))
        b.append(txt(620, y + 45, "이 장의 3.3" if tone == "blue" else ("이 장의 3.2" if tone == "purple" else "참고: 2장"),
                     size=10.4, fill=MUTED))

    b.append(path("M 100 310 L 100 380 L 962 380", color="muted", sw=1.2, dash="4 4", marker_end=False))
    b.append(txt(120, 400, "여러 도구를 조합해야 하고, 중간 결과에 따라 다음 행동이 달라진다면 → 에이전트", size=11.6, fill=MUTED))

    save(os.path.join(OUT, "fig12_decision.svg"), W, H, b)


# ---------------------------------------------------------------- Figure 13
def fig13():
    W, H = 1000, 456
    set_canvas(W, H)
    b = []
    cap(b, 40, 42, "실습 준비: 코랩에서 5분")
    sub(b, 40, 68, "로컬 설치 없이 브라우저만 있으면 된다. API 키만 준비하면 끝.")

    steps = [("1", "노트북 열기", "colab.research.google.com"),
             ("2", "API 키 등록", "왼쪽 🔑 → OPENAI_API_KEY"),
             ("3", "패키지 설치", "pip install openai gradio"),
             ("4", "코드 실행", "셀을 위에서부터 실행"),
             ("5", "데모 공유", "launch(share=True)의 링크")]
    y = 96
    for (n, t, d) in steps:
        b.append(badge(66, y + 22, n, "blue", 12, 11.5))
        b.append(txt(90, y + 27, t, size=12.6, weight=700))
        b.append(txt(90, y + 46, d, size=10.6, mono=True, fill=MUTED))
        if n != "5":
            b.append(path(f"M 66 {y+36} L 66 {y+58}", color="muted", sw=1.2, marker_end=False))
        y += 62

    b.append(rect(380, 90, 580, 210, fill="#20232B", stroke=None, rx=14))
    tree = ["content/", "├── data/", "│   ├── docs.json          # 사내 문서 12건",
            "│   └── orders.csv         # 주문 8건 (가상 DB)", "├── react_agent.py",
            "└── app.py"]
    yy = 122
    for i, ln in enumerate(tree):
        b.append(txt(404, yy, ln, size=11, mono=True, fill="#E8EAF0" if i else "#8FD3B6"))
        yy += 22

    b.append(rect(380, 320, 580, 110, fill=AMBER_L, stroke=AMBER, rx=12, sw=1.4))
    b.append(txt(400, 346, "주의: API 키는 코드에 쓰지 않는다", size=12, weight=700, fill=AMBER))
    b.append(para(400, 368, ["from google.colab import userdata",
                             "client = OpenAI(api_key=userdata.get(\"OPENAI_API_KEY\"))"],
                  size=10.6, lh=17, mono=True, fill=INK))
    b.append(txt(400, 414, "노트북을 공유해도 키는 함께 가지 않는다.", size=10.4, fill=MUTED))

    save(os.path.join(OUT, "fig13_colab_setup.svg"), W, H, b)


fig10(); fig11(); fig12(); fig13()
