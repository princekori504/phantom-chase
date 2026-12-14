# PHANTOM CHASE: Neural Hunter — Infinite Runner Edition

A cyberpunk endless runner built with **Pygame (`pygame-ce`)** and **NumPy**, featuring procedural SFX & synthwave/chase music, a parallax day/night cityscape, an upgrade shop, and an adaptive Q-learning enemy chaser.

---

## Controls

| Key | Action |
| --- | --- |
| `SPACE` / `W` / `↑` | Jump (hold for higher jump; includes 6-frame coyote time & jump buffer) |
| `→` / `D` | Sprint (`1.5x` speed) |
| `F` | Shoot fireball backward to stun the Phantom (requires **Neural Blaster**, or auto-unlocks at `3000` distance) |
| `LSHIFT` / `RSHIFT` | Invincible dash burst (requires **Phase Dash**) |
| `SPACE` (in mid-air) | Double Jump (requires **Anti-Grav Boots**) |
| `ESC` | Pause / Resume (or return to menu from Shop / Guide) |
| `M` | Toggle sound effects & music on/off |
| `ENTER` / `SPACE` / `ESC` | Skip boot intro screen |

---

## Game Rules & Mechanics

### Core Objective
- You control a cybernetic runner moving continuously forward through an infinite procedural city.
- **The Phantom** chases you from behind. Stay ahead, avoid threats, collect coins, and survive as long as possible.
- You start with **200 HP** (expandable via Reinforced Armor). Reaching **0 HP** or falling off the bottom of the screen ends the run.
- **Continue System:** Up to **2 continues** per run for **100 coins** each, with a **10-second** countdown timer.

### Enemy AI — The Phantom
- Powered by an online tabular **Q-Learning agent** (`ai/q_learning.py`) that adapts its chase actions (`chase`, `jump`, `sprint`, `slow_down`, `use_ability`) in real time.
- Cycles through special abilities as difficulty scales:
  - **Stealth Mode** — Turns nearly invisible and can fire projectiles.
  - **Rage Burst** — Gains `2.5x` speed for 4 seconds.
  - **Shield Break** (difficulty > 3) — Nullifies your active shield.
  - **Phase Shift** (difficulty > 5) — Passes through elevated platforms and barriers.
- Hit the Phantom with a fireball (`F`) to **stun it for ~1.5 seconds** (`90` frames) and cancel its active ability.

### Timed Threats
- **Cyber Gun (activates at 30s):** Tracks your vertical position on the right edge of the screen and fires if you go too long without taking damage (`20s` threshold at difficulty 0, scaling down to `10s`).
- **Heli Bomber (activates at 60s):** Flies overhead and drops timed blast bombs along your path every `20s` (scaling down to `10s`).

### Power-Ups & Obstacles
- **Shield (Blue):** Absorbs damage for 10 seconds.
- **Speed (Yellow):** `1.5x` speed boost for 8 seconds.
- **Magnet (Pink):** Pulls nearby coins toward you for 12 seconds.
- **Wall (`barrier`):** Solid cyan block that blocks both you and the Phantom (jump over or land on top).

### Scoring
- Live Score: `(int(distance / 10) + coins * 100) × multiplier` (`2x` if **Score Multiplier** is owned).
- Game Over Bonus: `+500` points per unspent session coin.

### Shop Items
- **Abilities & Upgrades:** Neural Blaster (`50`), Phase Dash (`100`), Coin Magnet+ (`100`), Anti-Grav Boots (`150`), Score Multiplier (`200`), Reinforced Armor (`75`, stackable `+25` max HP), Revival Potion (`120`).
- **Skins:** Neon Pink (`300`), Toxic Green (`300`), Crimson Red (`400`), Ice Blue (`400`), Shadow Purple (`500`), Golden Elite (`800`).

---

## Project Structure

```text
phantom_chase/
├── main.py                # Application entry point
├── requirements.txt       # Python dependencies
├── .gitignore             # Excludes .venv, caches, and local save file
├── .vscode/
│   ├── launch.json        # F5 debug/run configuration
│   └── settings.json      # VS Code Python interpreter config
├── config/
│   └── settings.py        # Display, colors, physics, states, and constants
├── audio/
│   └── sound_manager.py   # Procedural SFX and looping menu/game music
├── engine/
│   ├── camera.py          # Forward-scrolling camera and screen shake
│   ├── particles.py       # Particle emitter system
│   └── background.py      # Parallax skyline and day/night cycle
├── world/
│   ├── objects.py         # Platform, Coin, PowerUp, Obstacle
│   └── generator.py       # Infinite chunk generator
├── ai/
│   └── q_learning.py      # Tabular Q-learning chase agent
├── entities/
│   ├── projectiles.py     # Fireball projectile
│   ├── player.py          # Player controller and renderer
│   ├── chaser.py          # ChaserEnemy (The Phantom)
│   ├── cyber_gun.py       # CyberGun turret
│   └── heli_bomber.py     # HeliBomb and HeliBomber
├── ui/
│   ├── boot_screen.py     # Cinematic terminal boot intro
│   ├── menu.py            # Main & pause menus
│   ├── hud.py             # In-game HUD and coin icon
│   └── screens.py         # Shop, Guide, Continue, Countdown, Game Over
└── core/
    ├── save_manager.py    # JSON save/load persistence
    └── game.py            # Main Game state machine and loop
```

---

## Setup & Running in VS Code

1. **Clone the repository** and open the `phantom_chase` folder in VS Code (`File -> Open Folder...`).
2. **Create a virtual environment and install dependencies** (in VS Code integrated terminal):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. **Run the game**:
   - Press **F5** (uses `.vscode/launch.json` -> **Run Phantom Chase**), or
   - Run directly in the terminal:
     ```powershell
     .\.venv\Scripts\python.exe main.py
     ```
