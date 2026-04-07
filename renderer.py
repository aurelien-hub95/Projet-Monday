"""
renderer.py v2 - Dessin complet avec fond par niveau, visuels enfants, soleils améliorés.
"""
import math
import random
import pygame
from constants import (
    COLS, ROWS, CELL, GRID_X, GRID_Y, WIN_W, WIN_H, HUD_H, HINT_H, SIDEBAR_W,
    BG_DARK, BG_LIGHT, GRID_LINE, SIDEBAR_BG, UI_BG, UI_BORDER,
    WHITE, GOLD, RED, GREEN, GRAY, DARK_GRAY,
    HIGHLIGHT, HP_GREEN, HP_YELLOW, HP_RED,
    PLANT_DATA, SHOP_TABS, PREP_DURATION, FPS,
    GARDEN_HP, LEVELS, ECO_FACTS, LEVEL_BG_COLORS,
)
from sprites import draw_plant

TAB_INFO = {
    "attaque":    {"label": "Attaque",    "color": (190, 70, 30)},
    "defense":    {"label": "Defense",    "color": ( 50,110,200)},
    "production": {"label": "Production", "color": (170,140,  0)},
}
TABS = ["attaque", "defense", "production"]


class Renderer:
    def __init__(self, screen):
        self.screen  = screen
        self.font_sm = pygame.font.SysFont("segoeui", 14)
        self.font_md = pygame.font.SysFont("segoeui", 18, bold=True)
        self.font_lg = pygame.font.SysFont("segoeui", 28, bold=True)
        self.font_xl = pygame.font.SysFont("segoeui", 48, bold=True)

        tab_h  = 34
        tab_y0 = HUD_H + 10
        self._tab_rects = {
            key: pygame.Rect(4, tab_y0 + i*tab_h, SIDEBAR_W-8, tab_h-2)
            for i, key in enumerate(TABS)
        }

        self._card_top = HUD_H + 10 + len(TABS)*34 + 8
        self._card_w   = SIDEBAR_W - 10
        self._card_h   = 60

        self._overlay_buttons = {}
        self._fact = random.choice(ECO_FACTS)

        # Pour animations menu
        self._anim_frame = 0

    def _card_rects(self, active_tab):
        kinds = SHOP_TABS[active_tab]
        rects = {}
        for i, kind in enumerate(kinds):
            rects[kind] = pygame.Rect(5, self._card_top + i*(self._card_h+4),
                                       self._card_w, self._card_h)
        return rects

    def draw(self, game):
        self._anim_frame += 1
        # Fond selon niveau
        bg_idx = LEVELS[game.level_index].get("bg_idx", 0)
        cols = LEVEL_BG_COLORS[bg_idx]
        self.screen.fill(cols["dark"])

        self._draw_grid(game, cols)
        self._draw_entities(game)
        self._draw_sun_tokens(game)
        self._draw_particles(game)
        self._draw_popups(game)
        self._draw_hud(game)
        self._draw_sidebar(game)
        self._draw_hint(game)
        self._draw_messages(game)

        if game.state == "prep":
            self._draw_prep_banner(game)
        elif game.state == "paused":
            self._draw_paused()
        elif game.state == "shop":
            self._draw_shop_overlay(game)
        elif game.state == "win":
            self._draw_end_overlay(game, victory=True)
        elif game.state == "lose":
            self._draw_end_overlay(game, victory=False)

        pygame.display.flip()

    def _draw_grid(self, game, cols):
        for row in range(ROWS):
            for col in range(COLS):
                c = cols["light"] if (col+row) % 2 == 0 else cols["dark"]
                pygame.draw.rect(self.screen, c,
                    (GRID_X + col*CELL, GRID_Y + row*CELL, CELL, CELL))

        # Lignes de grille
        for c in range(COLS+1):
            pygame.draw.line(self.screen, cols["line"],
                (GRID_X+c*CELL, GRID_Y), (GRID_X+c*CELL, GRID_Y+ROWS*CELL), 1)
        for r in range(ROWS+1):
            pygame.draw.line(self.screen, cols["line"],
                (GRID_X, GRID_Y+r*CELL), (GRID_X+COLS*CELL, GRID_Y+r*CELL), 1)

        # Ligne de defense (animee : pulse rouge)
        pulse = int(2 + 2 * math.sin(self._anim_frame * 0.05))
        pygame.draw.line(self.screen, (200, 40, 40),
            (GRID_X, GRID_Y), (GRID_X, GRID_Y+ROWS*CELL), 2+pulse)

        # Survol + fantome plante
        if game.selected_plant and game.state == "playing":
            mx, my = pygame.mouse.get_pos()
            cell = game.cell_at_mouse(mx, my)
            if cell:
                col, row = cell
                can = (col, row) not in game.plants
                hs = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
                hs.fill((80, 240, 80, 75) if can else (240, 60, 60, 75))
                self.screen.blit(hs, (GRID_X+col*CELL, GRID_Y+row*CELL))
                if can:
                    draw_plant(self.screen, game.selected_plant,
                               GRID_X+col*CELL+CELL//2, GRID_Y+row*CELL+CELL//2)

    def _draw_entities(self, game):
        for p in game.plants.values():  p.draw(self.screen)
        for e in game.enemies:          e.draw(self.screen)
        for p in game.projectiles:      p.draw(self.screen)

    def _draw_sun_tokens(self, game):
        for t in game.sun_tokens:
            t.draw(self.screen, self.font_md)

    def _draw_particles(self, game):
        for p in game.particles: p.draw(self.screen)

    def _draw_popups(self, game):
        for p in game.popups: p.draw(self.screen, self.font_md)

    def _draw_hud(self, game):
        pygame.draw.rect(self.screen, (6, 16, 6), (0, 0, WIN_W, HUD_H))
        pygame.draw.line(self.screen, UI_BORDER, (0, HUD_H-1), (WIN_W, HUD_H-1), 2)

        # Energie solaire avec icone animee
        sun_pulse = int(2 * math.sin(self._anim_frame * 0.07))
        sun_r = 14 + sun_pulse
        sx, sy = GRID_X + 16, HUD_H // 2
        pygame.draw.circle(self.screen, (255, 210, 20), (sx, sy), sun_r)
        pygame.draw.circle(self.screen, (255, 240, 100), (sx-3, sy-3), sun_r//3)
        eng = self.font_md.render(f"  {game.engrais}", True, GOLD)
        self.screen.blit(eng, (sx + sun_r + 4, sy - eng.get_height()//2))

        # Vies (coeurs animes)
        hp_lbl = self.font_sm.render("Vies:", True, WHITE)
        self.screen.blit(hp_lbl, (GRID_X + 100, HUD_H//2 - 8))
        for i in range(game.max_hp):
            alive = i < game.garden_hp
            c = (220, 50, 50) if alive else (60, 30, 30)
            hx = GRID_X + 145 + i * 26
            hy = HUD_H // 2
            # Coeur simple : 2 cercles + triangle
            if alive:
                pygame.draw.circle(self.screen, c, (hx-4, hy-2), 7)
                pygame.draw.circle(self.screen, c, (hx+4, hy-2), 7)
                pts = [(hx-10, hy+1), (hx+10, hy+1), (hx, hy+10)]
                pygame.draw.polygon(self.screen, c, pts)
                pygame.draw.circle(self.screen, (255, 120, 120), (hx-5, hy-3), 3)
            else:
                pygame.draw.circle(self.screen, c, (hx-4, hy-2), 7)
                pygame.draw.circle(self.screen, c, (hx+4, hy-2), 7)
                pts = [(hx-10, hy+1), (hx+10, hy+1), (hx, hy+10)]
                pygame.draw.polygon(self.screen, c, pts)

        # Score
        sc = self.font_md.render(f"Score: {game.score}", True, WHITE)
        self.screen.blit(sc, (GRID_X + 290, HUD_H//2 - sc.get_height()//2))

        # Niveau
        lvl_name = LEVELS[game.level_index]["name"]
        lvl_lbl = self.font_sm.render(lvl_name, True, (160, 220, 160))
        self.screen.blit(lvl_lbl, (GRID_X + 460, 8))

        # Vague
        lvl = LEVELS[game.level_index]
        total_waves = len(lvl["waves"])
        wi = min(game.wave_index, total_waves)
        n_enemies = len(game.enemies) + len(game.spawn_queue)
        wave_lbl = self.font_sm.render(
            f"Vague {wi}/{total_waves}  |  Ennemis: {n_enemies}", True, GRAY)
        self.screen.blit(wave_lbl, (GRID_X + 460, 28))

        # High score
        if game.high_score > 0:
            hs = self.font_sm.render(f"Record: {game.high_score}", True, GOLD)
            self.screen.blit(hs, (WIN_W - hs.get_width() - 8, 8))

    def _draw_sidebar(self, game):
        pygame.draw.rect(self.screen, SIDEBAR_BG, (0, 0, SIDEBAR_W, WIN_H))
        pygame.draw.line(self.screen, UI_BORDER, (SIDEBAR_W-1, 0), (SIDEBAR_W-1, WIN_H), 2)

        # Onglets
        for key, rect in self._tab_rects.items():
            info      = TAB_INFO[key]
            is_active = (game.active_tab == key)
            base      = info["color"]
            bg        = base if is_active else tuple(v//4 for v in base)
            border    = base if is_active else tuple(v//2 for v in base)
            pygame.draw.rect(self.screen, bg,     rect, border_radius=6)
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=6)
            lbl = self.font_sm.render(info["label"], True, WHITE)
            self.screen.blit(lbl, (rect.centerx - lbl.get_width()//2,
                                   rect.centery - lbl.get_height()//2))

        # Cartes plantes
        for kind, rect in self._card_rects(game.active_tab).items():
            d      = PLANT_DATA[kind]
            is_sel = (game.selected_plant == kind)
            can    = (game.engrais >= d["cost"])

            bg     = (22, 52, 22) if can else (14, 22, 14)
            if is_sel:
                # Animation pulsee sur la carte selectionnee
                pulse = int(8 * abs(math.sin(self._anim_frame * 0.1)))
                bg = (20 + pulse, 60 + pulse, 20 + pulse)
            border = HIGHLIGHT if is_sel else (UI_BORDER if can else DARK_GRAY)
            pygame.draw.rect(self.screen, bg,     rect, border_radius=7)
            pygame.draw.rect(self.screen, border, rect, 2, border_radius=7)

            # Mini sprite
            draw_plant(self.screen, kind, rect.x + 26, rect.centery)

            # Texte
            tx = rect.x + 52
            lbl  = self.font_sm.render(d["label"], True, WHITE if can else GRAY)
            cost_color = GOLD if can else GRAY
            cost = self.font_sm.render(f"{d['cost']} soleils", True, cost_color)
            desc = self.font_sm.render(d["desc"],  True, (160, 210, 160) if can else GRAY)
            self.screen.blit(lbl,  (tx, rect.y + 4))
            self.screen.blit(cost, (tx, rect.y + 20))
            self.screen.blit(desc, (tx, rect.y + 36))
            if is_sel:
                chk = self.font_md.render("OK!", True, HIGHLIGHT)
                self.screen.blit(chk, (rect.right - 30, rect.y + 4))
            elif not can:
                lock = self.font_sm.render("...", True, (100, 100, 100))
                self.screen.blit(lock, (rect.right - 24, rect.y + 4))

    def _draw_hint(self, game):
        y = WIN_H - HINT_H
        pygame.draw.rect(self.screen, (6, 14, 6), (0, y, WIN_W, HINT_H))
        if game.selected_plant:
            d = PLANT_DATA[game.selected_plant]
            text = f"Clique sur la grille pour placer | Clic droit = annuler | {d['desc']}"
            color = HIGHLIGHT
        else:
            text = "Choisis une plante a gauche | Clique les soleils pour les collecter | P = pause"
            color = GRAY
        lbl = self.font_sm.render(text, True, color)
        self.screen.blit(lbl, (GRID_X + 4, y + 4))

    def _draw_messages(self, game):
        for i, (text, color, frames_left) in enumerate(game._msg_queue[-3:]):
            alpha = min(255, int(255 * frames_left / 60))
            lbl = self.font_lg.render(text, True, color)
            x = GRID_X + (COLS*CELL - lbl.get_width()) // 2
            y = GRID_Y + 14 + i * 36
            bg = pygame.Surface((lbl.get_width()+16, lbl.get_height()+6), pygame.SRCALPHA)
            bg.fill((0, 0, 0, min(160, alpha)))
            self.screen.blit(bg, (x-8, y-3))
            lbl.set_alpha(alpha)
            self.screen.blit(lbl, (x, y))

    def _draw_prep_banner(self, game):
        remaining = max(0, PREP_DURATION - game.frame // FPS)
        # Fond semi-transparent
        s = pygame.Surface((COLS*CELL, 70), pygame.SRCALPHA)
        s.fill((0, 20, 0, 180))
        self.screen.blit(s, (GRID_X, GRID_Y + ROWS*CELL//2 - 35))

        # Compte a rebours grand et colore
        if remaining > 5:
            c = GREEN
        elif remaining > 2:
            c = GOLD
        else:
            c = RED
        txt = self.font_xl.render(f"Prepare-toi !  {remaining}s", True, c)
        self.screen.blit(txt, (GRID_X + (COLS*CELL - txt.get_width())//2,
                                GRID_Y + ROWS*CELL//2 - 28))

        # Sous-texte conseil
        sub = self.font_sm.render("Place des plantes et clique les soleils !", True, WHITE)
        self.screen.blit(sub, (GRID_X + (COLS*CELL - sub.get_width())//2,
                                GRID_Y + ROWS*CELL//2 + 22))

    def _draw_paused(self):
        ov = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 150))
        self.screen.blit(ov, (0, 0))
        t = self.font_xl.render("PAUSE", True, WHITE)
        self.screen.blit(t, (WIN_W//2 - t.get_width()//2, WIN_H//2 - 40))
        sub = self.font_md.render("P = reprendre  |  R = recommencer  |  Q = quitter", True, GRAY)
        self.screen.blit(sub, (WIN_W//2 - sub.get_width()//2, WIN_H//2 + 20))

    def _draw_shop_overlay(self, game):
        self._overlay_buttons = {}
        ov = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 210))
        self.screen.blit(ov, (0, 0))

        next_lvl = LEVELS[game.level_index+1] if game.level_index+1 < len(LEVELS) else None

        # Titre avec etoiles animees
        title = self.font_xl.render("Niveau complete !", True, GREEN)
        self.screen.blit(title, (WIN_W//2 - title.get_width()//2, 50))

        # Etoiles decors
        for i, ang in enumerate([20, 90, 160, 230, 300]):
            a = math.radians(ang + self._anim_frame * 1.5)
            ex = WIN_W//2 + int(math.cos(a) * 220)
            ey = 110 + int(math.sin(a) * 30)
            r  = 8 + int(3 * math.sin(self._anim_frame * 0.07 + i))
            pygame.draw.circle(self.screen, GOLD, (ex, ey), r)

        sc = self.font_lg.render(f"Score: {game.score}", True, GOLD)
        self.screen.blit(sc, (WIN_W//2 - sc.get_width()//2, 130))

        if next_lvl:
            info = self.font_md.render(f"Prochain: {next_lvl['name']}", True, WHITE)
            self.screen.blit(info, (WIN_W//2 - info.get_width()//2, 185))

        btn_data = []
        if next_lvl:
            btn_data.append(("next",   f"Continuer vers {next_lvl['name']}", (30, 110, 30)))
        btn_data.append(("replay", "Refaire ce niveau",  (100, 80, 20)))
        btn_data.append(("menu",   "Menu principal",     (60, 30, 10)))

        for i, (action, label, color) in enumerate(btn_data):
            rect = pygame.Rect(WIN_W//2 - 240, 250 + i*70, 480, 55)
            # Effet hover
            mx, my = pygame.mouse.get_pos()
            hovered = rect.collidepoint(mx, my)
            bg = tuple(min(255, v + 30) for v in color) if hovered else color
            pygame.draw.rect(self.screen, bg, rect, border_radius=10)
            pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=10)
            lbl = self.font_lg.render(label, True, WHITE)
            self.screen.blit(lbl, (rect.centerx - lbl.get_width()//2,
                                   rect.centery - lbl.get_height()//2))
            self._overlay_buttons[action] = rect

    def _draw_end_overlay(self, game, victory):
        self._overlay_buttons = {}
        ov = pygame.Surface((WIN_W, WIN_H), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 185))
        self.screen.blit(ov, (0, 0))

        if victory:
            # Confettis animes
            for i in range(20):
                a = math.radians(i * 18 + self._anim_frame * 2)
                px2 = WIN_W//2 + int(math.cos(a) * (180 + 40 * math.sin(self._anim_frame*0.03)))
                py2 = WIN_H//2 - 80 + int(math.sin(a) * 60)
                col = [(255,80,80),(255,200,0),(80,255,80),(80,180,255),(200,80,255)][i%5]
                pygame.draw.circle(self.screen, col, (px2, py2), 6)

            title = self.font_xl.render("VICTOIRE !", True, GREEN)
            sub   = self.font_md.render(f"Score: {game.score}  |  Record: {game.high_score}", True, GOLD)
        else:
            title = self.font_xl.render("DEFAITE...", True, RED)
            sub   = self.font_md.render(f"Score: {game.score}  |  Record: {game.high_score}", True, GOLD)

        self.screen.blit(title, (WIN_W//2 - title.get_width()//2, WIN_H//2 - 120))
        self.screen.blit(sub,   (WIN_W//2 - sub.get_width()//2,   WIN_H//2 - 55))

        # Fait ecolo
        fact_lbl = self.font_sm.render("Le savais-tu ?", True, (100, 200, 160))
        self.screen.blit(fact_lbl, (WIN_W//2 - fact_lbl.get_width()//2, WIN_H//2 - 10))
        fact = self.font_sm.render(self._fact, True, (140, 220, 180))
        self.screen.blit(fact, (WIN_W//2 - fact.get_width()//2, WIN_H//2 + 14))

        btn_data = [
            ("replay", "Rejouer",     (40, 100, 40)),
            ("menu",   "Menu",        (60, 30,  10)),
        ]
        for i, (action, label, color) in enumerate(btn_data):
            rect = pygame.Rect(WIN_W//2 - 210 + i*230, WIN_H//2 + 65, 190, 52)
            mx, my = pygame.mouse.get_pos()
            hovered = rect.collidepoint(mx, my)
            bg = tuple(min(255, v+30) for v in color) if hovered else color
            pygame.draw.rect(self.screen, bg, rect, border_radius=10)
            pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=10)
            lbl = self.font_lg.render(label, True, WHITE)
            self.screen.blit(lbl, (rect.centerx - lbl.get_width()//2,
                                   rect.centery - lbl.get_height()//2))
            self._overlay_buttons[action] = rect

    # Accesseurs pour game.py
    def tab_at(self, mx, my):
        for key, rect in self._tab_rects.items():
            if rect.collidepoint(mx, my):
                return key
        return None

    def shop_kind_at(self, mx, my, active_tab):
        for kind, rect in self._card_rects(active_tab).items():
            if rect.collidepoint(mx, my):
                return kind
        return None

    def overlay_button_at(self, mx, my, state):
        if state not in ("shop", "win", "lose"):
            return None
        for action, rect in self._overlay_buttons.items():
            if rect.collidepoint(mx, my):
                return action
        return None
