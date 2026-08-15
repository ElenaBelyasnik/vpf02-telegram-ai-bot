import os
import openai


class APIClient:
    """Клиент для работы с API GenAPI через библиотеку openai."""

    def __init__(self):
        self.client = openai.OpenAI(
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.gen-api.ru/v1/"),
        )

    def get_ai_response(self, messages: list) -> str:
        """Отправляет запрос к GenAPI и возвращает ответ модели."""
        try:
            response = self.client.chat.completions.create(
                model="gpt-5-6-luna",
                messages=messages,
                temperature=0.7,
                max_tokens=1000,
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Ошибка при запросе к AI: {e}"
