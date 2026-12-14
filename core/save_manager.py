"""JSON persistence helpers for high score, total coins, and unlocked abilities."""

import json
import os

from config.settings import SAVE_FILE


def delete_save():
    """Delete the save file (only used for corruption recovery)."""
    try:
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)
    except Exception:
        pass


def load_save():
    """Load persistent save data from file."""
    try:
        if os.path.exists(SAVE_FILE):
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception:
        pass
    return {}


def save_progress(high_score, total_coins, owned_abilities):
    """Persist stats to file."""
    try:
        data = {
            'high_score': high_score,
            'total_coins': total_coins,
            'abilities': owned_abilities,
        }
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f)
    except Exception:
        pass
