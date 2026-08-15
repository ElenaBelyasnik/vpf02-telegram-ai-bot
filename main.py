import asyncio

from bot.bot import BotApp


async def main():
    """Точка входа приложения."""
    bot_app = BotApp()
    bot_app.setup()
    await bot_app.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен")
