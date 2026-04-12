"""
Classe Pollueur : un ennemi qui avance de droite à gauche sur une rangée.
"""

import time
import math
from core.constants import WINDOW_W, GRID_X, GRID_Y, CELL_W, CELL_H, C_HP_BAR_BG, C_HP_BAR
from data.pollueurs import POLLUEURS


class Pollueur:
    def __init__(self, ptype: str, row: int, engine):
        self.ptype  = ptype
        self.row    = row
        self.engine = engine
        data = POLLUEURS[ptype]

        self.hp         = data["hp"]
        self.max_hp     = data["hp"]
        self.base_speed = data["speed"]
        self.speed      = data["speed"]
        self.damage     = data["damage"]
        self.reward     = data["reward"]
        self.emoji      = data["emoji"]
        self.color      = data["color"]

        self.px = float(WINDOW_W + 50)
        self.py = float(GRID_Y + row * CELL_H + CELL_H // 2)

        self.alive        = True
        self.reached_end  = False
        self.attacking    = None
        self.last_attack_time = 0
        self.attack_rate  = 1200
        self.slow_timer   = 0
        self._wobble      = 0
        self._ids         = []

    # ── Mise à jour ────────────────────────────────────────────

    def update(self, dt_ms: float, defenders: list):
        if self.slow_timer > 0:
            self.slow_timer -= dt_ms
            self.speed = self.base_speed * 0.4
        else:
            self.speed = self.base_speed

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
            self.px -= self.speed * dt_ms / 50.0

        if self.px < GRID_X - CELL_W:
            self.reached_end = True

        self._wobble = (self._wobble + 5) % 360

    def _find_target(self, defenders: list):
        candidates = [d for d in defenders if d.alive and d.row == self.row and d.px < self.px]
        return max(candidates, key=lambda d: d.px) if candidates else None

    # ── Combat ─────────────────────────────────────────────────

    def take_damage(self, dmg: int):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    def apply_slow(self, duration_ms: int = 3000):
        self.slow_timer = duration_ms

    # ── Rendu ──────────────────────────────────────────────────

    def draw(self, canvas):
        self._clear_ids(canvas)
        x = int(self.px)
        y = int(self.py)
        wo = int(2 * math.sin(math.radians(self._wobble)))

        self._ids.append(canvas.create_oval(
            x - 28, y - 28 + wo, x + 28, y + 28 + wo,
            fill=self.color, outline="#ff4444", width=2
        ))
        self._ids.append(canvas.create_text(
            x, y - 4 + wo, text=self.emoji, font=("Arial", 20), fill="white"
        ))
        if self.slow_timer > 0:
            self._ids.append(canvas.create_text(
                x, y - 34 + wo, text="❄️", font=("Arial", 12)
            ))
        self._draw_hp_bar(canvas, x, y, wo)

    def _draw_hp_bar(self, canvas, x, y, wo):
        bw, bh = 50, 5
        bx, by = x - bw // 2, y + 22 + wo
        self._ids.append(canvas.create_rectangle(
            bx, by, bx + bw, by + bh, fill=C_HP_BAR_BG, outline=""
        ))
        ratio = self.hp / self.max_hp
        self._ids.append(canvas.create_rectangle(
            bx, by, bx + int(bw * ratio), by + bh, fill=C_HP_BAR, outline=""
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
