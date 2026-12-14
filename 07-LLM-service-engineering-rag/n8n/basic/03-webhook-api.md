# 예제 3. 웹훅으로 나만의 API 만들기

> **난이도** ★★☆ · **소요 시간** 25분 · **선수 학습** [예제 1](./01-hello-n8n.md), [예제 2](./02-api-and-if.md)
>
> 이름과 나이를 POST로 보내면 인사말을 만들어 JSON으로 돌려주는 **간단한 API 서버**를 n8n으로 만듭니다.
> 예제 2에서는 n8n이 다른 서버에 요청을 **보냈다면**, 이번에는 n8n이 요청을 **받는** 쪽이 됩니다.

## 목차

- [1. 이 예제에서 배우는 것](#1-이-예제에서-배우는-것)
- [2. 완성된 API의 모습](#2-완성된-api의-모습)
- [3. 워크플로우 구조](#3-워크플로우-구조)
- [4. 요청과 응답의 흐름](#4-요청과-응답의-흐름)
- [5. 노드별 설명](#5-노드별-설명)
  - [5-1. Webhook 노드 - 요청 받기](#5-1-webhook-노드---요청-받기)
  - [5-2. Code 노드 - 입력 검증과 인사말 만들기](#5-2-code-노드---입력-검증과-인사말-만들기)
  - [5-3. Respond to Webhook 노드 - 응답 보내기](#5-3-respond-to-webhook-노드---응답-보내기)
- [6. 전체 워크플로우 JSON](#6-전체-워크플로우-json)
- [7. 테스트하기](#7-테스트하기)
- [8. 테스트 URL과 운영 URL](#8-테스트-url과-운영-url)
- [9. 직접 바꿔 보기](#9-직접-바꿔-보기)

---

## 1. 이 예제에서 배우는 것

| 개념 | 한 줄 설명 |
|---|---|
| 웹훅(Webhook) | 외부에서 HTTP 요청이 들어오면 워크플로우를 시작시키는 트리거 |
| 요청 데이터 구조 | 웹훅으로 들어온 데이터가 `body`, `query`, `headers` 로 나뉘어 담기는 방식 |
| Code 노드 Each Item 모드 | item 하나마다 코드를 한 번씩 실행하는 방식 |
| Respond to Webhook | 워크플로우 처리 결과를 요청한 쪽에 응답으로 돌려주는 노드 |

**예제 2와 비교**

```mermaid
flowchart LR
    subgraph EX2["예제 2 · n8n이 클라이언트"]
        direction LR
        N2["n8n"] -- 요청 --> A2["외부 API"]
        A2 -- 응답 --> N2
    end
    subgraph EX3["예제 3 · n8n이 서버"]
        direction LR
        C3["외부 클라이언트<br/>curl · 앱 · 다른 서비스"] -- 요청 --> N3["n8n"]
        N3 -- 응답 --> C3
    end
```

---

## 2. 완성된 API의 모습

**요청**

```http
POST /webhook-test/hello
Content-Type: application/json

{ "name": "김민준", "age": 23 }
```

**정상 응답**

```json
{
  "success": true,
  "message": "안녕하세요, 김민준님! 내년이면 24살이 되시네요.",
  "receivedAt": "2026-12-14T21:30:00.000+09:00"
}
```

**`name` 을 빼먹었을 때의 응답**

```json
{
  "success": false,
  "message": "name 값이 필요합니다."
}
```

---

## 3. 워크플로우 구조

```mermaid
flowchart LR
    W(["⚡ Webhook<br/>POST /hello 받기"]) --> C["Code<br/>입력 검증 · 인사말 생성"]
    C --> R["Respond to Webhook<br/>JSON 응답 보내기"]

    classDef trigger fill:#EEEDFE,stroke:#534AB7,color:#3C3489
    classDef node fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef respond fill:#FAECE7,stroke:#993C1D,color:#712B13
    class W trigger
    class C node
    class R respond
```

| 순서 | 노드 | 하는 일 |
|:---:|---|---|
| 1 | Webhook | `/hello` 주소로 들어온 POST 요청을 받아 워크플로우를 시작 |
| 2 | Code | `name` 이 있는지 확인하고 인사말을 만듦 |
| 3 | Respond to Webhook | Code 노드의 결과를 요청자에게 JSON으로 돌려줌 |

---

## 4. 요청과 응답의 흐름

클라이언트는 n8n이 응답을 보낼 때까지 **연결을 열어 둔 채 기다립니다.**

```mermaid
sequenceDiagram
    autonumber
    participant U as 클라이언트<br/>curl
    participant W as Webhook 노드
    participant C as Code 노드
    participant R as Respond to Webhook

    U->>W: POST /hello · name, age
    activate U
    Note right of U: 응답이 올 때까지 대기
    W->>C: item 1개 · body, headers, query
    C->>C: name 검증 · 인사말 생성
    C->>R: success, message, receivedAt
    R-->>U: 200 OK · JSON 응답
    deactivate U
```

**Webhook 노드가 만드는 item의 모양**

웹훅으로 들어온 요청은 여러 부분으로 나뉘어 item 하나에 담깁니다. 우리가 보낸 JSON은 **`body`** 안에 있습니다.

```mermaid
flowchart TB
    ITEM["$json · 웹훅 item"] --> H["headers<br/>content-type, user-agent ..."]
    ITEM --> P["params<br/>경로 변수"]
    ITEM --> Q["query<br/>URL의 ?key=value"]
    ITEM --> B["body<br/>보낸 JSON 데이터"]
    B --> B1["name: 김민준"]
    B --> B2["age: 23"]

    style B fill:#FAEEDA,stroke:#854F0B,color:#633806
    style B1 fill:#FAEEDA,stroke:#854F0B,color:#633806
    style B2 fill:#FAEEDA,stroke:#854F0B,color:#633806
```

> 입문자가 가장 많이 하는 실수가 `$json.name` 으로 꺼내려는 것입니다. 웹훅 데이터는 **`$json.body.name`** 으로 꺼내야 합니다.

---

## 5. 노드별 설명

### 5-1. Webhook 노드 - 요청 받기

| 설정 항목 | 값 | 설명 |
|---|---|---|
| HTTP Method | `POST` | 데이터를 body에 담아 보내는 방식 |
| Path | `hello` | 주소 끝부분. `.../webhook-test/hello` 가 됨 |
| Authentication | None | 학습용. 실무에서는 Header Auth 등을 설정 |
| Respond | `Using 'Respond to Webhook' Node` | 응답을 마지막 노드에서 직접 만들겠다는 뜻 |

> **Respond 설정이 중요합니다.** 기본값 `Immediately` 로 두면 처리 결과와 상관없이 "Workflow was started" 같은 메시지가 바로 응답되고, Respond to Webhook 노드는 쓸 수 없습니다.

### 5-2. Code 노드 - 입력 검증과 인사말 만들기

- **Mode:** `Run Once for Each Item` (item마다 한 번 실행. 웹훅 요청 하나는 item 하나)
- **Language:** JavaScript

```js
// 1. 웹훅으로 들어온 body에서 값을 꺼냅니다.
const body = $json.body || {};
const name = (body.name || '').toString().trim();
const age = Number(body.age);

// 2. 입력 검증: name이 비어 있으면 실패 응답을 만듭니다.
if (!name) {
  return {
    json: {
      success: false,
      message: 'name 값이 필요합니다.',
    },
  };
}

// 3. 인사말 만들기: age가 숫자일 때만 나이 문장을 덧붙입니다.
let message = `안녕하세요, ${name}님!`;
if (!Number.isNaN(age)) {
  message += ` 내년이면 ${age + 1}살이 되시네요.`;
}

// 4. 성공 응답 데이터를 반환합니다.
return {
  json: {
    success: true,
    message,
    receivedAt: $now.toISO(),
  },
};
```

**코드 흐름**

```mermaid
flowchart TB
    S(["시작 · item 1개"]) --> A["body에서 name, age 꺼내기"]
    A --> B{"name이 비어 있나?"}
    B -- 예 --> E["success: false<br/>'name 값이 필요합니다.'"]
    B -- 아니오 --> C["message = '안녕하세요, 이름님!'"]
    C --> D{"age가 숫자인가?"}
    D -- 예 --> F["'내년이면 age+1살' 덧붙이기"]
    D -- 아니오 --> G["그대로 두기"]
    F --> H["success: true<br/>message, receivedAt"]
    G --> H
    E --> X(["return"])
    H --> X
```

**코드 해설**

| 코드 | 의미 |
|---|---|
| `$json.body \|\| {}` | body가 없을 때 오류가 나지 않도록 빈 객체를 기본값으로 둠 |
| `.toString().trim()` | 숫자가 들어와도 문자열로 바꾸고 앞뒤 공백을 제거 |
| `Number(body.age)` | 문자열 `"23"` 도 숫자 `23` 으로 변환. 변환 실패 시 `NaN` |
| `return { json: {...} }` | Each Item 모드에서는 item **하나**를 반환 (예제 1의 배열과 다름) |
| `$now.toISO()` | n8n이 제공하는 현재 시각(Luxon 객체)을 ISO 문자열로 변환 |

**두 가지 Code 모드 비교**

| 모드 | 실행 횟수 | 데이터 꺼내기 | 반환 형태 |
|---|---|---|---|
| Run Once for All Items | 노드당 1번 | `$input.all()` | item **배열** `[{ json }, ...]` |
| Run Once for Each Item | item 수만큼 | `$json` | item **하나** `{ json }` |

### 5-3. Respond to Webhook 노드 - 응답 보내기

| 설정 항목 | 값 |
|---|---|
| Respond With | `First Incoming Item` |

- Code 노드가 만든 item의 `json` 내용이 그대로 응답 본문이 됩니다.
- 응답 코드를 바꾸고 싶다면 **Options → Response Code** 를 추가합니다. 예를 들어 검증에 실패했을 때 `400` 을 보내려면 If 노드로 갈래를 나눠 Respond to Webhook 노드를 두 개 두면 됩니다. [9. 직접 바꿔 보기](#9-직접-바꿔-보기) 의 4번 과제를 참고하세요.

---

## 6. 전체 워크플로우 JSON

복사해서 n8n 캔버스에 붙여넣으세요.

```json
{
  "name": "03 웹훅으로 나만의 API 만들기",
  "nodes": [
    {
      "parameters": {
        "httpMethod": "POST",
        "path": "hello",
        "responseMode": "responseNode",
        "options": {}
      },
      "name": "Webhook",
      "type": "n8n-nodes-base.webhook",
      "typeVersion": 2,
      "position": [0, 0],
      "webhookId": "3f2b8c1e-7a4d-4e9b-9c21-5d6a0e8f1b72"
    },
    {
      "parameters": {
        "mode": "runOnceForEachItem",
        "jsCode": "// 1. 웹훅으로 들어온 body에서 값을 꺼냅니다.\nconst body = $json.body || {};\nconst name = (body.name || '').toString().trim();\nconst age = Number(body.age);\n\n// 2. 입력 검증: name이 비어 있으면 실패 응답을 만듭니다.\nif (!name) {\n  return {\n    json: {\n      success: false,\n      message: 'name 값이 필요합니다.',\n    },\n  };\n}\n\n// 3. 인사말 만들기: age가 숫자일 때만 나이 문장을 덧붙입니다.\nlet message = `안녕하세요, ${name}님!`;\nif (!Number.isNaN(age)) {\n  message += ` 내년이면 ${age + 1}살이 되시네요.`;\n}\n\n// 4. 성공 응답 데이터를 반환합니다.\nreturn {\n  json: {\n    success: true,\n    message,\n    receivedAt: $now.toISO(),\n  },\n};"
      },
      "name": "입력 검증과 인사말",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [220, 0]
    },
    {
      "parameters": {
        "respondWith": "firstIncomingItem",
        "options": {}
      },
      "name": "응답 보내기",
      "type": "n8n-nodes-base.respondToWebhook",
      "typeVersion": 1.1,
      "position": [440, 0]
    }
  ],
  "connections": {
    "Webhook": {
      "main": [[{ "node": "입력 검증과 인사말", "type": "main", "index": 0 }]]
    },
    "입력 검증과 인사말": {
      "main": [[{ "node": "응답 보내기", "type": "main", "index": 0 }]]
    }
  }
}
```

> `webhookId` 는 웹훅을 구분하는 고유값입니다. 붙여넣으면 n8n이 알아서 관리하므로 그대로 두면 됩니다.

---

## 7. 테스트하기

**1단계 — 듣기 상태로 만들기**

Webhook 노드를 열고 **Listen for test event** 를 누르거나, 캔버스에서 **Execute workflow** 를 누릅니다. n8n이 요청을 기다리는 상태가 됩니다.

**2단계 — 터미널에서 요청 보내기**

```bash
# 정상 요청
curl -X POST http://localhost:5678/webhook-test/hello \
  -H "Content-Type: application/json" \
  -d '{"name": "김민준", "age": 23}'
```

```bash
# name을 빼먹은 요청
curl -X POST http://localhost:5678/webhook-test/hello \
  -H "Content-Type: application/json" \
  -d '{"age": 23}'
```

> **Windows PowerShell** 에서는 `curl` 이 다른 명령으로 연결될 수 있으니 아래처럼 보내세요.
>
> ```powershell
> Invoke-RestMethod -Method Post -Uri http://localhost:5678/webhook-test/hello `
>   -ContentType "application/json" `
>   -Body '{"name": "김민준", "age": 23}'
> ```

**3단계 — 결과 확인**

| 보낸 데이터 | 받은 응답의 `message` |
|---|---|
| `{"name": "김민준", "age": 23}` | 안녕하세요, 김민준님! 내년이면 24살이 되시네요. |
| `{"name": "이서연"}` | 안녕하세요, 이서연님! |
| `{"age": 23}` | name 값이 필요합니다. |

> 테스트 URL은 **한 번 요청을 받으면 듣기 상태가 끝납니다.** 다음 요청을 보내기 전에 다시 **Listen for test event** 를 누르세요.

---

## 8. 테스트 URL과 운영 URL

Webhook 노드에는 주소가 두 개 있습니다.

```mermaid
flowchart TB
    subgraph TEST["테스트 URL · /webhook-test/hello"]
        direction TB
        T1["편집 화면에서 Listen 누른 동안만 동작"]
        T2["요청 1번 받으면 종료"]
        T3["실행 과정이 캔버스에 바로 보임"]
    end
    subgraph PROD["운영 URL · /webhook/hello"]
        direction TB
        P1["워크플로우를 게시하면 항상 동작"]
        P2["요청이 올 때마다 실행"]
        P3["실행 기록은 Executions 메뉴에서 확인"]
    end
    TEST -- "개발 완료 후 Publish" --> PROD
```

| 구분 | 테스트 URL | 운영 URL |
|---|---|---|
| 주소 | `/webhook-test/hello` | `/webhook/hello` |
| 동작 조건 | Listen 중일 때만 | 워크플로우 게시 후 항상 |
| 용도 | 개발과 디버깅 | 실제 서비스 연동 |

> n8n 2.x에서는 오른쪽 위의 **Publish** 로 워크플로우를 게시해야 운영 URL이 동작합니다. n8n 1.x에서는 **Active** 토글을 켜는 방식이었습니다.

---

## 9. 직접 바꿔 보기

| 단계 | 과제 | 힌트 |
|:---:|---|---|
| 1 | GET 요청으로 바꾸고 `?name=김민준` 으로 받기 | HTTP Method를 GET으로, `$json.query.name` |
| 2 | 나이가 0 미만이거나 150 초과면 실패 응답 | Code 노드에 `if (age < 0 \|\| age > 150)` 추가 |
| 3 | 응답에 `version: "1.0"` 필드 추가 | 성공 응답 `json` 에 한 줄 추가 |
| 4 | 실패 시 HTTP 상태 코드 400 보내기 | Code 뒤에 If 노드(`$json.success` is true) → 갈래마다 Respond to Webhook, false 쪽은 Options → Response Code `400` |
| 5 | 예제 2와 합치기 | 받은 `userId` 로 JSONPlaceholder를 호출해 할 일 개수 응답하기 |

**4번 과제의 완성 구조**

```mermaid
flowchart LR
    W(["Webhook"]) --> C["Code<br/>검증 · 인사말"]
    C --> I{"If<br/>success is true?"}
    I -- true --> R1["Respond to Webhook<br/>200 OK"]
    I -- false --> R2["Respond to Webhook<br/>400 Bad Request"]
```

---

## 세 예제 돌아보기

```mermaid
flowchart LR
    E1["예제 1<br/>item과 표현식"] --> E2["예제 2<br/>외부 API · 조건 분기"]
    E2 --> E3["예제 3<br/>웹훅 · 응답"]
    E3 --> NEXT["다음 단계<br/>AI Agent 노드 · DB 연동 · 알림"]
```

| 예제 | 트리거 | 핵심 노드 | n8n의 역할 |
|---|---|---|---|
| [예제 1](./01-hello-n8n.md) | Manual | Code, Edit Fields | 데이터 가공기 |
| [예제 2](./02-api-and-if.md) | Manual → Schedule | HTTP Request, If | API 클라이언트 |
| 예제 3 | Webhook | Code, Respond to Webhook | API 서버 |
