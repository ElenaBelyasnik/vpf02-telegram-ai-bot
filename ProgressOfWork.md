# Progress of Work

> ⚠️ **ВАЖНО ДЛЯ СЛЕДУЮЩЕГО РАЗРАБОТЧИКА**
>
> **Проблема с UTF-8 в PowerShell / VS Code:**
> В `main.py` и `utils/color_utils.py` добавлен код для принудительного UTF-8:
> ```python
> if sys.platform == "win32":
>     sys.stdout.reconfigure(encoding="utf-8")
> ```
> Это должно решить проблему с отображением кириллицы и псевдографики в консоли.
> Если не помогло — попробуй запустить:
> ```powershell
> $env:PYTHONIOENCODING="utf-8"
> python main.py
> ```
> Или поменяй кодировку терминала: `chcp 65001`
>
> **Текущее состояние вывода сравнения** (cli/comparator.py, display_comparison):
> - Вывод вертикальный, без псевдографики Unicode (только обычные ASCII символы: `-`, `=`)
> - Формат: Промпт 1 → критерии → Промпт 2 → критерии → Итоговый вывод
> - Должно читаться в любом размере окна терминала

---

## 2026-08-20 (текущая сессия)

### Исправление отображения в консоли

- [x] Добавлен `sys.stdout.reconfigure(encoding="utf-8")` в `main.py` и `utils/color_utils.py`
- [x] Убраны Unicode-символы псевдографики (─ ═ ╔ ╗) из `display_comparison`
- [x] Заменены на обычные ASCII-тире (`-`), которые работают везде
- [x] Обновлён `README.md` — раздел "Известные проблемы" с решением UTF-8
- [x] Обновлён `ProgressOfWork.md` — инструкция для следующего разработчика

### Причина проблемы

PowerShell по умолчанию использует Windows-кодировку (CP1251), а Python выводит UTF-8.
Unicode-символы псевдографики в UTF-8 занимают 3 байта, но PowerShell считал их за 1 — отсюда "дичь" и "поехавшая" таблица.
При изменении размера окна VS Code терминал пересчитывал ширину, и таблица "плавала".

Решение: принудительный UTF-8 через `sys.stdout.reconfigure()` + ASCII-символы вместо Unicode-псевдографики.

---

## 2026-08-19 (финальная версия)

### Удаление старого кода и финальная доработка

- [x] Удалены старые папки от Telegram-бота: `bot/`, `config/`, `handlers/`, `middlewares/`, `drafts/`
- [x] Удалён `.env.example` (не нужен, есть `.env`)
- [x] Обновлён `.gitignore` — добавлены `ai_query_statistic.json`, `prompt_comparison.json`, `prompt_comparison.md`
- [x] Обновлён `README.md` — актуальная структура, примеры всех трёх файлов результатов
- [x] Обновлён `ProgressOfWork.md`

---

## 2026-08-19 (обновление)

### Изменение логики работы — автоматический прогон обоих промптов

- [x] Переписан `main.py` — убрано меню, теперь программа автоматически прогоняет оба промпта (1 и 2) друг за другом
- [x] Обновлён `cli/menu.py` — убраны функции выбора промпта и пользовательского ввода, оставлены только `get_temperature()`, `get_max_tokens()`, `get_test_question()`
- [x] Обновлён `cli/statistics.py` — заменено накопление на перезапись (`save_batch_statistics`), убрана функция `get_saved_answers`
- [x] Переписан `cli/comparator.py`:
  - Добавлено сохранение результатов в `prompt_comparison.json` (перезаписывается)
  - Добавлено сохранение результатов в `prompt_comparison.md` в виде таблицы
  - Добавлен парсинг JSON-ответа от AI с структурой по трём критериям
  - Обновлён промпт для сравнения: строгий JSON-формат с полями format_compliance, steps_usefulness, notes_conciseness
- [x] Обновлён `README.md` — документация нового потока работы
- [x] Обновлён `ProgressOfWork.md`

### Новый поток работы

1. При запуске запрашиваются только **temperature** и **max_tokens** (1 раз)
2. Автоматически прогоняются **оба промпта** (1 и 2) с test_input из prompts.json
3. Запускается **сравнение** ответов через AI
4. Результаты сохраняются в **три файла** (перезаписываются):
   - `ai_query_statistic.json` — статистика обоих промптов
   - `prompt_comparison.json` — сравнение в JSON
   - `prompt_comparison.md` — сравнение в виде таблицы
5. Результат выводится в **консоль** в структурированном виде

---

## 2026-08-19

### Создание CLI-приложения для тестирования промптов

- [x] Обновлён `requirements.txt` — убраны зависимости Telegram-бота, добавлены: openai, python-dotenv, colorama
- [x] Создан `.gitignore` — исключены .venv/, __pycache__/, .env, ai_query_statistic.json
- [x] Создана структура проекта с модулями:
  - `cli/__init__.py` — пакет cli
  - `cli/menu.py` — загрузка промптов, отображение меню, ввод параметров (temperature, max_tokens, вопрос)
  - `cli/api_client.py` — отправка запросов к GenAPI через OpenAI SDK
  - `cli/statistics.py` — сохранение/загрузка статистики в JSON, отображение статистики
  - `cli/comparator.py` — отправка двух ответов AI на сравнение
  - `utils/__init__.py` — пакет utils
  - `utils/color_utils.py` — цветной вывод через colorama
