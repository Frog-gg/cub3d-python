"""Система спрайтов для cub3D."""

from __future__ import annotations

import math
import random
import time

import pygame

from .scene import Scene


class Sprite:
    """Один спрайт в сцене."""

    def __init__(self, x: float, y: float, texture_name: str):
        self.x = x
        self.y = y
        self.texture_name = texture_name
        self.distance = 0.0
        # Случайный сдвиг фазы — чтобы факелы мерцали в разном ритме
        self.anim_offset = random.random() * 10.0


def load_sprites(scene: Scene) -> list[Sprite]:
    """Загрузить все спрайты из сцены."""
    sprites = []
    for y in range(scene.height):
        for x in range(scene.width):
            sprite_type = scene.get_sprite_at(x, y)
            if sprite_type:
                sprites.append(Sprite(x + 0.5, y + 0.5, sprite_type))
    return sprites


def update_sprite_distances(
    sprites: list[Sprite],
    pos_x: float,
    pos_y: float,
) -> None:
    """Вычислить расстояние от игрока до каждого спрайта."""
    for sprite in sprites:
        dx = sprite.x - pos_x
        dy = sprite.y - pos_y
        sprite.distance = (dx * dx + dy * dy) ** 0.5


def render_sprites(
    surface: pygame.Surface,
    sprites: list[Sprite],
    pos_x: float,
    pos_y: float,
    dir_x: float,
    dir_y: float,
    plane_x: float,
    plane_y: float,
    texture_manager,
    z_buffer: list[float],
) -> None:
    """Отрисовать все спрайты с учётом z-buffer."""
    # Сортируем спрайты от дальнего к ближнему
    sprites_sorted = sorted(sprites, key=lambda s: s.distance, reverse=True)

    for sprite in sprites_sorted:
        # Вектор от игрока к спрайту
        sprite_x = sprite.x - pos_x
        sprite_y = sprite.y - pos_y

        # Преобразуем в пространство камеры
        inv_det = 1.0 / (plane_x * dir_y - dir_x * plane_y)
        transform_x = inv_det * (dir_y * sprite_x - dir_x * sprite_y)
        transform_y = inv_det * (-plane_y * sprite_x + plane_x * sprite_y)

        # Спрайт за камерой
        if transform_y <= 0:
            continue

        # Экранная координата X
        sprite_screen_x = int(
            (surface.get_width() / 2) * (1 + transform_x / transform_y)
        )

        # Размер спрайта на экране
        sprite_height = abs(int(surface.get_height() / transform_y))
        sprite_width = sprite_height

        # Мерцание факелов: пульсация только пламени (верхняя часть)
        is_torch = sprite.texture_name == "torch"
        flame_height_ratio = 0.55  # пламя занимает верхние 55% спрайта
        flame_scale = 1.0

        if is_torch:
            t = time.time() * 8.0 + sprite.anim_offset
            flame_scale = 1.0 + 0.12 * (
                0.7 * math.sin(t) + 0.3 * math.sin(t * 2.3)
            )

        # Границы отрисовки
        draw_start_y = max(0, -sprite_height // 2 + surface.get_height() // 2)
        draw_end_y = min(
            surface.get_height(), sprite_height // 2 + surface.get_height() // 2
        )
        draw_start_x = max(0, -sprite_width // 2 + sprite_screen_x)
        draw_end_x = min(surface.get_width(), sprite_width // 2 + sprite_screen_x)

        # Получаем текстуру спрайта
        if sprite.texture_name not in texture_manager.textures:
            continue
        texture = texture_manager.textures[sprite.texture_name]

        # Для факелов: разделяем на пламя (верх) и палку (низ)
        # ВАЖНО: палка всегда на фиксированном месте, пульсирует только верх пламени
        flame_zone_height = int(sprite_height * flame_height_ratio)
        stick_zone_height = sprite_height - flame_zone_height

        if is_torch:
            # Пламя пульсирует: растёт вверх от фиксированной нижней границы
            flame_screen_height = int(flame_zone_height * flame_scale)
            # Палка всегда начинается с фиксированной позиции
            stick_draw_start_y = draw_start_y + flame_zone_height
            # Пламя рисуется выше палки (его низ = верх палки)
            flame_draw_start_y = stick_draw_start_y - flame_screen_height
        else:
            flame_screen_height = 0
            stick_draw_start_y = draw_start_y + flame_zone_height
            flame_draw_start_y = draw_start_y

        # Отрисовываем спрайт по столбцам с проверкой z-buffer
        for stripe in range(draw_start_x, draw_end_x):
            # Проверяем z-buffer (спрайт должен быть ближе стены)
            if stripe < len(z_buffer) and transform_y < z_buffer[stripe]:
                # Координата X в текстуре
                tex_x = int(
                    256
                    * (stripe - (-sprite_width // 2 + sprite_screen_x))
                    * 64
                    / sprite_width
                ) / 256
                tex_x = int(tex_x)
                tex_x = max(0, min(63, tex_x))

                if is_torch:
                    # Рисуем пламя (верхняя часть текстуры)
                    flame_tex_height = int(64 * flame_height_ratio)
                    flame_column = texture.subsurface(
                        (tex_x, 0, 1, flame_tex_height)
                    ).copy()
                    flame_scaled = pygame.transform.scale(
                        flame_column, (1, flame_screen_height)
                    )
                    surface.blit(flame_scaled, (stripe, flame_draw_start_y))

                    # Рисуем палку (нижняя часть текстуры)
                    stick_tex_height = 64 - flame_tex_height
                    stick_column = texture.subsurface(
                        (tex_x, flame_tex_height, 1, stick_tex_height)
                    ).copy()
                    stick_scaled = pygame.transform.scale(
                        stick_column, (1, stick_zone_height)
                    )
                    surface.blit(stick_scaled, (stripe, stick_draw_start_y))
                else:
                    # Обычный спрайт: рисуем целиком
                    column = texture.subsurface((tex_x, 0, 1, 64)).copy()
                    scaled = pygame.transform.scale(column, (1, sprite_height))
                    surface.blit(scaled, (stripe, draw_start_y))