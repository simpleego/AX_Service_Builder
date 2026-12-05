# -*- coding: utf-8 -*-
"""Run nuri_agent.py against a fake OpenAI client to verify the loops."""
import os, sys, json, math, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))

os.environ["OPENAI_API_KEY"] = "sk-test"
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "code"))

import numpy as np


def fake_vec(text, dim=256):
    v = np.zeros(dim, dtype="float32")
    t = "".join(ch for ch in text if not ch.isspace())
    for i in range(len(t) - 1):
        h = hash(t[i:i + 2]) % dim
        v[h] += 1.0
    for ch in t:
        v[hash(ch) % dim] += 0.4
    n = np.linalg.norm(v)
    return (v / n).tolist() if n else v.tolist()


class FakeEmbeddings:
    def create(self, model, input):
        texts = input if isinstance(input, list) else [input]
        return types.SimpleNamespace(data=[types.SimpleNamespace(embedding=fake_vec(t)) for t in texts])


class FakeCompletions:
    def __init__(self):
        self.calls = 0
        self.mode = "react"

    def create(self, **kw):
        self.calls += 1
        if self.mode == "react":
            script = [
                "Thought: 반품 기간을 먼저 확인해야 한다.\nAction: search_docs\nAction Input: 반품 기간",
                "Thought: 기간을 알았다. 이제 금액을 계산하자.\nAction: calculate\nAction Input: 30000 * 2",
                "Thought: 답을 알겠습니다.\nFinal Answer: 수령 후 7일 이내입니다[D01]. 2개 구매 시 60,000원이며 배송비는 무료입니다[D04].",
            ]
            text = script[min(self.calls - 1, 2)]
            msg = types.SimpleNamespace(content=text, tool_calls=None)
        else:
            if self.calls == 1:
                tc = types.SimpleNamespace(
                    id="call_1", type="function",
                    function=types.SimpleNamespace(name="lookup_order", arguments='{"order_id": "O-1005"}'))
                msg = types.SimpleNamespace(content=None, tool_calls=[tc])
            elif self.calls == 2:
                tc = types.SimpleNamespace(
                    id="call_2", type="function",
                    function=types.SimpleNamespace(name="calculate", arguments='{"expression": "89000"}'))
                msg = types.SimpleNamespace(content=None, tool_calls=[tc])
            else:
                msg = types.SimpleNamespace(content="O-1005는 반품접수 상태이며 89,000원이 환불됩니다.", tool_calls=None)
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg, finish_reason="stop")],
                                     usage=types.SimpleNamespace(total_tokens=100))


fake = types.SimpleNamespace(embeddings=FakeEmbeddings(), chat=types.SimpleNamespace(completions=FakeCompletions()))

import openai
openai.OpenAI = lambda *a, **k: fake

import nuri_agent as A
print("\n--- store shape", A.store.mat.shape)

hits = A.store.search("반품 며칠", k=3)
print("--- search:", [(d["id"], round(s, 3)) for d, s in hits])
assert hits[0][0]["id"] == "D01", hits
print("--- parse ok:", A.parse_react("Thought: t\nAction: search_docs\nAction Input: 반품 규정"))
print("--- calc:", A.execute_tool("calculate", "30000 * 2"))
print("--- bad tool:", A.execute_tool("nope", "x"))
print("--- bad calc:", A.execute_tool("calculate", "__import__('os')"))

fake.chat.completions.mode = "react"
fake.chat.completions.calls = 0
ans, trace = A.run_react("반품은 며칠? 3만원 2개면?", verbose=False)
print("REACT:", ans)
assert "7일" in ans and len(trace) == 3, trace

fake.chat.completions.mode = "fc"
fake.chat.completions.calls = 0
ans2, trace2 = A.run_fc("O-1005 반품되나요?", verbose=False)
print("FC:", ans2, trace2)
assert "O-1005" in ans2
print("\nALL OK")
