"""
Écrans du jeu Plantes vs Déchets :
  - MenuScreen       : écran titre avec sélection de niveau
  - GameScreen       : interface de jeu complète
  - ShopScreen       : boutique entre niveaux
  - VictoryScreen    : écran de victoire
  - DefeatScreen     : écran de défaite
"""

import tkinter as tk
import random
import time
from constants import *


# ══════════════════════════════════════════════════════════════
#  MENU PRINCIPAL
# ══════════════════════════════════════════════════════════════

class MenuScreen:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine

        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg=C_BG, highlightthickness=0)
        canvas.pack()

        self._canvas = canvas
        self._particles = [(random.randint(0, WINDOW_W),
                            random.randint(0, WINDOW_H),
                            random.uniform(0.3, 1.5)) for _ in range(80)]
        self._draw_bg()
        self._animate_bg()

        canvas.create_text(WINDOW_W // 2, 80,
                            text="🌱 PLANTES", font=("Arial", 52, "bold"),
                            fill=C_VICTORY)
        canvas.create_text(WINDOW_W // 2, 140,
                            text="vs  DÉCHETS ♻️",
                            font=("Arial", 36, "bold"), fill="#ff6644")
        canvas.create_text(WINDOW_W // 2, 190,
                            text="Défendez la planète contre l'invasion des déchets !",
                            font=("Arial", 14), fill=C_TEXT_DIM)

        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 240,
                            text=fact, font=("Arial", 11, "italic"),
                            fill="#88ccaa", width=800)

        canvas.create_text(WINDOW_W // 2, 295,
                            text="— Choisissez un niveau —",
                            font=("Arial", 14), fill=C_TEXT_DIM)

        colors = ["#2a7a2a", "#2a4a8a", "#8a3a1a"]
        for i, lvl in enumerate(LEVELS):
            y = 330 + i * 70
            self._make_button(canvas, WINDOW_W // 2, y,
                              lvl["name"], colors[i],
                              command=lambda idx=i: engine.start_game(idx))

        if engine.high_score > 0:
            canvas.create_text(WINDOW_W // 2, 555,
                                text=f"🏆 Meilleur score : {engine.high_score}",
                                font=("Arial", 13, "bold"), fill=C_SUN)

        # Bouton encyclopédie depuis le menu
        self._make_button(canvas, WINDOW_W // 2, 610,
                          "📖 Encyclopédie Écologique",
                          "#1a3a5a",
                          command=lambda: self._open_encyclopedia(canvas, engine))

        instrs = [
            "🖱️ Clic gauche = placer une plante",
            "🖱️ Clic droit = vendre (remboursement 50%)",
            "☀️ Cliquez les soleils pour collecter",
            "⏸️ P = Pause",
        ]
        canvas.create_text(WINDOW_W // 2, 660,
                            text="  |  ".join(instrs),
                            font=("Arial", 9), fill=C_TEXT_DIM, width=1150)

    def _open_encyclopedia(self, canvas, engine):
        EncyclopediaOverlay(self.root, canvas, engine, from_menu=True)

    def _make_button(self, canvas, x, y, text, color, command):
        w, h = 500, 45
        rect = canvas.create_rectangle(x - w//2, y - h//2, x + w//2, y + h//2,
                                        fill=color, outline="#aaffaa", width=2,
                                        tags="btn")
        label = canvas.create_text(x, y, text=text,
                                    font=("Arial", 14, "bold"), fill="white",
                                    tags="btn")
        for item in (rect, label):
            canvas.tag_bind(item, "<Enter>",
                            lambda e, r=rect: canvas.itemconfig(r, fill="#55aa55"))
            canvas.tag_bind(item, "<Leave>",
                            lambda e, r=rect, c=color: canvas.itemconfig(r, fill=c))
            canvas.tag_bind(item, "<Button-1>", lambda e: command())

    def _draw_bg(self):
        for (x, y, _) in self._particles:
            r = 2
            self._canvas.create_oval(x-r, y-r, x+r, y+r,
                                      fill="#1a4a1a", outline="", tags="star")

    def _animate_bg(self):
        self._canvas.delete("star")
        for i, (x, y, s) in enumerate(self._particles):
            ny = (y + s) % WINDOW_H
            self._particles[i] = (x, ny, s)
            r = 2
            self._canvas.create_oval(x-r, ny-r, x+r, ny+r,
                                      fill="#1a5a1a", outline="", tags="star")
        self._canvas.tag_lower("star")
        self.root.after(60, self._animate_bg)


