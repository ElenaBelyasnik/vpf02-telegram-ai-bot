"""Модуль для сравнения двух ответов AI через запрос к модели."""

import json
from datetime import datetime

from cli.api_client import create_client, get_model_name
from utils.color_utils import Colors


def compare_answers(
    answer_1: str,
    answer_2: str,
    prompt_1_name: str,
    prompt_2_name: str,
    temperature: float,
    max_tokens: int,
    json_filepath: str = "prompt_comparison.json",
    md_filepath: str = "prompt_comparison.md",
) -> dict:
    """Отправка двух ответов AI на сравнение.

    Запрашивает у AI оценить ответы по трём критериям:
    1. Соответствие JSON-формату (Да/Нет)
    2. Полезность шагов (steps) — 1-2 предложения
    3. Лаконичность заметок (notes) — 1-2 предложения

    Результат сохраняется в JSON и MD файлы (перезаписываются).

    Args:
        answer_1: Первый ответ AI.
        answer_2: Второй ответ AI.
        prompt_1_name: Имя первого промпта.
        prompt_2_name: Имя второго промпта.
        temperature: Значение температуры.
        max_tokens: Максимальное количество токенов.
        json_filepath: Путь к JSON-файлу.
        md_filepath: Путь к MD-файлу.

    Returns:
        Словарь с результатами сравнения.
    """
    client = create_client()
    model = get_model_name()

    comparison_prompt = (
        "Ты — эксперт по оценке качества ответов AI.\n\n"
        "Сравни два ответа на один и тот же запрос. "
        "Оцени каждый ответ по трём критериям:\n\n"
        "1. **Соответствие JSON-формату** — соблюдена ли структура "
        '{"title": "...", "steps": [...], "notes": [...]}? (Да / Нет)\n'
        "2. **Полезность шагов (steps)** — шаги действительно помогают решить задачу? "
        "Они логичны? (Напиши 1–2 предложения)\n"
        "3. **Лаконичность заметок (notes)** — заметки короткие и по делу? "
        "Не больше 3 тезисов? (Напиши 1–2 предложения)\n\n"
        "Ответь строго в формате JSON:\n"
        '{\n'
        '  "timestamp": "ISO-дата",\n'
        '  "model": "имя_модели",\n'
        '  "temperature": 0.7,\n'
        '  "max_tokens": 1000,\n'
        '  "prompt_1_name": "имя_промпта_1",\n'
        '  "prompt_2_name": "имя_промпта_2",\n'
        '  "answer_1": "ответ_1_как_есть",\n'
        '  "answer_2": "ответ_2_как_есть",\n'
        '  "comparison": {\n'
        '    "format_compliance": {\n'
        '      "prompt_1": "Да",\n'
        '      "prompt_2": "Да",\n'
        '      "explanation": "Оба ответа соответствуют формату."\n'
        '    },\n'
        '    "steps_usefulness": {\n'
        '      "prompt_1": "Шаги конкретные и применимы.",\n'
        '      "prompt_2": "Шаги более подробные и структурированные."\n'
        '    },\n'
        '    "notes_conciseness": {\n'
        '      "prompt_1": "Заметки короткие, 3 тезиса.",\n'
        '      "prompt_2": "Заметки немного развёрнуты, но по делу."\n'
        '    }\n'
        '  },\n'
        '  "conclusion": "Промпт 2 лучше, так как ..."\n'
        '}\n'
        "---\n\n"
        "**Ответ 1:**\n"
        f"{answer_1}\n\n"
        "**Ответ 2:**\n"
        f"{answer_2}"
    )

    Colors.print_section("Анализ ответов AI...")
    print(f"  {Colors.BOLD}Модель:{Colors.ENDC} {model}")

    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": comparison_prompt},
        ],
        temperature=0.5,
        max_tokens=2000,
    )

    comparison_text = response.choices[0].message.content

    # Парсим JSON из ответа AI
    comparison_result = _parse_comparison(comparison_text)

    # Добавляем ответы и имена промптов
    comparison_result["answer_1"] = answer_1
    comparison_result["answer_2"] = answer_2
    comparison_result["prompt_1_name"] = prompt_1_name
    comparison_result["prompt_2_name"] = prompt_2_name
    comparison_result["temperature"] = temperature
    comparison_result["max_tokens"] = max_tokens
    comparison_result["timestamp"] = datetime.now().isoformat()

    # Сохраняем в JSON (перезаписываем)
    with open(json_filepath, "w", encoding="utf-8") as f:
        json.dump(comparison_result, f, ensure_ascii=False, indent=2)
    print(f"\n{Colors.OKGREEN}✓ Сравнение сохранено в {json_filepath} (перезаписано){Colors.ENDC}")

    # Сохраняем в MD (перезаписываем)
    _save_comparison_md(comparison_result, prompt_1_name, prompt_2_name, md_filepath)
    print(f"{Colors.OKGREEN}✓ Сравнение сохранено в {md_filepath} (перезаписано){Colors.ENDC}")

    # Выводим в консоль
    display_comparison(comparison_result)

    return comparison_result


