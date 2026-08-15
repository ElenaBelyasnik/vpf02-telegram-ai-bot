import logging

from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from utils.context_manager import ContextManager
from utils.api_client import APIClient

start_router = Router()


# Глобальные экземпляры — создаются при запуске бота
context_manager: ContextManager | None = None
api_client: APIClient | None = None


def set_app_dependencies(ctx_mgr: ContextManager, client: APIClient):
    """Устанавливает зависимости в обработчиках."""
    global context_manager, api_client
    context_manager = ctx_mgr
    api_client = client


@start_router.message(Command("start"))
async def cmd_start(message: types.Message):
    """Обработчик команды /start"""
    await message.answer(
        "Привет! Я Telegram AI Bot. Я использую модель GenAPI. "
        "Напишите мне сообщение, и я отвечу."
    )


@start_router.message(Command("reset"))
async def cmd_reset(message: types.Message, state: FSMContext):
    """Обработчик команды /reset — очистка контекста."""
    await state.clear()
    context_manager.reset_context(message.from_user.id)
    await message.answer("Контекст диалога очищен.")


@start_router.message(F.text, ~F.command())
async def handle_message(message: types.Message, state: FSMContext):
    """Обработчик обычных текстовых сообщений."""
    user_id = message.from_user.id
    user_text = message.text

    # Сохраняем состояние пользователя
    await state.update_data(user_id=user_id)

    # Добавляем сообщение пользователя в контекст
    context_manager.add_message(user_id, "user", user_text)

    # Получаем контекст для отправки в API
    context = context_manager.get_context(user_id)

    # Получаем ответ от AI
    ai_response = api_client.get_ai_response(context)

    # Добавляем ответ AI в контекст
    context_manager.add_message(user_id, "assistant", ai_response)

    # Отправляем ответ пользователю
    await message.answer(ai_response)
