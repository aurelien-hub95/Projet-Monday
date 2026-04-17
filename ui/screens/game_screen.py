import tkinter as tk
import random
import time
from core.constants import *


class GameScreen:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine

        self.canvas = tk.Canvas(
            root,
            width=WINDOW_W,
            height=WINDOW_H,
            bg=LEVELS[engine.level_index]["bg_color"],
            highlightthickness=0
        )
        self.canvas.pack()

        self._draw_static_bg()
        self._draw_grid_cells()
        self._draw_defender_bar()
        self._draw_hud()
        self._bind_events()

    def _draw_static_bg(self):
        c = self.canvas
        grid_bottom = GRID_Y + GRID_ROWS * CELL_H
        right_x = GRID_X + GRID_COLS * CELL_W

        c.create_rectangle(0, 0, WINDOW_W, GRID_Y, fill="#0a1a0a", outline="", tags="bg")
        c.create_rectangle(0, grid_bottom, WINDOW_W, WINDOW_H, fill="#1a0a00", outline="", tags="bg")

        c.create_rectangle(
            GARDEN_X, GRID_Y, GARDEN_X + GARDEN_W, grid_bottom,
            fill="#214d22", outline="", tags="bg"
        )
        c.create_oval(
            GARDEN_X - 10, grid_bottom - 120,
            GARDEN_X + GARDEN_W + 18, grid_bottom + 25,
            fill="#2d6d2f", outline="", tags="bg"
        )
        c.create_oval(
            GARDEN_X + 10, grid_bottom - 80,
            GARDEN_X + GARDEN_W - 8, grid_bottom + 18,
            fill="#377d39", outline="", tags="bg"
        )

        self._draw_left_garden()

        if self.engine.level_index == 0:
            self._draw_right_forest_strip(right_x, grid_bottom)
        elif self.engine.level_index == 1:
            self._draw_right_water_strip(right_x, grid_bottom)
        else:
            self._draw_right_toxic_strip(right_x, grid_bottom)

        c.create_line(
            GRID_X, GRID_Y, GRID_X, grid_bottom,
            fill="#ff4444", width=3, dash=(8, 4), tags="bg"
        )
        c.create_text(
            GRID_X + 5, GRID_Y - 10,
            text="⚠️ LIGNE DE DÉFENSE",
            anchor="w",
            font=("Arial", 9),
            fill="#ff4444",
            tags="bg"
        )

    def _draw_left_garden(self):
        c = self.canvas
        bottom = GRID_Y + GRID_ROWS * CELL_H

        c.create_polygon(
            GARDEN_X + 86, bottom - 4,
            GARDEN_X + 56, bottom - 82,
            GARDEN_X + 88, bottom - 96,
            GARDEN_X + 126, bottom - 4,
            fill="#c8b08a", outline="", tags="bg"
        )

        self._draw_small_house(GARDEN_X + 72, GRID_Y + 150, "#d9784f", "#dce4e8", "#8a5d35")
        self._draw_tree(GARDEN_X + 116, GRID_Y + 214, 0.78)

        self._draw_bush(GARDEN_X + 14, bottom - 66, GARDEN_X + 68, bottom - 16, "#2f7c30")
        self._draw_bush(GARDEN_X + 58, bottom - 58, GARDEN_X + 118, bottom - 14, "#389038")
        self._draw_bush(GARDEN_X + 106, bottom - 64, GARDEN_X + 162, bottom - 16, "#307330")

        self._draw_flower(GARDEN_X + 28, bottom - 34, "#ff8fab", "#fff2a8")
        self._draw_flower(GARDEN_X + 48, bottom - 26, "#ffd166", "#fff2a8")
        self._draw_flower(GARDEN_X + 72, bottom - 38, "#ff8fab", "#fff2a8")
        self._draw_flower(GARDEN_X + 96, bottom - 28, "#ffd166", "#fff2a8")
        self._draw_flower(GARDEN_X + 122, bottom - 36, "#ff8fab", "#fff2a8")
        self._draw_flower(GARDEN_X + 144, bottom - 28, "#ffd166", "#fff2a8")

    def _draw_right_forest_strip(self, x, grid_bottom):
        c = self.canvas
        c.create_rectangle(x, GRID_Y, WINDOW_W, grid_bottom, fill="#2b5a2b", outline="", tags="bg")
        c.create_oval(x - 18, grid_bottom - 140, WINDOW_W + 20, grid_bottom + 18, fill="#347334", outline="", tags="bg")
        c.create_oval(x + 8, grid_bottom - 92, WINDOW_W + 10, grid_bottom + 14, fill="#3f8640", outline="", tags="bg")

        self._draw_bush(x + 8, grid_bottom - 60, x + 48, grid_bottom - 12, "#2f7d2f")
        self._draw_bush(x + 34, grid_bottom - 54, x + 78, grid_bottom - 10, "#389038")

        self._draw_flower(x + 20, grid_bottom - 30, "#ff8fab", "#fff2a8")
        self._draw_flower(x + 42, grid_bottom - 22, "#ffd166", "#fff2a8")
        self._draw_flower(x + 62, grid_bottom - 30, "#ff8fab", "#fff2a8")

    def _draw_right_water_strip(self, x, grid_bottom):
        c = self.canvas
        c.create_rectangle(x, GRID_Y, WINDOW_W, grid_bottom, fill="#1d5a73", outline="", tags="bg")
        c.create_oval(x - 10, GRID_Y + 40, WINDOW_W + 18, GRID_Y + 120, fill="#2f7fa2", outline="", tags="bg")
        c.create_oval(x - 6, GRID_Y + 120, WINDOW_W + 14, GRID_Y + 200, fill="#3f95bb", outline="", tags="bg")
        c.create_oval(x - 10, GRID_Y + 210, WINDOW_W + 18, GRID_Y + 290, fill="#2f7fa2", outline="", tags="bg")
        c.create_oval(x - 6, GRID_Y + 300, WINDOW_W + 14, GRID_Y + 380, fill="#3f95bb", outline="", tags="bg")
        c.create_oval(x - 10, GRID_Y + 390, WINDOW_W + 18, grid_bottom - 8, fill="#2f7fa2", outline="", tags="bg")

        c.create_arc(x + 10, GRID_Y + 72, x + 44, GRID_Y + 96, start=0, extent=180, style="arc", outline="#d7f3ff", width=2, tags="bg")
        c.create_arc(x + 36, GRID_Y + 152, x + 70, GRID_Y + 176, start=0, extent=180, style="arc", outline="#d7f3ff", width=2, tags="bg")
        c.create_arc(x + 16, GRID_Y + 246, x + 50, GRID_Y + 270, start=0, extent=180, style="arc", outline="#d7f3ff", width=2, tags="bg")
        c.create_arc(x + 40, GRID_Y + 338, x + 74, GRID_Y + 362, start=0, extent=180, style="arc", outline="#d7f3ff", width=2, tags="bg")
        c.create_arc(x + 18, GRID_Y + 424, x + 52, GRID_Y + 448, start=0, extent=180, style="arc", outline="#d7f3ff", width=2, tags="bg")

    def _draw_right_toxic_strip(self, x, grid_bottom):
        c = self.canvas
        c.create_rectangle(x, GRID_Y, WINDOW_W, grid_bottom, fill="#554960", outline="", tags="bg")

        c.create_oval(x - 8, GRID_Y + 36, WINDOW_W + 20, GRID_Y + 116, fill="#6a6070", outline="", tags="bg")
        c.create_oval(x + 10, GRID_Y + 82, WINDOW_W + 10, GRID_Y + 150, fill="#78817a", outline="", tags="bg")

        c.create_oval(x - 10, GRID_Y + 178, WINDOW_W + 18, GRID_Y + 266, fill="#646a67", outline="", tags="bg")
        c.create_oval(x + 4, GRID_Y + 224, WINDOW_W + 6, GRID_Y + 292, fill="#7b8b79", outline="", tags="bg")

        c.create_oval(x - 8, GRID_Y + 326, WINDOW_W + 16, GRID_Y + 404, fill="#69606f", outline="", tags="bg")
        c.create_oval(x + 8, GRID_Y + 372, WINDOW_W + 10, GRID_Y + 438, fill="#7a8774", outline="", tags="bg")

        c.create_oval(x - 12, GRID_Y + 454, WINDOW_W + 16, grid_bottom - 8, fill="#666d63", outline="", tags="bg")
        c.create_oval(x + 10, GRID_Y + 494, WINDOW_W + 8, grid_bottom + 8, fill="#7a8573", outline="", tags="bg")

    def _draw_small_house(self, x, y, roof, wall, door):
        c = self.canvas
        c.create_polygon(
            x - 42, y + 42, x + 8, y + 6, x + 58, y + 42, x + 8, y + 78,
            fill=roof, outline="", tags="bg"
        )
        c.create_rectangle(x - 26, y + 42, x + 40, y + 110, fill=wall, outline="", tags="bg")
        c.create_rectangle(x + 8, y + 62, x + 26, y + 110, fill=door, outline="", tags="bg")
        c.create_oval(x + 20, y + 84, x + 24, y + 88, fill="#f2de81", outline="", tags="bg")
        c.create_rectangle(x - 14, y + 58, x + 1, y + 88, fill="#a7d4f6", outline="#6d5339", width=1, tags="bg")
        c.create_rectangle(x + 22, y + 18, x + 34, y + 44, fill="#b4532f", outline="", tags="bg")
        c.create_oval(x + 18, y + 12, x + 36, y + 22, fill="#ececec", outline="", tags="bg")

    def _draw_tree(self, x, y, scale=1.0):
        c = self.canvas
        c.create_polygon(
            x - 8 * scale, y,
            x - 18 * scale, y + 62 * scale,
            x - 2 * scale, y + 76 * scale,
            x + 10 * scale, y + 60 * scale,
            x + 20 * scale, y + 78 * scale,
            x + 34 * scale, y + 68 * scale,
            x + 16 * scale, y,
            fill="#71451e", outline="", tags="bg"
        )
        c.create_oval(x - 34 * scale, y - 28 * scale, x + 10 * scale, y + 12 * scale, fill="#67b84f", outline="", tags="bg")
        c.create_oval(x - 8 * scale, y - 34 * scale, x + 38 * scale, y + 12 * scale, fill="#5cad47", outline="", tags="bg")
        c.create_oval(x - 24 * scale, y - 2 * scale, x + 28 * scale, y + 30 * scale, fill="#72c75a", outline="", tags="bg")

    def _draw_bush(self, x1, y1, x2, y2, color):
        c = self.canvas
        mid = (x1 + x2) // 2
        c.create_oval(x1, y1 + 8, mid, y2, fill=color, outline="", tags="bg")
        c.create_oval(mid - 18, y1, x2, y2, fill=color, outline="", tags="bg")
        c.create_oval(x1 + 16, y1 - 4, x2 - 16, y2 - 6, fill=color, outline="", tags="bg")

    def _draw_flower(self, x, y, petal, center):
        c = self.canvas
        c.create_line(x, y + 10, x, y - 8, fill="#3f9a3f", width=2, tags="bg")
        c.create_oval(x - 7, y - 16, x + 1, y - 8, fill=petal, outline="", tags="bg")
        c.create_oval(x - 1, y - 16, x + 7, y - 8, fill=petal, outline="", tags="bg")
        c.create_oval(x - 8, y - 10, x, y - 2, fill=petal, outline="", tags="bg")
        c.create_oval(x, y - 10, x + 8, y - 2, fill=petal, outline="", tags="bg")
        c.create_oval(x - 4, y - 12, x + 4, y - 4, fill=center, outline="", tags="bg")

    def _draw_grid_cells(self):
        c = self.canvas
        c.delete("grid_cell")
        level = self.engine.level_index
        shovel_mode = self.engine.selected_defender == "__shovel__"

        # Couleurs de cases selon le niveau
        if level == 0:  # Forêt
            even_col, odd_col = "#1a3a1a", "#1f4020"
            hover_col = "#2a5a2a"
            occupied_border = "#66cc44"
            shovel_hover = "#aa3300"
        elif level == 1:  # Rivière
            even_col, odd_col = "#0d2a3a", "#0e3244"
            hover_col = "#1a4a6a"
            occupied_border = "#44aacc"
            shovel_hover = "#cc6600"
        else:  # Ville toxique
            even_col, odd_col = "#1a1222", "#22182a"
            hover_col = "#3a2a4a"
            occupied_border = "#9944cc"
            shovel_hover = "#cc2200"

        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x1 = GRID_X + col * CELL_W
                y1 = GRID_Y + row * CELL_H
                x2 = x1 + CELL_W
                y2 = y1 + CELL_H
                fill = even_col if (row + col) % 2 == 0 else odd_col
                hover = self.engine.hover_cell == (row, col)
                occupied = self.engine.grid[row][col] is not None

                if hover and not occupied:
                    fill = shovel_hover if shovel_mode else hover_col

                border_col = "#2a4a2a"
                border_w = 1
                if occupied:
                    border_col = shovel_hover if (hover and shovel_mode) else occupied_border
                    border_w = 2

                c.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill,
                    outline=border_col,
                    width=border_w,
                    tags="grid_cell"
                )

                # Petite croix rouge sur case occupée en mode pelle au survol
                if hover and occupied and shovel_mode:
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    c.create_line(cx - 12, cy - 12, cx + 12, cy + 12, fill="#ff4400", width=3, tags="grid_cell")
                    c.create_line(cx + 12, cy - 12, cx - 12, cy + 12, fill="#ff4400", width=3, tags="grid_cell")

        c.tag_lower("grid_cell")
        c.tag_lower("bg")

        # Curseur
        if shovel_mode:
            self.canvas.config(cursor="X_cursor")
        elif self.engine.selected_defender:
            self.canvas.config(cursor="crosshair")
        else:
            self.canvas.config(cursor="")

    def _draw_defender_bar(self):
        c = self.canvas
        c.delete("defender_bar")

        c.create_rectangle(
            0, 50, WINDOW_W, 133,
            fill="#0d200d",
            outline="#2a5a2a",
            width=1,
            tags="defender_bar"
        )

        # Prend le max entre high_level (complétés) et level_index courant
        unlocked = max(getattr(self.engine, "high_level", 0), self.engine.level_index)

        card_w = 112
        card_h = 74
        start_x = 10
        y = 53

        for i, (dtype, data) in enumerate(DEFENDERS.items()):
            x = start_x + i * (card_w + 4)
            locked = data.get("unlock_level", 0) > unlocked
            self._draw_defender_card(c, dtype, data, x, y, card_w, card_h, locked)

        ex = WINDOW_W - 115
        ey = 91
        r = c.create_rectangle(
            ex - 100, ey - 28, ex + 100, ey + 28,
            fill="#1a3a5a",
            outline="#4a8aaa",
            width=2,
            tags="defender_bar"
        )
        t = c.create_text(
            ex, ey,
            text="📖 Encyclopédie",
            font=("Arial", 11, "bold"),
            fill="#aaddff",
            tags="defender_bar"
        )
        for item in (r, t):
            c.tag_bind(item, "<Button-1>", lambda e: EncyclopediaOverlay(self.root, self.canvas, self.engine))
            c.tag_bind(item, "<Enter>", lambda e, ri=r: c.itemconfig(ri, fill="#2a5a8a"))
            c.tag_bind(item, "<Leave>", lambda e, ri=r: c.itemconfig(ri, fill="#1a3a5a"))

        # Bouton pelle
        shovel_x = WINDOW_W - 240
        shovel_y = 91
        shovel_selected = self.engine.selected_defender == "__shovel__"
        shovel_bg = "#7a2a00" if shovel_selected else "#3a1a00"
        shovel_border = "#ffaa44" if shovel_selected else "#aa5522"
        sr = c.create_rectangle(
            shovel_x - 34, shovel_y - 28, shovel_x + 34, shovel_y + 28,
            fill=shovel_bg, outline=shovel_border, width=2,
            tags="defender_bar"
        )
        # Dessiner une pelle en canvas
        # Manche
        c.create_line(shovel_x, shovel_y + 20, shovel_x + 4, shovel_y - 18,
                      fill="#c8a060", width=3, tags="defender_bar")
        # Tête de la pelle
        c.create_polygon(
            shovel_x - 8, shovel_y - 14,
            shovel_x + 16, shovel_y - 20,
            shovel_x + 20, shovel_y - 8,
            shovel_x + 4, shovel_y - 4,
            fill="#aaaaaa", outline="#666666", width=1,
            tags="defender_bar"
        )
        # Bord tranchant
        c.create_line(shovel_x - 8, shovel_y - 14, shovel_x + 20, shovel_y - 8,
                      fill="#dddddd", width=1, tags="defender_bar")
        if shovel_selected:
            c.create_rectangle(
                shovel_x - 32, shovel_y + 20, shovel_x + 32, shovel_y + 26,
                fill="#ff6600", outline="", tags="defender_bar"
            )
        lbl = c.create_text(
            shovel_x, shovel_y + 12,
            text="Pelle",
            font=("Arial", 7, "bold"),
            fill="#ffcc88" if shovel_selected else "#aa7744",
            tags="defender_bar"
        )
        for item in (sr, lbl):
            c.tag_bind(item, "<Button-1>", lambda e: self._on_shovel_click())
            c.tag_bind(item, "<Enter>", lambda e, ri=sr: c.itemconfig(ri, fill="#5a2a00"))
            c.tag_bind(item, "<Leave>", lambda e, ri=sr, bg=shovel_bg: c.itemconfig(ri, fill=bg))

    def _draw_defender_card(self, c, dtype, data, x, y, w, h, locked):
        selected = self.engine.selected_defender == dtype
        affordable = self.engine.sun >= data["cost"]

        if locked:
            bg = "#111111"
            border = "#333333"
        elif selected:
            bg = "#3a7a3a"
            border = "#88ff88"
        elif affordable:
            bg = "#1a3a1a"
            border = "#4a9e4a"
        else:
            bg = "#1a1a1a"
            border = "#444444"

        card_tag = f"card_{dtype}"

        rect = c.create_rectangle(
            x, y, x + w, y + h,
            fill=bg,
            outline=border,
            width=2,
            tags=("defender_bar", card_tag)
        )

        if locked:
            c.create_text(x + w // 2, y + h // 2, text="🔒", font=("Arial", 20), tags=("defender_bar", card_tag))
        else:
            text_col = C_TEXT if affordable else "#555555"
            cost_col = C_SUN if affordable else "#886600"

            c.create_text(x + 22, y + h // 2 - 5, text=data["emoji"], font=("Arial", 22), tags=("defender_bar", card_tag))
            short = data["label"].split(" ", 1)[-1]
            c.create_text(x + 38, y + 12, text=short, font=("Arial", 7, "bold"), fill=text_col, anchor="w", tags=("defender_bar", card_tag))
            c.create_text(x + 38, y + 26, text=f"☀️ {data['cost']}", font=("Arial", 8, "bold"), fill=cost_col, anchor="w", tags=("defender_bar", card_tag))
            c.create_text(x + 38, y + 40, text=f"❤️ {data['hp']}", font=("Arial", 7), fill="#aa4444", anchor="w", tags=("defender_bar", card_tag))

            if selected:
                c.create_rectangle(x + 2, y + h - 8, x + w - 2, y + h - 2, fill="#00ff88", outline="", tags=("defender_bar", card_tag))

        if not locked:
            c.tag_bind(card_tag, "<Button-1>", lambda e, d=dtype: self._on_card_click(d))
            c.tag_bind(card_tag, "<Enter>", lambda e, r=rect: c.itemconfig(r, fill="#2a5a2a"))
            c.tag_bind(card_tag, "<Leave>", lambda e, r=rect, b=bg: c.itemconfig(r, fill=b))

    def _on_shovel_click(self):
        if self.engine.selected_defender == "__shovel__":
            self.engine.selected_defender = None
        else:
            self.engine.selected_defender = "__shovel__"
        self._refresh_defender_bar()

    def _on_card_click(self, dtype):
        # Reclique sur la même carte = désélectionne
        if self.engine.selected_defender == dtype:
            self.engine.selected_defender = None
            self._refresh_defender_bar()
            return
        # Désélectionne la pelle si on choisit une plante
        if self.engine.selected_defender == "__shovel__":
            self.engine.selected_defender = None
        if self.engine.sun >= DEFENDERS[dtype]["cost"]:
            self.engine.selected_defender = dtype
            self._refresh_defender_bar()

    def _refresh_defender_bar(self):
        self.canvas.delete("defender_bar")
        self._draw_defender_bar()

    def _draw_hud(self):
        c = self.canvas
        c.delete("hud")
        eng = self.engine
        lvl = LEVELS[eng.level_index]

        c.create_rectangle(0, 0, WINDOW_W, 52, fill="#060f06", outline="", tags="hud")

        c.create_text(10, 14, anchor="w", text=lvl["name"], font=("Arial", 11, "bold"), fill=C_TEXT, tags="hud")
        c.create_text(10, 36, anchor="w", text=f"☀️ {eng.sun}", font=("Arial", 14, "bold"), fill=C_SUN, tags="hud")

        hearts = "❤️" * eng.lives + "🖤" * (5 - eng.lives)
        c.create_text(220, 28, anchor="w", text=f"Vies : {hearts}", font=("Arial", 11), fill="#ff6666", tags="hud")

        c.create_text(520, 28, anchor="w", text=f"🏆 {eng.score}", font=("Arial", 13, "bold"), fill=C_VICTORY, tags="hud")

        wt = f"Vague {eng.wave_index + 1}/{len(LEVELS[eng.level_index]['waves'])}"
        c.create_text(WINDOW_W - 10, 28, anchor="e", text=wt, font=("Arial", 12, "bold"), fill=C_WAVE_TEXT, tags="hud")

        bar_x1 = 720
        bar_x2 = 1030
        bar_y1 = 14
        bar_y2 = 32
        ratio = eng.garden_hp / eng.garden_max_hp if eng.garden_max_hp else 0
        fill_col = "#2dd45f" if ratio > 0.6 else ("#ffb347" if ratio > 0.3 else "#ff5b5b")

        c.create_text(bar_x1 - 10, 23, text="Santé jardin", anchor="e", font=("Arial", 10, "bold"), fill="#dbffd2", tags="hud")
        c.create_rectangle(bar_x1, bar_y1, bar_x2, bar_y2, fill="#203020", outline="#5d8e5d", width=2, tags="hud")
        c.create_rectangle(bar_x1, bar_y1, bar_x1 + int((bar_x2 - bar_x1) * ratio), bar_y2, fill=fill_col, outline="", tags="hud")

        if eng.state == "paused":
            c.create_text(WINDOW_W // 2, 28, text="⏸ PAUSE", font=("Arial", 18, "bold"), fill="#ffcc00", tags="hud")

        if eng.selected_defender == "__shovel__":
            c.create_text(
                WINDOW_W // 2, 42,
                anchor="center",
                text="Mode pelle — Cliquez sur une plante pour la supprimer (remboursement 50%)",
                font=("Arial", 9, "italic"),
                fill="#ffaa44",
                tags="hud"
            )
        elif eng.selected_defender:
            d = DEFENDERS[eng.selected_defender]
            c.create_text(
                WINDOW_W // 2, 42,
                anchor="center",
                text=f"Sélectionné : {d['emoji']} {d['label']} — Clic droit pour annuler",
                font=("Arial", 9, "italic"),
                fill="#aaffaa",
                tags="hud"
            )

        c.tag_raise("hud")

    def update_hud(self):
        self._draw_hud()
        self._draw_grid_cells()
        self._refresh_defender_bar()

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
        c.create_rectangle(
            x0, y0, x0 + w, y0 + h,
            fill="#0a1a0a",
            outline="#4a9e4a",
            width=3,
            tags="pause_overlay"
        )
        c.create_text(WINDOW_W // 2, y0 + 50, text="⏸ PAUSE", font=("Arial", 28, "bold"), fill="#ffcc00", tags="pause_overlay")

        btns = [
            ("▶ Reprendre", self._resume_from_pause),
            ("📖 Encyclopédie", lambda: EncyclopediaOverlay(self.root, self.canvas, self.engine)),
            ("🏠 Menu", self.engine.show_menu),
        ]
        for i, (txt, cmd) in enumerate(btns):
            by = y0 + 120 + i * 55
            r = c.create_rectangle(
                WINDOW_W // 2 - 120, by - 20,
                WINDOW_W // 2 + 120, by + 20,
                fill="#224422",
                outline="#4a9e4a",
                tags="pause_overlay"
            )
            t = c.create_text(
                WINDOW_W // 2, by,
                text=txt,
                font=("Arial", 13, "bold"),
                fill=C_TEXT,
                tags="pause_overlay"
            )
            for item in (r, t):
                c.tag_bind(item, "<Button-1>", lambda e, f=cmd: f())

    def _resume_from_pause(self):
        self.canvas.delete("pause_overlay")
        self.engine.toggle_pause()

    def _on_left_click(self, event):
        if self.engine.state not in ("playing",):
            return
        mx, my = event.x, event.y

        # Ignorer les clics dans la barre du haut (HUD + cartes défenseurs)
        if my < 140:
            return

        if self.engine.collect_sun(mx, my):
            return
        row, col = self._pixel_to_cell(mx, my)
        if row is not None:
            if self.engine.selected_defender == "__shovel__":
                # Mode pelle : supprimer la plante sur la case
                if self.engine.grid[row][col] is not None:
                    self.engine.remove_defender(row, col)
                    self.engine.selected_defender = None  # désélectionne après usage
                    self.update_hud()
            else:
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
        row, col = self._pixel_to_cell(event.x, event.y)
        if self.engine.hover_cell != (row, col):
            self.engine.hover_cell = (row, col)
            self._draw_grid_cells()

    def _pixel_to_cell(self, mx, my):
        if mx < GRID_X or my < GRID_Y:
            return None, None
        col = (mx - GRID_X) // CELL_W
        row = (my - GRID_Y) // CELL_H
        if 0 <= row < GRID_ROWS and 0 <= col < GRID_COLS:
            return row, col
        return None, None


# ══════════════════════════════════════════════════════════════
#  BOUTIQUE INTER-NIVEAUX
# ══════════════════════════════════════════════════════════════