# ══════════════════════════════════════════════════════════════
#  ENCYCLOPÉDIE (overlay réutilisable)
# ══════════════════════════════════════════════════════════════

class EncyclopediaOverlay:
    """
    Overlay encyclopédie : affiche défenseurs et ennemis.
    Les entrées se débloquent selon le niveau atteint (engine.high_level).
    """

    def __init__(self, root, canvas, engine, from_menu=False):
        self.root = root
        self.canvas = canvas
        self.engine = engine
        self.from_menu = from_menu
        self._tab = "defenders"   # "defenders" ou "enemies"
        self._scroll = 0

        # Cadre overlay
        self._frame = tk.Frame(root, bg="#0a1a0a",
                                highlightbackground="#4a9e4a",
                                highlightthickness=3)
        self._frame.place(x=80, y=40, width=WINDOW_W - 160, height=WINDOW_H - 80)

        self._draw()

    def _draw(self):
        for w in self._frame.winfo_children():
            w.destroy()

        c = tk.Canvas(self._frame, bg="#0a1a0a", highlightthickness=0)
        c.pack(fill="both", expand=True)

        # Titre
        c.create_text(510, 30, text="📖 Encyclopédie Écologique",
                       font=("Arial", 22, "bold"), fill=C_VICTORY)

        # Onglets
        tab_colors = {
            "defenders": "#2a6a2a" if self._tab == "defenders" else "#1a3a1a",
            "enemies":   "#6a2a2a" if self._tab == "enemies"   else "#3a1a1a",
        }
        btn_d = c.create_rectangle(150, 60, 450, 95,
                                    fill=tab_colors["defenders"],
                                    outline="#4a9e4a", width=2)
        txt_d = c.create_text(300, 77, text="🌱 Plantes Défenseures",
                               font=("Arial", 12, "bold"), fill="white")
        btn_e = c.create_rectangle(470, 60, 770, 95,
                                    fill=tab_colors["enemies"],
                                    outline="#cc4444", width=2)
        txt_e = c.create_text(620, 77, text="♻️ Déchets Ennemis",
                               font=("Arial", 12, "bold"), fill="white")

        for item in (btn_d, txt_d):
            c.tag_bind(item, "<Button-1>", lambda e: self._switch_tab("defenders"))
        for item in (btn_e, txt_e):
            c.tag_bind(item, "<Button-1>", lambda e: self._switch_tab("enemies"))

        # Bouton fermer
        close_r = c.create_rectangle(880, 60, 1000, 95,
                                      fill="#3a1a1a", outline="#cc4444", width=2)
        close_t = c.create_text(940, 77, text="✖ Fermer",
                                  font=("Arial", 12, "bold"), fill="#ff6666")
        for item in (close_r, close_t):
            c.tag_bind(item, "<Button-1>", lambda e: self._close())

        # Niveau débloqué
        unlocked = getattr(self.engine, "high_level", self.engine.level_index)
        c.create_text(510, 108,
                       text=f"Niveaux atteints : {unlocked + 1}/3  —  Complétez des niveaux pour débloquer plus d'entrées !",
                       font=("Arial", 10, "italic"), fill=C_TEXT_DIM)

        # Contenu selon onglet
        y = 130
        if self._tab == "defenders":
            for key, data in DEFENDERS.items():
                locked = data.get("unlock_level", 0) > unlocked
                y = self._draw_entry(c, y,
                                      emoji=data["emoji"],
                                      name=data["label"],
                                      desc=data.get("lore", data["desc"]),
                                      extra=f"Coût : {data['cost']} ☀️  |  HP : {data['hp']}",
                                      locked=locked,
                                      color="#1a3a1a",
                                      border="#2a6a2a")
        else:
            for key, data in POLLUEURS.items():
                locked = data.get("unlock_level", 0) > unlocked
                y = self._draw_entry(c, y,
                                      emoji=data["emoji"],
                                      name=data["label"],
                                      desc=data.get("eco_message", data["desc"]),
                                      extra=f"HP : {data['hp']}  |  Dégâts : {data['damage']}  |  Récompense : {data['reward']} pts",
                                      locked=locked,
                                      color="#2a1a1a",
                                      border="#6a2a2a")

        c.configure(scrollregion=(0, 0, 1020, max(y + 20, 620)))

        # Scrollbar
        sb = tk.Scrollbar(self._frame, orient="vertical", command=c.yview)
        sb.pack(side="right", fill="y")
        c.configure(yscrollcommand=sb.set)

    def _draw_entry(self, c, y, emoji, name, desc, extra, locked, color, border):
        h = 90
        if locked:
            c.create_rectangle(30, y, 990, y + h,
                                fill="#111111", outline="#333333", width=2)
            c.create_text(510, y + h // 2,
                           text=f"🔒 Entrée verrouillée — Progressez pour la débloquer",
                           font=("Arial", 13, "italic"), fill="#555555")
        else:
            c.create_rectangle(30, y, 990, y + h,
                                fill=color, outline=border, width=2)
            c.create_text(75, y + h // 2, text=emoji,
                           font=("Arial", 30))
            c.create_text(130, y + 18, text=name,
                           font=("Arial", 13, "bold"), fill=C_TEXT, anchor="w")
            c.create_text(130, y + 42, text=desc,
                           font=("Arial", 10), fill="#aaddaa", anchor="w",
                           width=820)
            c.create_text(130, y + 70, text=extra,
                           font=("Arial", 9, "italic"), fill=C_TEXT_DIM, anchor="w")
        return y + h + 8

    def _switch_tab(self, tab):
        self._tab = tab
        self._draw()

    def _close(self):
        self._frame.destroy()


# ══════════════════════════════════════════════════════════════
#  ÉCRAN DE JEU
# ══════════════════════════════════════════════════════════════

class GameScreen:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine

        self.canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                                bg=LEVELS[engine.level_index]["bg_color"],
                                highlightthickness=0)
        self.canvas.pack()

        self._draw_static_bg()
        self._draw_grid_cells()
        self._draw_defender_bar()   # ← barre horizontale
        self._draw_hud()
        self._bind_events()

    # ── Fond statique ──────────────────────────────────────────

    def _draw_static_bg(self):
        c = self.canvas
        c.create_rectangle(0, 0, WINDOW_W, GRID_Y,
                            fill="#0a1a0a", outline="", tags="bg")
        c.create_rectangle(0, GRID_Y + GRID_ROWS * CELL_H,
                            WINDOW_W, WINDOW_H,
                            fill="#1a0a00", outline="", tags="bg")
        c.create_line(GRID_X, GRID_Y, GRID_X, GRID_Y + GRID_ROWS * CELL_H,
                      fill="#ff4444", width=3, dash=(8, 4), tags="bg")
        c.create_text(GRID_X + 5, GRID_Y - 10, text="⚠️ LIGNE DE DÉFENSE",
                       anchor="w", font=("Arial", 9), fill="#ff4444", tags="bg")

    def _draw_grid_cells(self):
        c = self.canvas
        c.delete("grid_cell")
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x1 = GRID_X + col * CELL_W
                y1 = GRID_Y + row * CELL_H
                x2 = x1 + CELL_W
                y2 = y1 + CELL_H
                fill = C_GRID_EVEN if (row + col) % 2 == 0 else C_GRID_ODD
                hover = (self.engine.hover_cell == (row, col))
                occupied = self.engine.grid[row][col] is not None
                if hover and not occupied:
                    fill = C_GRID_HOVER
                c.create_rectangle(x1, y1, x2, y2,
                                    fill=fill, outline="#2a4a2a",
                                    tags="grid_cell")
        c.tag_lower("grid_cell")
        c.tag_lower("bg")

    # ── BARRE HORIZONTALE DES DÉFENSEURS ──────────────────────

    def _draw_defender_bar(self):
        """
        Affiche les plantes/défenseurs en ligne horizontale
        entre le HUD et la grille (y : 52 → 132).
        """
        c = self.canvas
        c.delete("defender_bar")

        # Fond barre
        c.create_rectangle(0, 50, WINDOW_W, 133,
                            fill="#0d200d", outline="#2a5a2a", width=1,
                            tags="defender_bar")

        # Niveau débloqué
        unlocked = getattr(self.engine, "high_level", self.engine.level_index)

        card_w = 112
        card_h = 74
        start_x = 10
        y = 53

        for i, (dtype, data) in enumerate(DEFENDERS.items()):
            x = start_x + i * (card_w + 4)
            locked = data.get("unlock_level", 0) > unlocked
            self._draw_defender_card(c, dtype, data, x, y, card_w, card_h, locked)

        # Bouton encyclopédie à droite
        ex = WINDOW_W - 115
        ey = 91
        r = c.create_rectangle(ex - 100, ey - 28, ex + 100, ey + 28,
                                fill="#1a3a5a", outline="#4a8aaa", width=2,
                                tags="defender_bar")
        t = c.create_text(ex, ey, text="📖 Encyclopédie",
                           font=("Arial", 11, "bold"), fill="#aaddff",
                           tags="defender_bar")
        for item in (r, t):
            c.tag_bind(item, "<Button-1>",
                       lambda e: EncyclopediaOverlay(self.root, self.canvas, self.engine))
            c.tag_bind(item, "<Enter>",
                       lambda e, ri=r: c.itemconfig(ri, fill="#2a5a8a"))
            c.tag_bind(item, "<Leave>",
                       lambda e, ri=r: c.itemconfig(ri, fill="#1a3a5a"))

    def _draw_defender_card(self, c, dtype, data, x, y, w, h, locked):
        """Dessine une petite carte défenseur dans la barre horizontale."""
        selected = self.engine.selected_defender == dtype
        affordable = self.engine.sun >= data["cost"]

        if locked:
            bg     = "#111111"
            border = "#333333"
        elif selected:
            bg     = "#3a7a3a"
            border = "#88ff88"
        elif affordable:
            bg     = "#1a3a1a"
            border = "#4a9e4a"
        else:
            bg     = "#1a1a1a"
            border = "#444444"

        rect = c.create_rectangle(x, y, x + w, y + h,
                                    fill=bg, outline=border, width=2,
                                    tags="defender_bar")

        if locked:
            c.create_text(x + w // 2, y + h // 2,
                           text="🔒", font=("Arial", 20),
                           tags="defender_bar")
        else:
            text_col = C_TEXT if affordable else "#555555"
            cost_col = C_SUN if affordable else "#886600"

            # Emoji
            c.create_text(x + 22, y + h // 2 - 5,
                           text=data["emoji"], font=("Arial", 22),
                           tags="defender_bar")
            # Nom court
            short = data["label"].split(" ", 1)[-1]
            c.create_text(x + 38, y + 12,
                           text=short, font=("Arial", 7, "bold"),
                           fill=text_col, anchor="w", tags="defender_bar")
            # Coût
            c.create_text(x + 38, y + 26,
                           text=f"☀️ {data['cost']}",
                           font=("Arial", 8, "bold"),
                           fill=cost_col, anchor="w", tags="defender_bar")
            # HP
            c.create_text(x + 38, y + 40,
                           text=f"❤️ {data['hp']}",
                           font=("Arial", 7),
                           fill="#aa4444", anchor="w", tags="defender_bar")

            # Sélectionné : indicateur
            if selected:
                c.create_rectangle(x + 2, y + h - 8, x + w - 2, y + h - 2,
                                    fill="#00ff88", outline="",
                                    tags="defender_bar")

            # Bind
            for item in c.find_withtag("defender_bar"):
                pass  # On bind directement sur rect + éléments ci-dessous

            for tag_id in [rect]:
                c.tag_bind(tag_id, "<Button-1>",
                            lambda e, d=dtype: self._on_card_click(d))
                c.tag_bind(tag_id, "<Enter>",
                            lambda e, r=rect, b=bg: c.itemconfig(r, fill="#2a5a2a" if b != "#111111" else b))
                c.tag_bind(tag_id, "<Leave>",
                            lambda e, r=rect, b=bg: c.itemconfig(r, fill=b))

        # Bind sur toute la zone de la carte via tag unique
        tag = f"dcard_{dtype}"
        c.addtag_overlapping(tag, x, y, x + w, y + h)
        c.tag_bind(tag, "<Button-1>",
                    lambda e, d=dtype, lk=locked: (not lk) and self._on_card_click(d))

    def _on_card_click(self, dtype):
        if self.engine.sun >= DEFENDERS[dtype]["cost"]:
            self.engine.selected_defender = dtype
            self._refresh_defender_bar()

    def _refresh_defender_bar(self):
        self.canvas.delete("defender_bar")
        self._draw_defender_bar()

    # ── HUD ───────────────────────────────────────────────────

    def _draw_hud(self):
        c = self.canvas
        c.delete("hud")
        eng = self.engine
        lvl = LEVELS[eng.level_index]

        # Fond HUD
        c.create_rectangle(0, 0, WINDOW_W, 52,
                            fill="#060f06", outline="", tags="hud")

        # Niveau
        c.create_text(10, 14, anchor="w",
                       text=lvl["name"],
                       font=("Arial", 11, "bold"), fill=C_TEXT, tags="hud")

        # Énergie
        c.create_text(10, 36, anchor="w",
                       text=f"☀️ {eng.sun}",
                       font=("Arial", 14, "bold"), fill=C_SUN, tags="hud")

        # Vies
        hearts = "❤️" * eng.lives + "🖤" * (5 - eng.lives)
        c.create_text(220, 28, anchor="w",
                       text=f"Vies : {hearts}",
                       font=("Arial", 11), fill="#ff6666", tags="hud")

        # Score
        c.create_text(560, 28, anchor="w",
                       text=f"🏆 {eng.score}",
                       font=("Arial", 13, "bold"), fill=C_VICTORY, tags="hud")

        # Vague
        wt = f"Vague {eng.wave_index + 1}/{len(LEVELS[eng.level_index]['waves'])}"
        c.create_text(WINDOW_W - 10, 28, anchor="e",
                       text=wt, font=("Arial", 12, "bold"),
                       fill=C_WAVE_TEXT, tags="hud")

        # Pause
        if eng.state == "paused":
            c.create_text(WINDOW_W // 2, 28, text="⏸ PAUSE",
                           font=("Arial", 18, "bold"), fill="#ffcc00", tags="hud")

        # Plante sélectionnée (sous le HUD, au-dessus de la barre)
        if eng.selected_defender:
            d = DEFENDERS[eng.selected_defender]
            c.create_text(WINDOW_W // 2, 42, anchor="center",
                           text=f"Sélectionné : {d['emoji']} {d['label']} — Clic droit pour annuler",
                           font=("Arial", 9, "italic"), fill="#aaffaa", tags="hud")

        c.tag_raise("hud")

    def update_hud(self):
        self._draw_hud()
        self._draw_grid_cells()
        self._refresh_defender_bar()

    # ── Événements ─────────────────────────────────────────────

    def _bind_events(self):
        self.canvas.bind("<Button-1>", self._on_left_click)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.root.bind("<KeyPress-p>", lambda e: self.engine.toggle_pause())
        self.root.bind("<KeyPress-P>", lambda e: self.engine.toggle_pause())
        self.root.bind("<Escape>", lambda e: self._on_escape())

    def _on_escape(self):
        self.engine.toggle_pause()
        if self.engine.state == "paused":
            self._show_pause_menu()

    def _show_pause_menu(self):
        c = self.canvas
        c.delete("pause_overlay")
        w, h = 400, 300
        x0 = WINDOW_W // 2 - w // 2
        y0 = WINDOW_H // 2 - h // 2
        c.create_rectangle(x0, y0, x0 + w, y0 + h,
                            fill="#0a1a0a", outline="#4a9e4a", width=3,
                            tags="pause_overlay")
        c.create_text(WINDOW_W // 2, y0 + 50,
                       text="⏸ PAUSE", font=("Arial", 28, "bold"),
                       fill="#ffcc00", tags="pause_overlay")

        btns = [
            ("▶ Reprendre", self._resume_from_pause),
            ("📖 Encyclopédie", lambda: EncyclopediaOverlay(self.root, self.canvas, self.engine)),
            ("🏠 Menu", self.engine.show_menu),
        ]
        for i, (txt, cmd) in enumerate(btns):
            by = y0 + 120 + i * 55
            r = c.create_rectangle(WINDOW_W // 2 - 120, by - 20,
                                    WINDOW_W // 2 + 120, by + 20,
                                    fill="#224422", outline="#4a9e4a",
                                    tags="pause_overlay")
            t = c.create_text(WINDOW_W // 2, by, text=txt,
                               font=("Arial", 13, "bold"), fill=C_TEXT,
                               tags="pause_overlay")
            for item in (r, t):
                c.tag_bind(item, "<Button-1>", lambda e, f=cmd: f())

    def _resume_from_pause(self):
        self.canvas.delete("pause_overlay")
        self.engine.toggle_pause()

    def _on_left_click(self, event):
        if self.engine.state not in ("playing",):
            return
        mx, my = event.x, event.y
        if self.engine.collect_sun(mx, my):
            return
        row, col = self._pixel_to_cell(mx, my)
        if row is not None:
            self.engine.place_defender(row, col)
            self.update_hud()

    def _on_right_click(self, event):
        if self.engine.state != "playing":
            return
        mx, my = event.x, event.y
        self.engine.selected_defender = None
        row, col = self._pixel_to_cell(mx, my)
        if row is not None:
            self.engine.remove_defender(row, col)
            self.update_hud()

    def _on_mouse_move(self, event):
        if self.engine.state != "playing":
            return
        row, col = self._pixel_to_cell(event.x, event.y)
        if self.engine.hover_cell != (row, col):
            self.engine.hover_cell = (row, col)
            self._draw_grid_cells()

    def _pixel_to_cell(self, mx, my):
        col = (mx - GRID_X) // CELL_W
        row = (my - GRID_Y) // CELL_H
        if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
            return row, col
        return None, None


