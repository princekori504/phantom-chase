"""Forward-only endless runner player character."""

import math
import random

import pygame

from config.settings import (
    BASE_SCROLL_SPEED,
    COYOTE_FRAMES,
    DASH_COOLDOWN,
    DASH_DURATION,
    FIREBALL_COOLDOWN_MAX,
    GRAVITY,
    HEIGHT,
    JUMP_BUFFER_FRAMES,
    NEON_CYAN,
    NEON_GREEN,
    NEON_PINK,
    NEON_YELLOW,
    PLAYER_JUMP_POWER,
    SPAWN_X,
    SPAWN_Y,
    WHITE,
    WIDTH,
)
from entities.projectiles import Fireball


class Player:
    """Runner droid controlled by the player with dash, double-jump, and fireball abilities."""

    def __init__(self, x=SPAWN_X, y=SPAWN_Y):
        self.world_x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.width = 30
        self.height = 50
        self.scroll_speed = BASE_SCROLL_SPEED
        self.on_ground = False
        self.health = 200
        self.max_health = 200
        self.coins = 0
        self.facing_right = True
        self.invincible = 0
        self.can_shoot = False
        self.can_dash = False
        self.can_double_jump = False
        self.fireball_cooldown = 0
        self.fireballs = []
        self.dash_cooldown = 0
        self.dash_timer = 0
        self.jumps_left = 1
        self.coyote_timer = 0
        self.jump_buffer = 0
        self._prev_jump_pressed = False
        self.prev_on_ground = False
        self.anim_time = 0.0
        self.land_squash = 0
        self.state = "run"
        self.shield_timer = 0
        self.speed_boost_timer = 0
        self.magnet_timer = 0
        self.combo = 0
        self.combo_timer = 0
        self.distance = 0.0
        self.skin_color = 'cyan'

    def get_rect(self):
        return pygame.Rect(int(self.world_x) - self.width // 2, int(self.y) - self.height, self.width, self.height)

    def update(self, keys, platforms, difficulty, dt, particles, sound):
        self.anim_time += dt
        speed_mult = 1.0 + difficulty * 0.08
        if self.speed_boost_timer > 0:
            speed_mult *= 1.5
            self.speed_boost_timer -= 1
        self.scroll_speed = BASE_SCROLL_SPEED * speed_mult

        if self.combo_timer > 0:
            self.combo_timer -= 1
        else:
            self.combo = 0

        # Auto-forward + optional sprint
        self.vx = self.scroll_speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.vx = self.scroll_speed * 1.5

        # Dash
        if self.can_dash and (keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]):
            if self.dash_cooldown <= 0 and self.dash_timer <= 0:
                self.dash_timer = DASH_DURATION
                self.dash_cooldown = DASH_COOLDOWN
                self.vx = self.scroll_speed * 3.5
                self.invincible = max(self.invincible, DASH_DURATION)
                sound.play('dash')
        if self.dash_timer > 0:
            self.dash_timer -= 1
            self.state = "dash"
            particles.emit_trail(self.world_x, self.y - self.height // 2, NEON_CYAN, 2)
        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1

        # Coyote time
        if self.on_ground:
            self.coyote_timer = COYOTE_FRAMES
            self.jumps_left = 2 if self.can_double_jump else 1
        elif self.coyote_timer > 0:
            self.coyote_timer -= 1

        # Jump buffer (fill only on a new press so holding Space doesn't consume double jump)
        jump_pressed = keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP]
        just_pressed = jump_pressed and not self._prev_jump_pressed
        self._prev_jump_pressed = bool(jump_pressed)
        if just_pressed:
            self.jump_buffer = JUMP_BUFFER_FRAMES
        elif self.jump_buffer > 0:
            self.jump_buffer -= 1

        # Jump logic
        if self.jump_buffer > 0:
            if self.coyote_timer > 0 and self.jumps_left > 0:
                self.vy = PLAYER_JUMP_POWER
                self.on_ground = False
                self.coyote_timer = 0
                self.jump_buffer = 0
                self.jumps_left -= 1
                sound.play('jump')
                particles.emit(self.world_x, self.y, 6, NEON_CYAN, speed=(1, 3), life=(10, 20), size=(2, 4), angles=(200, 340))
            elif self.can_double_jump and self.jumps_left > 0 and not self.on_ground:
                self.vy = PLAYER_JUMP_POWER * 0.85
                self.jumps_left -= 1
                self.jump_buffer = 0
                sound.play('double_jump')
                particles.emit(self.world_x, self.y, 8, NEON_GREEN, speed=(2, 4), life=(10, 18), size=(2, 5), angles=(0, 360))

        if not jump_pressed and self.vy < -5:
            self.vy *= 0.7

        # Fireball — shoots BACKWARD to hit chasing enemy
        if self.can_shoot and keys[pygame.K_f] and self.fireball_cooldown == 0:
            self.fireballs.append(Fireball(self.world_x - 20, self.y - self.height // 2, -1, True, speed_mult))
            self.fireball_cooldown = FIREBALL_COOLDOWN_MAX
            sound.play('shoot')
        if self.fireball_cooldown > 0:
            self.fireball_cooldown -= 1
        for fb in self.fireballs[:]:
            fb.update()
            if not fb.active:
                self.fireballs.remove(fb)

        # Physics — sub-step collision to prevent tunneling at high speed
        self.vy += GRAVITY
        MAX_STEP = 4.0
        total_dx = self.vx
        total_dy = self.vy
        steps = max(1, int(max(abs(total_dx), abs(total_dy)) / MAX_STEP) + 1)
        step_dx = total_dx / steps
        step_dy = total_dy / steps

        was_on_ground = self.on_ground
        self.on_ground = False

        for _ in range(steps):
            self.world_x += step_dx
            self.y += step_dy

            pr = self.get_rect()
            for plat in platforms:
                plr = plat.get_rect()
                if pr.colliderect(plr):
                    overlap_left = pr.right - plr.left
                    overlap_right = plr.right - pr.left
                    overlap_top = pr.bottom - plr.top
                    overlap_bottom = plr.bottom - pr.top
                    min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

                    if min_overlap == overlap_top and self.vy >= 0:
                        self.y = plr.top
                        self.vy = 0
                        self.on_ground = True
                        step_dy = 0
                    elif min_overlap == overlap_bottom and self.vy < 0:
                        self.y = plr.bottom + self.height
                        self.vy = 0
                        step_dy = 0
                    elif min_overlap == overlap_left and self.vx > 0:
                        self.world_x = plr.left - self.width // 2
                        self.vx = 0
                        step_dx = 0
                    elif min_overlap == overlap_right and self.vx < 0:
                        self.world_x = plr.right + self.width // 2
                        self.vx = 0
                        step_dx = 0

                    pr = self.get_rect()

        # Check 1 px below feet so standing still does not flicker on_ground
        if not self.on_ground and self.vy >= 0:
            pr = self.get_rect()
            ground_probe = pygame.Rect(pr.x, pr.bottom, pr.width, 1)
            for plat in platforms:
                plr = plat.get_rect()
                if ground_probe.colliderect(plr):
                    self.y = plr.top
                    self.vy = 0
                    self.on_ground = True
                    break

        self.distance = self.world_x - SPAWN_X

        if self.on_ground and not was_on_ground and not self.prev_on_ground:
            self.land_squash = 8
            sound.play('land')
            particles.emit(self.world_x, self.y, 4, (150, 150, 180), speed=(1, 3), life=(8, 15), size=(1, 3), angles=(200, 340))
        self.prev_on_ground = was_on_ground
        if self.land_squash > 0:
            self.land_squash -= 1

        if self.y > HEIGHT + 300:
            self.health = 0
        if self.invincible > 0:
            self.invincible -= 1
        if self.shield_timer > 0:
            self.shield_timer -= 1
        if self.magnet_timer > 0:
            self.magnet_timer -= 1

        if self.dash_timer > 0:
            self.state = "dash"
        elif not self.on_ground:
            self.state = "jump" if self.vy < 0 else "fall"
        else:
            self.state = "run"

    def draw(self, surface, cam_x, game_time):
        sx = self.world_x - cam_x
        if -100 < sx < WIDTH + 100:
            if self.invincible > 0 and self.invincible % 4 < 2:
                return
            dw, dh = self.width, self.height
            if self.state == "jump" and self.vy < -5:
                dw = int(self.width * 0.85)
                dh = int(self.height * 1.12)
            elif self.land_squash > 0:
                s = self.land_squash / 8
                dw = int(self.width * (1 + 0.2 * s))
                dh = int(self.height * (1 - 0.15 * s))

            bx = sx - dw // 2
            by = self.y - dh
            color = {
                'cyan': NEON_CYAN,
                'pink': NEON_PINK,
                'green': NEON_GREEN,
                'gold': (255, 200, 50),
                'crimson': (200, 30, 30),
                'ice': (130, 200, 255),
                'shadow': (140, 50, 200),
            }.get(self.skin_color, NEON_CYAN)
            accent = NEON_PINK
            body_fill = (18, 18, 30)
            if self.shield_timer > 0:
                color = (100, 200, 255)
                accent = (180, 230, 255)
            if self.speed_boost_timer > 0:
                color = NEON_YELLOW
                accent = (255, 180, 0)
            if self.invincible > 0:
                color = WHITE
                accent = NEON_CYAN
            color_dim = (max(0, color[0] // 3), max(0, color[1] // 3), max(0, color[2] // 3))

            cx = int(sx)
            btm = int(self.y)
            gt = game_time
            pulse = abs(math.sin(gt * 3))

            # Ground shadow
            if self.on_ground:
                shadow_s = pygame.Surface((dw + 12, 6), pygame.SRCALPHA)
                pygame.draw.ellipse(shadow_s, (0, 0, 0, 50), (0, 0, dw + 12, 6))
                surface.blit(shadow_s, (cx - (dw + 12) // 2, btm - 2))

            # Dash afterimages
            if self.state == "dash":
                for i in range(1, 5):
                    ax = cx - i * 14
                    aa = max(0, 80 - i * 20)
                    af = pygame.Surface((dw + 4, dh + 4), pygame.SRCALPHA)
                    pygame.draw.rect(af, (*color[:3], aa), (2, 2, dw, dh), border_radius=8)
                    surface.blit(af, (ax - dw // 2 - 2, int(by - 2)))

            # Jet exhaust (when falling)
            if not self.on_ground and self.vy > 0:
                for side in [-1, 1]:
                    jx = cx + side * (dw // 4)
                    jy = btm + 1
                    flicker = random.uniform(0.5, 1.0)
                    jet_h = int(4 + flicker * 6 + abs(self.vy) * 0.3)
                    jet_s = pygame.Surface((8, jet_h + 4), pygame.SRCALPHA)
                    for jj in range(jet_h):
                        ja = max(0, int(180 * (1 - jj / jet_h) * flicker))
                        jr = int(3 * (1 - jj / jet_h))
                        if jr > 0:
                            pygame.draw.circle(jet_s, (*accent[:3], ja), (4, jj + 2), jr)
                    surface.blit(jet_s, (jx - 4, jy))

            # Main body
            body_rect = pygame.Rect(int(bx), int(by), dw, dh)
            pygame.draw.rect(surface, body_fill, body_rect, border_radius=8)
            pygame.draw.rect(surface, color, body_rect, 2, border_radius=8)

            # Inner horizontal accent lines
            for ln_i in range(3):
                ln_y = int(by + dh * 0.3 + ln_i * (dh * 0.18))
                pygame.draw.line(surface, (*color_dim,), (int(bx + 5), int(ln_y)), (int(bx + dw - 5), int(ln_y)), 1)

            # Eyes
            eye_y = int(by + dh * 0.22)
            eye_spacing = 7
            eye_r = int(4 + pulse * 1.5)
            for eye_side in [-1, 1]:
                ex = cx + eye_side * eye_spacing
                ey = eye_y
                trail_len = 3 + int(abs(self.vx) * 0.3)
                for ti in range(trail_len, 0, -1):
                    ta = max(0, int(50 * (1 - ti / trail_len)))
                    tr_s = pygame.Surface((2, eye_r * 2), pygame.SRCALPHA)
                    tr_s.fill((*color[:3], ta))
                    surface.blit(tr_s, (ex - eye_r - ti, ey - eye_r))

                eg_s = pygame.Surface((eye_r * 3, eye_r * 3), pygame.SRCALPHA)
                eg_a = int(40 + pulse * 40)
                pygame.draw.circle(eg_s, (*color[:3], eg_a), (eye_r * 3 // 2, eye_r * 3 // 2), eye_r + 2)
                surface.blit(eg_s, (ex - eye_r * 3 // 2, ey - eye_r * 3 // 2))

                pygame.draw.circle(surface, color, (ex, ey), eye_r)
                pygame.draw.circle(surface, WHITE, (ex, ey), max(1, eye_r // 2))

            # Shield bubble
            if self.shield_timer > 0:
                rad = int(max(dw, dh) * 0.8)
                ss = pygame.Surface((rad * 2 + 10, rad * 2 + 10), pygame.SRCALPHA)
                sc = rad + 5
                p = abs(math.sin(gt * 3))
                pygame.draw.circle(ss, (100, 200, 255, int(20 + p * 15)), (sc, sc), rad)
                pygame.draw.circle(ss, (180, 240, 255, int(40 + p * 25)), (sc, sc), rad, 2)
                for a_i in range(6):
                    a1 = math.radians(a_i * 60 + gt * 40)
                    a2 = math.radians((a_i + 1) * 60 + gt * 40)
                    x1 = int(sc + math.cos(a1) * rad * 0.85)
                    y1 = int(sc + math.sin(a1) * rad * 0.85)
                    x2 = int(sc + math.cos(a2) * rad * 0.85)
                    y2 = int(sc + math.sin(a2) * rad * 0.85)
                    pygame.draw.line(ss, (150, 220, 255, int(40 + p * 30)), (x1, y1), (x2, y2), 1)
                surface.blit(ss, (int(sx - rad - 5), int(by + dh // 2 - rad - 5)))

            # Speed boost lines
            if self.speed_boost_timer > 0:
                for _ in range(4):
                    lx = cx - random.randint(15, 40)
                    ly = int(by + random.randint(5, dh - 5))
                    ll = random.randint(8, 22)
                    la = random.randint(100, 200)
                    line_s = pygame.Surface((ll, 2), pygame.SRCALPHA)
                    line_s.fill((*NEON_YELLOW[:3], la))
                    surface.blit(line_s, (lx - ll, ly))

            for fb in self.fireballs:
                fb.draw(surface, cam_x)
