"""Procedural sound effects and synthwave/chase music generator."""

import numpy as np
import pygame


class SoundManager:
    """Generates and plays procedural SFX and looping background music tracks."""

    def __init__(self):
        self.enabled = True
        self.sounds = {}
        self.menu_music = None
        self.game_music = None
        self.music_channel = None
        self._current_track = None
        try:
            self._gen()
            self._generate_music()
        except Exception:
            self.enabled = False

    def _mk(self, w, v=0.25):
        w = np.clip(w * v, -1, 1)
        s = (w * 32767).astype(np.int16)
        return pygame.sndarray.make_sound(np.column_stack((s, s)))

    def _ev(self, n, a=0.01, r=0.05):
        sr = 44100
        e = np.ones(n)
        aa = min(int(a * sr), n - 1)
        rr = min(int(r * sr), n - 1)
        if aa > 0:
            e[:aa] = np.linspace(0, 1, aa)
        if rr > 0:
            e[-rr:] = np.linspace(1, 0, rr)
        return e

    def _gen(self):
        sr = 44100
        n = int(sr * 0.12)
        f = np.linspace(400, 900, n)
        self.sounds['jump'] = self._mk(np.sin(2 * np.pi * np.cumsum(f / sr)) * self._ev(n))

        n = int(sr * 0.08)
        t = np.linspace(0, 0.08, n, False)
        self.sounds['land'] = self._mk(np.sin(2 * np.pi * 80 * t) * self._ev(n, r=0.06), 0.15)

        n = int(sr * 0.18)
        h = n // 2
        t = np.linspace(0, 0.18, n, False)
        w = np.zeros(n)
        w[:h] = np.sin(2 * np.pi * 880 * t[:h])
        w[h:] = np.sin(2 * np.pi * 1320 * t[h:])
        self.sounds['coin'] = self._mk(w * self._ev(n), 0.2)

        n = int(sr * 0.2)
        f = np.linspace(1200, 200, n)
        self.sounds['shoot'] = self._mk(np.sin(2 * np.pi * np.cumsum(f / sr)) * self._ev(n), 0.2)

        n = int(sr * 0.25)
        t = np.linspace(0, 0.25, n, False)
        self.sounds['damage'] = self._mk(
            (np.sin(2 * np.pi * 120 * t) + np.random.uniform(-0.3, 0.3, n)) * self._ev(n), 0.25
        )

        n = int(sr * 0.15)
        t = np.linspace(0, 0.15, n, False)
        self.sounds['enemy_hit'] = self._mk(
            (np.sin(2 * np.pi * 300 * t) * 0.6 + np.random.uniform(-0.4, 0.4, n)) * self._ev(n), 0.2
        )

        n = int(sr * 0.2)
        self.sounds['dash'] = self._mk(
            np.convolve(np.random.uniform(-1, 1, n), np.ones(20) / 20, 'same') * self._ev(n, 0.02, 0.15),
            0.25,
        )

        parts = []
        for freq in [523, 659, 784, 1047]:
            nn = int(sr * 0.1)
            t = np.linspace(0, 0.1, nn, False)
            parts.append(np.sin(2 * np.pi * freq * t) * self._ev(nn))
        self.sounds['level_up'] = self._mk(np.concatenate(parts), 0.25)

        n = int(sr * 0.5)
        f = np.linspace(500, 80, n)
        self.sounds['death'] = self._mk(np.sin(2 * np.pi * np.cumsum(f / sr)) * self._ev(n, r=0.3), 0.3)

        n = int(sr * 0.05)
        t = np.linspace(0, 0.05, n, False)
        self.sounds['click'] = self._mk(np.sin(2 * np.pi * 1000 * t) * self._ev(n), 0.15)

        n = int(sr * 0.3)
        f = np.linspace(600, 1800, n)
        self.sounds['powerup'] = self._mk(np.sin(2 * np.pi * np.cumsum(f / sr)) * self._ev(n, r=0.2), 0.2)

        n = int(sr * 0.1)
        t = np.linspace(0, 0.1, n, False)
        self.sounds['double_jump'] = self._mk(np.sin(2 * np.pi * 600 * t) * self._ev(n), 0.2)

        # Countdown beep sounds
        n = int(sr * 0.15)
        t = np.linspace(0, 0.15, n, False)
        self.sounds['beep_high'] = self._mk(np.sin(2 * np.pi * 880 * t) * self._ev(n, a=0.005, r=0.08), 0.35)

        n = int(sr * 0.25)
        t = np.linspace(0, 0.25, n, False)
        w = np.sin(2 * np.pi * 1200 * t) + 0.5 * np.sin(2 * np.pi * 1800 * t)
        self.sounds['beep_go'] = self._mk(w * self._ev(n, a=0.005, r=0.12), 0.4)

        # Static/noise click for menu buttons — soft, subtle crackle
        n = int(sr * 0.05)
        t_sc = np.linspace(0, 0.05, n, False)
        tone = np.sin(2 * np.pi * 600 * t_sc) * 0.3
        noise = np.random.uniform(-1, 1, n) * 0.15
        static = (tone + noise) * self._ev(n, a=0.002, r=0.03)
        self.sounds['static_click'] = self._mk(static, 0.08)

    def _generate_music(self):
        """Generate procedural music tracks for menu and gameplay."""
        self._generate_menu_music()
        self._generate_game_music()

    def _generate_menu_music(self):
        """Ambient synthwave loop for menu screens (~16 seconds)."""
        sr = 44100
        bpm = 120
        beat = 60.0 / bpm
        bar = beat * 4
        total_bars = 8
        total_len = int(sr * bar * total_bars)
        bar_samples = int(sr * bar)

        chords = [
            (110.00, 130.81, 164.81),  # Am
            (87.31, 110.00, 130.81),   # F
            (130.81, 164.81, 196.00),  # C
            (98.00, 123.47, 146.83),   # G
        ]
        bass_roots = [55.0, 43.65, 65.41, 49.0]
        mix = np.zeros(total_len)

        for ci in range(4):
            s0 = ci * 2 * bar_samples
            s1 = min(s0 + 2 * bar_samples, total_len)
            slen = s1 - s0
            seg_t = np.linspace(0, 2 * bar, slen, False)
            root, third, fifth = chords[ci]
            bass_f = bass_roots[ci]

            bass = np.sin(2 * np.pi * bass_f * seg_t) * 0.50
            bass += np.sin(2 * np.pi * bass_f * 2 * seg_t) * 0.16

            pad = np.zeros(slen)
            for note in (root, third, fifth):
                for detune in (-0.4, 0.0, 0.4):
                    f = note + detune
                    pad += np.sin(2 * np.pi * f * seg_t) * 0.06
                    pad += np.sin(2 * np.pi * f * 2 * seg_t) * 0.03

            arp_notes = [root * 2, third * 2, fifth * 2, root * 4]
            sixteenth = beat / 4
            arp = np.zeros(slen)
            for i in range(int(2 * bar / sixteenth)):
                a_s = int(i * sixteenth * sr)
                a_e = min(a_s + int(sixteenth * sr * 0.7), slen)
                if a_s >= slen:
                    break
                note = arp_notes[i % len(arp_notes)]
                a_len = a_e - a_s
                a_t = np.linspace(0, sixteenth * 0.7, a_len, False)
                arp[a_s:a_e] += np.sin(2 * np.pi * note * a_t) * np.exp(-a_t * 14) * 0.20

            mix[s0:s1] += bass + pad + arp

        kick_interval = int(beat * sr)
        for i in range(total_bars * 4):
            pos = i * kick_interval
            k_len = min(int(sr * 0.12), total_len - pos)
            if k_len <= 0:
                break
            kt = np.linspace(0, 0.12, k_len, False)
            kick = np.sin(2 * np.pi * np.cumsum(np.linspace(160, 38, k_len) / sr)) * np.exp(-kt * 28) * 0.44
            mix[pos:pos + k_len] += kick

        eighth = int(beat * sr // 2)
        for i in range(total_bars * 8):
            pos = i * eighth
            hh_len = min(int(sr * 0.035), total_len - pos)
            if hh_len <= 0:
                break
            hh = np.random.uniform(-1, 1, hh_len) * np.exp(-np.linspace(0, 1, hh_len) * 22) * 0.10
            mix[pos:pos + hh_len] += hh

        for i in range(total_bars):
            for bo in (1, 3):
                pos = int((i * 4 + bo) * beat * sr)
                sn_len = min(int(sr * 0.1), total_len - pos)
                if sn_len <= 0:
                    break
                sn_t = np.linspace(0, 0.1, sn_len, False)
                snare = np.sin(2 * np.pi * 200 * sn_t) * 0.5 + np.random.uniform(-1, 1, sn_len) * 0.5
                mix[pos:pos + sn_len] += snare * np.exp(-sn_t * 30) * 0.20

        fade = int(sr * 0.15)
        mix[:fade] *= np.linspace(0, 1, fade)
        mix[-fade:] *= np.linspace(1, 0, fade)
        mix = np.clip(mix, -1, 1)
        s = (mix * 32767 * 1.0).astype(np.int16)
        self.menu_music = pygame.sndarray.make_sound(np.column_stack((s, s)))

    def _generate_game_music(self):
        """High-energy chase track — Pump-It / Misirlou inspired.

        150 BPM, Phrygian dominant scale riffs, heavy four-on-the-floor
        kicks, driving 16th hi-hats, aggressive bass, and synth stabs.
        ~12 seconds seamless loop.
        """
        sr = 44100
        bpm = 150
        beat = 60.0 / bpm
        bar = beat * 4
        total_bars = 8
        total_len = int(sr * bar * total_bars)
        bar_samples = int(sr * bar)

        # Phrygian dominant scale from E (the Misirlou scale)
        # E4, F4, G#4, A4, B4, C5, D5, E5
        SCALE = [329.63, 349.23, 415.30, 440.00, 493.88, 523.25, 587.33, 659.25]
        # Bass roots for 4 chord sections (2 bars each): Em, F, Am, Bdim
        BASS = [82.41, 87.31, 110.00, 123.47]
        # Chord tones for stabs
        STAB_CHORDS = [
            (164.81, 207.65, 246.94),  # Em: E3, G#3, B3
            (87.31, 110.00, 130.81),   # F: F2, A2, C3
            (110.00, 138.59, 164.81),  # Am: A2, C#3, E3
            (123.47, 146.83, 185.00),  # B: B2, D3, F#3
        ]

        mix = np.zeros(total_len)

        # === RAPID MISIRLOU-STYLE RIFF ===
        sixteenth = beat / 4
        riff_pattern = [
            0, 1, 2, 3, 4, 5, 6, 7,  # ascending run
            7, 6, 5, 4, 3, 2, 1, 0,  # descending run
        ]
        riff_pattern2 = [
            0, 7, 0, 7, 0, 5, 3, 1,  # octave jumps
            2, 3, 4, 5, 7, 5, 3, 0,  # mixed
        ]
        for bar_i in range(total_bars):
            pattern = riff_pattern if bar_i % 2 == 0 else riff_pattern2
            for ni in range(16):
                pos = int((bar_i * 16 + ni) * sixteenth * sr)
                n_len = min(int(sixteenth * sr * 0.75), total_len - pos)
                if n_len <= 0:
                    break
                freq = SCALE[pattern[ni]]
                n_t = np.linspace(0, sixteenth * 0.75, n_len, False)
                env = np.exp(-n_t * 16) * 0.85 + 0.15
                env *= np.clip(np.linspace(1, 0, n_len) * 3, 0, 1)
                tone = np.sin(2 * np.pi * freq * n_t) * 0.6
                tone += np.sin(2 * np.pi * freq * 2 * n_t) * 0.2
                tone += np.sin(2 * np.pi * freq * 3 * n_t) * 0.08
                mix[pos:pos + n_len] += tone * env * 0.26

        # === HEAVY BASS ===
        for ci in range(4):
            s0 = ci * 2 * bar_samples
            s1 = min(s0 + 2 * bar_samples, total_len)
            slen = s1 - s0
            bf = BASS[ci]
            eighth_s = int(beat * sr / 2)
            bass_seg = np.zeros(slen)
            for i in range(int(2 * bar / (beat / 2))):
                bp = int(i * eighth_s)
                b_len = min(int(eighth_s * 0.8), slen - bp)
                if b_len <= 0:
                    break
                b_t = np.linspace(0, beat / 2 * 0.8, b_len, False)
                b_env = np.exp(-b_t * 8)
                bass_seg[bp:bp + b_len] += np.sin(2 * np.pi * bf * b_t) * b_env * 0.60
                bass_seg[bp:bp + b_len] += np.sin(2 * np.pi * bf * 2 * b_t) * b_env * 0.24
            mix[s0:s1] += bass_seg

        # === CHORD STABS (on beats 1 and 3 of every other bar) ===
        for ci in range(4):
            for bar_off in range(2):
                bar_idx = ci * 2 + bar_off
                if bar_off % 2 == 1:
                    continue
                for beat_i in (0, 2):
                    pos = int((bar_idx * 4 + beat_i) * beat * sr)
                    st_len = min(int(sr * 0.15), total_len - pos)
                    if st_len <= 0:
                        break
                    st_t = np.linspace(0, 0.15, st_len, False)
                    stab = np.zeros(st_len)
                    for cf in STAB_CHORDS[ci]:
                        stab += np.sin(2 * np.pi * cf * st_t)
                        stab += np.sin(2 * np.pi * cf * 2 * st_t) * 0.3
                    stab *= np.exp(-st_t * 18) * 0.12
                    mix[pos:pos + st_len] += stab

        # === FOUR-ON-THE-FLOOR KICK (heavy) ===
        kick_interval = int(beat * sr)
        for i in range(total_bars * 4):
            pos = i * kick_interval
            k_len = min(int(sr * 0.1), total_len - pos)
            if k_len <= 0:
                break
            kt = np.linspace(0, 0.1, k_len, False)
            k_freq = np.linspace(180, 35, k_len)
            kick = np.sin(2 * np.pi * np.cumsum(k_freq / sr)) * np.exp(-kt * 25) * 0.60
            mix[pos:pos + k_len] += kick

        # === SNARE (beats 2 and 4, punchy) ===
        for i in range(total_bars):
            for bo in (1, 3):
                pos = int((i * 4 + bo) * beat * sr)
                sn_len = min(int(sr * 0.08), total_len - pos)
                if sn_len <= 0:
                    break
                sn_t = np.linspace(0, 0.08, sn_len, False)
                snare = np.sin(2 * np.pi * 250 * sn_t) * 0.4 + np.random.uniform(-1, 1, sn_len) * 0.6
                snare *= np.exp(-sn_t * 35) * 0.32
                mix[pos:pos + sn_len] += snare

        # === 16TH-NOTE HI-HATS (driving) ===
        sixteenth_s = int(sixteenth * sr)
        for i in range(total_bars * 16):
            pos = i * sixteenth_s
            hh_len = min(int(sr * 0.025), total_len - pos)
            if hh_len <= 0:
                break
            accent = 0.16 if i % 4 == 0 else 0.08
            hh = np.random.uniform(-1, 1, hh_len) * np.exp(-np.linspace(0, 1, hh_len) * 30) * accent
            mix[pos:pos + hh_len] += hh

        # === Crossfade for seamless looping ===
        fade = int(sr * 0.1)
        mix[:fade] *= np.linspace(0, 1, fade)
        mix[-fade:] *= np.linspace(1, 0, fade)

        mix = np.clip(mix, -1, 1)
        s = (mix * 32767 * 1.0).astype(np.int16)
        self.game_music = pygame.sndarray.make_sound(np.column_stack((s, s)))

    def play_music(self, track='menu'):
        """Start looping background music. track = 'menu' or 'game'."""
        if not self.enabled:
            return
        self.stop_music()
        snd = self.menu_music if track == 'menu' else self.game_music
        if snd:
            self.music_channel = snd.play(loops=-1)
            self._current_track = track

    def stop_music(self):
        """Stop background music."""
        if self.music_channel:
            self.music_channel.stop()
            self.music_channel = None
        self._current_track = None

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()

    def toggle(self):
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop_music()
        elif self._current_track:
            self.play_music(self._current_track)
