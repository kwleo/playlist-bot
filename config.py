import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENWEATHER_KEY = os.getenv("OPENWEATHER_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEFAULT_CITY = os.getenv("DEFAULT_CITY", "Seoul")
ALLOWED_USER_IDS = {7182419728, 7706672156}
