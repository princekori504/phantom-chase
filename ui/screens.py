"""Shop, Game Guide, Continue, Pre-Game Countdown, and Game Over screens."""

import math
import time

import pygame

from config.settings import (
    CONTINUE_COST,
    CONTINUE_TIMER_SECONDS,
    DARK_GRID,
    GROUND_Y,
    HEIGHT,
    MAX_CONTINUES,
    MENU_BG,
    NEON_CYAN,
    NEON_GREEN,
    NEON_ORANGE,
    NEON_PINK,
    NEON_PURPLE,
    NEON_RED,
    NEON_YELLOW,
    PLAYER_JUMP_POWER,
    STATE_GAME_OVER,
    STATE_PLAYING,
    WHITE,
    WIDTH,
)
from ui.hud import draw_coin_icon


def get_shop_items():
    """Return the full list of shop items."""
    return [
        # Abilities
        ('shoot', 'Neural Blaster', 'Shoot fireballs backward (F key)', 50, 'ability'),
        ('dash', 'Phase Dash', 'Shift to dash with invincibility', 100, 'ability'),
        ('double_jump', 'Anti-Grav Boots', 'Jump again in mid-air', 150, 'ability'),
        # Upgrades
        ('armor', 'Reinforced Armor', '+25 max HP per level (stacks)', 75, 'upgrade'),
        ('revival_potion', 'Revival Potion', '+1 extra continue per run (stacks)', 120, 'upgrade'),
        ('magnet_upgrade', 'Coin Magnet+', 'Permanently wider coin collection range', 100, 'ability'),
        ('score_mult', 'Score Multiplier', '2x score for the entire run!', 200, 'ability'),
        # Skins
        ('skin_pink', 'Neon Pink', 'Vibrant pink cyberpunk look', 300, 'skin'),
        ('skin_green', 'Toxic Green', 'Radioactive green glow', 300, 'skin'),
        ('skin_gold', 'Golden Elite', 'Prestigious golden finish', 800, 'skin'),
        ('skin_crimson', 'Crimson Red', 'Blood-red phantom hunter', 400, 'skin'),
        ('skin_ice', 'Ice Blue', 'Frozen crystal aesthetic', 400, 'skin'),
        ('skin_shadow', 'Shadow Purple', 'Dark void energy', 500, 'skin'),
    ]


def get_guide_sections():
    """Return guide content as a list of (section_title, color, lines) tuples."""
    return [
        ("CONTROLS", NEON_CYAN, [
            "SPACE / W / UP — Jump (hold for higher jump)",
            "RIGHT / D       — Sprint (1.5x speed)",
            "F               — Shoot fireball backward (needs Neural Blaster)",
            "SHIFT           — Dash (invincible burst, needs Phase Dash)",
            "SPACE (in air)  — Double Jump (needs Anti-Grav Boots)",
            "ESC             — Pause game",
            "M               — Toggle sound on/off",
        ]),
        ("GAMEPLAY", NEON_GREEN, [
            "You are a droid running through an infinite cyberpunk city.",
            "The Phantom (red enemy) chases you from behind — don't let it catch you!",
            "Collect coins to buy abilities and skins from the Shop.",
            "Your health bar is at the top-left. Reach 0 HP and you die.",
            "If you fall off the map, you also die instantly.",
            "The game gets harder the further you run — speed increases,",
            "  the enemy gets smarter, and new threats appear.",
            "You can continue up to 2 times per run for 100 coins each.",
        ]),
        ("ENEMY AI (THE PHANTOM)", NEON_RED, [
            "The Phantom uses machine learning (Q-Learning) to chase you.",
            "It learns your patterns and adapts in real time!",
            "",
            "STEALTH MODE — Phantom turns nearly invisible",
            "RAGE BURST   — Phantom gets 2.5x speed for 4 seconds",
            "BLINK        — Phantom teleports closer to you",
            "SHIELD BREAK — Removes your shield power-up",
            "PHASE SHIFT  — Phantom passes through platforms",
            "",
            "Shoot it with fireballs (F key) to stun it for 1.5 seconds.",
            "After being stunned, it sprints to catch up!",
        ]),
        ("THREATS", NEON_ORANGE, [
            "CYBER GUN (appears at 30s)",
            "  A turret on the right edge of the screen.",
            "  It fires if you take no damage for too long — stay aggressive!",
            "",
            "HELI BOMBER (appears at 60s)",
            "  A helicopter that drops bombs ahead of you.",
            "  Watch for the red blast radius and move away!",
        ]),
        ("POWER-UPS", NEON_PINK, [
            "Diamond-shaped pickups that float on platforms:",
            "",
            "SHIELD (blue)  — Absorbs all damage for 10 seconds",
            "SPEED (yellow) — 1.5x speed boost for 8 seconds",
            "MAGNET (pink)  — Pulls coins toward you for 12 seconds",
        ]),
        ("OBSTACLES", NEON_CYAN, [
            "WALL (cyan box with cross-hatch) — Blocks your path.",
            "  Jump over it or land on top. The enemy also gets blocked!",
            "  Walls never spawn directly below elevated platforms.",
        ]),
        ("SCORING", NEON_YELLOW, [
            "Score = (Distance / 10) + (Coins x 100)",
            "Combo: collect coins in quick succession for combo counter.",
            "Score Multiplier from shop doubles your entire score!",
            "Bonus: +500 per coin on death.",
        ]),
        ("SHOP ITEMS", NEON_GREEN, [
            "Neural Blaster (50) — Shoot fireballs backward",
            "Phase Dash (100)    — Invincible dash with SHIFT",
            "Anti-Grav Boots (150) — Double jump in mid-air",
            "Reinforced Armor (75) — +25 max HP (stackable)",
            "Coin Magnet+ (100)  — Wider coin collection range",
            "Score Multiplier (200)— 2x score permanently",
            "Skins (300-800)     — Cosmetic color changes",
        ]),
        ("TIPS & TRICKS", (255, 200, 50), [
            "1. Sprint (hold RIGHT) to stay ahead of the Phantom.",
            "2. Jump early — coyote time gives you 6 extra frames!",
            "3. Shoot the Phantom right before it catches you.",
            "4. Take calculated damage to reset the Cyber Gun timer.",
            "5. Use barriers strategically — the enemy gets blocked too!",
            "6. Buy the Neural Blaster first — it's the best value.",
            "7. The day/night cycle is cosmetic — it doesn't affect gameplay.",
            "8. Fireball is auto-unlocked free at 3000m distance.",
        ]),
    ]


