"""Отладочная панель (HUD) для отображения FPS, координат и угла."""

from __future__ import annotations

import math

import pygame


def draw_hud(
    surface: pygame.Surface,
    fps: float,
    pos_x: float,
    pos_y: float,
    dir_x: float,
    dir_y: float,
    screen_width: int,
    screen_height: int,
) -> None:
    """Нарисовать отладочную панель в левом верхнем углу.

    Args:
        surface: поверхность для отрисовки.
        fps: текущий FPS.
        pos_x, pos_y: координаты игрока.
        dir_x, dir_y: вектор направления.
        screen_width, screen_height: размер экрана.
    """
    font = pygame.font.SysFont("consolas", 16)
    color = (255, 255, 255)

    # Вычисляем угол поворота в градусах (0-360)
    angle_rad = math.atan2(dir_y, dir_x)
    angle_deg = math.degrees(angle_rad) % 360

    lines = [
        f"FPS: {fps:.1f}",
        f"Pos: ({pos_x:.2f}, {pos_y:.2f})",
        f"Angle: {angle_deg:.0f}°",
        f"Rays: {screen_width}",
        f"Res: {screen_width}x{screen_height}",
    ]

    # Рисуем полупрозрачный фон
    max_w = max(font.size(line)[0] for line in lines)
    bg_surf = pygame.Surface((max_w + 20, len(lines) * 22 + 10), pygame.SRCALPHA)
    bg_surf.fill((0, 0, 0, 150))
    surface.blit(bg_surf, (10, 10))

    # Рисуем текст
    for i, line in enumerate(lines):
        text = font.render(line, True, color)
        surface.blit(text, (20, 15 + i * 22))