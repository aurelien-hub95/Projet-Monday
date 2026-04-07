"""
main.py v2 - Point d'entree Eco-Defenseurs vs Pollueurs
"""
import pygame
import sys
from constants import WIN_W, WIN_H, FPS
from game import Game
from renderer import Renderer


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Eco-Defenseurs vs Pollueurs")
    clock = pygame.time.Clock()

    game     = Game()
    renderer = Renderer(screen)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                if not game.handle_event(event, renderer):
                    running = False

        game.update()
        renderer.draw(game)
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
