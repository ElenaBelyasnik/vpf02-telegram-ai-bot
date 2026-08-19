"""Модуль для отображения меню и ввода данных пользователя."""

import json
from typing import Optional

from utils.color_utils import Colors


def load_prompts(filepath: str = "prompts.json") -> list[dict]:
    """Загрузка промптов из JSON-файла.

    Args:
        filepath: Путь к файлу prompts.json.

    Returns:
        Список промптов.

    Raises:
        FileNotFoundError: Если файл не найден.
        json.JSONDecodeError: Если файл содержит невалидный JSON.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("prompts", [])


def get_temperature() -> float:
    """Запрос значения temperature у пользователя.

    Returns:
        Значение temperature (по умолчанию 0.7).
    """
    while True:
        try:
            value = input(f"{Colors.BOLD}Введите temperature (0.0-1.0, по умолчанию 0.7): {Colors.ENDC}")
            value = value.strip()
            if value == "":
                return 0.7
            temp = float(value)
            if 0.0 <= temp <= 1.0:
                return temp
            Colors.print_warning("Temperature должно быть от 0.0 до 1.0.")
        except ValueError:
            Colors.print_warning("Введите корректное число (например, 0.7).")


def get_max_tokens() -> int:
    """Запрос значения max_tokens у пользователя.

    Returns:
        Значение max_tokens (по умолчанию 1000).
    """
    while True:
        try:
            value = input(f"{Colors.BOLD}Введите max-tokens (по умолчанию 1000): {Colors.ENDC}")
            value = value.strip()
            if value == "":
                return 1000
            tokens = int(value)
            if tokens > 0:
                return tokens
            Colors.print_warning("max-tokens должно быть больше 0.")
        except ValueError:
            Colors.print_warning("Введите корректное целое число.")


def get_test_question(prompt: dict) -> str:
    """Возвращает тестовый вопрос из промпта (без запроса у пользователя).

    Args:
        prompt: Данные промпта.

    Returns:
        Тестовый вопрос.
    """
    return prompt.get("test_input", "")
