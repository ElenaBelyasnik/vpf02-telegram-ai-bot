"""Модуль для сравнения двух ответов AI через запрос к модели."""

from cli.api_client import create_client, get_model_name
from utils.color_utils import Colors


def compare_answers(answer_1: str, answer_2: str) -> str:
    """Отправка двух ответов AI в модель для сравнения.

    Запрашивает у AI оценить ответы по критериям:
    - Соответствие JSON-формату
    - Полезность шагов (steps)
    - Лаконичность заметок (notes)

    Args:
        answer_1: Первый ответ AI.
        answer_2: Второй ответ AI.

    Returns:
        Текст сравнения от AI.
    """
    client = create_client()
    model = get_model_name()

    comparison_prompt = (
        "Ты — эксперт по оценке качества ответов AI.\n\n"
        "Сравни два ответа на один и тот же запрос. "
        "Оцени каждый ответ по следующим критериям:\n\n"
        "1. **Соответствие JSON-формату** (да/нет + краткое пояснение)\n"
        "2. **Полезность шагов (steps)** — насколько они конкретны и применимы\n"
        "3. **Лаконичность notes** — не больше 3 тезисов, без воды\n\n"
        "Формат ответа:\n"
        "---\n"
        "**Ответ 1:**\n"
        "- Соответствие формату: [да/нет] — [пояснение]\n"
        "- Полезность шагов: [высокая/средняя/низкая] — [пояснение]\n"
        "- Лаконичность notes: [хорошая/средняя/плохая] — [пояснение]\n\n"
        "**Ответ 2:**\n"
        "- Соответствие формату: [да/нет] — [пояснение]\n"
        "- Полезность шагов: [высокая/средняя/низкая] — [пояснение]\n"
        "- Лаконичность notes: [хорошая/средняя/плохая] — [пояснение]\n\n"
        "**Итоговый вывод:** какой ответ лучше и почему.\n"
        "---\n\n"
        "**Ответ 1:**\n"
        f"{answer_1}\n\n"
        "**Ответ 2:**\n"
        f"{answer_2}"
    )

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": comparison_prompt},
        ],
        temperature=0.5,
        max_tokens=2000,
    )

    return response.choices[0].message.content


def display_comparison(result: str, prompt_1_name: str, prompt_2_name: str) -> None:
    """Отображение результата сравнения в консоли.

    Args:
        result: Текст сравнения от AI.
        prompt_1_name: Имя первого промпта.
        prompt_2_name: Имя второго промпта.
    """
    Colors.print_header(f"Сравнение: {prompt_1_name} vs {prompt_2_name}")
    print(f"\n{Colors.BOLD}{result}{Colors.ENDC}")
    print(f"\n{Colors.OKGREEN}Сравнение завершено.{Colors.ENDC}")
