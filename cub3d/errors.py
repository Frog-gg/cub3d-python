"""Модуль исключений для cub3D.

Все ошибки формата сцены наследуются от CubError.
Точка входа (main.py) ловит CubError и печатает 'Error: ...' в stderr.
"""


class CubError(Exception):
    """Базовый класс для всех ошибок cub3D."""


class SceneFormatError(CubError):
    """Ошибка формата файла .cub.

    Хранит номер строки (и опционально колонки),
    чтобы сообщение было понятным пользователю.
    """

    def __init__(
        self, message: str, line: int | None = None, col: int | None = None
    ) -> None:
        self.line = line
        self.col = col
        full = message
        if line is not None:
            full = (
                f"строка {line}"
                + (f", колонка {col}" if col is not None else "")
                + f": {message}"
            )
        super().__init__(full)
