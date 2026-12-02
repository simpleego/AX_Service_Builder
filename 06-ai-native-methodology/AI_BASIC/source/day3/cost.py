"""토큰 사용량으로 API 비용을 계산하는 함수 (테스트 연습용)"""


def calculate_cost(input_tokens: int, output_tokens: int,
                   input_price: float, output_price: float) -> float:
    """비용(달러)을 계산한다. 가격은 100만 토큰당 달러."""
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("토큰 수는 0 이상이어야 합니다.")
    cost = (input_tokens * input_price + output_tokens * output_price) / 1_000_000
    return round(cost, 6)
