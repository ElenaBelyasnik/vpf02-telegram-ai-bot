class ContextManager:
    """Управляет историей диалога для каждого пользователя."""

    def __init__(self):
        self.dialogs = {}  # {user_id: [{"role": "user"/"assistant", "content": "..."}]}

    def add_message(self, user_id: int, role: str, content: str):
        """Добавляет сообщение в историю диалога пользователя."""
        if user_id not in self.dialogs:
            self.dialogs[user_id] = []
        self.dialogs[user_id].append({"role": role, "content": content})

    def get_context(self, user_id: int) -> list:
        """Возвращает историю диалога для пользователя."""
        return self.dialogs.get(user_id, [])

    def reset_context(self, user_id: int):
        """Очищает историю диалога для пользователя."""
        if user_id in self.dialogs:
            self.dialogs[user_id] = []
