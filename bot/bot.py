import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.session.aiohttp import AiohttpSession

from config import settings
from bot.router import main_router
from utils.context_manager import ContextManager
from utils.api_client import APIClient
from handlers.start import set_app_dependencies


class BotApp:
    """Основной класс приложения бота."""

    def __init__(self):
        # Проверяем переменные окружения прокси
        proxy_url = os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY") or os.getenv("http_proxy") or os.getenv("https_proxy")

        if proxy_url:
            # Используем прокси
            session = AiohttpSession(timeout=30, proxy=proxy_url)
            self.bot = Bot(token=settings.BOT_TOKEN, session=session)
        else:
            # Без прокси
            self.bot = Bot(token=settings.BOT_TOKEN)

        self.dp = Dispatcher()
        self.context_manager = ContextManager()
        self.api_client = APIClient()

    def setup(self):
        """Настройка бота: регистрация роутеров и зависимостей."""
        # Передаём зависимости в обработчики
        set_app_dependencies(self.context_manager, self.api_client)
        self.dp.include_router(main_router)

    async def start(self):
        """Запуск бота."""
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(message)s",
        )
        logging.info("Бот запущен...")
        await self.dp.start_polling(self.bot)

    async def stop(self):
        """Остановка бота."""
        await self.bot.session.close()
