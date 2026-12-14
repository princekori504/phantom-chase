"""World objects: Platforms, Coins, PowerUps, and Obstacles."""

import math
import random

import pygame

from config.settings import (
    NEON_BLUE,
    NEON_CYAN,
    NEON_PINK,
    NEON_PURPLE,
    NEON_RED,
    NEON_YELLOW,
    PLATFORM_SIDE,
    PLATFORM_TOP,
    WHITE,
    WIDTH,
)


class Platform:
    """Solid world platform (static or vertically oscillating)."""

    def __init__(self, x, y, width, height, chunk_id=0, moving=False, move_range=0):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.chunk_id = chunk_id
        self.moving = moving
        self.move_range = move_range
        self.start_y = y
        self.time_offset = random.random() * 6.28

    def update(self, t):
        if self.moving:
            self.y = self.start_y + math.sin(t * 0.5 + self.time_offset) * self.move_range

    def get_rect(self):
        return pygame.Rect(self.x, int(self.y), self.width, self.height)

    def draw(self, surface, cam_x, t):
        sx = self.x - cam_x
        if -self.width < sx < WIDTH + 50:
            if self.moving:
                glow = int(abs(math.sin(t * 2 + self.time_offset)) * 30)
                col = (PLATFORM_SIDE[0] + glow, PLATFORM_SIDE[1], PLATFORM_SIDE[2] + glow)
            else:
                col = PLATFORM_SIDE
            pygame.draw.rect(surface, col, (sx, self.y, self.width, self.height))
            pygame.draw.rect(surface, PLATFORM_TOP, (sx, self.y, self.width, 8))
            pygame.draw.line(surface, NEON_CYAN, (sx, self.y), (sx + self.width, self.y), 2)
            for i in range(0, self.width, 80):
                pygame.draw.circle(surface, NEON_PURPLE, (int(sx + i + 40), int(self.y + 18)), 3)


class Coin:
    """Collectible coin floating above platforms or ground."""

    def __init__(self, x, y, chunk_id=0):
        self.x = x
        self.y = y
        self.chunk_id = chunk_id
        self.collected = False
        self.phase = random.random() * 6.28

    def draw(self, surface, cam_x, t):
        if self.collected:
            return
        sx = self.x - cam_x
        if -30 < sx < WIDTH + 30:
            fy = self.y + math.sin(t * 3 + self.phase) * 5
            gs = pygame.Surface((30, 30), pygame.SRCALPHA)
            gr = 12 + abs(math.sin(t * 4 + self.phase)) * 5
            pygame.draw.circle(gs, (*NEON_YELLOW, 80), (15, 15), int(gr))
            surface.blit(gs, (int(sx - 15), int(fy - 15)))
            pygame.draw.circle(surface, NEON_YELLOW, (int(sx), int(fy)), 8)
            pygame.draw.circle(surface, WHITE, (int(sx), int(fy)), 8, 2)
            pygame.draw.circle(surface, NEON_RED, (int(sx), int(fy)), 4)


class PowerUp:
    """Diamond-shaped pickup granting temporary shield, speed boost, or coin magnet."""

    TYPES = {
        'shield': {'color': NEON_BLUE, 'duration': 600},
        'speed': {'color': NEON_YELLOW, 'duration': 480},
        'magnet': {'color': NEON_PINK, 'duration': 720},
    }

    def __init__(self, x, y, ptype, chunk_id=0):
        self.x = x
        self.y = y
        self.ptype = ptype
        self.chunk_id = chunk_id
        self.collected = False
        self.phase = random.random() * 6.28
        self.info = self.TYPES[ptype]

    def draw(self, surface, cam_x, t):
        if self.collected:
            return
        sx = self.x - cam_x
        if -30 < sx < WIDTH + 30:
            fy = self.y + math.sin(t * 2 + self.phase) * 8
            col = self.info['color']
            gs = pygame.Surface((40, 40), pygame.SRCALPHA)
            pulse = abs(math.sin(t * 3 + self.phase)) * 6
            pygame.draw.circle(gs, (*col, 60), (20, 20), int(16 + pulse))
            surface.blit(gs, (int(sx - 20), int(fy - 20)))
            pts = [(sx, fy - 12), (sx + 10, fy), (sx, fy + 12), (sx - 10, fy)]
            pygame.draw.polygon(surface, col, [(int(p[0]), int(p[1])) for p in pts])
            pygame.draw.polygon(surface, WHITE, [(int(p[0]), int(p[1])) for p in pts], 2)


