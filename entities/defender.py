"""
Classe Defender : un défenseur placé sur la grille.
"""

import time
from core.constants import GRID_X, GRID_Y, CELL_W, CELL_H, C_HP_ECO
from data.defenders import DEFENDERS


class Defender:
    def __init__(self, dtype: str, row: int, col: int, canvas):
        self.dtype  = dtype
        self.row    = row
        self.col    = col
        self.canvas = canvas
        data = DEFENDERS[dtype]

        self.hp              = data["hp"]
        self.max_hp          = data["hp"]
        self.cooldown        = data["cooldown"]
        self.action          = data["action"]
        self.action_val      = data["action_val"]
        self.range           = data["range"]
        self.emoji           = data["emoji"]
        self.color           = data["color"]
        self.projectile_emoji = data["projectile"]

        self.last_action_time = 0
        self.alive = True

        # Position pixel centre
        self.px = GRID_X + col * CELL_W + CELL_W // 2
        self.py = GRID_Y + row * CELL_H + CELL_H // 2

        self._ids = []

    # ── Timing ─────────────────────────────────────────────────

    def can_act(self) -> bool:
        return (time.time() * 1000 - self.last_action_time) >= self.cooldown

    def mark_acted(self):
        self.last_action_time = time.time() * 1000

    # ── Combat ─────────────────────────────────────────────────

    def take_damage(self, dmg: int):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    # ── Rendu ──────────────────────────────────────────────────

    def draw(self, canvas):
        self._clear_ids(canvas)
        x, y = self.px, self.py

        self._ids.append(canvas.create_oval(
            x - 28, y - 28, x + 28, y + 28,
            fill=self.color, outline="#ffffff", width=2
        ))
        self._ids.append(canvas.create_text(
            x, y - 4, text=self.emoji, font=("Arial", 20), fill="white"
        ))
        self._draw_hp_bar(canvas, x, y)

    def _draw_hp_bar(self, canvas, x, y):
        bw, bh = 50, 6
        bx, by = x - bw // 2, y + 22
        self._ids.append(canvas.create_rectangle(
            bx, by, bx + bw, by + bh, fill="#440000", outline=""
        ))
        ratio = self.hp / self.max_hp
        color = C_HP_ECO if ratio > 0.5 else ("#ffaa00" if ratio > 0.25 else "#ff2222")
        self._ids.append(canvas.create_rectangle(
            bx, by, bx + int(bw * ratio), by + bh, fill=color, outline=""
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
