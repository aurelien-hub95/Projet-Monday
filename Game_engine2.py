"""
Moteur principal du jeu Éco-Défenseurs vs Pollueurs
Gère la boucle de jeu, la logique, les vagues, le score.
"""

import time
import random
import math
from constants import *
from entities import Defender, Pollueur, Projectile, SunToken, Explosion


class GameEngine:
    """Orchestre toutes les composantes du jeu."""

    def __init__(self, root):
        self.root = root
        self.state = "menu"        # menu | playing | paused | victory | defeat | shop

        # ── Variables de partie ────────────────────────────────
        self.level_index = 0
        self.wave_index = 0
        self.sun = INITIAL_SUN
        self.score = 0
        self.lives = 5             # Vies restantes
        self.high_score = 0

        # ── Entités ────────────────────────────────────────────
        self.defenders: list[Defender] = []
        self.pollueurs: list[Pollueur] = []
        self.projectiles: list[Projectile] = []
        self.sun_tokens: list[SunToken] = []
        self.explosions: list[Explosion] = []

        # ── Grille ─────────────────────────────────────────────
        self.grid = [[None] * GRID_COLS for _ in range(GRID_ROWS)]

        # ── Sélection ──────────────────────────────────────────
        self.selected_defender = None   # Type sélectionné dans la palette
        self.hover_cell = None          # (row, col) survol

        # ── Timing ─────────────────────────────────────────────
        self.last_tick = 0
        self.last_wave_time = 0
        self.last_sun_spawn = 0
        self.spawn_queue = []           # Pollueurs à spawner
        self.spawn_index = 0
        self.next_spawn_time = 0
        self.wave_active = False
        self.wave_cleared = False
        self._loop_id = None

        # ── Canvas principal ───────────────────────────────────
        self.canvas = None
        self._ui_ids = []              # IDs d'éléments UI persistants

        # ── Messages temporaires ───────────────────────────────
        self._messages = []            # [(text, color, end_time, canvas_id)]

        # ── Statistiques session ───────────────────────────────
        self.stats = {
            "pollueurs_elimines": 0,
            "defenders_perdus": 0,
            "soleils_collectes": 0,
            "vagues_survivees": 0,
        }

    # ══════════════════════════════════════════════════════════
    #  NAVIGATION
    # ══════════════════════════════════════════════════════════

    def show_menu(self):
        self.state = "menu"
        self._stop_loop()
        self._clear_screen()
        from screens import MenuScreen
        MenuScreen(self.root, self)

    def show_shop(self):
        """Écran entre les niveaux."""
        self.state = "shop"
        self._stop_loop()
        self._clear_screen()
        from screens import ShopScreen
        ShopScreen(self.root, self)

    def start_game(self, level_index=0):
        self.level_index = level_index
        self.wave_index = 0
        self.sun = INITIAL_SUN + LEVELS[level_index]["sun_bonus"]
        self.score = 0
        self.lives = 5
        self.defenders.clear()
        self.pollueurs.clear()
        self.projectiles.clear()
        self.sun_tokens.clear()
        self.explosions.clear()
        self.grid = [[None] * GRID_COLS for _ in range(GRID_ROWS)]
        self.spawn_queue = []
        self.spawn_index = 0
        self.wave_active = False
        self.stats = {k: 0 for k in self.stats}

        self._clear_screen()
        self._build_game_ui()
        self.state = "playing"

        self.last_tick = time.time() * 1000
        self.last_sun_spawn = self.last_tick
        self.last_wave_time = self.last_tick + 5000   # 5 s de grâce au début

        self._start_loop()

    def _start_loop(self):
        self._stop_loop()
        self._loop_id = self.root.after(TICK_MS, self._game_loop)

    def _stop_loop(self):
        if self._loop_id:
            self.root.after_cancel(self._loop_id)
            self._loop_id = None

    # ══════════════════════════════════════════════════════════
    #  BOUCLE DE JEU
    # ══════════════════════════════════════════════════════════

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
        level = LEVELS[self.level_index]
        waves = level["waves"]

        # Si spawn en cours
        if self.spawn_queue:
            if now >= self.next_spawn_time:
                ptype = self.spawn_queue.pop(0)
                row = random.randint(0, GRID_ROWS - 1)
                p = Pollueur(ptype, row, self)
                self.pollueurs.append(p)
                self.next_spawn_time = now + random.randint(1500, 3500)
            return

        # Vague terminée ?
        if self.wave_active and not self.pollueurs:
            self.wave_active = False
            self.wave_index += 1
            self.stats["vagues_survivees"] += 1
            self.last_wave_time = now + 8000   # Repos entre vagues
            if self.wave_index >= len(waves):
                # Niveau terminé
                self._on_level_complete()
                return
            else:
                self._show_message(
                    random.choice(WAVE_MESSAGES),
                    C_WAVE_TEXT, duration=3000
                )

        # Déclenche la prochaine vague
        if not self.wave_active and self.wave_index < len(waves):
            if now >= self.last_wave_time:
                wave = waves[self.wave_index][:]
                random.shuffle(wave)
                self.spawn_queue = wave
                self.next_spawn_time = now
                self.wave_active = True
                msg = f"🌊 Vague {self.wave_index + 1}/{len(waves)} !"
                self._show_message(msg, C_WAVE_TEXT, duration=2500)

    def _on_level_complete(self):
        self.high_score = max(self.high_score, self.score)
        if self.level_index + 1 < len(LEVELS):
            self.state = "shop"
            self._stop_loop()
            self._clear_screen()
            from screens import ShopScreen
            ShopScreen(self.root, self)
        else:
            self._show_victory()

    # ══════════════════════════════════════════════════════════
    #  MISE À JOUR DES ENTITÉS
    # ══════════════════════════════════════════════════════════

    def _update_sun_spawn(self, now):
        """Génère automatiquement des soleils."""
        if now - self.last_sun_spawn >= SUN_SPAWN_INTERVAL:
            x = random.randint(GRID_X, GRID_X + GRID_COLS * CELL_W)
            y = random.randint(GRID_Y, GRID_Y + GRID_ROWS * CELL_H)
            token = SunToken(x, y, SUN_VALUE, self.canvas)
            self.sun_tokens.append(token)
            self.last_sun_spawn = now

        # Soleils produits par les tournesols / panneaux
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

    def _defender_shoot(self, d):
        """Vérifie s'il y a un ennemi à portée et tire."""
        if not d.can_act():
            return
        targets_in_row = [p for p in self.pollueurs
                          if p.alive and p.row == d.row and p.px > d.px]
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

        if d.action == "shoot_multi":
            # Tire aussi sur les rangées adjacentes
            for dr in [-1, 1]:
                nr = d.row + dr
                if 0 <= nr < GRID_ROWS:
                    proj2 = Projectile(
                        x=d.px + 30,
                        y=GRID_Y + nr * CELL_H + CELL_H // 2,
                        direction=1,
                        damage=d.action_val // 2,
                        emoji=d.projectile_emoji,
                        color=d.color,
                        target_row=nr
                    )
                    self.projectiles.append(proj2)

    def _update_pollueurs(self, dt):
        for p in self.pollueurs:
            if not p.alive:
                continue
            # Algue slow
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
        """Supprime les entités mortes."""
        # Pollueurs morts
        for p in list(self.pollueurs):
            if not p.alive or p.reached_end:
                if p.reached_end:
                    self.lives -= 1
                    self._show_message(f"💔 Vie perdue ! ({self.lives} restantes)",
                                        "#ff2244", duration=1500)
                p.erase(self.canvas)
                self.pollueurs.remove(p)

        # Défenseurs morts
        for d in list(self.defenders):
            if not d.alive:
                self.grid[d.row][d.col] = None
                d.erase(self.canvas)
                self.defenders.remove(d)
                self.stats["defenders_perdus"] += 1

        # Projectiles
        for proj in list(self.projectiles):
            if not proj.alive:
                proj.erase(self.canvas)
                self.projectiles.remove(proj)

        # Tokens soleil
        for t in list(self.sun_tokens):
            if not t.alive:
                t.erase(self.canvas)
                self.sun_tokens.remove(t)

        # Explosions
        for ex in list(self.explosions):
            if not ex.alive:
                ex.erase(self.canvas)
                self.explosions.remove(ex)

    def _on_pollueur_killed(self, p):
        self.score += p.reward
        self.stats["pollueurs_elimines"] += 1

    def _check_win_lose(self):
        if self.lives <= 0:
            self._show_defeat()

    # ══════════════════════════════════════════════════════════
    #  ACTIONS JOUEUR
    # ══════════════════════════════════════════════════════════

    def place_defender(self, row, col):
        """Tente de placer le défenseur sélectionné."""
        if not self.selected_defender:
            return
        dtype = self.selected_defender
        cost = DEFENDERS[dtype]["cost"]

        if self.grid[row][col] is not None:
            self._show_message("❌ Cellule occupée !", "#ff4444", duration=1200)
            return
        if self.sun < cost:
            self._show_message(f"❌ Pas assez d'énergie ! (coût : {cost} ☀️)",
                                "#ff8800", duration=1500)
            return

        self.sun -= cost
        d = Defender(dtype, row, col, self.canvas)
        self.grid[row][col] = d
        self.defenders.append(d)
        self._update_hud()

    def collect_sun(self, mx, my):
        """Collecte un jeton soleil cliqué."""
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
        """Supprime un défenseur (clic droit)."""
        d = self.grid[row][col]
        if d:
            refund = DEFENDERS[d.dtype]["cost"] // 2
            self.sun += refund
            d.alive = False
            self.grid[row][col] = None
            self._show_message(f"🔄 Remboursement : {refund} ☀️", C_SUN, duration=1200)

    def activate_champion(self, row, col):
        """Déclenche l'action spéciale du champignon (explosion)."""
        d = self.grid[row][col]
        if not d or d.dtype != "champignon" or not d.can_act():
            return
        cx = d.px
        cy = d.py
        radius = d.range
        # Endommage tous les pollueurs dans le rayon
        for p in self.pollueurs:
            if not p.alive:
                continue
            dist = math.hypot(p.px - cx, p.py - cy)
            if dist <= radius:
                p.take_damage(d.action_val)
                if not p.alive:
                    self._on_pollueur_killed(p)
        ex = Explosion(cx, cy, radius, self.canvas)
        self.explosions.append(ex)
        d.mark_acted()

    def activate_algue_slow(self, row, col):
        """L'algue ralentit les ennemis proches."""
        d = self.grid[row][col]
        if not d or d.dtype != "algue" or not d.can_act():
            return
        for p in self.pollueurs:
            if not p.alive:
                continue
            if p.row == d.row:
                dist = abs(p.px - d.px)
                if dist <= d.range:
                    p.apply_slow(3000)
        proj = Projectile(d.px + 30, d.py, 1, 0, "💧", "#0099cc", d.row)
        self.projectiles.append(proj)
        d.mark_acted()

    # ══════════════════════════════════════════════════════════
    #  DESSIN
    # ══════════════════════════════════════════════════════════

    def _draw_all(self):
        if not self.canvas:
            return
        # Dessine dans le bon ordre (couches)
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
    #  CONSTRUCTION UI
    # ══════════════════════════════════════════════════════════

    def _build_game_ui(self):
        from screens import GameScreen
        self.game_screen = GameScreen(self.root, self)
        self.canvas = self.game_screen.canvas

    def _clear_screen(self):
        for w in self.root.winfo_children():
            w.destroy()
        self.canvas = None

    # ══════════════════════════════════════════════════════════
    #  HUD
    # ══════════════════════════════════════════════════════════

    def _update_hud(self):
        if hasattr(self, "game_screen") and self.game_screen:
            self.game_screen.update_hud()

    # ══════════════════════════════════════════════════════════
    #  MESSAGES TEMPORAIRES
    # ══════════════════════════════════════════════════════════

    def _show_message(self, text, color, duration=2000):
        if not self.canvas:
            return
        now = time.time() * 1000
        y_offset = 70 + len(self._messages) * 28
        cid = self.canvas.create_text(
            WINDOW_W // 2, y_offset,
            text=text,
            font=("Arial", 14, "bold"),
            fill=color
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
    #  VICTOIRE / DÉFAITE
    # ══════════════════════════════════════════════════════════

    def _show_victory(self):
        self.state = "victory"
        self._stop_loop()
        self.high_score = max(self.high_score, self.score)
        self._clear_screen()
        from screens import VictoryScreen
        VictoryScreen(self.root, self)

    def _show_defeat(self):
        self.state = "defeat"
        self._stop_loop()
        self.high_score = max(self.high_score, self.score)
        self._clear_screen()
        from screens import DefeatScreen
        DefeatScreen(self.root, self)



    # ══════════════════════════════════════════════════════════
    #  PAUSE
    # ══════════════════════════════════════════════════════════

    def toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
            self._stop_loop()
        elif self.state == "paused":
            self.state = "playing"
            self.last_tick = time.time() * 1000
            self._start_loop()