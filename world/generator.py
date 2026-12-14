"""Infinite procedural world generator with reachable platforms and uniform coins."""

import random

from config.settings import (
    BASE_SCROLL_SPEED,
    CHUNK_WIDTH,
    GRAVITY,
    GROUND_Y,
    PLAYER_JUMP_POWER,
    SPAWN_X,
    WIDTH,
)
from world.objects import Coin, Obstacle, Platform, PowerUp

# Physics-based jump height calculation
_MAX_JUMP_HEIGHT = int((PLAYER_JUMP_POWER ** 2) / (2 * GRAVITY))  # ~140 pixels
_SAFE_JUMP_HEIGHT = int(_MAX_JUMP_HEIGHT * 0.70)  # ~98 pixels — comfortable margin
_PLATFORM_CEILING = GROUND_Y - _SAFE_JUMP_HEIGHT * 2  # Absolute highest any platform can be

# Uniform coin spacing constants
_COIN_SPACING_X = 180  # Horizontal gap between coins (uniform)
_COIN_Y_ABOVE_SURFACE = 45  # Coins float this many pixels above their surface


class InfiniteWorldGenerator:
    """Generates and culls chunks of ground, platforms, coins, powerups, and obstacles."""

    def __init__(self):
        self.platforms = []
        self.coins = []
        self.powerups = []
        self.obstacles = []
        self.generated_chunks = set()
        self.prev_plat_y = GROUND_Y
        self.prev_plat_end_x = 0
        self.allowed_obstacle_types = []

    def get_difficulty(self, chunk_id):
        return min(chunk_id / 8.0, 8.0)

    def _jumpable_y(self, from_y):
        """Return a Y position reachable from from_y based on actual jump physics."""
        direction = random.choice(['up', 'down', 'same'])
        if direction == 'up':
            lift = random.randint(30, _SAFE_JUMP_HEIGHT)
            target = from_y - lift
        elif direction == 'down':
            drop = random.randint(30, _SAFE_JUMP_HEIGHT)
            target = min(GROUND_Y - 60, from_y + drop)
        else:
            target = from_y + random.randint(-10, 10)
        return max(_PLATFORM_CEILING, min(GROUND_Y - 60, target))

    def _jumpable_gap(self, diff):
        """Return a gap width the player can actually cross."""
        max_gap = int(abs(PLAYER_JUMP_POWER / GRAVITY) * BASE_SCROLL_SPEED * 2 * 0.7)
        return random.randint(30, min(max_gap, 60 + int(diff * 10)))

    def generate_chunk(self, chunk_id):
        if chunk_id in self.generated_chunks:
            return
        self.generated_chunks.add(chunk_id)
        cs = chunk_id * CHUNK_WIDTH
        diff = self.get_difficulty(chunk_id)

        # === GROUND — always present for first 3 chunks, then occasional gaps ===
        has_full_ground = chunk_id < 3 or random.random() > min(0.35, diff * 0.04)
        if has_full_ground:
            self.platforms.append(Platform(cs, GROUND_Y, CHUNK_WIDTH + 50, 150, chunk_id))
            num_ground_coins = max(1, CHUNK_WIDTH // (_COIN_SPACING_X * 2))
            start_x = cs + _COIN_SPACING_X // 2
            spacing = CHUNK_WIDTH // max(1, num_ground_coins)
            min_coin_x = SPAWN_X + 50 if chunk_id == 0 else 0
            for j in range(num_ground_coins):
                cx = start_x + j * spacing
                if cx < cs + CHUNK_WIDTH - 50 and cx >= min_coin_x:
                    self.coins.append(Coin(cx, GROUND_Y - _COIN_Y_ABOVE_SURFACE, chunk_id))
        else:
            gap_x = cs + random.randint(250, CHUNK_WIDTH - 350)
            gap_w = self._jumpable_gap(diff)
            self.platforms.append(Platform(cs, GROUND_Y, gap_x - cs, 150, chunk_id))
            self.platforms.append(
                Platform(gap_x + gap_w, GROUND_Y, cs + CHUNK_WIDTH - gap_x - gap_w + 50, 150, chunk_id)
            )
            gap_coins = 3
            gap_spacing = gap_w // (gap_coins + 1)
            for j in range(gap_coins):
                self.coins.append(Coin(gap_x + gap_spacing * (j + 1), GROUND_Y - 80 - j * 25, chunk_id))

        # === ELEVATED PLATFORMS — skip for spawn chunks (0-1) for clean runway ===
        if chunk_id < 2:
            num_plats = 0
        else:
            num_plats = random.randint(0, max(1, min(int(diff), 2)))
            if random.random() < 0.35:
                num_plats = 0
        px = cs + random.randint(150, 300)
        py = GROUND_Y

        for _ in range(num_plats):
            if px > cs + CHUNK_WIDTH - 200:
                break
            w = random.randint(120, max(140, 280 - int(diff * 10)))
            gap = self._jumpable_gap(diff)
            new_y = self._jumpable_y(py)
            new_y = max(_PLATFORM_CEILING, min(GROUND_Y - 60, new_y))
            new_y = max(new_y, py - _SAFE_JUMP_HEIGHT)

            moving = diff > 3 and random.random() < 0.12
            mr = random.randint(20, 40) if moving else 0
            self.platforms.append(Platform(px + gap, new_y, w, 25, chunk_id, moving, mr))

            coin_count = max(1, w // _COIN_SPACING_X)
            coin_spacing = w // (coin_count + 1)
            for j in range(coin_count):
                self.coins.append(
                    Coin(px + gap + coin_spacing * (j + 1), new_y - _COIN_Y_ABOVE_SURFACE, chunk_id)
                )

            py = new_y
            px += gap + w

        self.prev_plat_y = py

        # === GROUND OBSTACLES — generated AFTER elevated platforms ===
        if self.allowed_obstacle_types and chunk_id >= 2:
            self.generate_obstacles(chunk_id, self.allowed_obstacle_types, diff)

        # === POWER-UPS — skip for spawn chunks ===
        if chunk_id >= 2 and random.random() < 0.09 + diff * 0.01:
            ptype = random.choice(['shield', 'speed', 'magnet'])
            chunk_plats = [
                p for p in self.platforms if p.chunk_id == chunk_id and p.height < 30 and p.y >= _PLATFORM_CEILING
            ]
            if chunk_plats:
                target = random.choice(chunk_plats)
                self.powerups.append(PowerUp(target.x + target.width // 2, target.y - 50, ptype, chunk_id))
            else:
                self.powerups.append(PowerUp(cs + CHUNK_WIDTH // 2, GROUND_Y - 80, ptype, chunk_id))

    def update(self, cam_x, player_x):
        rightmost = int((player_x + WIDTH * 2) / CHUNK_WIDTH) + 1
        leftmost = int((cam_x - WIDTH) / CHUNK_WIDTH)
        for cid in range(max(0, leftmost), rightmost + 1):
            self.generate_chunk(cid)
        cull_x = cam_x - WIDTH
        self.platforms = [p for p in self.platforms if p.x + p.width > cull_x]
        self.coins = [c for c in self.coins if c.x > cull_x and not c.collected]
        self.powerups = [p for p in self.powerups if p.x > cull_x and not p.collected]
        self.obstacles = [o for o in self.obstacles if o.x + o.width > cull_x and o.active]
        self.generated_chunks = {c for c in self.generated_chunks if c * CHUNK_WIDTH + CHUNK_WIDTH > cull_x}

    def update_platforms(self, t):
        for p in self.platforms:
            p.update(t)

    def generate_obstacles(self, chunk_id, allowed_types, diff):
        """Generate obstacles for a chunk, only the allowed types."""
        if not allowed_types:
            return
        cs = chunk_id * CHUNK_WIDTH
        new_obstacles = []

        ground_plats = [p for p in self.platforms if p.chunk_id == chunk_id and p.height >= 100]
        elevated_plats_for_check = [p for p in self.platforms if p.chunk_id == chunk_id and p.height < 100]

        def _is_below_platform(x):
            buffer = 40
            for ep in elevated_plats_for_check:
                if (ep.x - buffer) <= x <= (ep.x + ep.width + buffer):
                    return True
            return False

        num_ground_obs = random.randint(1, min(3, 1 + int(diff * 0.3)))
        placed = 0
        max_attempts = num_ground_obs * 4
        attempts = 0
        while placed < num_ground_obs and attempts < max_attempts:
            attempts += 1
            ox = cs + random.randint(80, CHUNK_WIDTH - 80)
            too_close = any(abs(ob.x - ox) < 100 for ob in self.obstacles if ob.chunk_id == chunk_id)
            if too_close:
                continue
            has_ground = any(p.x <= ox <= p.x + p.width for p in ground_plats)
            if not has_ground:
                continue
            if _is_below_platform(ox):
                continue
            otype = random.choice(allowed_types)
            obs = Obstacle(ox, GROUND_Y, otype, chunk_id)
            self.obstacles.append(obs)
            new_obstacles.append(obs)
            placed += 1

        if placed == 0 and ground_plats:
            plat = ground_plats[0]
            safe_left = int(plat.x + 80)
            safe_right = int(plat.x + plat.width - 80)
            if safe_right > safe_left:
                ox = random.randint(safe_left, safe_right)
                if not _is_below_platform(ox):
                    otype = random.choice(allowed_types)
                    obs = Obstacle(ox, GROUND_Y, otype, chunk_id)
                    self.obstacles.append(obs)
                    new_obstacles.append(obs)

        elevated_plats = [
            p for p in self.platforms if p.chunk_id == chunk_id and p.height < 30 and p.width >= 100
        ]
        for plat in elevated_plats:
            if random.random() < 0.25:
                ox = plat.x + random.randint(30, max(31, plat.width - 30))
                too_close = any(abs(ob.x - ox) < 80 for ob in self.obstacles if ob.chunk_id == chunk_id)
                if too_close:
                    continue
                otype = random.choice(allowed_types)
                obs = Obstacle(ox, int(plat.y), otype, chunk_id)
                self.obstacles.append(obs)
                new_obstacles.append(obs)

        if new_obstacles:
            min_coin_obs_dist = 60
            self.coins = [
                c
                for c in self.coins
                if c.collected
                or not any(
                    abs(c.x - ob.x) < min_coin_obs_dist and abs(c.y - (ob.y - ob.height // 2)) < 80
                    for ob in new_obstacles
                )
            ]

    def draw(self, surface, cam_x, t):
        for p in self.platforms:
            p.draw(surface, cam_x, t)
        for o in self.obstacles:
            o.draw(surface, cam_x, t)
        for c in self.coins:
            c.draw(surface, cam_x, t)
        for p in self.powerups:
            p.draw(surface, cam_x, t)
