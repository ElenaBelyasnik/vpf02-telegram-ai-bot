"""Модуль для отправки запросов к AI через GenAPI (OpenAI-совместимый API)."""

import os

from openai import OpenAI

from utils.color_utils import Colors


def create_client() -> OpenAI:
    """Создание и возвращение клиента OpenAI с настройками из переменных окружения.

    Returns:
        Настроенный клиент OpenAI.

    Raises:
        ValueError: Если не заданы OPENAI_API_KEY или OPENAI_BASE_URL.
    """
    api_key = os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("OPENAI_BASE_URL")

    if not api_key:
        raise ValueError("Не задана переменная окружения OPENAI_API_KEY")
    if not base_url:
        raise ValueError("Не задана переменная окружения OPENAI_BASE_URL")

    return OpenAI(
        api_key=api_key,
        base_url=base_url,
    )


def get_model_name() -> str:
    """Получение имени модели из переменных окружения.

    Returns:
        Имя модели (по умолчанию gpt-5-6-luna).
    """
    return os.getenv("OPENAI_MODEL", "gpt-5-6-luna")


def send_ai_request(
    prompt: dict,
    user_question: str,
    temperature: float = 0.7,
    max_tokens: int = 1000,
) -> dict:
    """Отправка запроса к AI и получение ответа.

    Формирует системный промпт на основе данных промпта и отправляет запрос
    через OpenAI-совместимый API GenAPI.

    Args:
        prompt: Словарь с данными промпта (role, context, format и др.).
        user_question: Вопрос пользователя.
        temperature: Параметр температуры (0.0–1.0).
        max_tokens: Максимальное количество токенов в ответе.

    Returns:
        Словарь с ответом и статистикой:
        - answer: текст ответа
        - model: имя модели
        - usage: словарь с количеством токенов
        - role: системная роль
        - temperature: использованная температура
        - max_tokens: использованный лимит токенов
        - prompt_name: имя промпта
    """
    client = create_client()
    model = get_model_name()

    # Формирование системного сообщения
    system_message = prompt["role"]
    if prompt.get("context"):
        system_message += f"\n\n{prompt['context']}"
    if prompt.get("format"):
        system_message += f"\n\n{prompt['format']}"

    # Формирование пользовательского сообщения
    user_message = user_question

    # Добавление few-shot примера для промпта №2
    if prompt.get("example"):
        user_message = f"{prompt['example']}\n\n{user_message}"

    # Отправка запроса
    Colors.print_section("Отправка запроса к AI...")
    print(f"  {Colors.BOLD}Модель:{Colors.ENDC} {model}")
    print(f"  {Colors.BOLD}Temperature:{Colors.ENDC} {temperature}")
    print(f"  {Colors.BOLD}Max tokens:{Colors.ENDC} {max_tokens}")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_message},
            {"role": "user", "content": user_message},
        ],
        temperature=temperature,
        max_tokens=max_tokens,
    )

    # Извлечение ответа и статистики
    answer = response.choices[0].message.content
    usage = response.usage

    return {
        "answer": answer,
        "model": model,
        "usage": {
            "total": usage.total_tokens if usage else 0,
            "prompt": usage.prompt_tokens if usage else 0,
            "completion": usage.completion_tokens if usage else 0,
        },
        "role": prompt["role"],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "prompt_name": prompt["name"],
        "prompt_id": prompt["id"],
    }
