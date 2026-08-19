"""Модуль для сохранения статистики запросов к AI в JSON-файл."""

import json
import os
from datetime import datetime
from typing import Optional

from utils.color_utils import Colors


def save_single_statistics(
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
    """Сохранение статистики — файл ПЕРЕЗАПИСЫВАется при каждом цикле.

    Args:
        prompt_id: ID промпта.
        prompt_name: Имя промпта.
        user_question: Вопрос пользователя.
        answer: Ответ AI.
        model: Имя модели.
        role: Системная роль.
        temperature: Значение температуры.
        max_tokens: Максимальное количество токенов.
        total_tokens: Общее количество токенов.
        prompt_tokens: Промпт-токены.
        completion_tokens: Ответ-токены.
        filepath: Путь к файлу.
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

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(record, f, ensure_ascii=False, indent=2)


def save_batch_statistics(
    results: list[dict],
    temperature: float,
    max_tokens: int,
    filepath: str = "ai_query_statistic.json",
) -> None:
    """Сохранение статистики обоих промптов — файл ПЕРЕЗАПИСЫВАется.

    Args:
        results: Список результатов прогона обоих промптов.
        temperature: Значение температуры.
        max_tokens: Максимальное количество токенов.
        filepath: Путь к файлу.
    """
    batch = {
        "timestamp": datetime.now().isoformat(),
        "temperature": temperature,
        "max_tokens": max_tokens,
        "prompts": [],
    }

    for result in results:
        prompt_record = {
            "prompt_id": result["prompt_id"],
            "prompt_name": result["prompt_name"],
            "user_question": result["user_question"],
            "answer": result["answer"],
            "model": result["model"],
            "role": result["role"],
            "temperature": result["temperature"],
            "max_tokens": result["max_tokens"],
            "tokens": {
                "total": result["usage"]["total"],
                "prompt": result["usage"]["prompt"],
                "completion": result["usage"]["completion"],
            },
        }
        batch["prompts"].append(prompt_record)

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)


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
