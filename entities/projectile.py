import time
import random
import math
from core.constants import *


class Projectile:
    """
    Projectile tiré par un défenseur.

    Deux modes :

    1. Linéaire (défaut) :
        x(t + dt) = x(t) + vx * dt       # déplacement horizontal constant

    2. Parabolique (parabolic=True) — utilisé par le Chêne :
        x(t + dt) = x(t) + vx * dt       # horizontal constant
        vy(t + dt) = vy(t) + g * dt      # gravité : accélère vy vers le bas
        y(t + dt)  = y(t)  + vy(t) * dt  # vertical influencé par vy

       La vitesse verticale initiale vy0 est calculée pour que le projectile
       atteigne son apogée à mi-chemin de la cible :
           vy0 = -g * (dx / vx) / 2
       avec dx = distance horizontale jusqu'à la cible.

    Constante :
        g = 0.25  px/tick²
    """

    GRAVITY = 0.25  # px/tick²

    def __init__(self, x, y, direction, damage, emoji, color,
                 target_row, parabolic=False, target_x=None):
        self.x          = float(x)
        self.y          = float(y)
        self.direction  = direction
        self.speed      = 8.0
        self.damage     = damage
        self.emoji      = emoji or "●"
        self.color      = color
        self.target_row = target_row
        self.alive      = True
        self._ids       = []

        self.parabolic  = parabolic

        if parabolic and target_x is not None:
            dx = abs(target_x - x)
            t_total = dx / self.speed
            vy_unclamped = -(self.GRAVITY * t_total) / 2.0

            # Apogée = y + vy² / (2*g) — on limite pour ne pas dépasser le haut de la case
            apex_y = self.y + (vy_unclamped ** 2) / (2 * self.GRAVITY)
            min_y = GRID_TOP  # ou la constante qui représente le haut de ta grille

            if apex_y < min_y:
                # vy max autorisé pour rester dans la grille
                self.vy = -math.sqrt(2 * self.GRAVITY * (self.y - min_y))
            else:
                self.vy = vy_unclamped
        else:
            self.vy = 0.0

    def update(self, dt_ms):
        # Déplacement horizontal (linéaire dans les deux modes)
        self.x += self.direction * self.speed * dt_ms / 50.0

        if self.parabolic:
            # Gravité : vy augmente à chaque tick
            self.vy += self.GRAVITY * dt_ms / 50.0
            # Déplacement vertical
            self.y += self.vy * dt_ms / 50.0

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

        if self.emoji == "🟤":  # gland du chêne — trajectoire parabolique
            # Rotation visuelle selon l'angle de la parabole
            angle = math.degrees(math.atan2(self.vy, self.speed)) if self.parabolic else 0
            cid = canvas.create_oval(
                ix - 6, iy - 6, ix + 6, iy + 6,
                fill="#c8960c", outline="#8b6914", width=1
            )
            self._ids.append(cid)
            # Chapeau du gland (tourne selon trajectoire)
            cap_y = iy - 9 if self.vy < 0 else iy + 5
            cid = canvas.create_rectangle(
                ix - 3, min(iy - 9, cap_y),
                ix + 3, min(iy - 5, cap_y + 4),
                fill="#8b4513", outline=""
            )
            self._ids.append(cid)

        elif self.emoji == "▸":  # épine du cactus
            cid = canvas.create_polygon(
                ix - 8, iy - 2, ix + 8, iy, ix - 8, iy + 2,
                fill="#ccff88", outline="#88bb44", width=1
            )
            self._ids.append(cid)

        elif self.emoji == "💧":  # goutte algue
            cid = canvas.create_oval(
                ix - 5, iy - 7, ix + 5, iy + 5,
                fill="#44aadd", outline="#0077aa", width=1
            )
            self._ids.append(cid)
            cid = canvas.create_polygon(
                ix - 3, iy - 7, ix + 3, iy - 7, ix, iy - 12,
                fill="#44aadd", outline=""
            )
            self._ids.append(cid)

        elif self.emoji == "🐝":  # abeille projectile
            cid = canvas.create_oval(
                ix - 5, iy - 4, ix + 5, iy + 4,
                fill="#ffaa00", outline="#cc7700", width=1
            )
            self._ids.append(cid)
            cid = canvas.create_rectangle(
                ix - 4, iy - 2, ix + 4, iy + 1,
                fill="#222200", outline=""
            )
            self._ids.append(cid)
            cid = canvas.create_oval(
                ix - 8, iy - 6, ix - 2, iy - 1,
                fill="#ddeeff", outline="#aaccee", width=1
            )
            self._ids.append(cid)
            cid = canvas.create_oval(
                ix + 2, iy - 6, ix + 8, iy - 1,
                fill="#ddeeff", outline="#aaccee", width=1
            )
            self._ids.append(cid)

        else:  # fallback
            cid = canvas.create_oval(
                ix - 5, iy - 5, ix + 5, iy + 5,
                fill=self.color, outline="#ffffff", width=1
            )
            self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []