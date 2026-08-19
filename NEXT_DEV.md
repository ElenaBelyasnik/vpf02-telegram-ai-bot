# ИНСТРУКЦИЯ ДЛЯ СЛЕДУЮЩЕГО РАЗРАБОТЧИКА

## ⚠️ КРИТИЧЕСКАЯ ПРОБЛЕМА: UTF-8 в PowerShell

### Суть проблемы
PowerShell по умолчанию использует кодировку Windows (CP1251), а Python выводит UTF-8.
Результат: кириллица и символы псевдографики отображаются как "дичь".

### Что уже сделано
В файлах `main.py` и `utils/color_utils.py` добавлен код принудительного UTF-8:
```python
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")
```

В `cli/comparator.py` функция `display_comparison` выводит сравнение вертикально,
используя только ASCII-символы (тире `-` вместо Unicode `─`).

### Если проблема сохраняется
Попробуй один из вариантов:

1. Перед запуском:
```powershell
$env:PYTHONIOENCODING="utf-8"
python main.py
```

2. Или поменяй кодировку терминала:
```powershell
chcp 65001
```

3. Или запусти VS Code от имени администратора, затем в PowerShell:
```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
```

## ТЕКУЩАЯ СТРУКТУРА ПРОЕКТА

```
vpf03_cli_ai_agent/
├── .env                  # OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
├── .gitignore
├── requirements.txt
├── README.md
├── ProgressOfWork.md
├── main.py               # Точка входа (UTF-8 фикс встроена)
├── prompts.json          # 2 промпта (id: 1 и id: 2)
├── ai_query_statistic.json       # Перезаписывается при каждом запуске
├── prompt_comparison.json        # Перезаписывается при каждом запуске
├── prompt_comparison.md          # Перезаписывается при каждом запуске
├── cli/
│   ├── __init__.py
│   ├── menu.py           # get_temperature(), get_max_tokens(), get_test_question()
│   ├── api_client.py     # send_ai_request() — отправка к GenAPI
│   ├── statistics.py     # save_batch_statistics() — перезапись файла
│   └── comparator.py     # compare_answers() + display_comparison()
└── utils/
    ├── __init__.py
    └── color_utils.py    # Класс Colors для цветного вывода (UTF-8 фикс встроен)
```

## ТЕКУЩИЙ ПОТОК РАБОТЫ

1. Запуск: `python main.py`
2. Запрос параметров: temperature (по умолч. 0.7), max_tokens (по умолч. 1000)
3. Автоматический прогон промптов 1 и 2 с test_input из prompts.json
4. Сравнение ответов через AI по 3 критериям
5. Сохранение в 3 файла (перезапись)
6. Вывод в консоль в вертикальном формате

## ЧТО МОЖНО УЛУЧШИТЬ

1. [ ] Добавить обработку ошибок при недоступности API
2. [ ] Добавить поддержку большего количества промптов (не только 1 и 2)
3. [ ] Добавить возможность ручного ввода вопроса вместо test_input
4. [ ] Добавить экспорт сравнения в CSV

## КОМАНДЫ GIT

Remote origin: `https://github.com/ElenaBelyasnik/vpf03-cli-ai-agent.git`

```powershell
git add -A
git commit -m "сообщение"
git push origin main
```
