"""
Écran titre avec sélection de niveau et animation de fond.
"""

import tkinter as tk
import random
from core.constants import *
from data.levels import LEVELS
from ui.widgets import make_button


class MenuScreen:
    def __init__(self, root, engine):
        self.root   = root
        self.engine = engine

        self._canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                                 bg=C_BG, highlightthickness=0)
        self._canvas.pack()

        self._particles = [
            (random.randint(0, WINDOW_W), random.randint(0, WINDOW_H), random.uniform(0.3, 1.5))
            for _ in range(80)
        ]
        self._animate_bg()
        self._draw_content()

    def _draw_content(self):
        c = self._canvas
        c.create_text(WINDOW_W // 2, 80, text="🌿 ÉCO-DÉFENSEURS",
                      font=("Arial", 52, "bold"), fill=C_VICTORY)
        c.create_text(WINDOW_W // 2, 140, text="vs  POLLUEURS 🏭",
                      font=("Arial", 36, "bold"), fill="#ff6644")
        c.create_text(WINDOW_W // 2, 190,
                      text="Défendez la planète contre l'invasion des pollueurs !",
                      font=("Arial", 14), fill=C_TEXT_DIM)
        c.create_text(WINDOW_W // 2, 240, text=random.choice(ECO_FACTS),
                      font=("Arial", 11, "italic"), fill="#88ccaa", width=800)
        c.create_text(WINDOW_W // 2, 295, text="— Choisissez un niveau —",
                      font=("Arial", 14), fill=C_TEXT_DIM)

        colors = ["#2a7a2a", "#2a4a8a", "#8a3a1a"]
        for i, lvl in enumerate(LEVELS):
            make_button(c, WINDOW_W // 2, 330 + i * 70,
                        lvl["name"], colors[i],
                        command=lambda idx=i: self.engine.start_game(idx),
                        width=500)

        if self.engine.high_score > 0:
            c.create_text(WINDOW_W // 2, 555,
                          text=f"🏆 Meilleur score : {self.engine.high_score}",
                          font=("Arial", 13, "bold"), fill=C_SUN)

        instrs = [
            "🖱️  Clic gauche  = sélectionner + placer",
            "🖱️  Clic droit   = vendre (remboursement 50%)",
            "☀️   Cliquez sur les soleils pour collecter",
            "⏸️   P ou Échap = Pause",
        ]
        c.create_text(WINDOW_W // 2, 610, text="  |  ".join(instrs),
                      font=("Arial", 9), fill=C_TEXT_DIM, width=1150)

    def _animate_bg(self):
        self._canvas.delete("star")
        for i, (x, y, s) in enumerate(self._particles):
            ny = (y + s) % WINDOW_H
            self._particles[i] = (x, ny, s)
            self._canvas.create_oval(x - 2, ny - 2, x + 2, ny + 2,
                                     fill="#1a5a1a", outline="", tags="star")
        self._canvas.tag_lower("star")
        self.root.after(60, self._animate_bg)
