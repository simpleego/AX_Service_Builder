"""n8n_colab.py — Colab에서 n8n을 실행하고, 워크플로우를 코드로 만들고 배포하는 도우미

주요 기능
  start() / stop()          n8n 서버 실행·종료 (백그라운드)
  Flow                      워크플로우를 파이썬 코드로 만드는 빌더
  deploy(*flows)            워크플로우 가져오기(import) + 게시(publish) + 재시작
  call(path, data)          웹훅 호출 (POST /webhook/<path>)
  open_ui()                 cloudflared 터널로 n8n 편집기(UI) 열기
"""
import hashlib, json, os, re, shutil, subprocess, tempfile, time, uuid

import requests

BASE_URL = "http://localhost:5678"
DATA_DIR = "/content/n8n_data"
LOG_FILE = "/content/n8n.log"
EXPORT_DIR = "/content/workflows"          # 배포한 워크플로우 JSON 사본 (UI에서 가져오기 가능)

B = "n8n-nodes-base."                      # 기본 노드 접두어
L = "@n8n/n8n-nodes-langchain."            # AI(LangChain) 노드 접두어

OPENAI_CRED = {"id": "openaiColabCred1", "name": "OpenAI (Colab)"}

_ENV = {
    "N8N_USER_FOLDER": DATA_DIR,
    "N8N_PORT": "5678",
    "GENERIC_TIMEZONE": "Asia/Seoul",
    "TZ": "Asia/Seoul",
    "N8N_DIAGNOSTICS_ENABLED": "false",
    "N8N_PERSONALIZATION_ENABLED": "false",
    "N8N_VERSION_NOTIFICATIONS_ENABLED": "false",
    "N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS": "true",
    "N8N_PROXY_HOPS": "1",                 # cloudflared 터널 뒤에서 실행
}


def _env():
    env = os.environ.copy()
    env.update(_ENV)
    return env


# ─────────────────────────────── 서버 실행 ───────────────────────────────
def is_running():
    try:
        return requests.get(f"{BASE_URL}/healthz", timeout=2).ok
    except requests.RequestException:
        return False


def start(timeout=240):
    """n8n을 백그라운드로 실행하고, 편집기가 준비될 때까지 기다린다."""
    if is_running():
        print("✅ n8n 이미 실행 중:", BASE_URL)
        return
    os.makedirs(DATA_DIR, exist_ok=True)
    log = open(LOG_FILE, "w")
    subprocess.Popen(["n8n", "start"], stdout=log, stderr=subprocess.STDOUT, env=_env())
    t0 = time.time()
    while time.time() - t0 < timeout:
        text = open(LOG_FILE, encoding="utf-8", errors="ignore").read()
        if "Editor is now accessible" in text and is_running():
            time.sleep(3)                   # 게시된 워크플로우의 웹훅 등록 대기
            print(f"✅ n8n 실행 완료 ({time.time() - t0:.0f}초): {BASE_URL}")
            return
        time.sleep(2)
    print(open(LOG_FILE, encoding="utf-8", errors="ignore").read()[-3000:])
    raise RuntimeError("n8n이 제한 시간 안에 시작되지 않았습니다. 위 로그를 확인하세요.")


def stop():
    subprocess.run(["pkill", "-f", "n8n start"], check=False)
    for _ in range(30):
        if not is_running():
            break
        time.sleep(1)
    time.sleep(2)


def logs(n=40):
    print("\n".join(open(LOG_FILE, encoding="utf-8", errors="ignore").read().splitlines()[-n:]))


def _cli(*args, check=True):
    r = subprocess.run(["n8n", *args], env=_env(), capture_output=True, text=True)
    if check and r.returncode != 0:
        print(r.stdout[-2000:], r.stderr[-2000:])
        raise RuntimeError(f"n8n {' '.join(args)} 실패")
    return r


# ─────────────────────────────── 워크플로우 빌더 ───────────────────────────────
def _stable_id(text, n=16):
    return hashlib.md5(text.encode()).hexdigest()[:n]


AI_KINDS = ("ai_languageModel", "ai_memory", "ai_tool", "ai_outputParser",
            "ai_embedding", "ai_document", "ai_textSplitter", "ai_vectorStore")


