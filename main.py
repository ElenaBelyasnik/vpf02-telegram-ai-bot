"""CLI-приложение для работы с AI-промптами.

Консольная версия инструмента для тестирования промптов.
Позволяет интерактивно отправлять запросы к AI (GenAPI),
сохранять историю и сравнивать результаты.
"""

import os
import sys

from dotenv import load_dotenv

from cli.api_client import send_ai_request
from cli.menu import (
    display_prompts_menu,
    get_max_tokens,
    get_prompt_choice,
    get_temperature,
    get_user_input,
    load_prompts,
)
from cli.statistics import (
    display_statistics,
    get_saved_answers,
    save_statistics,
)
from cli.comparator import compare_answers, display_comparison
from utils.color_utils import Colors


def display_answer(result: dict) -> None:
    """Отображение ответа AI с разбором JSON-структуры.

    Args:
        result: Словарь с ответом и статистикой от api_client.
    """
    Colors.print_section(f"Ответ от AI — {result['prompt_name']}")
    print(f"\n{Colors.BOLD}Ответ:{Colors.ENDC}")

    answer = result["answer"].strip()

    # Пытаемся разобрать JSON и вывести структурированно
    try:
        import json

        data = json.loads(answer)
        if isinstance(data, dict):
            if "title" in data:
                print(f"\n  {Colors.BOLD}{Colors.OKGREEN}Заголовок:{Colors.ENDC} {Colors.BOLD}{data['title']}{Colors.ENDC}")
            if "steps" in data:
                print(f"\n  {Colors.BOLD}{Colors.OKGREEN}Шаги:{Colors.ENDC}")
                for i, step in enumerate(data["steps"], start=1):
                    print(f"    {i}. {step}")
            if "notes" in data:
                print(f"\n  {Colors.BOLD}{Colors.OKGREEN}Заметки:{Colors.ENDC}")
                for note in data["notes"]:
                    print(f"    • {note}")
            return
    except (json.JSONDecodeError, ValueError):
        pass

    # Если JSON не удалось разобрать — выводим как есть
    print(f"\n  {Colors.OKGREEN}{answer}{Colors.ENDC}")


def run_prompt_flow(prompts: list[dict], selected_index: int) -> None:
    """Запуск потока работы с выбранным промптом.

    1. Запрашивает параметры (temperature, max_tokens).
    2. Запрашивает вопрос у пользователя.
    3. Отправляет запрос к AI.
    4. Отображает ответ и статистику.
    5. Сохраняет статистику.

    Args:
        prompts: Список всех промптов.
        selected_index: Индекс выбранного промпта (1-based).
    """
    prompt = prompts[selected_index - 1]

    print(f"\n{Colors.BOLD}Вы выбрали промпт:{Colors.ENDC} {prompt['name']}")

    # Параметры
    temperature = get_temperature()
    max_tokens = get_max_tokens()

    # Вопрос пользователя
    user_question = get_user_input(prompt)

    # Отправка запроса
    Colors.print_section("Отправка запроса к AI...")
    print(f"  {Colors.BOLD}Промпт:{Colors.ENDC} {prompt['name']}")
    print(f"  {Colors.BOLD}Temperature:{Colors.ENDC} {temperature}")
    print(f"  {Colors.BOLD}Max tokens:{Colors.ENDC} {max_tokens}")

    result = send_ai_request(prompt, user_question, temperature, max_tokens)

    # Вывод ответа
    display_answer(result)

    # Статистика
    display_statistics(result, user_question)

    # Сохранение статистики
    save_statistics(
        prompt_id=result["prompt_id"],
        prompt_name=result["prompt_name"],
        user_question=user_question,
        answer=result["answer"],
        model=result["model"],
        role=result["role"],
        temperature=result["temperature"],
        max_tokens=result["max_tokens"],
        total_tokens=result["usage"]["total"],
        prompt_tokens=result["usage"]["prompt"],
        completion_tokens=result["usage"]["completion"],
    )


def run_comparison_flow() -> None:
    """Запуск потока сравнения двух ответов.

    Ищет последние ответы для промптов 1 и 2 в статистике,
    отправляет их на сравнение AI и выводит результат.
    """
    Colors.print_section("Сравнение ответов")

    # Получаем сохранённые ответы
    answers = get_saved_answers(1, 2)

    if answers is None:
        Colors.print_warning(
            "Не найдены сохранённые ответы для сравнения.\n"
            "Сначала выполните запросы для промптов 1 и 2."
        )
        return

    answer_1, answer_2 = answers

    # Получаем имена промптов из загруженных данных
    try:
        prompts = load_prompts()
        prompt_1_name = next((p["name"] for p in prompts if p["id"] == 1), "Промпт 1")
        prompt_2_name = next((p["name"] for p in prompts if p["id"] == 2), "Промпт 2")
    except Exception:
        prompt_1_name = "Промпт 1"
        prompt_2_name = "Промпт 2"

    print(f"  {Colors.BOLD}Ответ для:{Colors.ENDC} {prompt_1_name}")
    print(f"  {Colors.BOLD}Ответ для:{Colors.ENDC} {prompt_2_name}")

    # Сравнение
    Colors.print_section("Анализ ответов AI...")
    comparison = compare_answers(answer_1, answer_2)
    display_comparison(comparison, prompt_1_name, prompt_2_name)


def get_main_choice() -> str:
    """Запрос выбора действия из главного меню.

    Returns:
        Выбранная команда: 'prompt', 'compare' или 'quit'.
    """
    while True:
        choice = input(f"{Colors.BOLD}Выберите действие (1-выбрать промпт, 2-сравнить, 0-выход): {Colors.ENDC}")
        choice = choice.strip().lower()

        if choice in ("0", "q", "выход"):
            return "quit"
        elif choice in ("1", "выбрать", "prompt"):
            return "prompt"
        elif choice in ("2", "сравнить", "compare"):
            return "compare"
        else:
            Colors.print_warning("Введите 1, 2 или 0.")


def main() -> None:
    """Точка входа CLI-приложения."""
    # Загрузка переменных окружения
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        load_dotenv()

    print(f"{Colors.BOLD}{Colors.OKGREEN}╔═══════════════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKGREEN}║  CLI AI Prompt Agent — Тестирование промптов  ║{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKGREEN}╚═══════════════════════════════════════════════╝{Colors.ENDC}")

    # Загрузка промптов
    try:
        prompts = load_prompts()
    except FileNotFoundError:
        Colors.print_error("Файл prompts.json не найден!")
        sys.exit(1)
    except Exception as e:
        Colors.print_error(f"Ошибка загрузки prompts.json: {e}")
        sys.exit(1)

    while True:
        action = get_main_choice()

        if action == "quit":
            print(f"\n{Colors.OKGREEN}До свидания!{Colors.ENDC}")
            break
        elif action == "compare":
            run_comparison_flow()
            input(f"\n{Colors.BOLD}Нажмите Enter для возврата в главное меню...{Colors.ENDC}")
        elif action == "prompt":
            display_prompts_menu(prompts)
            choice = get_prompt_choice(prompts)

            if choice is None:
                continue

            run_prompt_flow(prompts, choice)
            input(f"\n{Colors.BOLD}Нажмите Enter для возврата в главное меню...{Colors.ENDC}")


if __name__ == "__main__":
    main()
