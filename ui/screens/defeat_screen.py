import tkinter as tk
import random
import time
from core.constants import *


class DefeatScreen:
    def __init__(self, root, engine):
        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg="#1a0000", highlightthickness=0)
        canvas.pack()

        canvas.create_text(WINDOW_W // 2, 150,
                            text="💀 DÉFAITE 💀",
                            font=("Arial", 56, "bold"), fill="#ff2244")
        canvas.create_text(WINDOW_W // 2, 230,
                            text="Les déchets ont envahi la planète…",
                            font=("Arial", 18), fill="#cc8888")
        canvas.create_text(WINDOW_W // 2, 285,
                            text=f"Score : {engine.score}  |  Meilleur : {engine.high_score}",
                            font=("Arial", 14), fill=C_SUN)

        lines = [
            f"♻️  {engine.stats['pollueurs_elimines']} déchets éliminés",
            f"🌿 {engine.stats['defenders_perdus']} plantes perdues",
            f"🌊 {engine.stats['vagues_survivees']} vagues survivées",
        ]
        for i, l in enumerate(lines):
            canvas.create_text(WINDOW_W // 2, 335 + i * 32,
                                text=l, font=("Arial", 13), fill=C_TEXT_DIM)

        canvas.create_text(WINDOW_W // 2, 450,
                            text="💡 Conseil : Plantez des tournesols en premier pour générer de l'énergie !",
                            font=("Arial", 12, "italic"), fill="#88aacc")

        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 495,
                            text=fact, font=("Arial", 11, "italic"),
                            fill="#88ccaa", width=900)

        self._make_btn(canvas, WINDOW_W // 2 - 180, 575, "🔄 Réessayer",
                        "#6a2a2a", lambda: engine.start_game(engine.level_index))
        self._make_btn(canvas, WINDOW_W // 2 + 180, 575, "🏠 Menu",
                        "#4a2a1a", engine.show_menu)

    def _make_btn(self, canvas, x, y, text, color, cmd):
        r = canvas.create_rectangle(x - 140, y - 28, x + 140, y + 28,
                                     fill=color, outline="#ffaaaa", width=2)
        t = canvas.create_text(x, y, text=text,
                                 font=("Arial", 14, "bold"), fill="white")
        for item in (r, t):
            canvas.tag_bind(item, "<Button-1>", lambda e: cmd())