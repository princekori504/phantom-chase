"""Right-edge enemy turret that activates at 30s and punishes passive no-damage streaks."""

import math

import pygame

from config.settings import HEIGHT, WHITE, WIDTH


class CyberGun:
    """A high-tech turret on the right edge of the screen.

    - Appears after 30 seconds of game time.
    - Moves along Y axis, constantly matching the player's height.
    - Fire threshold scales: 20s at diff 0, down to 10s at diff 8+.
    """

    GUN_SCREEN_X = WIDTH - 40

    def __init__(self):
        self.active = False
        self.y = HEIGHT // 2
        self.target_y = HEIGHT // 2
        self.width = 50
        self.height = 60
        self.projectiles = []
        self.appear_time = 30.0
        self.base_threshold = 20.0
        self.no_damage_threshold = 20.0
        self.last_damage_time = 0.0
        self.last_player_health = 100
        self.charge_timer = 0
        self.charge_max = 45
        self.appear_anim = 0.0
        self.body_pulse = 0.0
        self._difficulty = 0

    def update(self, game_time, player, cam_x, particles, sound, difficulty=0):
        self._difficulty = difficulty
        self.no_damage_threshold = max(10.0, self.base_threshold - difficulty * 1.25)

        if not self.active:
            if game_time >= self.appear_time:
                self.active = True
                self.last_damage_time = game_time
                self.last_player_health = player.health
                self.appear_anim = 0.0
            else:
                return

        if self.appear_anim < 1.0:
            self.appear_anim = min(1.0, self.appear_anim + 0.02)

        self.target_y = player.y - player.height // 2
        self.y += (self.target_y - self.y) * 0.08
        self.y = max(60, min(HEIGHT - 80, self.y))

        if player.health < self.last_player_health:
            self.last_damage_time = game_time
            self.charge_timer = 0
        self.last_player_health = player.health

        self.body_pulse += 0.05

        time_since_damage = game_time - self.last_damage_time
        if time_since_damage >= self.no_damage_threshold:
            if self.charge_timer < self.charge_max:
                self.charge_timer += 1
            else:
                self._fire(player, cam_x, sound, particles)
                self.last_damage_time = game_time
                self.charge_timer = 0
        else:
            self.charge_timer = 0

        player_sx = player.world_x - cam_x

        for proj in self.projectiles[:]:
            proj['x'] -= proj['speed']
            proj['life'] -= 1
            proj['trail'].append((proj['x'], proj['y']))
            if len(proj['trail']) > 12:
                proj['trail'].pop(0)
            dx = proj['x'] - player_sx
            dy = proj['y'] - (player.y - player.height // 2)
            if abs(dx) < 25 and abs(dy) < 30 and player.invincible == 0:
                if player.shield_timer <= 0:
                    player.health -= 12
                    player.invincible = 30
                    sound.play('damage')
                    particles.emit(
                        player.world_x,
                        player.y - player.height // 2,
                        10,
                        (255, 0, 80),
                        speed=(2, 6),
                        life=(10, 25),
                        size=(2, 6),
                    )
                self.projectiles.remove(proj)
                continue
            if proj['life'] <= 0 or proj['x'] < -100:
                self.projectiles.remove(proj)

    def _fire(self, player, cam_x, sound, particles):
        """Fire a projectile from the barrel tip."""
        gun_x = WIDTH + 50 - int((WIDTH + 50 - self.GUN_SCREEN_X) * self.appear_anim)
        barrel_tip_x = gun_x - 35
        speed_mult = 1.0 + self._difficulty * 0.08
        proj = {
            'x': barrel_tip_x,
            'y': self.y,
            'speed': 9 * speed_mult,
            'life': 200,
            'trail': [],
        }
        self.projectiles.append(proj)
        sound.play('shoot')
        particles.emit(barrel_tip_x + cam_x, self.y, 10, (255, 0, 100), speed=(3, 7), life=(8, 18), size=(2, 6), angles=(150, 210))

    def draw(self, surface, cam_x, t):
        if not self.active:
            return

        gun_screen_x = WIDTH + 50 - int((WIDTH + 50 - self.GUN_SCREEN_X) * self.appear_anim)
        gy = int(self.y)

        glow_r = 45 + int(math.sin(self.body_pulse) * 8)
        glow_s = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(glow_s, (180, 0, 80, 25), (glow_r, glow_r), glow_r)
        surface.blit(glow_s, (gun_screen_x - glow_r + 15, gy - glow_r))

        body_w, body_h = 50, 55
        body_rect = pygame.Rect(gun_screen_x - 5, gy - body_h // 2, body_w, body_h)
        pygame.draw.rect(surface, (25, 15, 35), body_rect, border_radius=6)
        pygame.draw.rect(surface, (200, 0, 100), body_rect, 2, border_radius=6)
        for offset in range(8, body_h - 8, 8):
            line_alpha = int(80 + math.sin(t * 3 + offset * 0.2) * 40)
            pygame.draw.line(
                surface,
                (200, 0, min(255, 100 + line_alpha)),
                (body_rect.x + 6, body_rect.y + offset),
                (body_rect.x + body_w - 6, body_rect.y + offset),
                1,
            )

        barrel_len = 30
        barrel_h = 10
        barrel_rect = pygame.Rect(gun_screen_x - barrel_len, gy - barrel_h // 2, barrel_len, barrel_h)
        pygame.draw.rect(surface, (40, 20, 50), barrel_rect, border_radius=3)
        pygame.draw.rect(surface, (220, 0, 120), barrel_rect, 2, border_radius=3)

        if self.charge_timer > 0:
            charge_frac = self.charge_timer / self.charge_max
            glow_size = int(6 + charge_frac * 12)
            glow_alpha = int(60 + charge_frac * 180)
            tip_s = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            pygame.draw.circle(tip_s, (255, 50, 150, min(255, glow_alpha)), (glow_size, glow_size), glow_size)
            pygame.draw.circle(
                tip_s, (255, 200, 220, min(255, int(glow_alpha * 0.6))), (glow_size, glow_size), max(1, glow_size // 2)
            )
            surface.blit(tip_s, (gun_screen_x - barrel_len - glow_size, gy - glow_size))
        else:
            idle_pulse = int(abs(math.sin(t * 2)) * 40)
            pygame.draw.circle(surface, (180 + idle_pulse, 0, 80 + idle_pulse), (gun_screen_x - barrel_len, gy), 4)

        eye_r = 6 + int(math.sin(t * 4) * 2)
        eye_x = gun_screen_x + 18
        pygame.draw.circle(surface, (255, 0, 80), (eye_x, gy), eye_r)
        pygame.draw.circle(surface, (255, 180, 200), (eye_x, gy), max(1, eye_r // 2))
        pygame.draw.circle(surface, WHITE, (eye_x, gy), eye_r, 1)

        fin_col = (150, 0, 80)
        pygame.draw.polygon(
            surface,
            fin_col,
            [(gun_screen_x + 5, gy - body_h // 2), (gun_screen_x + 25, gy - body_h // 2 - 12), (gun_screen_x + 40, gy - body_h // 2)],
        )
        pygame.draw.polygon(
            surface,
            fin_col,
            [(gun_screen_x + 5, gy + body_h // 2), (gun_screen_x + 25, gy + body_h // 2 + 12), (gun_screen_x + 40, gy + body_h // 2)],
        )

        font = pygame.font.Font(None, 16)
        label = font.render("CYBER", True, (200, 0, 100))
        surface.blit(label, (gun_screen_x + 8, gy + body_h // 2 + 15))

        for proj in self.projectiles:
            px, py_proj = int(proj['x']), int(proj['y'])
            if -30 < px < WIDTH + 30:
                for i, (tx, ty) in enumerate(proj['trail']):
                    a = (i + 1) / max(1, len(proj['trail']))
                    sz = max(1, int(6 * a))
                    col = (int(255 * a), 0, int(120 * a))
                    pygame.draw.circle(surface, col, (int(tx), int(ty)), sz)
                pygame.draw.circle(surface, (255, 30, 120), (px, py_proj), 8)
                pygame.draw.circle(surface, (255, 200, 220), (px, py_proj), 4)
                pygame.draw.circle(surface, WHITE, (px, py_proj), 8, 2)
                gs = pygame.Surface((36, 36), pygame.SRCALPHA)
                pygame.draw.circle(gs, (255, 0, 100, 70), (18, 18), 16)
                surface.blit(gs, (px - 18, py_proj - 18))
