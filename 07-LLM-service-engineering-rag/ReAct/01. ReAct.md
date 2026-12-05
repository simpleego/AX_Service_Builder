# 03장: ReAct와 펑션 콜링 에이전트 — AI 입문 개발자용 강의 교안

## 0. 이 장에서 배우는 것

이 장은 **“LLM이 스스로 생각하고, 도구를 골라 실행하게 만드는 법”** 을 다룹니다. 두 가지 핵심 패러다임을 비교하며 실습합니다.

| 구분 | ReAct | 펑션 콜링 (Function Calling) |
|---|---|---|
| 핵심 아이디어 | 프롬프트로 **생각→행동→관찰** 루프를 유도 | 모델이 **구조화된 함수 호출**을 직접 생성 |
| 제어 방식 | 개발자가 프롬프트와 루프를 직접 관리 | API가 호출 의도를 JSON으로 반환 |
| 장점 | 유연한 다단계 추론, 디버깅 추적 용이 | 호출 파싱이 안정적, 도구 선택 정확도 높음 |
| 단점 | 프롬프트 설계 부담, 형식 이탈 위험 | 복잡한 다단계 계획에는 상대적으로 덜 적합 |

> **왜 둘 다 배우나?** ReAct는 에이전트의 **사고 흐름**을 이해하는 데 필수이고, 펑션 콜링은 **실무에서 가장 널리 쓰이는 도구 연결 방식**이기 때문입니다. ReAct를 이해하면 펑션 콜링의 한계와 활용처가 명확해집니다.

---

## 3.1 실습 환경 구축하기 (Google Colab 기준)

### 3.1.1 프로젝트 폴더 생성하기

Colab에서는 별도 폴더 생성이 필수는 아니지만, 데이터 관리 편의를 위해 `/content/react_lab` 폴더를 만듭니다.

```python
import os
BASE_DIR = "/content/react_lab"
os.makedirs(BASE_DIR, exist_ok=True)
os.chdir(BASE_DIR)
print("작업 디렉토리:", os.getcwd())
```

### 3.1.2 가상 환경 생성하기 (Colab에서는 생략 가능)

Colab은 이미 격리된 환경을 제공하므로 `venv` 생성은 생략합니다. 로컬 VSCode에서 실습할 경우에만 아래를 참고하세요.

```bash
# 로컬 전용 (Colab에서는 실행하지 않음)
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3.1.3 VSCode에서 프로젝트 폴더 선택하기

Colab 노트북에서 직접 실행하므로 이 단계는 **선택 사항**입니다. VSCode 연동을 원한다면 Colab 파일을 드라이브에 저장 후 로컬로 내려받아 열면 됩니다.

---

## 3.2 ReAct를 이용한 RAG 에이전트

### 3.2.1 환경 설정 및 필수 라이브러리 설치

```python
!pip install -q langchain langchain-community langchain-openai faiss-cpu tiktoken gradio
```

**API 키 설정** (Colab 비밀번호 관리 활용 권장):

```python
import os
# Colab 좌측 🔑 아이콘에서 OPENAI_API_KEY를 Secret으로 등록하세요.
from google.colab import userdata
os.environ["OPENAI_API_KEY"] = userdata.get("OPENAI_API_KEY")
```

> **API가 없을 때**: 아래 코드는 OpenAI API를 사용합니다. API 키가 없다면 **3.2.7절의 LLM 초기화 부분을 주석 처리하고, 가짜 LLM 응답을 반환하는 더미 클래스로 대체**하여 전체 루프의 흐름만 체험할 수 있습니다.

### 3.2.2 실습 데이터 다운로드

**데이터 확보 전략**: 실제 데이터가 없으므로 **더미 문서를 생성**합니다. 주제는 “AI 에이전트 기초 지식”으로 하겠습니다.

```python
documents = [
    "ReAct는 Reasoning과 Acting을 결합한 프레임워크로, Thought-Action-Observation 루프를 반복한다.",
    "펑션 콜링은 OpenAI API에서 도구 호출을 구조화된 JSON으로 반환하는 기능이다.",
    "RAG는 Retrieval-Augmented Generation의 약자로, 외부 지식을 검색해 LLM 응답을 보강한다.",
    "벡터 데이터베이스는 텍스트를 임베딩 벡터로 저장하고 유사도 검색을 지원한다.",
    "LangChain의 AgentExecutor는 에이전트의 실행 루프를 관리하고 최대 반복 횟수를 제한한다.",
    "ReAct 프롬프트에서 Action 줄 이후에는 모델이 Observation을 스스로 생성하지 않도록 잘라야 한다.",
    "FAISS는 Facebook AI Similarity Search의 약자로, 고속 벡터 검색 라이브러리이다.",
    "에이전트의 도구 설명(description)은 모델이 도구를 선택하는 핵심 단서이므로 명확하게 작성해야 한다.",
    "ReAct는 HotpotQA와 FEVER 태스크에서 기존 Chain-of-Thought보다 환각을 줄였다.",
    "펑션 콜링에서 tool_choice 파라미터로 특정 함수 호출을 강제할 수 있다."
]
```

### 3.2.3 벡터 데이터베이스 저장소 구축

```python
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

