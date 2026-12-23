# 개발자를 위한 Docker 기본

## 과정 개요

**대상:** 터미널을 조금 써 본 입문 개발자
**목표:** 설치부터 Dockerfile 작성, Compose 실행까지 해 보고, AI가 만든 Docker 설정을 직접 검토할 수 있게 됩니다.
**준비물:** Windows 10/11, macOS 또는 Linux PC, 인터넷 연결, 코드 에디터(VS Code 권장)

| 시간 | 주제 | 형태 |
|---|---|---|
| 0:00~0:30 | 컨테이너 개념과 도커가 필요한 이유 | 강의 |
| 0:30~1:30 | 설치와 첫 컨테이너 | 실습 |
| 1:30~2:00 | 휴식과 질의응답 | |
| 2:00~3:30 | 이미지와 컨테이너 기본 명령 | 실습 |
| 3:30~4:00 | 볼륨과 포트 | 실습 |
| 4:00~5:00 | 점심 | |
| 5:00~6:30 | Dockerfile 작성 | 실습 |
| 6:30~7:30 | Docker Compose | 실습 |
| 7:30~8:00 | AI가 만든 Dockerfile 검토와 정리 | 실습·토론 |

## 1부. 개념과 설치 (0:00~2:00)

### 1-1. 개념 (30분)

- 컨테이너는 앱과 실행에 필요한 것(라이브러리, 설정)을 하나로 묶어 어디서나 같게 실행하는 방법입니다.
- 가상머신(VM)은 운영체제 전체를 통째로 띄우지만, 컨테이너는 호스트의 커널을 공유해서 가볍고 빠릅니다.
- 핵심 용어는 네 가지입니다.
  - **이미지(Image):** 읽기 전용 설계도입니다.
  - **컨테이너(Container):** 이미지를 실행한 인스턴스입니다.
  - **레지스트리(Registry):** 이미지를 보관하는 저장소입니다(Docker Hub 등).
  - **Dockerfile:** 이미지를 만드는 레시피입니다.
- 도커가 해결하는 문제: "내 컴퓨터에서는 되는데"를 줄이고, DB 같은 도구를 한 줄로 실행합니다.

### 1-2. 설치 (30분)

운영체제별로 하나를 선택합니다.

**Windows:** Docker Desktop을 설치합니다. WSL 2 백엔드를 사용하며, 설치 중 안내에 따라 WSL을 활성화한 뒤 재부팅합니다.

**macOS:** Docker Desktop을 설치합니다. Apple Silicon과 Intel 중 본인 칩에 맞는 버전을 받습니다.

**Linux(Ubuntu 예시):** 공식 문서의 Docker Engine 설치 절차를 따릅니다. 설치 후 `sudo` 없이 쓰려면 사용자를 `docker` 그룹에 추가하고 다시 로그인합니다.

```bash
sudo usermod -aG docker $USER
```

설치 확인:

```bash
docker --version
docker compose version
docker run hello-world
```

`hello-world` 메시지가 나오면 성공입니다. 이 한 줄에서 일어난 일(이미지 검색 → 다운로드 → 컨테이너 생성 → 실행 → 종료)을 설명하는 것이 이 시간의 핵심입니다.

### 1-3. 첫 컨테이너 (30분)

```bash
docker run -d -p 8080:80 --name my-nginx nginx
```

브라우저에서 `http://localhost:8080`에 접속해 Nginx 시작 페이지를 확인합니다. 각 옵션의 의미는 다음과 같습니다.

- `-d`: 백그라운드 실행
- `-p 8080:80`: 내 PC의 8080 포트를 컨테이너의 80 포트에 연결
- `--name`: 컨테이너 이름

**확인 문제:** `-p` 옵션을 빼면 접속이 안 되는 이유를 설명해 봅니다.

## 2부. 기본 명령과 데이터 (2:00~4:00)

### 2-1. 이미지·컨테이너 관리 (90분)

실습 순서대로 진행합니다.

```bash
docker ps                  # 실행 중인 컨테이너
docker ps -a               # 종료된 것 포함
docker images              # 로컬 이미지
docker logs my-nginx       # 로그 확인
docker logs -f my-nginx    # 실시간 로그
docker exec -it my-nginx bash   # 컨테이너 안으로 들어가기
docker stop my-nginx
docker start my-nginx
docker rm -f my-nginx      # 삭제
docker rmi nginx           # 이미지 삭제
docker system prune        # 안 쓰는 리소스 정리
```

**실습 과제:**

1. `ubuntu` 컨테이너를 `-it`로 실행해 `ls`, `cat /etc/os-release`를 입력해 봅니다.
2. 컨테이너 안에서 파일을 만들고 종료한 뒤, 컨테이너를 삭제하면 그 파일이 어떻게 되는지 확인합니다.
3. Nginx 컨테이너가 안 뜨는 상황(이미 사용 중인 포트로 실행)을 일부러 만들고, `docker logs`와 에러 메시지로 원인을 찾습니다.

과제 3은 이후 AI 코드를 디버깅하는 데 가장 큰 도움이 됩니다.

### 2-2. 포트와 볼륨 (30분)

컨테이너는 삭제하면 안의 데이터도 사라집니다. 데이터를 남기려면 볼륨을 씁니다.

