"""oc_colab.py — Colab에서 OpenClaw Gateway를 설치·실행·사용하는 도우미

  setup()                 비대화형 온보딩 (OpenAI 키 + Gateway 토큰, 최초 1회)
  start() / stop()        Gateway를 백그라운드로 실행 / 종료
  config_set(path, val)   openclaw.json 설정 변경 (Gateway를 잠시 멈추고 적용)
  cli(*args)              openclaw CLI 실행
  agent(msg, session)     CLI로 에이전트 한 턴 실행 (도구 사용 내역 표시)
  chat(msg, user)         OpenAI 호환 HTTP API로 대화 (/v1/chat/completions)
  write_ws(path, text)    워크스페이스 파일 쓰기 / read_ws(path) 읽기 / tree() 목록
  logs(n)                 Gateway 로그 확인
"""
import json, os, re, secrets, subprocess, time
from pathlib import Path

import requests

HOME = Path.home()
STATE = HOME / ".openclaw"
WORKSPACE = STATE / "workspace"
PORT = 18789
BASE_URL = f"http://127.0.0.1:{PORT}"
LOG = Path("/content/openclaw-gateway.log")
TOKEN_FILE = Path("/content/.openclaw_gateway_token")


def _token():
    """Gateway 접속 토큰: 런타임마다 한 번 생성해 파일에 보관 (화면에는 출력하지 않음)"""
    if not TOKEN_FILE.exists():
        TOKEN_FILE.write_text(secrets.token_urlsafe(32))
        TOKEN_FILE.chmod(0o600)
    return TOKEN_FILE.read_text().strip()


def _env():
    env = os.environ.copy()
    env["OPENCLAW_GATEWAY_TOKEN"] = _token()
    env.setdefault("TZ", "Asia/Seoul")
    if not env.get("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY 환경 변수가 없습니다. Colab Secrets를 확인하세요.")
    return env


def cli(*args, check=True, timeout=600, quiet=False):
    """openclaw CLI 실행 → stdout 문자열 반환"""
    r = subprocess.run(["openclaw", *map(str, args)], env=_env(), capture_output=True,
                       text=True, timeout=timeout)
    if check and r.returncode != 0:
        print(r.stdout[-3000:]); print(r.stderr[-3000:])
        raise RuntimeError(f"openclaw {' '.join(map(str, args[:3]))} … 실패 (exit {r.returncode})")
    if not quiet and r.stderr.strip() and r.returncode != 0:
        print(r.stderr[-1500:])
    return r.stdout


# ─────────────────────────── 온보딩 ───────────────────────────
def setup(seed_files=None):
    """비대화형 온보딩. seed_files={"SOUL.md": "...", ...} 를 주면 첫 실행 전에 워크스페이스에 미리 씁니다."""
    if (STATE / "openclaw.json").exists():
        print("✅ 이미 온보딩됨:", STATE / "openclaw.json")
    else:
        out = cli("onboard", "--non-interactive", "--accept-risk", "--skip-health",
                  "--mode", "local",
                  "--auth-choice", "openai-api-key",
                  "--secret-input-mode", "ref",                 # 키는 설정 파일에 평문 저장하지 않고 환경 변수 참조로
                  "--gateway-auth", "token",
                  "--gateway-token-ref-env", "OPENCLAW_GATEWAY_TOKEN",
                  "--skip-bootstrap",                           # 기본 워크스페이스 파일 대신 우리가 직접 작성
                  "--skip-channels", "--skip-ui", "--skip-hooks", "--skip-search", "--skip-skills")
        print(out[-1500:])
        print("✅ 온보딩 완료")
    # 실습용 설정: OpenAI 호환 HTTP 엔드포인트 켜기
    cli("config", "set", "gateway.http.endpoints.chatCompletions.enabled", "true", "--strict-json")
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    if (WORKSPACE / "BOOTSTRAP.md").exists():          # 첫 실행 의식(ritual) 파일은 실습에서 사용하지 않음
        (WORKSPACE / "BOOTSTRAP.md").unlink()
    for rel, text in (seed_files or {}).items():
        write_ws(rel, text)
        print("📝 seed:", rel)


# ─────────────────────────── Gateway 실행 ───────────────────────────
def is_ready():
    try:
        return requests.get(f"{BASE_URL}/readyz", timeout=2).status_code == 200
    except requests.RequestException:
        return False


