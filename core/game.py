"""Main Game controller coordinating state, simulation, input, and rendering."""

import math
import random
import sys
import time

import pygame

from audio.sound_manager import SoundManager
from config.settings import (
    CONTINUE_COST,
    CONTINUE_TIMER_SECONDS,
    DARK_GRID,
    FPS,
    GROUND_Y,
    HEIGHT,
    MAX_CONTINUES,
    NEON_RED,
    NEON_YELLOW,
    SPAWN_X,
    SPAWN_Y,
    STATE_BOOT_SCREEN,
    STATE_CONTINUE,
    STATE_COUNTDOWN,
    STATE_GAME_OVER,
    STATE_GUIDE,
    STATE_MENU,
    STATE_PAUSED,
    STATE_PLAYING,
    STATE_SHOP,
    WIDTH,
)
from core.save_manager import delete_save, load_save, save_progress
from engine.background import ParallaxBackground
from engine.camera import Camera
from engine.particles import ParticleSystem
from entities.chaser import ChaserEnemy
from entities.cyber_gun import CyberGun
from entities.heli_bomber import HeliBomber
from entities.player import Player
from ui.boot_screen import BootScreen
from ui.hud import draw_hud
from ui.menu import MenuSystem
from ui.screens import (
    draw_continue_screen,
    draw_countdown,
    draw_game_over,
    draw_guide,
    draw_shop,
    handle_continue_click,
    handle_guide_click,
    handle_guide_scroll,
    handle_shop_click,
    handle_shop_scroll,
)
from world.generator import InfiniteWorldGenerator


