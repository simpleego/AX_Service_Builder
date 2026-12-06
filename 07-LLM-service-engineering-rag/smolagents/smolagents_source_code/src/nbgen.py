"""노트북 생성 헬퍼 (강의자료 빌드용)"""

from pathlib import Path

import nbformat
from nbformat import v4 as nbf

HERE = Path(__file__).parent
LAB_SRC = (HERE / "lab.py").read_text(encoding="utf-8")


def md(text: str):
    return nbf.new_markdown_cell(text.strip("\n"))


def code(text: str):
    return nbf.new_code_cell(text.strip("\n"))


def install_cells(extra_pip: str = ""):
    """설치 + lab.py 생성 + 임포트."""
    return [
        md(
            """
### 0) 환경 준비 (Colab 기준 1~2분)

아래 셀을 위에서부터 실행하세요. `lab.py`는 이 강의의 실습 도우미입니다.
**API 키가 없어도** 대본 모델(ScriptedModel)로 대부분의 실습이 그대로 돌아갑니다.
"""
        ),
        code(
            f'!pip install -q "smolagents==1.26.0" pandas matplotlib {extra_pip}'.strip()
        ),
        code("%%writefile lab.py\n" + LAB_SRC),
        code("import lab\nprint('lab.py 준비 완료 | 실제 LLM 사용 가능:', lab.USE_REAL_LLM)"),
    ]


def write(path, cells):
    nb = nbf.new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
            "colab": {"provenance": [], "toc_visible": True},
        },
    )
    nbformat.write(nb, str(path))
    print("wrote", path)
