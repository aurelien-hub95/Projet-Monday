"""
Effets visuels et tokens : SunToken (jeton soleil cliquable) et Explosion.
Ces deux classes sont regroupées ici car elles partagent la même nature :
des objets temporaires purement visuels/interactifs sans logique de combat.
"""

import time
import math
from core.constants import C_SUN


class SunToken:
    """Jeton soleil / énergie cliquable qui flotte puis disparaît."""

    LIFETIME_MS = 8000

    def __init__(self, x, y, value, canvas):
        self.x      = x
        self.y      = float(y)
        self.vy     = -1.5
        self.value  = value
        self.canvas = canvas
        self.alive  = True
        self._born  = time.time() * 1000
        self._phase = 0
        self._ids   = []

    def update(self, dt_ms: float):
        self._phase += 3
        self.y += self.vy
        if self.vy < 0:
            self.vy += 0.08
        if time.time() * 1000 - self._born > self.LIFETIME_MS:
            self.alive = False

    def is_clicked(self, mx, my) -> bool:
        return abs(mx - self.x) < 22 and abs(my - self.y) < 22

    def draw(self, canvas):
        self._clear_ids(canvas)
        pulse = int(3 * math.sin(math.radians(self._phase)))
        r = 20 + pulse
        self._ids.append(canvas.create_oval(
            self.x - r, self.y - r, self.x + r, self.y + r,
            fill="#ffd700", outline="#ffaa00", width=2
        ))
        self._ids.append(canvas.create_text(
            self.x, self.y, text="☀️", font=("Arial", 18)
        ))
        self._ids.append(canvas.create_text(
            self.x, self.y + 14, text=f"+{self.value}",
            font=("Arial", 8, "bold"), fill="#442200"
        ))

    def erase(self, canvas):
        self._clear_ids(canvas)

    def _clear_ids(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class Explosion:
    """Animation d'explosion temporaire (champignon)."""

    MAX_FRAMES = 12

    def __init__(self, x, y, radius, canvas):
        self.x      = x
        self.y      = y
        self.radius = radius
        self.canvas = canvas
        self.frame  = 0
        self.alive  = True
        self._ids   = []

    def update(self):
        self.frame += 1
        if self.frame >= self.MAX_FRAMES:
            self.alive = False

    def draw(self, canvas):
        self._clear_ids(canvas)
        if not self.alive:
            return
        progress = self.frame / self.MAX_FRAMES
        r = int(self.radius * progress)
        colors = ["#ff6600", "#ff8800", "#ffaa00", "#ffcc44", "#ffee88"]
        color  = colors[min(self.frame // 2, len(colors) - 1)]
        self._ids.append(canvas.create_oval(
            self.x - r, self.y - r, self.x + r, self.y + r,
            fill=color, outline="", stipple="gray50"
        ))
        self._ids.append(canvas.create_text(
            self.x, self.y, text="💥",
            font=("Arial", max(8, int(24 * progress)))
        ))

    def erase(self, canvas):
        self._clear_ids(canvas)

    def _clear_ids(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []
