# 예제 2. 외부 API 호출과 조건 분기

> **난이도** ★★☆ · **소요 시간** 25분 · **선수 학습** [예제 1. Hello n8n](./01-hello-n8n.md)
>
> 인터넷에 공개된 연습용 API에서 할 일(todo) 목록을 받아와, 완료한 일과 아직 남은 일을 **두 갈래로 나눠** 처리합니다.
> **HTTP Request** 노드로 외부 데이터를 가져오는 방법과 **If** 노드로 흐름을 분기하는 방법을 배웁니다.

## 목차

- [1. 이 예제에서 배우는 것](#1-이-예제에서-배우는-것)
- [2. 사용할 API 살펴보기](#2-사용할-api-살펴보기)
- [3. 워크플로우 구조](#3-워크플로우-구조)
- [4. 데이터가 바뀌는 과정](#4-데이터가-바뀌는-과정)
- [5. 노드별 설명](#5-노드별-설명)
  - [5-1. HTTP Request 노드 - 할 일 목록 가져오기](#5-1-http-request-노드---할-일-목록-가져오기)
  - [5-2. If 노드 - 완료 여부로 분기](#5-2-if-노드---완료-여부로-분기)
  - [5-3. Edit Fields 노드 두 개 - 갈래별 가공](#5-3-edit-fields-노드-두-개---갈래별-가공)
- [6. 전체 워크플로우 JSON](#6-전체-워크플로우-json)
- [7. 실행 결과 확인](#7-실행-결과-확인)
- [8. 자동 실행으로 바꾸기](#8-자동-실행으로-바꾸기)
- [9. 직접 바꿔 보기](#9-직접-바꿔-보기)

---

## 1. 이 예제에서 배우는 것

| 개념 | 한 줄 설명 |
|---|---|
| HTTP Request 노드 | 외부 API에 요청을 보내고 응답을 item으로 바꿔 주는 노드 |
| 쿼리 파라미터 | URL 뒤 `?userId=1` 처럼 붙여 조건을 전달하는 방법 |
| 배열 응답의 자동 분리 | API가 배열을 돌려주면 n8n이 원소 하나하나를 **별도의 item** 으로 나눔 |
| If 노드 | 조건에 따라 item을 **true 출력**과 **false 출력**으로 나눠 보내는 노드 |

---

## 2. 사용할 API 살펴보기

[JSONPlaceholder](https://jsonplaceholder.typicode.com/) 는 가입이나 API 키 없이 쓸 수 있는 연습용 가짜 REST API입니다.

```text
GET https://jsonplaceholder.typicode.com/todos?userId=1
```

브라우저 주소창에 그대로 입력해도 결과를 볼 수 있습니다. 응답은 할 일 20개가 담긴 **배열**이고, 원소 하나는 이렇게 생겼습니다.

```json
{
  "userId": 1,
  "id": 1,
  "title": "delectus aut autem",
  "completed": false
}
```

| 필드 | 타입 | 의미 |
|---|---|---|
| `userId` | number | 할 일의 주인 |
| `id` | number | 할 일 번호 |
| `title` | string | 할 일 내용 |
| `completed` | boolean | 완료 여부 (`true` / `false`) |

```mermaid
sequenceDiagram
    participant N as n8n<br/>HTTP Request 노드
    participant A as JSONPlaceholder<br/>API 서버
    N->>A: GET /todos?userId=1
    A-->>N: 200 OK · 할 일 20개 배열
    Note over N: 배열 원소 20개를<br/>item 20개로 자동 분리
```

---

## 3. 워크플로우 구조

If 노드에서 흐름이 **두 갈래**로 나뉘는 것이 예제 1과 가장 큰 차이입니다.

```mermaid
flowchart LR
    T(["▶ Manual Trigger"]) --> H["HTTP Request<br/>할 일 목록 가져오기"]
    H --> I{"If<br/>completed 가 true?"}
    I -- true --> D["Edit Fields<br/>완료한 일 정리"]
    I -- false --> P["Edit Fields<br/>남은 일 정리"]

    classDef trigger fill:#EEEDFE,stroke:#534AB7,color:#3C3489
    classDef node fill:#E1F5EE,stroke:#0F6E56,color:#085041
    classDef branch fill:#FAEEDA,stroke:#854F0B,color:#633806
    class T trigger
    class H,D,P node
    class I branch
```

| 순서 | 노드 | 하는 일 | 나가는 item 수 |
|:---:|---|---|:---:|
| 1 | Manual Trigger | 버튼으로 시작 | 1 |
| 2 | HTTP Request | API를 호출해 할 일 20개를 받음 | 20 |
| 3 | If | `completed` 값으로 item을 나눔 | true 11 / false 9 |
| 4 | Edit Fields (완료) | 완료한 일만 `상태: 완료` 로 정리 | 11 |
| 4 | Edit Fields (남은 일) | 남은 일만 `상태: 진행 중` 으로 정리 | 9 |

> 갈래별 개수(11 / 9)는 API 데이터 기준이며, 실행 결과 화면에서 직접 확인할 수 있습니다.

---

## 4. 데이터가 바뀌는 과정

배열 하나가 item 20개로 나뉘고, If 노드에서 다시 두 무리로 갈라집니다.

```mermaid
flowchart TB
    R["API 응답<br/>배열 1개 · 원소 20개"] --> S["item 20개<br/>id 1 ~ 20"]
    S --> IF{"If 노드<br/>item마다 completed 확인"}
    IF -- true --> T["true 출력<br/>completed: true 인 item들"]
    IF -- false --> F["false 출력<br/>completed: false 인 item들"]
    T --> T2["상태: 완료<br/>번호 · 제목만 남김"]
    F --> F2["상태: 진행 중<br/>번호 · 제목만 남김"]
```

**item 하나를 따라가 보기 — 4번 할 일**

```mermaid
flowchart LR
    A["HTTP 응답 원소<br/>id 4 · completed true"] --> B{"If"}
    B -- true --> C["완료한 일 정리"]
    C --> D["번호 4<br/>제목 et porro tempora<br/>상태 완료"]
```

---

## 5. 노드별 설명

### 5-1. HTTP Request 노드 - 할 일 목록 가져오기

| 설정 항목 | 값 |
|---|---|
| Method | `GET` |
| URL | `https://jsonplaceholder.typicode.com/todos` |
| Send Query Parameters | 켜기 |
| Query Parameters → Name | `userId` |
| Query Parameters → Value | `1` |
| Authentication | None (공개 API라 인증 불필요) |

**해설**

- URL에 `?userId=1` 을 직접 붙여도 되지만, **Query Parameters** 칸에 따로 적으면 값이 여러 개일 때 읽기 쉽고 나중에 표현식으로 바꾸기도 쉽습니다.
- 응답이 JSON **배열**이면 n8n이 원소마다 item 하나를 만듭니다. 그래서 다음 노드는 할 일 하나하나를 따로 처리할 수 있습니다.

> **실무 팁** — 회사 API처럼 인증이 필요한 경우 키를 URL이나 헤더에 직접 쓰지 말고, **Authentication → Credential** 에 저장해서 쓰세요. n8n 2.x에서는 보안을 위해 Code 노드에서 환경 변수(`process.env`)를 기본적으로 읽을 수 없습니다.

### 5-2. If 노드 - 완료 여부로 분기

| 설정 항목 | 값 |
|---|---|
| Conditions → value 1 | `{{ $json.completed }}` |
| 비교 타입 | `Boolean` |
| 연산 | `is true` |

**해설**

```mermaid
flowchart LR
    IN["들어온 item"] --> Q{"$json.completed<br/>is true?"}
    Q -- 조건 만족 --> T["true 출력 · 위쪽 연결점"]
    Q -- 조건 불만족 --> F["false 출력 · 아래쪽 연결점"]
```

- If 노드에는 **출력 연결점이 두 개** 있습니다. 위쪽이 `true`, 아래쪽이 `false` 입니다.
- 왼쪽 칸에 필드를 넣을 때는 입력 패널에서 `completed` 필드를 **끌어다 놓으면** 표현식이 자동으로 입력됩니다.
- 조건을 여러 개 걸려면 **Add condition** 으로 추가하고 `AND` / `OR` 를 고릅니다.

> **비교 타입을 정확히 고르세요.** `completed` 는 문자열 `"true"` 가 아니라 불리언 `true` 입니다. 타입을 String으로 고르면 타입 오류가 나거나 의도와 다르게 비교됩니다.

### 5-3. Edit Fields 노드 두 개 - 갈래별 가공

두 노드는 설정이 거의 같고 `상태` 값만 다릅니다. 둘 다 **Include Other Input Fields는 끈 상태**로 두어, 필요한 필드만 남깁니다.

| Name | Type | 완료한 일 정리 | 남은 일 정리 |
|---|---|---|---|
| `번호` | Number | `{{ $json.id }}` | `{{ $json.id }}` |
| `제목` | String | `{{ $json.title }}` | `{{ $json.title }}` |
| `상태` | String | `완료` | `진행 중` |

```mermaid
flowchart LR
    subgraph BEFORE["들어온 item · 필드 4개"]
        direction TB
        b1["userId"]
        b2["id"]
        b3["title"]
        b4["completed"]
    end
    subgraph AFTER["나가는 item · 필드 3개"]
        direction TB
        a1["번호"]
        a2["제목"]
        a3["상태"]
    end
    b2 --> a1
    b3 --> a2
    b4 -. "If에서 이미 판단" .-> a3
```

> 필드 이름을 한국어로 바꾼 것은 결과를 보기 쉽게 하려는 것입니다. 다른 시스템에 넘길 데이터라면 영어 필드 이름(`id`, `title`, `status`)을 권장합니다.

---

## 6. 전체 워크플로우 JSON

복사해서 n8n 캔버스에 붙여넣으세요.

```json
{
  "name": "02 외부 API 호출과 조건 분기",
  "nodes": [
    {
      "parameters": {},
      "name": "Manual Trigger",
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [0, 100]
    },
    {
      "parameters": {
        "url": "https://jsonplaceholder.typicode.com/todos",
        "sendQuery": true,
        "queryParameters": {
          "parameters": [
            { "name": "userId", "value": "1" }
          ]
        },
        "options": {}
      },
      "name": "할 일 목록 가져오기",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 4.2,
      "position": [220, 100]
    },
    {
      "parameters": {
        "conditions": {
          "options": {
            "caseSensitive": true,
            "leftValue": "",
            "typeValidation": "strict",
            "version": 2
          },
          "conditions": [
            {
              "id": "is-completed",
              "leftValue": "={{ $json.completed }}",
              "rightValue": "",
              "operator": {
                "type": "boolean",
                "operation": "true",
                "singleValue": true
              }
            }
          ],
          "combinator": "and"
        },
        "options": {}
      },
      "name": "완료했나?",
      "type": "n8n-nodes-base.if",
      "typeVersion": 2.2,
      "position": [440, 100]
    },
    {
      "parameters": {
        "assignments": {
          "assignments": [
            { "id": "done-id", "name": "번호", "value": "={{ $json.id }}", "type": "number" },
            { "id": "done-title", "name": "제목", "value": "={{ $json.title }}", "type": "string" },
            { "id": "done-status", "name": "상태", "value": "완료", "type": "string" }
          ]
        },
        "options": {}
      },
      "name": "완료한 일 정리",
      "type": "n8n-nodes-base.set",
      "typeVersion": 3.4,
      "position": [680, 0]
    },
    {
      "parameters": {
        "assignments": {
          "assignments": [
            { "id": "todo-id", "name": "번호", "value": "={{ $json.id }}", "type": "number" },
            { "id": "todo-title", "name": "제목", "value": "={{ $json.title }}", "type": "string" },
            { "id": "todo-status", "name": "상태", "value": "진행 중", "type": "string" }
          ]
        },
        "options": {}
      },
      "name": "남은 일 정리",
      "type": "n8n-nodes-base.set",
      "typeVersion": 3.4,
      "position": [680, 200]
    }
  ],
  "connections": {
    "Manual Trigger": {
      "main": [[{ "node": "할 일 목록 가져오기", "type": "main", "index": 0 }]]
    },
    "할 일 목록 가져오기": {
      "main": [[{ "node": "완료했나?", "type": "main", "index": 0 }]]
    },
    "완료했나?": {
      "main": [
        [{ "node": "완료한 일 정리", "type": "main", "index": 0 }],
        [{ "node": "남은 일 정리", "type": "main", "index": 0 }]
      ]
    }
  }
}
```

**If 노드의 connections 읽는 법**

```mermaid
flowchart LR
    M["완료했나?.main"] --> M0["main[0]<br/>true 출력"]
    M --> M1["main[1]<br/>false 출력"]
    M0 --> X["완료한 일 정리"]
    M1 --> Y["남은 일 정리"]
```

> 예제 1에서는 `main` 안에 배열이 하나뿐이었습니다. If 노드처럼 출력이 둘인 노드는 `main[0]`, `main[1]` 두 칸을 씁니다.

---

## 7. 실행 결과 확인

**Execute workflow** 를 누르면 각 노드 위에 처리한 item 개수가 표시됩니다.

```mermaid
flowchart LR
    T(["Manual Trigger<br/>1 item"]) --> H["HTTP Request<br/>20 items"]
    H --> I{"If"}
    I -- "true · 11 items" --> D["완료한 일 정리<br/>11 items"]
    I -- "false · 9 items" --> P["남은 일 정리<br/>9 items"]
```

**완료한 일 정리** 노드 출력 (일부)

| 번호 | 제목 | 상태 |
|---:|---|---|
| 4 | et porro tempora | 완료 |
| 8 | quo adipisci enim quam ut ab | 완료 |
| 10 | illo est ratione doloremque quia maiores aut | 완료 |

**남은 일 정리** 노드 출력 (일부)

| 번호 | 제목 | 상태 |
|---:|---|---|
| 1 | delectus aut autem | 진행 중 |
| 2 | quis ut nam facilis et officia qui | 진행 중 |
| 3 | fugiat veniam minus | 진행 중 |

---

## 8. 자동 실행으로 바꾸기

Manual Trigger를 **Schedule Trigger** 로 바꾸면 사람이 버튼을 누르지 않아도 정해진 시간마다 실행됩니다.

| 설정 항목 | 예시 값 |
|---|---|
| Trigger Interval | `Days` |
| Days Between Triggers | `1` |
| Trigger at Hour | `9am` |

```mermaid
flowchart LR
    subgraph 학습용
        M(["Manual Trigger<br/>버튼을 눌러야 실행"])
    end
    subgraph 실무용
        S(["Schedule Trigger<br/>매일 오전 9시 자동 실행"])
    end
    M -. 교체 .-> S
```

> 스케줄 트리거는 워크플로우를 **게시(Publish)** 해야 동작합니다. n8n 1.x에서는 오른쪽 위의 **Active** 토글을 켜는 방식이었습니다.

---

## 9. 직접 바꿔 보기

| 단계 | 과제 | 힌트 |
|:---:|---|---|
| 1 | 2번 사용자의 할 일 가져오기 | Query Parameter 값을 `2` 로 |
| 2 | 제목이 20자 이상인 할 일만 true로 보내기 | If 비교 타입을 Number로, `{{ $json.title.length }}` `is greater than` `20` |
| 3 | 조건 두 개를 모두 만족할 때만 true | **Add condition** 후 `AND` |
| 4 | 다른 API로 바꿔 보기 | `https://jsonplaceholder.typicode.com/users` 를 호출하고 `{{ $json.address.city }}` 꺼내기 |

**다음 예제:** [예제 3. 웹훅으로 나만의 API 만들기](./03-webhook-api.md) 에서는 반대로 **n8n이 API 서버가 되어** 외부 요청을 받고 응답을 돌려줍니다.
