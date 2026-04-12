"""
╔══════════════════════════════════════════════════════════════╗
║         ÉCO-DÉFENSEURS vs POLLUEURS                          ║
║         Inspiré de Plants vs Zombies - Thème Écologie        ║
╚══════════════════════════════════════════════════════════════╝
Lancement : python main.py
"""

import tkinter as tk
from core.engine import GameEngine


def main():
    root = tk.Tk()
    root.title("🌿 Éco-Défenseurs vs Pollueurs 🏭")
    root.resizable(False, False)
    root.configure(bg="#1a2e1a")

    sw = root.winfo_screenwidth()
    sh = root.winfo_screenheight()
    root.geometry(f"1200x700+{(sw - 1200) // 2}+{(sh - 700) // 2}")

    app = GameEngine(root)
    app.show_menu()
    root.mainloop()


if __name__ == "__main__":
    main()
