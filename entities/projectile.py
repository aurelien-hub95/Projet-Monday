import time
import random
import math
from core.constants import *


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


