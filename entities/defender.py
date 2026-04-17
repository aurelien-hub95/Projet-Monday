import time
import random
import math
from core.constants import *


class Defender:

    def __init__(self, dtype, row, col, canvas):
        self.dtype = dtype
        self.row = row
        self.col = col
        self.canvas = canvas
        data = DEFENDERS[dtype]

        self.hp = data["hp"]
        self.max_hp = data["hp"]
        self.cooldown = data["cooldown"]
        self.action = data["action"]
        self.action_val = data["action_val"]
        self.range = data["range"]
        self.emoji = data["emoji"]
        self.color = data["color"]
        self.projectile_emoji = data["projectile"]

        self.last_action_time = 0
        self.alive = True
        self.slow_effect = False

        self.px = GRID_X + col * CELL_W + CELL_W // 2
        self.py = GRID_Y + row * CELL_H + CELL_H // 2

        self._ids = []

    def can_act(self):
        if self.dtype == "champignon":
            return not getattr(self, "exploded", False)
        return (time.time() * 1000 - self.last_action_time) >= self.cooldown

    def mark_acted(self):
        self.last_action_time = time.time() * 1000
        if self.dtype == "champignon":
            self.exploded = True
            self.alive = False

    def take_damage(self, dmg):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    def _draw_sprite(self, canvas, x, y, hover=False):
        """Dessine le sprite canvas 2D du défenseur selon son type."""
        ids = []
        t = self.dtype
        h = "#ffffff" if hover else None  # highlight outline

        if t == "tournesol":
            # Pétales jaunes autour du centre
            petal_col = "#ffcc00" if not hover else "#ffffff"
            for angle in range(0, 360, 45):
                rad = math.radians(angle)
                px2 = x + int(22 * math.cos(rad))
                py2 = y + int(22 * math.sin(rad))
                ids.append(canvas.create_oval(px2-7, py2-7, px2+7, py2+7, fill=petal_col, outline=""))
            # Centre marron
            ids.append(canvas.create_oval(x-12, y-12, x+12, y+12, fill="#8b4513", outline="#5a2d0c", width=2))
            # Points jaunes sur le centre
            for angle in range(0, 360, 60):
                rad = math.radians(angle)
                cx2 = x + int(6 * math.cos(rad))
                cy2 = y + int(6 * math.sin(rad))
                ids.append(canvas.create_oval(cx2-2, cy2-2, cx2+2, cy2+2, fill="#ffdd00", outline=""))

        elif t == "chene":
            # Tronc
            ids.append(canvas.create_rectangle(x-5, y+8, x+5, y+24, fill="#8b4513", outline="#5a2d0c", width=1))
            # Feuillage en 3 cercles verts
            ids.append(canvas.create_oval(x-18, y-8, x+18, y+18, fill="#228b22", outline="#145214", width=2))
            ids.append(canvas.create_oval(x-14, y-22, x+8, y+2, fill="#2aaa2a", outline=""))
            ids.append(canvas.create_oval(x-4, y-24, x+18, y+0, fill="#1a8b1a", outline=""))
            # Gland (projectile à venir)
            ids.append(canvas.create_oval(x-4, y+2, x+4, y+10, fill="#c8960c", outline="#8b6914", width=1))
            ids.append(canvas.create_rectangle(x-3, y, x+3, y+3, fill="#8b4513", outline=""))

        elif t == "cactus":
            # Corps principal
            ids.append(canvas.create_rectangle(x-8, y-20, x+8, y+22, fill="#3d9900", outline="#2a6600", width=2))
            # Bras gauche
            ids.append(canvas.create_rectangle(x-20, y-8, x-8, y+2, fill="#3d9900", outline="#2a6600", width=1))
            ids.append(canvas.create_rectangle(x-20, y-16, x-15, y-8, fill="#3d9900", outline="#2a6600", width=1))
            # Bras droit
            ids.append(canvas.create_rectangle(x+8, y-4, x+20, y+6, fill="#3d9900", outline="#2a6600", width=1))
            ids.append(canvas.create_rectangle(x+15, y-12, x+20, y-4, fill="#3d9900", outline="#2a6600", width=1))
            # Épines
            for ex, ey in [(x-10,y-14),(x+10,y-10),(x-10,y+4),(x+10,y+8),(x,y-22)]:
                ids.append(canvas.create_line(ex, ey, ex+(3 if ex>x else -3), ey-4, fill="#ccff88", width=1))

        elif t == "champignon":
            # Pied blanc
            ids.append(canvas.create_rectangle(x-6, y+4, x+6, y+22, fill="#eeeeee", outline="#aaaaaa", width=1))
            # Chapeau rouge avec points blancs
            ids.append(canvas.create_oval(x-18, y-18, x+18, y+12, fill="#cc2222", outline="#880000", width=2))
            ids.append(canvas.create_oval(x-6, y-14, x+6, y-4, fill="#ffffff", outline=""))
            ids.append(canvas.create_oval(x+4, y-6, x+12, y+2, fill="#ffffff", outline=""))
            ids.append(canvas.create_oval(x-12, y-4, x-4, y+4, fill="#ffffff", outline=""))

        elif t == "algue":
            # Vagues d'algue marine
            for i, (ox, oy, col) in enumerate([(-8,-10,"#0099cc"),( 2,-16,"#00bbdd"),(-4, -2,"#007aaa")]):
                ids.append(canvas.create_oval(x+ox-10, y+oy, x+ox+10, y+oy+20, fill=col, outline=""))
            # Bulles
            ids.append(canvas.create_oval(x-16, y-20, x-10, y-14, fill="#aaddff", outline=""))
            ids.append(canvas.create_oval(x+10, y-16, x+16, y-10, fill="#aaddff", outline=""))
            ids.append(canvas.create_oval(x-4, y-24, x+2, y-18, fill="#cceeff", outline=""))

        elif t == "lierre":
            # Mur de briques
            for row_i in range(3):
                for col_i in range(2):
                    bx2 = x - 20 + col_i * 22 + (row_i % 2) * 11
                    by2 = y - 18 + row_i * 14
                    ids.append(canvas.create_rectangle(bx2, by2, bx2+20, by2+12, fill="#8b4513", outline="#5a2d0c", width=1))
            # Feuilles de lierre
            for lx, ly in [(x-16,y-24),(x+8,y-22),(x-4,y-28),(x+16,y-10),(x-18,y-8)]:
                ids.append(canvas.create_oval(lx-7, ly-6, lx+7, ly+6, fill="#006600", outline="#004400", width=1))
            # Tige
            ids.append(canvas.create_line(x-10,y-22, x+14,y-8, fill="#004400", width=2))

        elif t == "abeille":
            # Corps jaune/noir rayé
            ids.append(canvas.create_oval(x-12, y-8, x+12, y+14, fill="#ffaa00", outline="#cc7700", width=2))
            for i in range(3):
                yy = y - 4 + i * 6
                ids.append(canvas.create_rectangle(x-11, yy, x+11, yy+3, fill="#222200", outline=""))
            # Tête
            ids.append(canvas.create_oval(x-8, y-18, x+8, y-6, fill="#ffcc00", outline="#cc7700", width=1))
            # Yeux
            ids.append(canvas.create_oval(x-5, y-16, x-1, y-12, fill="#111100", outline=""))
            ids.append(canvas.create_oval(x+1, y-16, x+5, y-12, fill="#111100", outline=""))
            # Ailes transparentes
            ids.append(canvas.create_oval(x-24, y-22, x-4, y-4, fill="#ddeeff", outline="#aaccee", width=1))
            ids.append(canvas.create_oval(x+4, y-22, x+24, y-4, fill="#ddeeff", outline="#aaccee", width=1))
            # Dard
            ids.append(canvas.create_polygon(x-4,y+14, x+4,y+14, x,y+22, fill="#cc7700", outline=""))

        elif t == "solaire":
            # Panneau central bleu foncé
            ids.append(canvas.create_rectangle(x-22, y-18, x+22, y+18, fill="#003366", outline="#0055aa", width=2))
            # Grille du panneau
            for gx in range(-8, 22, 15):
                ids.append(canvas.create_line(x+gx, y-18, x+gx, y+18, fill="#0055aa", width=1))
            for gy in range(-6, 18, 12):
                ids.append(canvas.create_line(x-22, y+gy, x+22, y+gy, fill="#0055aa", width=1))
            # Cellules solaires brillantes
            for cx2, cy2 in [(x-14,y-10),(x+2,y-10),(x-14,y+4),(x+2,y+4)]:
                ids.append(canvas.create_rectangle(cx2, cy2, cx2+12, cy2+10, fill="#0077cc", outline=""))
                ids.append(canvas.create_line(cx2+3, cy2+2, cx2+9, cy2+8, fill="#44aaff", width=1))
            # Support
            ids.append(canvas.create_rectangle(x-3, y+18, x+3, y+26, fill="#888888", outline=""))
            ids.append(canvas.create_rectangle(x-10, y+24, x+10, y+28, fill="#666666", outline=""))
            # Rayons lumineux
            for angle in [30, 60, 120, 150]:
                rad = math.radians(angle)
                ids.append(canvas.create_line(
                    x + int(24*math.cos(rad)), y + int(14*math.sin(rad)),
                    x + int(34*math.cos(rad)), y + int(20*math.sin(rad)),
                    fill="#ffdd44", width=2))

        return ids

    def draw(self, canvas, hover=False):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        x, y = self.px, self.py

        # Fond de cellule (halo)
        cid = canvas.create_oval(
            x - 30, y - 30, x + 30, y + 30,
            fill="#1a3a1a" if not hover else "#2a5a2a",
            outline=self.color if not hover else "#ffffff",
            width=2
        )
        self._ids.append(cid)

        # Sprite canvas 2D
        self._ids.extend(self._draw_sprite(canvas, x, y, hover))

        bar_w = 50
        bar_h = 6
        bx = x - bar_w // 2
        by = y + 26

        cid = canvas.create_rectangle(
            bx, by, bx + bar_w, by + bar_h,
            fill="#440000", outline=""
        )
        self._ids.append(cid)

        ratio = self.hp / self.max_hp
        fill_color = C_HP_ECO if ratio > 0.5 else ("#ffaa00" if ratio > 0.25 else "#ff2222")

        cid = canvas.create_rectangle(
            bx, by, bx + int(bar_w * ratio), by + bar_h,
            fill=fill_color, outline=""
        )
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


