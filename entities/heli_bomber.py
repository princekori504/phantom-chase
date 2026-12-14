"""Helicopter bomber enemy and timed blast bombs."""

import math
import random

import pygame

from config.settings import NEON_CYAN, NEON_ORANGE, NEON_RED, NEON_YELLOW, WHITE, WIDTH


class HeliBomb:
    """A bomb dropped by the HeliBomber. Falls, lands, ticks, then explodes."""

    def __init__(self, world_x, start_y, target_y):
        self.world_x = world_x
        self.y = float(start_y)
        self.target_y = target_y
        self.fall_speed = 5.0
        self.falling = True
        self.fuse_timer = 0
        self.fuse_max = 55
        self.exploded = False
        self.active = True
        self.blast_radius = 55
        self.damage = 15
        self.explosion_timer = 0
        self.explosion_max = 30
        self.phase = random.random() * 6.28

    def update(self, player, particles, sound, cam_x):
        if not self.active:
            return
        if self.falling:
            self.y += self.fall_speed
            self.fall_speed += 0.3
            if self.y >= self.target_y:
                self.y = self.target_y
                self.falling = False
                self.fuse_timer = 0
                particles.emit(self.world_x, self.y, 6, (200, 100, 0), speed=(1, 3), life=(8, 15), size=(2, 4), angles=(200, 340))
        elif not self.exploded:
            self.fuse_timer += 1
            if self.fuse_timer >= self.fuse_max:
                self._explode(player, particles, sound, cam_x)
        else:
            self.explosion_timer += 1
            if self.explosion_timer >= self.explosion_max:
                self.active = False

    def _explode(self, player, particles, sound, cam_x):
        self.exploded = True
        self.explosion_timer = 0
        sound.play('damage')
        particles.emit(self.world_x, self.y, 25, NEON_ORANGE, speed=(3, 9), life=(15, 35), size=(3, 10), angles=(0, 360))
        particles.emit(self.world_x, self.y, 15, NEON_RED, speed=(2, 6), life=(10, 25), size=(2, 7), angles=(0, 360))
        particles.emit(self.world_x, self.y, 10, NEON_YELLOW, speed=(1, 4), life=(8, 18), size=(1, 4), angles=(0, 360))
        dx = player.world_x - self.world_x
        dy = (player.y - player.height // 2) - self.y
        dist = math.hypot(dx, dy)
        if dist < self.blast_radius and player.invincible == 0:
            if player.shield_timer <= 0:
                player.health -= self.damage
                player.invincible = 30

    def draw(self, surface, cam_x, t):
        if not self.active:
            return
        sx = self.world_x - cam_x
        if -50 < sx < WIDTH + 50:
            if not self.exploded:
                blink = abs(math.sin(t * 8 + self.phase)) if not self.falling else 0
                body_col = (80, 80, 80)
                if not self.falling:
                    fuse_frac = self.fuse_timer / self.fuse_max
                    blink_speed = 4 + fuse_frac * 20
                    blink = abs(math.sin(t * blink_speed + self.phase))
                    if blink > 0.5:
                        body_col = (200, 50, 0)

                bomb_w, bomb_h = 16, 20
                pygame.draw.ellipse(surface, body_col, (int(sx - bomb_w // 2), int(self.y - bomb_h), bomb_w, bomb_h))
                pygame.draw.ellipse(surface, NEON_ORANGE, (int(sx - bomb_w // 2), int(self.y - bomb_h), bomb_w, bomb_h), 2)
                pygame.draw.line(surface, NEON_YELLOW, (int(sx), int(self.y - bomb_h)), (int(sx + 4), int(self.y - bomb_h - 6)), 2)

                if not self.falling:
                    spark_sz = int(2 + blink * 3)
                    pygame.draw.circle(surface, NEON_YELLOW, (int(sx + 4), int(self.y - bomb_h - 6)), spark_sz)

                    fuse_frac = self.fuse_timer / self.fuse_max
                    indicator_alpha = int(20 + fuse_frac * 40)
                    r_surf = pygame.Surface((self.blast_radius * 2, self.blast_radius * 2), pygame.SRCALPHA)
                    pygame.draw.circle(r_surf, (*NEON_RED, indicator_alpha), (self.blast_radius, self.blast_radius), self.blast_radius)
                    pygame.draw.circle(
                        r_surf, (*NEON_RED, indicator_alpha + 20), (self.blast_radius, self.blast_radius), self.blast_radius, 2
                    )
                    surface.blit(r_surf, (int(sx - self.blast_radius), int(self.y - bomb_h // 2 - self.blast_radius)))
            else:
                exp_frac = self.explosion_timer / self.explosion_max
                ring_r = int(self.blast_radius * exp_frac)
                ring_alpha = int(200 * (1 - exp_frac))
                if ring_r > 0 and ring_alpha > 0:
                    exp_s = pygame.Surface((ring_r * 2, ring_r * 2), pygame.SRCALPHA)
                    pygame.draw.circle(exp_s, (*NEON_ORANGE, ring_alpha), (ring_r, ring_r), ring_r)
                    pygame.draw.circle(exp_s, (*NEON_YELLOW, min(255, ring_alpha + 30)), (ring_r, ring_r), max(1, ring_r // 2))
                    surface.blit(exp_s, (int(sx - ring_r), int(self.y - ring_r)))
                core_r = int(20 * (1 - exp_frac))
                if core_r > 0:
                    pygame.draw.circle(surface, WHITE, (int(sx), int(self.y)), core_r)


class HeliBomber:
    """Helicopter that appears above the player and drops bombs periodically.

    - Appears 30 seconds after CyberGun activates (60s).
    - Tracks player X position at the top of the screen.
    - Drops bombs every 20s, decreasing to 10s with difficulty.
    """

    def __init__(self):
        self.active = False
        self.world_x = 0.0
        self.y = 55.0
        self.appear_time = 60.0
        self.bombs = []
        self.drop_timer = 0.0
        self.base_drop_interval = 20.0
        self.appear_anim = 0.0
        self.rotor_angle = 0.0
        self.body_bob = 0.0
        self._difficulty = 0

    def update(self, game_time, player, cam_x, particles, sound, difficulty=0):
        self._difficulty = difficulty

        if not self.active:
            if game_time >= self.appear_time:
                self.active = True
                self.world_x = player.world_x
                self.drop_timer = game_time
                self.appear_anim = 0.0
            else:
                for bomb in self.bombs[:]:
                    bomb.update(player, particles, sound, cam_x)
                    if not bomb.active:
                        self.bombs.remove(bomb)
                return

        if self.appear_anim < 1.0:
            self.appear_anim = min(1.0, self.appear_anim + 0.015)

        target_x = player.world_x + player.vx * 45 + 250
        self.world_x += (target_x - self.world_x) * 0.08
        self.rotor_angle += 15
        self.body_bob += 0.08

        drop_interval = max(10.0, self.base_drop_interval - difficulty * 1.25)
        time_since_drop = game_time - self.drop_timer
        if time_since_drop >= drop_interval:
            self._drop_bomb(player, cam_x, sound, particles)
            self.drop_timer = game_time

        for bomb in self.bombs[:]:
            bomb.update(player, particles, sound, cam_x)
            if not bomb.active:
                self.bombs.remove(bomb)

    def _drop_bomb(self, player, cam_x, sound, particles):
        """Drop a bomb aimed ahead of the player's path."""
        fall_distance = player.y - self.y
        fall_time = max(1, math.sqrt(2 * max(1, fall_distance) / 5.3))
        predict_x = player.world_x + player.vx * fall_time * 8
        target_y = player.y
        bomb = HeliBomb(predict_x, self.y, target_y)
        self.bombs.append(bomb)
        sound.play('shoot')
        particles.emit(self.world_x, self.y + 15, 6, NEON_ORANGE, speed=(1, 3), life=(8, 15), size=(2, 4), angles=(60, 120))

    def draw(self, surface, cam_x, t):
        for bomb in self.bombs:
            bomb.draw(surface, cam_x, t)

        if not self.active:
            return

        sx = self.world_x - cam_x
        draw_y = -80 + int((80 + self.y) * self.appear_anim)
        bob = math.sin(self.body_bob) * 4
        gy = int(draw_y + bob)

        if -150 < sx < WIDTH + 150:
            ix = int(sx)
            tail_len = 65
            pygame.draw.line(surface, (50, 50, 60), (ix + 22, gy), (ix + 22 + tail_len, gy - 7), 5)

            tail_x = ix + 22 + tail_len
            tail_y = gy - 7
            tr_len = 14
            tr_angle = self.rotor_angle * 2.5
            tx1 = tail_x + int(math.cos(math.radians(tr_angle)) * tr_len)
            ty1 = tail_y + int(math.sin(math.radians(tr_angle)) * tr_len)
            tx2 = tail_x - int(math.cos(math.radians(tr_angle)) * tr_len)
            ty2 = tail_y - int(math.sin(math.radians(tr_angle)) * tr_len)
            pygame.draw.line(surface, NEON_CYAN, (tx1, ty1), (tx2, ty2), 3)
            pygame.draw.polygon(surface, (60, 60, 70), [(tail_x, tail_y - 16), (tail_x + 12, tail_y), (tail_x, tail_y)])

            body_w, body_h = 60, 32
            body_rect = pygame.Rect(ix - body_w // 2, gy - body_h // 2, body_w, body_h)
            pygame.draw.rect(surface, (40, 40, 55), body_rect, border_radius=12)
            pygame.draw.rect(surface, NEON_CYAN, body_rect, 2, border_radius=12)

            window_w = 20
            pygame.draw.rect(surface, (0, 180, 220), (ix - body_w // 2 + 4, gy - 8, window_w, 14), border_radius=4)
            pygame.draw.rect(surface, (0, 255, 255, 120), (ix - body_w // 2 + 4, gy - 8, window_w, 6), border_radius=3)

            for i in range(4):
                stripe_x = ix - 4 + i * 10
                stripe_alpha = int(100 + math.sin(t * 3 + i) * 40)
                pygame.draw.line(
                    surface,
                    (0, min(255, stripe_alpha + 80), min(255, stripe_alpha + 120)),
                    (stripe_x, gy - body_h // 2 + 5),
                    (stripe_x, gy + body_h // 2 - 5),
                    1,
                )

            skid_y = gy + body_h // 2 + 3
            pygame.draw.line(surface, (80, 80, 90), (ix - 24, gy + body_h // 2), (ix - 24, skid_y + 5), 2)
            pygame.draw.line(surface, (80, 80, 90), (ix + 18, gy + body_h // 2), (ix + 18, skid_y + 5), 2)
            pygame.draw.line(surface, (100, 100, 110), (ix - 30, skid_y + 5), (ix - 12, skid_y + 5), 3)
            pygame.draw.line(surface, (100, 100, 110), (ix + 12, skid_y + 5), (ix + 26, skid_y + 5), 3)

            rotor_y = gy - body_h // 2 - 5
            pygame.draw.line(surface, (70, 70, 80), (ix, gy - body_h // 2), (ix, rotor_y), 4)
            blade_len = 55
            for offset in [0, 180]:
                angle = math.radians(self.rotor_angle + offset)
                bx1 = ix + int(math.cos(angle) * blade_len)
                by1 = rotor_y + int(math.sin(angle) * 4)
                bx2 = ix - int(math.cos(angle) * blade_len)
                by2 = rotor_y - int(math.sin(angle) * 4)
                pygame.draw.line(surface, (150, 150, 160), (bx1, by1), (bx2, by2), 4)
                pygame.draw.circle(surface, NEON_CYAN, (bx1, by1), 3)
                pygame.draw.circle(surface, NEON_CYAN, (bx2, by2), 3)
            pygame.draw.circle(surface, (100, 100, 110), (ix, rotor_y), 5)
            pygame.draw.circle(surface, NEON_CYAN, (ix, rotor_y), 5, 2)

            blur_s = pygame.Surface((blade_len * 2 + 10, blade_len * 2 + 10), pygame.SRCALPHA)
            pygame.draw.circle(blur_s, (100, 200, 255, 18), (blade_len + 5, blade_len + 5), blade_len)
            surface.blit(blur_s, (ix - blade_len - 5, rotor_y - blade_len - 5))

            if int(t * 6) % 2 == 0:
                pygame.draw.circle(surface, NEON_RED, (ix, gy + body_h // 2 - 3), 4)
            else:
                pygame.draw.circle(surface, (80, 0, 0), (ix, gy + body_h // 2 - 3), 4)

            font = pygame.font.Font(None, 18)
            label = font.render("BOMBER", True, NEON_ORANGE)
            surface.blit(label, (ix - label.get_width() // 2, gy + body_h // 2 + 12))
