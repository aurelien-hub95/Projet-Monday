"""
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


if __name__ == "__main__":
    main()
