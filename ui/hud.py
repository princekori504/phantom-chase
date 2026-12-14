"""In-game HUD and animated coin icon rendering."""

import math

import pygame

from config.settings import (
    HEIGHT,
    NEON_BLUE,
    NEON_CYAN,
    NEON_GREEN,
    NEON_ORANGE,
    NEON_PINK,
    NEON_RED,
    NEON_YELLOW,
    WHITE,
    WIDTH,
)


def draw_coin_icon(screen, x, y, size=10):
    """Draw a small animated coin icon."""
    t = pygame.time.get_ticks() / 1000
    glow = abs(math.sin(t * 3)) * 3
    gs = pygame.Surface((size * 3, size * 3), pygame.SRCALPHA)
    pygame.draw.circle(gs, (*NEON_YELLOW, 60), (size * 3 // 2, size * 3 // 2), int(size + glow))
    screen.blit(gs, (x - size * 3 // 2 + size, y - size * 3 // 2 + size))
    pygame.draw.circle(screen, NEON_YELLOW, (x + size, y + size), size)
    pygame.draw.circle(screen, WHITE, (x + size, y + size), size, 2)
    pygame.draw.circle(screen, NEON_RED, (x + size, y + size), size // 2)


def draw_hud(game, screen, t):
    """Render player health, coins, score, distance, active power-ups, and threat warnings."""
    pygame.draw.rect(screen, (40, 10, 10), (20, 20, 200, 22), border_radius=4)
    hp = max(0, game.player.health / game.player.max_health)
    hcol = NEON_GREEN if hp > 0.5 else NEON_YELLOW if hp > 0.25 else NEON_RED
    pygame.draw.rect(screen, hcol, (20, 20, int(200 * hp), 22), border_radius=4)
    pygame.draw.rect(screen, WHITE, (20, 20, 200, 22), 2, border_radius=4)
    screen.blit(game.font_sm.render(f"HP {int(game.player.health)}/{game.player.max_health}", True, WHITE), (75, 23))

    draw_coin_icon(screen, 20, 50, 10)
    screen.blit(game.font.render(f"Coins: {game.player.coins}", True, NEON_YELLOW), (46, 52))
    screen.blit(game.font.render(f"Score: {game.score}", True, WHITE), (20, 82))

    dist_m = int(game.player.distance / 50)
    screen.blit(game.font.render(f"Distance: {dist_m}m", True, NEON_CYAN), (20, 114))
    spd = game.player.scroll_speed
    screen.blit(game.font_sm.render(f"Speed: {spd:.1f}", True, (150, 150, 150)), (20, 146))

    if game.player.combo > 1:
        screen.blit(game.font.render(f"{game.player.combo}x COMBO!", True, NEON_ORANGE), (20, 170))

    pu_x = WIDTH - 200
    if game.player.shield_timer > 0:
        screen.blit(game.font_sm.render(f"Shield {game.player.shield_timer // 60}s", True, NEON_BLUE), (pu_x, 20))
    if game.player.speed_boost_timer > 0:
        screen.blit(game.font_sm.render(f"Speed {game.player.speed_boost_timer // 60}s", True, NEON_YELLOW), (pu_x, 40))
    if game.player.magnet_timer > 0:
        screen.blit(game.font_sm.render(f"Magnet {game.player.magnet_timer // 60}s", True, NEON_PINK), (pu_x, 60))

    if game.cyber_gun and game.cyber_gun.active:
        time_since_dmg = game.game_time - game.cyber_gun.last_damage_time
        threshold = game.cyber_gun.no_damage_threshold
        warn_start = max(5, threshold - 5)
        if time_since_dmg > warn_start:
            warn_text = f"CYBER GUN: {max(0, threshold - time_since_dmg):.0f}s"
            warn_col = NEON_RED if time_since_dmg > threshold - 2 else NEON_ORANGE
            screen.blit(game.font_sm.render(warn_text, True, warn_col), (pu_x - 30, 100))
        if game.cyber_gun.charge_timer > 0:
            charge_pct = int(game.cyber_gun.charge_timer / game.cyber_gun.charge_max * 100)
            screen.blit(game.font_sm.render(f"CHARGING: {charge_pct}%", True, (255, 50, 150)), (pu_x - 30, 120))

    if game.heli_bomber and game.heli_bomber.active:
        drop_interval = max(10.0, game.heli_bomber.base_drop_interval - game.difficulty * 1.25)
        time_since_drop = game.game_time - game.heli_bomber.drop_timer
        time_to_drop = max(0, drop_interval - time_since_drop)
        if time_to_drop < 5:
            bomb_col = NEON_RED if time_to_drop < 2 else NEON_ORANGE
            screen.blit(game.font_sm.render(f"BOMB: {time_to_drop:.0f}s", True, bomb_col), (pu_x - 30, 160))

    diff_txt = f"Difficulty: {game.difficulty:.1f}"
    screen.blit(game.font_sm.render(diff_txt, True, NEON_RED if game.difficulty > 5 else (150, 150, 150)), (pu_x, 180))

    hint = game.font_sm.render("→:Sprint SPACE:Jump F:Shoot SHIFT:Dash ESC:Pause M:Sound", True, (80, 80, 80))
    screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 20))
