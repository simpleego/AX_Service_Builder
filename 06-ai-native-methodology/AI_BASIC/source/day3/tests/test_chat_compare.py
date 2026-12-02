import json

import pytest

import llm_client
from chat_compare import DualChat


@pytest.fixture
def mock_mode(monkeypatch):
    """이 fixture를 쓰는 테스트는 실제 API 대신 MOCK 응답을 사용한다."""
    monkeypatch.setenv("MOCK_MODE", "1")


def test_send_returns_both_answers(mock_mode):
    chat = DualChat()
    results = chat.send("안녕?")
    assert set(results) == {"claude", "gpt"}
    assert "[MOCK claude]" in results["claude"]["answer"]
    assert "[MOCK gpt]" in results["gpt"]["answer"]


def test_history_grows_each_turn(mock_mode):
    chat = DualChat()
    chat.send("첫 질문")
    chat.send("두 번째 질문")
    assert chat.turns() == 2
    assert len(chat.histories["claude"]) == 4   # user, assistant, user, assistant
    assert chat.histories["gpt"][-2] == {"role": "user", "content": "두 번째 질문"}


def test_reset_clears_history(mock_mode):
    chat = DualChat()
    chat.send("질문")
    chat.reset()
    assert chat.turns() == 0


def test_empty_message_is_rejected(mock_mode):
    with pytest.raises(ValueError):
        DualChat().send("   ")


def test_failed_call_rolls_back_history(monkeypatch):
    def broken_chat(provider, messages, system=""):
        raise ConnectionError("네트워크 오류")

    monkeypatch.setattr(llm_client, "chat", broken_chat)
    chat = DualChat()
    with pytest.raises(ConnectionError):
        chat.send("질문")
    assert chat.histories["claude"] == []   # 실패한 질문이 기록에 남지 않아야 함


def test_save_writes_json(mock_mode, tmp_path):
    chat = DualChat()
    chat.send("저장 테스트")
    out = tmp_path / "history.json"
    chat.save(str(out))
    saved = json.loads(out.read_text(encoding="utf-8"))
    assert saved["claude"][0]["content"] == "저장 테스트"
