import tkinter as tk
import random
import time
from core.constants import *
from ui.screens.encyclopedia_overlay import EncyclopediaOverlay


class ShopScreen:
    def __init__(self, root, engine):
        self._used = set()  # anti-spam bonus
        self.root = root
        self.engine = engine

        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg=C_BG, highlightthickness=0)
        canvas.pack()

        next_lvl = LEVELS[engine.level_index + 1] if engine.level_index + 1 < len(LEVELS) else None

        canvas.create_text(WINDOW_W // 2, 50,
                            text=f"🎉 Niveau {engine.level_index + 1} terminé !",
                            font=("Arial", 32, "bold"), fill=C_VICTORY)
        canvas.create_text(WINDOW_W // 2, 100,
                            text=f"Score : {engine.score}  |  Déchets éliminés : {engine.stats['pollueurs_elimines']}  |  Soleils : {engine.stats['soleils_collectes']}",
                            font=("Arial", 13), fill=C_TEXT_DIM)

        if next_lvl:
            canvas.create_text(WINDOW_W // 2, 145,
                                text=f"Prochain : {next_lvl['name']}",
                                font=("Arial", 15, "bold"), fill=C_TEXT)

        # Affichage de la santé actuelle du jardin (persistante)
        ratio = engine.garden_hp / engine.garden_max_hp if engine.garden_max_hp else 0
        hp_col = "#2dd45f" if ratio > 0.6 else ("#ffb347" if ratio > 0.3 else "#ff5b5b")
        canvas.create_text(WINDOW_W // 2, 175,
                            text=f"🏡 Santé du jardin : {int(engine.garden_hp)}/{engine.garden_max_hp}",
                            font=("Arial", 12, "bold"), fill=hp_col)

        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 210,
                            text=fact, font=("Arial", 12, "italic"),
                            fill="#88ccaa", width=900)

        # Nouvelles plantes débloquées
        unlocked_now = engine.level_index
        new_unlocks = [d for d, data in DEFENDERS.items()
                       if data.get("unlock_level", 0) == unlocked_now + 1]
        if new_unlocks:
            canvas.create_text(WINDOW_W // 2, 255,
                                text="🌱 Nouvelles plantes débloquées !",
                                font=("Arial", 14, "bold"), fill=C_VICTORY)
            for i, d in enumerate(new_unlocks):
                canvas.create_text(WINDOW_W // 2, 280 + i * 22,
                                    text=f"{DEFENDERS[d]['emoji']}  {DEFENDERS[d]['label']} — {DEFENDERS[d]['desc']}",
                                    font=("Arial", 11), fill=C_SUN)

        canvas.create_text(WINDOW_W // 2, 335,
                            text="☀️ Bonus disponibles :",
                            font=("Arial", 13, "bold"), fill=C_SUN)

        # Plus de bonus "+1 Vie" — seulement les bonus d'énergie
        bonuses = [
            ("+100 ☀️  Énergie", 100),
            ("+200 ☀️  Énergie", 200),
        ]
        for i, (label, sun_gain) in enumerate(bonuses):
            self._make_bonus_btn(canvas, WINDOW_W // 2 - 200 + i * 400,
                                  380, label, sun_gain, engine)

        canvas.create_text(WINDOW_W // 2, 440,
                            text="📊 Statistiques :",
                            font=("Arial", 12, "bold"), fill=C_TEXT)
        stats_lines = [
            f"♻️  Déchets éliminés : {engine.stats['pollueurs_elimines']}",
            f"🌿 Plantes perdues  : {engine.stats['defenders_perdus']}",
            f"☀️  Énergie récoltée : {engine.stats['soleils_collectes']}",
            f"🌊 Vagues survivées : {engine.stats['vagues_survivees']}",
        ]
        for j, line in enumerate(stats_lines):
            canvas.create_text(WINDOW_W // 2, 468 + j * 26,
                                text=line, font=("Arial", 11), fill=C_TEXT_DIM)

        self._make_btn(canvas, WINDOW_W // 2 - 220, 610, "📖 Encyclopédie",
                        "#1a3a5a", lambda: EncyclopediaOverlay(self.root, canvas, engine, from_menu=True))
        self._make_btn(canvas, WINDOW_W // 2, 610, "➡️  Continuer",
                        "#2a7a2a", lambda: engine.start_game(engine.level_index + 1))
        self._make_btn(canvas, WINDOW_W // 2 + 220, 610, "🏠 Menu",
                        "#4a2a1a", engine.show_menu)

    def _make_bonus_btn(self, canvas, x, y, label, sun, engine):
        r = canvas.create_rectangle(x - 130, y - 28, x + 130, y + 28,
                                     fill="#1a3a1a", outline="#4a9e4a", width=2)
        t = canvas.create_text(x, y, text=label,
                                 font=("Arial", 12, "bold"), fill=C_SUN)
        for item in (r, t):
            canvas.tag_bind(item, "<Button-1>",
                            lambda e, s=sun, lbl=label: self._apply_bonus(s, lbl, engine))
            canvas.tag_bind(item, "<Enter>",
                            lambda e, ri=r: canvas.itemconfig(ri, fill="#2a5a2a"))
            canvas.tag_bind(item, "<Leave>",
                            lambda e, ri=r: canvas.itemconfig(ri, fill="#1a3a1a"))

    def _apply_bonus(self, sun, label, engine):
        # Chaque bonus n'est utilisable qu'une seule fois
        if label in self._used:
            return
        self._used.add(label)
        engine.sun += sun

    def _make_btn(self, canvas, x, y, text, color, cmd):
        r = canvas.create_rectangle(x - 130, y - 25, x + 130, y + 25,
                                     fill=color, outline="#aaffaa", width=2)
        t = canvas.create_text(x, y, text=text,
                                 font=("Arial", 13, "bold"), fill="white")
        for item in (r, t):
            canvas.tag_bind(item, "<Button-1>", lambda e: cmd())
            canvas.tag_bind(item, "<Enter>",
                            lambda e, ri=r: canvas.itemconfig(ri, fill="#55aa55"))
            canvas.tag_bind(item, "<Leave>",
                            lambda e, ri=r, c=color: canvas.itemconfig(ri, fill=c))