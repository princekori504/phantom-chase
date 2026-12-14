"""Main menu and pause menu UI with cyberpunk background and glitch buttons."""

import math
import random

import pygame

from config.settings import DARK_GRID, HEIGHT, MENU_BG, NEON_CYAN, NEON_PURPLE, WHITE, WIDTH


class MenuSystem:
    """Renders interactive menus and handles mouse hover/click events."""

    def __init__(self):
        self.buttons = {}
        self.font_lg = pygame.font.Font(None, 74)
        self.font_md = pygame.font.Font(None, 48)
        self.font_sm = pygame.font.Font(None, 36)

    def add_button(self, name, text, rect, callback):
        self.buttons[name] = {'text': text, 'rect': rect, 'callback': callback, 'hover': False}

    def reset_hover(self):
        """Reset all button hover states."""
        for btn in self.buttons.values():
            btn['hover'] = False

    def draw(self, surface, title="", high_score=0, total_coins=0, is_main_menu=False, menu_elapsed=0.0):
        t = pygame.time.get_ticks() / 1000

        if is_main_menu:
            self._draw_main_menu(surface, title, t, high_score, total_coins, menu_elapsed)
        else:
            surface.fill(MENU_BG)
            for x in range(0, WIDTH, 40):
                off = int(math.sin(t + x * 0.01) * 10)
                pygame.draw.line(surface, DARK_GRID, (x, 0), (x + off, HEIGHT))
            for y in range(0, HEIGHT, 40):
                off = int(math.cos(t + y * 0.01) * 10)
                pygame.draw.line(surface, DARK_GRID, (0, y), (WIDTH, y + off))
            if title:
                ts = self.font_lg.render(title, True, NEON_CYAN)
                tsh = self.font_lg.render(title, True, NEON_PURPLE)
                surface.blit(tsh, (WIDTH // 2 - ts.get_width() // 2 + 3, 83))
                surface.blit(ts, (WIDTH // 2 - ts.get_width() // 2, 80))
            self._draw_buttons(surface, t)

    def _draw_buttons(self, surface, t, glitch_amount=0.0):
        for btn in self.buttons.values():
            col = NEON_CYAN if btn['hover'] else WHITE
            bg = (30, 30, 60) if btn['hover'] else (20, 20, 40)

            glitch_x = 0
            glitch_alpha = 255
            if glitch_amount > 0:
                glitch_x = int(random.uniform(-glitch_amount * 20, glitch_amount * 20))
                glitch_alpha = max(80, int(255 * (1.0 - glitch_amount * 0.6)))
                if random.random() < glitch_amount * 0.3:
                    return

            draw_rect = btn['rect'].copy()
            draw_rect.x += glitch_x

            btn_surf = pygame.Surface((draw_rect.width + 20, draw_rect.height + 20), pygame.SRCALPHA)
            btn_inner = pygame.Rect(10, 10, draw_rect.width, draw_rect.height)

            pygame.draw.rect(btn_surf, (*bg, glitch_alpha), btn_inner, border_radius=10)
            pygame.draw.rect(btn_surf, (*col, glitch_alpha), btn_inner, 3, border_radius=10)

            if btn['hover']:
                pygame.draw.rect(
                    btn_surf,
                    (*NEON_CYAN, min(255, int(20 * glitch_alpha / 255))),
                    (5, 5, draw_rect.width + 10, draw_rect.height + 10),
                    border_radius=12,
                )

            if glitch_amount > 0.1:
                num_lines = int(glitch_amount * 8)
                for _ in range(num_lines):
                    ly = random.randint(10, draw_rect.height + 8)
                    lw = random.randint(20, draw_rect.width)
                    lx = random.randint(10, max(11, draw_rect.width - lw + 10))
                    pygame.draw.line(btn_surf, (*NEON_CYAN, int(60 * glitch_amount)), (lx, ly), (lx + lw, ly), 1)

            txt_col = (*col[:3], glitch_alpha) if glitch_amount > 0 else col
            txt = self.font_md.render(btn['text'], True, txt_col)
            txt.set_alpha(glitch_alpha)
            txt_rect = txt.get_rect(center=(btn_inner.centerx, btn_inner.centery))

            if glitch_amount > 0.2:
                split = int(glitch_amount * 4)
                txt_r = self.font_md.render(btn['text'], True, (255, 50, 50))
                txt_r.set_alpha(int(glitch_alpha * 0.4))
                txt_b = self.font_md.render(btn['text'], True, (50, 50, 255))
                txt_b.set_alpha(int(glitch_alpha * 0.4))
                btn_surf.blit(txt_r, (txt_rect.x - split, txt_rect.y))
                btn_surf.blit(txt_b, (txt_rect.x + split, txt_rect.y))

            btn_surf.blit(txt, txt_rect)
            surface.blit(btn_surf, (draw_rect.x - 10, draw_rect.y - 10))

    def _draw_main_menu(self, surface, title, t, high_score, total_coins, menu_elapsed=0.0):
        surface.fill((2, 2, 8))

        # Deep space gradient
        for y in range(0, HEIGHT, 2):
            frac = y / HEIGHT
            r = int(3 + frac * 12 + math.sin(t * 0.3 + frac * 3) * 3)
            g = int(2 + frac * 8 + math.sin(t * 0.5 + frac * 5) * 4)
            b = int(12 + frac * 40 + math.sin(t * 0.2 + frac * 2) * 8)
            pygame.draw.line(surface, (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b))), (0, y), (WIDTH, y))

        # Digital rain
        rain_chars = "01 アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミム"
        rain_font = pygame.font.Font(None, 16)
        for col_i in range(0, WIDTH, 22):
            rng_col = random.Random(col_i * 7 + 13)
            speed = rng_col.uniform(30, 80)
            length = rng_col.randint(6, 18)
            offset = rng_col.uniform(0, 500)
            for char_j in range(length):
                cy = int((t * speed + offset + char_j * 22) % (HEIGHT + 200)) - 100
                if 0 <= cy < HEIGHT:
                    age = char_j / length
                    alpha = int(max(0, min(255, (1 - age) * 120)))
                    if char_j == 0:
                        char_col = (180, 255, 220)
                        alpha = min(255, alpha + 80)
                    else:
                        green_val = max(0, int(180 * (1 - age * 0.7)))
                        char_col = (0, green_val, int(green_val * 0.4))
                    if alpha > 10:
                        ch_idx = (col_i * 3 + char_j + int(t * 5)) % len(rain_chars)
                        ch_s = rain_font.render(rain_chars[ch_idx], True, char_col)
                        ch_s.set_alpha(alpha)
                        surface.blit(ch_s, (col_i, cy))

        # Neon holographic grid
        grid_top = int(HEIGHT * 0.58)
        grid_surf = pygame.Surface((WIDTH, HEIGHT - grid_top), pygame.SRCALPHA)
        for i in range(25):
            depth = (i / 25) ** 1.6
            gy = int(depth * (HEIGHT - grid_top))
            pulse_pos = (t * 0.4) % 1.0
            pulse_dist = abs(depth - pulse_pos)
            pulse_brightness = max(0, 1 - pulse_dist * 5)
            base_alpha = int(25 + i * 6 + pulse_brightness * 120)
            cyan_val = min(255, 80 + int(math.sin(t * 1.5 + i * 0.4) * 30) + int(pulse_brightness * 150))
            col = (0, cyan_val, min(255, cyan_val + 40))
            pygame.draw.line(grid_surf, (*col, min(255, base_alpha)), (0, gy), (WIDTH, gy), 1)
            pulse2_dist = abs(depth - ((t * 0.25 + 0.5) % 1.0))
            if pulse2_dist < 0.1:
                p2_alpha = int(80 * (1 - pulse2_dist * 10))
                pygame.draw.line(grid_surf, (255, 0, 120, p2_alpha), (0, gy), (WIDTH, gy), 2)

        vanish_x = WIDTH // 2
        vanish_y = -40
        for i in range(18):
            bx = int(i * WIDTH / 17)
            sway = math.sin(t * 0.8 + i * 0.5) * 8
            end_x = vanish_x + (bx - vanish_x) // 4 + int(sway)
            cyan_v = min(255, 50 + int(math.sin(t * 1.2 + i * 0.7) * 25))
            pygame.draw.line(grid_surf, (0, cyan_v, min(255, cyan_v + 30), 45), (bx, HEIGHT - grid_top), (end_x, vanish_y), 1)
        surface.blit(grid_surf, (0, grid_top))

        # Cyberpunk cityscape
        buildings = [
            (20, 210, 55), (80, 160, 48), (140, 240, 60), (210, 175, 52), (275, 255, 58),
            (345, 140, 45), (400, 200, 55), (465, 180, 50), (530, 230, 62), (600, 155, 48),
            (655, 195, 53), (720, 170, 47), (780, 225, 60), (850, 150, 44), (905, 205, 56),
            (970, 185, 50), (1030, 245, 65), (1100, 160, 48), (1160, 200, 55), (1225, 175, 50),
        ]
        for bx, bh, bw in buildings:
            by = grid_top - bh
            for py_b in range(bh + 5):
                shade = max(0, int(12 + (py_b / bh) * 6))
                pygame.draw.line(surface, (shade, shade - 2, shade + 10), (bx, by + py_b), (bx + bw, by + py_b))
            outline_col = (25, 22, 50)
            pygame.draw.rect(surface, outline_col, (bx, by, bw, bh + 5), 1)
            roof_pulse = abs(math.sin(t * 1.5 + bx * 0.01)) * 0.5 + 0.5
            roof_col = (0, int(80 * roof_pulse), int(120 * roof_pulse))
            pygame.draw.line(surface, roof_col, (bx, by), (bx + bw, by), 2)

            rng = random.Random(bx * 31 + bh * 17)
            for wy in range(by + 8, by + bh - 8, 12):
                for wx in range(bx + 5, bx + bw - 5, 9):
                    if rng.random() > 0.30:
                        w_type = rng.randint(0, 4)
                        flicker = abs(math.sin(t * (1.5 + rng.random() * 2) + wx * 0.03 + wy * 0.02))
                        if w_type == 0:
                            wc = (0, int(120 + flicker * 100), int(180 + flicker * 75))
                        elif w_type == 1:
                            wc = (int(180 + flicker * 75), 0, int(80 + flicker * 60))
                        elif w_type == 2:
                            wc = (int(200 + flicker * 55), int(120 + flicker * 80), 0)
                        elif w_type == 3:
                            wc = (int(200 + flicker * 55), int(180 + flicker * 60), 0)
                        else:
                            wc = (int(60 + flicker * 40), int(180 + flicker * 60), int(220 + flicker * 35))
                        wc = tuple(min(255, c) for c in wc)
                        if rng.random() < 0.08 and math.sin(t * 12 + wx + wy) > 0.7:
                            wc = (5, 5, 10)
                        pygame.draw.rect(surface, wc, (wx, wy, 4, 6))
                        if flicker > 0.7 and w_type < 2:
                            gs = pygame.Surface((10, 12), pygame.SRCALPHA)
                            pygame.draw.rect(gs, (*wc, 20), (0, 0, 10, 12))
                            surface.blit(gs, (wx - 3, wy - 3))

            if rng.random() < 0.4:
                sign_x = bx + rng.randint(5, max(6, bw - 10))
                sign_h = rng.randint(15, 35)
                sign_y = by + rng.randint(10, max(11, bh - sign_h - 10))
                sign_type = rng.randint(0, 2)
                sign_pulse = abs(math.sin(t * 3 + bx * 0.1)) * 0.6 + 0.4
                if sign_type == 0:
                    sc = (int(255 * sign_pulse), 0, int(120 * sign_pulse))
                elif sign_type == 1:
                    sc = (0, int(255 * sign_pulse), int(200 * sign_pulse))
                else:
                    sc = (int(255 * sign_pulse), int(180 * sign_pulse), 0)
                pygame.draw.rect(surface, sc, (sign_x, sign_y, 3, sign_h))
                sg = pygame.Surface((12, sign_h + 8), pygame.SRCALPHA)
                pygame.draw.rect(sg, (*sc, 25), (0, 0, 12, sign_h + 8))
                surface.blit(sg, (sign_x - 5, sign_y - 4))

        # Volumetric light beams
        for beam_i in range(3):
            beam_rng = random.Random(beam_i * 97)
            beam_base_x = beam_rng.randint(200, WIDTH - 200)
            beam_angle = math.sin(t * 0.5 + beam_i * 2.1) * 0.4
            beam_y_base = grid_top - beam_rng.randint(20, 80)
            beam_len = 300
            beam_w = 40
            beam_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            for seg in range(beam_len):
                seg_frac = seg / beam_len
                bx1 = beam_base_x + int(math.sin(beam_angle) * seg) - int(beam_w * seg_frac / 2)
                bx2 = bx1 + int(beam_w * seg_frac)
                by_seg = beam_y_base - seg
                if 0 <= by_seg < HEIGHT:
                    seg_alpha = int(12 * (1 - seg_frac) * (0.5 + 0.5 * abs(math.sin(t * 2 + beam_i))))
                    if seg_alpha > 1:
                        pygame.draw.line(beam_surf, (100, 180, 255, seg_alpha), (max(0, bx1), by_seg), (min(WIDTH, bx2), by_seg))
            surface.blit(beam_surf, (0, 0))

        # Energy arcs
        if int(t * 4) % 7 < 2:
            arc_rng = random.Random(int(t * 2))
            for _ in range(2):
                ax1 = arc_rng.randint(100, WIDTH - 200)
                ay1 = grid_top - arc_rng.randint(30, 150)
                ax2 = ax1 + arc_rng.randint(60, 200)
                ay2 = ay1 + arc_rng.randint(-40, 40)
                prev_x, prev_y = ax1, ay1
                segments = arc_rng.randint(4, 8)
                for seg in range(segments):
                    frac = (seg + 1) / segments
                    nx = int(ax1 + (ax2 - ax1) * frac + random.randint(-15, 15))
                    ny = int(ay1 + (ay2 - ay1) * frac + random.randint(-15, 15))
                    arc_alpha = max(0, int(180 * (1 - frac * 0.5)))
                    pygame.draw.line(
                        surface,
                        (min(255, 100 + arc_alpha), min(255, 200 + int(arc_alpha * 0.3)), 255),
                        (prev_x, prev_y),
                        (nx, ny),
                        2,
                    )
                    as_s = pygame.Surface((abs(nx - prev_x) + 20, abs(ny - prev_y) + 20), pygame.SRCALPHA)
                    pygame.draw.line(as_s, (80, 160, 255, 30), (10, 10), (abs(nx - prev_x) + 10, abs(ny - prev_y) + 10), 6)
                    surface.blit(as_s, (min(prev_x, nx) - 10, min(prev_y, ny) - 10))
                    prev_x, prev_y = nx, ny

        # Animated runner silhouette
        runner_x = 160 + int(math.sin(t * 0.8) * 40)
        runner_y = grid_top - 8
        leg_anim = math.sin(t * 12)

        aura_s = pygame.Surface((60, 70), pygame.SRCALPHA)
        aura_pulse = abs(math.sin(t * 3)) * 0.4 + 0.6
        pygame.draw.ellipse(aura_s, (0, int(200 * aura_pulse), int(255 * aura_pulse), 20), (0, 0, 60, 70))
        surface.blit(aura_s, (runner_x - 30, runner_y - 55))

        pygame.draw.rect(surface, NEON_CYAN, (runner_x - 8, runner_y - 42, 16, 26), border_radius=5)
        pygame.draw.line(surface, (0, 180, 200), (runner_x - 4, runner_y - 38), (runner_x - 4, runner_y - 20), 1)
        pygame.draw.line(surface, (0, 180, 200), (runner_x + 4, runner_y - 35), (runner_x + 4, runner_y - 22), 1)
        pygame.draw.circle(surface, NEON_CYAN, (runner_x, runner_y - 50), 9)
        visor_glow = abs(math.sin(t * 4)) * 80 + 175
        pygame.draw.rect(surface, (int(visor_glow), 0, int(visor_glow * 0.5)), (runner_x - 7, runner_y - 53, 14, 5), border_radius=2)
        vg = pygame.Surface((24, 12), pygame.SRCALPHA)
        pygame.draw.rect(vg, (255, 0, 128, 40), (0, 0, 24, 12), border_radius=4)
        surface.blit(vg, (runner_x - 12, runner_y - 56))

        l1 = int(leg_anim * 10)
        l2 = int(-leg_anim * 10)
        pygame.draw.line(surface, NEON_CYAN, (runner_x - 4, runner_y - 16), (runner_x - 4 + l1, runner_y), 3)
        pygame.draw.line(surface, NEON_CYAN, (runner_x + 4, runner_y - 16), (runner_x + 4 + l2, runner_y), 3)
        pygame.draw.circle(surface, (0, 255, 200), (runner_x - 4 + l1 // 2, runner_y - 8), 2)
        pygame.draw.circle(surface, (0, 255, 200), (runner_x + 4 + l2 // 2, runner_y - 8), 2)

        for i in range(6):
            trail_x = runner_x - 22 - i * 16
            ta = max(0, 100 - i * 18)
            trail_h = 26 - i * 2
            ts_s = pygame.Surface((10, max(1, trail_h)), pygame.SRCALPHA)
            ts_s.fill((*NEON_CYAN, ta))
            surface.blit(ts_s, (trail_x, runner_y - 42 + i))

        # Phantom silhouette
        phantom_x = runner_x - 120 + int(math.sin(t * 0.8 + 0.5) * 25)
        phantom_y = grid_top - 8
        phase_off = int(math.sin(t * 8) * 2)
        ph_s = pygame.Surface((35, 50), pygame.SRCALPHA)
        for py_p in range(40):
            p_alpha = max(0, int(160 * (1 - py_p / 40)))
            pygame.draw.line(ph_s, (255, 20, 60, p_alpha), (5, py_p), (28, py_p))
        for rx in range(5, 28, 4):
            rh = random.Random(rx + int(t * 3)).randint(2, 8)
            pygame.draw.line(ph_s, (255, 20, 60, 60), (rx, 35), (rx, 35 + rh))
        pygame.draw.rect(ph_s, (255, 30, 80, 100), (5, 0, 23, 38), border_radius=8)
        eye_pulse_v = int(abs(math.sin(t * 4)) * 100)
        pygame.draw.circle(ph_s, (255, min(255, 120 + eye_pulse_v), 0), (12, 12), 5)
        pygame.draw.circle(ph_s, (255, min(255, 120 + eye_pulse_v), 0), (23, 12), 5)
        pygame.draw.circle(ph_s, (255, 255, 200), (12, 12), 2)
        pygame.draw.circle(ph_s, (255, 255, 200), (23, 12), 2)
        surface.blit(ph_s, (phantom_x - 17 + phase_off, phantom_y - 50))
        for i in range(5):
            tr_x = phantom_x - 28 - i * 14
            tr_a = max(0, 80 - i * 16)
            tr_h = 35 - i * 3
            tr_s = pygame.Surface((8, max(1, tr_h)), pygame.SRCALPHA)
            tr_s.fill((255, 50, 50, tr_a))
            surface.blit(tr_s, (tr_x, phantom_y - 45 + i * 2))

        # Holographic title
        title_font = pygame.font.Font(None, 96)
        sub_font = pygame.font.Font(None, 36)
        glitch_active = (int(t * 3) % 11 == 0) or (int(t * 7) % 13 == 0)
        glitch = int(math.sin(t * 20) * 3) if glitch_active else 0
        glitch_y = int(math.cos(t * 15) * 1) if glitch_active else 0

        ts_main = title_font.render(title, True, NEON_CYAN)
        tw = ts_main.get_width()
        tx = WIDTH // 2 - tw // 2
        ty = 55

        for glow_i in range(3, 0, -1):
            glow_alpha = 20 + glow_i * 8
            gs = pygame.Surface((tw + glow_i * 12, 80), pygame.SRCALPHA)
            gt = title_font.render(title, True, (0, 100, 120))
            gt.set_alpha(glow_alpha)
            gs.blit(gt, (glow_i * 6, 0))
            surface.blit(gs, (tx - glow_i * 6, ty - 2))

        split = 3 + abs(glitch)
        ts_r = title_font.render(title, True, (255, 0, 60))
        ts_r.set_alpha(90)
        ts_g = title_font.render(title, True, (0, 255, 120))
        ts_g.set_alpha(70)
        ts_b = title_font.render(title, True, (0, 80, 255))
        ts_b.set_alpha(90)
        surface.blit(ts_r, (tx - split + glitch, ty + 1 + glitch_y))
        surface.blit(ts_b, (tx + split - glitch, ty - 1 - glitch_y))
        surface.blit(ts_g, (tx + glitch // 2, ty + glitch_y // 2))
        surface.blit(ts_main, (tx, ty))

        if glitch_active:
            slice_y = ty + random.randint(5, 60)
            slice_h = random.randint(2, 8)
            slice_shift = random.randint(-20, 20)
            if 0 < slice_y < HEIGHT - slice_h:
                try:
                    strip = surface.subsurface((0, slice_y, WIDTH, slice_h)).copy()
                    surface.blit(strip, (slice_shift, slice_y))
                except ValueError:
                    pass

        # Subtitle
        sub_text = "INFINITE CYBERPUNK RUNNER"
        sub_pulse = abs(math.sin(t * 2.5))
        sub_col = (int(80 + sub_pulse * 100), int(80 + sub_pulse * 100), int(140 + sub_pulse * 80))
        sub_surf = sub_font.render(sub_text, True, sub_col)
        sub_glow = sub_font.render(sub_text, True, (0, int(60 + sub_pulse * 40), int(80 + sub_pulse * 40)))
        sub_glow.set_alpha(60)
        surface.blit(sub_glow, (WIDTH // 2 - sub_surf.get_width() // 2 + 1, ty + 73))
        surface.blit(sub_surf, (WIDTH // 2 - sub_surf.get_width() // 2, ty + 72))

        # Decorative neon line under title
        line_w = int(tw * 0.85)
        line_x = WIDTH // 2 - line_w // 2
        line_y = ty + 102
        sweep_pos = (t * 0.8) % 1.0
        for i in range(line_w):
            frac = i / line_w
            base_intensity = abs(math.sin(frac * math.pi)) * 0.6
            sweep_dist = abs(frac - sweep_pos)
            sweep_add = max(0, 1 - sweep_dist * 4) * 0.8
            intensity = min(1.0, base_intensity + sweep_add)
            lc = (int(intensity * 80), int(intensity * 255), int(intensity * 255))
            pygame.draw.line(surface, lc, (line_x + i, line_y), (line_x + i, line_y + 2))
        for i in range(line_w):
            frac = i / line_w
            base_intensity = abs(math.sin(frac * math.pi)) * 0.2
            sweep_dist = abs(frac - sweep_pos)
            sweep_add = max(0, 1 - sweep_dist * 6) * 0.3
            intensity = min(1.0, base_intensity + sweep_add)
            lc = (int(intensity * 60), int(intensity * 180), int(intensity * 180))
            pygame.draw.line(surface, lc, (line_x + i, line_y + 4), (line_x + i, line_y + 5))

        # Floating data particles
        for i in range(25):
            prng = random.Random(i * 47 + 3)
            speed_x = prng.uniform(15, 55)
            speed_y_amp = prng.uniform(40, 100)
            base_y_p = prng.uniform(0.15, 0.75) * HEIGHT
            px = (int(t * speed_x + i * 53) % (WIDTH + 40)) - 20
            py = int(base_y_p + math.sin(t * prng.uniform(0.8, 2.0) + i * 1.3) * speed_y_amp * 0.3)
            if 0 <= py < HEIGHT:
                pa = int(60 + math.sin(t * 2.5 + i * 0.7) * 35)
                ps = max(1, int(2 + math.sin(t * 1.5 + i * 0.4) * 1.5))
                if i % 5 == 0:
                    pc = (0, min(255, 200 + int(math.sin(t + i) * 55)), 255)
                elif i % 5 == 1:
                    pc = (min(255, 220 + int(math.sin(t + i) * 35)), 0, min(255, 150 + int(math.sin(t + i) * 50)))
                elif i % 5 == 2:
                    pc = (min(255, 200 + int(math.sin(t + i) * 55)), min(255, 150 + int(math.sin(t + i) * 50)), 0)
                elif i % 5 == 3:
                    pc = (0, min(255, 255), min(255, 150 + int(math.sin(t + i) * 50)))
                else:
                    pc = (min(255, 150 + int(math.sin(t + i) * 60)), min(255, 100 + int(math.sin(t + i) * 40)), 255)

                glow_sz = ps + 3
                p_glow = pygame.Surface((glow_sz * 2 + 4, glow_sz * 2 + 4), pygame.SRCALPHA)
                pygame.draw.circle(p_glow, (*pc, int(pa * 0.3)), (glow_sz + 2, glow_sz + 2), glow_sz)
                surface.blit(p_glow, (px - glow_sz - 2, py - glow_sz - 2))

                p_surf = pygame.Surface((ps * 2 + 2, ps * 2 + 2), pygame.SRCALPHA)
                pygame.draw.circle(p_surf, (*pc, pa), (ps + 1, ps + 1), ps)
                surface.blit(p_surf, (px - ps - 1, py - ps - 1))

        # Horizontal scanline overlay
        scanline_s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for sl_y in range(0, HEIGHT, 3):
            pygame.draw.line(scanline_s, (0, 0, 0, 12), (0, sl_y), (WIDTH, sl_y))
        surface.blit(scanline_s, (0, 0))

        # Vignette
        vig = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for vig_r in range(3):
            vig_alpha = 30 - vig_r * 8
            if vig_alpha > 0:
                pygame.draw.rect(vig, (0, 0, 0, vig_alpha), (0, 0, WIDTH, 40 - vig_r * 12))
                pygame.draw.rect(vig, (0, 0, 0, vig_alpha), (0, HEIGHT - 40 + vig_r * 12, WIDTH, 40 - vig_r * 12))
                pygame.draw.rect(vig, (0, 0, 0, vig_alpha), (0, 0, 50 - vig_r * 15, HEIGHT))
                pygame.draw.rect(vig, (0, 0, 0, vig_alpha), (WIDTH - 50 + vig_r * 15, 0, 50 - vig_r * 15, HEIGHT))
        surface.blit(vig, (0, 0))

        # Stats bar
        stats_y = HEIGHT - 42
        stat_font = pygame.font.Font(None, 26)
        stats_text = f"High Score: {high_score}  |  Total Coins: {total_coins}  |  M: Toggle Sound"
        stat_surf = stat_font.render(stats_text, True, (80, 90, 120))
        sg = stat_font.render(stats_text, True, (0, 40, 60))
        sg.set_alpha(80)
        surface.blit(sg, (WIDTH // 2 - stat_surf.get_width() // 2 + 1, stats_y + 1))
        surface.blit(stat_surf, (WIDTH // 2 - stat_surf.get_width() // 2, stats_y))

        # Buttons (appear after intro delay)
        if menu_elapsed > 2.5:
            glitch_frac = max(0.0, 1.0 - (menu_elapsed - 2.5) / 1.5)
            self._draw_buttons(surface, t, glitch_amount=glitch_frac)
        elif menu_elapsed > 2.0:
            if random.random() < (menu_elapsed - 2.0) * 1.5:
                self._draw_buttons(surface, t, glitch_amount=0.9)

    def handle_event(self, event, sound=None, menu_elapsed=999.0):
        if menu_elapsed < 2.5:
            return None
        if event.type == pygame.MOUSEMOTION:
            for btn in self.buttons.values():
                btn['hover'] = btn['rect'].collidepoint(event.pos)
        if event.type == pygame.MOUSEBUTTONDOWN:
            for name, btn in self.buttons.items():
                if btn['rect'].collidepoint(event.pos):
                    if sound:
                        sound.play('static_click')
                    if btn['callback']:
                        btn['callback']()
                    return name
        return None
