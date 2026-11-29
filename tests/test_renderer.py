"""Тесты на отрисовку кадра."""

import pygame
import pytest

from cub3d.raycast import RayHit
from cub3d.renderer import render_frame


@pytest.fixture(autouse=True)
def init_pygame():
    """Инициализировать pygame для тестов."""
    pygame.init()
    yield
    pygame.quit()


def test_render_floor_ceiling_colors():
    """Цвета пола и потолка отрисовываются правильно."""
    surface = pygame.Surface((100, 100))
    floor_color = (60, 60, 70)
    ceiling_color = (150, 190, 230)
    hits = []  # нет стен

    render_frame(surface, floor_color, ceiling_color, hits, 100)

    # Проверяем цвет потолка (верхняя половина)
    pixel_ceiling = surface.get_at((50, 25))
    assert pixel_ceiling[:3] == ceiling_color

    # Проверяем цвет пола (нижняя половина)
    pixel_floor = surface.get_at((50, 75))
    assert pixel_floor[:3] == floor_color


def test_render_wall_strip():
    """Полоса стены рисуется в центре экрана."""
    surface = pygame.Surface((100, 100))
    floor_color = (60, 60, 70)
    ceiling_color = (150, 190, 230)

    # Создаём фиктивный RayHit: стена на расстоянии 2, side=1
    hit = RayHit(distance=2.0, side=1, wall_x=0.5, texture_name="NO")
    hits = [hit] * 100  # все столбцы

    render_frame(surface, floor_color, ceiling_color, hits, 100)

    # Проверяем, что в центре экрана есть стена (не пол и не потолок)
    pixel_center = surface.get_at((50, 50))
    # Стена side=1 светлее: (180, 180, 180)
    assert pixel_center[:3] == (180, 180, 180)


def test_render_wall_height():
    """Высота полосы обратно пропорциональна расстоянию."""
    surface = pygame.Surface((100, 100))
    floor_color = (60, 60, 70)
    ceiling_color = (150, 190, 230)

    # Стена на расстоянии 1 должна занимать весь экран
    hit_close = RayHit(distance=1.0, side=0, wall_x=0.5, texture_name="WE")
    hits_close = [hit_close] * 100

    render_frame(surface, floor_color, ceiling_color, hits_close, 100)

    # Проверяем, что стена занимает большую часть экрана
    pixel_top = surface.get_at((50, 5))
    pixel_bottom = surface.get_at((50, 95))
    # Оба должны быть цветом стены (120, 120, 120) для side=0
    assert pixel_top[:3] == (120, 120, 120)
    assert pixel_bottom[:3] == (120, 120, 120)
