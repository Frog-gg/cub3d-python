"""Модель сцены cub3D."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Scene:
    """Описание сцены после успешного парсинга."""

    textures: dict[str, str] = field(default_factory=dict)
    floor_color: tuple[int, int, int] | None = None
    ceiling_color: tuple[int, int, int] | None = None
    map_lines: list[str] = field(default_factory=list)
    spawn_x: float = 0.0
    spawn_y: float = 0.0
    spawn_dir: str = "N"

    # Текущее состояние двери (0..1, плавно меняется)
    doors: dict[tuple[int, int], float] = field(default_factory=dict)
    # Целевое состояние двери (0 или 1)
    door_targets: dict[tuple[int, int], float] = field(default_factory=dict)

    @property
    def width(self) -> int:
        return len(self.map_lines[0]) if self.map_lines else 0

    @property
    def height(self) -> int:
        return len(self.map_lines)

    def cell(self, x: int, y: int) -> str:
        if y < 0 or y >= self.height:
            return " "
        line = self.map_lines[y]
        if x < 0 or x >= len(line):
            return " "
        return line[x]

    def init_doors(self) -> None:
        self.doors.clear()
        self.door_targets.clear()
        for y in range(self.height):
            for x in range(self.width):
                if self.cell(x, y) == "2":
                    self.doors[(x, y)] = 0.0
                    self.door_targets[(x, y)] = 0.0

    def is_door(self, x: int, y: int) -> bool:
        return self.cell(x, y) == "2"

    def is_door_open(self, x: int, y: int) -> bool:
        if not self.is_door(x, y):
            return False
        return self.doors.get((x, y), 0.0) >= 0.95

    def toggle_door(self, x: int, y: int) -> None:
        """Переключить ЦЕЛЕВОЕ состояние двери (анимация запустится сама)."""
        if self.is_door(x, y):
            current_target = self.door_targets.get((x, y), 0.0)
            self.door_targets[(x, y)] = 1.0 if current_target < 0.5 else 0.0
            print(f"Дверь ({x}, {y}): цель = {self.door_targets[(x, y)]}")

    def update_doors(self, dt: float) -> None:
        """Плавно двигать все двери к их целевому состоянию."""
        door_speed = 3.0  # полное открытие за ~0.33 сек
        for pos, state in list(self.doors.items()):
            target = self.door_targets.get(pos, 0.0)

            if state < target:
                # Двигаем к открытию, но не дальше цели
                self.doors[pos] = min(target, state + door_speed * dt)
            elif state > target:
                # Двигаем к закрытию, но не дальше цели
                self.doors[pos] = max(target, state - door_speed * dt)

    def is_walkable(self, x: int, y: int) -> bool:
        cell = self.cell(x, y)
        if cell in "0NSEW":
            return True
        if cell == "2":
            return self.is_door_open(x, y)
        return False

    def get_sprite_at(self, x: int, y: int) -> str | None:
        """Вернуть тип спрайта в клетке (x, y) или None."""
        cell = self.cell(x, y)
        if cell == "3":
            return "pillar"
        elif cell == "4":
            return "barrel"
        elif cell == "5":
            return "torch"
        return None