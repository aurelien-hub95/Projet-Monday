"""
Écran de défaite avec stats et conseils.
"""

import tkinter as tk
import random
from core.constants import *
from ui.widgets import make_button


class DefeatScreen:
    def __init__(self, root, engine):
        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg="#1a0000", highlightthickness=0)
        canvas.pack()
        self._draw(canvas, engine)

    def _draw(self, c, eng):
        c.create_text(WINDOW_W // 2, 150, text="💀 DÉFAITE 💀",
                      font=("Arial", 56, "bold"), fill="#ff2244")
        c.create_text(WINDOW_W // 2, 230,
                      text="Les pollueurs ont envahi la planète...",
                      font=("Arial", 18), fill="#cc8888")
        c.create_text(WINDOW_W // 2, 290,
                      text=f"Score : {eng.score}  |  Meilleur : {eng.high_score}",
                      font=("Arial", 15), fill=C_SUN)

        lines = [
            f"🏭 {eng.stats['pollueurs_elimines']} pollueurs éliminés",
            f"🌿 {eng.stats['defenders_perdus']} défenseurs perdus",
            f"🌊 {eng.stats['vagues_survivees']} vagues survivées",
        ]
        for i, line in enumerate(lines):
            c.create_text(WINDOW_W // 2, 340 + i * 35,
                          text=line, font=("Arial", 14), fill=C_TEXT_DIM)

        c.create_text(WINDOW_W // 2, 460,
                      text="💡 Conseil : Placez des tournesols en priorité pour avoir plus d'énergie !",
                      font=("Arial", 13, "italic"), fill="#88aacc")
        c.create_text(WINDOW_W // 2, 510, text=random.choice(ECO_FACTS),
                      font=("Arial", 11, "italic"), fill="#88ccaa", width=900)

        make_button(c, WINDOW_W // 2 - 180, 590, "🔄 Réessayer", "#6a2a2a",
                    lambda: eng.start_game(eng.level_index),
                    hover_color="#aa4444")
        make_button(c, WINDOW_W // 2 + 180, 590, "🏠 Menu", "#4a2a1a",
                    eng.show_menu, hover_color="#aa6633")