```bash
docker volume create mydata
docker run -d --name pg \
  -e POSTGRES_PASSWORD=mysecret \
  -v mydata:/var/lib/postgresql/data \
  -p 5432:5432 postgres:16
```

**실습:** DB에 테이블을 만든 뒤 컨테이너를 삭제하고 같은 볼륨으로 다시 띄워 데이터가 남아 있는지 확인합니다. 비밀번호를 명령에 직접 쓰는 방식이 왜 위험한지도 짧게 짚습니다(5부에서 다시 다룹니다).

바인드 마운트(`-v $(pwd):/app`)와 볼륨의 차이도 비교해 봅니다. 바인드 마운트는 내 PC의 폴더를 그대로 연결하므로 개발 중 코드 수정에 편합니다.

## 3부. Dockerfile 작성 (5:00~6:30)

### 3-1. 간단한 웹앱 준비

작업 폴더를 만들고 다음 두 파일을 작성합니다(Python 예시).

`app.py`:

```python
from flask import Flask
app = Flask(__name__)

@app.route("/")
def hello():
    return "Hello, Docker!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

`requirements.txt`:

```
flask==3.0.3
```

### 3-2. 첫 Dockerfile

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

빌드와 실행:

```bash
docker build -t hello-flask:1.0 .
docker run -d -p 5000:5000 --name hello hello-flask:1.0
```

`http://localhost:5000`에서 결과를 확인합니다.

### 3-3. 핵심 개념 (실습하면서 설명)

- **레이어와 캐시:** `requirements.txt`를 먼저 복사하고 설치한 뒤 소스를 복사하는 이유를 확인합니다. `app.py`만 수정하고 다시 빌드하면 설치 단계가 캐시로 건너뛰어지는 것을 눈으로 봅니다.
- **`.dockerignore`:** `.git`, `__pycache__`, `.env` 같은 불필요한 파일을 빌드에서 제외합니다.
- **`CMD`와 `RUN`의 차이:** 빌드할 때 실행되는 것과 컨테이너 시작 때 실행되는 것을 구분합니다.

**실습 과제:** 소스를 수정한 뒤 다시 빌드하면서 빌드 시간이 어떻게 달라지는지 비교합니다. 그다음 `COPY . .`를 `pip install` 앞으로 옮겨 캐시가 깨지는 것도 확인합니다.

## 4부. Compose로 여러 서비스 실행 (6:30~7:30)

### 4-1. 앱과 DB 함께 띄우기

`compose.yaml`:

```yaml
services:
  web:
    build: .
    ports:
      - "5000:5000"
    environment:
      DB_HOST: db
      DB_PASSWORD: ${DB_PASSWORD}
    depends_on:
      - db

  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

`.env` 파일에 비밀번호를 둡니다. 이 파일은 `.gitignore`와 `.dockerignore`에 반드시 추가합니다.

```
DB_PASSWORD=change-me-please
```

```bash
docker compose up -d
docker compose ps
docker compose logs -f web
docker compose down        # 컨테이너 삭제 (볼륨 유지)
docker compose down -v     # 볼륨까지 삭제
```

### 4-2. 확인할 점

- 서비스 이름(`db`)이 곧 내부 네트워크의 호스트 이름이 된다는 것을 확인합니다. `web` 컨테이너에서 `db`로 접속이 됩니다.
- `docker compose down`과 `down -v`의 차이를 데이터 유무로 확인합니다.
- `depends_on`은 시작 순서만 보장하고 DB가 준비 완료될 때까지 기다려 주지는 않는다는 점을 짚습니다.

## 5부. AI 결과 검증과 마무리 (7:30~8:00)

### 5-1. AI가 만든 Dockerfile 점검 실습

AI에게 다음과 같이 요청해 Dockerfile을 받습니다.

> "Flask 앱을 위한 Dockerfile을 만들어줘."

받은 결과를 아래 체크리스트로 점검합니다.

| 점검 항목 | 확인 질문 |
|---|---|
| 베이스 이미지 | 버전이 고정(`python:3.12-slim`)되어 있는가? `latest`는 아닌가? |
| 사용자 권한 | root로 실행하고 있지는 않은가? (`USER` 지정 여부) |
| 비밀값 | 비밀번호나 키를 `ENV`나 `COPY`로 이미지에 넣지 않았는가? |
| 캐시 효율 | 의존성 설치가 소스 복사보다 앞에 있는가? |
| 이미지 크기 | 불필요한 패키지나 빌드 도구가 남아 있지 않은가? |
| 불필요한 파일 | `.dockerignore`가 있는가? |

비root 사용자 추가 예시:

```dockerfile
RUN useradd -m appuser
USER appuser
```

### 5-2. 마무리

- 오늘 만든 결과물(Dockerfile, compose.yaml)을 다시 한번 처음부터 실행해 봅니다.
- 마지막으로 스스로 설명할 수 있는지 확인합니다. 이미지와 컨테이너의 차이는 무엇이고, 볼륨이 없으면 데이터는 어떻게 되며, AI가 만든 Dockerfile에서 가장 먼저 볼 것은 무엇인가요?

### 이후 학습 방향

- 멀티스테이지 빌드로 이미지 줄이기
- GitHub Actions 같은 CI에서 이미지 빌드·푸시
- 이미지 취약점 스캔
- 필요해졌을 때 쿠버네티스 입문
