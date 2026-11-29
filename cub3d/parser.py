"""Парсер файлов формата .cub.

Разбирает текст сцены, проверяет все ограничения из методички
и возвращает готовый объект Scene. При любой ошибке бросает
SceneFormatError с указанием строки (и колонки, если известно).
"""

from __future__ import annotations

import os
from pathlib import Path

from .errors import SceneFormatError
from .scene import Scene

# Допустимые символы внутри карты
VALID_MAP_CHARS = set("012345NSEW ")

# Обязательные элементы, которые должны встретиться ровно по одному разу
REQUIRED_ELEMENTS = {"NO", "SO", "WE", "EA", "F", "C"}


def parse_scene(path: str | os.PathLike[str]) -> Scene:
    """Прочитать .cub файл по пути `path` и вернуть Scene.

    При ошибке формата бросает SceneFormatError.
    Отсутствие файла пробрасывает OSError (как требует методичка).
    """
    file_path = Path(path)
    text = file_path.read_text(encoding="utf-8")
    scene = _parse_scene_text(text)

    # Пути к текстурам ищем относительно каталога файла сцены
    base_dir = file_path.parent
    for key, rel in scene.textures.items():
        full = base_dir / rel
        if not full.is_file():
            # Пробуем от текущего каталога
            alt = Path(rel)
            if not alt.is_file():
                raise SceneFormatError(f"текстура не найдена: {rel}")
        scene.textures[key] = str(full)

    scene.init_doors()
    return scene


def _parse_scene_text(text: str) -> Scene:
    """Разбор текста сцены (без чтения файла)."""
    scene = Scene()
    lines = text.splitlines()

    # Собираем элементы (NO/SO/WE/EA/F/C), пока не встретим карту
    elements: dict[str, tuple[str, int]] = {}  # ключ -> (значение, номер строки)
    map_start: int | None = None

    for line_no_0, raw_line in enumerate(lines):
        line_no = line_no_0 + 1
        stripped = raw_line.strip()

        # Пустая строка между элементами допустима
        if not stripped:
            continue

        # Как только встретили строку, начинающуюся с символа карты, — это карта
        # Но проверяем, что это не элемент NO/SO/WE/EA/F/C
        if stripped[0] in "01NSEW" and not stripped.startswith(
            ("NO ", "SO ", "WE ", "EA ", "F ", "C ")
        ):
            map_start = line_no_0
            break

        # Разбираем элемент: первый токен — идентификатор, остальное — значение
        parts = stripped.split(maxsplit=1)
        if len(parts) != 2:
            raise SceneFormatError(
                f"ожидается 'ключ значение', получено: {stripped!r}",
                line=line_no,
            )
        key, value = parts[0], parts[1].strip()

        if key not in REQUIRED_ELEMENTS:
            raise SceneFormatError(f"неизвестный элемент {key!r}", line=line_no)
        if key in elements:
            raise SceneFormatError(f"элемент {key} задан дважды", line=line_no)
        elements[key] = (value, line_no)

    # Проверка: все 6 элементов должны быть заданы
    for key in REQUIRED_ELEMENTS:
        if key not in elements:
            raise SceneFormatError(f"отсутствует обязательный элемент {key}")

    # Разбираем текстуры
    for key in ("NO", "SO", "WE", "EA"):
        value, line_no = elements[key]
        if " " in value:
            raise SceneFormatError(
                "путь к текстуре не должен содержать пробелов", line=line_no
            )
        scene.textures[key] = value

    # Разбираем цвета F и C
    scene.floor_color = _parse_color(elements["F"][0], elements["F"][1])
    scene.ceiling_color = _parse_color(elements["C"][0], elements["C"][1])

    # Разбираем карту
    if map_start is None:
        raise SceneFormatError("в файле отсутствует карта")

    map_lines = _parse_map(lines[map_start:], start_line=map_start + 1)
    scene.map_lines = map_lines

    # Ищем стартовую позицию игрока (ровно одна N/S/E/W)
    spawn_count = 0
    for y, line in enumerate(map_lines):
        for x, ch in enumerate(line):
            if ch in "NSEW":
                spawn_count += 1
                scene.spawn_x = x + 0.5
                scene.spawn_y = y + 0.5
                scene.spawn_dir = ch
    if spawn_count == 0:
        raise SceneFormatError("на карте нет стартовой позиции игрока (N/S/E/W)")
    if spawn_count > 1:
        raise SceneFormatError(
            f"на карте {spawn_count} стартовых позиций, должна быть ровно одна"
        )

    # Проверка замкнутости
    _check_closed(map_lines)

    return scene


def _parse_color(value: str, line_no: int) -> tuple[int, int, int]:
    """Разобрать строку вида 'R,G,B' в кортеж трёх целых 0..255."""
    parts = [p.strip() for p in value.split(",")]
    if len(parts) != 3:
        raise SceneFormatError(
            f"цвет должен иметь формат R,G,B, получено: {value!r}", line=line_no
        )
    rgb: list[int] = []
    for p in parts:
        if not p.isdigit():
            raise SceneFormatError(
                f"компонента цвета не является целым числом: {p!r}", line=line_no
            )
        n = int(p)
        if not 0 <= n <= 255:
            raise SceneFormatError(
                f"компонента цвета вне диапазона 0..255: {n}", line=line_no
            )
        rgb.append(n)
    return rgb[0], rgb[1], rgb[2]


def _parse_map(raw_lines: list[str], start_line: int) -> list[str]:
    """Прочитать строки карты, дополнить короткие пробелами, проверить символы."""
    result: list[str] = []
    max_len = 0

    # Первый проход: находим максимальную длину и проверяем символы
    for i, raw in enumerate(raw_lines):
        line_no = start_line + i
        # Пустые строки в конце файла игнорируем
        if raw.strip() == "":
            if any(line.strip() != "" for line in raw_lines[i + 1 :]):
                raise SceneFormatError("пустая строка внутри карты", line=line_no)
            continue
        for col_0, ch in enumerate(raw):
            if ch not in VALID_MAP_CHARS:
                raise SceneFormatError(
                    f"недопустимый символ {ch!r} в карте",
                    line=line_no,
                    col=col_0 + 1,
                )
        max_len = max(max_len, len(raw))
        result.append(raw)

    # Второй проход: дополняем короткие строки пробелами справа
    return [line.ljust(max_len) for line in result]


def _check_closed(map_lines: list[str]) -> None:
    """Проверить, что карта замкнута.

    Каждая проходимая клетка ('0' или N/S/E/W) должна быть окружена
    только стенами ('1') или другими проходимыми клетками.
    Проверяем 8 соседей (включая диагонали).
    """
    height = len(map_lines)
    width = len(map_lines[0]) if height else 0

    for y in range(height):
        for x in range(width):
            ch = map_lines[y][x]
            if ch not in "02345NSEW":
                continue
            # Смотрим на всех 8 соседей
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    # Выход за границу карты = пустота = ошибка
                    if not (0 <= nx < width and 0 <= ny < height):
                        raise SceneFormatError(
                            "карта не замкнута: проходимая клетка граничит с краем карты"
                        )
                    neighbor = map_lines[ny][nx]
                    if neighbor == " ":
                        raise SceneFormatError(
                            "карта не замкнута: проходимая клетка граничит с пустотой"
                        )
