"""nuri_agent.py — 3장 실습 모듈 (노트북 코드에서 자동 생성).

코랩 없이 로컬에서 실행할 때 사용합니다.
    export OPENAI_API_KEY=sk-...
    python nuri_agent.py "반품 며칠 이내인가요?"
"""

# ------------------------------------------------------------------
import os, json, re, ast, csv, inspect
import numpy as np
from openai import OpenAI

# 코랩: 왼쪽 🔑(Secrets)에 OPENAI_API_KEY 를 저장하면 아래 코드가 자동으로 읽습니다.
try:
    from google.colab import userdata
    os.environ["OPENAI_API_KEY"] = userdata.get("OPENAI_API_KEY")
except Exception:
    pass  # 로컬에서는 export OPENAI_API_KEY=... 로 설정

MODEL = "gpt-4.1-mini"            # 더 큰 모델로 바꿔도 코드는 그대로 동작합니다
EMBED_MODEL = "text-embedding-3-small"
client = OpenAI()
print("준비 완료:", MODEL)

# ------------------------------------------------------------------
os.makedirs("data", exist_ok=True)

DOCS = [
    {"id": "D01", "title": "반품 규정", "category": "정책",
     "text": "반품은 상품 수령 후 7일 이내에 신청할 수 있습니다. 단순 변심인 경우 왕복 배송비 5,000원을 고객이 부담하고, 상품 하자나 오배송인 경우 누리테크가 부담합니다. 개봉 후 사용 흔적이 있거나 주문 제작된 상품은 반품이 제한됩니다."},
    {"id": "D02", "title": "교환 규정", "category": "정책",
     "text": "교환은 수령 후 14일 이내에 신청할 수 있으며, 동일 상품의 색상과 사이즈 교환만 가능합니다. 교환할 재고가 없으면 반품 후 재주문으로 처리됩니다."},
    {"id": "D03", "title": "배송 정책", "category": "물류",
     "text": "평일 오후 2시 이전 결제 건은 당일 출고되고, 이후 결제 건은 다음 영업일에 출고됩니다. 제주와 도서산간 지역은 1~2일이 추가로 소요됩니다."},
    {"id": "D04", "title": "배송비 정책", "category": "물류",
     "text": "결제 금액이 30,000원 이상이면 배송비가 무료이고, 30,000원 미만이면 3,000원이 부과됩니다. 제주 및 도서산간은 3,000원이 추가됩니다."},
    {"id": "D05", "title": "회원 등급", "category": "멤버십",
     "text": "최근 12개월 누적 구매액이 20만원 이상이면 실버, 50만원 이상이면 골드, 100만원 이상이면 VIP 등급이 됩니다. 등급은 매월 1일에 갱신됩니다."},
    {"id": "D06", "title": "적립금 정책", "category": "멤버십",
     "text": "구매 확정 후 7일이 지나면 결제 금액의 1%가 적립됩니다. 적립금의 유효기간은 지급일로부터 1년이며 1,000원 단위로 사용할 수 있습니다."},
    {"id": "D07", "title": "A/S 및 보증", "category": "정책",
     "text": "전자제품의 무상 보증 기간은 구매일로부터 1년입니다. 보증 기간 내 제품 하자는 무상 수리하며, 고객 과실로 인한 손상은 유상으로 처리됩니다."},
    {"id": "D08", "title": "구독 요금제", "category": "요금",
     "text": "베이직은 월 9,900원, 프로는 월 19,900원, 팀은 월 49,000원입니다. 연간 결제 시 2개월분을 할인하고, 요금제 변경은 다음 결제일부터 적용됩니다."},
    {"id": "D09", "title": "API 사용 안내", "category": "개발",
     "text": "누리테크 오픈 API는 REST 방식이며 초당 10회까지 호출할 수 있습니다. API 키는 마이페이지에서 발급하고, 키가 유출되면 즉시 재발급해야 합니다."},
    {"id": "D10", "title": "개인정보 처리방침", "category": "법무",
     "text": "이름, 연락처, 배송지를 수집하며 보유 기간은 회원 탈퇴 후 5년입니다. 수집 목적은 주문 처리와 고객 응대이며 제3자에게 판매하지 않습니다."},
    {"id": "D11", "title": "연차 휴가 규정", "category": "인사",
     "text": "입사 1년 미만 직원은 매월 1일의 연차가 발생하고, 1년 이상 직원은 15일이 부여됩니다. 3년 이상 근속 시 2년마다 1일이 추가됩니다."},
    {"id": "D12", "title": "재택근무 규정", "category": "인사",
     "text": "재택근무는 주 2회까지 가능하며, 전일 18시까지 팀장의 승인을 받아야 합니다. 고객 응대가 많은 주간에는 사무실 근무를 원칙으로 합니다."},
]

