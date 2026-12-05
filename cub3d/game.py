from __future__ import annotations

import sys
import time

import pygame

from .player import initial_dir_plane, move_forward, move_right, rotate_vectors
from .raycast import cast_all_rays
from .renderer import TextureManager, render_frame
from .scene import Scene

DEFAULT_WIDTH = 960
DEFAULT_HEIGHT = 600

MOVE_SPEED = 3.0

ROTATE_SPEED = 2.0

WALL_MARGIN = 0.2

MOUSE_SENSITIVITY = 0.003


class Game:

    def __init__(
        self, scene: Scene, width: int = DEFAULT_WIDTH, height: int = DEFAULT_HEIGHT
    ) -> None:

        self.scene = scene
        self.width = width
        self.height = height

        self.pos_x = scene.spawn_x
        self.pos_y = scene.spawn_y
        self.dir, self.plane = initial_dir_plane(scene.spawn_dir)
        self.dir_x, self.dir_y = self.dir
        self.plane_x, self.plane_y = self.plane

        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("cub3D")
        self.clock = pygame.time.Clock()

        self.show_minimap = True
        self.show_hud = True

        self.mouse_captured = True
        pygame.mouse.set_visible(False)
        pygame.event.set_grab(True)

        self.texture_manager = TextureManager(scene.textures)

        from .sprite import load_sprites
        self.sprites = load_sprites(scene)

    def _is_walkable(self, x: float, y: float) -> bool:
        for dx in (-WALL_MARGIN, WALL_MARGIN):
            for dy in (-WALL_MARGIN, WALL_MARGIN):
                check_x = int(x + dx)
                check_y = int(y + dy)
                if not self.scene.is_walkable(check_x, check_y):
                    return False
        return True

    def _handle_input(self, dt: float) -> None:

        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            angle = -ROTATE_SPEED * dt
            self.dir_x, self.dir_y, self.plane_x, self.plane_y = rotate_vectors(
                self.dir_x, self.dir_y, self.plane_x, self.plane_y, angle
            )
        if keys[pygame.K_RIGHT]:
            angle = ROTATE_SPEED * dt
            self.dir_x, self.dir_y, self.plane_x, self.plane_y = rotate_vectors(
                self.dir_x, self.dir_y, self.plane_x, self.plane_y, angle
            )

        if keys[pygame.K_w]:
            new_x, new_y = move_forward(
                self.pos_x, self.pos_y, self.dir_x, self.dir_y, MOVE_SPEED * dt
            )
            if self._is_walkable(new_x, self.pos_y):
                self.pos_x = new_x
            if self._is_walkable(self.pos_x, new_y):
                self.pos_y = new_y
        if keys[pygame.K_s]:
            new_x, new_y = move_forward(
                self.pos_x, self.pos_y, self.dir_x, self.dir_y, -MOVE_SPEED * dt
            )
            if self._is_walkable(new_x, self.pos_y):
                self.pos_x = new_x
            if self._is_walkable(self.pos_x, new_y):
                self.pos_y = new_y

        if keys[pygame.K_a]:
            new_x, new_y = move_right(
                self.pos_x, self.pos_y, self.dir_x, self.dir_y, -MOVE_SPEED * dt
            )
            if self._is_walkable(new_x, self.pos_y):
                self.pos_x = new_x
            if self._is_walkable(self.pos_x, new_y):
                self.pos_y = new_y
        if keys[pygame.K_d]:
            new_x, new_y = move_right(
                self.pos_x, self.pos_y, self.dir_x, self.dir_y, MOVE_SPEED * dt
            )
            if self._is_walkable(new_x, self.pos_y):
                self.pos_x = new_x
            if self._is_walkable(self.pos_x, new_y):
                self.pos_y = new_y

    def _try_toggle_door(self) -> None:
        check_x = int(self.pos_x + self.dir_x * 1.5)
        check_y = int(self.pos_y + self.dir_y * 1.5)
        if self.scene.is_door(check_x, check_y):
            self.scene.toggle_door(check_x, check_y)
            print(f"Дверь ({check_x}, {check_y}) переключена!")

    def run(self) -> None:
        running = True
        last_time = time.perf_counter()
        frame_count = 0
        fps_timer = 0.0
        fps = 0.0

        while running:
            current_time = time.perf_counter()
            dt = current_time - last_time
            last_time = current_time

            frame_count += 1
            fps_timer += dt
            if fps_timer >= 1.0:
                fps = frame_count / fps_timer
                pygame.display.set_caption(f"cub3D — FPS: {fps:.1f}")
                frame_count = 0
                fps_timer = 0.0

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_TAB:
                        self.mouse_captured = not self.mouse_captured
                        pygame.mouse.set_visible(not self.mouse_captured)
                        pygame.event.set_grab(self.mouse_captured)
                    elif event.key == pygame.K_m:
                        self.show_minimap = not self.show_minimap
                    elif event.key == pygame.K_h:
                        self.show_hud = not self.show_hud
                    elif event.key == pygame.K_e:
                        self._try_toggle_door()

            self._handle_input(dt)

            self.scene.update_doors(dt)

            self.scene.update_doors(dt)

            if self.mouse_captured:
                mouse_dx, mouse_dy = pygame.mouse.get_rel()
                if mouse_dx != 0:
                    angle = -mouse_dx * MOUSE_SENSITIVITY
                    self.dir_x, self.dir_y, self.plane_x, self.plane_y = rotate_vectors(
                        self.dir_x, self.dir_y, self.plane_x, self.plane_y, angle
                    )

            hits = cast_all_rays(
                self.pos_x,
                self.pos_y,
                self.dir_x,
                self.dir_y,
                self.plane_x,
                self.plane_y,
                self.width,
                self.scene,
            )

            floor = self.scene.floor_color or (60, 60, 70)
            ceiling = self.scene.ceiling_color or (150, 190, 230)

            z_buffer = render_frame(
            self.screen,
            floor,
            ceiling,
            hits,
            self.height,
            self.texture_manager,
            )

            if self.show_hud:
                from .hud import draw_hud
                draw_hud(
                    self.screen,
                    fps,
                    self.pos_x,
                    self.pos_y,
                    self.dir_x,
                    self.dir_y,
                    self.width,
                    self.height,
                )

            if self.show_minimap:
                from .minimap import draw_minimap
                draw_minimap(
                    self.screen,
                    self.scene,
                    self.pos_x,
                    self.pos_y,
                    self.dir_x,
                    self.dir_y,
                    self.plane_x,
                    self.plane_y,
                    hits,
                    self.width,
                )

            from .sprite import update_sprite_distances, render_sprites
            update_sprite_distances(self.sprites, self.pos_x, self.pos_y)
            render_sprites(
                self.screen,
                self.sprites,
                self.pos_x,
                self.pos_y,
                self.dir_x,
                self.dir_y,
                self.plane_x,
                self.plane_y,
                self.texture_manager,
                z_buffer, 
            )

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit(0)
