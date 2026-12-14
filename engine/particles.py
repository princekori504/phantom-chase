"""Particle effects and emitter system."""

from dataclasses import dataclass
import math
import random
from typing import List

import pygame

from config.settings import WIDTH


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    color: tuple
    size: float
    gravity: float = 0.3
    shrink: bool = True


class ParticleSystem:
    """Manages burst and trail particles."""

    def __init__(self):
        self.particles: List[Particle] = []

    def emit(self, x, y, count, color, speed=(1, 5), life=(15, 30), size=(2, 6), gravity=0.3, angles=(0, 360)):
        for _ in range(count):
            a = math.radians(random.uniform(*angles))
            s = random.uniform(*speed)
            lf = random.uniform(*life)
            self.particles.append(
                Particle(
                    x,
                    y,
                    math.cos(a) * s,
                    math.sin(a) * s,
                    lf,
                    lf,
                    color,
                    random.uniform(*size),
                    gravity,
                )
            )

    def emit_trail(self, x, y, color, count=1, sz=3):
        for _ in range(count):
            self.particles.append(
                Particle(
                    x + random.uniform(-3, 3),
                    y + random.uniform(-3, 3),
                    random.uniform(-0.5, 0.5),
                    random.uniform(-1, 0),
                    15,
                    15,
                    color,
                    sz,
                    0,
                )
            )

    def update(self):
        alive = []
        for p in self.particles:
            p.x += p.vx
            p.y += p.vy
            p.vy += p.gravity
            p.life -= 1
            if p.life > 0:
                alive.append(p)
        self.particles = alive

    def draw(self, surface, cam_x):
        for p in self.particles:
            a = max(0, p.life / p.max_life)
            sz = max(1, int(p.size * a)) if p.shrink else max(1, int(p.size))
            col = tuple(max(0, min(255, int(c * a))) for c in p.color)
            sx = p.x - cam_x
            if -10 < sx < WIDTH + 10:
                pygame.draw.circle(surface, col, (int(sx), int(p.y)), sz)

    def clear(self):
        self.particles.clear()