docs = [Document(page_content=d) for d in documents]
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = FAISS.from_documents(docs, embeddings)

# 검색 도구 생성
retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
```

> 💡 **시각화: RAG + ReAct 데이터 흐름**
> ```
> [사용자 질문] → [ReAct 에이전트]
>                      ↓ Thought: "검색이 필요하군"
>                      ↓ Action: search_docs("ReAct 루프")
>                 [Retriever] → [FAISS 벡터 검색] → [관련 문서 2개]
>                      ↓ Observation: "ReAct는 Thought-Action-Observation..."
>                      ↓ Thought: "이제 답할 수 있겠다"
>                 [Final Answer]
> ```

### 3.2.4 ReAct 에이전트용 도구 생성

```python
from langchain_core.tools import tool

@tool
def search_documents(query: str) -> str:
    """AI 에이전트, ReAct, RAG, 펑션 콜링 관련 문서를 검색합니다."""
    results = retriever.invoke(query)
    return "\n".join([f"- {doc.page_content}" for doc in results])

tools = [search_documents]
```

**도구 설명이 중요한 이유**: LLM은 `description`만 보고 어떤 도구를 언제 쓸지 판단합니다. “검색합니다”보다 **“무엇을 검색하는지”** 를 명시해야 정확도가 올라갑니다.

### 3.2.5 ReAct 에이전트를 위한 프롬프트 작성

ReAct의 핵심은 **모델이 Thought → Action → (Observation은 개발자 코드가 주입) → Thought … → Final Answer** 형식을 따르도록 강제하는 것입니다.

```python
from langchain_core.prompts import PromptTemplate

REACT_PROMPT_TEMPLATE = """당신은 AI 에이전트입니다. 다음 도구를 사용할 수 있습니다:

{tools}

다음 형식을 정확히 따르세요:

Question: 답해야 할 질문
Thought: 무엇을 해야 할지 생각
Action: [{tool_names}] 중 하나
Action Input: 도구에 전달할 입력
Observation: 도구 실행 결과 (당신이 작성하지 말 것, 시스템이 제공)
... (Thought/Action/Action Input/Observation 반복 가능)
Thought: 이제 최종 답을 알겠다
Final Answer: 원래 질문에 대한 최종 답변

시작!

Question: {input}
Thought: {agent_scratchpad}"""

react_prompt = PromptTemplate.from_template(REACT_PROMPT_TEMPLATE)
```

> ⚠️ **핵심 주의점**: “Observation: 도구 실행 결과 (당신이 작성하지 말 것)”이라는 문구가 없으면 모델이 Observation을 **스스로 지어내는 환각**이 발생할 수 있습니다 .

### 3.2.6 프롬프트 렌더링 구현 함수

LangChain의 `create_react_agent`가 내부적으로 처리하지만, 원리를 이해하기 위해 **수동 렌더링**을 먼저 체험합니다.

```python
def render_react_prompt(user_input: str, scratchpad: str = "") -> str:
    return react_prompt.format(
        tools="\n".join([f"- {t.name}: {t.description}" for t in tools]),
        tool_names=", ".join([t.name for t in tools]),
        input=user_input,
        agent_scratchpad=scratchpad
    )

# 미리보기
print(render_react_prompt("ReAct가 뭐야?"))
```

### 3.2.7 LLM 초기화 및 ReAct 파서 구현

**LLM 초기화**:

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
```

**ReAct 출력 파서 (수동 구현)** — 모델이 `Action:`과 `Action Input:`을 생성하면 이를 파싱해 도구를 실행하는 로직입니다.

```python
import re

def parse_react_output(text: str):
    """모델 출력에서 Thought, Action, Action Input, Final Answer를 추출"""
    thought_match = re.search(r"Thought:\s*(.+?)(?=\nAction:|\nFinal Answer:|$)", text, re.DOTALL)
    action_match = re.search(r"Action:\s*(\w+)", text)
    action_input_match = re.search(r"Action Input:\s*(.+?)(?=\nObservation:|\nThought:|$)", text, re.DOTALL)
    final_match = re.search(r"Final Answer:\s*(.+)", text, re.DOTALL)

    return {
        "thought": thought_match.group(1).strip() if thought_match else None,
        "action": action_match.group(1).strip() if action_match else None,
        "action_input": action_input_match.group(1).strip() if action_input_match else None,
        "final_answer": final_match.group(1).strip() if final_match else None
    }
```

