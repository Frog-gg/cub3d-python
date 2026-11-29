from __future__ import annotations

import os

import pygame

from .raycast import RayHit


class TextureManager:
    """Загрузка и хранение текстур стен и спрайтов."""

    def __init__(self, texture_paths: dict[str, str]) -> None:
        """Загрузить текстуры из файлов."""
        self.textures: dict[str, pygame.Surface] = {}
        self.columns: dict[str, list[pygame.Surface]] = {}

        # 1. Загружаем текстуры стен
        for side, path in texture_paths.items():
            # ВАЖНО: convert_alpha сохраняет прозрачность (если она есть)
            surface = pygame.image.load(path).convert_alpha()
            self.textures[side] = surface

            width, height = surface.get_size()
            cols = []
            for x in range(width):
                col = surface.subsurface((x, 0, 1, height)).copy()
                cols.append(col)
            self.columns[side] = cols

        # 2. Загружаем текстуру двери
        door_path = "textures/door.png"
        if os.path.isfile(door_path):
            door_surface = pygame.image.load(door_path).convert_alpha()
            self.textures["DOOR"] = door_surface
            dw, dh = door_surface.get_size()
            cols = []
            for x in range(dw):
                col = door_surface.subsurface((x, 0, 1, dh)).copy()
                cols.append(col)
            self.columns["DOOR"] = cols

        # 3. Загружаем текстуры спрайтов (колонна, бочка, факел)
        for sprite_name in ["pillar", "barrel", "torch"]:
            sprite_path = f"textures/{sprite_name}.png"
            if os.path.isfile(sprite_path):
                sprite_surface = pygame.image.load(sprite_path).convert_alpha()
                self.textures[sprite_name] = sprite_surface

    def get_column(self, side: str, tex_x: int) -> pygame.Surface:
        """Получить столбец текстуры."""
        return self.columns[side][tex_x]


def render_frame(
    surface: pygame.Surface,
    floor_color: tuple[int, int, int],
    ceiling_color: tuple[int, int, int],
    hits: list[RayHit],
    screen_height: int,
    texture_manager: TextureManager | None = None,
) -> list[float]:
    """Отрисовать один кадр и вернуть z-buffer для спрайтов.

    Returns:
        Список расстояний до стен для каждого столбца экрана.
    """
    width = surface.get_width()
    height = screen_height
    horizon = height // 2

    # Z-buffer: расстояние до стены для каждого столбца
    z_buffer: list[float] = [float("inf")] * width

    # Пол и потолок
    surface.fill(ceiling_color, (0, 0, width, horizon))
    surface.fill(floor_color, (0, horizon, width, height - horizon))

    # Рисуем полосы стен
    for x, hit in enumerate(hits):
        strip_height = int(height / hit.distance)
        top = horizon - strip_height // 2
        bottom = top + strip_height

        draw_top = max(0, top)
        draw_bottom = min(height, bottom)

        if draw_bottom <= draw_top:
            continue

        # Записываем расстояние в z-buffer
        if 0 <= x < width:
            z_buffer[x] = hit.distance

        if texture_manager is None:
            # Режим без текстур
            if hit.texture_name == "DOOR":
                color = (139, 90, 43)
            elif hit.side == 0:
                color = (120, 120, 120)
            else:
                color = (180, 180, 180)
            pygame.draw.line(surface, color, (x, draw_top), (x, draw_bottom))
        else:
            # Режим с текстурами
            tex_x = int(hit.wall_x * 64)
            if hit.texture_name in ("WE", "SO"):
                tex_x = 63 - tex_x

            # Сдвиг текстуры двери при открытии
            if hit.texture_name == "DOOR" and hit.door_state > 0.0:
                shift = int(hit.door_state * 64)
                tex_x = (tex_x + shift) % 64

            column = texture_manager.get_column(hit.texture_name, tex_x)
            scaled = pygame.transform.scale(column, (1, strip_height))

            # Затенение по расстоянию
            fog_factor = min(1.0, hit.distance / 12.0)
            if fog_factor > 0.05:
                fog = pygame.Surface((1, strip_height), pygame.SRCALPHA)
                fog.fill((0, 0, 0, int(fog_factor * 200)))
                scaled.blit(fog, (0, 0))

            src_top = max(0, -top)
            src_bottom = min(strip_height, height - top)

            if src_bottom > src_top:
                surface.blit(
                    scaled.subsurface((0, src_top, 1, src_bottom - src_top)),
                    (x, draw_top),
                )

    # Возвращаем z-buffer для отрисовки спрайтов
    return z_buffer