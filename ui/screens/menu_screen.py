import tkinter as tk
import random
import time
from core.constants import *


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
        self.play_bounds = (430, 520, 770, 640)
        self.book_bounds = (20, 610, 280, 680)

        # ── Ciel dégradé : bleu nuit vers vert brumeux
        sky_cols = ["#0d1a0f", "#0f2012", "#112614", "#142c17", "#17311a", "#1a371c", "#1e3d20"]
        band_h = h // len(sky_cols) + 2
        for i, col in enumerate(sky_cols):
            c.create_rectangle(0, i * band_h, w, (i + 1) * band_h, fill=col, outline="")

        # ── Sol herbeux
        c.create_oval(-200, h * 0.62, w + 200, h * 1.1, fill="#1a4a10", outline="")
        c.create_oval(-200, h * 0.68, w + 200, h * 1.15, fill="#1f5514", outline="")
        c.create_oval(-100, h * 0.72, w * 0.7, h * 1.1, fill="#245e18", outline="")
        c.create_oval(w * 0.3, h * 0.72, w + 100, h * 1.1, fill="#286619", outline="")

        # ── Rivière lumineuse au centre bas
        c.create_oval(350, h - 120, 850, h + 40, fill="#1a4a5a", outline="")
        c.create_oval(380, h - 100, 820, h + 30, fill="#1e5566", outline="")
        c.create_oval(400, h - 90, 790, h + 10, fill="#22617a", outline="")
        # reflets eau
        for rx in [450, 520, 600, 670, 730]:
            c.create_oval(rx - 18, h - 72, rx + 18, h - 64, fill="#3a8fa8", outline="")

        # ── Rayons de lumière depuis le haut centre
        import math
        cx_light = 600
        for angle, alpha_col in [(-40, "#1e3a1e"), (-20, "#223f22"), (0, "#264426"),
                                  (20, "#223f22"), (40, "#1e3a1e")]:
            rad = math.radians(angle)
            ex = cx_light + math.sin(rad) * 1200
            ey = -50 + math.cos(rad) * 1200
            c.create_polygon(cx_light - 18, -50, cx_light + 18, -50,
                             ex + 60, ey, ex - 60, ey,
                             fill=alpha_col, outline="")

        # ── Grand arbre magique central
        self._draw_magic_tree(580, 480)

        # ── Éoliennes
        self._draw_windmill(180, 320)
        self._draw_windmill(980, 280)

        # ── Fougères géantes à gauche
        self._draw_fern(60, 620, scale=1.4)
        self._draw_fern(140, 640, scale=1.0)

        # ── Buissons et végétation droite
        self._draw_fern(1060, 600, scale=1.2, flip=True)
        self._draw_fern(1140, 640, scale=0.9, flip=True)

        # ── Fleurs colorées au sol
        for fx, fy, pc, cc in [
            (90, 618, "#ff6fa8", "#fff5a0"),
            (160, 635, "#ffd166", "#ff9e44"),
            (240, 622, "#c77dff", "#e0aaff"),
            (320, 640, "#ff5f73", "#ffd96a"),
            (820, 628, "#70e0a0", "#ffffa0"),
            (900, 618, "#ff9e44", "#fff5a0"),
            (970, 638, "#66ccff", "#ffffff"),
            (1050, 622, "#ff6fa8", "#ffd166"),
        ]:
            self._draw_ground_flower(fx, fy, pc, cc)

        # ── Panneaux solaires (petits, au sol gauche)
        for sx, sy in [(30, 660), (95, 668)]:
            c.create_rectangle(sx, sy, sx + 44, sy + 28, fill="#1a3a6a", outline="#2255aa", width=2)
            for gi in range(2):
                for gj in range(3):
                    c.create_rectangle(sx + 4 + gi * 20, sy + 4 + gj * 8,
                                       sx + 20 + gi * 20, sy + 10 + gj * 8,
                                       fill="#1e4488", outline="#3366bb", width=1)

        # ── Pollution / déchets qui arrivent depuis la droite (nuages toxiques)
        t = self.tick
        # Nuage toxique animé
        smog_x = w - 80 + (self.wave[t % len(self.wave)] * 3)
        c.create_oval(smog_x - 60, 80, smog_x + 60, 160, fill="#3a3a2a", outline="")
        c.create_oval(smog_x - 30, 60, smog_x + 80, 150, fill="#404030", outline="")
        c.create_oval(smog_x + 20, 90, smog_x + 110, 160, fill="#383828", outline="")
        c.create_text(smog_x + 20, 118, text="☣", font=("Arial", 18, "bold"), fill="#88aa00")

        smog_x2 = w - 20 + (self.wave[(t + 3) % len(self.wave)] * 2)
        c.create_oval(smog_x2 - 50, 180, smog_x2 + 50, 250, fill="#2a2a1a", outline="")
        c.create_oval(smog_x2 - 20, 165, smog_x2 + 65, 240, fill="#303020", outline="")
        c.create_text(smog_x2 + 10, 210, text="🛢", font=("Arial", 14))

        # Sac plastique qui flotte
        bag_y = 350 + self.wave[(t + 2) % len(self.wave)] * 4
        c.create_oval(w - 60, bag_y, w + 10, bag_y + 60, fill="#888888", outline="#aaaaaa", width=2)
        c.create_line(w - 30, bag_y, w - 20, bag_y - 15, fill="#aaaaaa", width=2)
        c.create_line(w - 10, bag_y, w - 20, bag_y - 15, fill="#aaaaaa", width=2)

        # ── Fond d'herbe avec lucioles animées
        for i, (lx, ly, lphase) in enumerate([(220, 560, 0), (450, 540, 2), (680, 555, 5),
                                               (800, 545, 1), (1000, 560, 3)]):
            glow = self.wave[(t + lphase) % len(self.wave)]
            if glow > 0:
                c.create_oval(lx - 3, ly - 3, lx + 3, ly + 3, fill="#aaffaa", outline="")
                c.create_oval(lx - 6, ly - 6, lx + 6, ly + 6, fill="#55aa55", outline="")

        # ── Titre principal (style bois gravé)
        # Ombre
        c.create_text(w // 2 + 3, 88, text="PLANTES VS DÉCHETS",
                      font=("Arial", 44, "bold"), fill="#0a180a")
        c.create_text(w // 2, 86, text="PLANTES VS DÉCHETS",
                      font=("Arial", 44, "bold"), fill="#c8f5a0")
        # Sous-titre
        c.create_text(w // 2 + 1, 141, text="Protégez la planète !",
                      font=("Arial", 17, "italic"), fill="#0a180a")
        c.create_text(w // 2, 140, text="Protégez la planète !",
                      font=("Arial", 17, "italic"), fill="#7edd5a")

        # ── Bouton JOUER central (pancarte bois)
        hover_play = self._inside(self.play_bounds)
        self._draw_wood_button(w // 2, 580, "▶  JOUER", hover_play, primary=True)

        # ── Bouton Encyclopédie (petite pancarte)
        hover_book = self._inside(self.book_bounds)
        self._draw_wood_button(150, 645, "📖 Encyclopédie", hover_book, primary=False)

        # ── Meilleur score
        if getattr(self.engine, "high_score", 0) > 0:
            c.create_text(w - 10, 20, anchor="ne",
                          text=f"🏆 Meilleur : {self.engine.high_score}",
                          font=("Arial", 12, "bold"), fill="#ffd700")

        # ── Fact écolo en bas
        c.create_rectangle(w // 2 - 420, h - 42, w // 2 + 420, h - 8,
                           fill="#0a1a0a", outline="#2a5a2a", width=1)
        c.create_text(w // 2, h - 25, text=self.current_fact,
                      font=("Arial", 10, "italic"), fill="#88cc88", width=820)

    def _draw_magic_tree(self, x, y):
        """Grand arbre magique central style Last Garden."""
        c = self.canvas
        bob = self.wave[self.tick % len(self.wave)]

        # Racines
        for rx, ry_end in [(-80, 30), (-50, 20), (50, 20), (80, 28), (-30, 15), (30, 15)]:
            c.create_line(x, y + 10, x + rx, y + ry_end,
                          fill="#3d2510", width=max(3, abs(rx) // 10), capstyle="round")

        # Tronc principal
        c.create_polygon(
            x - 28, y, x - 22, y - 200, x - 10, y - 340,
            x + 10, y - 340, x + 22, y - 200, x + 28, y,
            fill="#3d2510", outline=""
        )
        # Texture tronc
        c.create_polygon(
            x - 8, y, x - 4, y - 200, x + 2, y - 340,
            x + 6, y - 340, x + 8, y - 200, x + 4, y,
            fill="#4a2e14", outline=""
        )

        # Branches principales
        for bx, by, ex, ey, w_b in [
            (x - 10, y - 200, x - 160, y - 290, 12),
            (x + 10, y - 200, x + 160, y - 280, 12),
            (x - 8, y - 260, x - 200, y - 320, 8),
            (x + 8, y - 260, x + 200, y - 310, 8),
            (x, y - 300, x - 80, y - 380, 6),
            (x, y - 300, x + 80, y - 370, 6),
        ]:
            c.create_line(bx, by, ex, ey, fill="#3d2510", width=w_b, capstyle="round")

        # Feuillage — plusieurs couches de cercles verts
        for ox, oy, r, col in [
            (-120, -300, 90, "#2d6e1a"),
            (120, -290, 85, "#2a6618"),
            (-60, -360, 80, "#338020"),
            (60, -355, 78, "#307a1e"),
            (0, -390, 95, "#3a8c25"),
            (-170, -270, 65, "#265c14"),
            (170, -260, 68, "#285e16"),
            (-20, -310, 70, "#3d9428"),
            (20, -320, 72, "#3a9026"),
        ]:
            c.create_oval(x + ox - r, y + oy - r + bob,
                          x + ox + r, y + oy + r + bob,
                          fill=col, outline="")

        # Lueurs bleues magiques sur le tronc (style Last Garden)
        for lx, ly in [(x - 15, y - 80), (x + 12, y - 140), (x - 8, y - 200), (x + 15, y - 170)]:
            glow_phase = self.wave[(self.tick + lx) % len(self.wave)]
            if glow_phase >= 0:
                c.create_oval(lx - 5, ly - 5, lx + 5, ly + 5, fill="#44ddff", outline="")
                c.create_oval(lx - 9, ly - 9, lx + 9, ly + 9, fill="#22aacc", outline="")

        # Lianes qui pendent
        for lx_start, lx_ctrl, depth in [
            (x - 100, x - 130, 60), (x - 60, x - 50, 80),
            (x + 70, x + 90, 65), (x + 120, x + 150, 55)
        ]:
            by_base = y - 280 + bob
            c.create_line(lx_start, by_base, lx_ctrl, by_base + depth,
                          fill="#1a5c14", width=2, smooth=True)
            # Petite feuille au bout
            c.create_oval(lx_ctrl - 6, by_base + depth - 4,
                          lx_ctrl + 6, by_base + depth + 8,
                          fill="#3aaa28", outline="")

        # Fleurs dans le feuillage
        for fx, fy_base, pc in [
            (x - 90, y - 330, "#ff6fa8"),
            (x + 80, y - 320, "#ffd166"),
            (x - 150, y - 280, "#c77dff"),
            (x + 140, y - 275, "#ff5f73"),
            (x, y - 380, "#70e0a0"),
        ]:
            fy = fy_base + bob
            c.create_oval(fx - 7, fy - 7, fx + 7, fy + 7, fill=pc, outline="")
            c.create_oval(fx - 3, fy - 3, fx + 3, fy + 3, fill="#ffffa0", outline="")

    def _draw_windmill(self, x, y):
        """Éolienne style écolo."""
        c = self.canvas
        # Mât
        c.create_line(x, y + 180, x, y, fill="#ccddcc", width=5)
        c.create_line(x, y + 180, x - 12, y + 200, fill="#aabbaa", width=4)
        c.create_line(x, y + 180, x + 12, y + 200, fill="#aabbaa", width=4)
        # Nacelle
        c.create_rectangle(x - 10, y - 8, x + 10, y + 8, fill="#bbccbb", outline="#889988", width=2)
        # Pales tournantes (rotation simulée par tick)
        angle_base = (self.tick * 3) % 360
        import math
        for i in range(3):
            angle = math.radians(angle_base + i * 120)
            bx = x + math.cos(angle) * 55
            by = y + math.sin(angle) * 55
            c.create_polygon(
                x, y,
                x + math.cos(angle + 0.3) * 8, y + math.sin(angle + 0.3) * 8,
                bx + math.cos(angle + 1.5) * 10, by + math.sin(angle + 1.5) * 10,
                bx, by,
                fill="#aaccaa", outline="#88aa88", width=1
            )

    def _draw_fern(self, x, y, scale=1.0, flip=False):
        """Fougère géante."""
        c = self.canvas
        bob = self.wave[self.tick % len(self.wave)] * 0.5
        sign = -1 if flip else 1
        col1, col2 = "#1a6614", "#2a8822"
        for i, (dx, dy, curl) in enumerate([
            (0, -80, 0), (sign * 30, -100, 1), (sign * -20, -120, -1),
            (sign * 50, -60, 2), (sign * -40, -80, -2)
        ]):
            sx = x
            sy = y + bob
            ex = x + dx * scale
            ey = y + dy * scale + bob
            c.create_line(sx, sy, ex, ey, fill=col1, width=max(1, int(3 * scale)), smooth=True)
            # Petites feuilles le long de la tige
            steps = 4
            for s in range(1, steps + 1):
                lx = sx + (ex - sx) * s / steps
                ly = sy + (ey - sy) * s / steps
                lr = max(2, int(5 * scale * (1 - s / steps / 1.5)))
                c.create_oval(lx - lr, ly - lr, lx + lr, ly + lr, fill=col2, outline="")

    def _draw_ground_flower(self, x, y, petal_col, center_col):
        """Petite fleur au sol."""
        c = self.canvas
        bob = self.wave[(self.tick + x) % len(self.wave)] * 0.4
        c.create_line(x, y + 12, x, y - 8 + bob, fill="#2a7a1a", width=2)
        r = 5
        for dx, dy in [(-r, 0), (r, 0), (0, -r), (0, r)]:
            c.create_oval(x + dx - r, y - 8 + bob + dy - r,
                          x + dx + r, y - 8 + bob + dy + r,
                          fill=petal_col, outline="")
        c.create_oval(x - 4, y - 12 + bob, x + 4, y - 4 + bob,
                      fill=center_col, outline="")

    def _draw_wood_button(self, x, y, text, hover, primary=True):
        """Bouton style pancarte bois."""
        c = self.canvas
        if primary:
            w_b, h_b = 160, 46
            bg = "#7a4e1a" if hover else "#5e3a10"
            border = "#ffcc66" if hover else "#c8882a"
            txt_col = "#fffbe0"
            font_size = 16
        else:
            w_b, h_b = 120, 30
            bg = "#3a2a0a" if hover else "#2a1e06"
            border = "#aa7733" if hover else "#775522"
            txt_col = "#ddc888"
            font_size = 11

        # Ombres bois
        c.create_rectangle(x - w_b + 4, y - h_b + 4, x + w_b + 4, y + h_b + 4,
                           fill="#1a0f00", outline="")
        c.create_rectangle(x - w_b, y - h_b, x + w_b, y + h_b,
                           fill=bg, outline=border, width=3)
        # Grain de bois
        for gi in range(3):
            c.create_line(x - w_b + 10, y - h_b + 8 + gi * 10,
                          x + w_b - 10, y - h_b + 12 + gi * 10,
                          fill="#000000", width=1)
        c.create_text(x + 1, y + 1, text=text, font=("Arial", font_size, "bold"), fill="#1a0f00")
        c.create_text(x, y, text=text, font=("Arial", font_size, "bold"), fill=txt_col)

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

        self.back_bounds = (20, 20, 180, 62)
        self.level_book_bounds = (456, 616, 744, 672)
        self.level_bounds = [
            (60, 220, 360, 530),
            (430, 170, 770, 490),
            (840, 220, 1140, 530),
        ]

        # ── Fond forêt nocturne magique
        sky_cols = ["#050e06", "#080f08", "#0a130a", "#0c160c", "#0e1a0e", "#101e10", "#12220f"]
        band_h = 700 // len(sky_cols) + 2
        for i, col in enumerate(sky_cols):
            c.create_rectangle(0, i * band_h, w, (i + 1) * band_h, fill=col, outline="")

        # ── Sol
        c.create_oval(-200, 540, w + 200, 820, fill="#0f2a0a", outline="")
        c.create_oval(-100, 570, w + 100, 830, fill="#122e0c", outline="")

        # ── Étoiles scintillantes
        self._draw_starfield()

        # ── Lune
        c.create_oval(980, 20, 1080, 120, fill="#d7eeff", outline="")
        c.create_oval(1010, 26, 1098, 112, fill="#0c1a0e", outline="")

        # ── Rayons lumineux verts depuis le haut (ambiance forêt magique)
        import math
        for angle, col in [(-35, "#0d2a0d"), (-15, "#102e10"), (5, "#122f12"),
                            (20, "#102e10"), (38, "#0d2a0d")]:
            rad = math.radians(angle)
            ex = w // 2 + math.sin(rad) * 1400
            ey = math.cos(rad) * 1400
            c.create_polygon(w // 2 - 15, -10, w // 2 + 15, -10,
                             ex + 70, ey, ex - 70, ey,
                             fill=col, outline="")

        # ── Arbres en arrière-plan (silhouettes)
        for tx, ty, sc in [(80, 500, 0.6), (200, 520, 0.5), (980, 500, 0.6), (1100, 515, 0.5)]:
            self._draw_tree_silhouette(tx, ty, sc)

        # ── Fougères décoratives latérales
        self._draw_fern(30, 640, scale=1.1)
        self._draw_fern(1160, 640, scale=1.0, flip=True)

        # ── Lucioles animées
        t = self.tick
        for lx, ly, lphase in [(150, 500, 0), (350, 480, 2), (600, 460, 4),
                                (850, 480, 1), (1050, 500, 3)]:
            glow = self.wave[(t + lphase) % len(self.wave)]
            if glow > 0:
                c.create_oval(lx - 3, ly - 3, lx + 3, ly + 3, fill="#aaffaa", outline="")

        # ── Titre
        c.create_text(w // 2 + 2, 52, text="CHOISISSEZ VOTRE MISSION",
                      font=("Arial", 28, "bold"), fill="#0a180a")
        c.create_text(w // 2, 50, text="CHOISISSEZ VOTRE MISSION",
                      font=("Arial", 28, "bold"), fill="#b0f080")
        c.create_text(w // 2, 85,
                      text="Explorez les îles et repoussez la pollution",
                      font=("Arial", 13, "italic"), fill="#669944")

        # ── Bouton retour
        back_hover = self._inside(self.back_bounds)
        bg_b = "#4a2a0a" if back_hover else "#2e1a06"
        c.create_rectangle(20, 20, 180, 62, fill=bg_b, outline="#aa7733", width=2)
        c.create_text(100, 41, text="← Retour", font=("Arial", 12, "bold"), fill="#ddbb88")

        # ── Meilleur score
        if getattr(self.engine, "high_score", 0) > 0:
            c.create_text(w - 14, 24, anchor="ne",
                          text=f"🏆 {self.engine.high_score}",
                          font=("Arial", 13, "bold"), fill="#ffd700")

        # ── Chemin lumineux entre les îles
        path_col = "#2a6622"
        c.create_line(210, 380, 430, 320, fill=path_col, width=6, smooth=True)
        c.create_line(770, 320, 990, 380, fill=path_col, width=6, smooth=True)
        for nx, ny in [(210, 380), (430, 320), (770, 320), (990, 380)]:
            c.create_oval(nx - 6, ny - 6, nx + 6, ny + 6, fill="#55cc44", outline="")

        # ── 3 îles flottantes
        self._draw_level_island(210, 370,
                                "Niveau 1\nLa Forêt Menacée",
                                "#5cb95f", "#d9ffd3", "forest",
                                self._inside(self.level_bounds[0]), 0)
        self._draw_level_island(600, 300,
                                "Niveau 2\nLa Rivière Polluée",
                                "#5faed9", "#d7f2ff", "river",
                                self._inside(self.level_bounds[1]), 1)
        self._draw_level_island(990, 370,
                                "Niveau 3\nLa Ville Empoisonnée",
                                "#9270cc", "#efe2ff", "city",
                                self._inside(self.level_bounds[2]), 2)

        # ── Bouton encyclopédie en bas
        book_hover = self._inside(self.level_book_bounds)
        fill = "#264a16" if book_hover else "#162e0a"
        c.create_rectangle(456, 618, 744, 666,
                           fill=fill, outline="#55aa33", width=2)
        c.create_text(600, 642, text="📖 Encyclopédie Écologique",
                      font=("Arial", 14, "bold"), fill="#aaffaa")
        c.create_text(w // 2, 688,
                      text="Complétez des niveaux pour débloquer des entrées",
                      font=("Arial", 10, "italic"), fill="#557744", width=700)

    def _draw_tree_silhouette(self, x, y, scale):
        """Arbre silhouette sombre pour arrière-plan."""
        c = self.canvas
        c.create_rectangle(x - int(8 * scale), y, x + int(8 * scale), y + int(100 * scale),
                           fill="#0a1a08", outline="")
        c.create_oval(x - int(50 * scale), y - int(80 * scale),
                      x + int(50 * scale), y + int(20 * scale),
                      fill="#0c1e0a", outline="")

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

