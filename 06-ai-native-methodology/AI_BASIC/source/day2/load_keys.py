import os
from dotenv import load_dotenv

load_dotenv()  # .env 파일의 내용을 환경변수로 불러옴

for name in ["OPENAI_API_KEY", "ANTHROPIC_API_KEY"]:
    key = os.getenv(name)
    if key:
        # 키 전체를 출력하지 않는다! 앞 7자리만 확인
        print(f"✅ {name}: {key[:7]}... (길이 {len(key)})")
    else:
        print(f"❌ {name}: 설정되지 않음")