# ══════════════════════════════════════════════════════════════
#  BOUTIQUE INTER-NIVEAUX
# ══════════════════════════════════════════════════════════════

class ShopScreen:
    def __init__(self, root, engine):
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

        # Eco fact
        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 195,
                            text=fact, font=("Arial", 12, "italic"),
                            fill="#88ccaa", width=900)

        # Nouvelles plantes débloquées
        unlocked_now = engine.level_index  # niveau qu'on vient de finir
        new_unlocks = [d for d, data in DEFENDERS.items()
                       if data.get("unlock_level", 0) == unlocked_now + 1]
        if new_unlocks:
            canvas.create_text(WINDOW_W // 2, 240,
                                text="🌱 Nouvelles plantes débloquées !",
                                font=("Arial", 14, "bold"), fill=C_VICTORY)
            for i, d in enumerate(new_unlocks):
                canvas.create_text(WINDOW_W // 2, 265 + i * 22,
                                    text=f"{DEFENDERS[d]['emoji']}  {DEFENDERS[d]['label']} — {DEFENDERS[d]['desc']}",
                                    font=("Arial", 11), fill=C_SUN)

        # Bonus énergie
        canvas.create_text(WINDOW_W // 2, 320,
                            text="☀️ Bonus disponibles :",
                            font=("Arial", 13, "bold"), fill=C_SUN)

        bonuses = [
            ("+100 ☀️  Énergie", 100),
            ("+200 ☀️  Énergie", 200),
            ("❤️ +1 Vie", 0),
        ]
        for i, (label, sun_gain) in enumerate(bonuses):
            self._make_bonus_btn(canvas, WINDOW_W // 2 - 350 + i * 350,
                                  365, label, sun_gain, engine)

        # Stats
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

        # Boutons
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
        if "Vie" in label:
            engine.lives = min(engine.lives + 1, 5)
        else:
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


# ══════════════════════════════════════════════════════════════
#  VICTOIRE
# ══════════════════════════════════════════════════════════════

class VictoryScreen:
    def __init__(self, root, engine):
        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg="#0a1a0a", highlightthickness=0)
        canvas.pack()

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
