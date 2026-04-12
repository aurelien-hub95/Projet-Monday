"""
Écran de victoire avec animation de confettis.
"""

import tkinter as tk
import random
from core.constants import *
from ui.widgets import make_button


class VictoryScreen:
    def __init__(self, root, engine):
        self.root = root

        self._canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                                 bg="#0a1a0a", highlightthickness=0)
        self._canvas.pack()

        self._confetti = [
            (random.randint(0, WINDOW_W), random.randint(-50, 0),
             random.uniform(1, 4),
             random.choice(["#ffcc00", "#00ff88", "#66ccff", "#ff6666"]))
            for _ in range(120)
        ]
        self._animate_confetti()
        self._draw(engine)

    def _draw(self, eng):
        c = self._canvas
        c.create_text(WINDOW_W // 2, 160, text="🎉 VICTOIRE ! 🎉",
                      font=("Arial", 60, "bold"), fill=C_VICTORY)
        c.create_text(WINDOW_W // 2, 240, text=random.choice(VICTORY_MESSAGES),
                      font=("Arial", 20), fill=C_TEXT)
        c.create_text(WINDOW_W // 2, 300,
                      text=f"Score final : {eng.score}  |  Meilleur : {eng.high_score}",
                      font=("Arial", 16), fill=C_SUN)

        lines = [
            f"🏭 {eng.stats['pollueurs_elimines']} pollueurs éliminés",
            f"🌿 {eng.stats['defenders_perdus']} défenseurs perdus",
            f"☀️  {eng.stats['soleils_collectes']} énergie récoltée",
        ]
        for i, line in enumerate(lines):
            c.create_text(WINDOW_W // 2, 355 + i * 35,
                          text=line, font=("Arial", 14), fill=C_TEXT_DIM)

        c.create_text(WINDOW_W // 2, 490, text=random.choice(ECO_FACTS),
                      font=("Arial", 12, "italic"), fill="#88ccaa", width=900)

        make_button(c, WINDOW_W // 2 - 180, 570, "🔄 Rejouer", "#2a6a2a",
                    lambda: eng.start_game(0))
        make_button(c, WINDOW_W // 2 + 180, 570, "🏠 Menu", "#4a2a1a",
                    eng.show_menu)

    def _animate_confetti(self):
        self._canvas.delete("confetti")
        for i, (x, y, s, color) in enumerate(self._confetti):
            ny = (y + s) % (WINDOW_H + 60)
            self._confetti[i] = (x, ny, s, color)
            self._canvas.create_rectangle(x, ny, x + 8, ny + 12,
                                          fill=color, outline="", tags="confetti")
        self._canvas.tag_lower("confetti")
        self._canvas.after(40, self._animate_confetti)
