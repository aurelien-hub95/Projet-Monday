"""
Écran de jeu : grille, sidebar des défenseurs, HUD, gestion des événements.
"""

import tkinter as tk
from core.constants import *
from data.defenders import DEFENDERS
from data.levels import LEVELS
from ui.widgets import make_defender_card


class GameScreen:
    def __init__(self, root, engine):
        self.root   = root
        self.engine = engine

        self.canvas = tk.Canvas(root, width=WINDOW_W, height=WINDOW_H,
                                bg=LEVELS[engine.level_index]["bg_color"],
                                highlightthickness=0)
        self.canvas.pack()

        self._draw_static_bg()
        self._draw_grid_cells()
        self._draw_sidebar()
        self._draw_hud()
        self._bind_events()

    # ══════════════════════════════════════════════════════════
    #  FOND STATIQUE
    # ══════════════════════════════════════════════════════════

    def _draw_static_bg(self):
        c = self.canvas
        c.create_rectangle(0, 0, WINDOW_W, GRID_Y, fill="#0a1a0a", outline="", tags="bg")
        c.create_rectangle(0, GRID_Y + GRID_ROWS * CELL_H, WINDOW_W, WINDOW_H,
                           fill="#1a0a00", outline="", tags="bg")
        c.create_line(GRID_X, GRID_Y, GRID_X, GRID_Y + GRID_ROWS * CELL_H,
                      fill="#ff4444", width=3, dash=(8, 4), tags="bg")
        c.create_text(GRID_X + 5, GRID_Y - 10, text="⚠️ LIGNE DE DÉFENSE",
                      anchor="w", font=("Arial", 9), fill="#ff4444", tags="bg")

    # ══════════════════════════════════════════════════════════
    #  GRILLE
    # ══════════════════════════════════════════════════════════

    def _draw_grid_cells(self):
        c = self.canvas
        c.delete("grid_cell")
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x1 = GRID_X + col * CELL_W
                y1 = GRID_Y + row * CELL_H
                fill = C_GRID_EVEN if (row + col) % 2 == 0 else C_GRID_ODD
                if self.engine.hover_cell == (row, col) and self.engine.grid.is_empty(row, col):
                    fill = C_GRID_HOVER
                c.create_rectangle(x1, y1, x1 + CELL_W, y1 + CELL_H,
                                   fill=fill, outline="#2a4a2a", tags="grid_cell")
        c.tag_lower("grid_cell")
        c.tag_lower("bg")

    # ══════════════════════════════════════════════════════════
    #  SIDEBAR
    # ══════════════════════════════════════════════════════════

    def _draw_sidebar(self):
        c = self.canvas
        c.create_rectangle(0, 0, GRID_X - 5, WINDOW_H,
                           fill=C_PANEL_BG, outline=C_PANEL_BORDER, width=2,
                           tags="sidebar")
        c.create_text(GRID_X // 2, 20, text="🌿 DÉFENSEURS",
                      font=("Arial", 11, "bold"), fill=C_TEXT, tags="sidebar")
        x = GRID_X // 2
        y = 45
        for dtype, data in DEFENDERS.items():
            make_defender_card(c, self.engine, dtype, data, x, y,
                               on_click=self._on_card_click)
            y += 105

    def _on_card_click(self, dtype):
        if self.engine.sun >= DEFENDERS[dtype]["cost"]:
            self.engine.selected_defender = dtype
            self._refresh_sidebar()

    def _refresh_sidebar(self):
        c = self.canvas
        c.delete("sidebar")
        for dtype in DEFENDERS:
            c.delete(f"card_{dtype}")
        self._draw_sidebar()

    # ══════════════════════════════════════════════════════════
    #  HUD
    # ══════════════════════════════════════════════════════════

    def _draw_hud(self):
        c   = self.canvas
        eng = self.engine
        lvl = LEVELS[eng.level_index]
        c.delete("hud")

        c.create_rectangle(0, 0, WINDOW_W, GRID_Y - 5,
                           fill="#0a1a0a", outline="", tags="hud")
        c.create_text(GRID_X + 10, 18, anchor="w", text=lvl["name"],
                      font=("Arial", 12, "bold"), fill=C_TEXT, tags="hud")
        c.create_text(GRID_X + 10, 45, anchor="w",
                      text=f"☀️ Énergie : {eng.sun}",
                      font=("Arial", 14, "bold"), fill=C_SUN, tags="hud")

        hearts = "❤️" * eng.lives + "🖤" * (5 - eng.lives)
        c.create_text(GRID_X + 220, 45, anchor="w",
                      text=f"Vies : {hearts}",
                      font=("Arial", 12), fill="#ff6666", tags="hud")
        c.create_text(GRID_X + 550, 45, anchor="w",
                      text=f"🏆 Score : {eng.score}",
                      font=("Arial", 13, "bold"), fill=C_VICTORY, tags="hud")

        wt = f"Vague {eng.wave_index + 1}/{len(LEVELS[eng.level_index]['waves'])}"
        c.create_text(WINDOW_W - 10, 45, anchor="e", text=wt,
                      font=("Arial", 12, "bold"), fill=C_WAVE_TEXT, tags="hud")

        if eng.selected_defender:
            d = DEFENDERS[eng.selected_defender]
            hint = f"Sélectionné : {d['emoji']} {d['label']} (coût {d['cost']}☀️) — Clic droit pour annuler"
        else:
            hint = "Cliquez sur un défenseur à gauche pour le sélectionner"
        c.create_text(GRID_X + 10, 72, anchor="w", text=hint,
                      font=("Arial", 10), fill="#aaffaa" if eng.selected_defender else C_TEXT_DIM,
                      tags="hud")

        if eng.state == "paused":
            c.create_text(WINDOW_W // 2, 30, text="⏸ PAUSE",
                          font=("Arial", 22, "bold"), fill="#ffcc00", tags="hud")

        c.tag_raise("hud")

    def update_hud(self):
        self._draw_hud()
        self._draw_grid_cells()
        self._refresh_sidebar()

    # ══════════════════════════════════════════════════════════
    #  ÉVÉNEMENTS
    # ══════════════════════════════════════════════════════════

    def _bind_events(self):
        self.canvas.bind("<Button-1>", self._on_left_click)
        self.canvas.bind("<Button-3>", self._on_right_click)
        self.canvas.bind("<Motion>",   self._on_mouse_move)
        self.root.bind("<KeyPress-p>", lambda e: self.engine.toggle_pause())
        self.root.bind("<KeyPress-P>", lambda e: self.engine.toggle_pause())
        self.root.bind("<Escape>",     lambda e: self._on_escape())

    def _on_escape(self):
        self.engine.toggle_pause()
        if self.engine.state == "paused":
            self._show_pause_overlay()

    def _show_pause_overlay(self):
        c = self.canvas
        c.delete("pause_overlay")
        x0, y0 = WINDOW_W // 2 - 200, WINDOW_H // 2 - 150
        c.create_rectangle(x0, y0, x0 + 400, y0 + 300,
                           fill="#0a1a0a", outline="#4a9e4a", width=3,
                           tags="pause_overlay")
        c.create_text(WINDOW_W // 2, y0 + 50, text="⏸ PAUSE",
                      font=("Arial", 28, "bold"), fill="#ffcc00", tags="pause_overlay")

        btns = [("▶ Reprendre", self._resume), ("🏠 Menu", self.engine.show_menu)]
        for i, (txt, cmd) in enumerate(btns):
            by = y0 + 130 + i * 70
            r = c.create_rectangle(WINDOW_W // 2 - 120, by - 20,
                                   WINDOW_W // 2 + 120, by + 20,
                                   fill="#224422", outline="#4a9e4a", tags="pause_overlay")
            t = c.create_text(WINDOW_W // 2, by, text=txt,
                              font=("Arial", 14, "bold"), fill=C_TEXT,
                              tags="pause_overlay")
            for item in (r, t):
                c.tag_bind(item, "<Button-1>", lambda e, f=cmd: f())

    def _resume(self):
        self.canvas.delete("pause_overlay")
        self.engine.toggle_pause()

    def _on_left_click(self, event):
        if self.engine.state != "playing":
            return
        if self.engine.collect_sun(event.x, event.y):
            return
        row, col = self._pixel_to_cell(event.x, event.y)
        if row is not None:
            self.engine.place_defender(row, col)
            self.update_hud()

    def _on_right_click(self, event):
        if self.engine.state != "playing":
            return
        self.engine.selected_defender = None
        row, col = self._pixel_to_cell(event.x, event.y)
        if row is not None:
            self.engine.remove_defender(row, col)
            self.update_hud()

    def _on_mouse_move(self, event):
        if self.engine.state != "playing":
            return
        cell = self._pixel_to_cell(event.x, event.y)
        if self.engine.hover_cell != cell:
            self.engine.hover_cell = cell
            self._draw_grid_cells()

    def _pixel_to_cell(self, mx, my):
        col = (mx - GRID_X) // CELL_W
        row = (my - GRID_Y) // CELL_H
        if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
            return row, col
        return None, None
