import tkinter as tk
import random
import math
import time
from core.constants import *


class MenuScreen:
    def __init__(self, root, engine):
        self.root = root
        self.engine = engine
        self.canvas = tk.Canvas(
            root,
            width=WINDOW_W,
            height=WINDOW_H,
            bg="#0a1a0a",
            highlightthickness=0
        )
        self.canvas.pack()
        self.mode = "main"
        self.mouse_x = -1000
        self.mouse_y = -1000
        self.tick = 0
        self.wave = [0, 1, 2, 1, 0, -1, -2, -1]

        self.current_fact = random.choice(ECO_FACTS)
        self.fact_timer = 0

        # Nuages flottants
        self.clouds = [
            {"x": 140,  "y": 80,  "scale": 1.0,  "speed": 0.3},
            {"x": 520,  "y": 110, "scale": 0.75, "speed": 0.18},
            {"x": 920,  "y": 70,  "scale": 1.1,  "speed": 0.24},
            {"x": 1100, "y": 130, "scale": 0.6,  "speed": 0.2},
        ]

        # Particules de lumière (pollen / lucioles)
        self.particles = [
            {
                "x": random.randint(100, WINDOW_W - 100),
                "y": random.randint(300, WINDOW_H - 60),
                "phase": random.randint(0, 7),
                "col": random.choice(["#aaffaa", "#ffffaa", "#aaffff", "#ffddaa"]),
                "size": random.uniform(1.5, 3.5),
            }
            for _ in range(60)
        ]

        # Oiseaux (écrans principaux)
        self.birds = [
            {"x": random.randint(0, WINDOW_W), "y": random.randint(40, 200),
             "speed": random.uniform(0.8, 2.0), "phase": random.randint(0, 7)}
            for _ in range(5)
        ]

        self.canvas.bind("<Motion>",   self._on_mouse_move)
        self.canvas.bind("<Leave>",    self._on_mouse_leave)
        self.canvas.bind("<Button-1>", self._on_click)
        self._animate()

    # ──────────────────────────────────────────────────────────
    #  ANIMATION
    # ──────────────────────────────────────────────────────────

    def _animate(self):
        self.tick += 1
        self.fact_timer += 1
        if self.fact_timer >= 200:
            self.fact_timer = 0
            new = random.choice(ECO_FACTS)
            while new == self.current_fact and len(ECO_FACTS) > 1:
                new = random.choice(ECO_FACTS)
            self.current_fact = new

        for cloud in self.clouds:
            cloud["x"] += cloud["speed"]
            if cloud["x"] > WINDOW_W + 200:
                cloud["x"] = -200

        for bird in self.birds:
            bird["x"] += bird["speed"]
            if bird["x"] > WINDOW_W + 40:
                bird["x"] = -40
                bird["y"] = random.randint(40, 200)

        self._redraw()
        self.root.after(60, self._animate)

    # ──────────────────────────────────────────────────────────
    #  EVENTS
    # ──────────────────────────────────────────────────────────

    def _on_mouse_move(self, event):
        self.mouse_x = event.x
        self.mouse_y = event.y

    def _on_mouse_leave(self, event):
        self.mouse_x = -1000
        self.mouse_y = -1000

    def _inside(self, bounds, x=None, y=None):
        if bounds is None:
            return False
        x = self.mouse_x if x is None else x
        y = self.mouse_y if y is None else y
        x1, y1, x2, y2 = bounds
        return x1 <= x <= x2 and y1 <= y <= y2

    def _current_hotspot(self):
        if self.mode == "main":
            if self._inside(self.play_bounds):  return "play"
            if self._inside(self.book_bounds):  return "book"
            return None
        if self._inside(self.back_bounds):       return "back"
        if self._inside(self.level_book_bounds): return "book"
        for i, b in enumerate(self.level_bounds):
            if self._inside(b): return f"level_{i}"
        return None

    def _on_click(self, event):
        x, y = event.x, event.y
        if self.mode == "main":
            if self._inside(self.play_bounds, x, y):
                self._go_levels(); return
            if self._inside(self.book_bounds, x, y):
                self._open_encyclopedia(); return
            return
        if self._inside(self.back_bounds, x, y):
            self._go_main(); return
        if self._inside(self.level_book_bounds, x, y):
            self._open_encyclopedia(); return
        for i, b in enumerate(self.level_bounds):
            if self._inside(b, x, y):
                self.engine.start_game(i); return

    # ──────────────────────────────────────────────────────────
    #  REDRAW DISPATCHER
    # ──────────────────────────────────────────────────────────

    def _redraw(self):
        self.canvas.delete("all")
        if self.mode == "main":
            self._draw_main_menu()
        else:
            self._draw_levels_menu()
        self.canvas.config(cursor="hand2" if self._current_hotspot() else "")

    # ══════════════════════════════════════════════════════════
    #  ÉCRAN PRINCIPAL  (fidèle à l'image de référence)
    # ══════════════════════════════════════════════════════════

    def _draw_main_menu(self):
        c = self.canvas
        W, H = WINDOW_W, WINDOW_H

        # ── Limites boutons
        self.play_bounds = (W // 2 - 130, H - 158, W // 2 + 130, H - 96)
        self.book_bounds = (W // 2 - 110, H - 84,  W // 2 + 110, H - 44)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  1. CIEL  (dégradé bleu‑vert pâle → vert profond)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        sky_bands = [
            "#b8e4f2", "#9ecfe0", "#88bcd2", "#72a8c0",
            "#5e93aa", "#4a7e94", "#366a7e"
        ]
        bh = H // len(sky_bands) + 2
        for i, col in enumerate(sky_bands):
            c.create_rectangle(0, i * bh, W, (i + 1) * bh, fill=col, outline="")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  2. NUAGES BLANCS
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        for cloud in self.clouds:
            self._draw_cloud(cloud["x"], cloud["y"], cloud["scale"])

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  3. MONTAGNES EN ARRIÈRE-PLAN
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        c.create_polygon(
            -20, 380, 160, 200, 340, 310, 500, 180, 660, 280,
            820, 160, 980, 250, 1140, 180, 1220, 300, 1220, 400,
            fill="#4a7a5a", outline=""
        )
        c.create_polygon(
            -20, 400, 120, 260, 280, 330, 420, 230, 560, 300,
            700, 210, 860, 290, 1000, 240, 1140, 320, 1220, 380, 1220, 420,
            fill="#3d6b4a", outline=""
        )

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  4. EAU / RIVIÈRE  (large, milieu-bas)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        c.create_polygon(
            0, 440, W, 440, W, H, 0, H,
            fill="#3a9ab8", outline=""
        )
        # reflets eau animés
        t = self.tick
        for rx in range(80, W - 60, 90):
            ry = 468 + self.wave[(t + rx) % len(self.wave)] * 2
            c.create_oval(rx - 28, ry - 5, rx + 28, ry + 5,
                          fill="#55b8d8", outline="")

        # Berge herbeuse
        c.create_polygon(
            -20, 420, W + 20, 420, W + 20, 480,
            900, 455, 700, 450, 500, 455, 300, 448, 100, 455, -20, 468,
            fill="#2a7a2a", outline=""
        )
        c.create_polygon(
            -20, 450, 200, 440, 420, 448, 650, 440, 880, 448, W + 20, 440,
            W + 20, 500, -20, 500,
            fill="#237020", outline=""
        )

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  5. VÉGÉTATION  gauche / droite
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Rideaux d'arbres latéraux
        self._draw_side_forest(0,   H, side="left",  depth=3)
        self._draw_side_forest(W, H, side="right", depth=3)

        # Fougères au premier plan
        for fx, flip in [(30, False), (100, False), (1100, True), (1170, True)]:
            self._draw_fern_main(fx, H - 20, scale=1.3, flip=flip)

        # Fleurs colorées sur les berges
        for fx, fy, pc, cc in [
            (70,  H-90,  "#ff6fa8", "#ffe080"),
            (150, H-100, "#ffd166", "#ff9e44"),
            (240, H-88,  "#c77dff", "#ffe0ff"),
            (310, H-96,  "#ff5f73", "#ffd96a"),
            (860, H-92,  "#70e0a0", "#ffffa0"),
            (940, H-88,  "#ff9e44", "#fff5a0"),
            (1020,H-100, "#66ccff", "#ffffff"),
            (1110,H-90,  "#ff6fa8", "#ffd166"),
        ]:
            self._draw_small_flower(fx, fy, pc, cc)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  6. ÉOLIENNES  (gauche + droite, style image de réf)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_windmill_main(220, 380, scale=0.9)
        self._draw_windmill_main(980, 340, scale=1.0)
        # Petites éoliennes lointaines
        self._draw_windmill_main(80,  360, scale=0.55)
        self._draw_windmill_main(1120,350, scale=0.55)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  7. GRAND ARBRE CENTRAL  (île flottante)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_central_island(W // 2, 380)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  8. PLANTE-CANON  (gauche, décoration)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_plant_cannon(180, H - 80)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  9. OISEAUX
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        for bird in self.birds:
            bob = self.wave[(t + bird["phase"]) % len(self.wave)] * 2
            bx, by = bird["x"], bird["y"] + bob
            c.create_arc(bx - 10, by - 4, bx, by + 2,
                         start=0, extent=180, style="arc",
                         outline="#1a3a2a", width=2)
            c.create_arc(bx, by - 4, bx + 10, by + 2,
                         start=0, extent=180, style="arc",
                         outline="#1a3a2a", width=2)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  10. PARTICULES / LUCIOLES
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        for p in self.particles:
            glow = self.wave[(t + p["phase"]) % len(self.wave)]
            if glow > 0:
                r = p["size"]
                c.create_oval(p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r,
                              fill=p["col"], outline="")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  11. TITRE  "THE LAST GARDEN"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Halo derrière le titre
        c.create_oval(W // 2 - 280, 220, W // 2 + 280, 310,
                      fill="#b8eed8", outline="", stipple="")
        # Ombre
        c.create_text(W // 2 + 3, 260,
                      text="THE LAST GARDEN",
                      font=("Georgia", 46, "bold"), fill="#1a3a1a")
        # Texte principal blanc ivoire
        c.create_text(W // 2, 257,
                      text="THE LAST GARDEN",
                      font=("Georgia", 46, "bold"), fill="#f0ffe8")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  12. BOUTON  JOUER
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        hover_play = self._inside(self.play_bounds)
        self._draw_cta_button(W // 2, H - 127, "▶  JOUER", hover_play, primary=True)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  13. BOUTON  ENCYCLOPÉDIE
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        hover_book = self._inside(self.book_bounds)
        self._draw_cta_button(W // 2, H - 64, "📖  Encyclopédie", hover_book, primary=False)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  14. MEILLEUR SCORE + FACT ÉCOLO
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        if getattr(self.engine, "high_score", 0) > 0:
            c.create_text(W - 12, 18, anchor="ne",
                          text=f"🏆 Meilleur : {self.engine.high_score}",
                          font=("Arial", 12, "bold"), fill="#ffd700")

        c.create_rectangle(W // 2 - 430, H - 28, W // 2 + 430, H - 4,
                           fill="#0a1a0a", outline="#2a5a2a", width=1)
        c.create_text(W // 2, H - 16,
                      text=self.current_fact,
                      font=("Arial", 9, "italic"), fill="#88cc88", width=840)

    # ══════════════════════════════════════════════════════════
    #  ÉCRAN SÉLECTION DES ÎLES  (fidèle à l'image de référence)
    # ══════════════════════════════════════════════════════════

    def _draw_levels_menu(self):
        c = self.canvas
        W, H = WINDOW_W, WINDOW_H

        # Bounds
        self.back_bounds        = (20, 18, 190, 60)
        self.level_book_bounds  = (W // 2 - 150, H - 66, W // 2 + 150, H - 26)
        self.level_bounds = [
            (60,  180, 380, 560),
            (410, 130, 790, 540),
            (820, 180, 1140, 560),
        ]

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  1. CIEL  (même palette que l'image)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        sky_bands = [
            "#c8e8f5", "#b0d8ee", "#98c8e6", "#84b8da",
            "#72a8cc", "#5e98bc", "#4a88aa"
        ]
        bh = H // len(sky_bands) + 2
        for i, col in enumerate(sky_bands):
            c.create_rectangle(0, i * bh, W, (i + 1) * bh, fill=col, outline="")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  2. NUAGES
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        for cloud in self.clouds:
            self._draw_cloud(cloud["x"], cloud["y"] * 0.8, cloud["scale"] * 0.9, tint="#e8f4fc")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  3. MONTAGNES LOINTAINES
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        c.create_polygon(
            -20, 420, 120, 260, 280, 340, 440, 220, 600, 300,
            760, 200, 920, 280, 1080, 220, 1220, 320, 1220, 440,
            fill="#5a8a6a", outline=""
        )
        c.create_polygon(
            -20, 440, 80, 300, 220, 370, 380, 250, 540, 320,
            700, 240, 860, 300, 1020, 250, 1180, 340, 1220, 420, 1220, 450,
            fill="#4a7a5a", outline=""
        )

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  4. EAU  (remplit le bas)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        c.create_rectangle(0, 420, W, H, fill="#2a8ab2", outline="")
        # Reflets
        t = self.tick
        for rx in range(60, W - 40, 80):
            ry = 445 + self.wave[(t + rx) % len(self.wave)] * 2
            c.create_oval(rx - 22, ry - 4, rx + 22, ry + 4,
                          fill="#44a8cc", outline="")
        # Végétation rive basse
        c.create_polygon(
            -20, 420, W + 20, 420, W + 20, 480,
            850, 460, 650, 450, 450, 460, 250, 448, -20, 465,
            fill="#2a6a1a", outline=""
        )

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  5. RIDEAUX D'ARBRES GAUCHE ET DROITE
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_side_forest(0,   H, side="left",  depth=2)
        self._draw_side_forest(W, H, side="right", depth=2)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  6. ÉOLIENNES DÉCORATIVES
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_windmill_main(60,  370, scale=0.5)
        self._draw_windmill_main(1140,360, scale=0.55)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  7. ARBRE CENTRAL  (île centrale)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_central_island(W // 2, 340, scale=0.85)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  8. CASCADE sous l'arbre central
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_waterfall(W // 2, 400)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  9. PONTS entre l'arbre central et les îles latérales
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        self._draw_bridge(W // 2 - 140, 400, 260, 400)   # gauche
        self._draw_bridge(W // 2 + 140, 400, 940, 400)   # droite

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  10. TROIS ÎLES CLIQUABLES
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        islands = [
            # (cx, cy, titre, couleur_rim, couleur_glow, thème, idx)
            (220,  390, "Niveau 1\nLa Forêt Menacée",   "#6ac96e", "#cfffca", "forest", 0),
            (600,  340, "Niveau 2\nLa Rivière Polluée", "#5ab0dc", "#c8f0ff", "river",  1),
            (980,  390, "Niveau 3\nLa Ville Empoisonnée","#a080dc","#ece0ff", "city",   2),
        ]
        for cx, cy, title, rim, glow, theme, idx in islands:
            hover = self._inside(self.level_bounds[idx])
            self._draw_level_island(cx, cy, title, rim, glow, theme, hover, idx)

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  11. TITRE  "Choisissez une île à protéger"
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        # Bandeau semi-transparent en bas
        c.create_rectangle(0, H - 110, W, H - 50,
                           fill="#1a2a1a", outline="", stipple="gray50")
        c.create_rectangle(0, H - 112, W, H - 50,
                           fill="", outline="#3a6a3a", width=2)

        # Ombre du texte
        c.create_text(W // 2 + 2, H - 82,
                      text="Choisissez une île à protéger",
                      font=("Georgia", 26, "bold"), fill="#0a1a0a")
        # Texte blanc
        c.create_text(W // 2, H - 84,
                      text="Choisissez une île à protéger",
                      font=("Georgia", 26, "bold"), fill="#f0ffe8")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  12. BOUTON RETOUR
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        back_hover = self._inside(self.back_bounds)
        bg_b = "#3a5a2a" if back_hover else "#2a3a1a"
        c.create_rectangle(20, 18, 190, 60,
                           fill=bg_b, outline="#88cc66", width=2)
        c.create_text(105, 39, text="← Retour",
                      font=("Arial", 13, "bold"), fill="#ccffaa")

        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        #  13. BOUTON ENCYCLOPÉDIE (bas)
        # ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        book_hover = self._inside(self.level_book_bounds)
        fill_b = "#264a16" if book_hover else "#162e0a"
        c.create_rectangle(W // 2 - 150, H - 66, W // 2 + 150, H - 26,
                           fill=fill_b, outline="#55aa33", width=2)
        c.create_text(W // 2, H - 46,
                      text="📖 Encyclopédie Écologique",
                      font=("Arial", 13, "bold"), fill="#aaffaa")

        # Score
        if getattr(self.engine, "high_score", 0) > 0:
            c.create_text(W - 12, 24, anchor="ne",
                          text=f"🏆 {self.engine.high_score}",
                          font=("Arial", 12, "bold"), fill="#ffd700")

        # Particules
        for p in self.particles:
            glow = self.wave[(t + p["phase"]) % len(self.wave)]
            if glow > 0:
                r = p["size"] * 0.8
                c.create_oval(p["x"] - r, p["y"] - r, p["x"] + r, p["y"] + r,
                              fill=p["col"], outline="")

    # ══════════════════════════════════════════════════════════
    #  HELPERS VISUELS
    # ══════════════════════════════════════════════════════════

    # ── Île cliquable (niveau) ────────────────────────────────
    def _draw_level_island(self, x, y, title, color_rim, color_glow,
                           theme, hover=False, idx=0):
        c = self.canvas
        bob = self.wave[(self.tick // 2 + idx * 3) % len(self.wave)]
        y = y + bob

        # Socle rocheux
        c.create_oval(x - 110, y + 30, x + 110, y + 80,
                      fill="#2a3a2a", outline="")
        c.create_polygon(
            x - 90, y + 10, x - 130, y + 100,
            x + 130, y + 100, x + 90, y + 10,
            fill="#3a4a36", outline=""
        )
        # Herbe du dessus
        c.create_oval(x - 100, y - 28, x + 100, y + 28,
                      fill=color_rim, outline="")
        # Centre clair
        c.create_oval(x - 32, y - 22, x + 32, y + 22,
                      fill=color_glow if hover else "#d8f0d8", outline="")

        # Numéro
        c.create_text(x, y, text=str(idx + 1),
                      font=("Arial", 16, "bold"), fill="#2a3a1a")

        # Décor thématique
        if theme == "forest":
            self._island_forest(x, y)
        elif theme == "river":
            self._island_river(x, y)
        else:
            self._island_city(x, y)

        # Ruban / étiquette
        ribbon = "#2a4a6a" if hover else "#1e3855"
        c.create_polygon(
            x - 100, y + 108, x + 100, y + 108,
            x + 88, y + 148, x - 88, y + 148,
            fill=ribbon, outline="#7ab0d8", width=2
        )
        c.create_text(x, y + 128, text=title,
                      font=("Arial", 10, "bold"), fill="white", width=170)

        # Halo si survol
        if hover:
            c.create_oval(x - 116, y - 34, x + 116, y + 34,
                          outline="#ffffaa", width=3)

    def _island_forest(self, x, y):
        c = self.canvas
        c.create_rectangle(x - 7, y - 72, x + 7, y - 24, fill="#5a3a18", outline="")
        c.create_oval(x - 42, y - 104, x + 42, y - 44, fill="#4aaa38", outline="")
        c.create_oval(x - 56, y - 88, x + 6, y - 36, fill="#5ab848", outline="")
        c.create_oval(x - 4, y - 90, x + 58, y - 38, fill="#64cc50", outline="")

    def _island_river(self, x, y):
        c = self.canvas
        c.create_oval(x - 30, y - 60, x + 30, y - 16, fill="#66c8f0", outline="")
        c.create_polygon(
            x + 14, y - 24, x + 46, y + 28, x + 22, y + 40, x + 2, y - 10,
            fill="#55b8e0", outline=""
        )
        c.create_oval(x - 72, y - 14, x - 36, y + 10, fill="#38804a", outline="")
        c.create_oval(x + 36, y - 12, x + 74, y + 12, fill="#38804a", outline="")

    def _island_city(self, x, y):
        c = self.canvas
        for bx, bh, bw, bcol in [
            (x - 30, 70, 18, "#6a6a78"),
            (x - 6,  90, 20, "#787886"),
            (x + 18, 60, 16, "#626270"),
        ]:
            c.create_rectangle(bx, y - bh, bx + bw, y - 18,
                               fill=bcol, outline="#9090a0", width=1)
            # Fenêtres
            for wy in range(y - bh + 8, y - 22, 14):
                c.create_rectangle(bx + 4, wy, bx + 8, wy + 8,
                                   fill="#ffffaa", outline="")
        c.create_oval(x - 68, y - 16, x - 36, y + 8, fill="#5aaa3e", outline="")
        c.create_oval(x + 36, y - 16, x + 70, y + 8, fill="#5aaa3e", outline="")

    # ── Île centrale avec grand arbre ────────────────────────
    def _draw_central_island(self, x, y, scale=1.0):
        c = self.canvas
        bob = self.wave[self.tick % len(self.wave)]
        y = int(y + bob * 0.5)
        s = scale

        # Socle herbeux
        c.create_oval(int(x - 130 * s), int(y + 10 * s),
                      int(x + 130 * s), int(y + 60 * s),
                      fill="#1e5a1a", outline="")
        c.create_oval(int(x - 110 * s), int(y - 14 * s),
                      int(x + 110 * s), int(y + 28 * s),
                      fill="#2a7020", outline="")

        # Racines
        for rx, rlen in [(-50, 35), (-25, 20), (25, 20), (50, 35)]:
            c.create_line(x, int(y + 10 * s),
                          int(x + rx * s), int(y + rlen * s),
                          fill="#3a2010", width=max(2, int(4 * s)), capstyle="round")

        # Tronc
        tw = int(22 * s)
        c.create_polygon(
            x - tw, int(y + 8 * s),
            x - int(16 * s), int(y - 200 * s),
            x - int(8 * s),  int(y - 320 * s),
            x + int(8 * s),  int(y - 320 * s),
            x + int(16 * s), int(y - 200 * s),
            x + tw,           int(y + 8 * s),
            fill="#3d2510", outline=""
        )
        # Texture tronc
        c.create_polygon(
            x - int(6 * s), int(y + 8 * s),
            x - int(3 * s), int(y - 200 * s),
            x + int(2 * s), int(y - 320 * s),
            x + int(5 * s), int(y - 320 * s),
            x + int(4 * s), int(y - 200 * s),
            x + int(3 * s), int(y + 8 * s),
            fill="#4a2e14", outline=""
        )

        # Branches
        branches = [
            (x - 10, y - 190, x - 150, y - 270, 10),
            (x + 10, y - 190, x + 150, y - 260, 10),
            (x - 8,  y - 250, x - 190, y - 300,  7),
            (x + 8,  y - 250, x + 190, y - 292,  7),
            (x,      y - 290, x - 75,  y - 360,  5),
            (x,      y - 290, x + 75,  y - 352,  5),
        ]
        for bx1, by1, bx2, by2, bw in branches:
            c.create_line(
                int(x + (bx1 - x) * s), int(y + (by1 - y) * s),
                int(x + (bx2 - x) * s), int(y + (by2 - y) * s),
                fill="#3d2510", width=bw, capstyle="round"
            )

        # Feuillage
        foliage = [
            (-110, -285, 80, "#2d6e1a"),
            (110,  -275, 76, "#2a6618"),
            (-55,  -345, 74, "#338020"),
            (55,   -340, 72, "#307a1e"),
            (0,    -375, 88, "#3a8c25"),
            (-160, -258, 60, "#265c14"),
            (160,  -248, 62, "#285e16"),
            (-18,  -300, 66, "#3d9428"),
            (18,   -308, 68, "#3a9026"),
        ]
        for ox, oy, r, col in foliage:
            cx2 = int(x + ox * s)
            cy2 = int(y + oy * s)
            r2  = int(r * s)
            c.create_oval(cx2 - r2, cy2 - r2, cx2 + r2, cy2 + r2,
                          fill=col, outline="")

        # Lueurs bleues magiques
        t = self.tick
        for lx, ly in [(x - 14, y - 75), (x + 11, y - 135),
                       (x - 7,  y - 190), (x + 14, y - 162)]:
            phase = self.wave[(t + lx) % len(self.wave)]
            if phase >= 0:
                c.create_oval(lx - 5, ly - 5, lx + 5, ly + 5,
                              fill="#44ddff", outline="")
                c.create_oval(lx - 9, ly - 9, lx + 9, ly + 9,
                              fill="#22aacc", outline="")

        # Fleurs dans le feuillage
        for fx, fy_off, pc in [
            (x - 85,  -315, "#ff6fa8"),
            (x + 78,  -308, "#ffd166"),
            (x - 145, -265, "#c77dff"),
            (x + 138, -260, "#ff5f73"),
            (x,       -368, "#70e0a0"),
        ]:
            fy2 = int(y + fy_off * s)
            c.create_oval(fx - 6, fy2 - 6, fx + 6, fy2 + 6, fill=pc, outline="")
            c.create_oval(fx - 3, fy2 - 3, fx + 3, fy2 + 3, fill="#ffffa0", outline="")

    # ── Cascade ──────────────────────────────────────────────
    def _draw_waterfall(self, x, y):
        c = self.canvas
        t = self.tick
        # Jet principal
        c.create_rectangle(x - 12, y, x + 12, y + 50,
                           fill="#60b8e0", outline="")
        # Éclaboussures animées
        for wx in range(x - 30, x + 32, 12):
            wy = y + 50 + self.wave[(t + wx) % len(self.wave)] * 3
            c.create_oval(wx - 4, wy - 3, wx + 4, wy + 3,
                          fill="#88d8f8", outline="")
        # Brume
        c.create_oval(x - 40, y + 44, x + 40, y + 72,
                      fill="#a0d8f0", outline="")

    # ── Pont ─────────────────────────────────────────────────
    def _draw_bridge(self, x1, y1, x2, y2):
        c = self.canvas
        mid_x = (x1 + x2) // 2
        sag   = 20  # courbure du pont
        # Garde-corps (haut)
        c.create_line(x1, y1 - 14, x2, y2 - 14,
                      fill="#8b6030", width=3, smooth=True)
        # Planches
        steps = abs(x2 - x1) // 20
        for i in range(steps + 1):
            t_val = i / max(steps, 1)
            px = int(x1 + (x2 - x1) * t_val)
            py = int(y1 + (y2 - y1) * t_val + sag * 4 * t_val * (1 - t_val))
            c.create_rectangle(px - 6, py - 6, px + 6, py + 6,
                               fill="#a07040", outline="#6a4420", width=1)
        # Câbles
        c.create_line(x1, y1 - 14, mid_x, y1 - 14 + sag, x2, y2 - 14,
                      fill="#7a5028", width=2, smooth=True)

    # ── Plante-canon décorative ───────────────────────────────
    def _draw_plant_cannon(self, x, y):
        c = self.canvas
        # Pot
        c.create_polygon(
            x - 28, y - 10, x + 28, y - 10,
            x + 20, y + 20, x - 20, y + 20,
            fill="#5a3a18", outline="#3a2010", width=2
        )
        c.create_oval(x - 30, y - 18, x + 30, y - 2,
                      fill="#6a4a22", outline="#3a2010", width=2)
        # Tige
        c.create_line(x, y - 10, x, y - 55, fill="#3a8a20", width=7, capstyle="round")
        # Tête (bouche du canon — cylindre vert)
        c.create_oval(x - 18, y - 80, x + 18, y - 50,
                      fill="#2aaa18", outline="#1a7a10", width=2)
        # Canon
        c.create_rectangle(x - 6, y - 60, x + 6, y - 38,
                           fill="#1a7a10", outline="")
        bob = self.wave[self.tick % len(self.wave)]
        c.create_oval(x - 4, y - 40 + bob, x + 4, y - 32 + bob,
                      fill="#88ff44", outline="")

    # ── Forêt latérale ───────────────────────────────────────
    def _draw_side_forest(self, base_x, base_y, side="left", depth=3):
        c = self.canvas
        sign = 1 if side == "left" else -1

        offsets = [
            (0,   -50, 90, "#1a5a18", 180),
            (sign * 60,  -80, 70, "#226620", 140),
            (sign * 110, -40, 80, "#1e6018", 160),
            (sign * 30, -110, 60, "#2a7024", 120),
        ]
        for ox, oy, r, col, trunk_h in offsets[:depth + 1]:
            tx = base_x + ox
            ty = base_y + oy
            # Tronc
            c.create_rectangle(tx - 6, ty, tx + 6, ty + trunk_h,
                               fill="#3a2010", outline="")
            # Feuillage
            c.create_oval(tx - r, ty - r, tx + r, ty + r // 2,
                          fill=col, outline="")

    # ── Nuage ────────────────────────────────────────────────
    def _draw_cloud(self, x, y, scale, tint="#ffffff"):
        c = self.canvas
        s = scale
        c.create_oval(x - 70*s, y - 22*s, x + 10*s, y + 20*s, fill=tint, outline="")
        c.create_oval(x - 20*s, y - 36*s, x + 62*s, y + 18*s, fill=tint, outline="")
        c.create_oval(x + 26*s, y - 16*s, x + 106*s, y + 24*s, fill=tint, outline="")
        c.create_oval(x - 56*s, y - 6*s,  x + 88*s,  y + 26*s, fill=tint, outline="")

    # ── Éolienne ────────────────────────────────────────────
    def _draw_windmill_main(self, x, y, scale=1.0):
        c = self.canvas
        s = scale
        mast_h = int(180 * s)
        # Mât
        c.create_line(x, y + mast_h, x, y,
                      fill="#aabbaa", width=max(2, int(5 * s)))
        c.create_line(x, y + mast_h, x - int(12*s), y + int(200*s),
                      fill="#99aa99", width=max(2, int(4 * s)))
        c.create_line(x, y + mast_h, x + int(12*s), y + int(200*s),
                      fill="#99aa99", width=max(2, int(4 * s)))
        # Nacelle
        c.create_rectangle(x - int(10*s), y - int(8*s),
                           x + int(10*s), y + int(8*s),
                           fill="#ccddcc", outline="#889988", width=1)
        # Pales
        angle_base = (self.tick * 4) % 360
        for i in range(3):
            angle = math.radians(angle_base + i * 120)
            blade_len = int(55 * s)
            bx = x + math.cos(angle) * blade_len
            by = y + math.sin(angle) * blade_len
            c.create_polygon(
                x, y,
                x + math.cos(angle + 0.35) * int(8*s),
                y + math.sin(angle + 0.35) * int(8*s),
                bx + math.cos(angle + 1.6) * int(10*s),
                by + math.sin(angle + 1.6) * int(10*s),
                bx, by,
                fill="#aaccaa", outline="#88aa88", width=1
            )

    # ── Fougère ─────────────────────────────────────────────
    def _draw_fern_main(self, x, y, scale=1.0, flip=False):
        c = self.canvas
        bob = self.wave[self.tick % len(self.wave)] * 0.4
        sign = -1 if flip else 1
        col1, col2 = "#1a6614", "#2a8822"
        for dx, dy, _ in [
            (0, -80, 0), (sign * 28, -95, 1),
            (sign * -18, -115, -1), (sign * 46, -55, 2),
        ]:
            sx, sy = x, y + bob
            ex = int(x + dx * scale)
            ey = int(y + dy * scale + bob)
            c.create_line(sx, sy, ex, ey,
                          fill=col1, width=max(1, int(3 * scale)), smooth=True)
            for s in range(1, 5):
                lx = sx + (ex - sx) * s / 4
                ly = sy + (ey - sy) * s / 4
                lr = max(2, int(5 * scale * (1 - s / 6)))
                c.create_oval(lx - lr, ly - lr, lx + lr, ly + lr,
                              fill=col2, outline="")

    # ── Petite fleur au sol ──────────────────────────────────
    def _draw_small_flower(self, x, y, petal_col, center_col):
        c = self.canvas
        bob = self.wave[(self.tick + x) % len(self.wave)] * 0.4
        c.create_line(x, y + 12, x, y - 8 + bob, fill="#2a7a1a", width=2)
        r = 5
        for dx, dy in [(-r, 0), (r, 0), (0, -r), (0, r)]:
            c.create_oval(x + dx - r, y - 8 + bob + dy - r,
                          x + dx + r, y - 8 + bob + dy + r,
                          fill=petal_col, outline="")
        c.create_oval(x - 4, y - 12 + bob, x + 4, y - 4 + bob,
                      fill=center_col, outline="")

    # ── Bouton CTA (Jouer / Encyclopédie) ────────────────────
    def _draw_cta_button(self, x, y, text, hover, primary=True):
        c = self.canvas
        if primary:
            w_b, h_b = 130, 28
            bg      = "#2a6a18" if hover else "#1e4e10"
            border  = "#88ff44" if hover else "#55cc22"
            txt_col = "#f0ffe8"
            fsz     = 16
        else:
            w_b, h_b = 110, 20
            bg      = "#1a3a0a" if hover else "#112808"
            border  = "#55aa22" if hover else "#336611"
            txt_col = "#aaddaa"
            fsz     = 12

        # Ombre
        c.create_rectangle(x - w_b + 3, y - h_b + 3,
                           x + w_b + 3, y + h_b + 3,
                           fill="#080f08", outline="")
        c.create_rectangle(x - w_b, y - h_b, x + w_b, y + h_b,
                           fill=bg, outline=border, width=2)
        c.create_text(x + 1, y + 1,
                      text=text, font=("Arial", fsz, "bold"), fill="#080f08")
        c.create_text(x, y,
                      text=text, font=("Arial", fsz, "bold"), fill=txt_col)

    # ──────────────────────────────────────────────────────────
    #  NAVIGATION
    # ──────────────────────────────────────────────────────────

    def _go_levels(self):
        self.mode = "levels"
        self._redraw()

    def _go_main(self):
        self.mode = "main"
        self._redraw()

    def _open_encyclopedia(self):
        from ui.screens.encyclopedia_overlay import EncyclopediaOverlay
        EncyclopediaOverlay(self.root, self.canvas, self.engine, from_menu=True)