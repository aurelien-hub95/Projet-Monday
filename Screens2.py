"""
Écrans du jeu Éco-Défenseurs vs Pollueurs :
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

        # Fond animé (étoiles / particules)
        self._canvas = canvas
        self._particles = [(random.randint(0, WINDOW_W),
                            random.randint(0, WINDOW_H),
                            random.uniform(0.3, 1.5)) for _ in range(80)]
        self._draw_bg()
        self._animate_bg()

        # Titre
        canvas.create_text(WINDOW_W // 2, 80,
                            text="🌿 ÉCO-DÉFENSEURS", font=("Arial", 52, "bold"),
                            fill=C_VICTORY)
        canvas.create_text(WINDOW_W // 2, 140,
                            text="vs  POLLUEURS 🏭",
                            font=("Arial", 36, "bold"), fill="#ff6644")
        canvas.create_text(WINDOW_W // 2, 190,
                            text="Défendez la planète contre l'invasion des pollueurs !",
                            font=("Arial", 14), fill=C_TEXT_DIM)

        # Eco fact aléatoire
        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 240,
                            text=fact, font=("Arial", 11, "italic"),
                            fill="#88ccaa", width=800)

        # Boutons de niveaux
        canvas.create_text(WINDOW_W // 2, 295,
                            text="— Choisissez un niveau —",
                            font=("Arial", 14), fill=C_TEXT_DIM)

        colors = ["#2a7a2a", "#2a4a8a", "#8a3a1a"]
        for i, lvl in enumerate(LEVELS):
            y = 330 + i * 70
            self._make_button(canvas, WINDOW_W // 2, y,
                              lvl["name"], colors[i],
                              command=lambda idx=i: engine.start_game(idx))

        # High score
        if engine.high_score > 0:
            canvas.create_text(WINDOW_W // 2, 555,
                                text=f"🏆 Meilleur score : {engine.high_score}",
                                font=("Arial", 13, "bold"), fill=C_SUN)

        # Instructions
        instrs = [
            "🖱️  Clic gauche  = sélectionner + placer un défenseur",
            "🖱️  Clic droit   = vendre un défenseur (remboursement 50%)",
            "☀️   Cliquez sur les soleils pour collecter de l'énergie",
            "⏸️   P = Pause",
        ]
        canvas.create_text(WINDOW_W // 2, 600,
                            text="  |  ".join(instrs),
                            font=("Arial", 9), fill=C_TEXT_DIM, width=1150)

    def _make_button(self, canvas, x, y, text, color, command):
        w, h = 500, 50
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
#  ÉCRAN DE JEU
# ══════════════════════════════════════════════════════════════

class GameScreen:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine
        self._selected_btn_ids = {}

        # Canvas principal
        self.canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                                bg=LEVELS[engine.level_index]["bg_color"],
                                highlightthickness=0)
        self.canvas.pack()

        self._draw_static_bg()
        self._draw_grid_cells()
        self._draw_sidebar()
        self._draw_hud()
        self._bind_events()

    # ── Fond statique ──────────────────────────────────────────

    def _draw_static_bg(self):
        c = self.canvas
        # Ciel
        c.create_rectangle(0, 0, WINDOW_W, GRID_Y,
                            fill="#0a1a0a", outline="", tags="bg")
        # Sol
        c.create_rectangle(0, GRID_Y + GRID_ROWS * CELL_H,
                            WINDOW_W, WINDOW_H,
                            fill="#1a0a00", outline="", tags="bg")
        # Ligne d'arrivée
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
                if occupied:
                    pass  # Le défenseur se dessine par-dessus
        c.tag_lower("grid_cell")
        c.tag_lower("bg")

    # ── Panneau latéral gauche ─────────────────────────────────

    def _draw_sidebar(self):
        c = self.canvas
        # Fond panneau
        c.create_rectangle(0, 0, GRID_X - 5, WINDOW_H,
                            fill=C_PANEL_BG, outline=C_PANEL_BORDER,
                            width=2, tags="sidebar")
        c.create_text(GRID_X // 2, 20, text="🌿 DÉFENSEURS",
                       font=("Arial", 11, "bold"), fill=C_TEXT, tags="sidebar")

        y = 45
        for dtype, data in DEFENDERS.items():
            self._draw_card(c, dtype, data, y)
            y += 105

    def _draw_card(self, c, dtype, data, y):
        x = GRID_X // 2
        selected = self.engine.selected_defender == dtype
        affordable = self.engine.sun >= data["cost"]

        bg = "#224422" if not selected else "#3a7a3a"
        border = "#4a9e4a" if selected else ("#2a5a2a" if affordable else "#444444")
        text_col = C_TEXT if affordable else "#666666"

        x1, y1 = x - 85, y
        x2, y2 = x + 85, y + 95

        rect = c.create_rectangle(x1, y1, x2, y2,
                                    fill=bg, outline=border, width=2,
                                    tags=f"card_{dtype}")
        # Emoji grand
        c.create_text(x - 50, y + 28, text=data["emoji"],
                       font=("Arial", 28), tags=f"card_{dtype}")
        # Nom
        c.create_text(x + 10, y + 12, text=data["label"].split(" ", 1)[-1],
                       font=("Arial", 9, "bold"), fill=text_col, anchor="w",
                       tags=f"card_{dtype}")
        # Description
        c.create_text(x + 10, y + 30, text=data["desc"],
                       font=("Arial", 8), fill=C_TEXT_DIM, anchor="w",
                       width=90, tags=f"card_{dtype}")
        # Coût
        cost_col = C_SUN if affordable else "#886600"
        c.create_text(x + 10, y + 58, text=f"☀️ {data['cost']}",
                       font=("Arial", 10, "bold"), fill=cost_col, anchor="w",
                       tags=f"card_{dtype}")
        # HP
        c.create_text(x + 60, y + 58, text=f"❤️ {data['hp']}",
                       font=("Arial", 9), fill="#aa4444", anchor="w",
                       tags=f"card_{dtype}")

        # Bind clics
        for item in c.find_withtag(f"card_{dtype}"):
            c.tag_bind(item, "<Button-1>",
                       lambda e, d=dtype: self._on_card_click(d))
            c.tag_bind(item, "<Enter>",
                       lambda e, r=rect: c.itemconfig(r, fill="#2a5a2a"))
            c.tag_bind(item, "<Leave>",
                       lambda e, r=rect, b=bg: c.itemconfig(r, fill=b))

    def _on_card_click(self, dtype):
        if self.engine.sun >= DEFENDERS[dtype]["cost"]:
            self.engine.selected_defender = dtype
            self._refresh_sidebar()

    def _refresh_sidebar(self):
        self.canvas.delete("sidebar")
        self.canvas.delete("card_*")
        for dtype in DEFENDERS:
            self.canvas.delete(f"card_{dtype}")
        self._draw_sidebar()

    # ── HUD (haut de l'écran) ──────────────────────────────────

    def _draw_hud(self):
        c = self.canvas
        c.delete("hud")
        eng = self.engine
        lvl = LEVELS[eng.level_index]

        # Bande HUD
        c.create_rectangle(0, 0, WINDOW_W, GRID_Y - 5,
                            fill="#0a1a0a", outline="", tags="hud")

        # Niveau
        c.create_text(GRID_X + 10, 18, anchor="w",
                       text=lvl["name"],
                       font=("Arial", 12, "bold"), fill=C_TEXT, tags="hud")

        # Énergie solaire
        c.create_text(GRID_X + 10, 45, anchor="w",
                       text=f"☀️ Énergie : {eng.sun}",
                       font=("Arial", 14, "bold"), fill=C_SUN, tags="hud")

        # Vies
        hearts = "❤️" * eng.lives + "🖤" * (5 - eng.lives)
        c.create_text(GRID_X + 220, 45, anchor="w",
                       text=f"Vies : {hearts}",
                       font=("Arial", 12), fill="#ff6666", tags="hud")

        # Score
        c.create_text(GRID_X + 550, 45, anchor="w",
                       text=f"🏆 Score : {eng.score}",
                       font=("Arial", 13, "bold"), fill=C_VICTORY, tags="hud")

        # Vague
        wt = f"Vague {eng.wave_index + 1}/{len(LEVELS[eng.level_index]['waves'])}"
        c.create_text(WINDOW_W - 10, 45, anchor="e",
                       text=wt, font=("Arial", 12, "bold"),
                       fill=C_WAVE_TEXT, tags="hud")

        # Défenseur sélectionné
        if eng.selected_defender:
            d = DEFENDERS[eng.selected_defender]
            c.create_text(GRID_X + 10, 72, anchor="w",
                           text=f"Sélectionné : {d['emoji']} {d['label']} (coût {d['cost']}☀️) — Clic D pour annuler",
                           font=("Arial", 10), fill="#aaffaa", tags="hud")
        else:
            c.create_text(GRID_X + 10, 72, anchor="w",
                           text="Cliquez sur un défenseur à gauche pour le sélectionner",
                           font=("Arial", 10), fill=C_TEXT_DIM, tags="hud")

        # Pause
        state_txt = "⏸ PAUSE" if eng.state == "paused" else ""
        c.create_text(WINDOW_W // 2, 30, text=state_txt,
                       font=("Arial", 22, "bold"), fill="#ffcc00", tags="hud")

        c.tag_raise("hud")

    def update_hud(self):
        self._draw_hud()
        self._draw_grid_cells()
        self._refresh_sidebar()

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
            ("▶ Reprendre", lambda: self._resume_from_pause()),
            ("🏠 Menu", lambda: self.engine.show_menu()),
        ]
        for i, (txt, cmd) in enumerate(btns):
            by = y0 + 130 + i * 70
            r = c.create_rectangle(WINDOW_W // 2 - 120, by - 20,
                                    WINDOW_W // 2 + 120, by + 20,
                                    fill="#224422", outline="#4a9e4a",
                                    tags="pause_overlay")
            t = c.create_text(WINDOW_W // 2, by, text=txt,
                               font=("Arial", 14, "bold"), fill=C_TEXT,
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

        # Essai collecte soleil en premier
        if self.engine.collect_sun(mx, my):
            return

        # Clic sur la grille ?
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
        self.level_index = engine.level_index   # Niveau complété

        canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                           bg=C_BG, highlightthickness=0)
        canvas.pack()

        next_lvl = LEVELS[engine.level_index + 1] if engine.level_index + 1 < len(LEVELS) else None

        # Titre
        canvas.create_text(WINDOW_W // 2, 50,
                            text=f"🎉 Niveau {engine.level_index + 1} terminé !",
                            font=("Arial", 32, "bold"), fill=C_VICTORY)
        canvas.create_text(WINDOW_W // 2, 100,
                            text=f"Score : {engine.score}  |  Pollueurs éliminés : {engine.stats['pollueurs_elimines']}  |  Soleils : {engine.stats['soleils_collectes']}",
                            font=("Arial", 13), fill=C_TEXT_DIM)

        if next_lvl:
            canvas.create_text(WINDOW_W // 2, 150,
                                text=f"Prochain : {next_lvl['name']}",
                                font=("Arial", 16, "bold"), fill=C_TEXT)

        # Eco fact
        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 210,
                            text=fact, font=("Arial", 12, "italic"),
                            fill="#88ccaa", width=900)

        # Bonus énergie (shop simplifié)
        canvas.create_text(WINDOW_W // 2, 280,
                            text="☀️ Bonus d'énergie disponibles :",
                            font=("Arial", 14, "bold"), fill=C_SUN)

        bonuses = [
            ("+100 ☀️  Énergie", 0, 100),
            ("+200 ☀️  Énergie", 0, 200),
            ("❤️ +1 Vie", 0, 0),
        ]
        for i, (label, cost, sun_gain) in enumerate(bonuses):
            self._make_bonus_btn(canvas, WINDOW_W // 2 - 350 + i * 350,
                                  330, label, sun_gain, engine)

        # Stats
        canvas.create_text(WINDOW_W // 2, 430,
                            text="📊 Statistiques de la partie :",
                            font=("Arial", 13, "bold"), fill=C_TEXT)
        stats_lines = [
            f"🏭 Pollueurs éliminés : {engine.stats['pollueurs_elimines']}",
            f"🌿 Défenseurs perdus  : {engine.stats['defenders_perdus']}",
            f"☀️  Énergie collectée  : {engine.stats['soleils_collectes']}",
            f"🌊 Vagues survivées   : {engine.stats['vagues_survivees']}",
        ]
        for j, line in enumerate(stats_lines):
            canvas.create_text(WINDOW_W // 2, 460 + j * 28,
                                text=line, font=("Arial", 12), fill=C_TEXT_DIM)

        # Bouton continuer
        self._make_btn(canvas, WINDOW_W // 2, 600, "➡️  Continuer",
                        "#2a7a2a", lambda: engine.start_game(engine.level_index + 1))
        self._make_btn(canvas, WINDOW_W // 2 + 300, 600, "🏠 Menu",
                        "#4a2a1a", engine.show_menu)

    def _make_bonus_btn(self, canvas, x, y, label, sun, engine):
        r = canvas.create_rectangle(x - 140, y - 30, x + 140, y + 30,
                                     fill="#1a3a1a", outline="#4a9e4a", width=2)
        t = canvas.create_text(x, y, text=label,
                                 font=("Arial", 13, "bold"), fill=C_SUN)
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
        r = canvas.create_rectangle(x - 150, y - 25, x + 150, y + 25,
                                     fill=color, outline="#aaffaa", width=2)
        t = canvas.create_text(x, y, text=text,
                                 font=("Arial", 14, "bold"), fill="white")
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

        # Animation confettis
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
        canvas.create_text(WINDOW_W // 2, 300,
                            text=f"Score final : {engine.score}  |  Meilleur : {engine.high_score}",
                            font=("Arial", 16), fill=C_SUN)

        # Stats
        lines = [
            f"🏭 {engine.stats['pollueurs_elimines']} pollueurs éliminés",
            f"🌿 {engine.stats['defenders_perdus']} défenseurs perdus",
            f"☀️  {engine.stats['soleils_collectes']} énergie récoltée",
        ]
        for i, l in enumerate(lines):
            canvas.create_text(WINDOW_W // 2, 355 + i * 35,
                                text=l, font=("Arial", 14), fill=C_TEXT_DIM)

        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 490,
                            text=fact, font=("Arial", 12, "italic"),
                            fill="#88ccaa", width=900)

        self._make_btn(canvas, WINDOW_W // 2 - 180, 570, "🔄 Rejouer",
                        "#2a6a2a", lambda: engine.start_game(0))
        self._make_btn(canvas, WINDOW_W // 2 + 180, 570, "🏠 Menu",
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
                            text="Les pollueurs ont envahi la planète...",
                            font=("Arial", 18), fill="#cc8888")
        canvas.create_text(WINDOW_W // 2, 290,
                            text=f"Score : {engine.score}  |  Meilleur : {engine.high_score}",
                            font=("Arial", 15), fill=C_SUN)

        lines = [
            f"🏭 {engine.stats['pollueurs_elimines']} pollueurs éliminés",
            f"🌿 {engine.stats['defenders_perdus']} défenseurs perdus",
            f"🌊 {engine.stats['vagues_survivees']} vagues survivées",
        ]
        for i, l in enumerate(lines):
            canvas.create_text(WINDOW_W // 2, 340 + i * 35,
                                text=l, font=("Arial", 14), fill=C_TEXT_DIM)

        canvas.create_text(WINDOW_W // 2, 460,
                            text="💡 Conseil : Placez des tournesols pour avoir plus d'énergie !",
                            font=("Arial", 13, "italic"), fill="#88aacc")

        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 510,
                            text=fact, font=("Arial", 11, "italic"),
                            fill="#88ccaa", width=900)

        self._make_btn(canvas, WINDOW_W // 2 - 180, 590, "🔄 Réessayer",
                        "#6a2a2a", lambda: engine.start_game(engine.level_index))
        self._make_btn(canvas, WINDOW_W // 2 + 180, 590, "🏠 Menu",
                        "#4a2a1a", engine.show_menu)



    def _make_btn(self, canvas, x, y, text, color, cmd):
        r = canvas.create_rectangle(x - 140, y - 28, x + 140, y + 28,
                                     fill=color, outline="#ffaaaa", width=2)
        t = canvas.create_text(x, y, text=text,
                                 font=("Arial", 14, "bold"), fill="white")
        for item in (r, t):
            canvas.tag_bind(item, "<Button-1>", lambda e: cmd())