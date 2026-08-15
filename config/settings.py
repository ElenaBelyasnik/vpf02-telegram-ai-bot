import os
from dotenv import load_dotenv

# Загрузка переменных окружения из .env
load_dotenv()

# Токен Telegram-бота
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Ключ API GenAPI
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Base URL для GenAPI
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.gen-api.ru/v1/")

# Проверка наличия обязательных переменных
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не найден в переменных окружения. Создайте файл .env")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY не найден в переменных окружения. Создайте файл .env")
