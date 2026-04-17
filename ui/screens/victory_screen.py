import tkinter as tk
import random
import time
from core.constants import *


class VictoryScreen:
    def __init__(self, root, engine):
        self._active = True  # ← CORRECTION : contrôle l'animation confetti

        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg="#0a1a0a", highlightthickness=0)
        canvas.pack()
        canvas._active = self  # référence pour _clear_screen

        self._canvas = canvas
        self._confetti = [(random.randint(0, WINDOW_W), random.randint(-50, 0),
                            random.uniform(1, 4),
                            random.choice(["#ffcc00", "#00ff88", "#66ccff", "#ff6666"]))
                           for _ in range(120)]
        self._animate_confetti()

        canvas.create_text(WINDOW_W // 2, 160,
                            text="🎉 VICTOIRE ! 🎉",
                            font=("Arial", 60, "bold"), fill=C_VICTORY)
        canvas.create_text(WINDOW_W // 2, 240,
                            text=random.choice(VICTORY_MESSAGES),
                            font=("Arial", 20), fill=C_TEXT)
        canvas.create_text(WINDOW_W // 2, 295,
                            text=f"Score final : {engine.score}  |  Meilleur : {engine.high_score}",
                            font=("Arial", 15), fill=C_SUN)

        lines = [
            f"♻️  {engine.stats['pollueurs_elimines']} déchets éliminés",
            f"🌿 {engine.stats['defenders_perdus']} plantes perdues",
            f"☀️  {engine.stats['soleils_collectes']} énergie récoltée",
        ]
        for i, l in enumerate(lines):
            canvas.create_text(WINDOW_W // 2, 345 + i * 32,
                                text=l, font=("Arial", 13), fill=C_TEXT_DIM)

        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 470,
                            text=fact, font=("Arial", 12, "italic"),
                            fill="#88ccaa", width=900)

        self._make_btn(canvas, WINDOW_W // 2 - 180, 545, "🔄 Rejouer",
                        "#2a6a2a", lambda: engine.start_game(0))
        self._make_btn(canvas, WINDOW_W // 2 + 180, 545, "🏠 Menu",
                        "#4a2a1a", engine.show_menu)

    def _make_btn(self, canvas, x, y, text, color, cmd):
        r = canvas.create_rectangle(x - 140, y - 28, x + 140, y + 28,
                                     fill=color, outline="#aaffaa", width=2)
        t = canvas.create_text(x, y, text=text,
                                 font=("Arial", 14, "bold"), fill="white")
        for item in (r, t):
            canvas.tag_bind(item, "<Button-1>", lambda e: cmd())

    def _animate_confetti(self):
        if not self._active:  # ← CORRECTION : stoppe quand on quitte l'écran
            return
        self._canvas.delete("confetti")
        for i, (x, y, s, color) in enumerate(self._confetti):
            ny = (y + s) % (WINDOW_H + 60)
            self._confetti[i] = (x, ny, s, color)
            self._canvas.create_rectangle(x, ny, x + 8, ny + 12,
                                           fill=color, outline="",
                                           tags="confetti")
        self._canvas.tag_lower("confetti")
        self._canvas.after(40, self._animate_confetti)


# ══════════════════════════════════════════════════════════════
#  DÉFAITE
# ══════════════════════════════════════════════════════════════

