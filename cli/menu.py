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


def display_prompts_menu(prompts: list[dict]) -> None:
    """Отображение меню со списком доступных промптов.

    Args:
        prompts: Список промптов для отображения.
    """
    Colors.print_header("Доступные промпты")

    for i, prompt in enumerate(prompts, start=1):
        print(f"\n{Colors.BOLD}{i}. {prompt['name']}{Colors.ENDC}")
        print(f"  {Colors.OKBLUE}Роль:{Colors.ENDC} {prompt['role']}")
        print(f"  {Colors.OKBLUE}Контекст:{Colors.ENDC} {prompt['context']}")
        print(f"  {Colors.OKBLUE}Формат ответа:{Colors.ENDC} {prompt.get('format', 'Не указан')}")
        print(f"  {Colors.OKBLUE}Тестовый вопрос:{Colors.ENDC} {prompt.get('test_input', 'Не указан')}")
        if i < len(prompts):
            print(f"{Colors.BOLD}{'-' * 50}{Colors.ENDC}")


def display_main_menu() -> None:
    """Отображение главного меню."""
    print(f"\n{Colors.BOLD}{'=' * 50}{Colors.ENDC}")
    print(f"{Colors.BOLD}  Главное меню{Colors.ENDC}")
    print(f"{Colors.BOLD}{'=' * 50}{Colors.ENDC}")
    print(f"{Colors.OKGREEN}1.{Colors.ENDC} Выбрать промпт")
    print(f"{Colors.OKGREEN}2.{Colors.ENDC} Сравнить ответы")
    print(f"{Colors.WARNING}0.{Colors.ENDC} Выход")
    print(f"{Colors.BOLD}{'=' * 50}{Colors.ENDC}\n")


def get_prompt_choice(prompts: list[dict]) -> Optional[int]:
    """Запрос выбора промпта у пользователя.

    Args:
        prompts: Список доступных промптов.

    Returns:
        Номер выбранного промпта (1-based) или None при отмене.
    """
    while True:
        try:
            choice = input(f"{Colors.BOLD}Выберите промпт (1-{len(prompts)}, 0 для выхода): {Colors.ENDC}")
            choice = choice.strip().lower()

            if choice in ("0", "q", "выход"):
                return None

            num = int(choice)
            if 1 <= num <= len(prompts):
                return num

            Colors.print_warning(f"Введите число от 1 до {len(prompts)} или 0 для выхода.")
        except ValueError:
            Colors.print_warning("Введите корректное число.")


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


def get_user_input(prompt: dict) -> str:
    """Запрос вопроса у пользователя.

    Показывает тестовый вопрос и предлагает использовать его.

    Args:
        prompt: Данные выбранного промпта.

    Returns:
        Вопрос для отправки в AI.
    """
    test_input = prompt.get("test_input", "Введите ваш вопрос:")

    Colors.print_section("Вопрос")
    print(f"{Colors.BOLD}Доступен текстовый вопрос:{Colors.ENDC}")
    print(f"  {Colors.OKBLUE}{test_input}{Colors.ENDC}")

    while True:
        use_test = input(f"\n{Colors.BOLD}Использовать тестовый вопрос? (y/n, по умолчанию y): {Colors.ENDC}")
        use_test = use_test.strip().lower()

        if use_test in ("y", "yes", "да", ""):
            Colors.print_success("Используем тестовый вопрос.")
            return test_input
        elif use_test in ("n", "no", "нет"):
            user_question = input(f"{Colors.BOLD}Введите ваш вопрос: {Colors.ENDC}")
            if user_question.strip():
                return user_question.strip()
            Colors.print_warning("Вопрос не может быть пустым.")
        else:
            Colors.print_warning("Введите y или n.")
