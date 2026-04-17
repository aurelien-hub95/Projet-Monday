import time
import random
import math
from core.constants import *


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