def draw_guide(game, screen):
    screen.fill(MENU_BG)
    t = pygame.time.get_ticks() / 1000

    for x in range(0, WIDTH, 40):
        off = int(math.sin(t + x * 0.01) * 10)
        pygame.draw.line(screen, DARK_GRID, (x, 0), (x + off, HEIGHT))
    for y_line in range(0, HEIGHT, 40):
        off = int(math.cos(t + y_line * 0.01) * 10)
        pygame.draw.line(screen, DARK_GRID, (0, y_line), (WIDTH, y_line + off))

    title = game.font_big.render("GAME GUIDE", True, NEON_CYAN)
    title_shadow = game.font_big.render("GAME GUIDE", True, NEON_PURPLE)
    screen.blit(title_shadow, (WIDTH // 2 - title.get_width() // 2 + 3, 18))
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 15))

    line_w = title.get_width() + 40
    pygame.draw.line(screen, NEON_CYAN, (WIDTH // 2 - line_w // 2, 70), (WIDTH // 2 + line_w // 2, 70), 2)

    scroll_y = getattr(game, '_guide_scroll', 0)
    content_top = 85
    content_bottom = HEIGHT - 75
    clip_rect = pygame.Rect(0, content_top, WIDTH, content_bottom - content_top)
    screen.set_clip(clip_rect)

    sections = get_guide_sections()
    section_font = pygame.font.Font(None, 34)
    line_font = pygame.font.Font(None, 24)
    y = content_top + 10 - scroll_y

    for sec_title, sec_color, lines in sections:
        if y + 30 > content_top - 40 and y < content_bottom + 40:
            bar_rect = pygame.Rect(80, y, WIDTH - 160, 32)
            bar_s = pygame.Surface((bar_rect.width, bar_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(bar_s, (*sec_color, 25), (0, 0, bar_rect.width, bar_rect.height), border_radius=4)
            pygame.draw.line(bar_s, (*sec_color, 180), (0, 0), (0, bar_rect.height), 4)
            screen.blit(bar_s, (bar_rect.x, y))

            sec_txt = section_font.render(sec_title, True, sec_color)
            screen.blit(sec_txt, (95, y + 5))
        y += 40

        for line in lines:
            if y + 20 > content_top - 20 and y < content_bottom + 20:
                if line == "":
                    y += 8
                    continue
                if line.startswith("  "):
                    txt_col = (160, 160, 180)
                    indent = 110
                elif "—" in line or "-" in line:
                    parts = line.split("—", 1) if "—" in line else line.split("-", 1)
                    if len(parts) == 2:
                        key_txt = line_font.render(parts[0], True, WHITE)
                        val_txt = line_font.render("—" + parts[1], True, (160, 160, 180))
                        screen.blit(key_txt, (100, y))
                        screen.blit(val_txt, (100 + key_txt.get_width(), y))
                        y += 22
                        continue
                    txt_col = WHITE
                    indent = 100
                else:
                    txt_col = (200, 200, 210)
                    indent = 100

                lt = line_font.render(line, True, txt_col)
                screen.blit(lt, (indent, y))
            y += 22

        y += 15

    game._guide_total_h = y + scroll_y - content_top
    screen.set_clip(None)

    visible_h = content_bottom - content_top
    if game._guide_total_h > visible_h:
        if scroll_y > 0:
            pygame.draw.polygon(
                screen,
                NEON_CYAN,
                [(WIDTH // 2, content_top + 2), (WIDTH // 2 - 10, content_top + 14), (WIDTH // 2 + 10, content_top + 14)],
            )
        max_scroll = max(0, game._guide_total_h - visible_h)
        if scroll_y < max_scroll:
            pygame.draw.polygon(
                screen,
                NEON_CYAN,
                [(WIDTH // 2, content_bottom - 2), (WIDTH // 2 - 10, content_bottom - 14), (WIDTH // 2 + 10, content_bottom - 14)],
            )

    mx, my = pygame.mouse.get_pos()
    back_r = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 65, 300, 50)
    back_hover = back_r.collidepoint(mx, my)
    pygame.draw.rect(screen, (30, 30, 60) if back_hover else (20, 20, 40), back_r, border_radius=10)
    pygame.draw.rect(screen, NEON_CYAN if back_hover else WHITE, back_r, 3, border_radius=10)
    back_txt = game.font.render("BACK", True, NEON_CYAN if back_hover else WHITE)
    screen.blit(back_txt, back_txt.get_rect(center=back_r.center))

    hint = game.font_sm.render("Scroll to see more  |  ESC to go back", True, (80, 80, 100))
    screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 18))


def handle_guide_click(game, pos):
    back_r = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 65, 300, 50)
    if back_r.collidepoint(pos):
        game.sound.play('click')
        game.to_menu()


def handle_guide_scroll(game, event):
    total_h = getattr(game, '_guide_total_h', 600)
    visible_h = HEIGHT - 75 - 85
    max_scroll = max(0, total_h - visible_h)
    scroll = getattr(game, '_guide_scroll', 0)
    if event.button == 4:
        scroll = max(0, scroll - 40)
    elif event.button == 5:
        scroll = min(max_scroll, scroll + 40)
    game._guide_scroll = scroll


def draw_shop(game, screen):
    screen.fill(MENU_BG)
    t = pygame.time.get_ticks() / 1000
    for x in range(0, WIDTH, 40):
        off = int(math.sin(t + x * 0.01) * 10)
        pygame.draw.line(screen, DARK_GRID, (x, 0), (x + off, HEIGHT))
    for y_line in range(0, HEIGHT, 40):
        off = int(math.cos(t + y_line * 0.01) * 10)
        pygame.draw.line(screen, DARK_GRID, (0, y_line), (WIDTH, y_line + off))

    title = game.font_big.render("UPGRADE SHOP", True, NEON_YELLOW)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 20))
    avail = game.total_coins + (game.player.coins if game.player else 0)

    draw_coin_icon(screen, WIDTH // 2 - 120, 82, 8)
    ct = game.font.render(f"Available: {avail}", True, NEON_YELLOW)
    screen.blit(ct, (WIDTH // 2 - 95, 84))

    items = get_shop_items()

    scroll_y = getattr(game, '_shop_scroll', 0)
    item_start_y = 120
    item_h = 58
    visible_area_top = item_start_y
    visible_area_bottom = HEIGHT - 90

    clip_rect = pygame.Rect(0, visible_area_top, WIDTH, visible_area_bottom - visible_area_top)
    screen.set_clip(clip_rect)

    mx, my = pygame.mouse.get_pos()
    y = item_start_y - scroll_y
    for iid, name, desc, price, category in items:
        r = pygame.Rect(WIDTH // 2 - 310, y, 620, item_h - 4)
        if y + item_h > visible_area_top and y < visible_area_bottom:
            hover = r.collidepoint(mx, my) and clip_rect.collidepoint(mx, my)

            if category == 'upgrade':
                if iid == 'armor':
                    al = game.owned_abilities.get('armor_level', 0)
                    name_d = f"{name} (Lvl {al})"
                    owned = False
                elif iid == 'revival_potion':
                    rp = game.owned_abilities.get('revival_potion', 0)
                    name_d = f"{name} (x{rp})"
                    owned = False
                else:
                    owned = False
                    name_d = name
            elif category == 'skin':
                skin_name = iid.replace('skin_', '')
                owned = game.owned_abilities.get('skin', '') == skin_name
                name_d = name
            else:
                owned = game.owned_abilities.get(iid, False)
                name_d = name

            if owned:
                bg_col = (30, 100, 30)
                status = "OWNED" if category != 'skin' else "EQUIPPED"
            elif avail >= price:
                bg_col = (40, 40, 90) if not hover else (60, 60, 130)
                status = f"{price} ◆"
            else:
                bg_col = (60, 25, 25)
                status = f"{price} ◆"

            cat_col = {'ability': NEON_CYAN, 'upgrade': NEON_GREEN, 'skin': NEON_PINK}[category]
            pygame.draw.rect(screen, bg_col, r, border_radius=8)
            pygame.draw.rect(screen, cat_col if hover else (100, 100, 120), r, 2, border_radius=8)
            pygame.draw.rect(screen, cat_col, (r.x, r.y, 5, r.height), border_radius=2)

            screen.blit(game.font_sm.render(name_d, True, WHITE), (r.x + 15, r.y + 6))
            screen.blit(game.font_sm.render(desc, True, (180, 180, 200)), (r.x + 15, r.y + 30))
            status_col = NEON_GREEN if owned else (NEON_YELLOW if avail >= price else NEON_RED)
            screen.blit(game.font.render(status, True, status_col), (r.x + 440, r.y + 12))
        y += item_h

    screen.set_clip(None)

    total_content_h = len(items) * item_h
    visible_h = visible_area_bottom - visible_area_top
    if total_content_h > visible_h:
        if scroll_y > 0:
            pygame.draw.polygon(
                screen,
                NEON_CYAN,
                [(WIDTH // 2, visible_area_top + 2), (WIDTH // 2 - 10, visible_area_top + 14), (WIDTH // 2 + 10, visible_area_top + 14)],
            )
        if scroll_y < total_content_h - visible_h:
            pygame.draw.polygon(
                screen,
                NEON_CYAN,
                [(WIDTH // 2, visible_area_bottom - 2), (WIDTH // 2 - 10, visible_area_bottom - 14), (WIDTH // 2 + 10, visible_area_bottom - 14)],
            )

    back_r = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 75, 300, 50)
    back_hover = back_r.collidepoint(mx, my)
    pygame.draw.rect(screen, (30, 30, 60) if back_hover else (20, 20, 40), back_r, border_radius=10)
    pygame.draw.rect(screen, NEON_CYAN if back_hover else WHITE, back_r, 3, border_radius=10)
    back_txt = game.font.render("BACK", True, NEON_CYAN if back_hover else WHITE)
    screen.blit(back_txt, back_txt.get_rect(center=back_r.center))


def handle_shop_click(game, pos):
    avail = game.total_coins + (game.player.coins if game.player else 0)
    back_r = pygame.Rect(WIDTH // 2 - 150, HEIGHT - 75, 300, 50)
    if back_r.collidepoint(pos):
        game.sound.play('click')
        game.to_menu()
        return

    items = get_shop_items()
    scroll_y = getattr(game, '_shop_scroll', 0)
    item_start_y = 120
    item_h = 58
    visible_area_top = item_start_y
    visible_area_bottom = HEIGHT - 90

    y = item_start_y - scroll_y
    for iid, _, _, price, category in items:
        r = pygame.Rect(WIDTH // 2 - 310, y, 620, item_h - 4)
        if r.collidepoint(pos) and y + item_h > visible_area_top and y < visible_area_bottom and avail >= price:
            if category == 'upgrade':
                if iid == 'armor':
                    game.total_coins -= price
                    game.owned_abilities['armor_level'] = game.owned_abilities.get('armor_level', 0) + 1
                    game.sound.play('powerup')
                elif iid == 'revival_potion':
                    game.total_coins -= price
                    game.owned_abilities['revival_potion'] = game.owned_abilities.get('revival_potion', 0) + 1
                    game.sound.play('powerup')
            elif category == 'skin':
                skin_name = iid.replace('skin_', '')
                if game.owned_abilities.get('skin', '') != skin_name:
                    game.total_coins -= price
                    game.owned_abilities['skin'] = skin_name
                    game.sound.play('powerup')
            elif not game.owned_abilities.get(iid, False):
                game.total_coins -= price
                game.owned_abilities[iid] = True
                game.sound.play('powerup')
            game._save()
        y += item_h


def handle_shop_scroll(game, event):
    """Handle scroll wheel events in the shop."""
    items = get_shop_items()
    item_h = 58
    total_content_h = len(items) * item_h
    visible_h = (HEIGHT - 90) - 120
    max_scroll = max(0, total_content_h - visible_h)
    scroll = getattr(game, '_shop_scroll', 0)
    if event.button == 4:
        scroll = max(0, scroll - 40)
    elif event.button == 5:
        scroll = min(max_scroll, scroll + 40)
    game._shop_scroll = scroll


def continue_revive(game):
    """Revive the player, deduct coins, and resume."""
    avail_total = game.total_coins + game.player.coins
    if avail_total >= CONTINUE_COST:
        if game.player.coins >= CONTINUE_COST:
            game.player.coins -= CONTINUE_COST
        else:
            remainder = CONTINUE_COST - game.player.coins
            game.player.coins = 0
            game.total_coins -= remainder
        game.continues_used += 1
        game.player.health = game.player.max_health
        game.player.invincible = 120
        if game.player.y > HEIGHT:
            game.player.y = GROUND_Y - 50
            game.player.vy = PLAYER_JUMP_POWER * 0.5
        if game.enemy:
            game.enemy.world_x = game.player.world_x - 350
            game.enemy.stunned = 120
        game.sound.play('powerup')
        game.state = STATE_PLAYING


def continue_decline(game):
    """Player declined or timer ran out — go to game over."""
    game.state = STATE_GAME_OVER
    game._run_coins = game.player.coins
    game.score += game.player.coins * 500
    game._save()


def draw_continue_screen(game, screen):
    """Draw the continue prompt with countdown timer."""
    game._draw_game()
    ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 180))
    screen.blit(ov, (0, 0))

    t = pygame.time.get_ticks() / 1000
    elapsed = time.time() - game.continue_start_time
    remaining = max(0, CONTINUE_TIMER_SECONDS - elapsed)

    if remaining <= 0:
        continue_decline(game)
        return

    title_text = "CONTINUE?"
    pulse = 1.0 + math.sin(t * 4) * 0.08
    title_font = pygame.font.Font(None, int(74 * pulse))
    title_surf = title_font.render(title_text, True, NEON_CYAN)
    title_shadow = title_font.render(title_text, True, NEON_PURPLE)
    cx = WIDTH // 2
    screen.blit(title_shadow, (cx - title_surf.get_width() // 2 + 3, 143))
    screen.blit(title_surf, (cx - title_surf.get_width() // 2, 140))

    timer_int = int(math.ceil(remaining))
    if remaining > 6:
        timer_col = NEON_GREEN
    elif remaining > 3:
        timer_col = NEON_YELLOW
    else:
        timer_col = NEON_RED

    timer_font = pygame.font.Font(None, 120)
    timer_surf = timer_font.render(str(timer_int), True, timer_col)

    glow_radius = 65 + int(math.sin(t * 6) * 8)
    glow_surf = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
    pygame.draw.circle(glow_surf, (*timer_col, 40), (glow_radius, glow_radius), glow_radius)
    pygame.draw.circle(glow_surf, (*timer_col, 80), (glow_radius, glow_radius), glow_radius, 3)
    screen.blit(glow_surf, (cx - glow_radius, HEIGHT // 2 - 60 - glow_radius + glow_radius))
    screen.blit(timer_surf, (cx - timer_surf.get_width() // 2, HEIGHT // 2 - 55))

    bar_w = 400
    bar_h = 10
    bar_x = cx - bar_w // 2
    bar_y = HEIGHT // 2 + 70
    frac = remaining / CONTINUE_TIMER_SECONDS
    pygame.draw.rect(screen, (40, 40, 40), (bar_x, bar_y, bar_w, bar_h), border_radius=5)
    pygame.draw.rect(screen, timer_col, (bar_x, bar_y, int(bar_w * frac), bar_h), border_radius=5)
    pygame.draw.rect(screen, WHITE, (bar_x, bar_y, bar_w, bar_h), 1, border_radius=5)

    avail = game.total_coins + game.player.coins
    cost_text = f"Cost: {CONTINUE_COST} ◆  |  You have: {avail} ◆"
    cost_surf = game.font.render(cost_text, True, NEON_YELLOW)
    screen.blit(cost_surf, (cx - cost_surf.get_width() // 2, bar_y + 25))

    rem_text = f"Continues left: {max(0, game.get_max_continues() - game.continues_used - 1)} after this"
    rem_surf = game.font_sm.render(rem_text, True, (150, 150, 170))
    screen.blit(rem_surf, (cx - rem_surf.get_width() // 2, bar_y + 58))

    btn_w, btn_h = 200, 60
    btn_y = HEIGHT // 2 + 165
    gap = 40

    yes_rect = pygame.Rect(cx - btn_w - gap // 2, btn_y, btn_w, btn_h)
    mx, my = pygame.mouse.get_pos()
    yes_hover = yes_rect.collidepoint(mx, my)
    yes_bg = (20, 80, 20) if yes_hover else (15, 50, 15)
    yes_border = NEON_GREEN if yes_hover else (80, 180, 80)
    pygame.draw.rect(screen, yes_bg, yes_rect, border_radius=12)
    pygame.draw.rect(screen, yes_border, yes_rect, 3, border_radius=12)
    if yes_hover:
        gs = pygame.Surface((btn_w + 10, btn_h + 10), pygame.SRCALPHA)
        pygame.draw.rect(gs, (*NEON_GREEN, 25), (0, 0, btn_w + 10, btn_h + 10), border_radius=14)
        screen.blit(gs, (yes_rect.x - 5, yes_rect.y - 5))
    yes_txt = game.font.render(f"YES ({CONTINUE_COST}◆)", True, NEON_GREEN if yes_hover else WHITE)
    screen.blit(yes_txt, yes_txt.get_rect(center=yes_rect.center))

    no_rect = pygame.Rect(cx + gap // 2, btn_y, btn_w, btn_h)
    no_hover = no_rect.collidepoint(mx, my)
    no_bg = (80, 20, 20) if no_hover else (50, 15, 15)
    no_border = NEON_RED if no_hover else (180, 80, 80)
    pygame.draw.rect(screen, no_bg, no_rect, border_radius=12)
    pygame.draw.rect(screen, no_border, no_rect, 3, border_radius=12)
    if no_hover:
        gs = pygame.Surface((btn_w + 10, btn_h + 10), pygame.SRCALPHA)
        pygame.draw.rect(gs, (*NEON_RED, 25), (0, 0, btn_w + 10, btn_h + 10), border_radius=14)
        screen.blit(gs, (no_rect.x - 5, no_rect.y - 5))
    no_txt = game.font.render("NO", True, NEON_RED if no_hover else WHITE)
    screen.blit(no_txt, no_txt.get_rect(center=no_rect.center))

    game._continue_yes_rect = yes_rect
    game._continue_no_rect = no_rect


def handle_continue_click(game, pos):
    """Handle mouse clicks on the continue screen."""
    if hasattr(game, '_continue_yes_rect') and game._continue_yes_rect.collidepoint(pos):
        game.sound.play('click')
        continue_revive(game)
    elif hasattr(game, '_continue_no_rect') and game._continue_no_rect.collidepoint(pos):
        game.sound.play('click')
        continue_decline(game)


def draw_countdown(game, screen):
    """Draw the pre-game countdown: 3, 2, 1, CHASE!"""
    if not game.world_ready:
        return
    game._draw_game()

    ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 120))
    screen.blit(ov, (0, 0))

    elapsed = time.time() - game._countdown_start
    t_tick = pygame.time.get_ticks() / 1000
    cx = WIDTH // 2
    cy = HEIGHT // 2

    if elapsed < 1.0:
        num = "3"
        frac = elapsed
        col = NEON_CYAN
        beep_index = 0
    elif elapsed < 2.0:
        num = "2"
        frac = elapsed - 1.0
        col = NEON_YELLOW
        beep_index = 1
    elif elapsed < 3.0:
        num = "1"
        frac = elapsed - 2.0
        col = NEON_ORANGE
        beep_index = 2
    else:
        num = "CHASE!"
        frac = min(1.0, elapsed - 3.0)
        col = NEON_RED
        beep_index = 3

    if beep_index != game._countdown_last_beep:
        game._countdown_last_beep = beep_index
        if beep_index < 3:
            game.sound.play('beep_high')
        else:
            game.sound.play('beep_go')

    if num != "CHASE!":
        if frac < 0.3:
            scale = 2.0 - (frac / 0.3) * 1.0
        else:
            scale = 1.0 + math.sin((frac - 0.3) * 8) * 0.08
        font_size = int(160 * scale)
        alpha = 255 if frac < 0.8 else int(255 * (1.0 - (frac - 0.8) / 0.2))
    else:
        if frac < 0.15:
            scale = 3.0 - (frac / 0.15) * 2.0
        else:
            scale = 1.0 + math.sin(frac * 12) * 0.05
        font_size = int(120 * scale)
        alpha = 255

    font_size = max(20, min(400, font_size))
    countdown_font = pygame.font.Font(None, font_size)

    glow_r = int(font_size * 0.6)
    if glow_r > 10:
        glow_s = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        glow_alpha = int(min(255, alpha * 0.3))
        pygame.draw.circle(glow_s, (*col, glow_alpha), (glow_r, glow_r), glow_r)
        pygame.draw.circle(glow_s, (*col, min(255, glow_alpha + 40)), (glow_r, glow_r), glow_r, 3)
        screen.blit(glow_s, (cx - glow_r, cy - glow_r))

    shadow = countdown_font.render(num, True, (30, 30, 50))
    shadow.set_alpha(min(255, alpha))
    sr = shadow.get_rect(center=(cx + 4, cy + 4))
    screen.blit(shadow, sr)

    main_txt = countdown_font.render(num, True, col)
    main_txt.set_alpha(alpha)
    mr = main_txt.get_rect(center=(cx, cy))
    screen.blit(main_txt, mr)

    line_w = int(min(400, 100 + elapsed * 100))
    line_col = (*col, min(255, int(200 * (1 - abs(math.sin(t_tick * 4)) * 0.3))))
    ls = pygame.Surface((line_w, 4), pygame.SRCALPHA)
    ls.fill(line_col)
    screen.blit(ls, (cx - line_w // 2, cy - 80))
    screen.blit(ls, (cx - line_w // 2, cy + 75))

    if elapsed < 3.0:
        sub = "GET READY..."
        sub_col = (150, 150, 180)
    else:
        sub = "THE PHANTOM IS COMING!"
        sub_col = NEON_RED
    sub_font = pygame.font.Font(None, 32)
    sub_txt = sub_font.render(sub, True, sub_col)
    sub_txt.set_alpha(min(255, alpha))
    screen.blit(sub_txt, sub_txt.get_rect(center=(cx, cy + 110)))

    if frac < 0.15:
        spark_count = 6
        for i in range(spark_count):
            angle = (i / spark_count) * math.pi * 2 + t_tick * 2
            dist = 50 + frac * 400
            spark_x = cx + int(math.cos(angle) * dist)
            spark_y = cy + int(math.sin(angle) * dist)
            spark_a = max(0, int(255 * (1 - frac / 0.15)))
            spark_s = pygame.Surface((8, 8), pygame.SRCALPHA)
            pygame.draw.circle(spark_s, (*col, spark_a), (4, 4), 4)
            screen.blit(spark_s, (spark_x - 4, spark_y - 4))


def draw_game_over(game, screen):
    game._draw_game()
    ov = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 200))
    screen.blit(ov, (0, 0))
    screen.blit(game.font_big.render("GAME OVER", True, NEON_RED), (WIDTH // 2 - game.font_big.size("GAME OVER")[0] // 2, HEIGHT // 2 - 160))
    dist_m = int(game.player.distance / 50) if game.player else 0
    run_coins = getattr(game, '_run_coins', game.player.coins if game.player else 0)
    stats = [
        f"Score: {game.score}",
        f"Coins earned: {run_coins}",
        f"Distance: {dist_m}m",
        f"Time: {int(game.game_time)}s",
    ]
    y = HEIGHT // 2 - 60
    for s in stats:
        st = game.font.render(s, True, WHITE)
        screen.blit(st, (WIDTH // 2 - st.get_width() // 2, y))
        y += 40
    if game.score > game.high_score:
        screen.blit(game.font.render("★ NEW HIGH SCORE! ★", True, NEON_YELLOW), (WIDTH // 2 - 130, y + 10))
    screen.blit(game.font.render("Press SPACE for Menu", True, NEON_CYAN), (WIDTH // 2 - 130, HEIGHT // 2 + 160))
