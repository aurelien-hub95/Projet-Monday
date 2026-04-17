import time
import random
import math
from core.constants import *


class Particle:
    """
    Débris issu d'une explosion.

    Physique appliquée (schéma d'Euler explicite) :
        vy(t + dt) = vy(t) + g * dt      # gravité : accélère vers le bas
        y(t + dt)  = y(t)  + vy(t) * dt  # position verticale
        vx(t + dt) = vx(t) * f           # friction horizontale (f < 1)
        x(t + dt)  = x(t)  + vx(t) * dt  # position horizontale

    Constantes :
        g = 0.35  px/tick²   (gravité)
        f = 0.93             (friction air)
    """

    GRAVITY  = 0.35
    FRICTION = 0.93
    COLORS   = ["#ff6600", "#ff8800", "#ffaa00",
                "#ffdd44", "#ff4400", "#ffee88"]

    def __init__(self, x, y):
        self.x = float(x)
        self.y = float(y)

        # Éjection initiale vers le haut (angle dans l'arc supérieur)
        angle = random.uniform(-math.pi, -0.05)
        speed = random.uniform(3.0, 8.0)
        self.vx = speed * math.cos(angle) * random.choice([-1, 1])
        self.vy = speed * math.sin(angle) - random.uniform(1.0, 3.0)  # négatif = vers le haut

        self.color    = random.choice(self.COLORS)
        self.r        = random.randint(3, 7)
        self.lifetime = random.randint(14, 26)
        self.age      = 0
        self.alive    = True

    def update(self):
        # Gravité : vy augmente à chaque tick (tire vers le bas)
        self.vy += self.GRAVITY
        # Friction horizontale
        self.vx *= self.FRICTION
        # Déplacement
        self.x += self.vx
        self.y += self.vy

        self.age += 1
        if self.age >= self.lifetime:
            self.alive = False


class Explosion:

    NB_PARTICLES = 14

    def __init__(self, x, y, radius, canvas):
        self.x          = x
        self.y          = y
        self.radius     = radius
        self.canvas     = canvas
        self.frame      = 0
        self.max_frames = 14
        self.alive      = True
        self._ids       = []

        # Génération des débris avec gravité
        self.particles = [Particle(x, y) for _ in range(self.NB_PARTICLES)]

    def update(self):
        self.frame += 1
        if self.frame >= self.max_frames:
            self.alive = False
        for p in self.particles:
            if p.alive:
                p.update()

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

        # Rayons
        for i in range(8):
            angle = math.radians(i * 45 + self.frame * 15)
            rx  = self.x + int(r * math.cos(angle))
            ry  = self.y + int(r * math.sin(angle))
            tx  = self.x + int((r + 10) * math.cos(angle))
            ty  = self.y + int((r + 10) * math.sin(angle))
            cid = canvas.create_line(rx, ry, tx, ty, fill="#ffdd44", width=2)
            self._ids.append(cid)

        # Centre brillant
        ir  = max(4, r // 3)
        cid = canvas.create_oval(
            self.x - ir, self.y - ir,
            self.x + ir, self.y + ir,
            fill="#ffffff", outline=""
        )
        self._ids.append(cid)

        # Débris avec gravité — chaque particule a suivi vy += g
        for p in self.particles:
            if not p.alive:
                continue
            fade  = 1.0 - p.age / p.lifetime
            rd    = max(1, int(p.r * fade))
            cid   = canvas.create_oval(
                p.x - rd, p.y - rd,
                p.x + rd, p.y + rd,
                fill=p.color, outline=""
            )
            self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []