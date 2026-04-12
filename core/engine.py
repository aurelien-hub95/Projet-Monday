"""
Moteur principal : boucle de jeu, coordination des systèmes,
gestion des états (menu / playing / paused / shop / victory / defeat).
"""

import time
import random
import math

from core.constants import *
from core.grid import Grid
from data.defenders import DEFENDERS
from data.pollueurs import POLLUEURS
from data.levels import LEVELS
from entities.defender import Defender
from entities.pollueur import Pollueur
from entities.projectile import Projectile
from entities.effects import SunToken, Explosion


class GameEngine:
    """Orchestre toutes les composantes du jeu."""

    def __init__(self, root):
        self.root = root
        self.state = "menu"   # menu | playing | paused | victory | defeat | shop

        # ── Persistant entre parties ───────────────────────────
        self.high_score = 0

        # ── Variables de partie ────────────────────────────────
        self.level_index = 0
        self.wave_index  = 0
        self.sun         = INITIAL_SUN
        self.score       = 0
        self.lives       = 5

        # ── Entités ────────────────────────────────────────────
        self.grid        = Grid()
        self.defenders:   list[Defender]   = []
        self.pollueurs:   list[Pollueur]   = []
        self.projectiles: list[Projectile] = []
        self.sun_tokens:  list[SunToken]   = []
        self.explosions:  list[Explosion]  = []

        # ── Sélection joueur ───────────────────────────────────
        self.selected_defender = None
        self.hover_cell        = None

        # ── Timing ─────────────────────────────────────────────
        self.last_tick      = 0
        self.last_wave_time = 0
        self.last_sun_spawn = 0
        self.spawn_queue    = []
        self.next_spawn_time = 0
        self.wave_active    = False
        self._loop_id       = None

        # ── Canvas / écran courant ─────────────────────────────
        self.canvas      = None
        self.game_screen = None
        self._messages   = []   # [(text, color, end_ms, canvas_id)]

        # ── Statistiques session ───────────────────────────────
        self.stats = {
            "pollueurs_elimines": 0,
            "defenders_perdus":   0,
            "soleils_collectes":  0,
            "vagues_survivees":   0,
        }
        self._killed_ids: set = set()

    # ══════════════════════════════════════════════════════════
    #  NAVIGATION
    # ══════════════════════════════════════════════════════════

    def show_menu(self):
        self.state = "menu"
        self._stop_loop()
        self._clear_screen()
        from ui.screens.menu import MenuScreen
        MenuScreen(self.root, self)

    def show_shop(self):
        self.state = "shop"
        self._stop_loop()
        self._clear_screen()
        from ui.screens.shop import ShopScreen
        ShopScreen(self.root, self)

    def start_game(self, level_index=0):
        self.level_index = level_index
        self.wave_index  = 0
        self.sun         = INITIAL_SUN + LEVELS[level_index]["sun_bonus"]
        self.score       = 0
        self.lives       = 5

        # Nettoie les entités précédentes
        for d in self.defenders:
            if self.canvas:
                d.erase(self.canvas)
        self.defenders.clear()
        self.pollueurs.clear()
        self.projectiles.clear()
        self.sun_tokens.clear()
        self.explosions.clear()
        self.grid.reset()

        self.spawn_queue  = []
        self.wave_active  = False
        self._killed_ids  = set()
        self.stats        = {k: 0 for k in self.stats}

        self._clear_screen()
        self._build_game_ui()
        self.state = "playing"

        now = time.time() * 1000
        self.last_tick      = now
        self.last_sun_spawn = now
        self.last_wave_time = now + 5000   # 5 s de grâce

        self._start_loop()

    # ══════════════════════════════════════════════════════════
    #  BOUCLE DE JEU
    # ══════════════════════════════════════════════════════════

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
        dt  = now - self.last_tick
        self.last_tick = now

        self._update_sun_spawn(now)
        self._update_wave_logic(now)
        self._update_defenders(dt)
        self._update_pollueurs(dt)
        self._update_projectiles(dt)
        self._update_sun_tokens(dt)
        self._update_explosions()
        self._cleanup()
        self._check_win_lose()
        self._draw_all()
        self._update_messages(now)
        self._update_hud()

        self._loop_id = self.root.after(TICK_MS, self._game_loop)

    # ══════════════════════════════════════════════════════════
    #  LOGIQUE DE VAGUE
    # ══════════════════════════════════════════════════════════

    def _update_wave_logic(self, now):
        waves = LEVELS[self.level_index]["waves"]

        # Spawn en cours
        if self.spawn_queue:
            if now >= self.next_spawn_time:
                ptype = self.spawn_queue.pop(0)
                row   = random.randint(0, GRID_ROWS - 1)
                self.pollueurs.append(Pollueur(ptype, row, self))
                self.next_spawn_time = now + random.randint(1500, 3500)
            return

        # Vague terminée ?
        if self.wave_active and not self.pollueurs:
            self.wave_active = False
            self.wave_index += 1
            self.stats["vagues_survivees"] += 1
            self.last_wave_time = now + 8000
            if self.wave_index >= len(waves):
                self._on_level_complete()
                return
            self._show_message(random.choice(WAVE_MESSAGES), C_WAVE_TEXT, 3000)

        # Déclenche la prochaine vague
        if not self.wave_active and self.wave_index < len(waves):
            if now >= self.last_wave_time:
                wave = waves[self.wave_index][:]
                random.shuffle(wave)
                self.spawn_queue     = wave
                self.next_spawn_time = now
                self.wave_active     = True
                self._show_message(
                    f"🌊 Vague {self.wave_index + 1}/{len(waves)} !",
                    C_WAVE_TEXT, 2500
                )

    def _on_level_complete(self):
        self.high_score = max(self.high_score, self.score)
        if self.level_index + 1 < len(LEVELS):
            self._stop_loop()
            self._clear_screen()
            from ui.screens.shop import ShopScreen
            self.state = "shop"
            ShopScreen(self.root, self)
        else:
            self._show_victory()

    # ══════════════════════════════════════════════════════════
    #  MISE À JOUR DES ENTITÉS
    # ══════════════════════════════════════════════════════════

    def _update_sun_spawn(self, now):
        if now - self.last_sun_spawn >= SUN_SPAWN_INTERVAL:
            x = random.randint(GRID_X, GRID_X + GRID_COLS * CELL_W)
            y = random.randint(GRID_Y, GRID_Y + GRID_ROWS * CELL_H)
            self.sun_tokens.append(SunToken(x, y, SUN_VALUE, self.canvas))
            self.last_sun_spawn = now

        for d in self.defenders:
            if d.alive and d.action == "sun" and d.can_act():
                self.sun_tokens.append(SunToken(d.px, d.py - 20, d.action_val, self.canvas))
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

    def _defender_shoot(self, d):
        if not d.can_act():
            return
        targets = [p for p in self.pollueurs if p.alive and p.row == d.row and p.px > d.px]
        if not targets:
            return
        d.mark_acted()
        self.projectiles.append(Projectile(
            x=d.px + 30, y=d.py, direction=1,
            damage=d.action_val, emoji=d.projectile_emoji,
            color=d.color, target_row=d.row
        ))
        if d.action == "shoot_multi":
            for dr in [-1, 1]:
                nr = d.row + dr
                if 0 <= nr < GRID_ROWS:
                    side_targets = [p for p in self.pollueurs if p.alive and p.row == nr and p.px > d.px]
                    if side_targets:
                        self.projectiles.append(Projectile(
                            x=d.px + 30,
                            y=GRID_Y + nr * CELL_H + CELL_H // 2,
                            direction=1,
                            damage=d.action_val // 2,
                            emoji=d.projectile_emoji,
                            color=d.color,
                            target_row=nr
                        ))

    def _defender_explode_auto(self, d):
        if not d.can_act():
            return
        nearby = [p for p in self.pollueurs
                  if p.alive and p.row == d.row and 0 < d.px - p.px < d.range * 1.5]
        if not nearby:
            return
        for p in self.pollueurs:
            if not p.alive:
                continue
            if math.hypot(p.px - d.px, p.py - d.py) <= d.range:
                p.take_damage(d.action_val)
                if not p.alive:
                    self._on_pollueur_killed(p)
        self.explosions.append(Explosion(d.px, d.py, d.range, self.canvas))
        d.alive = False
        d.mark_acted()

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

    def _update_pollueurs(self, dt):
        for p in self.pollueurs:
            if p.alive:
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

    def _update_explosions(self):
        for ex in self.explosions:
            if ex.alive:
                ex.update()

    def _cleanup(self):
        for p in list(self.pollueurs):
            if not p.alive or p.reached_end:
                if p.reached_end:
                    self.lives -= 1
                    self._show_message(
                        f"💔 Vie perdue ! ({self.lives} restantes)", "#ff2244", 1500
                    )
                elif not p.alive:
                    self._on_pollueur_killed(p)
                p.erase(self.canvas)
                self.pollueurs.remove(p)

        for d in list(self.defenders):
            if not d.alive:
                self.grid.remove(d.row, d.col)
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
        if self.lives <= 0:
            self._show_defeat()

    # ══════════════════════════════════════════════════════════
    #  ACTIONS JOUEUR
    # ══════════════════════════════════════════════════════════

    def place_defender(self, row, col):
        if not self.selected_defender:
            return
        dtype = self.selected_defender
        cost  = DEFENDERS[dtype]["cost"]

        if not self.grid.is_empty(row, col):
            self._show_message("❌ Cellule occupée !", "#ff4444", 1200)
            return
        if self.sun < cost:
            self._show_message(f"❌ Pas assez d'énergie ! (coût : {cost} ☀️)", "#ff8800", 1500)
            return

        self.sun -= cost
        d = Defender(dtype, row, col, self.canvas)
        self.grid.place(row, col, d)
        self.defenders.append(d)
        self._update_hud()

    def collect_sun(self, mx, my) -> bool:
        for t in list(self.sun_tokens):
            if t.alive and t.is_clicked(mx, my):
                self.sun += t.value
                self.stats["soleils_collectes"] += t.value
                t.alive = False
                self._show_message(f"+{t.value} ☀️", C_SUN, 800)
                self._update_hud()
                return True
        return False

    def remove_defender(self, row, col):
        d = self.grid.get(row, col)
        if d:
            refund = DEFENDERS[d.dtype]["cost"] // 2
            self.sun += refund
            d.alive = False
            self.grid.remove(row, col)
            self._show_message(f"🔄 Remboursement : {refund} ☀️", C_SUN, 1200)

    # ══════════════════════════════════════════════════════════
    #  DESSIN
    # ══════════════════════════════════════════════════════════

    def _draw_all(self):
        if not self.canvas:
            return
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

    # ══════════════════════════════════════════════════════════
    #  UI
    # ══════════════════════════════════════════════════════════

    def _build_game_ui(self):
        from ui.screens.game import GameScreen
        self.game_screen = GameScreen(self.root, self)
        self.canvas = self.game_screen.canvas

    def _clear_screen(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.canvas = None

    def _update_hud(self):
        if self.game_screen:
            self.game_screen.update_hud()

    # ══════════════════════════════════════════════════════════
    #  MESSAGES TEMPORAIRES
    # ══════════════════════════════════════════════════════════

    def _show_message(self, text, color, duration=2000):
        if not self.canvas:
            return
        now = time.time() * 1000
        y   = 70 + len(self._messages) * 28
        cid = self.canvas.create_text(
            WINDOW_W // 2, y, text=text,
            font=("Arial", 14, "bold"), fill=color
        )
        self._messages.append((text, color, now + duration, cid))

    def _update_messages(self, now):
        if not self.canvas:
            return
        remaining = []
        for (text, color, end, cid) in self._messages:
            if now > end:
                try:
                    self.canvas.delete(cid)
                except Exception:
                    pass
            else:
                remaining.append((text, color, end, cid))
        self._messages = remaining

    # ══════════════════════════════════════════════════════════
    #  VICTOIRE / DÉFAITE / PAUSE
    # ══════════════════════════════════════════════════════════

    def _show_victory(self):
        self.state = "victory"
        self._stop_loop()
        self.high_score = max(self.high_score, self.score)
        self._clear_screen()
        from ui.screens.victory import VictoryScreen
        VictoryScreen(self.root, self)

    def _show_defeat(self):
        self.state = "defeat"
        self._stop_loop()
        self.high_score = max(self.high_score, self.score)
        self._clear_screen()
        from ui.screens.defeat import DefeatScreen
        DefeatScreen(self.root, self)

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
            self._stop_loop()
        elif self.state == "paused":
            self.state = "playing"
            self.last_tick = time.time() * 1000
            self._start_loop()
            self._update_hud()
