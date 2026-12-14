"""Persistent chaser enemy powered by Q-learning and cyclic special abilities."""

import math
import random

import pygame

from ai.q_learning import QLearningAgent
from config.settings import (
    GRAVITY,
    GROUND_Y,
    HEIGHT,
    NEON_BLUE,
    NEON_CYAN,
    NEON_ORANGE,
    NEON_PINK,
    NEON_PURPLE,
    NEON_RED,
    NEON_YELLOW,
    WHITE,
    WIDTH,
)
from entities.projectiles import Fireball


class ChaserEnemy:
    """Single persistent chaser with special abilities and adaptive Q-learning."""

    ABILITY_CYCLE = ['stealth', 'rage', 'shield_break', 'phase_shift']

    def __init__(self, x, y, difficulty=0, eid=0):
        self.world_x = float(x)
        self.y = float(y)
        self.vx = 0.0
        self.vy = 0.0
        self.width = 40
        self.height = 45
        self.difficulty = difficulty
        self.eid = eid
        self.base_speed = 2.8
        self.speed = self.base_speed
        self.jump_power = -14
        self.on_ground = False
        self.stunned = 0
        self.active = True
        self.recovering = False
        self.can_shoot = False
        self.fireball_cooldown = 0
        self.fireballs = []
        self.attack_cooldown = 0

        self.current_ability = None
        self.ability_timer = 0
        self.ability_cooldown = 0
        self.stealth_alpha = 255
        self.rage_active = False
        self.phase_shift_active = False
        self.ability_announce = ""
        self.announce_timer = 0

        self.ability_cycle_index = 0
        self.ability_cycle_timer = 0
        self.ability_cycle_interval = 480

        self.q_agent = QLearningAgent()
        self._q_action = 'chase'
        self._hit_obstacle = False
        self._made_contact = False

    def get_dist(self, player):
        dx = player.world_x - self.world_x
        dy = player.y - self.y
        return math.hypot(dx, dy), dx, dy

    def _activate_ability(self, difficulty, allow_activation=True, force=False, tick=True):
        """Cycle-based (or Q-triggered) ability activation."""
        self.ability_cycle_interval = max(240, 480 - int(difficulty * 30))
        if tick:
            self.ability_cycle_timer += 1

        if not allow_activation:
            return
        if self.ability_cooldown > 0 or self.stunned > 0 or self.current_ability is not None:
            return
        if not force and self.ability_cycle_timer < self.ability_cycle_interval:
            return

        self.ability_cycle_timer = 0

        available = {'stealth', 'rage'}
        if difficulty > 3:
            available.add('shield_break')
        if difficulty > 5:
            available.add('phase_shift')

        chosen = None
        for _ in range(len(self.ABILITY_CYCLE)):
            idx = self.ability_cycle_index % len(self.ABILITY_CYCLE)
            self.ability_cycle_index += 1
            candidate = self.ABILITY_CYCLE[idx]
            if candidate in available:
                chosen = candidate
                break

        if chosen is None:
            return

        self.current_ability = chosen
        if chosen == 'stealth':
            self.ability_timer = 300
            self.ability_announce = "STEALTH MODE!"
        elif chosen == 'rage':
            self.ability_timer = 240
            self.rage_active = True
            self.ability_announce = "RAGE BURST!"
        elif chosen == 'shield_break':
            self.ability_timer = 60
            self.ability_announce = "SHIELD BREAK!"
        elif chosen == 'phase_shift':
            self.ability_timer = 180
            self.phase_shift_active = True
            self.ability_announce = "PHASE SHIFT!"
        self.ability_cooldown = 300
        self.announce_timer = 90

    def _update_ability(self, player, particles):
        if self.ability_timer > 0:
            self.ability_timer -= 1
            if self.current_ability == 'stealth':
                self.stealth_alpha = max(25, int(255 * (1 - 0.85)))
                particles.emit_trail(self.world_x, self.y - self.height // 2, (100, 0, 150), 1, 2)
                d, dx, _ = self.get_dist(player)
                if d < 500 and self.fireball_cooldown <= 0 and random.random() < 0.008:
                    direction = 1 if dx > 0 else -1
                    enemy_speed_mult = 1.0 + self.difficulty * 0.08
                    self.fireballs.append(
                        Fireball(self.world_x, self.y - self.height // 2, direction, False, enemy_speed_mult)
                    )
                    self.fireball_cooldown = 180
            elif self.current_ability == 'rage':
                self.speed = self.base_speed * 2.5
                particles.emit_trail(self.world_x, self.y - self.height // 2, NEON_RED, 2, 4)
            elif self.current_ability == 'shield_break':
                player.shield_timer = 0
            elif self.current_ability == 'phase_shift':
                particles.emit_trail(self.world_x, self.y - self.height // 2, (0, 150, 255), 1, 3)

            if self.ability_timer <= 0:
                self.current_ability = None
                self.stealth_alpha = 255
                self.rage_active = False
                self.phase_shift_active = False
                self.speed = self.base_speed
        if self.ability_cooldown > 0:
            self.ability_cooldown -= 1
        if self.announce_timer > 0:
            self.announce_timer -= 1

    def update(self, player, platforms, particles, difficulty, game_time=0, obstacles=None):
        self.difficulty = difficulty

        grace = max(0.0, 1.0 - game_time / 15.0)
        speed_mult = 1.0 - grace * 0.45

        self.base_speed = (2.8 + difficulty * 0.2) * speed_mult
        if not self.rage_active:
            self.speed = self.base_speed
        self.can_shoot = difficulty >= 4

        self._activate_ability(difficulty, allow_activation=grace < 0.3)
        self._update_ability(player, particles)

        if self.stunned > 0:
            self.stunned -= 1
            self.vx *= 0.3
            if self.stunned == 0:
                d, dx, dy = self.get_dist(player)
                if dx > 300:
                    self.recovering = True
        else:
            d, dx, dy = self.get_dist(player)

            look_dir = 60 if dx > 0 else -60
            ql_check_x = self.world_x + look_dir
            ql_has_ground = False
            for p in platforms:
                pr = p.get_rect()
                if pr.left < ql_check_x < pr.right and abs(pr.top - self.y) < 30:
                    ql_has_ground = True
                    break

            q_idx = self.q_agent.step(
                dx,
                dy,
                ql_has_ground,
                player.scroll_speed,
                self.on_ground,
                self._hit_obstacle,
                self._made_contact,
            )
            self._q_action = self.q_agent.ACTIONS[q_idx]
            self._hit_obstacle = False
            self._made_contact = False

            if self.recovering:
                if dx > 250:
                    self.vx = self.base_speed * 4.0
                    if self.on_ground and dy < -40:
                        self.vy = self.jump_power
                        self.on_ground = False
                else:
                    self.recovering = False
            else:
                if dx > 20:
                    self.vx = self.speed
                elif dx < -20:
                    self.vx = -self.speed
                else:
                    self.vx = 0

                if self._q_action == 'sprint':
                    self.vx *= 1.8
                elif self._q_action == 'slow_down':
                    self.vx *= 0.5
                elif self._q_action == 'jump' and self.on_ground:
                    self.vy = self.jump_power
                    self.on_ground = False
                elif self._q_action == 'use_ability':
                    self._activate_ability(difficulty, allow_activation=grace < 0.3, force=True, tick=False)

                if self.on_ground and dy < -40:
                    self.vy = self.jump_power
                    self.on_ground = False

                if self.on_ground:
                    gap_check_x = self.world_x + (50 if self.vx > 0 else -50)
                    has_ground = False
                    for p in platforms:
                        pr = p.get_rect()
                        if pr.left < gap_check_x < pr.right and abs(pr.top - self.y) < 20:
                            has_ground = True
                            break
                    if not has_ground and abs(self.vx) > 1:
                        self.vy = self.jump_power * 0.85
                        self.on_ground = False

                catchup_threshold = int(200 + grace * 200)
                if dx > catchup_threshold:
                    self.vx = self.speed * (1.5 + (1.0 - grace) * 0.5)
                if dx > catchup_threshold + 150:
                    self.vx = self.speed * (2.0 + (1.0 - grace) * 1.0)
                if dx > catchup_threshold + 400:
                    self.vx = self.speed * (3.5 + (1.0 - grace) * 1.5)

            enemy_speed_mult = 1.0 + self.difficulty * 0.08
            if self.can_shoot and self.fireball_cooldown <= 0 and d < 400:
                if random.random() < 0.006:
                    direction = 1 if dx > 0 else -1
                    self.fireballs.append(
                        Fireball(self.world_x, self.y - self.height // 2, direction, False, enemy_speed_mult)
                    )
                    self.fireball_cooldown = 200
            if self.fireball_cooldown > 0:
                self.fireball_cooldown -= 1

        # Physics — sub-step collision
        self.vy += GRAVITY
        total_dx = self.vx
        total_dy = self.vy
        MAX_STEP = 5.0
        steps = max(1, int(max(abs(total_dx), abs(total_dy)) / MAX_STEP) + 1)
        step_dx = total_dx / steps
        step_dy = total_dy / steps

        self.on_ground = False

        for _ in range(steps):
            self.world_x += step_dx
            self.y += step_dy

            er = pygame.Rect(int(self.world_x) - self.width // 2, int(self.y) - self.height, self.width, self.height)

            for p in platforms:
                pr = p.get_rect()
                if self.phase_shift_active and p.height < 100:
                    continue
                if er.colliderect(pr):
                    overlap_left = er.right - pr.left
                    overlap_right = pr.right - er.left
                    overlap_top = er.bottom - pr.top
                    overlap_bottom = pr.bottom - er.top
                    min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

                    if min_overlap == overlap_top and self.vy >= 0:
                        self.y = pr.top
                        self.vy = 0
                        self.on_ground = True
                        step_dy = 0
                    elif min_overlap == overlap_bottom and self.vy < 0:
                        self.y = pr.bottom + self.height
                        self.vy = 0
                        step_dy = 0
                    elif min_overlap == overlap_left and self.vx > 0:
                        self.world_x = pr.left - self.width // 2
                        self.vx = 0
                        step_dx = 0
                    elif min_overlap == overlap_right and self.vx < 0:
                        self.world_x = pr.right + self.width // 2
                        self.vx = 0
                        step_dx = 0

                    er = pygame.Rect(
                        int(self.world_x) - self.width // 2, int(self.y) - self.height, self.width, self.height
                    )

            if obstacles and not self.phase_shift_active:
                for obs in obstacles:
                    if not obs.active or obs.otype != 'barrier':
                        continue
                    obs_r = obs.get_rect()
                    if er.colliderect(obs_r):
                        self._hit_obstacle = True
                        overlap_left = er.right - obs_r.left
                        overlap_right = obs_r.right - er.left
                        overlap_top = er.bottom - obs_r.top
                        overlap_bottom = obs_r.bottom - er.top
                        min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

                        if min_overlap == overlap_top and self.vy >= 0:
                            self.y = obs_r.top
                            self.vy = 0
                            self.on_ground = True
                            step_dy = 0
                        elif min_overlap == overlap_bottom and self.vy < 0:
                            self.y = obs_r.bottom + self.height
                            self.vy = 0
                            step_dy = 0
                        elif min_overlap == overlap_left and self.vx > 0:
                            self.world_x = obs_r.left - self.width // 2
                            step_dx = 0
                            if self.on_ground:
                                self.vy = self.jump_power * 0.8
                                self.on_ground = False
                        elif min_overlap == overlap_right and self.vx < 0:
                            self.world_x = obs_r.right + self.width // 2
                            step_dx = 0

                        er = pygame.Rect(
                            int(self.world_x) - self.width // 2, int(self.y) - self.height, self.width, self.height
                        )

        if self.y > GROUND_Y:
            self.y = GROUND_Y
            self.vy = 0
            self.on_ground = True
        if self.y > HEIGHT + 200:
            self.y = GROUND_Y - 50
            self.vy = 0

        for fb in self.fireballs[:]:
            fb.update()
            pdx = fb.x - player.world_x
            pdy = fb.y - (player.y - player.height // 2)
            if fb.active and math.hypot(pdx, pdy) < 25 and player.invincible == 0:
                if player.shield_timer <= 0:
                    player.health -= 12
                    player.invincible = 30
                fb.active = False
            if not fb.active:
                self.fireballs.remove(fb)
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1

    def check_contact(self, player, sound, particles, camera):
        if self.stunned > 0 or self.attack_cooldown > 0:
            return
        d, _, _ = self.get_dist(player)
        if d < 40 and player.invincible == 0:
            self._made_contact = True
            if player.shield_timer <= 0:
                player.health -= 20
                sound.play('damage')
                camera.add_shake(8)
                particles.emit(player.world_x, player.y - player.height // 2, 8, NEON_RED, speed=(2, 5), life=(10, 20), size=(2, 5))
            player.invincible = 45
            self.attack_cooldown = 60

    def check_hit(self, player_fbs, particles, sound):
        if self.stunned > 0:
            return False
        for fb in player_fbs[:]:
            if not fb.active:
                continue
            dx = fb.x - self.world_x
            dy = fb.y - (self.y - self.height // 2)
            if math.hypot(dx, dy) < 35:
                self.stunned = 90
                fb.active = False
                self.vx = -8 if self.vx > 0 else 8
                sound.play('enemy_hit')
                particles.emit(self.world_x, self.y - self.height // 2, 15, NEON_CYAN, speed=(3, 8), life=(15, 35), size=(3, 8))
                self.current_ability = None
                self.stealth_alpha = 255
                self.rage_active = False
                self.phase_shift_active = False
                self.speed = self.base_speed
                return True
        return False

    def draw(self, surface, cam_x, t):
        if not self.active:
            return
        sx = self.world_x - cam_x
        if -100 < sx < WIDTH + 100:
            if self.stunned > 0 and self.stunned % 6 < 3:
                return

            alpha = self.stealth_alpha
            if self.current_ability == 'stealth' and alpha < 50:
                br = pygame.Rect(sx - self.width // 2, self.y - self.height, self.width, self.height)
                gs = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
                pygame.draw.rect(gs, (180, 0, 255, 20), (0, 0, self.width, self.height), border_radius=8)
                pygame.draw.rect(gs, (180, 0, 255, 40), (0, 0, self.width, self.height), 2, border_radius=8)
                surface.blit(gs, (br.x, br.y))
                return

            if self.rage_active:
                pulse = abs(math.sin(t * 12))
                b_intensity = min(255, 80 + int(pulse * 175))
                col = (10, 10, b_intensity)
            elif self.phase_shift_active:
                pulse = abs(math.sin(t * 6))
                p_intensity = min(255, 120 + int(pulse * 135))
                col = (p_intensity, 20, min(255, 180 + int(pulse * 75)))
            elif self.current_ability == 'stealth':
                col = (50, 20, 70)
            elif self.current_ability == 'shield_break':
                pulse = abs(math.sin(t * 8))
                col = (min(255, int(200 * pulse)), min(255, int(80 * pulse)), 0)
            elif self.stunned > 0:
                col = (80, 80, 80)
            else:
                intensity = min(255, 100 + int(self.difficulty) * 20)
                col = (intensity, 40, 40)

            br = pygame.Rect(sx - self.width // 2, self.y - self.height, self.width, self.height)
            pygame.draw.rect(surface, col, br, border_radius=8)

            if self.rage_active:
                edge_col = (50, 50, 255)
            elif self.phase_shift_active:
                edge_col = NEON_PURPLE
            elif self.current_ability == 'stealth':
                edge_col = (100, 50, 150)
            elif self.current_ability == 'shield_break':
                edge_col = NEON_ORANGE
            else:
                edge_col = NEON_RED
            pygame.draw.rect(surface, edge_col, br, 2, border_radius=8)

            pulse = abs(math.sin(t * 3)) * 5
            if self.rage_active:
                eye_col = (100, 200, 255)
            elif self.phase_shift_active:
                eye_col = (220, 100, 255)
            elif self.current_ability == 'stealth':
                eye_col = (180, 0, 255)
            else:
                eye_col = NEON_PINK
            pygame.draw.circle(surface, eye_col, (int(sx - 8), int(self.y - self.height // 2 - 5)), int(5 + pulse // 2))
            pygame.draw.circle(surface, eye_col, (int(sx + 8), int(self.y - self.height // 2 - 5)), int(5 + pulse // 2))

            if self.stunned > 0:
                for i in range(3):
                    star_x = sx + math.sin(t * 8 + i * 2.1) * 20
                    star_y = self.y - self.height - 15 + math.cos(t * 8 + i * 2.1) * 5
                    pygame.draw.circle(surface, NEON_YELLOW, (int(star_x), int(star_y)), 3)

            if self.current_ability and self.ability_timer > 0:
                indicator_col = {
                    'stealth': NEON_PURPLE,
                    'rage': NEON_RED,
                    'teleport': NEON_PURPLE,
                    'shield_break': NEON_ORANGE,
                    'phase_shift': NEON_BLUE,
                }.get(self.current_ability, WHITE)
                pygame.draw.circle(surface, indicator_col, (int(sx), int(self.y - self.height - 12)), 6)
                pygame.draw.circle(surface, WHITE, (int(sx), int(self.y - self.height - 12)), 6, 2)

            if self.can_shoot:
                pygame.draw.circle(surface, NEON_ORANGE, (int(sx), int(self.y - self.height - 22)), 4)

            if self.announce_timer > 0:
                frac = self.announce_timer / 90.0
                alpha = min(255, int(frac * 400))
                ab_info = {
                    'STEALTH MODE!': (NEON_PURPLE, 'PHANTOM IS INVISIBLE!'),
                    'RAGE BURST!': (NEON_RED, 'PHANTOM SPEED x2.5!'),
                    'BLINK!': (NEON_PURPLE, 'PHANTOM TELEPORTED CLOSER!'),
                    'SHIELD BREAK!': (NEON_ORANGE, 'YOUR SHIELD IS NULLIFIED!'),
                    'PHASE SHIFT!': (NEON_BLUE, 'PHANTOM PASSES THROUGH WALLS!'),
                }
                ab_col, ab_desc = ab_info.get(self.ability_announce, (NEON_RED, ''))

                banner_h = 70
                banner_y = 75
                banner_s = pygame.Surface((WIDTH, banner_h), pygame.SRCALPHA)
                pygame.draw.rect(banner_s, (0, 0, 0, min(255, int(180 * frac))), (0, 0, WIDTH, banner_h))
                line_alpha = min(255, int(255 * frac))
                pygame.draw.line(banner_s, (*ab_col, line_alpha), (0, 0), (WIDTH, 0), 3)
                pygame.draw.line(banner_s, (*ab_col, line_alpha), (0, banner_h - 1), (WIDTH, banner_h - 1), 3)

                t_now = pygame.time.get_ticks() / 1000
                pulse = abs(math.sin(t_now * 6)) * 0.5 + 0.5
                glow_strip = pygame.Surface((WIDTH, banner_h), pygame.SRCALPHA)
                glow_strip.fill((*ab_col, int(15 * pulse * frac)))
                banner_s.blit(glow_strip, (0, 0))
                surface.blit(banner_s, (0, banner_y))

                title_font = pygame.font.Font(None, 52)
                title_txt = title_font.render(f"⚠ {self.ability_announce} ⚠", True, ab_col)
                title_txt.set_alpha(alpha)
                surface.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, banner_y + 8))

                if ab_desc:
                    desc_font = pygame.font.Font(None, 28)
                    desc_txt = desc_font.render(ab_desc, True, WHITE)
                    desc_txt.set_alpha(min(255, int(alpha * 0.85)))
                    surface.blit(desc_txt, (WIDTH // 2 - desc_txt.get_width() // 2, banner_y + 44))

            for fb in self.fireballs:
                fb.draw(surface, cam_x)
