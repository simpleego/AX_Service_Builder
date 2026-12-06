"""
smolagents 강의 실습 공용 헬퍼 (Colab / 로컬 공용)
=================================================
- API 키가 있으면 진짜 LLM(smolagents Model)을, 없으면 '대본 모델(ScriptedModel)'을 돌려줍니다.
- 대본 모델은 정해진 코드/도구호출을 순서대로 흉내 내는 모델로,
  에이전트 루프(Thought → Code → Observation → ...)를 키 없이 관찰하기 위한 장치입니다.
"""

from __future__ import annotations

import os
import time

import matplotlib
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from smolagents import (
    ChatMessage,
    CodeAgent,
    MessageRole,
    Model,
    ToolCallingAgent,
)

# ---------------------------------------------------------------------------
# 0. 한글 폰트 (Colab에는 기본적으로 한글 폰트가 없습니다)
# ---------------------------------------------------------------------------

_NANUM_URL = "https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/nanumgothic/NanumGothic-Regular.ttf"
KO_FONT = None


def setup_korean_font() -> str | None:
    """설치된 한글 폰트를 찾고, 없으면 나눔고딕을 내려받아 등록합니다."""
    global KO_FONT
    if KO_FONT:
        return KO_FONT
    installed = {f.name for f in fm.fontManager.ttflist}
    for name in ["NanumGothic", "Malgun Gothic", "AppleGothic", "Noto Sans CJK KR", "Noto Sans KR"]:
        if name in installed:
            plt.rcParams["font.family"] = name
            plt.rcParams["axes.unicode_minus"] = False
            KO_FONT = name
            return KO_FONT
    try:
        import urllib.request
        from pathlib import Path

        path = Path.home() / ".fonts" / "NanumGothic-Regular.ttf"
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            urllib.request.urlretrieve(_NANUM_URL, path)
        fm.fontManager.addfont(str(path))
        plt.rcParams["font.family"] = "NanumGothic"
        plt.rcParams["axes.unicode_minus"] = False
        KO_FONT = "NanumGothic"
    except Exception as e:  # 네트워크가 막힌 환경
        print(f"[알림] 한글 폰트를 준비하지 못했습니다({e}). 그림 라벨은 영어로 표시됩니다.")
        KO_FONT = None
    return KO_FONT


def T(ko: str, en: str) -> str:
    """한글 폰트가 있으면 한글, 없으면 영어 라벨."""
    return ko if KO_FONT else en


setup_korean_font()


# ---------------------------------------------------------------------------
# 1. 키 불러오기 (Colab Secrets → 환경변수 순서)
# ---------------------------------------------------------------------------


def get_secret(name: str, default: str | None = None) -> str | None:
    """Colab Secrets(열쇠 아이콘) → os.environ 순서로 값을 찾습니다."""
    try:  # Colab에서만 존재
        from google.colab import userdata  # type: ignore

        value = userdata.get(name)
        if value:
            return value
    except Exception:
        pass
    return os.getenv(name, default)


HF_TOKEN = get_secret("HF_TOKEN")
OPENAI_API_KEY = get_secret("OPENAI_API_KEY")

#: 실제 LLM을 쓸 수 있는 상태인가?
USE_REAL_LLM = bool(HF_TOKEN or OPENAI_API_KEY)


# ---------------------------------------------------------------------------
# 2. 대본 모델 (키 없이 루프를 관찰하기 위한 장치)
# ---------------------------------------------------------------------------


class ScriptedCodeModel(Model):
    """미리 정해진 Python 코드를 순서대로 뱉는 가짜 모델 (CodeAgent용)."""

    def __init__(self, script: list[str], model_id: str = "scripted-code-model"):
        super().__init__(model_id=model_id)
        self.script = list(script)
        self.calls = 0  # 모델이 몇 번 호출되었는지 = 스텝 수

    def generate(self, messages, **kwargs) -> ChatMessage:
        code = self.script[min(self.calls, len(self.script) - 1)]
        self.calls += 1
        return ChatMessage(
            role=MessageRole.ASSISTANT,
            content=f"```py\n{code}\n```",
        )


class ScriptedToolModel(Model):
    """미리 정해진 JSON 도구 호출을 순서대로 뱉는 가짜 모델 (ToolCallingAgent용)."""

    def __init__(self, script: list[tuple[str, dict]], model_id: str = "scripted-tool-model"):
        super().__init__(model_id=model_id)
        self.script = list(script)
        self.calls = 0

    def generate(self, messages, **kwargs) -> ChatMessage:
        name, args = self.script[min(self.calls, len(self.script) - 1)]
        self.calls += 1
        return ChatMessage(
            role=MessageRole.ASSISTANT,
            content="",
            tool_calls=[
                {
                    "function": {"name": name, "arguments": args},
                    "id": f"call_{self.calls}",
                    "type": "function",
                }
            ],
        )


