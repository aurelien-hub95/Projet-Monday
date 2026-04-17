import time
import random
import math
from core.constants import *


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