class Game:
    """Main game controller managing all states, entities, world, audio, and UI."""

    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock

        self.boot_screen = BootScreen()
        self.state = STATE_BOOT_SCREEN
        self.sound = SoundManager()
        self.camera = Camera()
        self.particles = ParticleSystem()
        self.background = ParallaxBackground()
        self.font = pygame.font.Font(None, 36)
        self.font_big = pygame.font.Font(None, 74)
        self.font_sm = pygame.font.Font(None, 24)
        self.menu = MenuSystem()
        self.pause_menu = MenuSystem()
        self._setup_menus()

        self.save_data = self._load_save()
        self.high_score = self.save_data.get('high_score', 0)
        self.total_coins = self.save_data.get('total_coins', 0)
        self.owned_abilities = self.save_data.get('abilities', {})
        self._shop_scroll = 0
        self._guide_scroll = 0
        self._menu_enter_time = time.time()
        self._first_menu_visit = True
        self.reset_game()
        self.damage_flash = 0
        self.level_up_flash = 0

    def _setup_menus(self):
        bw, bh = 300, 60
        sy = 210
        sp = 70
        self.menu.add_button('play', 'PLAY', pygame.Rect(WIDTH // 2 - bw // 2, sy, bw, bh), self.start_game)
        self.menu.add_button('shop', 'SHOP', pygame.Rect(WIDTH // 2 - bw // 2, sy + sp, bw, bh), self.open_shop)
        self.menu.add_button('guide', 'GAME GUIDE', pygame.Rect(WIDTH // 2 - bw // 2, sy + sp * 2, bw, bh), self.open_guide)
        self.menu.add_button('exit', 'EXIT', pygame.Rect(WIDTH // 2 - bw // 2, sy + sp * 3, bw, bh), self.exit_game)

        self.pause_menu.add_button('resume', 'RESUME', pygame.Rect(WIDTH // 2 - bw // 2, sy, bw, bh), self.resume_game)
        self.pause_menu.add_button('restart', 'RESTART', pygame.Rect(WIDTH // 2 - bw // 2, sy + sp, bw, bh), self.restart_game)
        self.pause_menu.add_button('menu', 'MAIN MENU', pygame.Rect(WIDTH // 2 - bw // 2, sy + sp * 2, bw, bh), self.to_menu)

    def reset_game(self):
        self.world = InfiniteWorldGenerator()
        self.player = None
        self.enemy = None
        self.cyber_gun = CyberGun()
        self.heli_bomber = HeliBomber()
        self.game_time = 0
        self.difficulty = 0
        self.score = 0
        self.world_ready = False
        self.continues_used = 0
        self.continue_timer = 0
        self.continue_start_time = 0
        self._countdown_start = 0.0
        self._countdown_duration = 3.0
        self._countdown_last_beep = -1
        self._barrier_start_time = random.uniform(10, 20)
        self._hazard_start_time = None
        self._hazard_unlock_pending = True
        self._both_have_fireball_time = None

    def _init_world(self):
        self.world = InfiniteWorldGenerator()
        for i in range(5):
            self.world.generate_chunk(i)
        self.player = Player(SPAWN_X, SPAWN_Y)
        if self.owned_abilities.get('shoot'):
            self.player.can_shoot = True
        if self.owned_abilities.get('dash'):
            self.player.can_dash = True
        if self.owned_abilities.get('double_jump'):
            self.player.can_double_jump = True
        extra_hp = self.owned_abilities.get('armor_level', 0) * 25
        self.player.max_health += extra_hp
        self.player.health = self.player.max_health
        self.player.skin_color = self.owned_abilities.get('skin', 'cyan')
        self.camera.x = 0
        self.enemy = ChaserEnemy(SPAWN_X - 120, GROUND_Y, 0, 0)
        self.particles.clear()
        self.world_ready = True

    def start_game(self):
        self.reset_game()
        self._init_world()
        self._countdown_start = time.time()
        self.state = STATE_COUNTDOWN
        self.sound.play_music('game')

    def open_shop(self):
        self._shop_scroll = 0
        self.state = STATE_SHOP

    def open_guide(self):
        self._guide_scroll = 0
        self.state = STATE_GUIDE

    def exit_game(self):
        self._save()
        pygame.quit()
        sys.exit(0)

    def resume_game(self):
        self.state = STATE_PLAYING

    def restart_game(self):
        self.reset_game()
        self._init_world()
        self._countdown_start = time.time()
        self.state = STATE_COUNTDOWN
        self.sound.play_music('game')

    def to_menu(self):
        self._save()
        self.state = STATE_MENU
        self._menu_enter_time = time.time() - 10
        self._first_menu_visit = False
        self.menu.reset_hover()
        self.screen.set_clip(None)
        self.sound.play_music('menu')

    def get_max_continues(self):
        return MAX_CONTINUES + self.owned_abilities.get('revival_potion', 0)

    def _delete_save(self):
        delete_save()

    def _load_save(self):
        return load_save()

    def _save(self):
        self.high_score = max(self.score, self.high_score)
        if self.player:
            self.total_coins += self.player.coins
            self.player.coins = 0
        save_progress(self.high_score, self.total_coins, self.owned_abilities)

    def update(self, dt):
        if self.state == STATE_BOOT_SCREEN:
            self.boot_screen.update(dt)
            if self.boot_screen.finished:
                self.state = STATE_MENU
                self._menu_enter_time = time.time()
                self.sound.play_music('menu')
            return

        if self.state == STATE_COUNTDOWN:
            if time.time() - self._countdown_start >= self._countdown_duration + 0.6:
                self.state = STATE_PLAYING
            return

        if self.state != STATE_PLAYING or not self.world_ready:
            return
        self.game_time += dt
        t = pygame.time.get_ticks() / 1000

        self.difficulty = self.player.distance / 3000.0

        if self.player.distance > 3000 and not self.player.can_shoot:
            self.player.can_shoot = True
            self.sound.play('level_up')
            self.level_up_flash = 60

        keys = pygame.key.get_pressed()

        allowed_obs_types = []
        if self.game_time >= self._barrier_start_time:
            allowed_obs_types.append('barrier')
        self.world.allowed_obstacle_types = allowed_obs_types

        self.world.update(self.camera.x, self.player.world_x)
        self.world.update_platforms(t)
        self.player.update(keys, self.world.platforms, self.difficulty, dt, self.particles, self.sound)

        if self.enemy and self.enemy.active:
            self.enemy.update(
                self.player, self.world.platforms, self.particles, int(self.difficulty), self.game_time, self.world.obstacles
            )
            self.enemy.check_hit(self.player.fireballs, self.particles, self.sound)
            self.enemy.check_contact(self.player, self.sound, self.particles, self.camera)

        if self.cyber_gun:
            self.cyber_gun.update(self.game_time, self.player, self.camera.get_x(), self.particles, self.sound, self.difficulty)

        if self.heli_bomber:
            self.heli_bomber.update(self.game_time, self.player, self.camera.get_x(), self.particles, self.sound, self.difficulty)

        # Coin collection
        base_collect = 50 if self.owned_abilities.get('magnet_upgrade') else 40
        for coin in self.world.coins:
            if not coin.collected:
                dx = coin.x - self.player.world_x
                dy = coin.y - (self.player.y - self.player.height // 2)
                collect_range = base_collect * 2 if self.player.magnet_timer > 0 else base_collect
                magnet_pull = 200 if self.owned_abilities.get('magnet_upgrade') else 150
                if self.player.magnet_timer > 0 and math.hypot(dx, dy) < magnet_pull:
                    coin.x += -dx * 0.1
                    coin.y += -dy * 0.1
                if math.hypot(dx, dy) < collect_range:
                    coin.collected = True
                    self.player.coins += 1
                    self.player.combo += 1
                    self.player.combo_timer = 120
                    self.sound.play('coin')
                    self.particles.emit(coin.x, coin.y, 6, NEON_YELLOW, speed=(2, 5), life=(10, 20), size=(2, 5))

        # Power-up collection
        for pu in self.world.powerups:
            if not pu.collected:
                dx = pu.x - self.player.world_x
                dy = pu.y - (self.player.y - self.player.height // 2)
                if math.hypot(dx, dy) < 40:
                    pu.collected = True
                    self.sound.play('powerup')
                    self.particles.emit(pu.x, pu.y, 12, pu.info['color'], speed=(3, 7), life=(15, 30), size=(3, 8))
                    if pu.ptype == 'shield':
                        self.player.shield_timer = pu.info['duration']
                    elif pu.ptype == 'speed':
                        self.player.speed_boost_timer = pu.info['duration']
                    elif pu.ptype == 'magnet':
                        self.player.magnet_timer = pu.info['duration']

        # Obstacle collision
        pr = self.player.get_rect()
        for obs in self.world.obstacles:
            if not obs.active:
                continue
            obs_r = obs.get_rect()
            if obs.otype == 'barrier':
                if pr.colliderect(obs_r):
                    overlap_left = pr.right - obs_r.left
                    overlap_right = obs_r.right - pr.left
                    overlap_top = pr.bottom - obs_r.top
                    overlap_bottom = obs_r.bottom - pr.top
                    min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

                    if min_overlap == overlap_top and self.player.vy >= 0:
                        self.player.y = obs_r.top
                        self.player.vy = 0
                        self.player.on_ground = True
                    elif min_overlap == overlap_bottom and self.player.vy < 0:
                        self.player.y = obs_r.bottom + self.player.height
                        self.player.vy = 0
                    elif min_overlap == overlap_left and self.player.vx > 0:
                        self.player.world_x = obs_r.left - self.player.width // 2
                        self.player.vx = 0
                    elif min_overlap == overlap_right and self.player.vx < 0:
                        self.player.world_x = obs_r.right + self.player.width // 2
                        self.player.vx = 0
                elif not self.player.on_ground and self.player.vy >= 0:
                    ground_probe = pygame.Rect(pr.x, pr.bottom, pr.width, 1)
                    if ground_probe.colliderect(obs_r):
                        self.player.y = obs_r.top
                        self.player.vy = 0
                        self.player.on_ground = True
            elif obs.otype == 'hazard':
                if pr.colliderect(obs_r) and self.player.invincible == 0:
                    if self.player.shield_timer <= 0:
                        self.player.health -= obs.info['damage']
                        self.sound.play('damage')
                        self.camera.add_shake(5)
                        self.damage_flash = 10
                        self.particles.emit(
                            obs.x,
                            obs.y - obs.height // 2,
                            8,
                            obs.info['color'],
                            speed=(2, 5),
                            life=(10, 20),
                            size=(2, 5),
                        )
                    self.player.invincible = 30

        self.camera.update(self.player.world_x, self.player.scroll_speed)
        self.particles.update()

        score_mult = 2 if self.owned_abilities.get('score_mult') else 1
        self.score = (int(self.player.distance / 10) + self.player.coins * 100) * score_mult

        if self.player.health <= 0:
            self.sound.play('death')
            avail = self.total_coins + self.player.coins
            if self.continues_used < self.get_max_continues() and avail >= CONTINUE_COST:
                self.state = STATE_CONTINUE
                self.continue_start_time = time.time()
                self.continue_timer = CONTINUE_TIMER_SECONDS
            else:
                self.state = STATE_GAME_OVER
                self._run_coins = self.player.coins
                self.score += self.player.coins * 500
                self._save()

        if self.damage_flash > 0:
            self.damage_flash -= 1
        if self.level_up_flash > 0:
            self.level_up_flash -= 1

    def draw(self):
        self.screen.set_clip(None)
        if self.state == STATE_BOOT_SCREEN:
            self.boot_screen.draw(self.screen)
        elif self.state == STATE_MENU:
            menu_elapsed = time.time() - self._menu_enter_time
            self.menu.draw(
                self.screen,
                "PHANTOM CHASE",
                self.high_score,
                self.total_coins,
                is_main_menu=True,
                menu_elapsed=menu_elapsed,
            )
        elif self.state == STATE_PAUSED:
            self._draw_game()
            ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            ov.fill((0, 0, 0, 150))
            self.screen.blit(ov, (0, 0))
            self.pause_menu.draw(self.screen, "PAUSED")
        elif self.state == STATE_GUIDE:
            draw_guide(self, self.screen)
        elif self.state == STATE_SHOP:
            draw_shop(self, self.screen)
        elif self.state == STATE_CONTINUE:
            draw_continue_screen(self, self.screen)
        elif self.state == STATE_GAME_OVER:
            draw_game_over(self, self.screen)
        elif self.state == STATE_COUNTDOWN:
            draw_countdown(self, self.screen)
        else:
            self._draw_game()
        pygame.display.flip()

    def _draw_game(self):
        if not self.world_ready:
            return
        t = pygame.time.get_ticks() / 1000
        cam_x = self.camera.get_x()
        self.background.draw(self.screen, cam_x, t, self.game_time)
        goff = (cam_x * 0.3) % 50
        for x in range(-50, WIDTH + 50, 50):
            pygame.draw.line(self.screen, DARK_GRID, (int(x - goff), 0), (int(x - goff), HEIGHT))
        for y in range(0, HEIGHT, 50):
            pygame.draw.line(self.screen, DARK_GRID, (0, y), (WIDTH, y))

        self.world.draw(self.screen, cam_x, t)
        if self.enemy:
            self.enemy.draw(self.screen, cam_x, t)
        if self.cyber_gun:
            self.cyber_gun.draw(self.screen, cam_x, t)
        if self.heli_bomber:
            self.heli_bomber.draw(self.screen, cam_x, t)
        self.player.draw(self.screen, cam_x, t)
        self.particles.draw(self.screen, cam_x)
        draw_hud(self, self.screen, t)

        if self.damage_flash > 0:
            fl = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fl.fill((255, 0, 0, int(self.damage_flash * 8)))
            self.screen.blit(fl, (0, 0))
        if self.level_up_flash > 0:
            fl = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fl.fill((0, 255, 255, int(self.level_up_flash * 3)))
            self.screen.blit(fl, (0, 0))

    def run(self):
        running = True
        last_time = time.time()
        print("PHANTOM CHASE: Infinite Runner Edition")
        while running:
            now = time.time()
            dt = min(now - last_time, 0.05)
            last_time = now
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN:
                    if self.state == STATE_BOOT_SCREEN:
                        if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                            self.state = STATE_MENU
                            self._menu_enter_time = time.time()
                            self.sound.play_music('menu')
                    elif event.key == pygame.K_ESCAPE:
                        if self.state == STATE_PLAYING:
                            self.state = STATE_PAUSED
                        elif self.state == STATE_PAUSED:
                            self.state = STATE_PLAYING
                        elif self.state == STATE_SHOP:
                            self.to_menu()
                        elif self.state == STATE_GUIDE:
                            self.to_menu()
                    if event.key == pygame.K_m:
                        self.sound.toggle()
                    if self.state == STATE_GAME_OVER and event.key == pygame.K_SPACE:
                        self.to_menu()

                if self.state == STATE_MENU:
                    menu_el = time.time() - self._menu_enter_time
                    self.menu.handle_event(event, self.sound, menu_elapsed=menu_el)
                elif self.state == STATE_PAUSED:
                    self.pause_menu.handle_event(event, self.sound)
                elif self.state == STATE_CONTINUE:
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        handle_continue_click(self, event.pos)
                elif self.state == STATE_GUIDE:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 1:
                            handle_guide_click(self, event.pos)
                        elif event.button in (4, 5):
                            handle_guide_scroll(self, event)
                elif self.state == STATE_SHOP:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if event.button == 1:
                            handle_shop_click(self, event.pos)
                        elif event.button in (4, 5):
                            handle_shop_scroll(self, event)

            self.update(dt)
            self.draw()
            self.clock.tick(FPS)

        self._save()
        pygame.quit()