- [x] Переписан `main.py` — точка входа CLI-приложения с циклом меню
- [x] Обновлён `.env` — добавлена переменная OPENAI_MODEL
- [x] Обновлён `README.md` — полная инструкция по запуску и использованию CLI
- [x] Виртуальное окружение `.venv` создано и активировано
- [x] Зависимости установлены и проверены
- [x] Все модули протестированы на корректность импорта

### Итог
CLI-приложение полностью готово. Поддерживает:
- Выбор промпта из prompts.json
- Настройку temperature и max_tokens
- Few-shot обучение через поле example (для промпта №2)
- Структурированный вывод ответов (title, steps, notes)
- Сохранение статистики каждого запроса в ai_query_statistic.json
- Сравнение двух ответов через AI

---

## 2026-08-15

### Инициализация проекта
- [x] Создано виртуальное окружение `.venv` (Python 3.12.10)
- [x] Активировано виртуальное окружение
- [x] Создан файл `.gitignore`
- [x] Создан файл `requirements.txt`
- [x] Добавлены зависимости: aiogram, openai, python-dotenv
- [x] Разрешён конфликт зависимостей (pydantic < 2.9)
- [x] Установлены все зависимости
- [x] Создан файл `README.md`
- [x] Создан файл `ProgressOfWork.md`

### Создание модульной структуры
- [x] Создана структура проекта с папками: bot/, config/, handlers/, middlewares/, utils/
- [x] Создан файл config/settings.py — загрузка переменных окружения
- [x] Создан файл utils/context_manager.py — управление контекстом диалогов
- [x] Создан файл utils/api_client.py — клиент GenAPI через OpenAI
- [x] Создан файл bot/bot.py — основной класс BotApp
- [x] Создан файл bot/router.py — роутер для подключения обработчиков
- [x] Создан файл handlers/start.py — обработчики команд и сообщений
- [x] Создан файл main.py — точка входа приложения
- [x] Создан файл .env.example — шаблон переменных окружения

### Тестирование и исправление ошибок

#### Ошибка 1: `AttributeError: module 'config' has no attribute 'BOT_TOKEN'`
**Дата:** 2026-08-16
**Причина:** Python импортировал встроенный модуль `config` вместо нашей папки `config/config.py`.
**Решение:** Переименовал `config/config.py` в `config/settings.py` и обновил импорты в `bot/bot.py`.

#### Ошибка 2: `'Router' object has no attribute 'command'`
**Дата:** 2026-08-16
**Причина:** В aiogram 3.x нет метода `@router.command()`.
**Решение:** Заменил декораторы на `@router.message(Command("..."))`.

#### Ошибка 3: `TelegramNetworkError: Cannot connect to host api.telegram.org:443`
**Дата:** 2026-08-16
**Причина:** VPN блокировал HTTPS-соединение к Telegram API. Проверка `Test-NetConnection api.telegram.org -Port 443` показала `TcpTestSucceeded: False`.
**Решение:** 
- Установлен и настроен Proxifier Portable (SOCKS5, порт 10808)
- Добавлена переменная `HTTP_PROXY=socks5://127.0.0.1:10808` в `.env`
- Код в `bot/bot.py` настроен на автоматическое чтение прокси из переменных окружения

#### Ошибка 4: `ModuleNotFoundError: No module named 'aiohttp_socks'`
**Дата:** 2026-08-16
**Причина:** Для работы прокси в aiogram нужен дополнительный пакет aiohttp-socks.
**Решение:** Выполнено `pip install aiohttp-socks`.

#### Ошибка 5: `ImportError: Using SOCKS proxy, but the 'socksio' package is not installed`
**Дата:** 2026-08-16
**Причина:** Библиотека httpx (используется openai) требует пакет socksio для SOCKS-прокси.
**Решение:** Выполнено `pip install "httpx[socks]"`.

#### Ошибка 6: `TypeError: unsupported operand type(s) for +: 'ClientTimeout' and 'int'`
**Дата:** 2026-08-16
**Причина:** Параметр `timeout` в `AiohttpSession` должен быть числом (секундами), а не объектом `ClientTimeout`.
**Решение:** Изменил `timeout = ClientTimeout(total=30)` на `timeout=30` в `bot/bot.py`.

#### Ошибка 7: `Error code: 404 - The route v1/chat/completions could not be found`
**Дата:** 2026-08-16
**Причина:** Неверный URL GenAPI (`https://api.gen-api.ru/v1/` и `https://gen-api.ru/v1/` не работают).
**Решение:** Изучена документация GenAPI и найден правильный URL для OpenAI-формата: `https://proxy.gen-api.ru/v1`. Обновлён `OPENAI_BASE_URL` в `.env`.

### Итог
Бот полностью протестирован и работает. AI корректно отвечает на сообщения.

- [x] Создано виртуальное окружение `.venv` (Python 3.12.10)
- [x] Активировано виртуальное окружение
- [x] Создан файл `.gitignore`
- [x] Создан файл `requirements.txt`
- [x] Добавлены зависимости: aiogram, openai, python-dotenv, aiohttp-socks, httpx[socks]
- [x] Установлены все зависимости
- [x] Создан файл `README.md`
- [x] Создан файл `ProgressOfWork.md`
- [x] Создана структура проекта с модулями
- [x] Реализован Telegram-бот на aiogram
- [x] Подключён API GenAPI (модель gpt-5-6-luna)
- [x] Настроены обработчики команд и сообщений
- [x] Добавлены команды /start, /reset
- [x] Настроена конфигурация через .env
- [x] Прокси-настройка через Proxifier
- [x] Бот протестирован и работает