with open("data/docs.json", "w", encoding="utf-8") as f:
    json.dump(DOCS, f, ensure_ascii=False, indent=2)

ORDERS = [
    {"order_id": "O-1001", "customer": "김하늘", "product": "무선이어폰", "qty": 1, "unit_price": 59000,
     "status": "배송완료", "ordered_at": "2026-11-20", "delivered_at": "2026-11-22"},
    {"order_id": "O-1002", "customer": "이준호", "product": "노트북거치대", "qty": 2, "unit_price": 25000,
     "status": "배송중", "ordered_at": "2026-11-28", "delivered_at": ""},
    {"order_id": "O-1003", "customer": "박서연", "product": "스마트워치", "qty": 1, "unit_price": 139000,
     "status": "배송완료", "ordered_at": "2026-11-10", "delivered_at": "2026-11-12"},
    {"order_id": "O-1004", "customer": "최민지", "product": "USB허브", "qty": 3, "unit_price": 18000,
     "status": "결제완료", "ordered_at": "2026-12-03", "delivered_at": ""},
    {"order_id": "O-1005", "customer": "정도윤", "product": "기계식키보드", "qty": 1, "unit_price": 89000,
     "status": "반품접수", "ordered_at": "2026-11-15", "delivered_at": "2026-11-17"},
    {"order_id": "O-1006", "customer": "강예린", "product": "모니터암", "qty": 1, "unit_price": 45000,
     "status": "배송완료", "ordered_at": "2026-11-25", "delivered_at": "2026-11-27"},
    {"order_id": "O-1007", "customer": "윤지훈", "product": "무선마우스", "qty": 2, "unit_price": 32000,
     "status": "배송완료", "ordered_at": "2026-11-05", "delivered_at": "2026-11-07"},
    {"order_id": "O-1008", "customer": "임다은", "product": "노트북파우치", "qty": 1, "unit_price": 27000,
     "status": "배송중", "ordered_at": "2026-12-01", "delivered_at": ""},
]

