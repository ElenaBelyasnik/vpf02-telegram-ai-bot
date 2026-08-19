"""Модуль для сохранения статистики запросов к AI в JSON-файл."""

import json
import os
from datetime import datetime
from typing import Optional

from utils.color_utils import Colors


def load_statistics(filepath: str = "ai_query_statistic.json") -> list[dict]:
    """Загрузка существующей статистики из JSON-файла.

    Args:
        filepath: Путь к файлу статистики.

    Returns:
        Список записей статистики.
    """
    if not os.path.exists(filepath):
        return []

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return data

    # Если файл содержит объект с ключом "statistics"
    return data.get("statistics", [])


def save_statistics(
    prompt_id: int,
    prompt_name: str,
    user_question: str,
    answer: str,
    model: str,
    role: str,
    temperature: float,
    max_tokens: int,
    total_tokens: int,
    prompt_tokens: int,
    completion_tokens: int,
    filepath: str = "ai_query_statistic.json",
) -> None:
    """Сохранение записи статистики запроса.

    Args:
        prompt_id: ID выбранного промпта.
        prompt_name: Имя промпта.
        user_question: Вопрос пользователя.
        answer: Ответ AI.
        model: Имя модели.
        role: Системная роль.
        temperature: Значение температуры.
        max_tokens: Максимальное количество токенов.
        total_tokens: Общее количество токенов.
        prompt_tokens: Количество токенов в запросе.
        completion_tokens: Количество токенов в ответе.
        filepath: Путь к файлу статистики.
    """
    record = {
        "timestamp": datetime.now().isoformat(),
        "prompt_id": prompt_id,
        "prompt_name": prompt_name,
        "user_question": user_question,
        "answer": answer,
        "model": model,
        "role": role,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "tokens": {
            "total": total_tokens,
            "prompt": prompt_tokens,
            "completion": completion_tokens,
        },
    }

    statistics = load_statistics(filepath)
    statistics.append(record)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(statistics, f, ensure_ascii=False, indent=2)


def display_statistics(result: dict, user_question: str) -> None:
    """Отображение статистики запроса в консоли.

    Args:
        result: Словарь с ответом и статистикой от api_client.
        user_question: Вопрос пользователя.
    """
    Colors.print_section("Статистика запроса")
    print(f"  {Colors.BOLD}Модель:{Colors.ENDC} {result['model']}")
    print(f"  {Colors.BOLD}Роль:{Colors.ENDC} {result['role']}")
    print(f"  {Colors.BOLD}Temperature:{Colors.ENDC} {result['temperature']}")
    print(f"  {Colors.BOLD}Max tokens:{Colors.ENDC} {result['max_tokens']}")
    print(f"  {Colors.BOLD}Вопрос:{Colors.ENDC} {user_question}")
    print(f"\n  {Colors.BOLD}Использовано токенов:{Colors.ENDC}")
    print(f"    Всего: {result['usage']['total']}")
    print(f"    Промпт-токены: {result['usage']['prompt']}")
    print(f"    Ответ-токены: {result['usage']['completion']}")
    print(f"\n{Colors.OKGREEN}✓ Статистика сохранена в ai_query_statistic.json{Colors.ENDC}")


def get_saved_answers(
    prompt_id_1: int,
    prompt_id_2: int,
    filepath: str = "ai_query_statistic.json",
) -> Optional[tuple[str, str]]:
    """Получение двух сохранённых ответов для сравнения.

    Ищет последние ответы для указанных ID промптов.

    Args:
        prompt_id_1: ID первого промпта.
        prompt_id_2: ID второго промпта.
        filepath: Путь к файлу статистики.

    Returns:
        Кортеж (ответ_1, ответ_2) или None, если ответы не найдены.
    """
    statistics = load_statistics(filepath)

    answer_1 = None
    answer_2 = None

    # Поиск последнего ответа для каждого промпта
    for record in reversed(statistics):
        if record.get("prompt_id") == prompt_id_1 and answer_1 is None:
            answer_1 = record.get("answer", "")
        if record.get("prompt_id") == prompt_id_2 and answer_2 is None:
            answer_2 = record.get("answer", "")

    if answer_1 is None or answer_2 is None:
        return None

    return (answer_1, answer_2)
