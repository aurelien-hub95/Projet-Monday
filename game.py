"""
game.py - Logique principale v2 : niveaux, vagues, vies, soleils, shop.
"""
import random
import pygame
from constants import (
    COLS, ROWS, CELL, GRID_X, GRID_Y, WIN_W, FPS,
    PLANT_DATA, SHOP_TABS, INITIAL_SUN, GARDEN_HP, PREP_DURATION,
    LEVELS, WAVE_MESSAGES, WAVE_CLEAR_MESSAGES, SUN_SPAWN_SECS, SUN_VALUE,
)
from entities import Plant, Enemy, Projectile, Particle, Popup, SunToken


class Game:
    def __init__(self):
        self.level_index = 0
        self.high_score  = 0
        self.stats = {
            "pollueurs_elimines": 0,
            "defenders_perdus":   0,
            "soleils_collectes":  0,
            "vagues_survivees":   0,
        }
        self.reset(keep_level=False)

    def reset(self, keep_level=True):
        lvl = LEVELS[self.level_index]
        self.engrais        = INITIAL_SUN + lvl["sun_bonus"]
        self.garden_hp      = GARDEN_HP
        self.max_hp         = GARDEN_HP
        self.score          = 0
        self.frame          = 0

        self.plants         = {}
        self.enemies        = []
        self.projectiles    = []
        self.particles      = []
        self.popups         = []
        self.sun_tokens     = []

        self.wave_index     = 0
        self.spawn_queue    = []
        self.next_spawn_frame = 0
        self.wave_active    = False
        self.wave_pause_until = PREP_DURATION * FPS

        self.selected_plant = None
        self.active_tab     = "attaque"
        self.state          = "prep"

        self.sun_spawn_timer = 0
        self._msg_queue = []

        # Spawn initial de 2 soleils pour montrer au joueur
        self._initial_sun_spawned = False

        if not keep_level:
            self.level_index = 0
        for k in self.stats:
            self.stats[k] = 0

    def add_popup(self, x, y, text, color):
        self.popups.append(Popup(x, y, text, color))

    def cell_at_mouse(self, mx, my):
        col = (mx - GRID_X) // CELL
        row = (my - GRID_Y) // CELL
        if 0 <= col < COLS and 0 <= row < ROWS:
            return col, row
        return None

    def shoot(self, plant, targets, ptype):
        if ptype == "multi":
            target = min(targets, key=lambda e: e.x)
            self.projectiles.append(Projectile(plant, target, self.enemies, "multi"))
        else:
            target = min(targets, key=lambda e: e.x)
            self.projectiles.append(Projectile(plant, target, self.enemies))

    def update(self):
        self.frame += 1

        if self.state == "prep":
            # Spawn 2 soleils de demo apres 1s
            if not self._initial_sun_spawned and self.frame > FPS:
                self._initial_sun_spawned = True
                for _ in range(2):
                    tx = random.randint(GRID_X + 60, GRID_X + COLS*CELL - 60)
                    ty = random.randint(GRID_Y + 60, GRID_Y + ROWS*CELL - 60)
                    self.sun_tokens.append(SunToken(tx, ty, SUN_VALUE))
            # Mise a jour tokens/particules meme pendant prep
            self.particles   = [p for p in self.particles   if p.update()]
            self.popups      = [p for p in self.popups      if p.update()]
            self.sun_tokens  = [t for t in self.sun_tokens  if t.update()]
            if self.frame >= PREP_DURATION * FPS:
                self.state = "playing"
                self.wave_pause_until = self.frame
            return

        if self.state not in ("playing", "paused"):
            return
        if self.state == "paused":
            return

        # Spawn soleils automatiques
        self.sun_spawn_timer += 1
        if self.sun_spawn_timer >= int(SUN_SPAWN_SECS * FPS):
            self.sun_spawn_timer = 0
            tx = random.randint(GRID_X + 30, GRID_X + COLS*CELL - 30)
            ty = random.randint(GRID_Y + 30, GRID_Y + ROWS*CELL - 30)
            self.sun_tokens.append(SunToken(tx, ty, SUN_VALUE))

        self._update_wave_logic()

        for plant in list(self.plants.values()):
            plant.update(self)
        self.plants = {k: v for k, v in self.plants.items() if v.alive}

        for e in self.enemies:
            if e.alive:
                e.update(self)
        self.enemies = [e for e in self.enemies if e.alive]

        for proj in list(self.projectiles):
            proj.update(self.enemies, self)
            if not proj.alive:
                self.projectiles.remove(proj)

        self.particles   = [p for p in self.particles   if p.update()]
        self.popups      = [p for p in self.popups      if p.update()]
        self.sun_tokens  = [t for t in self.sun_tokens  if t.update()]
        self._msg_queue  = [(t, c, f-1) for t, c, f in self._msg_queue if f > 1]

        if self.garden_hp <= 0:
            self.garden_hp = 0
            self.high_score = max(self.high_score, self.score)
            self.state = "lose"

    def _update_wave_logic(self):
        lvl   = LEVELS[self.level_index]
        waves = lvl["waves"]
        smin, smax = lvl["spawn_interval"]

        if self.spawn_queue:
            if self.frame >= self.next_spawn_frame:
                wtype, row = self.spawn_queue.pop(0)
                if row is None:
                    row = random.randint(0, ROWS-1)
                self.enemies.append(Enemy(wtype, row))
                delay = random.uniform(smin, smax) * FPS
                self.next_spawn_frame = self.frame + int(delay)
            return

        if self.wave_active and not self.enemies:
            self.wave_active = False
            self.wave_index += 1
            self.stats["vagues_survivees"] += 1
            pause = lvl["wave_pause"] * FPS
            self.wave_pause_until = self.frame + int(pause)

            if self.wave_index >= len(waves):
                self._on_level_complete()
                return
            else:
                msg = random.choice(WAVE_CLEAR_MESSAGES)
                self._push_msg(msg, (100, 240, 100), 200)
                # Bonus soleil entre vagues !
                bonus_tokens = 2
                for _ in range(bonus_tokens):
                    tx = random.randint(GRID_X + 60, GRID_X + COLS*CELL - 60)
                    ty = random.randint(GRID_Y + 60, GRID_Y + ROWS*CELL - 60)
                    self.sun_tokens.append(SunToken(tx, ty, SUN_VALUE))

        if not self.wave_active and self.wave_index < len(waves):
            if self.frame >= self.wave_pause_until:
                wave = list(waves[self.wave_index])
                random.shuffle(wave)
                self.spawn_queue = wave
                self.next_spawn_frame = self.frame
                self.wave_active = True
                total = len(waves)
                msg = f"Vague {self.wave_index+1}/{total} !"
                self._push_msg(msg, (255, 120, 40), 180)

    def _on_level_complete(self):
        self.high_score = max(self.high_score, self.score)
        if self.level_index + 1 < len(LEVELS):
            self.state = "shop"
        else:
            self.state = "win"

    def _push_msg(self, text, color, duration):
        self._msg_queue.append((text, color, duration))

    def collect_sun(self, mx, my):
        for t in list(self.sun_tokens):
            if t.alive and t.is_clicked(mx, my):
                self.engrais += t.value
                self.stats["soleils_collectes"] += t.value
                t.alive = False
                self.add_popup(mx, my-20, f"+{t.value}", (255, 220, 0))
                return True
        return False

    def place_plant(self, col, row):
        if not self.selected_plant:
            return
        if (col, row) in self.plants:
            return
        kind = self.selected_plant
        cost = PLANT_DATA[kind]["cost"]
        if self.engrais < cost:
            self.add_popup(col*CELL+GRID_X+CELL//2, row*CELL+GRID_Y,
                           "Pas assez de soleils !", RED)
            return
        self.engrais -= cost
        self.plants[(col, row)] = Plant(kind, col, row)
        for e in self.enemies:
            if e.row == row:
                e.stun(120)
        self.add_popup(col*CELL+GRID_X+CELL//2, row*CELL+GRID_Y,
                       f"-{cost}", (255, 180, 0))
        self.selected_plant = None

    def remove_plant(self, col, row):
        plant = self.plants.get((col, row))
        if plant:
            refund = PLANT_DATA[plant.kind]["cost"] // 2
            self.engrais += refund
            del self.plants[(col, row)]
            self.add_popup(col*CELL+GRID_X+CELL//2, row*CELL+GRID_Y,
                           f"+{refund} rembourse", (255, 220, 0))
            self.stats["defenders_perdus"] += 1

    def handle_event(self, event, renderer):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                if self.state in ("win", "lose", "shop"):
                    self.reset(keep_level=(self.state == "lose"))
                else:
                    self.reset(keep_level=True)
            if event.key == pygame.K_q:
                return False
            if event.key == pygame.K_ESCAPE:
                self.selected_plant = None
            if event.key == pygame.K_p:
                if self.state == "playing":
                    self.state = "paused"
                elif self.state == "paused":
                    self.state = "playing"

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos

            if event.button == 1:
                if self.state in ("playing", "prep") and self.collect_sun(mx, my):
                    return True

                if mx < GRID_X and self.state == "playing":
                    tab = renderer.tab_at(mx, my)
                    if tab:
                        self.active_tab = tab
                        self.selected_plant = None
                        return True
                    kind = renderer.shop_kind_at(mx, my, self.active_tab)
                    if kind:
                        if self.selected_plant == kind:
                            self.selected_plant = None
                        elif self.engrais >= PLANT_DATA[kind]["cost"]:
                            self.selected_plant = kind
                    return True

                cell = self.cell_at_mouse(mx, my)
                if cell and self.state == "playing":
                    col, row = cell
                    if self.selected_plant:
                        self.place_plant(col, row)
                    return True

                action = renderer.overlay_button_at(mx, my, self.state)
                if action == "replay":
                    self.reset(keep_level=(self.state == "lose"))
                elif action == "menu":
                    self.reset(keep_level=False)
                elif action == "next":
                    self.level_index += 1
                    self.reset(keep_level=True)

            if event.button == 3:
                self.selected_plant = None
                cell = self.cell_at_mouse(mx, my)
                if cell and self.state == "playing":
                    self.remove_plant(*cell)

        return True
