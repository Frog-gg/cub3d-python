import pygame
import pytest

from cub3d.raycast import RayHit
from cub3d.renderer import render_frame


@pytest.fixture(autouse=True)
def init_pygame():
    pygame.init()
    yield
    pygame.quit()


def test_render_floor_ceiling_colors():
    surface = pygame.Surface((100, 100))
    floor_color = (60, 60, 70)
    ceiling_color = (150, 190, 230)
    hits = []  

    render_frame(surface, floor_color, ceiling_color, hits, 100)

    pixel_ceiling = surface.get_at((50, 25))
    assert pixel_ceiling[:3] == ceiling_color

    pixel_floor = surface.get_at((50, 75))
    assert pixel_floor[:3] == floor_color


def test_render_wall_strip():
    surface = pygame.Surface((100, 100))
    floor_color = (60, 60, 70)
    ceiling_color = (150, 190, 230)

    hit = RayHit(distance=2.0, side=1, wall_x=0.5, texture_name="NO")
    hits = [hit] * 100  # все столбцы

    render_frame(surface, floor_color, ceiling_color, hits, 100)

    pixel_center = surface.get_at((50, 50))
    assert pixel_center[:3] == (180, 180, 180)


def test_render_wall_height():
    surface = pygame.Surface((100, 100))
    floor_color = (60, 60, 70)
    ceiling_color = (150, 190, 230)

    hit_close = RayHit(distance=1.0, side=0, wall_x=0.5, texture_name="WE")
    hits_close = [hit_close] * 100

    render_frame(surface, floor_color, ceiling_color, hits_close, 100)

    pixel_top = surface.get_at((50, 5))
    pixel_bottom = surface.get_at((50, 95))
    assert pixel_top[:3] == (120, 120, 120)
    assert pixel_bottom[:3] == (120, 120, 120)
