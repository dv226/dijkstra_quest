
# main.py — Dijkstra Quest

import pygame
import sys

from constants import SCREEN_W, SCREEN_H, FPS
from game_state import GameState
from renderer import Renderer


def main():
    pygame.init()
    pygame.display.set_caption('Dijkstra Quest — Việt hóa')
    screen = pygame.display.set_mode((SCREEN_W, SCREEN_H))
    clock = pygame.time.Clock()

    gs = GameState()
    renderer = Renderer(screen)

    while True:
        dt = clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            gs.handle_event(event)
        gs.update(dt)
        renderer.draw(gs)
        pygame.display.flip()


if __name__ == '__main__':
    main()
