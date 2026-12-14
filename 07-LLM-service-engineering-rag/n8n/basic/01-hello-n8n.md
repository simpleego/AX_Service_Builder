# 예제 1. Hello n8n — 데이터 만들고 가공하기

> **난이도** ★☆☆ · **소요 시간** 15분 · **필요한 것** n8n 2.x (로컬 Docker 또는 n8n Cloud)
>
> 버튼을 눌러 워크플로우를 실행하고, 학생 점수 데이터를 만들어 합격 여부를 계산합니다.
> n8n의 가장 중요한 개념인 **item(아이템)** 이 노드 사이를 어떻게 흘러가는지 이해하는 것이 목표입니다.

## 목차

- [1. 이 예제에서 배우는 것](#1-이-예제에서-배우는-것)
- [2. 실습 환경 준비](#2-실습-환경-준비)
- [3. 워크플로우 구조](#3-워크플로우-구조)
- [4. 핵심 개념 item 구조](#4-핵심-개념-item-구조)
- [5. 노드별 설명](#5-노드별-설명)
  - [5-1. Manual Trigger](#5-1-manual-trigger)
  - [5-2. Code 노드 - 학생 데이터 만들기](#5-2-code-노드---학생-데이터-만들기)
  - [5-3. Edit Fields 노드 - 합격 여부 계산](#5-3-edit-fields-노드---합격-여부-계산)
- [6. 전체 워크플로우 JSON](#6-전체-워크플로우-json)
- [7. 실행 결과 확인](#7-실행-결과-확인)
- [8. 직접 바꿔 보기](#8-직접-바꿔-보기)

---

## 1. 이 예제에서 배우는 것

| 개념 | 한 줄 설명 |
|---|---|
| 워크플로우 | 노드를 선으로 이어 만든 자동화 흐름 |
| 노드 | 한 가지 일을 하는 블록. 입력을 받아 처리하고 출력을 다음 노드로 넘김 |
| 트리거 | 워크플로우를 **시작시키는** 노드. 모든 워크플로우는 트리거 하나로 시작 |
| item | 노드 사이를 오가는 데이터 한 건. **n8n은 item 단위로 일한다** |
| 표현식 | `{{ }}` 안에 JavaScript를 써서 값을 계산하는 문법 |

---

## 2. 실습 환경 준비

Docker가 설치되어 있다면 명령 한 줄로 n8n을 띄울 수 있습니다.

```bash
docker volume create n8n_data

docker run -it --rm --name n8n \
  -p 5678:5678 \
  -v n8n_data:/home/node/.n8n \
  docker.n8n.io/n8nio/n8n
```

브라우저에서 `http://localhost:5678` 에 접속해 관리자 계정을 만들면 준비가 끝납니다.

```mermaid
flowchart LR
    A["docker run"] --> B["n8n 컨테이너<br/>포트 5678"]
    B --> C["브라우저<br/>localhost:5678"]
    C --> D["새 워크플로우 만들기"]
    B -.-> E[("n8n_data 볼륨<br/>워크플로우 저장")]
```

> **볼륨(`-v`)을 쓰는 이유** — 컨테이너를 지워도 만든 워크플로우와 계정 정보가 볼륨에 남습니다.

---

## 3. 워크플로우 구조

노드 세 개를 왼쪽에서 오른쪽으로 연결합니다.

```mermaid
flowchart LR
    T(["▶ Manual Trigger<br/>버튼으로 시작"]) --> C["Code<br/>학생 데이터 3건 생성"]
    C --> S["Edit Fields<br/>합격 여부 계산"]

    classDef trigger fill:#EEEDFE,stroke:#534AB7,color:#3C3489
    classDef node fill:#E1F5EE,stroke:#0F6E56,color:#085041
    class T trigger
    class C,S node
```

| 순서 | 노드 | 하는 일 | 나가는 item 수 |
|:---:|---|---|:---:|
| 1 | Manual Trigger | "Execute workflow" 버튼을 누르면 시작 | 1 (빈 item) |
| 2 | Code | 학생 3명의 이름과 점수를 만듦 | 3 |
| 3 | Edit Fields | 각 학생의 `result` 필드에 합격/불합격을 넣음 | 3 |

---

## 4. 핵심 개념 item 구조

n8n에서 노드와 노드 사이를 오가는 데이터는 **항상 item의 배열**입니다. item 하나는 `json` 속성 안에 실제 데이터를 담습니다.

```js
// 노드 사이를 오가는 데이터의 모양
[
  { json: { name: '김민준', score: 92 } },   // item 0
  { json: { name: '이서연', score: 78 } },   // item 1
  { json: { name: '박지호', score: 85 } },   // item 2
]
```

**가장 중요한 규칙:** 대부분의 노드는 **들어온 item마다 한 번씩** 실행됩니다. item이 3개 들어오면 Edit Fields 노드는 3번 일합니다. 반복문을 직접 쓰지 않아도 됩니다.

```mermaid
flowchart LR
    subgraph IN["Code 노드 출력"]
        direction TB
        I0["item 0<br/>김민준 · 92"]
        I1["item 1<br/>이서연 · 78"]
        I2["item 2<br/>박지호 · 85"]
    end

    subgraph EF["Edit Fields 노드"]
        direction TB
        P0["score >= 80 ?"]
        P1["score >= 80 ?"]
        P2["score >= 80 ?"]
    end

    subgraph OUT["Edit Fields 출력"]
        direction TB
        O0["김민준 · 92 · 합격"]
        O1["이서연 · 78 · 불합격"]
        O2["박지호 · 85 · 합격"]
    end

    I0 --> P0 --> O0
    I1 --> P1 --> O1
    I2 --> P2 --> O2
```

> 표현식 안의 `$json` 은 **지금 처리 중인 item의 json** 을 가리킵니다. 첫 번째 실행에서는 김민준의 데이터, 두 번째 실행에서는 이서연의 데이터입니다.

---

## 5. 노드별 설명

### 5-1. Manual Trigger

- **위치:** 노드 패널에서 `Trigger manually` 검색
- **역할:** 편집 화면의 **Execute workflow** 버튼을 누를 때 워크플로우를 시작합니다.
- **설정:** 없음

테스트와 학습용 트리거입니다. 실제 서비스에서는 예제 2의 스케줄이나 예제 3의 웹훅처럼 자동으로 시작하는 트리거로 바꿉니다.

### 5-2. Code 노드 - 학생 데이터 만들기

- **위치:** 노드 패널에서 `Code` 검색
- **Mode:** `Run Once for All Items` (기본값. 들어온 item 전체를 한 번에 처리)
- **Language:** JavaScript

```js
// 학생 3명의 데이터를 item 배열로 반환합니다.
// 반환 규칙: 배열 안에 { json: { ... } } 형태로 넣어야 합니다.
return [
  { json: { name: '김민준', score: 92 } },
  { json: { name: '이서연', score: 78 } },
  { json: { name: '박지호', score: 85 } },
];
```

**코드 해설**

| 코드 | 의미 |
|---|---|
| `return [ ... ]` | Code 노드는 **item 배열**을 반환해야 다음 노드로 데이터가 넘어갑니다. |
| `{ json: { ... } }` | item 하나. 실제 데이터는 `json` 안에 넣습니다. |
| `name`, `score` | 다음 노드에서 `$json.name`, `$json.score` 로 꺼내 쓸 필드 이름 |

> 실무에서는 이 자리에 데이터베이스나 구글 시트, API 같은 실제 데이터 소스 노드가 옵니다. 지금은 연습용으로 데이터를 직접 만듭니다.

### 5-3. Edit Fields 노드 - 합격 여부 계산

- **위치:** 노드 패널에서 `Edit Fields (Set)` 검색
- **Mode:** `Manual Mapping`
- **Include Other Input Fields:** 켜기 (기존 `name`, `score` 를 그대로 유지)

추가할 필드는 하나입니다.

| Name | Type | Value |
|---|---|---|
| `result` | String | `{{ $json.score >= 80 ? '합격' : '불합격' }}` |

**표현식 해설**

```js
{{ $json.score >= 80 ? '합격' : '불합격' }}
//  └─ 현재 item의 score   └─ 조건 ? 참일 때 값 : 거짓일 때 값  (삼항 연산자)
```

```mermaid
flowchart LR
    A["$json.score"] --> B{"80 이상인가?"}
    B -- 예 --> C["'합격'"]
    B -- 아니오 --> D["'불합격'"]
    C --> E["result 필드에 저장"]
    D --> E
```

> **Include Other Input Fields를 끄면?** `result` 필드만 남고 `name`, `score` 가 사라집니다. 직접 꺼 보고 결과를 비교해 보세요.

---

## 6. 전체 워크플로우 JSON

아래 JSON을 복사해 n8n 편집 화면(캔버스)에 **붙여넣기(Ctrl+V / Cmd+V)** 하면 노드 세 개가 연결된 상태로 바로 만들어집니다.

```json
{
  "name": "01 Hello n8n - 데이터 만들고 가공하기",
  "nodes": [
    {
      "parameters": {},
      "name": "Manual Trigger",
      "type": "n8n-nodes-base.manualTrigger",
      "typeVersion": 1,
      "position": [0, 0]
    },
    {
      "parameters": {
        "jsCode": "// 학생 3명의 데이터를 item 배열로 반환합니다.\nreturn [\n  { json: { name: '김민준', score: 92 } },\n  { json: { name: '이서연', score: 78 } },\n  { json: { name: '박지호', score: 85 } },\n];"
      },
      "name": "학생 데이터 만들기",
      "type": "n8n-nodes-base.code",
      "typeVersion": 2,
      "position": [220, 0]
    },
    {
      "parameters": {
        "assignments": {
          "assignments": [
            {
              "id": "result-field",
              "name": "result",
              "value": "={{ $json.score >= 80 ? '합격' : '불합격' }}",
              "type": "string"
            }
          ]
        },
        "includeOtherFields": true,
        "options": {}
      },
      "name": "합격 여부 계산",
      "type": "n8n-nodes-base.set",
      "typeVersion": 3.4,
      "position": [440, 0]
    }
  ],
  "connections": {
    "Manual Trigger": {
      "main": [[{ "node": "학생 데이터 만들기", "type": "main", "index": 0 }]]
    },
    "학생 데이터 만들기": {
      "main": [[{ "node": "합격 여부 계산", "type": "main", "index": 0 }]]
    }
  }
}
```

**JSON 구조 읽는 법**

```mermaid
flowchart TB
    W["워크플로우 JSON"] --> N["nodes 배열<br/>어떤 노드가 있는가"]
    W --> C["connections 객체<br/>누가 누구에게 연결되는가"]
    N --> N1["name · 노드 이름"]
    N --> N2["type · 노드 종류"]
    N --> N3["parameters · 노드 설정"]
    N --> N4["position · 캔버스 위치"]
    C --> C1["출발 노드 이름 → main → 도착 노드 목록"]
```

> `connections` 는 노드를 **이름**으로 연결합니다. 노드 이름을 바꾸면 n8n이 연결도 함께 고쳐 주지만, JSON을 손으로 고칠 때는 양쪽 이름을 모두 바꿔야 합니다.

---

## 7. 실행 결과 확인

**Execute workflow** 를 누른 뒤 마지막 노드를 더블클릭하면 출력이 보입니다. 오른쪽 위에서 **Table / JSON / Schema** 보기를 바꿀 수 있습니다.

**Table 보기**

| name | score | result |
|---|---:|---|
| 김민준 | 92 | 합격 |
| 이서연 | 78 | 불합격 |
| 박지호 | 85 | 합격 |

**JSON 보기**

```json
[
  { "name": "김민준", "score": 92, "result": "합격" },
  { "name": "이서연", "score": 78, "result": "불합격" },
  { "name": "박지호", "score": 85, "result": "합격" }
]
```

> 화면에는 `json` 껍데기 없이 내용만 보여 줍니다. 내부적으로는 여전히 `{ json: {...} }` 형태입니다.

---

## 8. 직접 바꿔 보기

| 단계 | 과제 | 힌트 |
|:---:|---|---|
| 1 | 학생을 5명으로 늘리기 | Code 노드의 배열에 item 추가 |
| 2 | 합격 기준을 70점으로 바꾸기 | 표현식의 `80` 수정 |
| 3 | `grade` 필드 추가 (90 이상 A, 80 이상 B, 그 외 C) | 삼항 연산자 중첩: `a ? 'A' : b ? 'B' : 'C'` |
| 4 | 이름 뒤에 "님" 붙이기 | `{{ $json.name + '님' }}` |

**다음 예제:** [예제 2. 외부 API 호출과 조건 분기](./02-api-and-if.md) 에서는 직접 만든 데이터 대신 **인터넷의 실제 API** 에서 데이터를 받아오고, 조건에 따라 흐름을 **두 갈래로** 나눕니다.
