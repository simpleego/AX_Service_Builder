Docker 없이 Windows 11에서 n8n을 띄우는 가장 간단한 방법은 **Node.js를 설치하고 npm으로 n8n을 실행하는 것**입니다. 수업에서 바로 쓸 수 있게 순서대로 정리했습니다.

## 방법 1. Node.js + npm (권장)

**1단계: Node.js 설치**

n8n은 Node.js 20.19부터 24.x까지의 버전을 요구합니다. PowerShell에서 아래 명령으로 LTS 버전을 설치합니다. [nodejs.org](https://nodejs.org/)에서 설치 파일을 받아도 됩니다.

```powershell
winget install OpenJS.NodeJS.LTS
```

설치 후 PowerShell을 새로 열고 버전을 확인합니다.

```powershell
node -v    # v20.19 이상, v24.x 이하인지 확인
npm -v
```

**2단계: n8n 실행**

둘 중 하나를 고르면 됩니다.

```powershell
# (A) 설치 없이 바로 실행 — 처음 체험할 때
npx n8n

# (B) 전역 설치 후 실행 — 수업에서 계속 쓸 때
npm install n8n -g
n8n start
```

이후 브라우저에서 `http://localhost:5678` 에 접속하는 것은 Docker 때와 같습니다.

## Docker 명령과 Windows 방식 대응표

| Docker 명령의 부분 | 의미 | Windows + npm에서는 |
|---|---|---|
| `docker volume create n8n_data` | 데이터 저장 공간 만들기 | 필요 없음. `C:\Users\<사용자명>\.n8n` 폴더에 자동 저장 |
| `-p 5678:5678` | 포트 연결 | 기본 5678번으로 바로 열림 |
| `-v n8n_data:/home/node/.n8n` | 데이터 유지 | 위의 `.n8n` 폴더가 그 역할 |
| `--rm` | 종료 시 컨테이너 삭제 | 해당 없음. `Ctrl+C`로 종료해도 데이터는 남음 |
| `docker.n8n.io/n8nio/n8n` | n8n 이미지 | `npx n8n` 또는 `n8n start` |

포트를 바꾸고 싶다면 PowerShell에서 이렇게 실행합니다.

```powershell
$env:N8N_PORT = "5679"
n8n start
```

## 학생 PC에서 자주 막히는 지점

- **"이 시스템에서 스크립트를 실행할 수 없으므로…" 오류:** PowerShell 실행 정책 때문입니다. `cmd`(명령 프롬프트)에서 실행하거나, PowerShell에서 아래 명령을 한 번 실행하면 됩니다.
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
  ```
- **Node.js 버전이 맞지 않을 때:** n8n이 시작되지 않고 버전 오류를 냅니다. `node -v`로 먼저 확인하게 하세요.
- **설치 중 빌드 오류:** 일부 PC에서는 네이티브 모듈을 빌드하다가 실패할 수 있습니다. 이럴 때는 아래 방법 2의 WSL2가 더 안정적입니다.

## 그 밖의 선택지

| 방법 | 장점 | 단점 |
|---|---|---|
| **WSL2(Ubuntu) + npm** | 리눅스와 똑같이 동작해 오류가 적음. 이미 Docker 수업에서 리눅스를 다뤘다면 익숙함 | WSL2를 먼저 설치해야 함 |
| **n8n Cloud** | 설치가 전혀 필요 없음 | 계정 필요, 무료 체험 기간 이후 유료 |
| **Docker Desktop for Windows** | 원래 명령을 거의 그대로 사용 | Docker 설치 필요 (PowerShell에서는 줄바꿈 기호 `\`를 백틱 `` ` ``으로 바꿔야 함) |

## 알아 둘 점: 버전 제한

n8n 3.0 이후 버전은 npm으로 배포되지 않으므로, 3.0 이상을 쓰려면 원라인 설치나 Docker 기반 설치를 이용해야 합니다. 따라서 npm으로 설치하면 2.x 버전을 쓰게 됩니다. 앞서 만든 예제 3개는 2.x 기준이라 수업에는 문제없습니다. 다만 나중에 최신 버전 기능을 다룰 계획이라면 Docker나 WSL2 환경을 함께 안내해 두는 것이 좋습니다.

원하시면 `01-hello-n8n.md`의 "실습 환경 준비" 절을 Docker와 Windows npm 두 가지 방법을 함께 안내하는 내용으로 고쳐 드리겠습니다.
