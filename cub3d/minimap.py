from __future__ import annotations

import pygame

from .raycast import RayHit
from .scene import Scene


MINIMAP_SIZE = 200

CELL_SIZE = 10

COLOR_WALL = (100, 100, 100)
COLOR_FLOOR = (30, 30, 30)
COLOR_PLAYER = (255, 0, 0)
COLOR_DIR = (0, 255, 0)


def draw_minimap(
    surface: pygame.Surface,
    scene: Scene,
    pos_x: float,
    pos_y: float,
    dir_x: float,
    dir_y: float,
    plane_x: float,
    plane_y: float,
    hits: list[RayHit],
    screen_width: int,
) -> None:

    minimap = pygame.Surface((MINIMAP_SIZE, MINIMAP_SIZE), pygame.SRCALPHA)
    minimap.fill((0, 0, 0, 180)) 

    scale = CELL_SIZE

    offset_x = (MINIMAP_SIZE - scene.width * scale) // 2
    offset_y = (MINIMAP_SIZE - scene.height * scale) // 2

    for y in range(scene.height):
        for x in range(scene.width):
            cell = scene.cell(x, y)
            if cell == "1":
                color = COLOR_WALL
            else:
                color = COLOR_FLOOR
            rect = pygame.Rect(
                offset_x + x * scale,
                offset_y + y * scale,
                scale,
                scale,
            )
            pygame.draw.rect(minimap, color, rect)

    step = max(1, screen_width // 20)
    for i in range(0, screen_width, step):
        if i < len(hits):
            hit = hits[i]
            camera_x = 2.0 * i / screen_width - 1.0
            ray_x = dir_x + plane_x * camera_x
            ray_y = dir_y + plane_y * camera_x

            end_x = pos_x + ray_x * hit.distance
            end_y = pos_y + ray_y * hit.distance

            start_px = (int(pos_x * scale) + offset_x, int(pos_y * scale) + offset_y)
            end_px = (int(end_x * scale) + offset_x, int(end_y * scale) + offset_y)

            pygame.draw.line(minimap, (255, 255, 0, 80), start_px, end_px, 1)

    plane_length = 0.5  # длина конуса в клетках
    left_x = pos_x + plane_x * plane_length
    left_y = pos_y + plane_y * plane_length
    right_x = pos_x - plane_x * plane_length
    right_y = pos_y - plane_y * plane_length

    cone_points = [
        (int(pos_x * scale) + offset_x, int(pos_y * scale) + offset_y),
        (int(left_x * scale) + offset_x, int(left_y * scale) + offset_y),
        (int(right_x * scale) + offset_x, int(right_y * scale) + offset_y),
    ]
    pygame.draw.polygon(minimap, (0, 200, 0, 60), cone_points)

    dir_length = 1.0
    dir_end_x = pos_x + dir_x * dir_length
    dir_end_y = pos_y + dir_y * dir_length
    pygame.draw.line(
        minimap,
        COLOR_DIR,
        (int(pos_x * scale) + offset_x, int(pos_y * scale) + offset_y),
        (int(dir_end_x * scale) + offset_x, int(dir_end_y * scale) + offset_y),
        2,
    )

    player_pos = (int(pos_x * scale) + offset_x, int(pos_y * scale) + offset_y)
    pygame.draw.circle(minimap, COLOR_PLAYER, player_pos, 3)

    surface.blit(minimap, (surface.get_width() - MINIMAP_SIZE - 10, 10))
