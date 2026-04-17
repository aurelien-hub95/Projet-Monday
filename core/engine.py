"""
Moteur principal du jeu Plantes vs Déchets
Gère la boucle de jeu, la logique, les vagues, le score.
"""

import time
import random
import math
from core.constants import *
from entities import Defender, Pollueur, Projectile, SunToken, Explosion, SlowPuddle


class GameEngine:
    """Orchestre toutes les composantes du jeu."""

    def __init__(self, root):
        self.root = root
        self.state = "menu"

        self.level_index = 0
        self.wave_index = 0
        self.sun = INITIAL_SUN
        self.score = 0
        self.lives = 5
        self.garden_max_hp = GARDEN_HP_MAX
        self.garden_hp = GARDEN_HP_MAX
        self.high_score = 0
        self.high_level = 0

        self.defenders: list[Defender] = []
        self.pollueurs: list[Pollueur] = []
        self.projectiles: list[Projectile] = []
        self.sun_tokens: list[SunToken] = []
        self.explosions: list[Explosion] = []

        self.grid = [[None] * GRID_COLS for _ in range(GRID_ROWS)]

        self.selected_defender = None
        self.hover_cell = None

        self.last_tick = 0
        self.last_wave_time = 0
        self.last_sun_spawn = 0
        self.spawn_queue = []
        self.spawn_index = 0
        self.next_spawn_time = 0
        self.wave_active = False
        self._loop_id = None

        self.canvas = None
        self._ui_ids = []
        self._messages = []
        self._last_eco_msg = {}

        self.stats = {
            "pollueurs_elimines": 0,
            "defenders_perdus": 0,
            "soleils_collectes": 0,
            "vagues_survivees": 0,
        }
        self._killed_ids: set = set()

    def show_menu(self):
        self.state = "menu"
        self._stop_loop()
        self._clear_screen()
        from ui.screens import MenuScreen
        MenuScreen(self.root, self)

    def show_shop(self):
        self.state = "shop"
        self._stop_loop()
        self._clear_screen()
        from ui.screens import ShopScreen
        ShopScreen(self.root, self)

    def start_game(self, level_index=0):
        self.level_index = level_index
        self.wave_index = 0
        self.sun = INITIAL_SUN + LEVELS[level_index]["sun_bonus"]
        self.score = 0
        self.lives = 5
        self.garden_max_hp = GARDEN_HP_MAX
        self.garden_hp = self.garden_max_hp
        self.defenders.clear()
        self.pollueurs.clear()
        self.projectiles.clear()
        self.sun_tokens.clear()
        self.explosions.clear()
        self.grid = [[None] * GRID_COLS for _ in range(GRID_ROWS)]
        self.spawn_queue = []
        self.spawn_index = 0
        self.wave_active = False
        self._last_eco_msg = {}
        self.stats = {k: 0 for k in self.stats}
        self._killed_ids = set()

        self._clear_screen()
        self._build_game_ui()
        self.state = "playing"

        self.last_tick = time.time() * 1000
        self.last_sun_spawn = self.last_tick
        self.last_wave_time = self.last_tick + 5000

        self._start_loop()

    def _start_loop(self):
        self._stop_loop()
        self._loop_id = self.root.after(TICK_MS, self._game_loop)

    def _stop_loop(self):
        if self._loop_id:
            self.root.after_cancel(self._loop_id)
            self._loop_id = None

    def _game_loop(self):
        if self.state != "playing":
            return

        now = time.time() * 1000
        dt = now - self.last_tick
        self.last_tick = now

        self._update_sun_spawn(now)
        self._update_wave_logic(now)
        self._update_defenders(dt)
        self._update_pollueurs(dt)
        self._update_projectiles(dt)
        self._update_sun_tokens(dt)
        self._update_explosions()
        self._update_slow_puddles(dt)
        self._cleanup()
        self._check_win_lose()
        self._draw_all()
        self._update_messages(now)
        self._update_hud()

        self._loop_id = self.root.after(TICK_MS, self._game_loop)

    def _update_wave_logic(self, now):
        level = LEVELS[self.level_index]
        waves = level["waves"]

        if self.spawn_queue:
            if now >= self.next_spawn_time:
                ptype = self.spawn_queue.pop(0)
                row = random.randint(0, GRID_ROWS - 1)
                p = Pollueur(ptype, row, self)
                self.pollueurs.append(p)
                self.next_spawn_time = now + random.randint(1500, 3500)
                self._show_eco_spawn_message(ptype, now)
            return

        if self.wave_active and not self.pollueurs:
            self.wave_active = False
            self.wave_index += 1
            self.stats["vagues_survivees"] += 1
            self.last_wave_time = now + 8000
            if self.wave_index >= len(waves):
                self._on_level_complete()
                return
            else:
                self._show_message(random.choice(WAVE_MESSAGES), C_WAVE_TEXT, duration=3000)

        if not self.wave_active and self.wave_index < len(waves):
            if now >= self.last_wave_time:
                wave = waves[self.wave_index][:]
                random.shuffle(wave)
                self.spawn_queue = wave
                self.next_spawn_time = now
                self.wave_active = True
                msg = f"🌊 Vague {self.wave_index + 1}/{len(waves)} !"
                self._show_message(msg, C_WAVE_TEXT, duration=2500)

    def _show_eco_spawn_message(self, ptype, now):
        last = self._last_eco_msg.get(ptype, 0)
        if now - last < 15000:
            return
        self._last_eco_msg[ptype] = now
        msg = POLLUEURS[ptype].get("eco_message", "")
        if msg:
            self._show_eco_message(msg)

    def _on_level_complete(self):
        self.high_score = max(self.high_score, self.score)
        # high_level = nombre de niveaux complétés (finir niveau 0 → high_level=1, finir niveau 1 → high_level=2)
        self.high_level = max(self.high_level, self.level_index + 1)
        if self.level_index + 1 < len(LEVELS):
            self.state = "shop"
            self._stop_loop()
            self._clear_screen()
            from ui.screens import ShopScreen
            ShopScreen(self.root, self)
        else:
            self._show_victory()

    def _update_sun_spawn(self, now):
        if now - self.last_sun_spawn >= SUN_SPAWN_INTERVAL:
            x = random.randint(GRID_X, GRID_X + GRID_COLS * CELL_W)
            y = random.randint(GRID_Y, GRID_Y + GRID_ROWS * CELL_H)
            token = SunToken(x, y, SUN_VALUE, self.canvas)
            self.sun_tokens.append(token)
            self.last_sun_spawn = now

        for d in self.defenders:
            if not d.alive:
                continue
            if d.action == "sun" and d.can_act():
                token = SunToken(d.px, d.py - 20, d.action_val, self.canvas)
                self.sun_tokens.append(token)
                d.mark_acted()

    def _update_defenders(self, dt):
        for d in self.defenders:
            if not d.alive:
                continue
            if d.action in ("shoot", "shoot_multi"):
                self._defender_shoot(d)
            elif d.action == "explode":
                self._defender_explode_auto(d)
            elif d.action == "slow":
                self._defender_slow_auto(d)

    def _defender_explode_auto(self, d):
        if not d.can_act():
            return
        # Déclenche si un ennemi s'approche à portée (rangée actuelle ou adjacente)
        nearby = [
            p for p in self.pollueurs
            if p.alive and abs(p.row - d.row) <= 1 and math.hypot(p.px - d.px, p.py - d.py) <= d.range * 1.5
        ]
        if not nearby:
            return
        # Explose et endommage tous les ennemis dans le rayon (toutes rangées)
        for p in self.pollueurs:
            if not p.alive:
                continue
            if math.hypot(p.px - d.px, p.py - d.py) <= d.range:
                p.take_damage(d.action_val)
                if not p.alive:
                    self._on_pollueur_killed(p)
        self.explosions.append(Explosion(d.px, d.py, d.range, self.canvas))
        d.mark_acted()  # Reste en vie — peut exploser à nouveau après cooldown

    def _defender_slow_auto(self, d):
        if not d.can_act():
            return
        slowed = False
        for p in self.pollueurs:
            if p.alive and p.row == d.row and 0 < d.px - p.px <= d.range:
                p.apply_slow(3000)
                slowed = True
        if slowed:
            self.projectiles.append(Projectile(d.px + 30, d.py, 1, 0, "💧", "#0099cc", d.row))
            d.mark_acted()
            # Dépose une flaque persistante sur la rangée qui ralentit en continu
            self._spawn_slow_puddle(d.px, d.py, d.row)

    def _spawn_slow_puddle(self, x, y, row):
        """Crée une flaque de ralentissement qui persiste 6 secondes sur la rangée."""
        puddle = SlowPuddle(x, y, row, self.canvas)
        if not hasattr(self, 'slow_puddles'):
            self.slow_puddles = []
        self.slow_puddles.append(puddle)

    def _defender_shoot(self, d):
        if not d.can_act():
            return

        if d.action == "shoot_multi":
            # Ruche : tire sur toutes les rangées où il y a des ennemis (rangée propre + ±1 et ±2)
            fired = False
            rows_to_check = list(range(max(0, d.row - 2), min(GRID_ROWS, d.row + 3)))
            for nr in rows_to_check:
                targets = [p for p in self.pollueurs if p.alive and p.row == nr and p.px > d.px]
                if not targets:
                    continue
                dmg = d.action_val if nr == d.row else d.action_val // 2
                proj = Projectile(
                    x=d.px + 30,
                    y=GRID_Y + nr * CELL_H + CELL_H // 2,
                    direction=1,
                    damage=dmg,
                    emoji=d.projectile_emoji,
                    color=d.color,
                    target_row=nr
                )
                self.projectiles.append(proj)
                fired = True
            if fired:
                d.mark_acted()
            return

        # Tir simple (chêne, cactus)
        targets_in_row = [p for p in self.pollueurs if p.alive and p.row == d.row and p.px > d.px]
        if not targets_in_row:
            return
        d.mark_acted()
        proj = Projectile(
            x=d.px + 30,
            y=d.py,
            direction=1,
            damage=d.action_val,
            emoji=d.projectile_emoji,
            color=d.color,
            target_row=d.row
        )
        self.projectiles.append(proj)

    def _update_pollueurs(self, dt):
        for p in self.pollueurs:
            if not p.alive:
                continue
            p.update(dt, self.defenders)

    def _update_projectiles(self, dt):
        for proj in self.projectiles:
            if not proj.alive:
                continue
            proj.update(dt)
            hit = proj.check_hit(self.pollueurs)
            if hit:
                hit.take_damage(proj.damage)
                proj.alive = False
                if not hit.alive:
                    self._on_pollueur_killed(hit)

    def _update_sun_tokens(self, dt):
        for t in self.sun_tokens:
            if t.alive:
                t.update(dt)

    def _update_slow_puddles(self, dt):
        if not hasattr(self, 'slow_puddles'):
            self.slow_puddles = []
        for puddle in self.slow_puddles:
            if puddle.alive:
                puddle.update(dt)
                # Ralentit tout ennemi qui traverse la flaque
                for p in self.pollueurs:
                    if p.alive and p.row == puddle.row and abs(p.px - puddle.x) < puddle.radius:
                        p.apply_slow(1500)
        # Nettoyage
        for puddle in list(self.slow_puddles):
            if not puddle.alive:
                puddle.erase(self.canvas)
                self.slow_puddles.remove(puddle)

    def _update_explosions(self):
        for ex in self.explosions:
            if ex.alive:
                ex.update()

    def _cleanup(self):
        for p in list(self.pollueurs):
            if not p.alive or p.reached_end:
                if p.reached_end:
                    damage = max(25, p.damage * 4)
                    self.garden_hp = max(0, self.garden_hp - damage)
                    step = self.garden_max_hp / 5
                    self.lives = max(0, math.ceil(self.garden_hp / step))
                    self._show_message(
                        f"🏡 Jardin touché ! -{damage}  |  {int(self.garden_hp)}/{self.garden_max_hp}",
                        "#ff7744",
                        duration=1800
                    )
                p.erase(self.canvas)
                self.pollueurs.remove(p)

        for d in list(self.defenders):
            if not d.alive:
                self.grid[d.row][d.col] = None
                d.erase(self.canvas)
                self.defenders.remove(d)
                self.stats["defenders_perdus"] += 1

        for proj in list(self.projectiles):
            if not proj.alive:
                proj.erase(self.canvas)
                self.projectiles.remove(proj)

        for t in list(self.sun_tokens):
            if not t.alive:
                t.erase(self.canvas)
                self.sun_tokens.remove(t)

        for ex in list(self.explosions):
            if not ex.alive:
                ex.erase(self.canvas)
                self.explosions.remove(ex)

    def _on_pollueur_killed(self, p):
        pid = id(p)
        if pid in self._killed_ids:
            return
        self._killed_ids.add(pid)
        self.score += p.reward
        self.stats["pollueurs_elimines"] += 1

    def _check_win_lose(self):
        if self.garden_hp <= 0 or self.lives <= 0:
            self._show_defeat()

    def place_defender(self, row, col):
        if not self.selected_defender:
            return
        dtype = self.selected_defender
        cost = DEFENDERS[dtype]["cost"]

        if self.grid[row][col] is not None:
            self._show_message("❌ Cellule occupée !", "#ff4444", duration=1200)
            return
        if self.sun < cost:
            self._show_message(f"❌ Pas assez d'énergie ! (coût : {cost} ☀️)", "#ff8800", duration=1500)
            return

        self.sun -= cost
        d = Defender(dtype, row, col, self.canvas)
        self.grid[row][col] = d
        self.defenders.append(d)
        self.selected_defender = None
        self._update_hud()

    def collect_sun(self, mx, my):
        for t in list(self.sun_tokens):
            if t.alive and t.is_clicked(mx, my):
                self.sun += t.value
                self.stats["soleils_collectes"] += t.value
                t.alive = False
                self._show_message(f"+{t.value} ☀️", C_SUN, duration=800)
                self._update_hud()
                return True
        return False

    def remove_defender(self, row, col):
        d = self.grid[row][col]
        if d:
            refund = DEFENDERS[d.dtype]["cost"] // 2
            self.sun += refund
            d.alive = False
            self.grid[row][col] = None
            self._show_message(f"🔄 Remboursement : {refund} ☀️", C_SUN, duration=1200)

    def activate_champion(self, row, col):
        d = self.grid[row][col]
        if not d or d.dtype != "champignon" or not d.can_act():
            return
        cx, cy = d.px, d.py
        for p in self.pollueurs:
            if not p.alive:
                continue
            if math.hypot(p.px - cx, p.py - cy) <= d.range:
                p.take_damage(d.action_val)
                if not p.alive:
                    self._on_pollueur_killed(p)
        self.explosions.append(Explosion(cx, cy, d.range, self.canvas))
        d.mark_acted()

    def activate_algue_slow(self, row, col):
        d = self.grid[row][col]
        if not d or d.dtype != "algue" or not d.can_act():
            return
        for p in self.pollueurs:
            if p.alive and p.row == d.row and abs(p.px - d.px) <= d.range:
                p.apply_slow(3000)
        self.projectiles.append(Projectile(d.px + 30, d.py, 1, 0, "💧", "#0099cc", d.row))
        d.mark_acted()

    def _draw_all(self):
        if not self.canvas:
            return
        # Flaques dessinées en premier (sous les entités)
        if hasattr(self, 'slow_puddles'):
            for puddle in self.slow_puddles:
                if puddle.alive:
                    puddle.draw(self.canvas)
        for d in self.defenders:
            if d.alive:
                d.draw(self.canvas)
        for p in self.pollueurs:
            if p.alive:
                p.draw(self.canvas)
        for proj in self.projectiles:
            if proj.alive:
                proj.draw(self.canvas)
        for t in self.sun_tokens:
            if t.alive:
                t.draw(self.canvas)
        for ex in self.explosions:
            if ex.alive:
                ex.draw(self.canvas)

    def _build_game_ui(self):
        from ui.screens import GameScreen
        self.game_screen = GameScreen(self.root, self)
        self.canvas = self.game_screen.canvas

    def _clear_screen(self):
        for w in self.root.winfo_children():
            if hasattr(w, "_active"):
                w._active = False
            for child in w.winfo_children():
                if hasattr(child, "_active"):
                    child._active = False
        for w in self.root.winfo_children():
            w.destroy()
        self.canvas = None

    def _update_hud(self):
        if hasattr(self, "game_screen") and self.game_screen:
            self.game_screen.update_hud()

    def _show_message(self, text, color, duration=2000):
        if not self.canvas:
            return
        now = time.time() * 1000
        y_offset = 160 + len([m for m in self._messages if m[4] != "eco"]) * 28
        cid = self.canvas.create_text(
            WINDOW_W // 2, y_offset,
            text=text,
            font=("Arial", 13, "bold"),
            fill=color
        )
        self._messages.append((text, color, now + duration, cid, "normal"))

    def _show_eco_message(self, text):
        if not self.canvas:
            return
        now = time.time() * 1000
        self._messages = [m for m in self._messages if m[4] != "eco"]

        y = GRID_Y + GRID_ROWS * CELL_H + 30

        bg = self.canvas.create_rectangle(
            10, y - 20, WINDOW_W - 10, y + 22,
            fill="#1a1a00", outline=C_ECO_MSG, width=2
        )
        cid = self.canvas.create_text(
            WINDOW_W // 2, y,
            text=f"🌍  {text}",
            font=("Arial", 11, "bold"),
            fill=C_ECO_MSG,
            width=WINDOW_W - 40
        )
        self._messages.append((text, C_ECO_MSG, now + 5000, cid, "eco"))
        self._messages.append(("bg", "", now + 5000, bg, "eco"))

    def _update_messages(self, now):
        if not self.canvas:
            return
        remaining = []
        for item in self._messages:
            text, color, end, cid, mtype = item
            if now > end:
                try:
                    self.canvas.delete(cid)
                except Exception:
                    pass
            else:
                remaining.append(item)
        self._messages = remaining

    def _show_victory(self):
        self.state = "victory"
        self._stop_loop()
        self.high_score = max(self.high_score, self.score)
        self._clear_screen()
        from ui.screens import VictoryScreen
        VictoryScreen(self.root, self)

    def _show_defeat(self):
        self.state = "defeat"
        self._stop_loop()
        self.high_score = max(self.high_score, self.score)
        self._clear_screen()
        from ui.screens import DefeatScreen
        DefeatScreen(self.root, self)

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
            self._stop_loop()
        elif self.state == "paused":
            self.state = "playing"
            self.last_tick = time.time() * 1000
            self._start_loop()