"""
Entités du jeu : Défenseurs (plantes éco) et Pollueurs (ennemis)
"""

import time
import random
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
        self.slow_effect = False  # Reçoit un ralentissement ?

        # Position pixel centre
        self.px = GRID_X + col * CELL_W + CELL_W // 2
        self.py = GRID_Y + row * CELL_H + CELL_H // 2

        # IDs canvas
        self._ids = []

    def can_act(self):
        return (time.time() * 1000 - self.last_action_time) >= self.cooldown

    def mark_acted(self):
        self.last_action_time = time.time() * 1000

    def take_damage(self, dmg):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    def draw(self, canvas, hover=False):
        """Dessine le défenseur sur le canvas."""
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        x, y = self.px, self.py
        # Fond coloré
        bg = self.color if not hover else "#ffffff"
        cid = canvas.create_oval(x-28, y-28, x+28, y+28,
                                  fill=bg, outline="#ffffff", width=2)
        self._ids.append(cid)

        # Emoji texte
        cid = canvas.create_text(x, y - 4, text=self.emoji,
                                   font=("Arial", 20), fill="white")
        self._ids.append(cid)

        # Barre de vie
        bar_w = 50
        bar_h = 6
        bx = x - bar_w // 2
        by = y + 22
        cid = canvas.create_rectangle(bx, by, bx + bar_w, by + bar_h,
                                        fill="#440000", outline="")
        self._ids.append(cid)
        ratio = self.hp / self.max_hp
        fill_color = C_HP_ECO if ratio > 0.5 else ("#ffaa00" if ratio > 0.25 else "#ff2222")
        cid = canvas.create_rectangle(bx, by, bx + int(bar_w * ratio), by + bar_h,
                                        fill=fill_color, outline="")
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class Pollueur:
    """Un pollueur qui avance sur une rangée."""

    def __init__(self, ptype, row, engine):
        self.ptype = ptype
        self.row = row
        self.engine = engine
        data = POLLUEURS[ptype]

        self.hp = data["hp"]
        self.max_hp = data["hp"]
        self.base_speed = data["speed"]
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.reward = data["reward"]
        self.emoji = data["emoji"]
        self.color = data["color"]

        # Commence hors écran à droite
        self.px = float(WINDOW_W + 50)
        self.py = float(GRID_Y + row * CELL_H + CELL_H // 2)

        self.alive = True
        self.reached_end = False
        self.attacking = None        # Défenseur cible
        self.last_attack_time = 0
        self.attack_rate = 1200      # ms entre attaques
        self.slow_timer = 0          # Durée restante du slow (ms)
        self._ids = []
        self._wobble = 0             # Animation

    def update(self, dt_ms, defenders):
        """Avance ou attaque selon la situation."""
        # Slow effect
        if self.slow_timer > 0:
            self.slow_timer -= dt_ms
            self.speed = self.base_speed * 0.4
        else:
            self.speed = self.base_speed

        # Cherche un défenseur devant soi sur la même rangée
        target = self._find_target(defenders)

        if target:
            self.attacking = target
            now = time.time() * 1000
            if now - self.last_attack_time >= self.attack_rate:
                target.take_damage(self.damage)
                self.last_attack_time = now
                if not target.alive:
                    self.attacking = None
        else:
            self.attacking = None
            # Avance vers la gauche
            self.px -= self.speed * dt_ms / 50.0

        # Détecte si on atteint le bord gauche
        if self.px < GRID_X - CELL_W:
            self.reached_end = True

        self._wobble = (self._wobble + 5) % 360

    def _find_target(self, defenders):
        """Cherche le premier défenseur sur la même rangée devant le pollueur."""
        candidates = [d for d in defenders
                      if d.alive and d.row == self.row and d.px < self.px]
        if not candidates:
            return None
        return max(candidates, key=lambda d: d.px)

    def take_damage(self, dmg):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    def apply_slow(self, duration_ms=3000):
        self.slow_timer = duration_ms

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        x = int(self.px)
        y = int(self.py)
        wobble_off = int(2 * __import__('math').sin(__import__('math').radians(self._wobble)))

        # Corps
        cid = canvas.create_oval(x - 28, y - 28 + wobble_off,
                                   x + 28, y + 28 + wobble_off,
                                   fill=self.color, outline="#ff4444", width=2)
        self._ids.append(cid)

        # Emoji
        cid = canvas.create_text(x, y - 4 + wobble_off,
                                   text=self.emoji,
                                   font=("Arial", 20), fill="white")
        self._ids.append(cid)

        # Indicateur slow
        if self.slow_timer > 0:
            cid = canvas.create_text(x, y - 34 + wobble_off,
                                       text="❄️", font=("Arial", 12))
            self._ids.append(cid)

        # Barre de vie
        bar_w = 50
        bar_h = 5
        bx = x - bar_w // 2
        by = y + 22 + wobble_off
        cid = canvas.create_rectangle(bx, by, bx + bar_w, by + bar_h,
                                        fill=C_HP_BAR_BG, outline="")
        self._ids.append(cid)
        ratio = self.hp / self.max_hp
        cid = canvas.create_rectangle(bx, by, bx + int(bar_w * ratio), by + bar_h,
                                        fill=C_HP_BAR, outline="")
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
        self.direction = direction    # 1 = droite, -1 = gauche, 0 = multiple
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
        """Retourne le pollueur touché ou None."""
        for p in pollueurs:
            if not p.alive:
                continue
            if abs(p.py - self.y) < CELL_H * 0.6:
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

        cid = canvas.create_text(int(self.x), int(self.y),
                                   text=self.emoji,
                                   font=("Arial", 14), fill=self.color)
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
        self.vy = -1.5        # Monte puis descend
        self.value = value
        self.canvas = canvas
        self.alive = True
        self.lifetime = 8000   # ms avant disparition
        self.born = time.time() * 1000
        self._ids = []
        self._phase = 0

    def update(self, dt_ms):
        self._phase += 3
        self.y += self.vy
        if self.vy < 0:
            self.vy += 0.08   # Gravité légère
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

        import math
        pulse = int(3 * math.sin(math.radians(self._phase)))
        r = 20 + pulse

        cid = canvas.create_oval(self.x - r, self.y - r,
                                   self.x + r, self.y + r,
                                   fill="#ffd700", outline="#ffaa00", width=2)
        self._ids.append(cid)
        cid = canvas.create_text(self.x, self.y,
                                   text="☀️", font=("Arial", 18))
        self._ids.append(cid)
        cid = canvas.create_text(self.x, self.y + 14,
                                   text=f"+{self.value}",
                                   font=("Arial", 8, "bold"), fill="#442200")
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

        progress = self.frame / self.max_frames
        r = int(self.radius * progress)
        alpha_colors = ["#ff6600", "#ff8800", "#ffaa00", "#ffcc44", "#ffee88"]
        color = alpha_colors[min(self.frame // 2, len(alpha_colors) - 1)]

        cid = canvas.create_oval(self.x - r, self.y - r,
                                   self.x + r, self.y + r,
                                   fill=color, outline="", stipple="gray50")
        self._ids.append(cid)
        cid = canvas.create_text(self.x, self.y, text="💥",
                                   font=("Arial", max(8, int(24 * progress))))
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []