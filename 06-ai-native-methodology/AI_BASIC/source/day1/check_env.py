import sys
import importlib

print(f"Python 버전: {sys.version.split()[0]}")

if sys.version_info < (3, 10):
    print("⚠️ Python 3.10 이상이 필요합니다.")

packages = ["openai", "anthropic", "dotenv", "requests", "tiktoken", "pytest"]

for name in packages:
    try:
        module = importlib.import_module(name)
        version = getattr(module, "__version__", "버전 정보 없음")
        print(f"  ✅ {name:10} {version}")
    except ImportError:
        print(f"  ❌ {name:10} 설치되지 않음 → pip install -r requirements.txt")