def make_model(script: list[str] | None = None, verbose: bool = True) -> Model:
    """실행 환경에 맞는 모델을 돌려줍니다.

    - HF_TOKEN 있음 → InferenceClientModel (허깅페이스 Inference Providers, 무료 크레딧)
    - OPENAI_API_KEY 있음 → OpenAIModel (pip install 'smolagents[openai]' 필요)
    - 둘 다 없음 → ScriptedCodeModel(script)
    """
    if HF_TOKEN:
        from smolagents import InferenceClientModel

        if verbose:
            print("모델: InferenceClientModel (Hugging Face Inference Providers)")
        return InferenceClientModel(token=HF_TOKEN)

    if OPENAI_API_KEY:
        from smolagents import OpenAIModel

        if verbose:
            print("모델: OpenAIModel(gpt-4o-mini)")
        return OpenAIModel(model_id="gpt-4o-mini", api_key=OPENAI_API_KEY)

    if verbose:
        print("모델: ScriptedCodeModel (API 키 없음 → 대본 모델로 실행합니다)")
    if not script:
        raise ValueError("키가 없을 때는 script=[...] 로 대본을 넘겨주세요.")
    return ScriptedCodeModel(script)


# ---------------------------------------------------------------------------
# 3. 실행 흔적 보기
# ---------------------------------------------------------------------------


def steps_table(agent) -> "pd.DataFrame":
    """agent.memory.steps 를 읽기 좋은 표로 변환합니다."""
    import pandas as pd

    rows = []
    for step in agent.memory.steps:
        kind = type(step).__name__
        row = {"step": getattr(step, "step_number", None), "type": kind}
        if kind == "ActionStep":
            row["code_or_call"] = (step.code_action or "")[:120]
            row["observation"] = (step.observations or "")[:120]
            dur = getattr(step.timing, "duration", None) if step.timing else None
            row["seconds"] = round(dur, 3) if dur else None
            row["final"] = step.is_final_answer
        elif kind == "PlanningStep":
            row["code_or_call"] = (step.plan or "")[:120]
        else:  # TaskStep / SystemPromptStep
            row["code_or_call"] = str(step.task)[:120] if hasattr(step, "task") else ""
        rows.append(row)
    return pd.DataFrame(rows)


def print_trace(agent) -> None:
    """스텝별 코드와 관찰 결과를 사람이 읽는 형태로 출력합니다."""
    for step in agent.memory.steps:
        name = type(step).__name__
        if name == "SystemPromptStep":
            continue
        if name == "TaskStep":
            print("=" * 70)
            print(f"[TASK] {step.task}")
            continue
        if name == "PlanningStep":
            print("-" * 70)
            print(f"[PLAN] {step.plan[:400]}")
            continue
        print("-" * 70)
        print(f"[STEP {step.step_number}] 코드:\n{step.code_action}")
        print(f"[STEP {step.step_number}] 관찰: {step.observations}")
        if step.is_final_answer:
            print(f"[FINAL] {step.action_output}")


# ---------------------------------------------------------------------------
# 4. 그림 (Colab에서 바로 보이도록 matplotlib 사용)
# ---------------------------------------------------------------------------


def _box(ax, x, y, w, h, text, fc="#EEF4FF", ec="#3B6FD4", fs=10, weight="normal"):
    ax.add_patch(
        FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.02,rounding_size=0.08",
            linewidth=1.6, facecolor=fc, edgecolor=ec,
        )
    )
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, weight=weight, wrap=True)


def _arrow(ax, xy1, xy2, color="#3B6FD4", style="-|>", rad=0.0, ls="-"):
    ax.add_patch(
        FancyArrowPatch(
            xy1, xy2, arrowstyle=style, mutation_scale=14,
            linewidth=1.6, color=color, connectionstyle=f"arc3,rad={rad}", linestyle=ls,
        )
    )