> 💡 **파서가 필요한 이유**: ReAct는 모델이 자유 텍스트로 응답하므로, 개발자가 **형식을 해석**해서 도구를 실행하고 Observation을 다시 프롬프트에 주입해야 합니다. 이 과정이 번거롭기 때문에 LangChain 같은 프레임워크가 등장했습니다.

### 3.2.8 ReAct 실행 루프 구현

```python
MAX_ITERATIONS = 5

def run_react_agent(question: str):
    scratchpad = ""
    for i in range(MAX_ITERATIONS):
        prompt_text = render_react_prompt(question, scratchpad)
        response = llm.invoke(prompt_text)
        output = response.content

        parsed = parse_react_output(output)

        if parsed["final_answer"]:
            print(f"\n✅ Final Answer: {parsed['final_answer']}")
            return parsed["final_answer"]

        if parsed["action"] and parsed["action_input"]:
            tool_name = parsed["action"]
            tool_input = parsed["action_input"]

            # 도구 실행
            selected_tool = next((t for t in tools if t.name == tool_name), None)
            if selected_tool is None:
                observation = f"오류: '{tool_name}' 도구를 찾을 수 없습니다."
            else:
                observation = selected_tool.invoke(tool_input)

            print(f"[{i+1}] Thought: {parsed['thought']}")
            print(f"    Action: {tool_name}({tool_input})")
            print(f"    Observation: {observation[:100]}...")

            # Observation을 scratchpad에 누적
            scratchpad += f"\nThought: {parsed['thought']}\nAction: {tool_name}\nAction Input: {tool_input}\nObservation: {observation}\n"
        else:
            print("⚠️ 파싱 실패. 모델 출력:", output[:200])
            break

    return "최대 반복 횟수에 도달했습니다."
```

**루프의 시각적 구조**:

```
┌─────────────────────────────────────────┐
│  Question: "ReAct와 펑션콜링 차이가 뭐야?" │
└─────────────────┬───────────────────────┘
                  ▼
┌─────────────────────────────────────────┐
│  LLM 호출 (프롬프트 + 누적 scratchpad)    │
└─────────────────┬───────────────────────┘
                  ▼
         ┌────────┴────────┐
         ▼                 ▼
   Final Answer?      Action + Input?
         │                 │
         ▼                 ▼
    [종료]          [도구 실행]
                           │
                           ▼
                    [Observation]
                           │
                           ▼
                    [scratchpad 누적]
                           │
                           └──────┐
                                  ▼
                            (다음 반복)
```

### 3.2.9 에이전트 실행

```python
run_react_agent("ReAct와 펑션 콜링의 차이점을 알려줘")
```

**예상 실행 흐름**:
1. **Thought**: “검색이 필요하다”
2. **Action**: `search_documents("ReAct 펑션콜링 차이")`
3. **Observation**: “ReAct는 Thought-Action-Observation 루프를 반복한다…”
4. **Thought**: “이제 충분한 정보를 얻었다”
5. **Final Answer**: 두 패러다임의 차이를 정리한 답변

> **API 키가 없을 때의 대안**: `llm = ChatOpenAI(...)` 부분을 아래 더미 LLM으로 교체하면 루프의 **형식과 흐름**만 체험할 수 있습니다.
> ```python
> class DummyLLM:
>     def invoke(self, prompt):
>         if "Action" not in prompt or "Observation" not in prompt:
>             return type("R", (), {"content": "Thought: 검색이 필요하다\nAction: search_documents\nAction Input: ReAct"})()
>         else:
>             return type("R", (), {"content": "Thought: 답을 알겠다\nFinal Answer: ReAct는 생각과 행동을 번갈아 수행하는 프레임워크입니다."})()
> llm = DummyLLM()
> ```

### 3.2.10 에이전트 웹 데모 (Gradio)

```python
import gradio as gr

def chat_interface(message, history):
    try:
        answer = run_react_agent(message)
        return answer
    except Exception as e:
        return f"오류: {str(e)}"

demo = gr.ChatInterface(
    fn=chat_interface,
    title="ReAct RAG 에이전트",
    description="AI 에이전트 관련 질문에 답합니다. (Thought-Action-Observation 루프 사용)"
)
demo.launch(share=True)
```

Colab에서 `share=True`를 설정하면 **외부 접속 가능한 임시 URL**이 생성됩니다.

---

## 3.3 펑션 콜링 에이전트

### 3.3.1 환경 설정 및 필수 라이브러리

3.2.1절과 동일합니다. 추가 설치는 없습니다.

