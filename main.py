"""CLI-приложение для сравнения двух AI-промптов.

При запуске запрашивает temperature и max_tokens 1 раз,
затем автоматически прогоняет оба промпта (1 и 2) друг за другом,
после чего запускает сравнение и сохраняет результаты в файлы.
"""

import os
import sys

# Принудительно устанавливаем UTF-8 для вывода в консоль Windows (PowerShell)
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv

from cli.api_client import send_ai_request
from cli.menu import get_max_tokens, get_temperature, get_test_question, load_prompts
from cli.statistics import display_statistics, save_batch_statistics
from cli.comparator import compare_answers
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


def run_batch_flow(prompts: list[dict], temperature: float, max_tokens: int) -> None:
    """Автоматический прогон обоих промптов и сравнение.

    1. Прогоняет промпт 1 с test_input
    2. Прогоняет промпт 2 с test_input
    3. Сравнивает ответы
    4. Сохраняет результаты

    Args:
        prompts: Список промптов.
        temperature: Значение температуры.
        max_tokens: Максимальное количество токенов.
    """
    # Находим промпты 1 и 2
    prompt_1 = next((p for p in prompts if p["id"] == 1), None)
    prompt_2 = next((p for p in prompts if p["id"] == 2), None)

    if not prompt_1 or not prompt_2:
        Colors.print_error("Не найдены промпты с ID 1 и 2 в prompts.json!")
        sys.exit(1)

    results = []

    # Промпт 1
    Colors.print_section(f"Промпт 1: {prompt_1['name']}")
    question_1 = get_test_question(prompt_1)
    print(f"  {Colors.BOLD}Вопрос:{Colors.ENDC} {question_1}")

    result_1 = send_ai_request(prompt_1, question_1, temperature, max_tokens)
    result_1["user_question"] = question_1
    results.append(result_1)

    display_answer(result_1)
    display_statistics(result_1, question_1)

    # Промпт 2
    Colors.print_section(f"Промпт 2: {prompt_2['name']}")
    question_2 = get_test_question(prompt_2)
    print(f"  {Colors.BOLD}Вопрос:{Colors.ENDC} {question_2}")

    result_2 = send_ai_request(prompt_2, question_2, temperature, max_tokens)
    result_2["user_question"] = question_2
    results.append(result_2)

    display_answer(result_2)
    display_statistics(result_2, question_2)

    # Сохраняем статистику (перезаписываем)
    save_batch_statistics(results, temperature, max_tokens)
    print(f"\n{Colors.OKGREEN}✓ Статистика обоих промптов сохранена в ai_query_statistic.json (перезаписано){Colors.ENDC}")

    # Сравнение
    print(f"\n{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    compare_answers(
        answer_1=result_1["answer"],
        answer_2=result_2["answer"],
        prompt_1_name=prompt_1["name"],
        prompt_2_name=prompt_2["name"],
        temperature=temperature,
        max_tokens=max_tokens,
    )


def main() -> None:
    """Точка входа CLI-приложения."""
    # Загрузка переменных окружения
    env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    if os.path.exists(env_path):
        load_dotenv(env_path)
    else:
        load_dotenv()

    print(f"{Colors.BOLD}{Colors.OKGREEN}╔═══════════════════════════════════════════════╗{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKGREEN}║  CLI AI Prompt Agent — Сравнение промптов     ║{Colors.ENDC}")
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

    # Запрашиваем параметры 1 раз
    Colors.print_section("Параметры запроса")
    temperature = get_temperature()
    max_tokens = get_max_tokens()

    print(f"\n{Colors.OKGREEN}Temperature: {temperature}{Colors.ENDC}")
    print(f"{Colors.OKGREEN}Max tokens: {max_tokens}{Colors.ENDC}")

    # Запускаем прогон
    run_batch_flow(prompts, temperature, max_tokens)

    print(f"\n{Colors.OKGREEN}Все файлы сохранены. Приложение завершено.{Colors.ENDC}")


if __name__ == "__main__":
    main()
