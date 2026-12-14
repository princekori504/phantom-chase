"""Multi-layer parallax cyberpunk skyline background with day/night cycle."""

import math
import random

import pygame

from config.settings import HEIGHT, WIDTH


class ParallaxBackground:
    """Renders sky gradient, twinkling stars, sun, and parallax city layers."""

    def __init__(self):
        self.stars = [
            (random.randint(0, WIDTH), random.randint(0, int(HEIGHT * 0.6)), random.uniform(0.5, 2.0), random.uniform(0, 6.28))
            for _ in range(100)
        ]
        self.layers = []
        self._build()

    def _build(self):
        cfgs = [
            (0.05, (18, 14, 35), (60, 40, 100), 220, 80, 200, 50, 120, 3, 10),
            (0.15, (24, 18, 45), (50, 70, 130), 160, 50, 150, 35, 90, 5, 18),
            (0.30, (32, 24, 52), (40, 90, 160), 110, 30, 110, 25, 70, 8, 25),
        ]
        for par, col, glow, base_y, minh, maxh, minw, maxw, ming, maxg in cfgs:
            lw = WIDTH * 3
            surf = pygame.Surface((lw, HEIGHT), pygame.SRCALPHA)
            x = 0
            while x < lw:
                w = random.randint(minw, maxw)
                h = random.randint(minh, maxh)
                by = HEIGHT - base_y
                pygame.draw.rect(surf, col, (x, by - h, w, h + base_y))
                pygame.draw.line(surf, (col[0] + 15, col[1] + 10, col[2] + 20), (x, by - h), (x + w, by - h), 2)
                for wy in range(by - h + 10, by, 16):
                    for wx in range(x + 4, x + w - 4, 12):
                        if random.random() > 0.4:
                            pygame.draw.rect(surf, (*glow, 50), (wx, wy, 5, 7))
                x += w + random.randint(ming, maxg)
            self.layers.append((surf, par, lw))

    def draw(self, surface, cam_x, t, game_time=0):
        # Day/night cycle: alternate every 45 seconds
        cycle_period = 45.0
        cycle_pos = (game_time % (cycle_period * 2)) / cycle_period  # 0..2
        if cycle_pos < 1.0:
            blend = min(1.0, cycle_pos * 2) if cycle_pos < 0.5 else 1.0
        else:
            cp = cycle_pos - 1.0
            blend = 1.0 - min(1.0, cp * 2) if cp < 0.5 else 0.0
        # blend: 0 = full night, 1 = full day
        blend = (math.sin((blend - 0.5) * math.pi) + 1) / 2

        # Sky gradient: blend between night and day
        for y in range(0, HEIGHT, 4):
            frac = y / HEIGHT
            nr, ng, nb = int(8 + frac * 8), int(5 + frac * 12), int(25 + frac * 30)
            dr, dg, db = int(60 + frac * 40), int(120 + frac * 60), int(200 - frac * 60)
            r = int(nr + (dr - nr) * blend)
            g = int(ng + (dg - ng) * blend)
            b = int(nb + (db - nb) * blend)
            surface.fill((r, g, b), (0, y, WIDTH, 4))

        # Stars: fade out during day
        star_alpha = 1.0 - blend
        if star_alpha > 0.05:
            for sx, sy, br, phase in self.stars:
                tw = 0.5 + 0.5 * abs(math.sin(t * 1.5 + phase))
                c = int(min(255, 150 * tw * br * star_alpha))
                if c > 5:
                    pygame.draw.circle(surface, (c, c, min(255, c + 50)), (sx, sy), max(1, int(br)))

        # Parallax building layers with day tint
        for surf, par, lw in self.layers:
            off = int(cam_x * par) % lw
            surface.blit(surf, (-off, 0))
            if lw - off < WIDTH:
                surface.blit(surf, (lw - off, 0))

        if blend > 0.1:
            tint = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            tint.fill((80, 100, 140, int(blend * 40)))
            surface.blit(tint, (0, 0))

        # Sun during day
        if blend > 0.3:
            sun_y = int(80 + (1 - blend) * 100)
            sun_r = int(20 + blend * 15)
            gs = pygame.Surface((sun_r * 4, sun_r * 4), pygame.SRCALPHA)
            pygame.draw.circle(gs, (255, 220, 100, int(40 * blend)), (sun_r * 2, sun_r * 2), sun_r * 2)
            pygame.draw.circle(gs, (255, 240, 150, int(80 * blend)), (sun_r * 2, sun_r * 2), sun_r)
            surface.blit(gs, (WIDTH - 150 - sun_r * 2, sun_y - sun_r * 2))
            pygame.draw.circle(surface, (255, 230, 120), (WIDTH - 150, sun_y), int(sun_r * 0.7))
