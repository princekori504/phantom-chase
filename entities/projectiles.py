"""Fireball projectiles used by player and chaser enemy."""

from collections import deque

import pygame

from config.settings import NEON_ORANGE, NEON_RED, WHITE, WIDTH


class Fireball:
    """Horizontal projectile with fading trail."""

    BASE_SPEED = 14

    def __init__(self, x, y, direction, is_player=True, speed_mult=1.0):
        self.x = x
        self.y = y
        self.vx = direction * (self.BASE_SPEED * speed_mult)
        self.vy = 0
        self.radius = 8
        self.is_player = is_player
        self.life = 90
        self.active = True
        self.trail = deque(maxlen=8)

    def update(self):
        self.trail.append((self.x, self.y))
        self.x += self.vx
        self.life -= 1
        if self.life <= 0:
            self.active = False

    def draw(self, surface, cam_x):
        sx = self.x - cam_x
        if -50 < sx < WIDTH + 50:
            for i, (tx, ty) in enumerate(self.trail):
                a = (i + 1) / len(self.trail) if self.trail else 0
                sz = max(1, int(self.radius * a * 0.5))
                col = NEON_ORANGE if self.is_player else NEON_RED
                pygame.draw.circle(surface, tuple(int(c * a) for c in col), (int(tx - cam_x), int(ty)), sz)
            col = NEON_ORANGE if self.is_player else NEON_RED
            pygame.draw.circle(surface, col, (int(sx), int(self.y)), self.radius)
            pygame.draw.circle(surface, WHITE, (int(sx), int(self.y)), self.radius, 2)
            pygame.draw.circle(surface, WHITE, (int(sx), int(self.y)), 3)
