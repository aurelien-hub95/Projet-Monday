import time
import random
import math
from core.constants import *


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