with open("data/orders.csv", "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(ORDERS[0]))
    writer.writeheader()
    writer.writerows(ORDERS)

print(f"문서 {len(DOCS)}건, 주문 {len(ORDERS)}건 준비 완료")

# ------------------------------------------------------------------
def embed(texts):
    """문장 리스트 -> L2 정규화된 벡터 행렬 (n, 1536)"""
    if isinstance(texts, str):
        texts = [texts]
    resp = client.embeddings.create(model=EMBED_MODEL, input=texts)
    vecs = np.array([d.embedding for d in resp.data], dtype="float32")
    return vecs / np.linalg.norm(vecs, axis=1, keepdims=True)


class VectorStore:
    """아주 작은 벡터 저장소. add() 로 넣고 search() 로 꺼낸다."""

    def __init__(self):
        self.docs = []
        self.mat = None

    def add(self, docs):
        self.docs = docs
        # 제목까지 함께 임베딩하면 "반품" 같은 단어 매칭이 좋아집니다.
        self.mat = embed([d["title"] + "\n" + d["text"] for d in docs])

    def search(self, query, k=3):
        q = embed(query)[0]
        scores = self.mat @ q                       # 정규화했으므로 내적 = 코사인 유사도
        order = scores.argsort()[::-1][:k]
        return [(self.docs[i], float(scores[i])) for i in order]


with open("data/docs.json", encoding="utf-8") as f:
    store = VectorStore()
    store.add(json.load(f))

print("인덱싱 완료:", store.mat.shape)

# ------------------------------------------------------------------
for d, s in store.search("반품 며칠 이내", k=3):
    print(f"{s:.3f}  [{d['id']}] {d['title']}")

# ------------------------------------------------------------------
def search_docs(query: str, k: int = 3) -> str:
    """사내 문서에서 query와 관련된 내용을 검색합니다."""
    hits = store.search(query, k=int(k))
    return "\n\n".join(f"[{d['id']}] {d['title']}\n{d['text']}" for d, s in hits)


def lookup_order(order_id: str) -> str:
    """주문번호로 주문 상세를 조회합니다. 예: O-1004"""
    oid = order_id.strip().upper()
    with open("data/orders.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["order_id"] == oid:
                return json.dumps(row, ensure_ascii=False)
    return f"주문 {oid}를 찾을 수 없습니다."


def calculate(expression: str) -> str:
    """사칙연산을 계산합니다. 예: 30000 * 2"""
    node = ast.parse(expression, mode="eval")
    allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant,
               ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Mod,
               ast.USub, ast.UAdd, ast.FloorDiv)
    for n in ast.walk(node):
        if not isinstance(n, allowed):
            raise ValueError("허용되지 않은 식입니다")
    return str(eval(compile(node, "<calc>", "eval")))


def get_today() -> str:
    """오늘 날짜를 YYYY-MM-DD 형식으로 반환합니다."""
    import datetime as dt
    return dt.date.today().isoformat()


TOOLS = {
    "search_docs": search_docs,
    "lookup_order": lookup_order,
    "calculate": calculate,
    "get_today": get_today,
}


def execute_tool(name, raw_input):
    """도구 이름 + 인자 문자열을 받아 실행하고, 결과를 문자열로 돌려준다."""
    fn = TOOLS.get(name)
    if fn is None:
        return f"오류: 등록되지 않은 도구 '{name}'. 사용 가능: {', '.join(TOOLS)}"

    raw = str(raw_input).strip().strip('"').strip("`")

    args = None
    if raw.startswith("{"):
        try:
            args = json.loads(raw)
        except json.JSONDecodeError:
            args = None
    if args is None:                    # "반품 규정" 처럼 값만 온 경우
        first = list(inspect.signature(fn).parameters)[0]
        args = {first: raw}

    try:
        return str(fn(**args))
    except Exception as e:
        return f"오류: {type(e).__name__}: {e}"


print(execute_tool("calculate", "30000 * 2"))
print(execute_tool("lookup_order", '{"order_id": "O-1005"}')[:120])

# ------------------------------------------------------------------
SYSTEM_PROMPT = """당신은 누리테크의 사내 도우미입니다. 주어진 도구로 확인한 사실만 답합니다.

사용 가능한 도구:
- search_docs(query: str) : 사내 규정과 매뉴얼을 검색합니다.
- lookup_order(order_id: str) : 주문번호로 주문 상세를 조회합니다. 예) O-1004
- calculate(expression: str) : 사칙연산을 계산합니다. 예) 30000 * 2
- get_today() : 오늘 날짜를 반환합니다.

반드시 아래 형식만 사용하세요.

Thought: 무엇을 해야 하는지 한 문장으로 적습니다.
Action: 도구 이름
Action Input: 도구에 넘길 값

충분한 정보를 얻었으면 아래 형식으로 끝냅니다.
Thought: 답을 알겠습니다.
Final Answer: 사용자에게 보여줄 최종 답변 (근거가 된 문서 id를 함께 표기)

규칙
1. 한 번에 도구 하나만 호출합니다.
2. Action Input에는 값만 씁니다.
3. 문서에 없는 내용은 추측하지 말고 확인할 수 없다고 답합니다.
"""

print(SYSTEM_PROMPT[:200], "...")

# ------------------------------------------------------------------
def render_prompt(question, scratchpad=""):
    """ReAct 원논문 형식의 한 덩어리 프롬프트를 만듭니다."""
    text = f"Question: {question}\n"
    if scratchpad:
        text += scratchpad.rstrip() + "\n"
    return text + "Thought:"


def parse_react(text):
    """LLM 출력에서 Thought / Action / Action Input / Final Answer를 꺼냅니다."""
    out = {"thought": "", "action": None, "action_input": None, "final": None}

    # Final Answer가 있으면 그것으로 끝난다 (본문에 여러 줄이 올 수 있어 DOTALL)
    m = re.search(r"Final\s*Answer\s*:\s*(.+)", text, re.S)
    if m:
        out["final"] = m.group(1).strip()
        return out

    m = re.search(r"Thought\s*:\s*(.*?)(?=\n\s*(?:Action|Final)\s*:|$)", text, re.S)
    if m:
        out["thought"] = m.group(1).strip()

    m = re.search(r"Action\s*:\s*([A-Za-z_][A-Za-z0-9_]*)", text)
    if m:
        out["action"] = m.group(1)

    m = re.search(r"Action\s*Input\s*:\s*(.+)", text)
    if m:
        out["action_input"] = m.group(1).strip()

    return out


sample = """Thought: 반품 기간을 먼저 확인해야 한다.
Action: search_docs
Action Input: 반품 기간"""
print(parse_react(sample))
print(parse_react("Thought: 답을 알겠습니다.\nFinal Answer: 수령 후 7일 이내입니다. [D01]"))

# ------------------------------------------------------------------
def run_react(question, max_steps=6, verbose=True):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": render_prompt(question)},
    ]
    trace = []

    for step in range(1, max_steps + 1):
        resp = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0,
            max_completion_tokens=500,
            stop=["\nObservation:", "\n관찰:"],   # 모델이 관찰을 지어내지 못하게 자른다
        )
        text = (resp.choices[0].message.content or "").strip()
        messages.append({"role": "assistant", "content": text})

        parsed = parse_react(text)
        if verbose:
            print(f"\n--- step {step} ---\n{text}")

        if parsed["final"]:
            trace.append({"step": step, "type": "final", "text": parsed["final"]})
            return parsed["final"], trace

        if not parsed["action"]:
            trace.append({"step": step, "type": "format_error", "text": text})
            messages.append({"role": "user",
                             "content": "형식이 어긋났습니다. Thought / Action / Action Input 형식으로 다시 작성하세요."})
            continue

        observation = execute_tool(parsed["action"], parsed["action_input"] or "")
        messages.append({"role": "user", "content": f"Observation: {observation}"})
        trace.append({"step": step, "type": "tool", "tool": parsed["action"],
                      "input": parsed["action_input"], "observation": observation})
        if verbose:
            print("Observation:", observation[:200].replace("\n", " "))

    return "최대 스텝에 도달해 답을 확정하지 못했습니다.", trace

