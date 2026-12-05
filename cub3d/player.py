from __future__ import annotations

import math

FOV_DEG = 66.0

FOV_TAN = math.tan(math.radians(FOV_DEG / 2))


def initial_dir_plane(
    direction: str,
) -> tuple[tuple[float, float], tuple[float, float]]:

    if direction == "N":
        return (0.0, -1.0), (FOV_TAN, 0.0)
    elif direction == "S":
        return (0.0, 1.0), (-FOV_TAN, 0.0)
    elif direction == "E":
        return (1.0, 0.0), (0.0, FOV_TAN)
    elif direction == "W":
        return (-1.0, 0.0), (0.0, -FOV_TAN)
    else:
        raise ValueError(f"Неизвестное направление: {direction!r}")


def rotate_vectors(
    dir_x: float, dir_y: float, plane_x: float, plane_y: float, angle_rad: float
) -> tuple[float, float, float, float]:

    cos_a = math.cos(angle_rad)
    sin_a = math.sin(angle_rad)

    new_dir_x = dir_x * cos_a - dir_y * sin_a
    new_dir_y = dir_x * sin_a + dir_y * cos_a

    new_plane_x = plane_x * cos_a - plane_y * sin_a
    new_plane_y = plane_x * sin_a + plane_y * cos_a

    return new_dir_x, new_dir_y, new_plane_x, new_plane_y


def move_forward(
    pos_x: float, pos_y: float, dir_x: float, dir_y: float, distance: float
) -> tuple[float, float]:

    return pos_x + dir_x * distance, pos_y + dir_y * distance


def move_right(
    pos_x: float, pos_y: float, dir_x: float, dir_y: float, distance: float
) -> tuple[float, float]:

    right_x = -dir_y
    right_y = dir_x
    return pos_x + right_x * distance, pos_y + right_y * distance