def draw_agent_loop(save_path: str | None = None):
    """CodeAgent의 한 스텝이 도는 구조를 그림으로 그립니다."""
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.set_xlim(0, 10); ax.set_ylim(0, 5); ax.axis("off")

    _box(ax, 0.2, 2.0, 1.6, 1.2, T("Task\n(사용자 요청)", "Task\n(user request)"), "#FFF6E5", "#E0A030")
    _box(ax, 2.3, 3.0, 2.2, 1.2, T("LLM\n생각 + 코드", "LLM\nThought + Code"), "#EAF2FF", "#3B6FD4")
    _box(ax, 5.0, 3.0, 2.2, 1.2, T("Python 실행기\n(Executor)", "Python\nExecutor"), "#EAF7EE", "#3BA55D")
    _box(ax, 5.0, 0.9, 2.2, 1.2, T("관찰 결과\n(변수·출력·오류)", "Observation\n(vars, logs, errors)"), "#F3F0FF", "#7A5AF8")
    _box(ax, 7.9, 2.0, 1.9, 1.2, T("final_answer()\n→ 종료", "final_answer()\n→ stop"), "#FFECEC", "#D64545")

    _arrow(ax, (1.8, 2.6), (2.3, 3.4))
    _arrow(ax, (4.5, 3.6), (5.0, 3.6))
    _arrow(ax, (6.1, 3.0), (6.1, 2.1))
    _arrow(ax, (5.0, 1.5), (3.4, 3.0), rad=0.25)
    _arrow(ax, (7.2, 3.3), (7.9, 2.8), color="#D64545")
    ax.text(3.9, 1.55, T("다음 스텝 (기억에 누적)", "next step (appended to memory)"), fontsize=9, color="#7A5AF8")
    ax.text(0.2, 0.2, T("핵심: 코드 한 덩어리가 '생각 + 도구호출 + 중간계산'을 동시에 수행",
                        "Key: one code block does thinking + tool calls + intermediate math"),
            fontsize=9, color="#555")
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=160, bbox_inches="tight")
    plt.show()


def plot_timeline(agent):
    """스텝별 소요 시간을 간트 차트로 보여줍니다."""
    steps = [s for s in agent.memory.steps if type(s).__name__ == "ActionStep"]
    labels = [f"step {s.step_number}" for s in steps]
    durations = [(s.timing.duration if s.timing else 0) for s in steps]

    fig, ax = plt.subplots(figsize=(8, 0.5 * len(steps) + 1.2))
    ax.barh(labels, durations, color="#3B6FD4")
    ax.invert_yaxis()
    ax.set_xlabel(T("소요 시간 (초)", "seconds"))
    ax.set_title(T("에이전트 스텝 타임라인", "Agent step timeline"))
    for i, d in enumerate(durations):
        ax.text(d, i, f" {d:.2f}s", va="center", fontsize=9)
    plt.tight_layout()
    plt.show()


def plot_paradigm_compare(code_metrics: dict, tool_metrics: dict):
    """CodeAgent vs ToolCallingAgent 비교 막대그래프."""
    keys = ["model_calls", "tool_calls", "seconds"]
    labels = [T("LLM 호출 수", "LLM calls"), T("도구 호출 수", "tool calls"), T("소요 시간(초)", "seconds")]

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
    for ax, k, lab in zip(axes, keys, labels):
        vals = [code_metrics[k], tool_metrics[k]]
        bars = ax.bar(["CodeAgent", "ToolCalling"], vals, color=["#3B6FD4", "#E0A030"])
        ax.set_title(lab)
        ax.bar_label(bars, fmt="%.2f" if k == "seconds" else "%d")
        ax.margins(y=0.25)
    plt.tight_layout()
    plt.show()


def draw_hierarchy(save_path: str | None = None):
    """관리자(manager) → 부하 에이전트 → 도구 구조를 그립니다."""
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")

    _box(ax, 3.3, 4.6, 3.4, 1.0, T("관리자 에이전트\n(계획·위임·종합)", "Manager agent\n(plan, delegate, merge)"),
         "#EAF2FF", "#3B6FD4", fs=11, weight="bold")

    _box(ax, 0.4, 2.3, 2.6, 1.2, T("리서치 에이전트\n(검색·요약)", "Research agent\n(search, summarize)"), "#FFF6E5", "#E0A030")
    _box(ax, 3.7, 2.3, 2.6, 1.2, T("분석 에이전트\n(계산·검증)", "Analysis agent\n(compute, verify)"), "#EAF7EE", "#3BA55D")
    _box(ax, 7.0, 2.3, 2.6, 1.2, T("작성 에이전트\n(보고서)", "Writing agent\n(report)"), "#F3F0FF", "#7A5AF8")

    for x in (1.7, 5.0, 8.3):
        _arrow(ax, (5.0, 4.6), (x, 3.5), rad=-0.05)

    tools = T("도구: search_docs / calc_revenue", "tools: search_docs / calc_revenue")
    ax.text(5.0, 1.6, tools, ha="center", fontsize=9, color="#555")
    _arrow(ax, (1.7, 2.3), (4.2, 1.75), rad=0.1, ls=":")
    _arrow(ax, (5.0, 2.3), (5.0, 1.8), ls=":")
    _arrow(ax, (8.3, 2.3), (5.8, 1.75), rad=-0.1, ls=":")

    ax.text(5.0, 0.7, T("각 에이전트는 자기 도구·기억을 가진 독립 실행 단위",
                        "each agent has its own tools and memory"),
            ha="center", fontsize=9, color="#7A5AF8")
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=160, bbox_inches="tight")
    plt.show()