def _parse_comparison(text: str) -> dict:
    """Парсит JSON из ответа AI.

    Args:
        text: Текст ответа AI.

    Returns:
        Словарь с результатами сравнения.
    """
    # Ищем JSON в ответе
    start = text.find("{")
    end = text.rfind("}") + 1

    if start != -1 and end != 0:
        json_str = text[start:end]
        try:
            return json.loads(json_str)
        except json.JSONDecodeError:
            pass

    # Если не удалось распарсить, возвращаем структуру по умолчанию
    return {
        "model": get_model_name(),
        "comparison": {
            "format_compliance": {
                "prompt_1": "Не удалось определить",
                "prompt_2": "Не удалось определить",
                "explanation": "AI не вернул JSON-структуру",
            },
            "steps_usefulness": {
                "prompt_1": "Не удалось определить",
                "prompt_2": "Не удалось определить",
            },
            "notes_conciseness": {
                "prompt_1": "Не удалось определить",
                "prompt_2": "Не удалось определить",
            },
        },
        "conclusion": text,
    }


def _save_comparison_md(
    result: dict,
    prompt_1_name: str,
    prompt_2_name: str,
    filepath: str,
) -> None:
    """Сохраняет результат сравнения в Markdown-таблицу.

    Args:
        result: Словарь с результатами сравнения.
        prompt_1_name: Имя первого промпта.
        prompt_2_name: Имя второго промпта.
        filepath: Путь к файлу.
    """
    comparison = result.get("comparison", {})
    format_comp = comparison.get("format_compliance", {})
    steps_useful = comparison.get("steps_usefulness", {})
    notes_concise = comparison.get("notes_conciseness", {})
    conclusion = result.get("conclusion", "")

    md = f"""# Сравнение промптов: {prompt_1_name} vs {prompt_2_name}

**Дата:** {result.get('timestamp', 'N/A')}
**Модель:** {result.get('model', 'N/A')}
**Temperature:** {result.get('temperature', 'N/A')}
**Max tokens:** {result.get('max_tokens', 'N/A')}

## Таблица сравнения

| Критерий | {prompt_1_name} | {prompt_2_name} |
|---|---|---|
| **Соответствие JSON-формату** | {format_comp.get('prompt_1', 'N/A')} | {format_comp.get('prompt_2', 'N/A')} |
| **Пояснение** | {format_comp.get('explanation', 'N/A')} | — |
| **Полезность шагов (steps)** | {steps_useful.get('prompt_1', 'N/A')} | {steps_useful.get('prompt_2', 'N/A')} |
| **Лаконичность заметок (notes)** | {notes_concise.get('prompt_1', 'N/A')} | {notes_concise.get('prompt_2', 'N/A')} |

## Итоговый вывод

{conclusion}
"""

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(md)


