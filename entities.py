"""
Entités du jeu : Défenseurs (plantes éco) et Déchets (ennemis)
"""

import time
import random
import math
from constants import *


class Defender:
    """Un défenseur placé sur la grille."""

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
        return (time.time() * 1000 - self.last_action_time) >= self.cooldown

    def mark_acted(self):
        self.last_action_time = time.time() * 1000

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


class Pollueur:
    """Un déchet qui avance sur une rangée."""

    def __init__(self, ptype, row, engine):
        self.ptype = ptype
        self.row = row
        self.engine = engine
        data = POLLUEURS[ptype]

        self.hp = data["hp"] * 2
        self.max_hp = data["hp"] * 2
        self.base_speed = data["speed"]
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.reward = data["reward"]
        self.emoji = data["emoji"]
        self.color = data["color"]

        self.px = float(WINDOW_W + 50)
        self.py = float(GRID_Y + row * CELL_H + CELL_H // 2)

        self.alive = True
        self.reached_end = False
        self.attacking = None
        self.last_attack_time = 0
        self.attack_rate = 1200
        self.slow_timer = 0
        self._ids = []
        self._wobble = 0
        self.hit_distance = 58

    def update(self, dt_ms, defenders):
        if self.slow_timer > 0:
            self.slow_timer -= dt_ms
            self.speed = self.base_speed * 0.4
        else:
            self.speed = self.base_speed

        target = self._find_target(defenders)

        if target:
            distance = self.px - target.px

            if distance <= self.hit_distance:
                self.attacking = target
                now = time.time() * 1000
                if now - self.last_attack_time >= self.attack_rate:
                    target.take_damage(self.damage)
                    self.last_attack_time = now
                    if not target.alive:
                        self.attacking = None
            else:
                self.attacking = None
                self.px -= self.speed * dt_ms / 50.0
        else:
            self.attacking = None
            self.px -= self.speed * dt_ms / 50.0

        if self.px < GRID_X - CELL_W:
            self.reached_end = True

        self._wobble = (self._wobble + 5) % 360

    def _find_target(self, defenders):
        candidates = [
            d for d in defenders
            if d.alive and d.row == self.row and d.px < self.px
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda d: d.px)

    def take_damage(self, dmg):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    def apply_slow(self, duration_ms=3000):
        self.slow_timer = duration_ms

    def _draw_sprite(self, canvas, x, y, w):
        """Dessine un sprite custom selon le type d'ennemi."""
        ids = []
        t = self.ptype

        if t == "plastique":
            # Sac plastique translucide avec anses
            ids.append(canvas.create_polygon(
                x-18, y-10, x-22, y+18, x-12, y+26, x+12, y+26, x+22, y+18, x+18, y-10,
                fill="#aaaacc", outline="#7777aa", width=2))
            ids.append(canvas.create_polygon(
                x-18, y-10, x-10, y-22, x-4, y-16, x-4, y-10,
                fill="", outline="#7777aa", width=2))
            ids.append(canvas.create_polygon(
                x+18, y-10, x+10, y-22, x+4, y-16, x+4, y-10,
                fill="", outline="#7777aa", width=2))
            ids.append(canvas.create_oval(x-10, y-4, x+10, y+12, fill="#ccccee", outline=""))
            ids.append(canvas.create_line(x-8, y+6, x+8, y+6, fill="#8888bb", width=1))
            ids.append(canvas.create_line(x-6, y+12, x+6, y+12, fill="#8888bb", width=1))
            # Symbole interdit plastique
            ids.append(canvas.create_oval(x-6, y-2, x+6, y+10, fill="", outline="#ff4444", width=2))
            ids.append(canvas.create_line(x-4, y+8, x+4, y, fill="#ff4444", width=2))

        elif t == "dechet":
            # Poubelle renversée avec déchets qui débordent
            ids.append(canvas.create_rectangle(x-18, y-4, x+18, y+24, fill="#7a5c3a", outline="#5a3c1a", width=2))
            ids.append(canvas.create_oval(x-20, y-12, x+20, y+2, fill="#8a6c4a", outline="#5a3c1a", width=2))
            ids.append(canvas.create_rectangle(x-14, y-20, x+14, y-8, fill="#6a4c2a", outline="#4a2c0a", width=1))
            # Déchets qui débordent (colorés)
            ids.append(canvas.create_oval(x-14, y-26, x-4, y-16, fill="#e86c3a", outline=""))
            ids.append(canvas.create_oval(x+2, y-28, x+14, y-18, fill="#5aaa44", outline=""))
            ids.append(canvas.create_oval(x-6, y-30, x+6, y-20, fill="#ddcc44", outline=""))
            ids.append(canvas.create_oval(x-10, y-18, x-2, y-10, fill="#cc5544", outline=""))
            # Couvercle tombé
            ids.append(canvas.create_oval(x+10, y+18, x+28, y+28, fill="#8a6c4a", outline="#5a3c1a", width=1))

        elif t == "fumee":
            # Nuage toxique avec yeux menaçants
            ids.append(canvas.create_oval(x-24, y-4, x+24, y+20, fill="#888899", outline=""))
            ids.append(canvas.create_oval(x-20, y-16, x+4, y+4, fill="#9999aa", outline=""))
            ids.append(canvas.create_oval(x-4, y-20, x+22, y+2, fill="#7777aa", outline=""))
            ids.append(canvas.create_oval(x-28, y+4, x-8, y+20, fill="#666677", outline=""))
            ids.append(canvas.create_oval(x+8, y+6, x+28, y+22, fill="#666677", outline=""))
            # Yeux rouges
            ids.append(canvas.create_oval(x-12, y-8, x-2, y+2, fill="#cc2222", outline="#ff4444", width=1))
            ids.append(canvas.create_oval(x+2, y-8, x+12, y+2, fill="#cc2222", outline="#ff4444", width=1))
            ids.append(canvas.create_oval(x-9, y-5, x-5, y-1, fill="#ff6666", outline=""))
            ids.append(canvas.create_oval(x+5, y-5, x+9, y-1, fill="#ff6666", outline=""))
            # Cheminée d'usine en haut
            ids.append(canvas.create_rectangle(x-4, y-32, x+4, y-18, fill="#555566", outline=""))

        elif t == "petrole":
            # Baril de pétrole avec fuite
            ids.append(canvas.create_oval(x-22, y-28, x+22, y-16, fill="#333333", outline="#222222", width=2))
            ids.append(canvas.create_rectangle(x-22, y-22, x+22, y+22, fill="#2a2a2a", outline="#222222", width=2))
            ids.append(canvas.create_oval(x-22, y+14, x+22, y+28, fill="#333333", outline="#222222", width=2))
            # Cerclages métalliques
            ids.append(canvas.create_rectangle(x-22, y-8, x+22, y-4, fill="#555544", outline=""))
            ids.append(canvas.create_rectangle(x-22, y+6, x+22, y+10, fill="#555544", outline=""))
            # Crâne danger
            ids.append(canvas.create_oval(x-8, y-16, x+8, y-2, fill="#ffeecc", outline=""))
            ids.append(canvas.create_oval(x-5, y-6, x+5, y+2, fill="#ffeecc", outline=""))
            ids.append(canvas.create_oval(x-6, y-14, x-2, y-10, fill="#2a2a2a", outline=""))
            ids.append(canvas.create_oval(x+2, y-14, x+6, y-10, fill="#2a2a2a", outline=""))
            # Fuite de pétrole
            ids.append(canvas.create_polygon(
                x+18, y+8, x+26, y+20, x+30, y+28, x+22, y+26, x+20, y+16,
                fill="#1a1a0a", outline=""))
            ids.append(canvas.create_oval(x+22, y+24, x+34, y+32, fill="#111100", outline=""))

        elif t == "acide":
            # Bidon chimique verdâtre avec avertissement
            ids.append(canvas.create_rectangle(x-16, y-24, x+16, y+24, fill="#6a8800", outline="#445500", width=2))
            ids.append(canvas.create_oval(x-16, y-28, x+16, y-18, fill="#7aaa00", outline="#445500", width=2))
            ids.append(canvas.create_oval(x-8, y-26, x+8, y-20, fill="#333300", outline=""))
            # Rayures danger jaune/noir
            for i in range(4):
                yy = y - 14 + i * 10
                ids.append(canvas.create_rectangle(x-14, yy, x+14, yy+5, fill="#ccdd00" if i%2==0 else "#333300", outline=""))
            # Signe ☣ simplifié
            ids.append(canvas.create_oval(x-5, y+8, x+5, y+18, fill="#ccdd00", outline=""))
            ids.append(canvas.create_line(x, y+13, x-8, y+22, fill="#ccdd00", width=2))
            ids.append(canvas.create_line(x, y+13, x+8, y+22, fill="#ccdd00", width=2))
            # Fuite acide
            ids.append(canvas.create_polygon(
                x-14, y+10, x-20, y+20, x-16, y+28, x-10, y+20,
                fill="#88cc00", outline=""))

        elif t == "boss":
            # Méga-déchet : monstre fait de déchets assemblés
            # Corps principal
            ids.append(canvas.create_oval(x-30, y-28, x+30, y+28, fill="#880000", outline="#cc0000", width=3))
            # Plaques de métal/déchets soudés
            ids.append(canvas.create_rectangle(x-28, y-10, x-18, y+10, fill="#555544", outline="#333322", width=1))
            ids.append(canvas.create_rectangle(x+18, y-10, x+28, y+10, fill="#555544", outline="#333322", width=1))
            ids.append(canvas.create_rectangle(x-12, y+18, x+12, y+28, fill="#444433", outline=""))
            # Cornes
            ids.append(canvas.create_polygon(x-16, y-26, x-22, y-44, x-8, y-28, fill="#cc2222", outline="#880000", width=1))
            ids.append(canvas.create_polygon(x+16, y-26, x+22, y-44, x+8, y-28, fill="#cc2222", outline="#880000", width=1))
            # Yeux brillants
            ids.append(canvas.create_oval(x-14, y-14, x-2, y-2, fill="#ff0000", outline="#ffaa00", width=2))
            ids.append(canvas.create_oval(x+2, y-14, x+14, y-2, fill="#ff0000", outline="#ffaa00", width=2))
            ids.append(canvas.create_oval(x-11, y-11, x-5, y-5, fill="#ffdd00", outline=""))
            ids.append(canvas.create_oval(x+5, y-11, x+11, y-5, fill="#ffdd00", outline=""))
            # Bouche avec crocs
            ids.append(canvas.create_arc(x-12, y+4, x+12, y+18, start=200, extent=140, style="arc", outline="#ffaa00", width=2))
            ids.append(canvas.create_polygon(x-8, y+8, x-4, y+14, x, y+8, fill="#ffffff", outline=""))
            ids.append(canvas.create_polygon(x, y+8, x+4, y+14, x+8, y+8, fill="#ffffff", outline=""))
            # Crâne sur le front
            ids.append(canvas.create_text(x, y-6, text="☠", font=("Arial", 14, "bold"), fill="#ffcc00"))

        return ids

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        x = int(self.px)
        y = int(self.py)
        wobble_off = int(2 * math.sin(math.radians(self._wobble)))

        # Décalage vertical wobble sur tous les éléments du sprite
        canvas_orig_create_oval = canvas.create_oval
        canvas_orig_create_rect = canvas.create_rectangle
        canvas_orig_create_poly = canvas.create_polygon
        canvas_orig_create_text = canvas.create_text
        canvas_orig_create_line = canvas.create_line
        canvas_orig_create_arc  = canvas.create_arc

        # On wrappe temporairement pour injecter wobble_off dans y
        def _oval(*args, **kw):
            a = list(args)
            a[1] += wobble_off; a[3] += wobble_off
            return canvas_orig_create_oval(*a, **kw)
        def _rect(*args, **kw):
            a = list(args)
            a[1] += wobble_off; a[3] += wobble_off
            return canvas_orig_create_rect(*a, **kw)
        def _poly(*args, **kw):
            coords = list(args)
            new_coords = [c + wobble_off if i % 2 == 1 else c for i, c in enumerate(coords)]
            return canvas_orig_create_poly(*new_coords, **kw)
        def _text(*args, **kw):
            a = list(args)
            a[1] += wobble_off
            return canvas_orig_create_text(*a, **kw)
        def _line(*args, **kw):
            coords = list(args)
            new_coords = [c + wobble_off if i % 2 == 1 else c for i, c in enumerate(coords)]
            return canvas_orig_create_line(*new_coords, **kw)
        def _arc(*args, **kw):
            a = list(args)
            a[1] += wobble_off; a[3] += wobble_off
            return canvas_orig_create_arc(*a, **kw)

        canvas.create_oval = _oval
        canvas.create_rectangle = _rect
        canvas.create_polygon = _poly
        canvas.create_text = _text
        canvas.create_line = _line
        canvas.create_arc = _arc

        sprite_ids = self._draw_sprite(canvas, x, y, 28)
        self._ids.extend(sprite_ids)

        canvas.create_oval = canvas_orig_create_oval
        canvas.create_rectangle = canvas_orig_create_rect
        canvas.create_polygon = canvas_orig_create_poly
        canvas.create_text = canvas_orig_create_text
        canvas.create_line = canvas_orig_create_line
        canvas.create_arc = canvas_orig_create_arc

        if self.slow_timer > 0:
            # Cristaux de glace dessinés en canvas
            for angle in range(0, 360, 60):
                rad = math.radians(angle)
                cx2 = x + int(14 * math.cos(rad))
                cy2 = y - 34 + wobble_off + int(14 * math.sin(rad))
                cid = canvas.create_line(x, y - 34 + wobble_off, cx2, cy2, fill="#aaddff", width=2)
                self._ids.append(cid)
            cid = canvas.create_oval(x-5, y-39+wobble_off, x+5, y-29+wobble_off, fill="#cceeff", outline="#aaddff", width=1)
            self._ids.append(cid)

        bar_w = 50
        bar_h = 5
        bx = x - bar_w // 2
        by = y + 22 + wobble_off

        cid = canvas.create_rectangle(
            bx, by, bx + bar_w, by + bar_h,
            fill=C_HP_BAR_BG, outline=""
        )
        self._ids.append(cid)

        ratio = self.hp / self.max_hp
        cid = canvas.create_rectangle(
            bx, by, bx + int(bar_w * ratio), by + bar_h,
            fill=C_HP_BAR, outline=""
        )
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class Projectile:
    """Un projectile tiré par un défenseur."""

    def __init__(self, x, y, direction, damage, emoji, color, target_row):
        self.x = float(x)
        self.y = float(y)
        self.direction = direction
        self.speed = 8.0
        self.damage = damage
        self.emoji = emoji or "●"
        self.color = color
        self.target_row = target_row
        self.alive = True
        self._ids = []

    def update(self, dt_ms):
        self.x += self.direction * self.speed * dt_ms / 50.0
        if self.x > WINDOW_W + 20 or self.x < -20:
            self.alive = False

    def check_hit(self, pollueurs):
        for p in pollueurs:
            if not p.alive:
                continue
            if p.row == self.target_row:
                if abs(p.px - self.x) < 30:
                    return p
        return None

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        ix = int(self.x)
        iy = int(self.y)

        if self.emoji == "🟤":  # gland du chêne
            cid = canvas.create_oval(ix-6, iy-6, ix+6, iy+6, fill="#c8960c", outline="#8b6914", width=1)
            self._ids.append(cid)
            cid = canvas.create_rectangle(ix-3, iy-9, ix+3, iy-5, fill="#8b4513", outline="")
            self._ids.append(cid)
        elif self.emoji == "▸":  # épine du cactus
            cid = canvas.create_polygon(
                ix-8, iy-2, ix+8, iy, ix-8, iy+2,
                fill="#ccff88", outline="#88bb44", width=1)
            self._ids.append(cid)
        elif self.emoji == "💧":  # goutte algue
            cid = canvas.create_oval(ix-5, iy-7, ix+5, iy+5, fill="#44aadd", outline="#0077aa", width=1)
            self._ids.append(cid)
            cid = canvas.create_polygon(ix-3, iy-7, ix+3, iy-7, ix, iy-12, fill="#44aadd", outline="")
            self._ids.append(cid)
        elif self.emoji == "🐝":  # abeille projectile
            cid = canvas.create_oval(ix-5, iy-4, ix+5, iy+4, fill="#ffaa00", outline="#cc7700", width=1)
            self._ids.append(cid)
            cid = canvas.create_rectangle(ix-4, iy-2, ix+4, iy+1, fill="#222200", outline="")
            self._ids.append(cid)
            cid = canvas.create_oval(ix-8, iy-6, ix-2, iy-1, fill="#ddeeff", outline="#aaccee", width=1)
            self._ids.append(cid)
            cid = canvas.create_oval(ix+2, iy-6, ix+8, iy-1, fill="#ddeeff", outline="#aaccee", width=1)
            self._ids.append(cid)
        else:  # fallback : petite balle colorée
            cid = canvas.create_oval(ix-5, iy-5, ix+5, iy+5, fill=self.color, outline="#ffffff", width=1)
            self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class SunToken:
    """Un jeton soleil/énergie cliquable."""

    def __init__(self, x, y, value, canvas):
        self.x = x
        self.y = y
        self.vy = -1.5
        self.value = value
        self.canvas = canvas
        self.alive = True
        self.lifetime = 8000
        self.born = time.time() * 1000
        self._ids = []
        self._phase = 0

    def update(self, dt_ms):
        self._phase += 3
        self.y += self.vy
        if self.vy < 0:
            self.vy += 0.08
        elapsed = time.time() * 1000 - self.born
        if elapsed > self.lifetime:
            self.alive = False

    def is_clicked(self, mx, my):
        return abs(mx - self.x) < 22 and abs(my - self.y) < 22

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        pulse = int(3 * math.sin(math.radians(self._phase)))
        r = 18 + pulse

        # Rayons
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            rx1 = self.x + int((r + 2) * math.cos(rad))
            ry1 = self.y + int((r + 2) * math.sin(rad))
            rx2 = self.x + int((r + 8 + pulse) * math.cos(rad))
            ry2 = self.y + int((r + 8 + pulse) * math.sin(rad))
            cid = canvas.create_line(rx1, ry1, rx2, ry2, fill="#ffaa00", width=2)
            self._ids.append(cid)

        # Cercle principal
        cid = canvas.create_oval(
            self.x - r, self.y - r,
            self.x + r, self.y + r,
            fill="#ffd700", outline="#ffaa00", width=2)
        self._ids.append(cid)

        # Reflet brillant
        cid = canvas.create_oval(
            self.x - r//2, self.y - r//2,
            self.x, self.y,
            fill="#ffee88", outline="")
        self._ids.append(cid)

        # Valeur
        cid = canvas.create_text(
            self.x, self.y + 4,
            text=f"+{self.value}",
            font=("Arial", 9, "bold"), fill="#442200")
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class SlowPuddle:
    """Flaque de ralentissement déposée par l'Algue Marine. Persiste 6 secondes."""

    def __init__(self, x, y, row, canvas):
        self.x = x
        self.y = y
        self.row = row
        self.radius = CELL_W * 1.2
        self.canvas = canvas
        self.alive = True
        self.lifetime = 6000
        self.elapsed = 0
        self._ids = []
        self._phase = 0

    def update(self, dt_ms):
        self.elapsed += dt_ms
        self._phase = (self._phase + 4) % 360
        if self.elapsed >= self.lifetime:
            self.alive = False

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []
        if not self.alive:
            return

        r_px = int(self.radius)
        pulse = int(6 * math.sin(math.radians(self._phase)))
        rp = r_px + pulse

        cid = canvas.create_oval(
            self.x - rp, self.y - rp // 3,
            self.x + rp, self.y + rp // 3,
            fill="#003366", outline="#00aaff", width=2, stipple="gray25"
        )
        self._ids.append(cid)

        # Bulles animées
        for angle in range(0, 360, 72):
            a = math.radians(angle + self._phase)
            bx = self.x + int((rp * 0.5) * math.cos(a))
            by = self.y + int((rp * 0.18) * math.sin(a))
            cid = canvas.create_oval(bx - 4, by - 4, bx + 4, by + 4,
                                     fill="#44aadd", outline="")
            self._ids.append(cid)

        # Texte durée restante
        remaining = max(0, (self.lifetime - self.elapsed) / 1000)
        cid = canvas.create_text(self.x, self.y - rp // 3 - 12,
                                  text=f"❄️ {remaining:.1f}s",
                                  font=("Arial", 8, "bold"), fill="#aaddff")
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class Explosion:
    """Animation d'explosion temporaire."""

    def __init__(self, x, y, radius, canvas):
        self.x = x
        self.y = y
        self.radius = radius
        self.canvas = canvas
        self.frame = 0
        self.max_frames = 12
        self.alive = True
        self._ids = []

    def update(self):
        self.frame += 1
        if self.frame >= self.max_frames:
            self.alive = False

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        if not self.alive:
            return

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        if not self.alive:
            return

        progress = self.frame / self.max_frames
        r = int(self.radius * progress)
        alpha_colors = ["#ff6600", "#ff8800", "#ffaa00", "#ffcc44", "#ffee88"]
        color = alpha_colors[min(self.frame // 2, len(alpha_colors) - 1)]

        # Cercle principal
        cid = canvas.create_oval(
            self.x - r, self.y - r,
            self.x + r, self.y + r,
            fill=color, outline="", stipple="gray50"
        )
        self._ids.append(cid)

        # Rayons d'explosion
        nb_rays = 8
        for i in range(nb_rays):
            angle = math.radians(i * 360 / nb_rays + self.frame * 15)
            rx = self.x + int(r * math.cos(angle))
            ry = self.y + int(r * math.sin(angle))
            tip_x = self.x + int((r + 10) * math.cos(angle))
            tip_y = self.y + int((r + 10) * math.sin(angle))
            cid = canvas.create_line(rx, ry, tip_x, tip_y, fill="#ffdd44", width=2)
            self._ids.append(cid)

        # Centre brillant
        inner_r = max(4, r // 3)
        cid = canvas.create_oval(
            self.x - inner_r, self.y - inner_r,
            self.x + inner_r, self.y + inner_r,
            fill="#ffffff", outline=""
        )
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []