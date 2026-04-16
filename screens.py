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
        self.canvas = tk.Canvas(
            root,
            width=WINDOW_W,
            height=WINDOW_H,
            bg="#8fd4ff",
            highlightthickness=0
        )
        self.canvas.pack()
        self.mode = "main"
        self.mouse_x = -1000
        self.mouse_y = -1000
        self.tick = 0
        self.wave = [0, 1, 2, 1, 0, -1, -2, -1]
        self.current_fact = random.choice(ECO_FACTS)
        self.fact_timer = 0
        self.clouds = [
            {"x": 140, "y": 96, "scale": 1.0, "speed": 0.35},
            {"x": 520, "y": 128, "scale": 0.82, "speed": 0.22},
            {"x": 940, "y": 88, "scale": 1.15, "speed": 0.28},
        ]
        self.stars = [
            [random.randint(20, WINDOW_W - 20), random.randint(20, 280), random.choice([0, 2, 4, 6])]
            for _ in range(80)
        ]
        self._path_poly = [(440, 700), (620, 520), (750, 470), (960, 440), (1010, 700)]
        self.garden_flowers = []
        attempts = 0
        while len(self.garden_flowers) < 46 and attempts < 400:
            attempts += 1
            fx = random.randint(30, WINDOW_W - 30)
            fy = random.randint(420, WINDOW_H - 34)
            if not self._point_on_path(fx, fy):
                self.garden_flowers.append({
                    "x": fx,
                    "y": fy,
                    "scale": random.uniform(0.75, 1.35),
                    "petal": random.choice(["#ff6fa8", "#ffd166", "#ff8fab", "#ffcc70", "#f4978e", "#caff70"]),
                    "center": random.choice(["#fff1a6", "#ffe08a", "#fff7c8"]),
                    "phase": random.randint(0, 7),
                })
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)
        self.canvas.bind("<Button-1>", self._on_click)
        self._animate()

    def _point_on_path(self, px, py):
        path = self._path_poly
        n = len(path)
        inside = False
        j = n - 1
        for i in range(n):
            xi, yi = path[i]
            xj, yj = path[j]
            if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
                inside = not inside
            j = i
        return inside

    def _animate(self):
        self.tick += 1
        self.fact_timer += 1
        if self.fact_timer >= 180:
            self.fact_timer = 0
            new_fact = random.choice(ECO_FACTS)
            while new_fact == self.current_fact and len(ECO_FACTS) > 1:
                new_fact = random.choice(ECO_FACTS)
            self.current_fact = new_fact
        for cloud in self.clouds:
            cloud["x"] += cloud["speed"]
            if cloud["x"] > WINDOW_W + 180:
                cloud["x"] = -180
        self._redraw()
        self.root.after(70, self._animate)

    def _on_mouse_move(self, event):
        self.mouse_x = event.x
        self.mouse_y = event.y

    def _on_mouse_leave(self, event):
        self.mouse_x = -1000
        self.mouse_y = -1000

    def _inside(self, bounds, x=None, y=None):
        if bounds is None:
            return False
        if x is None:
            x = self.mouse_x
        if y is None:
            y = self.mouse_y
        x1, y1, x2, y2 = bounds
        return x1 <= x <= x2 and y1 <= y <= y2

    def _current_hotspot(self):
        if self.mode == "main":
            if self._inside(self.play_bounds):
                return "play"
            if self._inside(self.book_bounds):
                return "book"
            return None
        if self._inside(self.back_bounds):
            return "back"
        if self._inside(self.level_book_bounds):
            return "book"
        for i, bounds in enumerate(self.level_bounds):
            if self._inside(bounds):
                return f"level_{i}"
        return None

    def _on_click(self, event):
        if self.mode == "main":
            if self._inside(self.play_bounds, event.x, event.y):
                self._go_levels()
                return
            if self._inside(self.book_bounds, event.x, event.y):
                self._open_encyclopedia()
                return
            return
        if self._inside(self.back_bounds, event.x, event.y):
            self._go_main()
            return
        if self._inside(self.level_book_bounds, event.x, event.y):
            self._open_encyclopedia()
            return
        for i, bounds in enumerate(self.level_bounds):
            if self._inside(bounds, event.x, event.y):
                self.engine.start_game(i)
                return

    def _redraw(self):
        self.canvas.delete("all")
        if self.mode == "main":
            self._draw_main_menu()
        else:
            self._draw_levels_menu()
        self.canvas.config(cursor="hand2" if self._current_hotspot() else "")

    def _draw_cloud(self, x, y, scale, tint="#ffffff"):
        c = self.canvas
        c.create_oval(x - 70 * scale, y - 22 * scale, x + 10 * scale, y + 20 * scale, fill=tint, outline="")
        c.create_oval(x - 20 * scale, y - 35 * scale, x + 60 * scale, y + 18 * scale, fill=tint, outline="")
        c.create_oval(x + 25 * scale, y - 16 * scale, x + 105 * scale, y + 24 * scale, fill=tint, outline="")
        c.create_oval(x - 55 * scale, y - 6 * scale, x + 85 * scale, y + 26 * scale, fill=tint, outline="")

    def _draw_background_flower(self, x, y, scale, petal, center, phase):
        c = self.canvas
        sway = self.wave[(self.tick + phase) % len(self.wave)] * 0.6
        stem_x = x + sway
        stem_top = y - 12 * scale
        c.create_line(x, y + 6 * scale, stem_x, stem_top, fill="#3e8e37", width=max(1, int(2 * scale)))
        c.create_line(stem_x, y - 4 * scale, stem_x - 5 * scale, y - 1 * scale, fill="#4aa342", width=max(1, int(2 * scale)))
        c.create_line(stem_x, y - 1 * scale, stem_x + 6 * scale, y + 2 * scale, fill="#4aa342", width=max(1, int(2 * scale)))
        r = 4.6 * scale
        for dx, dy in [(-r, 0), (r, 0), (0, -r), (0, r), (-0.75 * r, -0.75 * r), (0.75 * r, 0.75 * r)]:
            c.create_oval(stem_x + dx - r, stem_top + dy - r, stem_x + dx + r, stem_top + dy + r, fill=petal, outline="")
        c.create_oval(stem_x - 3.2 * scale, stem_top - 3.2 * scale, stem_x + 3.2 * scale, stem_top + 3.2 * scale, fill=center, outline="")

    def _draw_tree(self, x, y):
        c = self.canvas
        c.create_polygon(
            x - 18, y, x - 42, y + 210, x - 5, y + 228, x + 8, y + 170,
            x + 22, y + 230, x + 58, y + 216, x + 24, y,
            fill="#744622", outline=""
        )
        c.create_line(x + 8, y + 30, x + 95, y - 25, fill="#744622", width=18, capstyle="round")
        c.create_line(x + 6, y + 58, x + 118, y + 26, fill="#744622", width=12, capstyle="round")
        c.create_line(x - 4, y + 68, x - 88, y + 15, fill="#744622", width=11, capstyle="round")
        c.create_line(x + 15, y + 96, x + 128, y + 86, fill="#744622", width=10, capstyle="round")
        for ox, oy, w, h, col in [
            (-90, -65, 170, 120, "#67bd55"),
            (-25, -82, 190, 125, "#61b34f"),
            (65, -50, 185, 120, "#6fc95b"),
            (18, -18, 220, 130, "#57a848"),
            (-120, -8, 180, 110, "#5aae4a"),
        ]:
            c.create_oval(x + ox, y + oy, x + ox + w, y + oy + h, fill=col, outline="")
        c.create_oval(x - 64, y + 208, x + 96, y + 268, fill="#274a19", outline="")
        for fx, fy in [(x - 48, y + 240), (x - 16, y + 250), (x + 16, y + 238), (x + 52, y + 250)]:
            c.create_oval(fx - 8, fy - 8, fx + 8, fy + 8, fill="#ff5f73", outline="")
            c.create_oval(fx - 4, fy - 4, fx + 4, fy + 4, fill="#ffd96a", outline="")

    def _draw_hanging_sign(self, x, y):
        c = self.canvas
        c.create_line(x, 0, x, y, fill="#5f4224", width=4)
        c.create_line(x + 300, 0, x + 300, y, fill="#5f4224", width=4)
        c.create_polygon(
            x, y, x + 300, y, x + 284, y + 92, x + 16, y + 92,
            fill="#8c6a3d", outline="#5f4224", width=3
        )
        c.create_text(x + 150, y + 28, text="THE LAST", font=("Arial", 24, "bold"), fill="#f4ffd9")
        c.create_text(x + 150, y + 62, text="GUARDIAN", font=("Arial", 24, "bold"), fill="#ffd5b1")
        c.create_polygon(
            x + 34, y + 110, x + 266, y + 110, x + 254, y + 152, x + 46, y + 152,
            fill="#74542e", outline="#4f351b", width=2
        )
        c.create_text(x + 150, y + 131, text="Protégez le jardin !", font=("Arial", 10, "bold"), fill="#e5ffd5")

    def _draw_house(self, x, y):
        c = self.canvas
        c.create_polygon(
            x - 82, y + 110, x + 28, y + 40, x + 134, y + 108, x + 30, y + 180,
            fill="#d66c46", outline=""
        )
        c.create_polygon(
            x - 58, y + 118, x + 28, y + 62, x + 114, y + 116, x + 30, y + 170,
            fill="#df7a52", outline=""
        )
        c.create_rectangle(x - 42, y + 110, x + 102, y + 236, fill="#d7dde3", outline="")
        c.create_polygon(
            x - 42, y + 110, x + 30, y + 160, x + 102, y + 110, x + 102, y + 236, x - 42, y + 236,
            fill="#d7dde3", outline=""
        )
        c.create_rectangle(x + 44, y + 126, x + 73, y + 226, fill="#8d6039", outline="")
        c.create_oval(x + 63, y + 175, x + 68, y + 180, fill="#efd67f", outline="")
        c.create_rectangle(x - 16, y + 126, x + 30, y + 190, fill="#98c6ef", outline="#7a5637", width=2)
        c.create_rectangle(x + 58, y + 44, x + 82, y + 112, fill="#b14b2d", outline="")
        c.create_oval(x + 52, y + 35, x + 88, y + 53, fill="#f1ece7", outline="")
        for i in range(4):
            fx = x - 118 + i * 44
            c.create_rectangle(fx, y + 214, fx + 8, y + 250, fill="#d8d2ba", outline="")
        c.create_rectangle(x - 128, y + 222, x + 12, y + 230, fill="#d8d2ba", outline="")
        for i in range(4):
            c.create_oval(x + 62 + i * 7, y + 32 - i * 10, x + 78 + i * 7, y + 46 - i * 10, fill="#ffffff", outline="")

    def _draw_play_pot(self, x, y, hover=False):
        c = self.canvas
        rim = "#c98052" if hover else "#b86d43"
        body = "#b9633c" if hover else "#a95534"
        body_dark = "#8c4429"
        soil = "#4f321d"
        plaque = "#f5e8bb" if hover else "#eadba8"
        plaque_outline = "#7e6030"
        text = "#3a2a10"
        c.create_polygon(
            x - 92, y + 78, x + 92, y + 78, x + 118, y + 212, x - 118, y + 212,
            fill=body, outline=body_dark, width=3
        )
        c.create_oval(x - 114, y + 56, x + 114, y + 108, fill=rim, outline=body_dark, width=3)
        c.create_oval(x - 92, y + 78, x + 92, y + 102, fill=soil, outline="")
        c.create_oval(x - 18, y + 26, x + 18, y + 64, fill="#ffe8c2", outline="")
        c.create_oval(x - 62, y + 10, x - 20, y + 54, fill="#ff7faa", outline="")
        c.create_oval(x + 20, y + 10, x + 62, y + 54, fill="#ff7faa", outline="")
        c.create_oval(x - 26, y - 22, x + 26, y + 24, fill="#ffd166", outline="")
        c.create_oval(x - 62, y - 36, x - 18, y + 6, fill="#ffa94d", outline="")
        c.create_oval(x + 18, y - 36, x + 62, y + 6, fill="#ffa94d", outline="")
        c.create_oval(x - 6, y - 52, x + 6, y + 84, fill="#4ca43f", outline="")
        c.create_line(x - 26, y + 72, x - 60, y + 30, fill="#4ca43f", width=5, capstyle="round")
        c.create_line(x + 20, y + 72, x + 56, y + 32, fill="#4ca43f", width=5, capstyle="round")
        c.create_oval(x - 74, y + 84, x - 34, y + 108, fill="#58b44d", outline="")
        c.create_oval(x + 34, y + 84, x + 74, y + 108, fill="#58b44d", outline="")
        c.create_oval(x - 36, y + 94, x - 6, y + 116, fill="#5fbb53", outline="")
        c.create_oval(x + 6, y + 94, x + 36, y + 116, fill="#5fbb53", outline="")
        c.create_polygon(
            x - 102, y + 134, x + 102, y + 124, x + 90, y + 184, x - 90, y + 192,
            fill=plaque, outline=plaque_outline, width=3
        )
        c.create_text(x, y + 158, text="JOUER", font=("Arial", 24, "bold"), fill=text)
        c.create_polygon(
            x - 82, y + 196, x + 82, y + 190, x + 74, y + 228, x - 74, y + 234,
            fill="#f2e8c7", outline=plaque_outline, width=2
        )
        c.create_text(x, y + 212, text="Commencer", font=("Arial", 14, "bold"), fill=text)

    def _draw_book_button(self, x, y, hover=False):
        c = self.canvas
        bg = "#245914" if hover else "#183f0d"
        border = "#7ad62c" if hover else "#56ad1f"
        inner = "#2f6a18" if hover else "#255513"
        title_col = "#eeffd8"
        sub_col = "#c9ef9d"

        c.create_oval(x - 154, y - 44, x + 154, y + 44, fill="#0b1d04", outline="")
        c.create_oval(x - 150, y - 40, x + 150, y + 40, fill=bg, outline=border, width=3)
        c.create_oval(x - 118, y - 30, x + 40, y - 8, fill=inner, outline="")

        bx = x - 86
        by = y
        c.create_rectangle(bx - 18, by - 18, bx - 1, by + 18, fill="#f1e2a8", outline=border, width=1)
        c.create_rectangle(bx + 1, by - 18, bx + 18, by + 18, fill="#faf5e6", outline=border, width=1)
        c.create_line(bx, by - 18, bx, by + 18, fill=border, width=2)
        c.create_line(bx - 12, by - 9, bx - 4, by - 9, fill="#ab8e33", width=1)
        c.create_line(bx - 12, by - 2, bx - 4, by - 2, fill="#ab8e33", width=1)
        c.create_line(bx - 12, by + 5, bx - 4, by + 5, fill="#ab8e33", width=1)
        c.create_line(bx + 4, by - 9, bx + 12, by - 9, fill="#ab8e33", width=1)
        c.create_line(bx + 4, by - 2, bx + 12, by - 2, fill="#ab8e33", width=1)
        c.create_line(bx + 4, by + 5, bx + 12, by + 5, fill="#ab8e33", width=1)

        tx = x - 50
        c.create_text(tx, y - 10, text="Encyclopédie", anchor="w", font=("Arial", 16, "bold"), fill=title_col)
        c.create_text(tx, y + 12, text="écologique", anchor="w", font=("Arial", 12, "italic"), fill=sub_col)

    def _draw_main_menu(self):
        c = self.canvas
        w = WINDOW_W
        h = WINDOW_H
        self.play_bounds = (750, 120, 1095, 590)
        self.book_bounds = (698, 556, 1006, 644)

        sky = ["#92d6ff", "#98d8ff", "#9fdcff", "#a7dfff", "#afe3ff", "#b7e6ff", "#c2ebff"]
        band_h = int(h * 0.08)
        for i, col in enumerate(sky):
            c.create_rectangle(0, i * band_h, w, (i + 1) * band_h, fill=col, outline="")
        c.create_rectangle(0, int(h * 0.56), w, h, fill="#8bcf62", outline="")
        c.create_oval(-120, -110, 130, 140, fill="#ffe680", outline="")
        c.create_oval(-70, h * 0.54, w + 30, h * 0.93, fill="#6dbb57", outline="")
        c.create_oval(-120, h * 0.63, w * 0.62, h * 1.02, fill="#61a84e", outline="")
        c.create_oval(w * 0.42, h * 0.63, w + 140, h * 1.02, fill="#7dc35a", outline="")
        c.create_polygon(440, 700, 620, 520, 750, 470, 960, 440, 1010, 700, fill="#ccb68d", outline="")

        for cloud in self.clouds:
            self._draw_cloud(cloud["x"], cloud["y"], cloud["scale"])

        for flower in self.garden_flowers:
            self._draw_background_flower(
                flower["x"],
                flower["y"],
                flower["scale"],
                flower["petal"],
                flower["center"],
                flower["phase"]
            )

        self._draw_tree(108, 210)
        self._draw_hanging_sign(150, 70)
        self._draw_house(560, 155)

        c.create_oval(135, 520, 255, 575, fill="#567f3b", outline="")
        c.create_rectangle(162, 410, 228, 525, fill="#d7dcdf", outline="#a7afb4", width=2)
        c.create_oval(151, 395, 239, 438, fill="#f1f4f6", outline="#c9d2d7", width=2)
        c.create_text(195, 458, text="🌼", font=("Arial", 28))
        c.create_text(195, 515, text="Trophée", font=("Arial", 11, "bold"), fill="#1f2d16")

        c.create_text(
            720,
            68,
            text="Défendez votre jardin contre les déchets !",
            font=("Arial", 16, "bold"),
            fill="#23451f"
        )

        if getattr(self.engine, "high_score", 0) > 0:
            c.create_polygon(
                560, 92, 820, 92, 808, 128, 572, 128,
                fill="#6f5a30", outline="#4f3d1c", width=2
            )
            c.create_text(
                690,
                110,
                text=f"Meilleur score : {self.engine.high_score}",
                font=("Arial", 13, "bold"),
                fill="#fff0a4"
            )

        hover_play = self._inside(self.play_bounds)
        self._draw_play_pot(920, 192, hover=hover_play)

        hover_book = self._inside(self.book_bounds)
        self._draw_book_button(852, 600, hover=hover_book)

        c.create_text(
            610,
            650,
            text=self.current_fact,
            font=("Arial", 11, "italic"),
            fill="#204d1b",
            width=760
        )

    def _draw_starfield(self):
        c = self.canvas
        for x, y, phase in self.stars:
            size = 1 if self.wave[(self.tick + phase) % len(self.wave)] in (-2, -1, 0, 1) else 2
            col = "#c9e3ff" if size == 1 else "#ffffff"
            c.create_oval(x - size, y - size, x + size, y + size, fill=col, outline="")

    def _draw_level_island(self, x, y, title, color_top, color_glow, theme, hover=False, idx=0):
        c = self.canvas
        bob = self.wave[(self.tick // 2 + idx * 2) % len(self.wave)]
        y = y + bob
        base = "#4a3d38"
        rim = color_top
        glow = color_glow if hover else "#d6ecff"

        c.create_oval(x - 114, y - 26, x + 114, y + 52, fill="#0f2035", outline="")
        c.create_polygon(
            x - 94, y - 3, x - 142, y + 112, x - 48, y + 62,
            x + 36, y + 62, x + 138, y + 114, x + 94, y - 3,
            fill=base, outline=""
        )
        c.create_polygon(
            x - 96, y + 6, x - 112, y + 42, x - 86, y + 32, x - 62, y + 56,
            x - 22, y + 36, x + 24, y + 58, x + 68, y + 28, x + 100, y + 54,
            x + 112, y + 8,
            fill="#66524b", outline=""
        )
        c.create_oval(x - 104, y - 38, x + 104, y + 20, fill=rim, outline="")
        c.create_oval(x - 30, y - 40, x + 30, y + 20, fill=glow, outline="")
        c.create_oval(x - 22, y - 32, x + 22, y + 12, fill="#2a4b74", outline="")
        c.create_text(x, y - 10, text=str(idx + 1), font=("Arial", 18, "bold"), fill="white")

        if theme == "forest":
            c.create_rectangle(x - 7, y - 78, x + 7, y - 28, fill="#6b4520", outline="")
            c.create_oval(x - 42, y - 110, x + 42, y - 46, fill="#56a745", outline="")
            c.create_oval(x - 58, y - 92, x + 8, y - 36, fill="#64b953", outline="")
            c.create_oval(x - 6, y - 96, x + 58, y - 40, fill="#6ec85a", outline="")
            c.create_oval(x - 72, y - 16, x - 38, y + 6, fill="#3b7f33", outline="")
            c.create_oval(x + 38, y - 20, x + 76, y + 8, fill="#3e8535", outline="")
        elif theme == "river":
            c.create_oval(x - 34, y - 64, x + 34, y - 20, fill="#81d5ff", outline="")
            c.create_polygon(
                x + 16, y - 28, x + 48, y + 30, x + 24, y + 44, x + 4, y - 12,
                fill="#6cc4ff", outline=""
            )
            c.create_oval(x - 76, y - 12, x - 38, y + 10, fill="#377f44", outline="")
            c.create_oval(x + 42, y - 10, x + 80, y + 12, fill="#377f44", outline="")
        else:
            c.create_rectangle(x - 24, y - 88, x + 18, y - 28, fill="#67666e", outline="")
            c.create_rectangle(x + 16, y - 74, x + 40, y - 18, fill="#777783", outline="")
            c.create_rectangle(x - 12, y - 105, x + 2, y - 86, fill="#5f5f68", outline="")
            c.create_oval(x - 18, y - 114, x - 2, y - 100, fill="#8c8c95", outline="")
            c.create_oval(x + 12, y - 90, x + 32, y - 76, fill="#8c8c95", outline="")
            c.create_oval(x - 72, y - 16, x - 38, y + 8, fill="#6da248", outline="")
            c.create_oval(x + 42, y - 16, x + 76, y + 8, fill="#6da248", outline="")

        ribbon_fill = "#355278" if hover else "#28425f"
        c.create_polygon(
            x - 104, y + 84, x + 104, y + 84, x + 92, y + 122, x - 92, y + 122,
            fill=ribbon_fill, outline="#a5c8ef", width=2
        )
        c.create_text(x, y + 103, text=title, font=("Arial", 11, "bold"), fill="white", width=180)

    def _draw_levels_menu(self):
        c = self.canvas
        w = WINDOW_W

        self.back_bounds = (36, 28, 196, 82)
        self.level_book_bounds = (456, 616, 744, 672)
        self.level_bounds = [
            (170, 245, 420, 505),
            (510, 175, 770, 440),
            (840, 245, 1105, 505),
        ]

        night = ["#0a1730", "#0e1f3d", "#12274b", "#163058", "#1c3963", "#21416b"]
        band_h = 74
        for i, col in enumerate(night):
            c.create_rectangle(0, i * band_h, w, (i + 1) * band_h, fill=col, outline="")

        c.create_oval(910, 40, 1040, 170, fill="#d7eeff", outline="")
        c.create_oval(944, 48, 1050, 160, fill="#123056", outline="")
        self._draw_starfield()

        c.create_oval(-120, 470, 560, 780, fill="#13253d", outline="")
        c.create_oval(300, 500, 950, 820, fill="#162a46", outline="")
        c.create_oval(760, 470, 1320, 780, fill="#12243a", outline="")

        c.create_text(w // 2, 62, text="THE LAST GUARDIAN", font=("Arial", 29, "bold"), fill="white")
        c.create_text(
            w // 2,
            98,
            text="Choisissez une île pour commencer l'aventure",
            font=("Arial", 14),
            fill="#cbe0ff"
        )

        back_hover = self._inside(self.back_bounds)
        back_fill = "#8a7357" if back_hover else "#6e5d48"
        c.create_polygon(36, 36, 188, 30, 196, 74, 44, 80, fill=back_fill, outline="#d8cab4", width=2)
        c.create_text(116, 55, text="← Retour", font=("Arial", 13, "bold"), fill="white")

        if getattr(self.engine, "high_score", 0) > 0:
            c.create_polygon(
                920, 34, 1160, 34, 1146, 74, 934, 74,
                fill="#43556f", outline="#b8d2ef", width=2
            )
            c.create_text(
                1040,
                54,
                text=f"Meilleur score : {self.engine.high_score}",
                font=("Arial", 12, "bold"),
                fill="#ecf5ff"
            )

        path_col = "#d7e7ff"
        c.create_line(342, 360, 550, 292, fill=path_col, width=5, smooth=True)
        c.create_line(730, 292, 902, 360, fill=path_col, width=5, smooth=True)

        for nx, ny in [(342, 360), (550, 292), (730, 292), (902, 360)]:
            c.create_oval(nx - 7, ny - 7, nx + 7, ny + 7, fill="#eaf5ff", outline="")

        self._draw_level_island(
            295, 354,
            "Niveau 1\nLa Forêt Menacée",
            "#5cb95f",
            "#d9ffd3",
            "forest",
            self._inside(self.level_bounds[0]),
            0
        )
        self._draw_level_island(
            640, 286,
            "Niveau 2\nLa Rivière Polluée",
            "#5faed9",
            "#d7f2ff",
            "river",
            self._inside(self.level_bounds[1]),
            1
        )
        self._draw_level_island(
            975, 354,
            "Niveau 3\nLa Ville Empoisonnée",
            "#9270cc",
            "#efe2ff",
            "city",
            self._inside(self.level_bounds[2]),
            2
        )

        book_hover = self._inside(self.level_book_bounds)
        fill = "#364f72" if book_hover else "#273f5e"
        c.create_polygon(468, 622, 732, 622, 744, 664, 456, 664, fill=fill, outline="#bfd8f5", width=2)
        c.create_text(600, 643, text="📖 Encyclopédie Écologique", font=("Arial", 15, "bold"), fill="white")
        c.create_text(
            600,
            690,
            text="Explorez les îles, découvrez les déchets ennemis et débloquez toutes les connaissances écologiques",
            font=("Arial", 11, "italic"),
            fill="#b9d7ff",
            width=840
        )

    def _open_encyclopedia(self):
        EncyclopediaOverlay(self.root, self.canvas, self.engine, from_menu=True)

    def _go_levels(self):
        self.mode = "levels"
        self._redraw()

    def _go_main(self):
        self.mode = "main"
        self._redraw()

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
        self._tab = "defenders"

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
        c.pack(side="left", fill="both", expand=True)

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

        # Scrollbar + scroll molette
        sb = tk.Scrollbar(self._frame, orient="vertical", command=c.yview)
        sb.pack(side="right", fill="y")
        c.configure(yscrollcommand=sb.set)
        # ← CORRECTION : scroll à la molette souris
        c.bind("<MouseWheel>", lambda e: c.yview_scroll(int(-1*(e.delta/120)), "units"))
        c.bind("<Button-4>", lambda e: c.yview_scroll(-1, "units"))   # Linux
        c.bind("<Button-5>", lambda e: c.yview_scroll(1, "units"))    # Linux

    def _draw_entry(self, c, y, emoji, name, desc, extra, locked, color, border):
        h = 90
        if locked:
            c.create_rectangle(30, y, 990, y + h,
                                fill="#111111", outline="#333333", width=2)
            c.create_text(510, y + h // 2,
                           text="🔒 Entrée verrouillée — Progressez pour la débloquer",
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
        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                x1 = GRID_X + col * CELL_W
                y1 = GRID_Y + row * CELL_H
                x2 = x1 + CELL_W
                y2 = y1 + CELL_H
                fill = C_GRID_EVEN if (row + col) % 2 == 0 else C_GRID_ODD
                hover = self.engine.hover_cell == (row, col)
                occupied = self.engine.grid[row][col] is not None
                if hover and not occupied:
                    fill = C_GRID_HOVER
                c.create_rectangle(
                    x1, y1, x2, y2,
                    fill=fill,
                    outline="#2a4a2a",
                    tags="grid_cell"
                )
        c.tag_lower("grid_cell")
        c.tag_lower("bg")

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

        unlocked = getattr(self.engine, "high_level", self.engine.level_index)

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

        rect = c.create_rectangle(
            x, y, x + w, y + h,
            fill=bg,
            outline=border,
            width=2,
            tags="defender_bar"
        )

        if locked:
            c.create_text(x + w // 2, y + h // 2, text="🔒", font=("Arial", 20), tags="defender_bar")
        else:
            text_col = C_TEXT if affordable else "#555555"
            cost_col = C_SUN if affordable else "#886600"

            c.create_text(x + 22, y + h // 2 - 5, text=data["emoji"], font=("Arial", 22), tags="defender_bar")
            short = data["label"].split(" ", 1)[-1]
            c.create_text(x + 38, y + 12, text=short, font=("Arial", 7, "bold"), fill=text_col, anchor="w", tags="defender_bar")
            c.create_text(x + 38, y + 26, text=f"☀️ {data['cost']}", font=("Arial", 8, "bold"), fill=cost_col, anchor="w", tags="defender_bar")
            c.create_text(x + 38, y + 40, text=f"❤️ {data['hp']}", font=("Arial", 7), fill="#aa4444", anchor="w", tags="defender_bar")

            if selected:
                c.create_rectangle(x + 2, y + h - 8, x + w - 2, y + h - 2, fill="#00ff88", outline="", tags="defender_bar")

        if not locked:
            c.tag_bind(rect, "<Button-1>", lambda e, d=dtype: self._on_card_click(d))
            c.tag_bind(rect, "<Enter>", lambda e, r=rect: c.itemconfig(r, fill="#2a5a2a"))
            c.tag_bind(rect, "<Leave>", lambda e, r=rect, b=bg: c.itemconfig(r, fill=b))

    def _on_card_click(self, dtype):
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

        if eng.selected_defender:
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
        if self.engine.collect_sun(mx, my):
            return
        row, col = self._pixel_to_cell(mx, my)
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
        self._used = set()  # ← CORRECTION : anti-spam bonus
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

        fact = random.choice(ECO_FACTS)
        canvas.create_text(WINDOW_W // 2, 195,
                            text=fact, font=("Arial", 12, "italic"),
                            fill="#88ccaa", width=900)

        # Nouvelles plantes débloquées
        unlocked_now = engine.level_index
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
        # ← CORRECTION : chaque bonus n'est utilisable qu'une seule fois
        if label in self._used:
            return
        self._used.add(label)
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