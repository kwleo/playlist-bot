import json
import re
import google.generativeai as genai
from config import GEMINI_API_KEY

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-pro")


async def analyze_mood_and_recommend(mood_text: str, weather: dict) -> dict:
    prompt = f"""
당신은 음악 큐레이터입니다.

[사용자의 오늘 기분]
{mood_text}

[현재 날씨]
- 도시: {weather['city']}
- 날씨: {weather['description']}
- 기온: {weather['temp']}°C (체감 {weather['feels_like']}°C)
- 습도: {weather['humidity']}%

위 기분과 날씨를 종합하여 어울리는 음악을 추천해주세요.

다음 JSON 형식으로만 답변하세요 (다른 텍스트 없이):
{{
  "genre": "장르명 (영어, 예: Lo-fi Hip Hop, Jazz, Classical, Indie Pop 등)",
  "genre_kr": "한국어 장르명",
  "mood_summary": "기분 한 줄 요약 (20자 이내)",
  "reason": "이 음악을 추천하는 이유 (2~3문장)",
  "search_query": "YouTube 검색어 (영어, 예: lofi hip hop chill beats playlist)",
  "emoji": "분위기를 표현하는 이모지 1~2개"
}}
"""
    response = await model.generate_content_async(prompt)
    text = response.text.strip()

    match = re.search(r'\{.*\}', text, re.DOTALL)
    if match:
        return json.loads(match.group())
    raise ValueError(f"Gemini 응답 파싱 실패: {text}")
