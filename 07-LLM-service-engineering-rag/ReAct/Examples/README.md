# 3장. ReAct와 펑션 콜링 에이전트 — 실습 패키지

AI 입문 개발자 대상 강의 교안과 실행 가능한 실습 코드 모음입니다.

## 폴더 구성

```
react-course/
├── 03_ReAct_에이전트_교안.md      강의 교안 본문 (그림 13개 포함)
├── assets/                        SVG 그림 13개
├── code/
│   ├── react_agent_lab.ipynb      코랩에서 바로 실행하는 실습 노트북
│   ├── nuri_agent.py              노트북에서 뽑아낸 실행 모듈 (CLI 지원)
│   └── app.py                     두 에이전트를 한 화면에서 비교하는 Gradio 앱
└── README.md
```

## 코랩에서 실습하기 (권장)

1. [Google Colab](https://colab.research.google.com)에서 `code/react_agent_lab.ipynb` 업로드
2. 왼쪽 열쇠 아이콘(Secrets)에 `OPENAI_API_KEY` 추가 후 노트북 액세스 허용
3. 위에서부터 순서대로 실행. 3.2는 ReAct, 3.3은 펑션 콜링 파트입니다.

데이터는 노트북이 직접 생성합니다(`data/docs.json` 12건, `data/orders.csv` 8건). 외부 다운로드가 없어 네트워크 없이도 재현됩니다.

## 로컬(맥/윈도우)에서 실습하기

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install openai gradio numpy python-dotenv

# .env 파일에 키 저장
echo "OPENAI_API_KEY=sk-..." > .env

python nuri_agent.py "O-1005 주문 지금 반품할 수 있나요?"
python app.py                    # http://127.0.0.1:7860
```

## 사용 모델

- 생성: `gpt-4.1-mini`
- 임베딩: `text-embedding-3-small`

`nuri_agent.py` 상단의 `MODEL`, `EMBED_MODEL` 상수만 바꾸면 다른 모델로 교체됩니다.

## 참고

- ReAct 원논문: <https://arxiv.org/abs/2210.03629>
- RAG 원논문: <https://arxiv.org/abs/2005.11401>
- OpenAI 펑션 콜링 가이드: <https://developers.openai.com/api/docs/guides/function-calling>
- Gradio 6 마이그레이션: <https://gradio.app/api/markdown/guide/gradio-6-migration-guide>
