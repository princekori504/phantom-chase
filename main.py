"""Entry point for PHANTOM CHASE: Neural Hunter — Infinite Runner Edition."""

import pygame

from config.settings import CAPTION, HEIGHT, WIDTH
from core.game import Game


def main():
    try:
        pygame.mixer.pre_init(44100, -16, 2, 512)
    except Exception:
        pass
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(CAPTION)
    clock = pygame.time.Clock()

    game = Game(screen, clock)
    game.run()


if __name__ == "__main__":
    main()
