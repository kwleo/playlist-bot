import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from config import TELEGRAM_TOKEN, ALLOWED_USER_IDS
from services.weather import get_weather
from services.mood_analyzer import analyze_mood_and_recommend
from services.music import get_youtube_search_url, get_youtube_music_url

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# 유저별 도시 저장 (in-memory)
user_cities: dict[int, str] = {}


def is_allowed(update: Update) -> bool:
    return update.effective_user.id in ALLOWED_USER_IDS


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    await update.message.reply_text(
        "🎵 *leoplaylist\\_bot*\n\n"
        "오늘 하루 기분을 자유롭게 적어보세요.\n"
        "현재 날씨와 기분을 분석해서 어울리는 음악을 추천해드릴게요!\n\n"
        "📍 도시 변경: `/city 도시명` (기본: Seoul)\n"
        "예시: `/city Busan`",
        parse_mode="Markdown",
    )


async def set_city(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    if not context.args:
        await update.message.reply_text(
            "사용법: `/city 도시명`\n예: `/city Busan`", parse_mode="Markdown"
        )
        return

    city = " ".join(context.args)
    user_id = update.effective_user.id

    try:
        weather = await get_weather(city)
        user_cities[user_id] = city
        await update.message.reply_text(
            f"✅ 도시가 *{weather['city']}* 로 설정되었습니다.", parse_mode="Markdown"
        )
    except Exception:
        await update.message.reply_text(
            f"❌ '{city}' 를 찾을 수 없습니다. 영문 도시명을 사용해보세요.\n"
            "예: Seoul, Busan, Tokyo, New York"
        )


async def handle_mood(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_allowed(update):
        return
    user_id = update.effective_user.id
    mood_text = update.message.text
    city = user_cities.get(user_id, "Seoul")

    processing_msg = await update.message.reply_text("🎧 기분과 날씨를 분석하는 중...")

    try:
        weather = await get_weather(city)
        result = await analyze_mood_and_recommend(mood_text, weather)

        yt_search = get_youtube_search_url(result["search_query"])
        yt_music = get_youtube_music_url(result["search_query"])

        text = (
            f"{result['emoji']} *오늘의 기분: {result['mood_summary']}*\n\n"
            f"🌤 *날씨* ({weather['city']}): {weather['description']}, {weather['temp']:.1f}°C\n\n"
            f"🎵 *추천 장르*: {result['genre_kr']} ({result['genre']})\n\n"
            f"💬 {result['reason']}"
        )

        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("▶️ YouTube 검색", url=yt_search)],
            [InlineKeyboardButton("🎵 YouTube Music", url=yt_music)],
        ])

        await processing_msg.delete()
        await update.message.reply_text(
            text, parse_mode="Markdown", reply_markup=keyboard
        )

    except Exception as e:
        logging.exception(e)
        await processing_msg.edit_text(
            "⚠️ 분석 중 오류가 발생했습니다. 잠시 후 다시 시도해주세요."
        )


def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("city", set_city))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_mood))
    print("✅ 봇 시작됨. Ctrl+C 로 종료.")
    app.run_polling()


if __name__ == "__main__":
    main()
