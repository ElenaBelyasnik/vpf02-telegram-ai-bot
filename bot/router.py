from aiogram import Router

from handlers.start import start_router

# Главный роутер (объединяет все под-роутеры)
main_router = Router()

# Подключение роутеров обработчиков
main_router.include_routers(start_router)
