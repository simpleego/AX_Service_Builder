import json

import pytest

import llm_client
import reviewer


def test_build_prompt_adds_line_numbers():
    prompt = reviewer.build_prompt("a = 1\nb = 2", "x.py")
    assert "  1 | a = 1" in prompt
    assert "  2 | b = 2" in prompt
    assert "x.py" in prompt


def test_parse_review_clamps_score():
    text = json.dumps({"summary": "ok", "score": 150, "issues": []})
    assert reviewer.parse_review(text)["score"] == 100


def test_parse_review_rejects_missing_key():
    with pytest.raises(ValueError):
        reviewer.parse_review(json.dumps({"summary": "ok"}))


def test_parse_review_rejects_broken_json():
    with pytest.raises(json.JSONDecodeError):
        reviewer.parse_review("이건 JSON이 아닙니다")


def test_review_code_with_fake_llm(monkeypatch):
    """LLM 호출을 가짜 함수로 바꿔서, 리뷰어의 '나머지 로직'만 테스트한다."""
    fake_answer = json.dumps({
        "summary": "0으로 나누기 위험",
        "score": 60,
        "issues": [{"line": 2, "severity": "high",
                    "problem": "빈 리스트면 ZeroDivisionError",
                    "suggestion": "빈 리스트를 먼저 검사"}],
    })

    def fake_ask(provider, prompt, system="", json_schema=None):
        assert json_schema is reviewer.REVIEW_SCHEMA   # 스키마를 제대로 넘겼는지 확인
        return fake_answer

    monkeypatch.setattr(llm_client, "ask", fake_ask)

    review = reviewer.review_code("def f(x):\n    return 1 / len(x)", "f.py", "claude")
    assert review["provider"] == "claude"
    assert review["score"] == 60
    assert reviewer.count_high([review]) == 1


def test_mock_mode_returns_schema_shaped_json(monkeypatch):
    monkeypatch.setenv("MOCK_MODE", "1")
    review = reviewer.review_code("x = 1", "x.py", "gpt")
    assert review["issues"] == []
    assert review["summary"] == "[MOCK]"