class Obstacle:
    """Two types: Barrier (blocks path, no damage) and Hazard (damage spikes)."""

    TYPES = {
        'barrier': {'width': 50, 'height': 50, 'color': NEON_CYAN, 'damage': 0},
        'hazard': {'width': 35, 'height': 45, 'color': NEON_RED, 'damage': 20},
    }

    def __init__(self, x, y, otype='barrier', chunk_id=0):
        self.x = x
        self.y = y
        self.otype = otype
        self.chunk_id = chunk_id
        self.info = self.TYPES[otype]
        self.width = self.info['width']
        self.height = self.info['height']
        self.active = True
        self.phase = random.random() * 6.28

    def get_rect(self):
        return pygame.Rect(self.x - self.width // 2, self.y - self.height, self.width, self.height)

    def draw(self, surface, cam_x, t):
        if not self.active:
            return
        sx = self.x - cam_x
        if -self.width < sx < WIDTH + self.width:
            if self.otype == 'barrier':
                r = pygame.Rect(sx - self.width // 2, self.y - self.height, self.width, self.height)
                pygame.draw.rect(surface, (20, 60, 80), r, border_radius=4)
                pygame.draw.rect(surface, NEON_CYAN, r, 3, border_radius=4)
                for i in range(0, self.width, 10):
                    pygame.draw.line(
                        surface,
                        (40, 120, 150),
                        (int(r.x + i), int(r.y)),
                        (int(r.x + i), int(r.y + self.height)),
                        1,
                    )
                for j in range(0, self.height, 10):
                    pygame.draw.line(
                        surface,
                        (40, 120, 150),
                        (int(r.x), int(r.y + j)),
                        (int(r.x + self.width), int(r.y + j)),
                        1,
                    )
                pygame.draw.line(
                    surface,
                    WHITE,
                    (int(r.x + 2), int(r.y + 2)),
                    (int(r.x + self.width - 2), int(r.y + 2)),
                    2,
                )
                font = pygame.font.Font(None, 18)
                txt = font.render("WALL", True, NEON_CYAN)
                surface.blit(txt, (int(sx - txt.get_width() // 2), int(self.y - self.height // 2 - 6)))
            elif self.otype == 'hazard':
                base_y = self.y
                tip_y = self.y - self.height
                col = NEON_RED
                sw = self.width // 3
                for i in range(3):
                    lx = int(sx - self.width // 2 + i * sw)
                    rx = int(lx + sw)
                    mx = int(lx + sw // 2)
                    pygame.draw.polygon(
                        surface,
                        col,
                        [(lx, int(base_y)), (mx, int(tip_y + i * 5)), (rx, int(base_y))],
                    )
                    pygame.draw.polygon(
                        surface,
                        (255, 120, 120),
                        [(lx, int(base_y)), (mx, int(tip_y + i * 5)), (rx, int(base_y))],
                        2,
                    )
                pulse = abs(math.sin(t * 5 + self.phase)) * 6
                glow_s = pygame.Surface((self.width + 20, self.height + 20), pygame.SRCALPHA)
                pygame.draw.rect(
                    glow_s,
                    (*NEON_RED, int(30 + pulse * 5)),
                    (0, 0, self.width + 20, self.height + 20),
                    border_radius=5,
                )
                surface.blit(glow_s, (int(sx - self.width // 2 - 10), int(tip_y - 10)))
                pygame.draw.circle(surface, NEON_YELLOW, (int(sx), int(tip_y - 8)), int(4 + pulse // 2))
