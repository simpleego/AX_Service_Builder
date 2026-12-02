"""E2E(종단 간) 테스트: 사용자가 터미널에서 실행하는 것과 똑같이 프로그램을 실행해 본다."""
import json
import os
import subprocess
import sys
from pathlib import Path

DAY3 = Path(__file__).resolve().parent.parent


def test_reviewer_cli_end_to_end(tmp_path):
    report = tmp_path / "report.json"
    env = {**os.environ, "MOCK_MODE": "1", "PYTHONIOENCODING": "utf-8"}

    result = subprocess.run(
        [sys.executable, "reviewer.py", "sample_code.py", "--out", str(report)],
        cwd=DAY3, env=env, capture_output=True, text=True, encoding="utf-8",
    )

    assert result.returncode == 0, result.stderr        # 정상 종료
    assert "리포트 저장" in result.stdout                 # 화면 출력 확인
    data = json.loads(report.read_text(encoding="utf-8"))  # 파일 생성 확인
    assert data["file"] == "sample_code.py"
    assert len(data["reviews"]) == 2                     # claude, gpt 두 개
