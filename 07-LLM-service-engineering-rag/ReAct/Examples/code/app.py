# -*- coding: utf-8 -*-
"""app.py — ReAct / 펑션 콜링 두 에이전트를 한 화면에서 비교하는 데모.

실행:
    export OPENAI_API_KEY=sk-...
    python app.py
"""
import json

import gradio as gr

from nuri_agent import run_fc, run_react

RUNNERS = {"ReAct": run_react, "Function Calling": run_fc}


def trace_to_md(trace):
    rows = ["| # | 단계 | 도구 | 관찰 (앞부분) |", "|---|---|---|---|"]
    for i, t in enumerate(trace, 1):
        if t.get("type") in ("final", "format_error"):
            step = "Final Answer" if t["type"] == "final" else "형식 오류 → 재시도"
            tool, obs = "-", t.get("text", "")
        else:
            step = "Action" if t.get("type") == "tool" else "tool_call"
            raw = t.get("input", "")
            if isinstance(raw, dict):
                raw = json.dumps(raw, ensure_ascii=False)
            tool = f"{t.get('tool', '')}({raw})"
            obs = t.get("observation", "")
        obs = str(obs).replace("|", "/").replace("\n", " ")[:70]
        rows.append(f"| {i} | {step} | `{tool}` | {obs} |")
    return "\n".join(rows)


def respond(message, history, mode):
    history = (history or []) + [{"role": "user", "content": message}]
    answer, trace = RUNNERS[mode](message, verbose=False)
    history = history + [{"role": "assistant", "content": answer}]
    return history, trace_to_md(trace)


with gr.Blocks(title="누리테크 에이전트 비교") as demo:
    gr.Markdown(
        "### 누리테크 사내 도우미\n"
        "같은 질문을 두 방식으로 던져 보고, 오른쪽 트레이스에서 차이를 확인하세요."
    )
    with gr.Row():
        with gr.Column(scale=3):
            mode = gr.Radio(list(RUNNERS), value="ReAct", label="에이전트 방식")
            chatbot = gr.Chatbot(height=380, label="대화")
            msg = gr.Textbox(label="질문", placeholder="예: O-1005 주문 지금 반품할 수 있나요?")
            with gr.Row():
                send = gr.Button("보내기", variant="primary")
                clear = gr.Button("지우기")
        with gr.Column(scale=2):
            trace_box = gr.Markdown("실행 트레이스가 여기에 표시됩니다.")

    send.click(respond, [msg, chatbot, mode], [chatbot, trace_box]).then(lambda: "", None, msg)
    msg.submit(respond, [msg, chatbot, mode], [chatbot, trace_box]).then(lambda: "", None, msg)
    clear.click(lambda: ([], "실행 트레이스가 여기에 표시됩니다."), None, [chatbot, trace_box])

if __name__ == "__main__":
    demo.launch()
