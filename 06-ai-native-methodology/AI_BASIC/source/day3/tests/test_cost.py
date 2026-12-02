import pytest

from cost import calculate_cost


def test_basic_cost():
    # 입력 100만 토큰 × $4 + 출력 100만 토큰 × $20 = $24
    assert calculate_cost(1_000_000, 1_000_000, 4.0, 20.0) == 24.0


def test_zero_tokens():
    assert calculate_cost(0, 0, 4.0, 20.0) == 0.0


def test_small_request():
    # 입력 1,000 토큰, 출력 500 토큰 → 0.004 + 0.01 = 0.014
    assert calculate_cost(1_000, 500, 4.0, 20.0) == pytest.approx(0.014)


def test_negative_tokens_raise_error():
    with pytest.raises(ValueError):
        calculate_cost(-1, 0, 4.0, 20.0)


@pytest.mark.parametrize("inp, out, expected", [
    (1_000_000, 0, 4.0),
    (0, 1_000_000, 20.0),
    (500_000, 500_000, 12.0),
])
def test_many_cases(inp, out, expected):
    assert calculate_cost(inp, out, 4.0, 20.0) == pytest.approx(expected)
