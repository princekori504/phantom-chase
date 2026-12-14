"""Cinematic boot sequence that plays before the main menu."""

import math
import random
import time

import numpy as np
import pygame

from config.settings import HEIGHT, WIDTH


class BootScreen:
    """Cinematic boot sequence: Boot -> Corruption -> RUN."""

    PHASE1_START = 4.8
    PHASE2_START = 9.2
    BLACKOUT_TIME = 9.2
    RUN_APPEAR = 9.8
    TRANSITION = 11.8

    def __init__(self):
        self.start_time = None
        self.finished = False
        self.phase = 0

        self.mono_font = pygame.font.SysFont('consolas', 22)
        self.mono_sm = pygame.font.SysFont('consolas', 16)
        self.run_font = pygame.font.SysFont('consolas', 120, bold=True)

        self.boot_lines = [
            (0.0, "INITIALIZING SYSTEM..."),
            (0.8, "LOADING CORE MODULES..."),
            (1.6, "MEMORY CHECK: OK"),
            (2.0, "SIGNAL LINK: UNSTABLE"),
            (2.5, ""),
        ]

        self.corrupt_lines = [
            (self.PHASE1_START + 0.0, "SIGNAL LOST..."),
            (self.PHASE1_START + 0.6, "RECONNECTING..."),
            (self.PHASE1_START + 1.2, "ERR0R_#91"),
            (self.PHASE1_START + 1.9, "...they are watching..."),
            (self.PHASE1_START + 2.6, "...don't stop..."),
        ]

        self.char_speed = 0.03

        self.loading_bar_progress = 0.0
        self.corruption_intensity = 0.0
        self.shake_x = 0
        self.shake_y = 0
        self.glitch_slices = []
        self.flicker_dur = 0
        self.next_flicker = 0.5

        self.surf = pygame.Surface((WIDTH, HEIGHT))
        self.gmap = {'O': '0', 'E': '3', 'A': '4', 'S': '5', 'I': '1', 'T': '7'}

        self.noise_surf = pygame.Surface((WIDTH, HEIGHT))
        for _ in range(3000):
            nx = random.randint(0, WIDTH - 1)
            ny = random.randint(0, HEIGHT - 1)
            g = random.randint(20, 100)
            self.noise_surf.set_at((nx, ny), (g, g, g))

        self.scanline_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for y in range(0, HEIGHT, 3):
            pygame.draw.line(self.scanline_surf, (0, 0, 0, 25), (0, y), (WIDTH, y))

        self.sounds = {}
        self._sound_triggers_fired = set()
        try:
            self._generate_sounds()
        except Exception:
            pass

    def _mk_sound(self, wave, vol=0.25):
        wave = np.clip(wave * vol, -1, 1)
        s = (wave * 32767).astype(np.int16)
        return pygame.sndarray.make_sound(np.column_stack((s, s)))

    def _envelope(self, n, attack=0.01, release=0.05):
        sr = 44100
        e = np.ones(n)
        aa = min(int(attack * sr), n - 1)
        rr = min(int(release * sr), n - 1)
        if aa > 0:
            e[:aa] = np.linspace(0, 1, aa)
        if rr > 0:
            e[-rr:] = np.linspace(1, 0, rr)
        return e

    def _generate_sounds(self):
        sr = 44100

        n = int(sr * 0.06)
        t = np.linspace(0, 0.06, n, False)
        self.sounds['boot_beep'] = self._mk_sound(np.sin(2 * np.pi * 600 * t) * self._envelope(n, 0.005, 0.03), 0.12)

        n = int(sr * 0.1)
        t = np.linspace(0, 0.1, n, False)
        h = n // 2
        w = np.zeros(n)
        w[:h] = np.sin(2 * np.pi * 800 * t[:h])
        w[h:] = np.sin(2 * np.pi * 1100 * t[h:])
        self.sounds['ok_beep'] = self._mk_sound(w * self._envelope(n, 0.005, 0.04), 0.15)

        n = int(sr * 0.25)
        t = np.linspace(0, 0.25, n, False)
        w = np.sin(2 * np.pi * 200 * t) * (0.5 + 0.5 * np.sin(2 * np.pi * 8 * t))
        self.sounds['warning'] = self._mk_sound(w * self._envelope(n, 0.01, 0.1), 0.2)

        n = int(sr * 3)
        t = np.linspace(0, 3, n, False)
        w = np.sin(2 * np.pi * 55 * t) * 0.4 + np.sin(2 * np.pi * 110 * t) * 0.2
        w += np.random.uniform(-0.05, 0.05, n)
        self.sounds['hum'] = self._mk_sound(w * self._envelope(n, 0.3, 0.5), 0.08)

        n = int(sr * 0.3)
        w = np.random.uniform(-1, 1, n)
        t = np.linspace(0, 0.3, n, False)
        w += np.sin(2 * np.pi * 150 * t) * 0.3
        self.sounds['glitch'] = self._mk_sound(w * self._envelope(n, 0.005, 0.15), 0.2)

        n = int(sr * 0.4)
        f = np.linspace(900, 200, n)
        w = np.sin(2 * np.pi * np.cumsum(f / sr))
        self.sounds['alarm'] = self._mk_sound(w * self._envelope(n, 0.01, 0.15), 0.18)

        n = int(sr * 0.08)
        w = np.random.uniform(-1, 1, n) * self._envelope(n, 0.002, 0.04)
        self.sounds['crackle'] = self._mk_sound(w, 0.1)

        n = int(sr * 0.15)
        t = np.linspace(0, 0.15, n, False)
        w = np.sin(2 * np.pi * 80 * t) + np.random.uniform(-0.6, 0.6, n)
        self.sounds['flash_hit'] = self._mk_sound(w * self._envelope(n, 0.002, 0.1), 0.3)

        n = int(sr * 0.6)
        t = np.linspace(0, 0.6, n, False)
        f = np.linspace(120, 35, n)
        w = np.sin(2 * np.pi * np.cumsum(f / sr)) * 0.8
        w += np.sin(2 * np.pi * 60 * t) * 0.4
        w += np.random.uniform(-0.1, 0.1, n)
        self.sounds['run_impact'] = self._mk_sound(w * self._envelope(n, 0.005, 0.3), 0.35)

        n = int(sr * 0.15)
        t = np.linspace(0, 0.15, n, False)
        w = np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 466 * t)
        self.sounds['error_beep'] = self._mk_sound(w * self._envelope(n, 0.005, 0.06), 0.15)

    def _play(self, name):
        """Play a sound if it exists."""
        if name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass

    def _play_once(self, key, name):
        """Play a sound only once (keyed by a unique identifier)."""
        if key not in self._sound_triggers_fired:
            self._sound_triggers_fired.add(key)
            self._play(name)

    def start(self):
        self.start_time = time.time()

    def _glitch_text(self, text, intensity):
        out = list(text)
        for i in range(len(out)):
            if random.random() < intensity:
                up = out[i].upper()
                if up in self.gmap:
                    out[i] = self.gmap[up]
                elif out[i].isalpha():
                    out[i] = random.choice('!@#$%^*<>?/\\|{}')
        return ''.join(out)

    def _typewriter(self, full, trigger, elapsed):
        dt = elapsed - trigger
        if dt < 0:
            return ""
        n = int(dt / self.char_speed)
        return full[:min(n, len(full))]

    def update(self, dt):
        if self.start_time is None:
            self.start()
        el = time.time() - self.start_time

        if el < self.PHASE1_START:
            self.phase = 0
        elif el < self.PHASE2_START:
            self.phase = 1
        else:
            self.phase = 2

        self._play_once('hum', 'hum')

        for i, (trigger, full) in enumerate(self.boot_lines):
            if full == "":
                continue
            if el >= trigger:
                if "OK" in full:
                    self._play_once(f'boot_{i}', 'ok_beep')
                elif "UNSTABLE" in full:
                    self._play_once(f'boot_{i}', 'warning')
                else:
                    self._play_once(f'boot_{i}', 'boot_beep')

        if el >= self.PHASE1_START:
            self._play_once('phase1_start', 'glitch')

        for i, (trigger, full) in enumerate(self.corrupt_lines):
            if el >= trigger:
                if "SIGNAL LOST" in full:
                    self._play_once(f'corrupt_{i}', 'alarm')
                elif "ERR0R" in full:
                    self._play_once(f'corrupt_{i}', 'error_beep')
                else:
                    self._play_once(f'corrupt_{i}', 'crackle')

        if self.phase == 1 and random.random() < 0.02:
            self._play('crackle')

        if el >= self.BLACKOUT_TIME:
            self._play_once('flash', 'flash_hit')
        if el >= self.RUN_APPEAR:
            self._play_once('run_slam', 'run_impact')

        if 2.5 < el < 3.2:
            self.loading_bar_progress = min(1.0, (el - 2.5) / 0.7)

        if self.phase == 1:
            phase1_dur = self.PHASE2_START - self.PHASE1_START
            self.corruption_intensity = min(1.0, (el - self.PHASE1_START) / phase1_dur)
        elif self.phase == 0:
            self.corruption_intensity = 0.0

        if el > self.next_flicker:
            self.flicker_dur = random.uniform(0.02, 0.08)
            self.next_flicker = el + (random.uniform(0.1, 0.4) if self.phase == 1 else random.uniform(0.5, 1.5))

        if self.phase == 1:
            m = int(self.corruption_intensity * 8)
            self.shake_x = random.randint(-m, m)
            self.shake_y = random.randint(-m, m)
        else:
            self.shake_x = self.shake_y = 0

        if self.phase == 1 and random.random() < self.corruption_intensity * 0.6:
            self.glitch_slices = [
                (random.randint(0, HEIGHT), random.randint(2, 15), random.randint(-30, 30))
                for _ in range(random.randint(1, 5))
            ]
        elif random.random() < 0.3:
            self.glitch_slices = []

        if el >= self.TRANSITION:
            self.finished = True

    def draw(self, surface):
        if self.start_time is None:
            return
        el = time.time() - self.start_time
        self.surf.fill((0, 0, 0))

        if self.phase == 0:
            self._draw_boot(el)
        elif self.phase == 1:
            self._draw_corrupt(el)
        elif self.phase == 2:
            self._draw_run(el)

        self.surf.blit(self.scanline_surf, (0, 0))

        if self.flicker_dur > 0:
            fl = pygame.Surface((WIDTH, HEIGHT))
            fl.fill((0, 0, 0))
            fl.set_alpha(random.randint(40, 120))
            self.surf.blit(fl, (0, 0))
            self.flicker_dur -= 1 / 60

        for gy, gh, gx in self.glitch_slices:
            if 0 < gy < HEIGHT - gh:
                strip = self.surf.subsurface((0, gy, WIDTH, gh)).copy()
                self.surf.blit(strip, (gx, gy))

        surface.fill((0, 0, 0))
        surface.blit(self.surf, (self.shake_x, self.shake_y))

    def _draw_boot(self, el):
        """Phase 0: Terminal boot text + gap with blinking cursor."""
        y = 150
        pygame.draw.rect(self.surf, (0, 40, 0), (40, 100, WIDTH - 80, HEIGHT - 200), 1)
        last_col = (0, 255, 200)
        for _, (trigger, full) in enumerate(self.boot_lines):
            if el < trigger:
                break
            if full == "":
                self._draw_bar(y + 5)
                y += 35
                continue
            shown = self._typewriter(full, trigger, el)
            if shown:
                if "UNSTABLE" in full:
                    col = (255, 200, 0)
                elif "OK" in full:
                    col = (0, 255, 100)
                else:
                    col = (0, 255, 200)
                last_col = col
                ts = self.mono_font.render("> " + shown, True, col)
                self.surf.blit(ts, (60, y))
                if len(shown) < len(full) or int(el * 4) % 2 == 0:
                    cx = 60 + ts.get_width() + 2
                    pygame.draw.rect(self.surf, col, (cx, y, 12, 22))
            y += 35

        if el > 3.2:
            if int(el * 3) % 2 == 0:
                pygame.draw.rect(self.surf, last_col, (72, y, 12, 22))

        gs = pygame.Surface((WIDTH, 60), pygame.SRCALPHA)
        gs.fill((0, 80, 40, 30))
        self.surf.blit(gs, (0, HEIGHT - 60))

    def _draw_bar(self, y):
        bw, bh, bx = 400, 16, 80
        pygame.draw.rect(self.surf, (0, 150, 100), (bx, y, bw, bh), 1)
        fw = int(bw * self.loading_bar_progress)
        if fw > 0:
            for px in range(fw):
                r = px / bw
                pygame.draw.line(
                    self.surf,
                    (int(r * 50), int(200 + r * 55), int(100 - r * 50)),
                    (bx + 1 + px, y + 1),
                    (bx + 1 + px, y + bh - 2),
                )
        pct = int(self.loading_bar_progress * 100)
        self.surf.blit(self.mono_sm.render(f" [{pct}%]", True, (0, 255, 150)), (bx + bw + 10, y - 2))

    def _draw_corrupt(self, el):
        """Phase 1: Corruption with glitchy text."""
        ci = self.corruption_intensity

        y = 150
        for _, (_, full) in enumerate(self.boot_lines):
            if full == "":
                y += 35
                continue
            corrupted = self._glitch_text(full, ci * 0.5)
            c_val = max(0, int(255 * (1 - ci)))
            col = (0, c_val, max(0, int(200 * (1 - ci))))
            if c_val > 20:
                ts = self.mono_font.render("> " + corrupted, True, col)
                jx = random.randint(-int(ci * 5), int(ci * 5))
                self.surf.blit(ts, (60 + jx, y))
            y += 35

        y = 340
        for _, (trigger, full) in enumerate(self.corrupt_lines):
            if el < trigger:
                break
            shown = self._typewriter(full, trigger, el)
            if shown:
                corrupted = self._glitch_text(shown, ci * 0.3)
                if "ERR0R" in full:
                    col = (255, 50, 50)
                elif "watching" in full or "don't stop" in full:
                    col = (255, 0, 80)
                else:
                    col = (255, max(0, int(200 - ci * 200)), 0)
                jx = random.randint(-int(ci * 10), int(ci * 10))
                jy = random.randint(-int(ci * 4), int(ci * 4))
                ts = self.mono_font.render("> " + corrupted, True, col)
                self.surf.blit(ts, (60 + jx, y + jy))
                if ci > 0.4 and random.random() < 0.5:
                    gc = (col[0] // 3, col[1] // 3, col[2] // 3)
                    gs = self.mono_font.render("> " + corrupted, True, gc)
                    self.surf.blit(gs, (60 + jx + random.randint(-20, 20), y + jy + random.randint(-5, 5)))
            y += 35

        if el > self.PHASE2_START - 1.2:
            fade_frac = min(1.0, (el - (self.PHASE2_START - 1.2)) / 1.2)
            dark = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            dark.fill((0, 0, 0, int(200 * fade_frac)))
            self.surf.blit(dark, (0, 0))

        if ci > 0.3:
            nc = self.noise_surf.copy()
            nc.set_alpha(int(ci * 60))
            self.surf.blit(nc, (0, 0))

        if ci > 0.8 and random.random() < 0.3:
            fl = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fl.fill((255, 0, 0, int(30 * ci)))
            self.surf.blit(fl, (0, 0))

    def _draw_run(self, el):
        """Phase 2: Blackout then RUN. with glow."""
        dt_black = el - self.BLACKOUT_TIME

        if dt_black < 0.15:
            alpha = int(255 * (1 - dt_black / 0.15))
            fl = pygame.Surface((WIDTH, HEIGHT))
            fl.fill((255, 255, 255))
            fl.set_alpha(alpha)
            self.surf.blit(fl, (0, 0))
            return

        dt_run = el - self.RUN_APPEAR
        if dt_run < 0:
            return

        pulse = abs(math.sin(dt_run * 4)) * 0.3 + 0.7
        glitch = random.random() < 0.08
        text = "RUN."
        if glitch:
            text = random.choice(["RUN.", "RUN_", "R#N.", "RUN!", "R0N."])

        for glow_col, off in [((0, 60, 60), 8), ((0, 120, 120), 4), ((0, 200, 200), 2)]:
            sc = tuple(int(c * pulse) for c in glow_col)
            gs = self.run_font.render(text, True, sc)
            gr = gs.get_rect(center=(WIDTH // 2 + random.randint(-1, 1), HEIGHT // 2 + random.randint(-1, 1)))
            for dx in range(-off, off + 1, max(1, off // 2)):
                for dy in range(-off, off + 1, max(1, off // 2)):
                    self.surf.blit(gs, (gr.x + dx, gr.y + dy))

        mc = (0, int(255 * pulse), int(255 * pulse))
        ms = self.run_font.render(text, True, mc)
        jx = random.randint(-1, 1) if glitch else 0
        jy = random.randint(-2, 2) if glitch else 0
        mr = ms.get_rect(center=(WIDTH // 2 + jx, HEIGHT // 2 + jy))
        self.surf.blit(ms, mr)

        if pulse > 0.9:
            ws = self.run_font.render(text, True, (255, 255, 255))
            ws.set_alpha(int((pulse - 0.9) * 10 * 80))
            self.surf.blit(ws, ws.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        if glitch:
            sy = HEIGHT // 2 + random.randint(-30, 30)
            sh = random.randint(3, 12)
            if 0 < sy < HEIGHT - sh:
                strip = self.surf.subsurface((0, sy, WIDTH, sh)).copy()
                self.surf.blit(strip, (random.randint(-15, 15), sy))
