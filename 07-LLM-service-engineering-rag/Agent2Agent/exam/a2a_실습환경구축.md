# **A2A(Agent-to-Agent) 파이썬 SDK 환경 설정 및 설치 방법**

* **A2A SDK 설치:** `pip`를 사용하여 HTTP 서버 기능이 포함된 A2A 파이썬 SDK를 설치합니다.
```bash
pip install a2a-sdk[http-server]

```

* **서버 구동 도구 설치:** 해당 SDK는 Starlette 프레임워크를 기반으로 동작하며, 서버 실행을 위해 ASGI 서버인 Uvicorn과 FastAPI를 추가로 설치합니다.


```bash
pip install uvicorn fastapi

```

설치 진행 중 의존성 충돌이나 실행 환경(가상환경 설정, 실행 명령어 등)과 관련해 추가로 확인이 필요하신 부분이 있다면 말씀해 주세요.