def start(timeout=240):
    if is_ready():
        print("✅ Gateway 이미 실행 중:", BASE_URL)
        return
    log = open(LOG, "w")
    subprocess.Popen(["openclaw", "gateway", "run"], stdout=log, stderr=subprocess.STDOUT, env=_env())
    t0 = time.time()
    while time.time() - t0 < timeout:
        if is_ready():
            print(f"✅ Gateway 준비 완료 ({time.time() - t0:.0f}초): {BASE_URL}")
            return
        time.sleep(2)
    logs(60)
    raise RuntimeError("Gateway가 제한 시간 안에 준비되지 않았습니다. 위 로그를 확인하세요.")


def stop():
    subprocess.run(["pkill", "-TERM", "-f", "openclaw-gateway|openclaw gateway run"], check=False)
    for _ in range(40):
        try:
            requests.get(f"{BASE_URL}/healthz", timeout=1)
            time.sleep(1)
        except requests.RequestException:
            break
    time.sleep(1)


def restart():
    stop(); start()


def config_set(path, value, restart_after=True):
    """설정 변경: Gateway 정지 → openclaw config set → 재시작"""
    running = is_ready()
    if running:
        stop()
    v = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    cli("config", "set", path, v, "--strict-json")
    shown = re.sub(r'("(?:token|botToken|password)"\s*:\s*")[^"]+', r'\1***', v)   # 비밀 값은 가려서 출력
    print(f"⚙️  {path} = {shown}")
    if running and restart_after:
        start()


def logs(n=40, grep=None):
    lines = LOG.read_text(errors="ignore").splitlines() if LOG.exists() else []
    if grep:
        lines = [l for l in lines if re.search(grep, l, re.I)]
    print("\n".join(lines[-n:]))


# ─────────────────────────── 에이전트 호출 ───────────────────────────
def agent(message, session="colab-main", agent_id="main", show_tools=True, timeout=600):
    """CLI(Gateway 경유)로 한 턴 실행: openclaw agent --agent main --session-key ... --message ... --json"""
    out = cli("agent", "--agent", agent_id, "--session-key", session,
              "--message", message, "--json", timeout=timeout, check=False)
    try:
        d = json.loads(out)
    except json.JSONDecodeError:
        print(out[-2000:]); return None
    payloads = d.get("payloads") or d.get("result", {}).get("payloads") or []
    text = "\n".join(p.get("text") or "" for p in payloads).strip() or d.get("final", "")
    meta = d.get("meta") or d.get("result", {}).get("meta") or {}
    tools = (meta.get("toolSummary") or d.get("toolSummary") or {}).get("tools", [])
    print("🙋", message)
    if show_tools and tools:
        print("🛠️  사용한 도구:", ", ".join(tools))
    print("🦞", text, "\n")
    return d


_client = None


def chat(message, user="colab-student", model="openclaw", history=None):
    """OpenAI 호환 API로 대화. 같은 user 값이면 같은 세션(대화 기억)을 이어갑니다."""
    global _client
    if _client is None:
        from openai import OpenAI
        _client = OpenAI(base_url=f"{BASE_URL}/v1", api_key=_token())
    messages = (history or []) + [{"role": "user", "content": message}]
    r = _client.chat.completions.create(model=model, messages=messages, user=user)
    return r.choices[0].message.content


# ─────────────────────────── 워크스페이스 ───────────────────────────
def write_ws(rel, text):
    p = WORKSPACE / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    return p


def read_ws(rel):
    p = WORKSPACE / rel
    return p.read_text(encoding="utf-8") if p.exists() else f"(없음: {rel})"


def tree(root=None, max_depth=3):
    root = Path(root or WORKSPACE)
    for p in sorted(root.rglob("*")):
        depth = len(p.relative_to(root).parts)
        if depth > max_depth or any(part.startswith(".") for part in p.relative_to(root).parts):
            continue
        print("    " * (depth - 1) + ("📁 " if p.is_dir() else "📄 ") + p.name)


def automation_id(output):
    """automations create 의 JSON 출력에서 작업 ID 꺼내기"""
    try:
        d = json.loads(output)
    except json.JSONDecodeError:
        m = re.search(r'"(?:id|jobId)"\s*:\s*"([^"]+)"', output)
        return m.group(1) if m else None
    for cand in (d, d.get("job", {}), d.get("result", {}), (d.get("result") or {}).get("job", {})):
        if isinstance(cand, dict):
            for k in ("id", "jobId"):
                if isinstance(cand.get(k), str):
                    return cand[k]
    return None


def check_memory_trust():
    """MEMORY.md / USER.md 가 '신뢰할 수 없음'으로 격리되었는지 로그에서 확인"""
    hits = [l for l in (LOG.read_text(errors="ignore").splitlines() if LOG.exists() else [])
            if "memory provenance is untrusted" in l]
    print("⚠️  격리된 메모리 파일이 있습니다:\n" + "\n".join(hits[-5:]) if hits else "✅ 메모리 파일 격리 경고 없음")
