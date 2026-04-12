"""
Écran boutique inter-niveaux : bonus d'énergie, stats, passage au niveau suivant.
"""

import tkinter as tk
import random
from core.constants import *
from data.levels import LEVELS
from ui.widgets import make_button


class ShopScreen:
    def __init__(self, root, engine):
        self.root   = root
        self.engine = engine

        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg=C_BG, highlightthickness=0)
        canvas.pack()
        self._draw(canvas)

    def _draw(self, c):
        eng      = self.engine
        next_lvl = LEVELS[eng.level_index + 1] if eng.level_index + 1 < len(LEVELS) else None

        c.create_text(WINDOW_W // 2, 50,
                      text=f"🎉 Niveau {eng.level_index + 1} terminé !",
                      font=("Arial", 32, "bold"), fill=C_VICTORY)
        c.create_text(WINDOW_W // 2, 100,
                      text=(f"Score : {eng.score}  |  "
                            f"Pollueurs : {eng.stats['pollueurs_elimines']}  |  "
                            f"Soleils : {eng.stats['soleils_collectes']}"),
                      font=("Arial", 13), fill=C_TEXT_DIM)

        if next_lvl:
            c.create_text(WINDOW_W // 2, 150,
                          text=f"Prochain : {next_lvl['name']}",
                          font=("Arial", 16, "bold"), fill=C_TEXT)

        c.create_text(WINDOW_W // 2, 210,
                      text=random.choice(ECO_FACTS),
                      font=("Arial", 12, "italic"), fill="#88ccaa", width=900)

        c.create_text(WINDOW_W // 2, 280,
                      text="☀️ Bonus d'énergie disponibles :",
                      font=("Arial", 14, "bold"), fill=C_SUN)

        bonuses = [
            ("+100 ☀️  Énergie", 100),
            ("+200 ☀️  Énergie", 200),
            ("❤️  +1 Vie",       0),
        ]
        for i, (label, sun) in enumerate(bonuses):
            self._make_bonus_btn(c, WINDOW_W // 2 - 350 + i * 350, 330, label, sun)

        # Statistiques
        c.create_text(WINDOW_W // 2, 430,
                      text="📊 Statistiques de la partie :",
                      font=("Arial", 13, "bold"), fill=C_TEXT)
        stats_lines = [
            f"🏭 Pollueurs éliminés : {eng.stats['pollueurs_elimines']}",
            f"🌿 Défenseurs perdus  : {eng.stats['defenders_perdus']}",
            f"☀️  Énergie collectée  : {eng.stats['soleils_collectes']}",
            f"🌊 Vagues survivées   : {eng.stats['vagues_survivees']}",
        ]
        for j, line in enumerate(stats_lines):
            c.create_text(WINDOW_W // 2, 460 + j * 28,
                          text=line, font=("Arial", 12), fill=C_TEXT_DIM)

        make_button(c, WINDOW_W // 2, 600, "➡️  Continuer", "#2a7a2a",
                    lambda: self.engine.start_game(self.engine.level_index + 1))
        make_button(c, WINDOW_W // 2 + 320, 600, "🏠 Menu", "#4a2a1a",
                    self.engine.show_menu, width=250)

    def _make_bonus_btn(self, canvas, x, y, label, sun):
        r = canvas.create_rectangle(x - 140, y - 30, x + 140, y + 30,
                                    fill="#1a3a1a", outline="#4a9e4a", width=2)
        t = canvas.create_text(x, y, text=label,
                               font=("Arial", 13, "bold"), fill=C_SUN)
        for item in (r, t):
            canvas.tag_bind(item, "<Button-1>",
                            lambda e, s=sun, lbl=label: self._apply_bonus(s, lbl))
            canvas.tag_bind(item, "<Enter>",
                            lambda e, ri=r: canvas.itemconfig(ri, fill="#2a5a2a"))
            canvas.tag_bind(item, "<Leave>",
                            lambda e, ri=r: canvas.itemconfig(ri, fill="#1a3a1a"))

    def _apply_bonus(self, sun, label):
        if "Vie" in label:
            self.engine.lives = min(self.engine.lives + 1, 5)
        else:
            self.engine.sun += sun