# ------------------------------------------------------------------
TOOLS_SCHEMA = [
    {"type": "function", "function": {
        "name": "search_docs",
        "description": "사내 규정과 매뉴얼을 검색합니다. 배송, 반품, 회원 등급, 요금제 같은 회사 정책 질문에 사용하세요.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "검색어. 예: 반품 기간"},
                "k": {"type": "integer", "description": "가져올 문서 수. 기본 3"},
            },
            "required": ["query"],
        },
    }},
    {"type": "function", "function": {
        "name": "lookup_order",
        "description": "주문번호로 주문 상세를 조회합니다. 주문 상태, 금액, 배송일 확인에 사용하세요.",
        "parameters": {
            "type": "object",
            "properties": {"order_id": {"type": "string", "description": "주문번호. 예: O-1004"}},
            "required": ["order_id"],
        },
    }},
    {"type": "function", "function": {
        "name": "calculate",
        "description": "사칙연산을 정확히 계산합니다. 금액 합계나 할인 계산에 사용하세요.",
        "parameters": {
            "type": "object",
            "properties": {"expression": {"type": "string", "description": "계산식. 예: 30000 * 2"}},
            "required": ["expression"],
        },
    }},
    {"type": "function", "function": {
        "name": "get_today",
        "description": "오늘 날짜를 YYYY-MM-DD 형식으로 반환합니다. 기간 계산의 기준일로 사용하세요.",
        "parameters": {"type": "object", "properties": {}},
    }},
]

print(len(TOOLS_SCHEMA), "개 도구 정의 완료")

# ------------------------------------------------------------------
def run_fc(question, max_rounds=6, verbose=True):
    messages = [
        {"role": "system", "content": "당신은 누리테크의 사내 도우미입니다. 필요한 정보는 반드시 도구로 확인하고, 확인한 내용만 답하세요."},
        {"role": "user", "content": question},
    ]
    trace = []

    for _ in range(max_rounds):
        resp = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOLS_SCHEMA, tool_choice="auto",
        )
        msg = resp.choices[0].message

        # 도구 호출이 없으면 = 최종 답변
        if not msg.tool_calls:
            return (msg.content or "").strip(), trace

        # ① 모델이 만든 tool_calls 를 그대로 대화에 남긴다
        messages.append({
            "role": "assistant",
            "content": msg.content or "",
            "tool_calls": [
                {"id": tc.id, "type": "function",
                 "function": {"name": tc.function.name, "arguments": tc.function.arguments}}
                for tc in msg.tool_calls
            ],
        })

        # ② 각 호출을 실행하고 결과를 role=tool 로 돌려준다
        for tc in msg.tool_calls:
            args = json.loads(tc.function.arguments or "{}")
            result = execute_tool(tc.function.name, json.dumps(args, ensure_ascii=False))
            messages.append({"role": "tool", "tool_call_id": tc.id, "content": result})
            trace.append({"tool": tc.function.name, "input": args, "observation": result})
            if verbose:
                print(f"[tool] {tc.function.name}({args}) -> {result[:160]}")

    return "도구 호출 한도를 넘었습니다.", trace

# ------------------------------------------------------------------ CLI
if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "반품은 며칠 이내에 가능한가요?"
    print(run_react(q)[0])
