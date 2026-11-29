"""Алгоритм DDA для рейкастинга."""

from __future__ import annotations

from dataclasses import dataclass

from .scene import Scene


@dataclass
class RayHit:
    """Результат трассировки одного луча."""

    distance: float
    side: int
    wall_x: float
    texture_name: str
    door_state: float = 0.0  # текущая степень открытия (0..1)


def cast_ray(
    pos_x: float,
    pos_y: float,
    dir_x: float,
    dir_y: float,
    plane_x: float,
    plane_y: float,
    camera_x: float,
    scene: Scene,
) -> RayHit:
    ray_x = dir_x + plane_x * camera_x
    ray_y = dir_y + plane_y * camera_x

    map_x = int(pos_x)
    map_y = int(pos_y)

    delta_dist_x = abs(1.0 / ray_x) if ray_x != 0 else float("inf")
    delta_dist_y = abs(1.0 / ray_y) if ray_y != 0 else float("inf")

    if ray_x < 0:
        step_x = -1
        side_dist_x = (pos_x - map_x) * delta_dist_x
    else:
        step_x = 1
        side_dist_x = (map_x + 1.0 - pos_x) * delta_dist_x

    if ray_y < 0:
        step_y = -1
        side_dist_y = (pos_y - map_y) * delta_dist_y
    else:
        step_y = 1
        side_dist_y = (map_y + 1.0 - pos_y) * delta_dist_y

    side = 0
    max_steps = 2 * (scene.width + scene.height)
    hit_cell = "1"
    hit_door_state = 0.0

    for _ in range(max_steps):
        if side_dist_x < side_dist_y:
            side_dist_x += delta_dist_x
            map_x += step_x
            side = 0
        else:
            side_dist_y += delta_dist_y
            map_y += step_y
            side = 1

        cell = scene.cell(map_x, map_y)
        if cell == "1":
            hit_cell = cell
            break
        elif cell == "2":
            # Дверь: считаем стеной, если закрыта больше чем наполовину
            door_state = scene.doors.get((map_x, map_y), 0.0)
            if door_state < 0.95:
                hit_cell = cell
                hit_door_state = door_state
                break
    else:
        raise RuntimeError("Луч не нашёл стену — карта не замкнута")

    if side == 0:
        perp_dist = side_dist_x - delta_dist_x
    else:
        perp_dist = side_dist_y - delta_dist_y

    if side == 0:
        hit = pos_y + perp_dist * ray_y
    else:
        hit = pos_x + perp_dist * ray_x
    wall_x = hit - int(hit)

    if hit_cell == "2":
        texture_name = "DOOR"
    else:
        texture_name = _wall_facing(side, ray_x, ray_y)

    return RayHit(
        distance=perp_dist,
        side=side,
        wall_x=wall_x,
        texture_name=texture_name,
        door_state=hit_door_state,
    )


def _wall_facing(side: int, ray_x: float, ray_y: float) -> str:
    if side == 0:
        return "EA" if ray_x > 0 else "WE"
    else:
        return "SO" if ray_y > 0 else "NO"


def cast_all_rays(
    pos_x: float,
    pos_y: float,
    dir_x: float,
    dir_y: float,
    plane_x: float,
    plane_y: float,
    screen_width: int,
    scene: Scene,
) -> list[RayHit]:
    hits = []
    for x in range(screen_width):
        camera_x = 2.0 * x / screen_width - 1.0
        hit = cast_ray(pos_x, pos_y, dir_x, dir_y, plane_x, plane_y, camera_x, scene)
        hits.append(hit)
    return hits