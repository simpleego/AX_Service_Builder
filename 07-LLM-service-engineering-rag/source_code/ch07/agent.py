  from typing import Dict, Any

  class AnalyzerAgent:
  """
    사용자 질문을 분석하는 에이전트.
    의도(intent)와 키워드를 추출합니다.
    """

    def __init__(self):
        # 의도 분류를 위한 키워드 매핑
        self.intent_keywords = {
            "restaurant_inquiry": ["맛집", "식당", "음식", "먹", "레스토랑", "카페"],
            "weather_inquiry": ["날씨", "기온", "비", "눈", "맑", "흐림"],
            "navigation_inquiry": ["길", "경로", "어떻게 가", "위치", "찾아가"],
            "reservation_inquiry": ["예약", "예매", "부킹", "티켓"],
        }

    async def analyze(self, question: str) -> Dict[str, Any]:
        """
        질문을 분석하여 의도와 키워드를 추출합니다.

        Args:
            question: 사용자의 질문 텍스트

        Returns:
            분석 결과 딕셔너리 (의도, 카테고리, 키워드, 신뢰도)
        """
        question_lower = question.lower()

        # 의도 분류
        detected_intent = "general_inquiry"
        detected_category = "일반"
        max_matches = 0

        for intent, keywords in self.intent_keywords.items():
            matches = sum(1 for kw in keywords if kw in question_lower)
            if matches > max_matches:
                max_matches = matches
                detected_intent = intent