### 3.3.2 실습 데이터 준비

펑션 콜링에서는 도구 정의 자체가 “데이터 스키마” 역할을 합니다. ReAct에서 만든 `search_documents` 도구를 **OpenAI 펑션 스키마 형식**으로 재정의합니다.

```python
# 기존 retriever, tools는 3.2에서 생성한 것을 그대로 사용
# 펑션 콜링용 도구 스키마 정의
function_tools = [
    {
        "type": "function",
        "function": {
            "name": "search_documents",
            "description": "AI 에이전트, ReAct, RAG, 펑션 콜링 관련 문서를 검색합니다.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "검색할 키워드 또는 질문"
                    }
                },
                "required": ["query"]
            }
        }
    }
]
```

### 3.3.3 에이전트 도구 정의

펑션 콜링에서는 도구 실행을 **개발자 코드가 명시적으로 처리**합니다.

```python
def execute_function_call(function_name: str, arguments: dict):
    if function_name == "search_documents":
        return search_documents.invoke(arguments["query"])
    return f"알 수 없는 함수: {function_name}"
```

### 3.3.4 에이전트 생성 (펑션 콜링 루프)

```python
import json

def run_function_calling_agent(question: str):
    messages = [{"role": "user", "content": question}]

    response = llm.invoke(
        messages,
        tools=function_tools,
        tool_choice="auto"
    )

    # 도구 호출이 없으면 바로 최종 답변
    if not response.tool_calls:
        print("✅ Final Answer:", response.content)
        return response.content

    # 도구 호출 처리
    for tool_call in response.tool_calls:
        function_name = tool_call["name"]
        arguments = tool_call["args"]
        print(f"🔧 도구 호출: {function_name}({arguments})")

        result = execute_function_call(function_name, arguments)

        messages.append(response)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call["id"],
            "content": result
        })

    # 결과를 다시 모델에 전달
    final_response = llm.invoke(messages, tools=function_tools)
    print("✅ Final Answer:", final_response.content)
    return final_response.content
```

> 💡 **ReAct와의 결정적 차이**: ReAct는 모델이 **텍스트로** “Action: search_documents”라고 쓰면 개발자가 **정규식으로 파싱**했습니다. 펑션 콜링은 모델이 **JSON 구조**로 `{"name": "search_documents", "arguments": {"query": "..."}}`를 반환하므로 **파싱 오류 가능성이 거의 없습니다** .

**두 패러다임의 제어 흐름 비교**:

| 단계 | ReAct | 펑션 콜링 |
|---|---|---|
| 1 | 프롬프트에 도구 설명 삽입 | API에 `tools` 배열 전달 |
| 2 | LLM이 자유 텍스트 생성 | LLM이 구조화된 `tool_calls` 반환 |
| 3 | 개발자가 정규식으로 파싱 | JSON 파싱 (스키마 보장) |
| 4 | 도구 실행 | 도구 실행 |
| 5 | Observation을 프롬프트에 재주입 | `role: tool` 메시지로 재전달 |
| 6 | 최대 반복까지 1~5 반복 | 도구 호출 없을 때까지 반복 |

### 3.3.5 에이전트 웹 데모

```python
def chat_interface_fc(message, history):
    try:
        return run_function_calling_agent(message)
    except Exception as e:
        return f"오류: {str(e)}"

demo_fc = gr.ChatInterface(
    fn=chat_interface_fc,
    title="펑션 콜링 에이전트",
    description="AI 에이전트 관련 질문에 구조화된 도구 호출로 답합니다."
)
demo_fc.launch(share=True)
```

---

## 4. 정리 및 비교

| 항목 | ReAct | 펑션 콜링 |
|---|---|---|
| **학습 포인트** | 에이전트 사고 루프의 원리 | 실무 도구 연결의 표준 |
| **파싱 안정성** | 낮음 (정규식 의존) | 높음 (JSON 스키마) |
| **다단계 추론** | 자연스러움 (Thought가 누적됨) | 가능하지만 메시지 관리 부담 |
| **디버깅** | Thought 로그로 추적 쉬움 | tool_calls 로그로 추적 |
| **적합한 상황** | 탐색적 질의, 복잡한 추론 | 명확한 API 호출, 프로덕션 |

**다음 단계 제안**: ReAct로 에이전트의 **사고 구조**를 이해했다면, 실무에서는 **펑션 콜링 기반 에이전트에 ReAct식 프롬프트를 결합**하는 하이브리드 접근이 가장 효과적입니다. 예를 들어 시스템 프롬프트에 “도구 호출 전에 반드시 Thought를 먼저 작성하라”고 지시하면, 구조화된 호출의 안정성과 추론의 투명성을 동시에 얻을 수 있습니다.
