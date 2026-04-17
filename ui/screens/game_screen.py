import tkinter as tk
import random
import time
from core.constants import *
from ui.screens.encyclopedia_overlay import EncyclopediaOverlay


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

        # Seed aléatoire fixe pour que les détails de décor soient stables
        self._decor_rng = random.Random(engine.level_index * 42 + 7)

        self._draw_static_bg()
        self._draw_grid_cells()
        self._draw_defender_bar()
        self._draw_hud()
        self._bind_events()

    # ══════════════════════════════════════════════════════════════
    #  FOND STATIQUE
    # ══════════════════════════════════════════════════════════════

    def _draw_static_bg(self):
        c = self.canvas
        lvl = self.engine.level_index
        grid_bottom = GRID_Y + GRID_ROWS * CELL_H
        right_x = GRID_X + GRID_COLS * CELL_W

        if lvl == 0:
            self._draw_sky_forest(grid_bottom)
        elif lvl == 1:
            self._draw_sky_river(grid_bottom)
        else:
            self._draw_sky_toxic(grid_bottom)

        # Zone du jardin (gauche)
        self._draw_garden_zone(lvl, grid_bottom)

        # Bande de sol sous la grille
        self._draw_ground_strip(lvl, grid_bottom)

        # Bande droite (ennemis arrivent de là)
        if lvl == 0:
            self._draw_right_forest_strip(right_x, grid_bottom)
        elif lvl == 1:
            self._draw_right_water_strip(right_x, grid_bottom)
        else:
            self._draw_right_toxic_strip(right_x, grid_bottom)

        # Ligne de défense
        c.create_line(
            GRID_X, GRID_Y, GRID_X, grid_bottom,
            fill="#ff4444", width=3, dash=(8, 4), tags="bg"
        )

    # ── Ciels ────────────────────────────────────────────────────

    def _draw_sky_forest(self, grid_bottom):
        c = self.canvas
        # Gradient ciel nocturne vert profond
        sky_colors = ["#071407", "#091809", "#0b1d0b", "#0d210d", "#0f250f"]
        band_h = GRID_Y // len(sky_colors)
        for i, col in enumerate(sky_colors):
            c.create_rectangle(0, i * band_h, WINDOW_W, (i + 1) * band_h,
                               fill=col, outline="", tags="bg")
        # Étoiles / lucioles
        rng = self._decor_rng
        for _ in range(28):
            sx = rng.randint(0, WINDOW_W)
            sy = rng.randint(2, GRID_Y - 4)
            r = rng.choice([1, 1, 1, 2])
            brightness = rng.choice(["#aaffaa", "#ccffcc", "#ffffff", "#ddffdd"])
            c.create_oval(sx - r, sy - r, sx + r, sy + r, fill=brightness, outline="", tags="bg")

        # Lune
        c.create_oval(WINDOW_W - 100, 8, WINDOW_W - 60, 48,
                      fill="#e8f5c8", outline="#c8e0a0", width=1, tags="bg")
        c.create_oval(WINDOW_W - 92, 10, WINDOW_W - 56, 42,
                      fill="#0b1d0b", outline="", tags="bg")  # croissant

        # Sol herbeux HUD-grille
        c.create_rectangle(0, GRID_Y - 14, WINDOW_W, GRID_Y,
                           fill="#142814", outline="", tags="bg")
        for gx in range(0, WINDOW_W, 18):
            gh = rng.randint(4, 10)
            c.create_line(gx, GRID_Y, gx + rng.randint(-3, 3), GRID_Y - gh,
                          fill="#2a6a20", width=1, tags="bg")

        # Bande de sol bas (hors zone messages)
        c.create_rectangle(0, grid_bottom, WINDOW_W, grid_bottom + 14,
                           fill="#142814", outline="", tags="bg")

    def _draw_sky_river(self, grid_bottom):
        c = self.canvas
        sky_colors = ["#040e18", "#061222", "#07162a", "#081a30", "#091e38"]
        band_h = GRID_Y // len(sky_colors)
        for i, col in enumerate(sky_colors):
            c.create_rectangle(0, i * band_h, WINDOW_W, (i + 1) * band_h,
                               fill=col, outline="", tags="bg")
        rng = self._decor_rng
        # Étoiles bleues
        for _ in range(22):
            sx = rng.randint(0, WINDOW_W)
            sy = rng.randint(2, GRID_Y - 4)
            r = rng.choice([1, 1, 2])
            c.create_oval(sx - r, sy - r, sx + r, sy + r,
                          fill=rng.choice(["#aaccff", "#cce4ff", "#ffffff"]),
                          outline="", tags="bg")
        # Reflet lunaire sur eau
        c.create_oval(WINDOW_W - 110, 6, WINDOW_W - 66, 50,
                      fill="#d0e8ff", outline="#b0d0ee", width=1, tags="bg")

        # Séparation ciel-grille
        c.create_rectangle(0, GRID_Y - 12, WINDOW_W, GRID_Y,
                           fill="#0a1e30", outline="", tags="bg")
        # Vagues décoratives
        for wx in range(0, WINDOW_W, 40):
            c.create_arc(wx, GRID_Y - 10, wx + 28, GRID_Y - 2,
                         start=0, extent=180, style="arc",
                         outline="#1a4a6a", width=1, tags="bg")

        c.create_rectangle(0, grid_bottom, WINDOW_W, grid_bottom + 14,
                           fill="#0a1e30", outline="", tags="bg")

    def _draw_sky_toxic(self, grid_bottom):
        c = self.canvas
        sky_colors = ["#0d0510", "#110818", "#150b1e", "#180e22", "#1a1025"]
        band_h = GRID_Y // len(sky_colors)
        for i, col in enumerate(sky_colors):
            c.create_rectangle(0, i * band_h, WINDOW_W, (i + 1) * band_h,
                               fill=col, outline="", tags="bg")
        rng = self._decor_rng
        # Particules toxiques
        for _ in range(18):
            sx = rng.randint(0, WINDOW_W)
            sy = rng.randint(2, GRID_Y - 4)
            c.create_oval(sx - 1, sy - 1, sx + 1, sy + 1,
                          fill=rng.choice(["#88ff44", "#aaff22", "#66cc33"]),
                          outline="", tags="bg")
        # Lune rouge/orange toxique
        c.create_oval(WINDOW_W - 108, 5, WINDOW_W - 64, 49,
                      fill="#331408", outline="#662200", width=2, tags="bg")
        c.create_oval(WINDOW_W - 104, 8, WINDOW_W - 68, 46,
                      fill="#441808", outline="", tags="bg")

        # Sol béton
        c.create_rectangle(0, GRID_Y - 12, WINDOW_W, GRID_Y,
                           fill="#1a1018", outline="", tags="bg")
        # Fissures décoratives
        for fx in range(40, WINDOW_W - 40, 120):
            c.create_line(fx, GRID_Y - 12, fx + 8, GRID_Y - 6, fx + 4, GRID_Y,
                          fill="#2a1a2a", width=1, smooth=True, tags="bg")

        c.create_rectangle(0, grid_bottom, WINDOW_W, grid_bottom + 14,
                           fill="#1a1018", outline="", tags="bg")

    # ── Jardin gauche ─────────────────────────────────────────────

    def _draw_garden_zone(self, lvl, grid_bottom):
        c = self.canvas
        rng = self._decor_rng

        if lvl == 0:
            # Fond herbe riche
            c.create_rectangle(GARDEN_X, GRID_Y, GARDEN_X + GARDEN_W, grid_bottom,
                               fill="#1d4a1e", outline="", tags="bg")
            # Texture herbe courte
            for gx in range(GARDEN_X + 2, GARDEN_X + GARDEN_W - 2, 7):
                for gy in range(GRID_Y + 4, grid_bottom - 4, 12):
                    gh = rng.randint(3, 8)
                    gc = rng.choice(["#2a6a25", "#338030", "#254820"])
                    c.create_line(gx, gy + gh, gx + rng.randint(-2, 2), gy,
                                  fill=gc, width=1, tags="bg")
            # Bord doux
            c.create_oval(GARDEN_X - 10, grid_bottom - 100,
                          GARDEN_X + GARDEN_W + 18, grid_bottom + 22,
                          fill="#2d6d2f", outline="", tags="bg")
            c.create_oval(GARDEN_X + 10, grid_bottom - 68,
                          GARDEN_X + GARDEN_W - 8, grid_bottom + 16,
                          fill="#377d39", outline="", tags="bg")

        elif lvl == 1:
            # Fond eau
            c.create_rectangle(GARDEN_X, GRID_Y, GARDEN_X + GARDEN_W, grid_bottom,
                               fill="#0d2a3a", outline="", tags="bg")
            # Reflets ondulés
            for wy in range(GRID_Y + 10, grid_bottom - 10, 22):
                c.create_arc(GARDEN_X + 5, wy, GARDEN_X + 35, wy + 12,
                             start=0, extent=180, style="arc",
                             outline="#1e5a7a", width=1, tags="bg")
                c.create_arc(GARDEN_X + 30, wy + 8, GARDEN_X + 60, wy + 20,
                             start=0, extent=180, style="arc",
                             outline="#1a4e6a", width=1, tags="bg")
            c.create_oval(GARDEN_X - 10, grid_bottom - 80,
                          GARDEN_X + GARDEN_W + 18, grid_bottom + 22,
                          fill="#0e3244", outline="", tags="bg")

        else:
            # Béton fissuré
            c.create_rectangle(GARDEN_X, GRID_Y, GARDEN_X + GARDEN_W, grid_bottom,
                               fill="#221820", outline="", tags="bg")
            # Fissures
            for fy in range(GRID_Y + 20, grid_bottom - 20, 45):
                fx = GARDEN_X + rng.randint(10, GARDEN_W - 20)
                c.create_line(fx, fy, fx + rng.randint(-12, 12), fy + rng.randint(10, 25),
                              fill="#2e1e2e", width=1, tags="bg")
            # Taches acides
            for _ in range(4):
                ax = GARDEN_X + rng.randint(10, GARDEN_W - 20)
                ay = rng.randint(GRID_Y + 20, grid_bottom - 30)
                c.create_oval(ax - 6, ay - 3, ax + 6, ay + 3,
                              fill="#223312", outline="", tags="bg")
            c.create_oval(GARDEN_X - 10, grid_bottom - 80,
                          GARDEN_X + GARDEN_W + 18, grid_bottom + 22,
                          fill="#2a1a28", outline="", tags="bg")

        self._draw_left_garden(lvl, grid_bottom)

    def _draw_left_garden(self, lvl, grid_bottom):
        c = self.canvas
        bottom = grid_bottom

        # Allée / chemin
        c.create_polygon(
            GARDEN_X + 86, bottom - 4,
            GARDEN_X + 56, bottom - 82,
            GARDEN_X + 88, bottom - 96,
            GARDEN_X + 126, bottom - 4,
            fill="#c8b08a" if lvl == 0 else ("#6a7a8a" if lvl == 1 else "#3a2a3a"),
            outline="", tags="bg"
        )

        self._draw_house(GARDEN_X + 72, GRID_Y + 140, lvl)
        self._draw_tree(GARDEN_X + 116, GRID_Y + 214, 0.78, lvl)

        if lvl == 0:
            self._draw_bush(GARDEN_X + 14, bottom - 66, GARDEN_X + 68, bottom - 16, "#2f7c30")
            self._draw_bush(GARDEN_X + 58, bottom - 58, GARDEN_X + 118, bottom - 14, "#389038")
            self._draw_bush(GARDEN_X + 106, bottom - 64, GARDEN_X + 162, bottom - 16, "#307330")
            for fx, fy, pc in [
                (GARDEN_X + 28, bottom - 34, "#ff8fab"),
                (GARDEN_X + 48, bottom - 26, "#ffd166"),
                (GARDEN_X + 72, bottom - 38, "#ff8fab"),
                (GARDEN_X + 96, bottom - 28, "#ffd166"),
                (GARDEN_X + 122, bottom - 36, "#ff8fab"),
                (GARDEN_X + 144, bottom - 28, "#ffd166"),
            ]:
                self._draw_flower(fx, fy, pc, "#fff2a8")
        elif lvl == 1:
            # Nénuphars et joncs
            self._draw_lily_pad(GARDEN_X + 30, bottom - 40)
            self._draw_lily_pad(GARDEN_X + 80, bottom - 28)
            self._draw_lily_pad(GARDEN_X + 140, bottom - 38)
            self._draw_reed(GARDEN_X + 18, bottom - 80)
            self._draw_reed(GARDEN_X + 52, bottom - 60)
            self._draw_reed(GARDEN_X + 160, bottom - 70)
        else:
            # Herbes mortes et bidons
            self._draw_dead_plant(GARDEN_X + 20, bottom - 50)
            self._draw_dead_plant(GARDEN_X + 100, bottom - 60)
            self._draw_barrel(GARDEN_X + 150, bottom - 45)

    # ── Sol sous la grille ────────────────────────────────────────

    def _draw_ground_strip(self, lvl, grid_bottom):
        c = self.canvas
        rng = self._decor_rng
        strip_h = 14  # juste sous la grille, avant zone messages

        if lvl == 0:
            c.create_rectangle(GRID_X, grid_bottom, GRID_X + GRID_COLS * CELL_W,
                               grid_bottom + strip_h, fill="#183018", outline="", tags="bg")
            # Petites plantes au bord
            for px in range(GRID_X + 10, GRID_X + GRID_COLS * CELL_W - 10, 22):
                gh = rng.randint(4, 10)
                c.create_line(px, grid_bottom + strip_h, px + rng.randint(-3, 3),
                              grid_bottom + strip_h - gh,
                              fill=rng.choice(["#2a7020", "#347828", "#204a18"]),
                              width=1, tags="bg")
        elif lvl == 1:
            c.create_rectangle(GRID_X, grid_bottom, GRID_X + GRID_COLS * CELL_W,
                               grid_bottom + strip_h, fill="#0a1e2e", outline="", tags="bg")
            # Petites vagues
            for wx in range(GRID_X + 5, GRID_X + GRID_COLS * CELL_W - 5, 30):
                c.create_arc(wx, grid_bottom + 2, wx + 18, grid_bottom + 10,
                             start=0, extent=180, style="arc",
                             outline="#1a4a6a", width=1, tags="bg")
        else:
            c.create_rectangle(GRID_X, grid_bottom, GRID_X + GRID_COLS * CELL_W,
                               grid_bottom + strip_h, fill="#180e18", outline="", tags="bg")
            # Fissures
            for fx in range(GRID_X + 15, GRID_X + GRID_COLS * CELL_W - 15, 80):
                c.create_line(fx, grid_bottom + 2, fx + rng.randint(-6, 6),
                              grid_bottom + strip_h - 2,
                              fill="#241424", width=1, tags="bg")

    # ══════════════════════════════════════════════════════════════
    #  BANDES DROITES (zone ennemis)
    # ══════════════════════════════════════════════════════════════

    def _draw_right_forest_strip(self, x, grid_bottom):
        c = self.canvas
        rng = self._decor_rng

        # Fond forêt sombre
        c.create_rectangle(x, GRID_Y, WINDOW_W, grid_bottom,
                           fill="#1e4020", outline="", tags="bg")

        # Arbres en silhouette au fond
        for tx in range(x + 4, WINDOW_W - 4, 28):
            th = rng.randint(60, 140)
            tw = rng.randint(14, 22)
            tc = rng.choice(["#224822", "#2a5a2a", "#1c3e1c"])
            # Tronc
            c.create_rectangle(tx + tw // 2 - 3, grid_bottom - th + 30,
                               tx + tw // 2 + 3, grid_bottom,
                               fill="#3a2a18", outline="", tags="bg")
            # Feuillage (couches)
            c.create_oval(tx, grid_bottom - th, tx + tw, grid_bottom - th + 50,
                          fill=tc, outline="", tags="bg")
            c.create_oval(tx + 2, grid_bottom - th + 30, tx + tw - 2, grid_bottom - th + 70,
                          fill=rng.choice(["#2a5a2a", "#347034", "#286028"]), outline="", tags="bg")

        # Sol herbeux riche
        c.create_oval(x - 18, grid_bottom - 100, WINDOW_W + 20, grid_bottom + 18,
                      fill="#2a5a2a", outline="", tags="bg")
        c.create_oval(x + 8, grid_bottom - 60, WINDOW_W + 10, grid_bottom + 14,
                      fill="#347034", outline="", tags="bg")

        # Herbes et buissons
        self._draw_bush(x + 4, grid_bottom - 54, x + 44, grid_bottom - 10, "#2d7a2d")
        self._draw_bush(x + 30, grid_bottom - 48, x + 72, grid_bottom - 8, "#368036")

        # Fleurs
        self._draw_flower(x + 16, grid_bottom - 28, "#ff8fab", "#fff2a8")
        self._draw_flower(x + 38, grid_bottom - 20, "#ffd166", "#fff2a8")
        self._draw_flower(x + 58, grid_bottom - 28, "#aaffaa", "#fff2a8")

        # Champignons décoratifs
        self._draw_deco_mushroom(x + 10, grid_bottom - 8)
        self._draw_deco_mushroom(x + 52, grid_bottom - 6)

        # Lucioles / points lumineux
        for _ in range(6):
            lx = rng.randint(x + 5, WINDOW_W - 5)
            ly = rng.randint(GRID_Y + 10, grid_bottom - 10)
            c.create_oval(lx - 2, ly - 2, lx + 2, ly + 2,
                          fill="#aaffaa", outline="", tags="bg")

    def _draw_right_water_strip(self, x, grid_bottom):
        c = self.canvas
        rng = self._decor_rng

        # Fond eau profonde
        c.create_rectangle(x, GRID_Y, WINDOW_W, grid_bottom,
                           fill="#0e2e42", outline="", tags="bg")

        # Couches d'eau avec variation de profondeur
        layer_cols = ["#123a52", "#164462", "#1a5070", "#1e5a7e", "#165070"]
        layer_h = (grid_bottom - GRID_Y) // len(layer_cols)
        for i, lc in enumerate(layer_cols):
            ly1 = GRID_Y + i * layer_h
            ly2 = ly1 + layer_h + 4
            c.create_rectangle(x, ly1, WINDOW_W, ly2, fill=lc, outline="", tags="bg")

        # Reflets de surface ondulés
        for wy in range(GRID_Y + 12, grid_bottom - 8, 24):
            ox = rng.randint(0, 10)
            c.create_arc(x + ox, wy, x + ox + 32, wy + 12,
                         start=0, extent=180, style="arc",
                         outline="#3a8aaa", width=1, tags="bg")
            c.create_arc(x + ox + 26, wy + 6, x + ox + 58, wy + 18,
                         start=0, extent=180, style="arc",
                         outline="#2a7090", width=1, tags="bg")

        # Bulles
        for _ in range(8):
            bx = rng.randint(x + 5, WINDOW_W - 5)
            by = rng.randint(GRID_Y + 10, grid_bottom - 10)
            br = rng.choice([2, 3, 4])
            c.create_oval(bx - br, by - br, bx + br, by + br,
                          fill="", outline="#4a9ab8", width=1, tags="bg")

        # Nénuphars et joncs bas
        self._draw_lily_pad(x + 14, grid_bottom - 16)
        self._draw_lily_pad(x + 46, grid_bottom - 20)
        self._draw_reed(x + 8, grid_bottom - 55)
        self._draw_reed(x + 34, grid_bottom - 48)
        self._draw_reed(x + 60, grid_bottom - 62)

    def _draw_right_toxic_strip(self, x, grid_bottom):
        c = self.canvas
        rng = self._decor_rng

        # Fond béton/smog
        c.create_rectangle(x, GRID_Y, WINDOW_W, grid_bottom,
                           fill="#2a1e30", outline="", tags="bg")

        # Nuages de smog en couches
        smog_layers = [
            (GRID_Y + 10,  GRID_Y + 90,  "#3a2a42"),
            (GRID_Y + 70,  GRID_Y + 150, "#32263a"),
            (GRID_Y + 140, GRID_Y + 220, "#3e2e46"),
            (GRID_Y + 210, GRID_Y + 290, "#342040"),
            (GRID_Y + 280, GRID_Y + 360, "#3a2844"),
            (GRID_Y + 350, GRID_Y + 430, "#302040"),
            (GRID_Y + 420, grid_bottom,  "#3a2842"),
        ]
        for sy1, sy2, sc in smog_layers:
            c.create_oval(x - 8, sy1, WINDOW_W + 16, sy2,
                          fill=sc, outline="", tags="bg")

        # Fissures dans le béton
        for fy in range(GRID_Y + 30, grid_bottom - 20, 60):
            fx = rng.randint(x + 5, WINDOW_W - 10)
            c.create_line(fx, fy, fx + rng.randint(-10, 10), fy + 20,
                          fill="#1a0e1a", width=1, tags="bg")

        # Flaques acides lumineuses
        for _ in range(5):
            px = rng.randint(x + 8, WINDOW_W - 12)
            py = rng.randint(GRID_Y + 20, grid_bottom - 20)
            c.create_oval(px - 8, py - 3, px + 8, py + 3,
                          fill="#1a2e08", outline="#3a5a10", width=1, tags="bg")

        # Barils et déchets décoratifs
        self._draw_barrel(x + 12, grid_bottom - 30)
        self._draw_barrel(x + 52, grid_bottom - 25)

        # Particules toxiques flottantes
        for _ in range(10):
            px = rng.randint(x + 5, WINDOW_W - 5)
            py = rng.randint(GRID_Y + 10, grid_bottom - 10)
            c.create_oval(px - 2, py - 2, px + 2, py + 2,
                          fill=rng.choice(["#66cc22", "#88ee33", "#44aa11"]),
                          outline="", tags="bg")

    # ══════════════════════════════════════════════════════════════
    #  CASES DE LA GRILLE (enrichies par niveau)
    # ══════════════════════════════════════════════════════════════

    def _draw_grid_cells(self):
        c = self.canvas
        c.delete("grid_cell")
        level = self.engine.level_index
        shovel_mode = self.engine.selected_defender == "__shovel__"

        if level == 0:
            even_col, odd_col = "#183818", "#1e4420"
            hover_col = "#2a5a2a"
            occupied_border = "#66cc44"
            shovel_hover = "#aa3300"
        elif level == 1:
            even_col, odd_col = "#0d2a3a", "#0e3244"
            hover_col = "#1a4a6a"
            occupied_border = "#44aacc"
            shovel_hover = "#cc6600"
        else:
            even_col, odd_col = "#1e1228", "#261830"
            hover_col = "#3a2a4a"
            occupied_border = "#9944cc"
            shovel_hover = "#cc2200"

        rng = self._decor_rng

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

                border_col = "#1a3a1a" if level == 0 else ("#0a2030" if level == 1 else "#18081a")
                border_w = 1
                if occupied:
                    border_col = shovel_hover if (hover and shovel_mode) else occupied_border
                    border_w = 2

                # Case de base
                c.create_rectangle(x1, y1, x2, y2,
                                   fill=fill, outline=border_col, width=border_w,
                                   tags="grid_cell")

                # ── Détails de texture par niveau ───────────────
                if not (hover and not occupied):
                    if level == 0:
                        self._draw_cell_grass(c, x1, y1, x2, y2, row, col, rng)
                    elif level == 1:
                        self._draw_cell_water(c, x1, y1, x2, y2, row, col, rng)
                    else:
                        self._draw_cell_toxic(c, x1, y1, x2, y2, row, col, rng)

                # Croix pelle
                if hover and occupied and shovel_mode:
                    cx2, cy2 = (x1 + x2) // 2, (y1 + y2) // 2
                    c.create_line(cx2 - 12, cy2 - 12, cx2 + 12, cy2 + 12,
                                  fill="#ff4400", width=3, tags="grid_cell")
                    c.create_line(cx2 + 12, cy2 - 12, cx2 - 12, cy2 + 12,
                                  fill="#ff4400", width=3, tags="grid_cell")

        c.tag_lower("grid_cell")
        c.tag_lower("bg")

        if shovel_mode:
            self.canvas.config(cursor="X_cursor")
        elif self.engine.selected_defender:
            self.canvas.config(cursor="crosshair")
        else:
            self.canvas.config(cursor="")

    def _draw_cell_grass(self, c, x1, y1, x2, y2, row, col, rng):
        """Texture herbe pour niveau 1."""
        seed = row * 100 + col
        r = random.Random(seed)

        # Quelques brins d'herbe
        for _ in range(4):
            gx = r.randint(x1 + 4, x2 - 4)
            gy = r.randint(y1 + 10, y2 - 8)
            gh = r.randint(4, 9)
            gc = r.choice(["#2a6020", "#326828", "#247018", "#204818"])
            c.create_line(gx, gy, gx + r.randint(-3, 3), gy - gh,
                          fill=gc, width=1, tags="grid_cell")

        # Petite pierre ou mousse aléatoire
        if r.random() < 0.3:
            px = r.randint(x1 + 8, x2 - 14)
            py = r.randint(y1 + 8, y2 - 14)
            pc = r.choice(["#4a5a4a", "#5a6a5a", "#3a4a3a"])
            c.create_oval(px, py, px + r.randint(5, 10), py + r.randint(3, 7),
                          fill=pc, outline="", tags="grid_cell")

        # Micro-fleurs rares
        if r.random() < 0.12:
            fx = r.randint(x1 + 10, x2 - 10)
            fy = r.randint(y1 + 14, y2 - 14)
            fc = r.choice(["#ffaacc", "#ffee88", "#aaffaa"])
            c.create_oval(fx - 3, fy - 3, fx + 3, fy + 3, fill=fc, outline="", tags="grid_cell")

    def _draw_cell_water(self, c, x1, y1, x2, y2, row, col, rng):
        """Texture eau pour niveau 2."""
        seed = row * 100 + col + 1000
        r = random.Random(seed)

        # Reflets ondulés
        for _ in range(2):
            wx = r.randint(x1 + 6, x2 - 20)
            wy = r.randint(y1 + 8, y2 - 14)
            ww = r.randint(12, 22)
            c.create_arc(wx, wy, wx + ww, wy + 7,
                         start=0, extent=180, style="arc",
                         outline=r.choice(["#2a6a8a", "#246080", "#1e5878"]),
                         width=1, tags="grid_cell")

        # Petite bulle
        if r.random() < 0.25:
            bx = r.randint(x1 + 8, x2 - 10)
            by = r.randint(y1 + 10, y2 - 10)
            c.create_oval(bx - 3, by - 3, bx + 3, by + 3,
                          fill="", outline="#3a8aaa", width=1, tags="grid_cell")

        # Nénuphar rare
        if r.random() < 0.1:
            lx = r.randint(x1 + 10, x2 - 14)
            ly = r.randint(y1 + 12, y2 - 16)
            c.create_oval(lx - 7, ly - 4, lx + 7, ly + 4,
                          fill="#1e6030", outline="#2a7a3a", width=1, tags="grid_cell")
            c.create_oval(lx - 2, ly - 2, lx + 2, ly + 2,
                          fill="#ff8080", outline="", tags="grid_cell")

    def _draw_cell_toxic(self, c, x1, y1, x2, y2, row, col, rng):
        """Texture béton toxique pour niveau 3."""
        seed = row * 100 + col + 2000
        r = random.Random(seed)

        # Fissures de béton
        for _ in range(r.randint(1, 3)):
            fx = r.randint(x1 + 4, x2 - 8)
            fy = r.randint(y1 + 4, y2 - 8)
            fl = r.randint(8, 20)
            angle_x = r.randint(-fl, fl)
            c.create_line(fx, fy, fx + angle_x, fy + r.randint(5, 15),
                          fill=r.choice(["#14081a", "#180a1e", "#100614"]),
                          width=1, tags="grid_cell")

        # Flaque acide rare
        if r.random() < 0.18:
            ax = r.randint(x1 + 8, x2 - 14)
            ay = r.randint(y1 + 10, y2 - 14)
            c.create_oval(ax - 6, ay - 3, ax + 6, ay + 3,
                          fill="#1a2e06", outline="#2a4a0a", width=1, tags="grid_cell")

        # Particule toxique
        if r.random() < 0.2:
            px = r.randint(x1 + 6, x2 - 6)
            py = r.randint(y1 + 6, y2 - 6)
            c.create_oval(px - 2, py - 2, px + 2, py + 2,
                          fill=r.choice(["#446614", "#335510", "#557718"]),
                          outline="", tags="grid_cell")

    # ══════════════════════════════════════════════════════════════
    #  ÉLÉMENTS DÉCORATIFS
    # ══════════════════════════════════════════════════════════════

    def _draw_lily_pad(self, x, y):
        c = self.canvas
        c.create_oval(x - 10, y - 5, x + 10, y + 5,
                      fill="#1e6030", outline="#2a7a3a", width=1, tags="bg")
        c.create_line(x, y, x + 8, y - 4, fill="#2a7a3a", width=1, tags="bg")
        c.create_oval(x - 3, y - 7, x + 3, y - 1,
                      fill="#ff8888", outline="", tags="bg")

    def _draw_reed(self, x, y):
        c = self.canvas
        c.create_line(x, y + 30, x, y, fill="#5a7a3a", width=2, tags="bg")
        c.create_oval(x - 3, y - 10, x + 3, y,
                      fill="#7a5a20", outline="", tags="bg")
        c.create_line(x + 10, y + 25, x + 10, y + 5,
                      fill="#4a6a2a", width=2, tags="bg")
        c.create_oval(x + 7, y - 2, x + 13, y + 6,
                      fill="#8a6a28", outline="", tags="bg")

    def _draw_dead_plant(self, x, y):
        c = self.canvas
        c.create_line(x, y + 20, x + 3, y, fill="#5a4a2a", width=2, tags="bg")
        c.create_line(x + 3, y + 10, x - 6, y + 2, fill="#4a3a1a", width=1, tags="bg")
        c.create_line(x + 3, y + 6, x + 10, y, fill="#4a3a1a", width=1, tags="bg")

    def _draw_barrel(self, x, y):
        c = self.canvas
        c.create_rectangle(x - 8, y - 18, x + 8, y,
                           fill="#882200", outline="#551100", width=1, tags="bg")
        c.create_line(x - 8, y - 12, x + 8, y - 12, fill="#551100", width=1, tags="bg")
        c.create_line(x - 8, y - 6, x + 8, y - 6, fill="#551100", width=1, tags="bg")
        c.create_oval(x - 8, y - 20, x + 8, y - 16,
                      fill="#992200", outline="#551100", width=1, tags="bg")
        # Signe toxique
        c.create_text(x, y - 9, text="☣", font=("Arial", 7), fill="#ffcc00", tags="bg")

    def _draw_deco_mushroom(self, x, y):
        c = self.canvas
        c.create_rectangle(x - 2, y - 8, x + 2, y,
                           fill="#c8a870", outline="", tags="bg")
        c.create_oval(x - 8, y - 16, x + 8, y - 6,
                      fill="#cc3322", outline="#aa1a10", width=1, tags="bg")
        c.create_oval(x - 2, y - 14, x, y - 11,
                      fill="#ffddcc", outline="", tags="bg")
        c.create_oval(x + 2, y - 13, x + 4, y - 10,
                      fill="#ffddcc", outline="", tags="bg")

    # ══════════════════════════════════════════════════════════════
    #  MAISON (adaptée au niveau)
    # ══════════════════════════════════════════════════════════════

    def _draw_house(self, cx, top_y, lvl=0):
        c = self.canvas
        t = top_y

        if lvl == 0:
            wall_col, wall_dark = "#d8e2e8", "#b8c2c8"
            roof_col, roof_dark = "#c05828", "#7a3a18"
            brick_col = "#c8b8a8"
            door_col = "#6a3a18"
            win_col = "#a8d4f0"
            found_col = "#8a7a6a"
        elif lvl == 1:
            wall_col, wall_dark = "#b8c8d8", "#98a8b8"
            roof_col, roof_dark = "#2a5a7a", "#1a3a5a"
            brick_col = "#88a8c0"
            door_col = "#1a4a6a"
            win_col = "#88ccee"
            found_col = "#607080"
        else:
            wall_col, wall_dark = "#888088", "#686068"
            roof_col, roof_dark = "#442244", "#2a1028"
            brick_col = "#605860"
            door_col = "#2a1428"
            win_col = "#886688"
            found_col = "#484048"

        # Fondation
        c.create_rectangle(cx - 46, t + 148, cx + 48, t + 158,
                           fill=found_col, outline="#6a5a4a", width=1, tags="bg")

        # Mur arrière
        c.create_rectangle(cx - 42, t + 56, cx + 46, t + 150,
                           fill=wall_dark, outline="", tags="bg")
        # Mur principal
        c.create_rectangle(cx - 44, t + 54, cx + 44, t + 150,
                           fill=wall_col, outline="#9aacb4", width=1, tags="bg")

        # Briques basses
        for bx in range(cx - 44, cx + 44, 14):
            c.create_rectangle(bx, t + 136, bx + 12, t + 142,
                               fill=brick_col, outline="#b0a090", width=1, tags="bg")
            c.create_rectangle(bx + 7, t + 142, bx + 13, t + 148,
                               fill=brick_col, outline="#b0a090", width=1, tags="bg")

        # Pan latéral
        c.create_rectangle(cx + 30, t + 54, cx + 44, t + 150,
                           fill=wall_dark, outline="", tags="bg")

        # Toit
        c.create_polygon(cx - 52, t + 58, cx, t + 4, cx + 52, t + 58,
                         fill=roof_dark, outline="", tags="bg")
        c.create_polygon(cx - 50, t + 56, cx, t + 6, cx + 50, t + 56,
                         fill=roof_col, outline=roof_dark, width=1, tags="bg")

        # Tuiles
        for ty in range(t + 16, t + 56, 8):
            offset = int((ty - t - 6) * 0.82)
            c.create_line(cx - offset, ty, cx + offset, ty,
                          fill=roof_dark, width=1, tags="bg")
            for tx in range(cx - offset + 8, cx + offset, 14):
                c.create_line(tx, ty, tx - 3, ty + 8,
                              fill=roof_dark, width=1, tags="bg")

        # Crête
        c.create_line(cx - 2, t + 6, cx + 2, t + 6,
                      fill=roof_dark, width=2, tags="bg")

        # Annexe gauche
        c.create_rectangle(cx - 74, t + 84, cx - 42, t + 150,
                           fill=wall_col, outline="#9aacb4", width=1, tags="bg")
        c.create_polygon(cx - 78, t + 88, cx - 58, t + 68, cx - 38, t + 88,
                         fill=roof_col, outline=roof_dark, width=1, tags="bg")

        # Cheminée
        c.create_rectangle(cx + 18, t + 4, cx + 32, t + 36,
                           fill=roof_col, outline=roof_dark, width=1, tags="bg")
        for by in range(t + 6, t + 34, 8):
            c.create_line(cx + 18, by, cx + 32, by, fill=roof_dark, width=1, tags="bg")
        c.create_rectangle(cx + 15, t + 2, cx + 35, t + 8,
                           fill=roof_dark, outline="", tags="bg")

        # Fumée (ou smog pour niveau 3)
        smoke_colors = (["#ddddcc", "#ccccbb", "#bbbbaa"] if lvl == 0
                        else ["#cce0f0", "#aac8e0", "#88b0d0"] if lvl == 1
                        else ["#886688", "#664466", "#553355"])
        for i, (ox, oy, r) in enumerate([(cx+24, t-6, 5), (cx+26, t-14, 4), (cx+22, t-21, 6)]):
            c.create_oval(ox - r, oy - r, ox + r, oy + r,
                          fill=smoke_colors[i], outline="", tags="bg")

        # Porte
        c.create_rectangle(cx - 12, t + 90, cx + 14, t + 150,
                           fill=door_col, outline="#4a2a10", width=2, tags="bg")
        c.create_rectangle(cx - 10, t + 92, cx + 12, t + 116,
                           fill=door_col, outline="#5a3018", width=1, tags="bg")
        c.create_rectangle(cx - 10, t + 118, cx + 12, t + 148,
                           fill=door_col, outline="#5a3018", width=1, tags="bg")
        c.create_oval(cx + 6, t + 128, cx + 11, t + 134,
                      fill="#e8c840", outline="#c0a020", width=1, tags="bg")

        # Fenêtre gauche
        c.create_rectangle(cx - 40, t + 66, cx - 16, t + 96,
                           fill="#5a3018", outline="#4a2010", width=2, tags="bg")
        c.create_rectangle(cx - 38, t + 68, cx - 18, t + 94,
                           fill=win_col, outline="", tags="bg")
        c.create_line(cx - 28, t + 68, cx - 28, t + 94, fill="#4a2010", width=1, tags="bg")
        c.create_line(cx - 38, t + 81, cx - 18, t + 81, fill="#4a2010", width=1, tags="bg")
        c.create_polygon(cx - 37, t + 69, cx - 30, t + 69, cx - 37, t + 79,
                         fill="#d8eeff", outline="", tags="bg")
        c.create_rectangle(cx - 42, t + 94, cx - 14, t + 98,
                           fill="#b0b8c0", outline="#8898a0", width=1, tags="bg")

        # Fenêtre droite
        c.create_rectangle(cx + 16, t + 66, cx + 40, t + 96,
                           fill="#5a3018", outline="#4a2010", width=2, tags="bg")
        c.create_rectangle(cx + 18, t + 68, cx + 38, t + 94,
                           fill=win_col, outline="", tags="bg")
        c.create_line(cx + 28, t + 68, cx + 28, t + 94, fill="#4a2010", width=1, tags="bg")
        c.create_line(cx + 18, t + 81, cx + 38, t + 81, fill="#4a2010", width=1, tags="bg")
        c.create_polygon(cx + 19, t + 69, cx + 26, t + 69, cx + 19, t + 79,
                         fill="#d8eeff", outline="", tags="bg")
        c.create_rectangle(cx + 14, t + 94, cx + 42, t + 98,
                           fill="#b0b8c0", outline="#8898a0", width=1, tags="bg")

        # Lucarne
        cx2 = cx - 18
        c.create_polygon(cx2 - 10, t + 36, cx2, t + 26, cx2 + 10, t + 36,
                         fill=roof_col, outline=roof_dark, width=1, tags="bg")
        c.create_rectangle(cx2 - 8, t + 36, cx2 + 8, t + 50,
                           fill="#5a3018", outline="#4a2010", width=1, tags="bg")
        c.create_rectangle(cx2 - 6, t + 38, cx2 + 6, t + 48,
                           fill=win_col, outline="", tags="bg")

        # Gouttière
        c.create_rectangle(cx - 52, t + 55, cx + 52, t + 60,
                           fill="#7a8888", outline="#5a6868", width=1, tags="bg")
        c.create_rectangle(cx + 40, t + 60, cx + 44, t + 150,
                           fill="#7a8888", outline="", tags="bg")

        # Boîte aux lettres
        c.create_rectangle(cx - 84, t + 124, cx - 76, t + 134,
                           fill="#cc3322", outline="#8a1a10", width=1, tags="bg")
        c.create_rectangle(cx - 86, t + 120, cx - 74, t + 126,
                           fill="#cc3322", outline="#8a1a10", width=1, tags="bg")
        c.create_polygon(cx - 86, t + 120, cx - 80, t + 116, cx - 74, t + 120,
                         fill="#dd4433", outline="", tags="bg")
        c.create_line(cx - 80, t + 134, cx - 80, t + 150,
                      fill="#8a7a5a", width=2, tags="bg")

        # Chemin
        for i in range(4):
            py = t + 150 + i * 2
            pw = 10 + i * 4
            c.create_rectangle(cx - pw // 2 - 2, py, cx + pw // 2 + 2, py + 3,
                               fill="#c0b0a0", outline="#a09080", width=1, tags="bg")

    def _draw_tree(self, x, y, scale=1.0, lvl=0):
        c = self.canvas
        if lvl == 0:
            trunk_col = "#71451e"
            leaf_cols = ["#67b84f", "#5cad47", "#72c75a"]
        elif lvl == 1:
            trunk_col = "#4a6a7a"
            leaf_cols = ["#1a7a8a", "#2a8a9a", "#148878"]
        else:
            trunk_col = "#3a2a3a"
            leaf_cols = ["#4a5a2a", "#3a4a1a", "#5a6a30"]

        c.create_polygon(
            x - 8*scale, y, x - 18*scale, y + 62*scale,
            x - 2*scale, y + 76*scale, x + 10*scale, y + 60*scale,
            x + 20*scale, y + 78*scale, x + 34*scale, y + 68*scale,
            x + 16*scale, y,
            fill=trunk_col, outline="", tags="bg"
        )
        c.create_oval(x - 34*scale, y - 28*scale, x + 10*scale, y + 12*scale,
                      fill=leaf_cols[0], outline="", tags="bg")
        c.create_oval(x - 8*scale, y - 34*scale, x + 38*scale, y + 12*scale,
                      fill=leaf_cols[1], outline="", tags="bg")
        c.create_oval(x - 24*scale, y - 2*scale, x + 28*scale, y + 30*scale,
                      fill=leaf_cols[2], outline="", tags="bg")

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

    # ══════════════════════════════════════════════════════════════
    #  BARRE DES DÉFENSEURS
    # ══════════════════════════════════════════════════════════════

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

        unlocked = max(getattr(self.engine, "high_level", 0), self.engine.level_index)

        card_w = 96
        card_h = 74
        start_x = 10
        y = 53

        for i, (dtype, data) in enumerate(DEFENDERS.items()):
            x = start_x + i * (card_w + 4)
            locked = data.get("unlock_level", 0) > unlocked
            self._draw_defender_card(c, dtype, data, x, y, card_w, card_h, locked)

        # Bouton Encyclopédie
        enc_cx = WINDOW_W - 82
        enc_cy = 68
        er = c.create_rectangle(
            enc_cx - 74, enc_cy - 14, enc_cx + 74, enc_cy + 14,
            fill="#1a3a5a", outline="#4a8aaa", width=2, tags="defender_bar"
        )
        et = c.create_text(
            enc_cx, enc_cy,
            text="📖 Encyclopédie",
            font=("Arial", 10, "bold"),
            fill="#aaddff",
            tags="defender_bar"
        )
        for item in (er, et):
            c.tag_bind(item, "<Button-1>",
                       lambda e: EncyclopediaOverlay(self.root, self.canvas, self.engine))
            c.tag_bind(item, "<Enter>", lambda e, ri=er: c.itemconfig(ri, fill="#2a5a8a"))
            c.tag_bind(item, "<Leave>", lambda e, ri=er: c.itemconfig(ri, fill="#1a3a5a"))

        # Bouton Pelle
        shovel_cx = WINDOW_W - 82
        shovel_cy = 103
        shovel_selected = self.engine.selected_defender == "__shovel__"
        shovel_bg = "#7a2a00" if shovel_selected else "#3a1a00"
        shovel_border = "#ffaa44" if shovel_selected else "#aa5522"

        sr = c.create_rectangle(
            shovel_cx - 44, shovel_cy - 14, shovel_cx + 44, shovel_cy + 14,
            fill=shovel_bg, outline=shovel_border, width=2, tags="defender_bar"
        )
        sx = shovel_cx - 28
        sy = shovel_cy
        c.create_line(sx, sy + 10, sx + 3, sy - 10,
                      fill="#c8a060", width=3, tags="defender_bar")
        c.create_polygon(
            sx - 7, sy - 7, sx + 13, sy - 12, sx + 16, sy - 3, sx + 3, sy + 1,
            fill="#aaaaaa", outline="#666666", width=1, tags="defender_bar"
        )
        c.create_line(sx - 7, sy - 7, sx + 16, sy - 3,
                      fill="#dddddd", width=1, tags="defender_bar")
        lbl = c.create_text(
            shovel_cx + 4, shovel_cy,
            text="🔧 Pelle",
            font=("Arial", 8, "bold"),
            fill="#ffcc88" if shovel_selected else "#aa7744",
            tags="defender_bar"
        )
        if shovel_selected:
            c.create_rectangle(
                shovel_cx - 42, shovel_cy + 10, shovel_cx + 42, shovel_cy + 14,
                fill="#ff6600", outline="", tags="defender_bar"
            )
        for item in (sr, lbl):
            c.tag_bind(item, "<Button-1>", lambda e: self._on_shovel_click())
            c.tag_bind(item, "<Enter>", lambda e, ri=sr: c.itemconfig(ri, fill="#5a2a00"))
            c.tag_bind(item, "<Leave>",
                       lambda e, ri=sr, bg=shovel_bg: c.itemconfig(ri, fill=bg))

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
            fill=bg, outline=border, width=2,
            tags=("defender_bar", card_tag)
        )

        if locked:
            c.create_text(x + w // 2, y + h // 2, text="🔒",
                          font=("Arial", 20), tags=("defender_bar", card_tag))
        else:
            text_col = C_TEXT if affordable else "#555555"
            cost_col = C_SUN if affordable else "#886600"

            # Emoji centré — on retire le variation selector Unicode (\uFE0F)
            # qui décale le rendu de certains emojis comme ☀️ dans tkinter
            emoji_x = x + 16
            emoji_text = data["emoji"].replace("\uFE0F", "")
            c.create_text(emoji_x, y + h // 2,
                          text=emoji_text,
                          font=("Arial", 20),
                          anchor="center",
                          tags=("defender_bar", card_tag))

            short = data["label"].split(" ", 1)[-1]
            c.create_text(x + 34, y + 12, text=short, font=("Arial", 7, "bold"),
                          fill=text_col, anchor="w", tags=("defender_bar", card_tag))
            c.create_text(x + 34, y + 26, text=f"☀️ {data['cost']}",
                          font=("Arial", 8, "bold"), fill=cost_col, anchor="w",
                          tags=("defender_bar", card_tag))
            c.create_text(x + 34, y + 40, text=f"❤️ {data['hp']}",
                          font=("Arial", 7), fill="#aa4444", anchor="w",
                          tags=("defender_bar", card_tag))

            if selected:
                c.create_rectangle(x + 2, y + h - 8, x + w - 2, y + h - 2,
                                   fill="#00ff88", outline="",
                                   tags=("defender_bar", card_tag))

        if not locked:
            c.tag_bind(card_tag, "<Button-1>",
                       lambda e, d=dtype: self._on_card_click(d))
            c.tag_bind(card_tag, "<Enter>",
                       lambda e, r=rect: c.itemconfig(r, fill="#2a5a2a"))
            c.tag_bind(card_tag, "<Leave>",
                       lambda e, r=rect, b=bg: c.itemconfig(r, fill=b))

    def _on_shovel_click(self):
        if self.engine.selected_defender == "__shovel__":
            self.engine.selected_defender = None
        else:
            self.engine.selected_defender = "__shovel__"
        self._refresh_defender_bar()

    def _on_card_click(self, dtype):
        if self.engine.selected_defender == dtype:
            self.engine.selected_defender = None
            self._refresh_defender_bar()
            return
        if self.engine.selected_defender == "__shovel__":
            self.engine.selected_defender = None
        if self.engine.sun >= DEFENDERS[dtype]["cost"]:
            self.engine.selected_defender = dtype
            self._refresh_defender_bar()

    def _refresh_defender_bar(self):
        self.canvas.delete("defender_bar")
        self._draw_defender_bar()

    # ══════════════════════════════════════════════════════════════
    #  HUD
    # ══════════════════════════════════════════════════════════════

    def _draw_hud(self):
        c = self.canvas
        c.delete("hud")
        eng = self.engine
        lvl = LEVELS[eng.level_index]

        c.create_rectangle(0, 0, WINDOW_W, 52, fill="#060f06", outline="", tags="hud")

        c.create_text(10, 14, anchor="w", text=lvl["name"],
                      font=("Arial", 11, "bold"), fill=C_TEXT, tags="hud")
        c.create_text(10, 36, anchor="w", text=f"☀️ {eng.sun}",
                      font=("Arial", 14, "bold"), fill=C_SUN, tags="hud")

        c.create_text(220, 28, anchor="w", text=f"🏆 {eng.score}",
                      font=("Arial", 13, "bold"), fill=C_VICTORY, tags="hud")

        wt = f"Vague {eng.wave_index + 1}/{len(LEVELS[eng.level_index]['waves'])}"
        c.create_text(WINDOW_W - 10, 28, anchor="e", text=wt,
                      font=("Arial", 12, "bold"), fill=C_WAVE_TEXT, tags="hud")

        pb = c.create_rectangle(470, 6, 510, 46,
                                fill="#1a2a1a", outline="#4a9e4a", width=2, tags="hud")
        pt = c.create_text(490, 28, text="⏸", font=("Arial", 16),
                           fill="#ffcc00", tags="hud")
        for item in (pb, pt):
            c.tag_bind(item, "<Button-1>", lambda e: self._on_escape())

        bar_x1, bar_x2, bar_y1, bar_y2 = 720, 1030, 14, 32
        ratio = eng.garden_hp / eng.garden_max_hp if eng.garden_max_hp else 0
        fill_col = ("#2dd45f" if ratio > 0.6 else
                    "#ffb347" if ratio > 0.3 else "#ff5b5b")

        c.create_text(bar_x1 - 10, 23, text="Santé jardin", anchor="e",
                      font=("Arial", 10, "bold"), fill="#dbffd2", tags="hud")
        c.create_rectangle(bar_x1, bar_y1, bar_x2, bar_y2,
                           fill="#203020", outline="#5d8e5d", width=2, tags="hud")
        c.create_rectangle(bar_x1, bar_y1,
                           bar_x1 + int((bar_x2 - bar_x1) * ratio), bar_y2,
                           fill=fill_col, outline="", tags="hud")

        c.create_text(bar_x2 + 10, 23, anchor="w",
                      text=f"{int(eng.garden_hp)}/{eng.garden_max_hp}",
                      font=("Arial", 9), fill="#dbffd2", tags="hud")

        if eng.state == "paused":
            c.create_text(WINDOW_W // 2, 28, text="⏸ PAUSE",
                          font=("Arial", 18, "bold"), fill="#ffcc00", tags="hud")

        if eng.selected_defender == "__shovel__":
            c.create_text(
                WINDOW_W // 2, 42, anchor="center",
                text="Mode pelle — Cliquez sur une plante pour la supprimer (remboursement 50%)",
                font=("Arial", 9, "italic"), fill="#ffaa44", tags="hud"
            )
        elif eng.selected_defender:
            d = DEFENDERS[eng.selected_defender]
            c.create_text(
                WINDOW_W // 2, 42, anchor="center",
                text=f"Sélectionné : {d['emoji']} {d['label']} — Clic droit pour annuler",
                font=("Arial", 9, "italic"), fill="#aaffaa", tags="hud"
            )

        c.tag_raise("hud")

    def update_hud(self):
        self._draw_hud()
        self._draw_grid_cells()
        self._refresh_defender_bar()

    # ══════════════════════════════════════════════════════════════
    #  ÉVÉNEMENTS
    # ══════════════════════════════════════════════════════════════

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
        w, h = 400, 360
        x0 = WINDOW_W // 2 - w // 2
        y0 = WINDOW_H // 2 - h // 2
        c.create_rectangle(x0, y0, x0 + w, y0 + h,
                           fill="#0a1a0a", outline="#4a9e4a", width=3,
                           tags="pause_overlay")
        c.create_text(WINDOW_W // 2, y0 + 50, text="⏸ PAUSE",
                      font=("Arial", 28, "bold"), fill="#ffcc00", tags="pause_overlay")

        btns = [
            ("▶ Reprendre", self._resume_from_pause),
            ("📖 Encyclopédie",
             lambda: EncyclopediaOverlay(self.root, self.canvas, self.engine)),
            ("🏠 Quitter le niveau", self.engine.show_menu),
            ("❌ Quitter le jeu", self.root.destroy),
        ]
        for i, (txt, cmd) in enumerate(btns):
            by = y0 + 120 + i * 55
            r = c.create_rectangle(
                WINDOW_W // 2 - 120, by - 20, WINDOW_W // 2 + 120, by + 20,
                fill="#224422", outline="#4a9e4a", tags="pause_overlay"
            )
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
        if my < 140:
            return
        if self.engine.collect_sun(mx, my):
            return
        row, col = self._pixel_to_cell(mx, my)
        if row is not None:
            if self.engine.selected_defender == "__shovel__":
                if self.engine.grid[row][col] is not None:
                    self.engine.remove_defender(row, col)
                    self.engine.selected_defender = None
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