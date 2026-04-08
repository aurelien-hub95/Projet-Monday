"""
<<<<<<< HEAD
Entités du jeu : Défenseurs (plantes éco) et Pollueurs (ennemis)
"""

import time
import random
from constants import *


class Defender:
    """Un défenseur placé sur la grille."""

    def __init__(self, dtype, row, col, canvas):
        self.dtype = dtype
        self.row = row
        self.col = col
        self.canvas = canvas
        data = DEFENDERS[dtype]

        self.hp = data["hp"]
        self.max_hp = data["hp"]
        self.cooldown = data["cooldown"]
        self.action = data["action"]
        self.action_val = data["action_val"]
        self.range = data["range"]
        self.emoji = data["emoji"]
        self.color = data["color"]
        self.projectile_emoji = data["projectile"]

        self.last_action_time = 0
        self.alive = True
        self.slow_effect = False  # Reçoit un ralentissement ?

        # Position pixel centre
        self.px = GRID_X + col * CELL_W + CELL_W // 2
        self.py = GRID_Y + row * CELL_H + CELL_H // 2

        # IDs canvas
        self._ids = []

    def can_act(self):
        return (time.time() * 1000 - self.last_action_time) >= self.cooldown

    def mark_acted(self):
        self.last_action_time = time.time() * 1000

    def take_damage(self, dmg):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    def draw(self, canvas, hover=False):
        """Dessine le défenseur sur le canvas."""
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        x, y = self.px, self.py
        # Fond coloré
        bg = self.color if not hover else "#ffffff"
        cid = canvas.create_oval(x-28, y-28, x+28, y+28,
                                  fill=bg, outline="#ffffff", width=2)
        self._ids.append(cid)

        # Emoji texte
        cid = canvas.create_text(x, y - 4, text=self.emoji,
                                   font=("Arial", 20), fill="white")
        self._ids.append(cid)

        # Barre de vie
        bar_w = 50
        bar_h = 6
        bx = x - bar_w // 2
        by = y + 22
        cid = canvas.create_rectangle(bx, by, bx + bar_w, by + bar_h,
                                        fill="#440000", outline="")
        self._ids.append(cid)
        ratio = self.hp / self.max_hp
        fill_color = C_HP_ECO if ratio > 0.5 else ("#ffaa00" if ratio > 0.25 else "#ff2222")
        cid = canvas.create_rectangle(bx, by, bx + int(bar_w * ratio), by + bar_h,
                                        fill=fill_color, outline="")
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class Pollueur:
    """Un pollueur qui avance sur une rangée."""

    def __init__(self, ptype, row, engine):
        self.ptype = ptype
        self.row = row
        self.engine = engine
        data = POLLUEURS[ptype]

        self.hp = data["hp"]
        self.max_hp = data["hp"]
        self.base_speed = data["speed"]
        self.speed = data["speed"]
        self.damage = data["damage"]
        self.reward = data["reward"]
        self.emoji = data["emoji"]
        self.color = data["color"]

        # Commence hors écran à droite
        self.px = float(WINDOW_W + 50)
        self.py = float(GRID_Y + row * CELL_H + CELL_H // 2)

        self.alive = True
        self.reached_end = False
        self.attacking = None        # Défenseur cible
        self.last_attack_time = 0
        self.attack_rate = 1200      # ms entre attaques
        self.slow_timer = 0          # Durée restante du slow (ms)
        self._ids = []
        self._wobble = 0             # Animation

    def update(self, dt_ms, defenders):
        """Avance ou attaque selon la situation."""
        # Slow effect
        if self.slow_timer > 0:
            self.slow_timer -= dt_ms
            self.speed = self.base_speed * 0.4
        else:
            self.speed = self.base_speed

        # Cherche un défenseur devant soi sur la même rangée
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
            # Avance vers la gauche
            self.px -= self.speed * dt_ms / 50.0

        # Détecte si on atteint le bord gauche
        if self.px < GRID_X - CELL_W:
            self.reached_end = True

        self._wobble = (self._wobble + 5) % 360

    def _find_target(self, defenders):
        """Cherche le premier défenseur sur la même rangée devant le pollueur."""
        candidates = [d for d in defenders
                      if d.alive and d.row == self.row and d.px < self.px]
        if not candidates:
            return None
        return max(candidates, key=lambda d: d.px)

    def take_damage(self, dmg):
        self.hp = max(0, self.hp - dmg)
        if self.hp <= 0:
            self.alive = False

    def apply_slow(self, duration_ms=3000):
        self.slow_timer = duration_ms

    def draw(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []

        x = int(self.px)
        y = int(self.py)
        wobble_off = int(2 * __import__('math').sin(__import__('math').radians(self._wobble)))

        # Corps
        cid = canvas.create_oval(x - 28, y - 28 + wobble_off,
                                   x + 28, y + 28 + wobble_off,
                                   fill=self.color, outline="#ff4444", width=2)
        self._ids.append(cid)

        # Emoji
        cid = canvas.create_text(x, y - 4 + wobble_off,
                                   text=self.emoji,
                                   font=("Arial", 20), fill="white")
        self._ids.append(cid)

        # Indicateur slow
        if self.slow_timer > 0:
            cid = canvas.create_text(x, y - 34 + wobble_off,
                                       text="❄️", font=("Arial", 12))
            self._ids.append(cid)

        # Barre de vie
        bar_w = 50
        bar_h = 5
        bx = x - bar_w // 2
        by = y + 22 + wobble_off
        cid = canvas.create_rectangle(bx, by, bx + bar_w, by + bar_h,
                                        fill=C_HP_BAR_BG, outline="")
        self._ids.append(cid)
        ratio = self.hp / self.max_hp
        cid = canvas.create_rectangle(bx, by, bx + int(bar_w * ratio), by + bar_h,
                                        fill=C_HP_BAR, outline="")
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class Projectile:
    """Un projectile tiré par un défenseur."""

    def __init__(self, x, y, direction, damage, emoji, color, target_row):
        self.x = float(x)
        self.y = float(y)
        self.direction = direction    # 1 = droite, -1 = gauche, 0 = multiple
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
        """Retourne le pollueur touché ou None."""
        for p in pollueurs:
            if not p.alive:
                continue
            if abs(p.py - self.y) < CELL_H * 0.6:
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

        cid = canvas.create_text(int(self.x), int(self.y),
                                   text=self.emoji,
                                   font=("Arial", 14), fill=self.color)
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


class SunToken:
    """Un jeton soleil/énergie cliquable."""

    def __init__(self, x, y, value, canvas):
        self.x = x
        self.y = y
        self.vy = -1.5        # Monte puis descend
        self.value = value
        self.canvas = canvas
        self.alive = True
        self.lifetime = 8000   # ms avant disparition
        self.born = time.time() * 1000
        self._ids = []
        self._phase = 0

    def update(self, dt_ms):
        self._phase += 3
        self.y += self.vy
        if self.vy < 0:
            self.vy += 0.08   # Gravité légère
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

        import math
        pulse = int(3 * math.sin(math.radians(self._phase)))
        r = 20 + pulse

        cid = canvas.create_oval(self.x - r, self.y - r,
                                   self.x + r, self.y + r,
                                   fill="#ffd700", outline="#ffaa00", width=2)
        self._ids.append(cid)
        cid = canvas.create_text(self.x, self.y,
                                   text="☀️", font=("Arial", 18))
        self._ids.append(cid)
        cid = canvas.create_text(self.x, self.y + 14,
                                   text=f"+{self.value}",
                                   font=("Arial", 8, "bold"), fill="#442200")
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []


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

        progress = self.frame / self.max_frames
        r = int(self.radius * progress)
        alpha_colors = ["#ff6600", "#ff8800", "#ffaa00", "#ffcc44", "#ffee88"]
        color = alpha_colors[min(self.frame // 2, len(alpha_colors) - 1)]

        cid = canvas.create_oval(self.x - r, self.y - r,
                                   self.x + r, self.y + r,
                                   fill=color, outline="", stipple="gray50")
        self._ids.append(cid)
        cid = canvas.create_text(self.x, self.y, text="💥",
                                   font=("Arial", max(8, int(24 * progress))))
        self._ids.append(cid)

    def erase(self, canvas):
        for cid in self._ids:
            try:
                canvas.delete(cid)
            except Exception:
                pass
        self._ids = []
=======
entities.py v2 - Plant, Enemy, Projectile, Particle, Popup, SunToken
Soleils plus gros et visibles, popups plus grands.
"""
import math, random
import pygame
from constants import (
    CELL, GRID_X, GRID_Y, WIN_W, WIN_H,
    PLANT_DATA, WASTE_DATA,
    WHITE, GOLD, RED, GREEN, ICE_BLUE, ORANGE,
    HP_GREEN, HP_YELLOW, HP_RED, DARK_GRAY, GRAY,
)
from sprites import draw_plant, draw_enemy


class Particle:
    def __init__(self, x, y, color, vx=None, vy=None, size=5, life=30):
        self.x=float(x); self.y=float(y); self.color=color
        self.vx = vx if vx is not None else random.uniform(-3.5, 3.5)
        self.vy = vy if vy is not None else random.uniform(-4.5, 0.5)
        self.size=size; self.life=life; self.max=life

    def update(self):
        self.x+=self.vx; self.y+=self.vy; self.vy+=0.18
        self.life-=1; return self.life>0

    def draw(self, surf):
        alpha = int(255*self.life/self.max)
        r     = max(1, int(self.size*self.life/self.max))
        s = pygame.Surface((r*2+1, r*2+1), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (r,r), r)
        surf.blit(s, (int(self.x)-r, int(self.y)-r))


class Popup:
    def __init__(self, x, y, text, color, duration=70):
        self.x=x; self.y=float(y); self.text=text
        self.color=color; self.ttl=duration; self.max=duration

    def update(self):
        self.ttl-=1; self.y-=0.8; return self.ttl>0

    def draw(self, surf, font):
        alpha = int(255*self.ttl/self.max)
        t = font.render(self.text, True, self.color)
        t.set_alpha(alpha)
        surf.blit(t, (self.x-t.get_width()//2, int(self.y)))


class SunToken:
    """Jeton soleil - plus grand et plus visible pour les jeunes."""
    RADIUS = 26   # plus grand (avant: 20)

    def __init__(self, x, y, value):
        self.x = float(x); self.y = float(y)
        self.vy = -1.5
        self.value = value
        self.alive = True
        self.lifetime = 540   # 9s
        self.phase = random.uniform(0, math.pi*2)
        self.bob_speed = random.uniform(0.04, 0.06)

    def update(self):
        self.phase += self.bob_speed
        self.y += self.vy
        if self.vy < 0:
            self.vy += 0.07
        # Flottement doux
        if abs(self.vy) < 0.1:
            self.vy = 0.5 * math.sin(self.phase * 0.5)
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.alive = False
        return self.alive

    def is_clicked(self, mx, my):
        return math.hypot(mx-self.x, my-self.y) < self.RADIUS + 10

    def draw(self, surf, font):
        if not self.alive:
            return
        # Clignoter quand presque expire
        if self.lifetime < 120 and (self.lifetime // 8) % 2 == 0:
            return

        bob = int(4 * math.sin(self.phase))
        cx, cy = int(self.x), int(self.y) + bob
        r = self.RADIUS

        # Halo externe pulse
        pulse = int(4 * abs(math.sin(self.phase * 0.7)))
        halo_r = r + 10 + pulse
        halo = pygame.Surface((halo_r*2+4, halo_r*2+4), pygame.SRCALPHA)
        pygame.draw.circle(halo, (255, 230, 0, 50), (halo_r+2, halo_r+2), halo_r)
        surf.blit(halo, (cx - halo_r - 2, cy - halo_r - 2))

        # Rayons du soleil
        n_rays = 8
        for i in range(n_rays):
            a = math.radians(i * (360/n_rays) + self.phase * 30)
            r1, r2 = r + 4, r + 14 + pulse
            x1 = cx + int(math.cos(a) * r1)
            y1 = cy + int(math.sin(a) * r1)
            x2 = cx + int(math.cos(a) * r2)
            y2 = cy + int(math.sin(a) * r2)
            pygame.draw.line(surf, (255, 200, 0), (x1, y1), (x2, y2), 3)

        # Corps principal
        pygame.draw.circle(surf, (255, 200, 0), (cx, cy), r)
        pygame.draw.circle(surf, (255, 240, 100), (cx, cy), r-2)
        # Reflet
        pygame.draw.circle(surf, (255, 255, 180), (cx - r//3, cy - r//3), r//4)
        # Contour
        pygame.draw.circle(surf, (200, 150, 0), (cx, cy), r, 2)

        # Valeur bien visible
        lbl = font.render(f"+{self.value}", True, (80, 40, 0))
        surf.blit(lbl, (cx - lbl.get_width()//2, cy - lbl.get_height()//2))

        # "Clic!" flottant
        if self.lifetime > 480:
            clk = font.render("Clique!", True, (220, 180, 0))
            clk.set_alpha(int(180 * (self.lifetime - 480) / 60))
            surf.blit(clk, (cx - clk.get_width()//2, cy - r - 22))


class Plant:
    def __init__(self, kind, col, row):
        self.kind=kind; self.col=col; self.row=row
        self.fire_timer=0; self.prod_timer=0; self.heal_timer=0
        d=PLANT_DATA[kind]
        self.max_hp=d.get("hp"); self.hp=self.max_hp
        self.alive=True; self.shoot_anim=0
        self.place_anim=12  # animation d'apparition

    @property
    def px(self):
        return self.col*CELL + GRID_X + CELL//2

    @property
    def py(self):
        return self.row*CELL + GRID_Y + CELL//2

    def update(self, game):
        if not self.alive:
            return
        if self.place_anim > 0:
            self.place_anim -= 1
        d = PLANT_DATA[self.kind]
        pt = d["proj_type"]

        if pt == "sun":
            self.prod_timer += 1
            if self.prod_timer >= d["produce_rate"]:
                self.prod_timer = 0
                tx = self.px + random.randint(-25, 25)
                ty = self.py - 15
                game.sun_tokens.append(SunToken(tx, ty, d["produce_amt"]))

        elif pt == "heal":
            self.heal_timer += 1
            if self.heal_timer >= d["heal_rate"]:
                self.heal_timer = 0
                game.garden_hp = min(game.max_hp, game.garden_hp + d["heal_amt"])
                game.add_popup(self.px, self.py-10, f"+{d['heal_amt']} vie !", GREEN)
                for _ in range(10):
                    game.particles.append(Particle(self.px, self.py, (100,255,100), size=5, life=45))

        elif pt in ("arc", "line", "slow", "bomb", "multi"):
            self.fire_timer += 1
            if self.fire_timer >= d["fire_rate"]:
                targets = [e for e in game.enemies if e.row == self.row and e.alive]
                if pt == "multi":
                    targets = [e for e in game.enemies if e.alive and abs(e.row - self.row) <= 1]
                if targets:
                    self.fire_timer = 0
                    self.shoot_anim = 12
                    game.shoot(self, targets, pt)

        elif pt == "slow_aoe":
            self.fire_timer += 1
            if self.fire_timer >= d["fire_rate"]:
                self.fire_timer = 0
                rng = d.get("slow_range", 200)
                for e in game.enemies:
                    if e.alive and e.row == self.row and (self.px - e.x) < rng:
                        e.apply_slow(d["slow_factor"], d["slow_duration"])
                        for _ in range(8):
                            game.particles.append(Particle(e.x, e.y, ICE_BLUE, size=4, life=28))

        elif pt == "explode":
            self.fire_timer += 1
            if self.fire_timer >= d["fire_rate"]:
                targets = [e for e in game.enemies if e.alive and e.row == self.row]
                if targets:
                    self.fire_timer = 0
                    self.shoot_anim = 12
                    game.shoot(self, targets, pt)

        if self.shoot_anim > 0:
            self.shoot_anim -= 1

    def take_damage(self, dmg):
        if self.max_hp is None:
            return
        self.hp -= dmg
        if self.hp <= 0:
            self.alive = False

    def draw(self, surf):
        # Animation de placement : scale depuis 0
        scale = 1.0
        if self.place_anim > 0:
            scale = 1.0 - self.place_anim / 14.0

        wobble = self.shoot_anim // 3
        cx = self.col*CELL + GRID_X + CELL//2 - wobble
        cy = self.row*CELL + GRID_Y + CELL//2

        if scale < 0.95:
            # Dessin dans une surface scalee
            tmp = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
            draw_plant(tmp, self.kind, CELL//2, CELL//2)
            sw = int(CELL * scale)
            sh = int(CELL * scale)
            if sw > 4 and sh > 4:
                scaled = pygame.transform.scale(tmp, (sw, sh))
                surf.blit(scaled, (cx - sw//2, cy - sh//2))
        else:
            draw_plant(surf, self.kind, cx, cy)

        if self.max_hp is not None:
            pct = max(0, self.hp/self.max_hp)
            bw,bh = 52,7
            bx = self.col*CELL + GRID_X + (CELL-bw)//2
            by = self.row*CELL + GRID_Y + CELL - 13
            pygame.draw.rect(surf, HP_RED, (bx,by,bw,bh), border_radius=3)
            c = HP_GREEN if pct>0.5 else HP_YELLOW if pct>0.25 else HP_RED
            if int(bw*pct) > 0:
                pygame.draw.rect(surf, c, (bx,by,int(bw*pct),bh), border_radius=3)
            pygame.draw.rect(surf, WHITE, (bx,by,bw,bh), 1, border_radius=3)


class Enemy:
    def __init__(self, wtype, row):
        d = WASTE_DATA[wtype]
        self.wtype=wtype; self.row=row; self.name=d["name"]
        self.max_hp=d["hp"]; self.hp=d["hp"]
        self.base_speed=d["speed"]; self.speed=d["speed"]
        self.damage=d["damage"]
        self.color=d["color"]; self.color2=d["color2"]; self.shape=d["shape"]
        self.points=d["points"]; self.reward=d["reward"]
        self.alive=True
        self.x = float(WIN_W + CELL//2)
        self.y = float(row*CELL + GRID_Y + CELL//2)
        self.hit_flash=0; self.slow_timer=0
        self.float_phase = random.uniform(0, math.pi*2)
        # Animation d'entree
        self.entry_anim = 20

    def apply_slow(self, factor, duration):
        self.speed = self.base_speed * factor
        self.slow_timer = duration

    def stun(self, frames=120):
        self.speed = 0
        self.slow_timer = max(self.slow_timer, frames)

    def update(self, game):
        if self.entry_anim > 0:
            self.entry_anim -= 1
        if self.hit_flash > 0:
            self.hit_flash -= 1
        if self.slow_timer > 0:
            self.slow_timer -= 1
            if self.slow_timer == 0:
                self.speed = self.base_speed

        if self.shape == "gas":
            self.float_phase += 0.06
            self.y = self.row*CELL + GRID_Y + CELL//2 + math.sin(self.float_phase)*10

        blocked = False
        for (c, r), plant in game.plants.items():
            if r == self.row and plant.alive and PLANT_DATA[plant.kind]["proj_type"] == "wall":
                wall_x = c*CELL + GRID_X + CELL//2
                if self.x - 42 <= wall_x <= self.x + 2:
                    blocked = True
                    plant.take_damage(0.05)  # mur resiste plus longtemps
                    break

        if not blocked:
            self.x -= self.speed

        if self.x <= GRID_X - CELL//2:
            game.garden_hp -= self.damage
            game.add_popup(GRID_X + 30, self.y-38, f"-{self.damage} vie", RED)
            self.alive = False

    def take_damage(self, dmg, game=None):
        self.hp -= dmg
        self.hit_flash = 8
        if self.hp <= 0:
            self.alive = False
            if game:
                game.score   += self.points
                game.engrais += self.reward
                game.stats["pollueurs_elimines"] += 1
                game.add_popup(int(self.x), int(self.y)-28,
                               f"+{self.reward} soleils  +{self.points}pts", GOLD)
                for _ in range(18):
                    game.particles.append(Particle(self.x, self.y, self.color, size=6, life=42))
                for _ in range(8):
                    game.particles.append(Particle(self.x, self.y, WHITE, size=3, life=25))
            return True
        return False

    def draw(self, surf):
        cx, cy = int(self.x), int(self.y)

        # Flash de coup
        if self.hit_flash > 0 and self.hit_flash % 2 == 0:
            c, c2 = (255, 90, 90), (255, 160, 160)
        elif self.slow_timer > 0:
            c, c2 = ICE_BLUE, (180, 230, 255)
        else:
            c, c2 = self.color, self.color2

        # Echelle reduite pendant entree
        if self.entry_anim > 0:
            scale = 1.0 - self.entry_anim / 22.0
            tmp = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
            draw_enemy(tmp, self.shape, c, c2, CELL//2, CELL//2)
            sw = max(4, int(CELL * scale))
            scaled = pygame.transform.scale(tmp, (sw, sw))
            surf.blit(scaled, (cx - sw//2, cy - sw//2))
        else:
            draw_enemy(surf, self.shape, c, c2, cx, cy)

        # Barre de vie
        pct = max(0, self.hp/self.max_hp)
        bw,bh = 48,7; bx=cx-bw//2; by=cy-52
        pygame.draw.rect(surf, HP_RED, (bx,by,bw,bh), border_radius=3)
        col = HP_GREEN if pct>0.5 else HP_YELLOW if pct>0.25 else HP_RED
        if int(bw*pct) > 0:
            pygame.draw.rect(surf, col, (bx,by,int(bw*pct),bh), border_radius=3)
        pygame.draw.rect(surf, WHITE, (bx,by,bw,bh), 1, border_radius=3)

        # Nom ennemi (mini)
        # (pas de nom affiché, trop encombré pour les jeunes)


class Projectile:
    def __init__(self, plant, target, enemies_ref, ptype_override=None):
        d = PLANT_DATA[plant.kind]
        self.ptype  = ptype_override or d["proj_type"]
        self.damage = d["damage"]
        self.col_p  = d["col_main"]
        self.alive  = True
        self.row    = plant.row
        self.speed  = 6.0
        self.slow_factor   = d.get("slow_factor", 0)
        self.slow_duration = d.get("slow_duration", 0)
        self.explode_range = d.get("explode_range", 150)
        self.trail = []

        self.x = float(plant.col*CELL + GRID_X + CELL)
        self.y = float(plant.row*CELL + GRID_Y + CELL//2)

        if self.ptype == "arc":
            self._arc(target, 0.27); self.radius = 10
        elif self.ptype in ("line", "slow"):
            self.vx=self.speed; self.vy=0.0; self.gravity=0.0; self.radius=8
        elif self.ptype == "bomb":
            self._arc(target, 0.30); self.radius = 12
        elif self.ptype == "multi":
            self.vx=self.speed; self.vy=0.0; self.gravity=0.0; self.radius=9
        elif self.ptype == "explode":
            self._arc(target, 0.25); self.radius = 11
        else:
            self.vx=self.speed; self.vy=0.0; self.gravity=0.0; self.radius=8

    def _arc(self, target, g):
        dx = target.x - self.x; dy = target.y - self.y
        dist = max(1, math.hypot(dx, dy))
        t = dist / (self.speed*0.75)
        self.vx = dx/t; self.vy = (dy/t) - 0.5*g*t; self.gravity = g

    def update(self, enemies, game):
        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 10:
            self.trail.pop(0)
        self.x += self.vx
        self.vy += self.gravity
        self.y += self.vy

        if self.x > WIN_W+40 or self.x < -40 or self.y > WIN_H+40:
            self.alive = False; return

        if self.ptype in ("bomb", "explode"):
            for e in enemies:
                if e.alive and abs(self.x-e.x)<44 and abs(self.y-e.y)<44:
                    self._explode(enemies, game, e.row if self.ptype=="explode" else None)
                    return
            return

        for e in enemies:
            if not e.alive: continue
            if self.ptype == "multi":
                if abs(e.row - self.row) > 1: continue
            elif e.row != self.row:
                continue
            if abs(self.x-e.x) < 34 and abs(self.y-e.y) < 34:
                killed = e.take_damage(self.damage, game)
                if self.ptype == "slow" and not killed:
                    e.apply_slow(self.slow_factor, self.slow_duration)
                    for _ in range(8):
                        game.particles.append(Particle(e.x,e.y,ICE_BLUE,size=5,life=30))
                elif not killed:
                    for _ in range(6):
                        game.particles.append(Particle(e.x,e.y,self.col_p,size=4,life=22))
                self.alive = False; return

    def _explode(self, enemies, game, only_row=None):
        self.alive = False
        cx, cy = int(self.x), int(self.y)
        for _ in range(40):
            game.particles.append(Particle(cx,cy,(255,140,0),size=8,life=52))
        for _ in range(20):
            game.particles.append(Particle(cx,cy,(255,60,0),size=5,life=35))
        for _ in range(10):
            game.particles.append(Particle(cx,cy,WHITE,size=3,life=20))
        for e in enemies:
            if not e.alive: continue
            if only_row is not None and e.row != only_row: continue
            dist = math.hypot(e.x-cx, e.y-cy)
            if dist <= self.explode_range:
                e.take_damage(self.damage, game)
                for _ in range(12):
                    game.particles.append(Particle(e.x,e.y,(255,180,0),size=6,life=30))

    def draw(self, surf):
        cx, cy = int(self.x), int(self.y)
        for i,(tx,ty) in enumerate(self.trail):
            alpha = int(150*i/max(1,len(self.trail)))
            r = max(1, int(self.radius*0.5*i/max(1,len(self.trail))))
            s = pygame.Surface((r*2+1,r*2+1), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.col_p, alpha), (r,r), r)
            surf.blit(s, (tx-r, ty-r))

        if self.ptype == "arc":
            pygame.draw.circle(surf, self.col_p, (cx,cy), self.radius)
            pygame.draw.circle(surf, WHITE, (cx,cy), self.radius, 2)
        elif self.ptype in ("line","multi"):
            pygame.draw.circle(surf, GOLD, (cx,cy), self.radius)
            pygame.draw.circle(surf, WHITE, (cx,cy), self.radius, 1)
        elif self.ptype == "slow":
            pygame.draw.circle(surf, ICE_BLUE, (cx,cy), self.radius)
            pygame.draw.circle(surf, WHITE, (cx,cy), self.radius, 2)
        elif self.ptype in ("bomb","explode"):
            pygame.draw.circle(surf, (220,80,30), (cx,cy), self.radius)
            pygame.draw.circle(surf, (255,140,60),(cx,cy), self.radius-3)
            pygame.draw.circle(surf, WHITE, (cx,cy), self.radius, 2)
>>>>>>> f03deb816c8f264faefb816051294ab9ea7d7628
