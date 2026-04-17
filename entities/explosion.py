import time
import random
import math
from core.constants import *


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