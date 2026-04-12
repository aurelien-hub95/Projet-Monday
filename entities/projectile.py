"""
Classe Projectile : un projectile tiré par un défenseur.
"""

from core.constants import WINDOW_W


class Projectile:
    def __init__(self, x, y, direction, damage, emoji, color, target_row):
        self.x          = float(x)
        self.y          = float(y)
        self.direction  = direction   # 1 = droite, -1 = gauche
        self.speed      = 8.0
        self.damage     = damage
        self.emoji      = emoji or "●"
        self.color      = color
        self.target_row = target_row
        self.alive      = True
        self._ids       = []

    def update(self, dt_ms: float):
        self.x += self.direction * self.speed * dt_ms / 50.0
        if self.x > WINDOW_W + 20 or self.x < -20:
            self.alive = False

    def check_hit(self, pollueurs: list):
        """Retourne le premier pollueur touché sur la bonne rangée, ou None."""
        for p in pollueurs:
            if not p.alive:
                continue
            if p.row != self.target_row:
                continue
            if abs(p.px - self.x) < 30:
                return p
        return None

    def draw(self, canvas):
        self._clear_ids(canvas)
        self._ids.append(canvas.create_text(
            int(self.x), int(self.y),
            text=self.emoji, font=("Arial", 14), fill=self.color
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
