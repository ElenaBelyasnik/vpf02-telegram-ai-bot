"""Модуль для цветного вывода в консоль с использованием colorama."""

import sys

# Принудительно устанавливаем UTF-8 для вывода в консоль Windows
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

from colorama import Fore, Style, init

# Инициализация colorama для поддержки ANSI-кодов на Windows
init(autoreset=True)


class Colors:
    """Статические методы для цветного вывода в консоль."""

    HEADER = Fore.MAGENTA
    OKBLUE = Fore.CYAN
    OKGREEN = Fore.GREEN
    WARNING = Fore.YELLOW
    FAIL = Fore.RED
    ENDC = Style.RESET_ALL
    BOLD = Style.BRIGHT
    UNDERLINE = Style.DIM

    @staticmethod
    def print_header(text: str) -> None:
        """Вывод заголовка (фиолетовый, жирный)."""
        print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 50}")
        print(f"{Colors.HEADER}{Colors.BOLD}  {text}")
        print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 50}{Colors.ENDC}")

    @staticmethod
    def print_section(text: str) -> None:
        """Вывод секции (голубой, жирный)."""
        print(f"\n{Colors.OKBLUE}{Colors.BOLD}{'=' * 50}")
        print(f"{Colors.OKBLUE}{Colors.BOLD}  {text}")
        print(f"{Colors.OKBLUE}{Colors.BOLD}{'=' * 50}{Colors.ENDC}")

    @staticmethod
    def print_success(text: str) -> None:
        """Вывод успешного сообщения (зелёный)."""
        print(f"{Colors.OKGREEN}{text}{Colors.ENDC}")

    @staticmethod
    def print_warning(text: str) -> None:
        """Вывод предупреждения (жёлтый)."""
        print(f"{Colors.WARNING}{text}{Colors.ENDC}")

    @staticmethod
    def print_error(text: str) -> None:
        """Вывод ошибки (красный)."""
        print(f"{Colors.FAIL}{text}{Colors.ENDC}")

    @staticmethod
    def print_prompt(text: str) -> None:
        """Вывод текста промпта (светло-голубой)."""
        print(f"{Colors.OKBLUE}{text}{Colors.ENDC}")

    @staticmethod
    def print_answer(text: str) -> None:
        """Вывод ответа AI (зелёный)."""
        print(f"{Colors.OKGREEN}{text}{Colors.ENDC}")

    @staticmethod
    def print_info(text: str) -> None:
        """Вывод информации (белый, жирный)."""
        print(f"{Colors.BOLD}{text}{Colors.ENDC}")

    @staticmethod
    def print_divider() -> None:
        """Вывод разделителя."""
        print(f"\n{Colors.BOLD}{'-' * 50}{Colors.ENDC}")

    @staticmethod
    def print_separator() -> None:
        """Вывод разделителя секции."""
        print(f"\n{Colors.BOLD}{'=' * 50}{Colors.ENDC}")