def display_comparison(result: dict) -> None:
    """Отображение результата сравнения в виде вертикального списка.

    Args:
        result: Словарь с результатами сравнения.
    """
    prompt_1_name = result.get("prompt_1_name", "Промпт 1")
    prompt_2_name = result.get("prompt_2_name", "Промпт 2")
    comparison = result.get("comparison", {})
    model = result.get("model", "N/A")
    temperature = result.get("temperature", "N/A")
    max_tokens = result.get("max_tokens", "N/A")

    format_comp = comparison.get("format_compliance", {})
    steps_useful = comparison.get("steps_usefulness", {})
    notes_concise = comparison.get("notes_conciseness", {})
    conclusion = result.get("conclusion", "Нет вывода")

    sep = "-" * 60

    # ====== Заголовок ======
    print(f"\n{Colors.HEADER}{Colors.BOLD}{sep}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}  Сравнение промптов{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{sep}{Colors.ENDC}")
    print(f"\n  {Colors.BOLD}Модель:{Colors.ENDC} {model}  |  {Colors.BOLD}Temp:{Colors.ENDC} {temperature}  |  {Colors.BOLD}Max tok:{Colors.ENDC} {max_tokens}")

    # ====== Промпт 1 ======
    print(f"\n{Colors.OKBLUE}{Colors.BOLD}{sep}{Colors.ENDC}")
    print(f"{Colors.OKBLUE}{Colors.BOLD}  Промпт 1: {prompt_1_name}{Colors.ENDC}")
    print(f"{Colors.OKBLUE}{Colors.BOLD}{sep}{Colors.ENDC}")

    _print_criterion("Соответствие JSON-формату", format_comp.get("prompt_1", "N/A"), Colors.OKGREEN)
    _print_detail(f"Пояснение: {format_comp.get('explanation', '')}")
    _print_criterion("Полезность шагов (steps)", steps_useful.get("prompt_1", "N/A"), Colors.OKBLUE)
    _print_criterion("Лаконичность заметок (notes)", notes_concise.get("prompt_1", "N/A"), Colors.OKBLUE)

    # ====== Промпт 2 ======
    print(f"\n{Colors.OKGREEN}{Colors.BOLD}{sep}{Colors.ENDC}")
    print(f"{Colors.OKGREEN}{Colors.BOLD}  Промпт 2: {prompt_2_name}{Colors.ENDC}")
    print(f"{Colors.OKGREEN}{Colors.BOLD}{sep}{Colors.ENDC}")

    _print_criterion("Соответствие JSON-формату", format_comp.get("prompt_2", "N/A"), Colors.OKGREEN)
    _print_criterion("Полезность шагов (steps)", steps_useful.get("prompt_2", "N/A"), Colors.OKBLUE)
    _print_criterion("Лаконичность заметок (notes)", notes_concise.get("prompt_2", "N/A"), Colors.OKBLUE)

    # ====== Итог ======
    print(f"\n{Colors.HEADER}{Colors.BOLD}{sep}{Colors.ENDC}")
    print(f"{Colors.BOLD}{Colors.OKGREEN}  Итоговый вывод:{Colors.ENDC}")
    for line in conclusion.split("\n"):
        print(f"  {Colors.OKGREEN}{line.strip()}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{sep}{Colors.ENDC}")

    print(f"\n{Colors.OKGREEN}✓ Сравнение завершено.{Colors.ENDC}")


def _print_criterion(name: str, value, color: str) -> None:
    """Выводит критерий и его анализ."""
    print(f"\n  {Colors.BOLD}{name}:{Colors.ENDC}")
    lines = _wrap_text(str(value), 55)
    for line in lines:
        print(f"  {color}{line}{Colors.ENDC}")


def _print_detail(text: str) -> None:
    """Выводит детальное пояснение."""
    print(f"  {Colors.OKBLUE}{text}{Colors.ENDC}")


def _wrap_text(text: str, width: int) -> list[str]:
    """Разбивает текст на строки по width символов."""
    if len(text) <= width:
        return [text]
    words = text.split()
    lines = []
    current = ""
    for word in words:
        if len(current) + len(word) + 1 <= width:
            current = f"{current} {word}".strip()
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _print_criterion(name: str, value, color: str) -> None:
    """Выводит критерий и его анализ."""
    print(f"\n  {Colors.BOLD}{name}:{Colors.ENDC}")
    # Разбиваем длинный текст на строки по 55 символов
    lines = _wrap_text(str(value), 55)
    for line in lines:
        print(f"  {color}{line}{Colors.ENDC}")


def _print_detail(text: str) -> None:
    """Выводит детальное пояснение."""
    print(f"  {Colors.OKBLUE}{text}{Colors.ENDC}")


def _wrap_text(text: str, width: int) -> list[str]:
    """Разбивает текст на строки по width символов."""
    if len(text) <= width:
        return [text]
    words = text.split()
    lines = []
    current = ""
    for word in words:
        if len(current) + len(word) + 1 <= width:
            current = f"{current} {word}".strip()
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines
