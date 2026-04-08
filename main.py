"""
<<<<<<< HEAD
╔══════════════════════════════════════════════════════════════╗
║         ÉCO-DÉFENSEURS vs POLLUEURS                          ║
║         Inspiré de Plants vs Zombies - Thème Écologie        ║
╚══════════════════════════════════════════════════════════════╝
Lancement : python main.py
"""

import tkinter as tk
from game_engine import GameEngine
from screens import MenuScreen


def main():
    root = tk.Tk()
    root.title("🌿 Éco-Défenseurs vs Pollueurs 🏭")
    root.resizable(False, False)
    root.configure(bg="#1a2e1a")

    # Centre la fenêtre
    w, h = 1200, 700
    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    app = GameEngine(root)
    app.show_menu()
    root.mainloop()
=======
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
>>>>>>> f03deb816c8f264faefb816051294ab9ea7d7628


if __name__ == "__main__":
    main()
