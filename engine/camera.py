"""Forward-scrolling camera with screen shake."""

import random

from config.settings import SPAWN_X


class Camera:
    """Tracks horizontal world scroll and decaying camera shake."""

    def __init__(self):
        self.x = 0.0
        self.shake = 0.0

    def update(self, player_x, scroll_speed):
        old_x = self.x
        target = player_x - SPAWN_X
        self.x += (target - self.x) * 0.12
        self.x = max(old_x, self.x)  # never go back
        self.shake *= 0.85
        if self.shake < 0.5:
            self.shake = 0

    def add_shake(self, amt):
        self.shake = max(self.shake, amt)

    def get_x(self):
        return self.x + random.uniform(-self.shake, self.shake)

    def get_y_off(self):
        return random.uniform(-self.shake, self.shake) if self.shake > 0 else 0