class Flow:
    """워크플로우를 코드로 만든다.

    f = Flow("01 Hello")
    f.add("Webhook", B + "webhook", 2.1, {...})
    f.add("Respond", B + "respondToWebhook", 1.5, {...})
    f.chain("Webhook", "Respond")
    """

    def __init__(self, name, publish=True):
        self.name, self.publish = name, publish
        self.id = _stable_id("wf:" + name)
        self.nodes, self.connections = [], {}
        self._x, self._subs = 0, 0

    def add(self, name, type_, version, params=None, creds=None, pos=None, sub=False):
        if pos is None:
            if sub:                                   # AI 하위 노드는 부모 아래 줄에 배치
                pos = (self._x - 380 + 160 * self._subs, 240)
                self._subs += 1
            else:
                pos = (self._x, 0)
                self._x += 280
                self._subs = 0
        node = {
            "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"{self.name}/{name}")),
            "name": name, "type": type_, "typeVersion": version,
            "position": list(pos), "parameters": params or {},
        }
        if type_ in (B + "webhook", L + "mcpTrigger"):
            node["webhookId"] = str(uuid.uuid5(uuid.NAMESPACE_URL, f"hook/{self.name}/{name}"))
        if creds:
            node["credentials"] = creds
        self.nodes.append(node)
        return name

    def link(self, src, dst, kind="main", out=0, inp=0):
        outs = self.connections.setdefault(src, {}).setdefault(kind, [])
        while len(outs) <= out:
            outs.append([])
        outs[out].append({"node": dst, "type": kind, "index": inp})

    def chain(self, *names):
        for a, b in zip(names, names[1:]):
            self.link(a, b)

    def to_json(self):
        return {"id": self.id, "name": self.name, "nodes": self.nodes,
                "connections": self.connections, "active": False,
                "settings": {"executionOrder": "v1"}, "pinData": {}}

    def save(self, folder=EXPORT_DIR):
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, re.sub(r"[^\w\-]+", "_", self.name) + ".json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.to_json(), f, ensure_ascii=False, indent=2)
        return path

    def needs_openai(self):
        return any("openAiApi" in n.get("credentials", {}) for n in self.nodes)


# ─────────── 자주 쓰는 노드 조각 ───────────
def webhook_params(path, method="POST"):
    return {"httpMethod": method, "path": path, "responseMode": "responseNode", "options": {}}


def respond_json(body_expr):
    """body_expr 예: '={{ { "message": $json.greeting } }}'"""
    return {"respondWith": "json", "responseBody": body_expr, "options": {}}


def openai_model(model="gpt-4o-mini", temperature=0.2):
    params = {"model": {"__rl": True, "mode": "list", "value": model},
              "options": {"temperature": temperature}}
    return params, {"openAiApi": OPENAI_CRED}


# ─────────────────────────────── 배포 ───────────────────────────────
def deploy(*flows):
    """워크플로우를 n8n에 가져오고(import) 게시(publish)한 뒤 재시작한다."""
    tmp = tempfile.mkdtemp()
    for f in flows:
        f.save(tmp)
        f.save()                                       # /content/workflows 에도 사본 저장
    if any(f.needs_openai() for f in flows):
        key = os.environ.get("OPENAI_API_KEY", "")
        if not key:
            raise RuntimeError("OPENAI_API_KEY 환경 변수가 없습니다. Colab Secrets를 확인하세요.")
        cred = [{**OPENAI_CRED, "type": "openAiApi", "data": {"apiKey": key}}]
        with open(os.path.join(tmp, "_cred.json"), "w") as fp:
            json.dump(cred, fp)
    print("⏸️  n8n 정지 → 가져오기 → 게시 → 재시작")
    stop()
    if os.path.exists(os.path.join(tmp, "_cred.json")):
        _cli("import:credentials", f"--input={os.path.join(tmp, '_cred.json')}")
        os.remove(os.path.join(tmp, "_cred.json"))     # 키가 담긴 임시 파일 즉시 삭제
    _cli("import:workflow", "--separate", f"--input={tmp}")
    for f in flows:
        if f.publish:
            r = _cli("publish:workflow", f"--id={f.id}", check=False)
            status = "게시 완료" if r.returncode == 0 else "게시 생략(트리거 없음 등)"
            print(f"   📦 {f.name}  (id={f.id})  {status}")
        else:
            print(f"   📦 {f.name}  (id={f.id})  저장만 함")
    shutil.rmtree(tmp, ignore_errors=True)
    start()


# ─────────────────────────────── 호출 ───────────────────────────────
def call(path, data=None, method="POST", timeout=180):
    """프로덕션 웹훅 호출: {BASE_URL}/webhook/<path>"""
    r = requests.request(method, f"{BASE_URL}/webhook/{path}", json=data, timeout=timeout)
    try:
        return r.json()
    except ValueError:
        return {"status": r.status_code, "text": r.text}


def show(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


# ─────────────────────────────── 편집기(UI) 열기 ───────────────────────────────
def open_ui():
    """cloudflared 임시 터널로 n8n 편집기를 외부 URL로 연다 (계정 불필요)."""
    exe = "/content/cloudflared"
    if not os.path.exists(exe):
        subprocess.run(["wget", "-q", "-O", exe,
                        "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64"],
                       check=True)
        os.chmod(exe, 0o755)
    log = "/content/cloudflared.log"
    subprocess.Popen([exe, "tunnel", "--url", BASE_URL, "--no-autoupdate"],
                     stdout=open(log, "w"), stderr=subprocess.STDOUT)
    for _ in range(60):
        m = re.search(r"https://[a-z0-9\-]+\.trycloudflare\.com", open(log).read())
        if m:
            print("🌐 n8n 편집기:", m.group(0))
            print("   처음 접속하면 관리자(owner) 계정을 만드세요. 코드로 배포한 워크플로우가 목록에 보입니다.")
            return m.group(0)
        time.sleep(1)
    raise RuntimeError("터널 주소를 얻지 못했습니다. /content/cloudflared.log 를 확인하세요.")
