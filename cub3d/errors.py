class CubError(Exception):

class SceneFormatError(CubError):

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
