# RNN 입문 강의 자료

입문 개발자를 위한 순환 신경망(RNN) 강의 교안과 실습 코드입니다.

| 파일 | 설명 |
|---|---|
| [RNN_lecture.md](RNN_lecture.md) | 강의 교안 (이론 · 시각화 · 단계별 실습 · 한계 · LSTM 도입) |
| [rnn_practice.ipynb](rnn_practice.ipynb) | 실습 노트북 (실행 결과 포함, Colab에서 바로 실행 가능) |
| [code/](code/) | 단계별 실습 스크립트 `step1` ~ `step7` |
| [images/](images/) | 교안에 사용된 그림 |

## 실행 방법

```bash
pip install torch numpy matplotlib
python code/step1_rnn_cell_numpy.py
```

모든 코드는 CPU만으로 각각 수 초 안에 실행됩니다.
