"""Скрипт для создания процедурных текстур стен.

Генерирует 5 текстур 64x64:
- north.png, south.png — кирпичная кладка
- west.png — каменные блоки
- east.png — металлические плиты
- door.png — деревянная дверь с ручкой и петлями
"""

import os
import random

import pygame


TEX_SIZE = 64
BRICK_W = 16
BRICK_H = 8
MORTAR = 2

random.seed(42)


def lerp(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )


def make_brick(base, mortar):
    surface = pygame.Surface((TEX_SIZE, TEX_SIZE))
    surface.fill(mortar)
    for row in range(TEX_SIZE // BRICK_H):
        y = row * BRICK_H
        offset = (BRICK_W // 2) if (row % 2 == 1) else 0
        for col in range(-1, TEX_SIZE // BRICK_W + 1):
            x = col * BRICK_W + offset
            v = random.uniform(-0.15, 0.15)
            color = (
                max(0, min(255, int(base[0] * (1 + v)))),
                max(0, min(255, int(base[1] * (1 + v)))),
                max(0, min(255, int(base[2] * (1 + v)))),
            )
            rect = pygame.Rect(x + MORTAR // 2, y + MORTAR // 2,
                               BRICK_W - MORTAR, BRICK_H - MORTAR)
            pygame.draw.rect(surface, color, rect)
            shadow = lerp(color, (0, 0, 0), 0.3)
            pygame.draw.line(surface, shadow,
                             (rect.left, rect.bottom - 1),
                             (rect.right - 1, rect.bottom - 1))
    for y in range(TEX_SIZE):
        alpha = int(40 * (1 - y / TEX_SIZE))
        shade = pygame.Surface((TEX_SIZE, 1), pygame.SRCALPHA)
        shade.fill((255, 255, 255, alpha))
        surface.blit(shade, (0, y))
    return surface


def make_stone(base, crack):
    surface = pygame.Surface((TEX_SIZE, TEX_SIZE))
    surface.fill(crack)
    blocks = [
        (0, 0, 32, 20), (32, 0, 32, 20),
        (0, 20, 20, 22), (20, 20, 24, 22), (44, 20, 20, 22),
        (0, 42, 32, 22), (32, 42, 32, 22),
    ]
    for bx, by, bw, bh in blocks:
        v = random.uniform(-0.2, 0.2)
        color = (
            max(0, min(255, int(base[0] * (1 + v)))),
            max(0, min(255, int(base[1] * (1 + v)))),
            max(0, min(255, int(base[2] * (1 + v)))),
        )
        rect = pygame.Rect(bx + 1, by + 1, bw - 2, bh - 2)
        pygame.draw.rect(surface, color, rect)
        for _ in range(8):
            sx = random.randint(rect.left, rect.right - 2)
            sy = random.randint(rect.top, rect.bottom - 2)
            sc = lerp(color, crack, random.uniform(0.2, 0.5))
            pygame.draw.circle(surface, sc, (sx, sy), random.randint(1, 3))
        shadow = lerp(color, (0, 0, 0), 0.4)
        pygame.draw.line(surface, shadow,
                         (rect.left, rect.bottom - 1),
                         (rect.right - 1, rect.bottom - 1))
    pygame.draw.lines(surface, crack, False,
                      [(0, 10), (20, 25), (40, 30), (64, 50)], 1)
    return surface


def make_metal(base, highlight):
    surface = pygame.Surface((TEX_SIZE, TEX_SIZE))
    surface.fill(base)
    for y in range(0, TEX_SIZE, 16):
        pygame.draw.line(surface, (40, 40, 50), (0, y), (TEX_SIZE, y), 2)
    for row in range(TEX_SIZE // 16):
        for col in range(TEX_SIZE // 16):
            cx = col * 16 + 4
            cy = row * 16 + 4
            pygame.draw.circle(surface, highlight, (cx, cy), 2)
            pygame.draw.circle(surface, (40, 40, 50), (cx + 1, cy + 1), 2)
    for i in range(TEX_SIZE):
        alpha = int(30 * (1 - abs(i - 32) / 32))
        line = pygame.Surface((1, TEX_SIZE), pygame.SRCALPHA)
        line.fill((255, 255, 255, alpha))
        surface.blit(line, (i, 0))
    return surface


def make_door_texture():
    """Текстура деревянной двери с ручкой и петлями."""
    surface = pygame.Surface((TEX_SIZE, TEX_SIZE))

    wood_base = (90, 55, 30)
    wood_dark = (60, 35, 18)
    metal = (180, 180, 180)
    metal_dark = (80, 80, 80)

    surface.fill(wood_dark)

    # Вертикальные доски (3 штуки)
    plank_width = TEX_SIZE // 3
    for i in range(3):
        x = i * plank_width
        v = random.uniform(-0.1, 0.1)
        plank_color = (
            max(0, min(255, int(wood_base[0] * (1 + v)))),
            max(0, min(255, int(wood_base[1] * (1 + v)))),
            max(0, min(255, int(wood_base[2] * (1 + v)))),
        )
        pygame.draw.rect(surface, plank_color,
                         (x + 1, 0, plank_width - 2, TEX_SIZE))

        for y in range(0, TEX_SIZE, 3):
            alpha = random.randint(20, 40)
            line = pygame.Surface((plank_width - 2, 1), pygame.SRCALPHA)
            line.fill((0, 0, 0, alpha))
            surface.blit(line, (x + 1, y))

        pygame.draw.line(surface, wood_dark, (x, 0), (x, TEX_SIZE), 1)

    # Горизонтальные перемычки
    for y_pos in [4, TEX_SIZE - 6]:
        pygame.draw.rect(surface, wood_dark, (0, y_pos, TEX_SIZE, 3))

    # Петли слева
    for hinge_y in [12, TEX_SIZE - 18]:
        pygame.draw.rect(surface, metal, (2, hinge_y, 6, 10))
        pygame.draw.rect(surface, metal_dark, (2, hinge_y + 9, 6, 1))
        pygame.draw.circle(surface, metal_dark, (5, hinge_y + 5), 2)

    # Ручка справа посередине
    handle_y = TEX_SIZE // 2
    handle_x = TEX_SIZE - 14
    pygame.draw.circle(surface, metal, (handle_x + 5, handle_y), 6)
    pygame.draw.circle(surface, metal_dark, (handle_x + 5, handle_y), 6, 1)
    pygame.draw.rect(surface, metal, (handle_x - 4, handle_y - 2, 10, 4))
    pygame.draw.rect(surface, metal_dark, (handle_x - 4, handle_y + 1, 10, 1))
    pygame.draw.line(surface, (230, 230, 230),
                     (handle_x - 3, handle_y - 1),
                     (handle_x + 5, handle_y - 1), 1)

    # Градиент тени снизу
    for y in range(TEX_SIZE):
        alpha = int(50 * (y / TEX_SIZE))
        shade = pygame.Surface((TEX_SIZE, 1), pygame.SRCALPHA)
        shade.fill((0, 0, 0, alpha))
        surface.blit(shade, (0, y))

    return surface

def make_pillar_texture():
    """Текстура колонны (каменный столб)."""
    surface = pygame.Surface((TEX_SIZE, TEX_SIZE), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))  # прозрачный фон
    
    stone = (130, 130, 140)
    stone_dark = (80, 80, 90)
    stone_light = (160, 160, 170)
    
    # Основание колонны (широкое)
    pygame.draw.rect(surface, stone_dark, (8, 50, 48, 12))
    pygame.draw.rect(surface, stone, (10, 48, 44, 10))
    
    # Тело колонны (цилиндр)
    for y in range(10, 50):
        # Градиент для объёма (светлее в центре)
        for x in range(16, 48):
            dist_from_center = abs(x - 32) / 16
            brightness = 1.0 - dist_from_center * 0.3
            color = (
                int(stone[0] * brightness),
                int(stone[1] * brightness),
                int(stone[2] * brightness),
            )
            surface.set_at((x, y), color)
    
    # Вертикальные линии (каннелюры)
    for x in [20, 24, 28, 32, 36, 40, 44]:
        pygame.draw.line(surface, stone_dark, (x, 10), (x, 48), 1)
    
    # Капитель (верхняя часть)
    pygame.draw.rect(surface, stone_light, (12, 8, 40, 4))
    pygame.draw.rect(surface, stone, (10, 6, 44, 4))
    
    return surface


def make_barrel_texture():
    """Текстура бочки."""
    surface = pygame.Surface((TEX_SIZE, TEX_SIZE), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    
    wood = (100, 60, 30)
    wood_dark = (60, 35, 18)
    metal = (100, 100, 110)
    
    # Тело бочки (овал)
    for y in range(15, 55):
        # Форма бочки (шире в середине)
        width = 40 - abs(y - 35) * 0.5
        x_start = int(32 - width / 2)
        x_end = int(32 + width / 2)
        
        for x in range(x_start, x_end):
            v = random.uniform(-0.1, 0.1)
            color = (
                max(0, min(255, int(wood[0] * (1 + v)))),
                max(0, min(255, int(wood[1] * (1 + v)))),
                max(0, min(255, int(wood[2] * (1 + v)))),
            )
            surface.set_at((x, y), color)
    
    # Металлические обручи
    for y_pos in [20, 35, 50]:
        width = 40 - abs(y_pos - 35) * 0.5
        x_start = int(32 - width / 2)
        x_end = int(32 + width / 2)
        pygame.draw.line(surface, metal, (x_start, y_pos), (x_end, y_pos), 2)
    
    # Верх и низ бочки
    pygame.draw.ellipse(surface, wood_dark, (12, 12, 40, 8))
    pygame.draw.ellipse(surface, wood_dark, (12, 52, 40, 8))
    
    return surface


def make_torch_texture():
    """Текстура факела с пламенем."""
    surface = pygame.Surface((TEX_SIZE, TEX_SIZE), pygame.SRCALPHA)
    surface.fill((0, 0, 0, 0))
    
    wood = (80, 50, 30)
    fire_yellow = (255, 220, 100)
    fire_orange = (255, 140, 50)
    fire_red = (200, 50, 20)
    
    # Деревянная рукоять
    pygame.draw.rect(surface, wood, (28, 35, 8, 25))
    
    # Обмотка тканью
    pygame.draw.rect(surface, (100, 80, 60), (26, 32, 12, 6))
    
    # Пламя (несколько слоёв)
    # Внешнее (красное)
    pygame.draw.ellipse(surface, fire_red, (20, 10, 24, 25))
    # Среднее (оранжевое)
    pygame.draw.ellipse(surface, fire_orange, (24, 15, 16, 18))
    # Внутреннее (жёлтое)
    pygame.draw.ellipse(surface, fire_yellow, (28, 20, 8, 10))
    
    # Искры
    for _ in range(5):
        spark_x = random.randint(25, 39)
        spark_y = random.randint(5, 20)
        surface.set_at((spark_x, spark_y), fire_yellow)
    
    return surface


def main():
    """Создать все текстуры и сохранить в папку textures/."""
    pygame.init()
    os.makedirs("textures", exist_ok=True)

    textures = {
        "north": make_brick((180, 90, 70), (90, 70, 60)),
        "south": make_brick((140, 110, 90), (80, 60, 50)),
        "west": make_stone((120, 120, 130), (60, 60, 70)),
        "east": make_metal((100, 110, 120), (180, 190, 200)),
        "door": make_door_texture(),
        "pillar": make_pillar_texture(),
        "barrel": make_barrel_texture(),
        "torch": make_torch_texture(),
    }

    for name, surface in textures.items():
        path = f"textures/{name}.png"
        pygame.image.save(surface, path)
        print(f"Создана текстура: {path}")

    print("Готово!")


if __name__ == "__main__":
    main()