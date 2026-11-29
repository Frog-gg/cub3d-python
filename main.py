"""Точка входа программы cub3D.

Запуск:  python main.py <файл.cub>
"""

from __future__ import annotations

import sys

from cub3d.errors import CubError
from cub3d.game import Game
from cub3d.parser import parse_scene


def main() -> int:
    if len(sys.argv) != 2:
        print("Использование: python main.py <файл.cub>", file=sys.stderr)
        return 2

    path = sys.argv[1]

    try:
        scene = parse_scene(path)
    except CubError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    # Запуск игры
    game = Game(scene)
    game.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
