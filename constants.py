"""
<<<<<<< HEAD
Constantes globales du jeu Éco-Défenseurs vs Pollueurs
"""

# ── Fenêtre ────────────────────────────────────────────────────
WINDOW_W = 1200
WINDOW_H = 700

# ── Grille de jeu ──────────────────────────────────────────────
GRID_COLS = 9
GRID_ROWS = 5
CELL_W = 100
CELL_H = 90
GRID_X = 200          # Décalage gauche (zone de sélection)
GRID_Y = 120          # Décalage haut
LANE_Y_OFFSETS = [GRID_Y + r * CELL_H + CELL_H // 2 for r in range(GRID_ROWS)]

# ── Timing (ms) ────────────────────────────────────────────────
TICK_MS = 50           # Rafraîchissement de la boucle (20 FPS)
WAVE_INTERVAL = 30000  # 30 s entre les vagues
SPAWN_INTERVAL = 4000  # Délai min entre spawn pollueurs
SUN_SPAWN_INTERVAL = 7000  # Soleil toutes les 7 s

# ── Ressources ─────────────────────────────────────────────────
INITIAL_SUN = 150
SUN_VALUE = 25          # Valeur d'un soleil ramassé

# ── Couleurs ───────────────────────────────────────────────────
C_BG           = "#0d1f0d"
C_GRID_EVEN    = "#1a3a1a"
C_GRID_ODD     = "#1f4020"
C_GRID_HOVER   = "#2a5a2a"
C_GRID_SELECTED= "#4a9e4a"
C_TEXT         = "#e8f5e8"
C_TEXT_DIM     = "#8ab88a"
C_SUN          = "#ffd700"
C_ENERGY_BAR   = "#00cc66"
C_HP_BAR_BG    = "#440000"
C_HP_BAR       = "#cc2222"
C_HP_ECO       = "#22cc44"
C_WAVE_TEXT    = "#ff6600"
C_VICTORY      = "#00ff88"
C_DEFEAT       = "#ff2244"
C_PANEL_BG     = "#0a1a0a"
C_PANEL_BORDER = "#2a5a2a"

# ── Pollueurs (ennemis) ────────────────────────────────────────
POLLUEURS = {
    "plastique": {
        "label": "🛢️ Sac Plastique",
        "emoji": "🛢️",
        "hp": 100,
        "speed": 0.4,        # pixels/tick
        "damage": 10,
        "reward": 10,
        "color": "#888888",
        "desc": "Ennemi basique, avance lentement"
    },
    "dechet": {
        "label": "🗑️ Déchet",
        "emoji": "🗑️",
        "hp": 180,
        "speed": 0.3,
        "damage": 15,
        "reward": 15,
        "color": "#995500",
        "desc": "Résistant, se déplace lentement"
    },
    "fumee": {
        "label": "🏭 Nuage Toxique",
        "emoji": "🏭",
        "hp": 80,
        "speed": 0.7,
        "damage": 20,
        "reward": 20,
        "color": "#666699",
        "desc": "Rapide mais fragile"
    },
    "petrole": {
        "label": "🛞 Baril Pétrole",
        "emoji": "🛞",
        "hp": 350,
        "speed": 0.2,
        "damage": 30,
        "reward": 35,
        "color": "#222222",
        "desc": "Très résistant, lent"
    },
    "acide": {
        "label": "☣️ Pluie Acide",
        "emoji": "☣️",
        "hp": 120,
        "speed": 0.6,
        "damage": 25,
        "reward": 25,
        "color": "#88bb00",
        "desc": "Attaque toute la rangée"
    },
    "boss": {
        "label": "💀 Méga-Pollueur",
        "emoji": "💀",
        "hp": 800,
        "speed": 0.15,
        "damage": 50,
        "reward": 100,
        "color": "#cc0000",
        "desc": "Boss de fin de niveau !"
    },
}

# ── Défenseurs (plantes/éco-guerriers) ────────────────────────
DEFENDERS = {
    "tournesol": {
        "label": "🌻 Tournesol",
        "emoji": "🌻",
        "cost": 50,
        "hp": 80,
        "cooldown": 500,  # ms entre actions
        "color": "#ffcc00",
        "action": "sun",
        "action_val": 25,
        "desc": "Produit de l'énergie solaire",
        "range": 0,
        "projectile": None,
    },
    "chene": {
        "label": "🌳 Chêne",
        "emoji": "🌳",
        "cost": 100,
        "hp": 200,
        "cooldown": 1500,
        "color": "#228b22",
        "action": "shoot",
        "action_val": 30,
        "desc": "Tire des glands sur les pollueurs",
        "range": CELL_W * 9,
        "projectile": "🟤",
    },
    "cactus": {
        "label": "🌵 Cactus",
        "emoji": "🌵",
        "cost": 75,
        "hp": 150,
        "cooldown": 800,
        "color": "#3d9900",
        "action": "shoot",
        "action_val": 20,
        "desc": "Tire rapidement des épines",
        "range": CELL_W * 9,
        "projectile": "▸",
    },
    "champignon": {
        "label": "🍄 Champignon",
        "emoji": "🍄",
        "cost": 50,
        "hp": 60,
        "cooldown": 3000,
        "color": "#cc4444",
        "action": "explode",
        "action_val": 120,
        "desc": "Explose et détruit tout autour",
        "range": CELL_W * 1.5,
        "projectile": None,
    },
    "algue": {
        "label": "🌊 Algue Marine",
        "emoji": "🌊",
        "cost": 125,
        "hp": 100,
        "cooldown": 2000,
        "color": "#0099cc",
        "action": "slow",
        "action_val": 0.5,  # facteur de ralentissement
        "desc": "Ralentit les pollueurs",
        "range": CELL_W * 2,
        "projectile": "💧",
    },
    "lierre": {
        "label": "🌿 Lierre Mur",
        "emoji": "🌿",
        "cost": 50,
        "hp": 400,
        "cooldown": 9999,
        "color": "#006600",
        "action": "block",
        "action_val": 0,
        "desc": "Bloque les pollueurs, très résistant",
        "range": 0,
        "projectile": None,
    },
    "abeille": {
        "label": "🐝 Ruche d'Abeilles",
        "emoji": "🐝",
        "cost": 175,
        "hp": 120,
        "cooldown": 1200,
        "color": "#ffaa00",
        "action": "shoot_multi",
        "action_val": 25,
        "desc": "Tire dans 3 directions à la fois",
        "range": CELL_W * 9,
        "projectile": "🐝",
    },
    "solaire": {
        "label": "☀️ Panneau Solaire",
        "emoji": "☀️",
        "cost": 150,
        "hp": 90,
        "cooldown": 400,
        "color": "#ffdd00",
        "action": "sun",
        "action_val": 50,
        "desc": "Gros générateur d'énergie solaire",
        "range": 0,
        "projectile": None,
    },
}

# ── Vagues par niveau ──────────────────────────────────────────
LEVELS = [
    {
        "name": "Niveau 1 — La Forêt Menacée",
        "bg_color": "#1a3a1a",
        "waves": [
            ["plastique", "plastique", "dechet"],
            ["plastique", "plastique", "plastique", "dechet"],
            ["dechet", "fumee", "plastique", "plastique"],
        ],
        "sun_bonus": 0,
    },
    {
        "name": "Niveau 2 — La Rivière Polluée",
        "bg_color": "#0a2a3a",
        "waves": [
            ["plastique", "fumee", "dechet", "fumee"],
            ["petrole", "plastique", "fumee", "dechet"],
            ["petrole", "petrole", "fumee", "fumee", "dechet"],
        ],
        "sun_bonus": 25,
    },
    {
        "name": "Niveau 3 — La Ville Empoisonnée",
        "bg_color": "#2a1a0a",
        "waves": [
            ["fumee", "acide", "dechet", "petrole"],
            ["acide", "acide", "fumee", "petrole", "plastique"],
            ["petrole", "acide", "fumee", "dechet", "boss"],
        ],
        "sun_bonus": 50,
    },
]

# ── Messages d'ambiance ─────────────────────────────────────────
WAVE_MESSAGES = [
    "🚨 Nouvelle vague de pollueurs !",
    "⚠️ Les pollueurs attaquent !",
    "🌍 Protégez la planète !",
    "💪 Tenez bon !",
    "🌿 La nature a besoin de vous !",
]

VICTORY_MESSAGES = [
    "🎉 Bravo ! La nature est sauvée !",
    "🌍 Vous avez protégé la planète !",
    "🌿 Les éco-défenseurs ont triomphé !",
]

ECO_FACTS = [
    "💡 Saviez-vous ? 8 millions de tonnes de plastique finissent dans les océans chaque année.",
    "🌳 Un seul arbre absorbe 22 kg de CO₂ par an.",
    "☀️ Le solaire est l'énergie qui croît le plus vite dans le monde.",
    "🐝 Les abeilles pollinisent 70% de nos cultures alimentaires.",
    "💧 Seulement 1% de l'eau sur Terre est directement consommable.",
    "🌿 La déforestation cause 15% des émissions mondiales de gaz à effet de serre.",
    "♻️ Recycler une tonne d'aluminium économise 14 000 kWh d'électricité.",
    "🦋 50% des espèces animales pourraient disparaître d'ici 2100.",
]
=======
constants.py – Éco-Défenseurs vs Pollueurs  v2
Difficulté réduite, plus de soleils, aspect ludique pour les jeunes.
"""

# ── Fenêtre ────────────────────────────────────────────────────
COLS, ROWS = 9, 5
CELL       = 100
FPS        = 60

SIDEBAR_W  = 200
HUD_H      = 60
HINT_H     = 24

WIN_W  = SIDEBAR_W + COLS * CELL
WIN_H  = HUD_H + ROWS * CELL + HINT_H

GRID_X = SIDEBAR_W
GRID_Y = HUD_H

LANE_Y = [GRID_Y + r * CELL + CELL // 2 for r in range(ROWS)]

# ── Couleurs ───────────────────────────────────────────────────
BG_DARK    = (20,  55,  20)
BG_LIGHT   = (28,  72,  28)
GRID_LINE  = (18,  48,  18)
SIDEBAR_BG = (10,  20,  10)
UI_BG      = (10,  22,  10)
UI_BORDER  = (45, 100,  45)
WHITE      = (255, 255, 255)
GOLD       = (255, 210,  20)
RED        = (220,  50,  50)
GREEN      = ( 80, 200,  80)
GRAY       = (140, 140, 140)
DARK_GRAY  = ( 40,  40,  40)
HIGHLIGHT  = (255, 255, 100)
HP_GREEN   = ( 50, 200,  50)
HP_YELLOW  = (220, 200,  30)
HP_RED     = (200,  50,  50)
ICE_BLUE   = (100, 200, 255)
ORANGE     = (255, 140,   0)

# Couleurs de fond par niveau (visuellement distinctes)
LEVEL_BG_COLORS = [
    {"dark": (20, 58, 20), "light": (32, 80, 32), "line": (14, 44, 14)},    # Foret verte
    {"dark": (12, 30, 55), "light": (16, 44, 72), "line": (8,  24, 46)},    # Riviere bleue
    {"dark": (50, 26, 12), "light": (66, 36, 16), "line": (40, 20, 8)},     # Ville brun-rouge
]

# ── Jeu ───────────────────────────────────────────────────────
GARDEN_HP        = 5
INITIAL_SUN      = 200    # + genereux au depart
SUN_VALUE        = 50     # jetons valent plus
SUN_SPAWN_SECS   = 4.0    # spawn toutes les 4s (avant: 7s)
PREP_DURATION    = 15     # 15s de prep (avant: 10s)

# ── Plantes / Défenseurs ──────────────────────────────────────
PLANT_DATA = {
    "tournesol": {
        "label": "Tournesol", "category": "producer",
        "cost": 50,  "fire_rate": 0,   "damage": 0,   "proj_type": "sun",
        "produce_rate": 360, "produce_amt": SUN_VALUE,
        "col_main": (255, 210,   0), "col_dark": (180, 130,   0),
        "desc": "Produit +50 soleils/6s", "hp": None,
    },
    "chene": {
        "label": "Chene", "category": "attack",
        "cost": 100, "fire_rate": 80,  "damage": 35,  "proj_type": "line",
        "col_main": ( 34, 139,  34), "col_dark": ( 20,  80,  20),
        "desc": "Glands - 35 degats", "hp": None,
    },
    "cactus": {
        "label": "Cactus", "category": "attack",
        "cost": 75,  "fire_rate": 40,  "damage": 22,  "proj_type": "line",
        "col_main": ( 60, 160,  60), "col_dark": ( 30,  90,  30),
        "desc": "Rapide - 22 degats", "hp": None,
    },
    "catapulte": {
        "label": "Catapulte", "category": "attack",
        "cost": 125, "fire_rate": 110, "damage": 45,  "proj_type": "arc",
        "col_main": ( 50, 170,  50), "col_dark": ( 30, 110,  30),
        "desc": "Arc - 45 degats", "hp": None,
    },
    "bombe": {
        "label": "Bombe-Fleur", "category": "attack",
        "cost": 150, "fire_rate": 220, "damage": 90,  "proj_type": "bomb",
        "col_main": (220,  80,  30), "col_dark": (140,  40,  10),
        "desc": "Zone - 90 degats", "hp": None,
    },
    "champignon": {
        "label": "Champignon", "category": "attack",
        "cost": 50,  "fire_rate": 150, "damage": 140, "proj_type": "explode",
        "explode_range": 160,
        "col_main": (204,  68,  68), "col_dark": (140,  30,  30),
        "desc": "Explose - 140 degats", "hp": None,
    },
    "lierre": {
        "label": "Lierre Mur", "category": "defense",
        "cost": 50,  "fire_rate": 0,   "damage": 0,   "proj_type": "wall",
        "col_main": ( 80, 130,  80), "col_dark": ( 40,  70,  40),
        "desc": "Bloque - 600 PV", "hp": 600,
    },
    "glacon": {
        "label": "Glacon", "category": "defense",
        "cost": 90,  "fire_rate": 120, "damage": 15,  "proj_type": "slow",
        "slow_factor": 0.25, "slow_duration": 240,
        "col_main": (100, 200, 240), "col_dark": ( 50, 130, 180),
        "desc": "Gele - 15 degats", "hp": None,
    },
    "algue": {
        "label": "Algue", "category": "defense",
        "cost": 125, "fire_rate": 100, "damage": 0,   "proj_type": "slow_aoe",
        "slow_factor": 0.3, "slow_duration": 200, "slow_range": 220,
        "col_main": (  0, 153, 204), "col_dark": (  0,  80, 140),
        "desc": "Ralentit zone - 3s", "hp": None,
    },
    "guerisseur": {
        "label": "Guerisseur", "category": "defense",
        "cost": 110, "fire_rate": 0,   "damage": 0,   "proj_type": "heal",
        "heal_rate": 180, "heal_amt": 1,
        "col_main": (220, 100, 180), "col_dark": (150,  50, 120),
        "desc": "Soigne +1 vie/3s", "hp": None,
    },
    "solaire": {
        "label": "Panneau Solaire", "category": "producer",
        "cost": 150, "fire_rate": 0,   "damage": 0,   "proj_type": "sun",
        "produce_rate": 180, "produce_amt": 75,
        "col_main": (255, 221,   0), "col_dark": (180, 150,   0),
        "desc": "Produit +75 soleils/3s", "hp": None,
    },
    "abeille": {
        "label": "Ruche Abeilles", "category": "attack",
        "cost": 175, "fire_rate": 55,  "damage": 30,  "proj_type": "multi",
        "col_main": (255, 170,   0), "col_dark": (180, 100,   0),
        "desc": "3 dir - 30 degats", "hp": None,
    },
}

SHOP_TABS = {
    "attaque":    ["chene", "cactus", "catapulte", "bombe", "champignon", "abeille"],
    "defense":    ["lierre", "glacon", "algue", "guerisseur"],
    "production": ["tournesol", "solaire"],
}

# ── Ennemis ───────────────────────────────────────────────────
WASTE_DATA = [
    {"name": "Plastique",   "hp":  70,  "speed": 0.30, "damage": 1,
     "color": (136, 136, 136), "color2": (200, 200, 200), "shape": "trash",
     "points":  10, "reward":  15},
    {"name": "Dechet",      "hp": 130,  "speed": 0.22, "damage": 1,
     "color": (153,  85,   0), "color2": (210, 140,  60), "shape": "bottle",
     "points":  15, "reward":  20},
    {"name": "Gaz Toxique", "hp":  55,  "speed": 0.55, "damage": 1,
     "color": ( 90, 195,  60), "color2": (150, 240,  90), "shape": "gas",
     "points":  20, "reward":  25},
    {"name": "Petrole",     "hp": 250,  "speed": 0.14, "damage": 1,
     "color": ( 40,  40,  45), "color2": ( 85,  82,  92), "shape": "tire",
     "points":  35, "reward":  40},
    {"name": "Acide",       "hp":  90,  "speed": 0.45, "damage": 1,
     "color": (136, 187,   0), "color2": (190, 240,  60), "shape": "sun",
     "points":  25, "reward":  30},
    {"name": "Mega-Boss",   "hp": 500,  "speed": 0.11, "damage": 2,
     "color": (180,   0,   0), "color2": (255,  80,  80), "shape": "coal",
     "points": 100, "reward": 120},
]

# ── Niveaux ───────────────────────────────────────────────────
LEVELS = [
    {
        "name": "Niv.1 - La Foret Menacee",
        "bg_idx": 0,
        "sun_bonus": 50,
        "waves": [
            [(0, None), (0, None), (0, None), (0, None)],
            [(0, None), (1, None), (0, None), (1, None), (2, None)],
        ],
        "spawn_interval": (3.5, 6.0),
        "wave_pause": 18.0,
    },
    {
        "name": "Niv.2 - La Riviere Polluee",
        "bg_idx": 1,
        "sun_bonus": 75,
        "waves": [
            [(1, None), (2, None), (0, None), (1, None)],
            [(3, None), (0, None), (2, None), (1, None), (4, None)],
        ],
        "spawn_interval": (3.0, 5.0),
        "wave_pause": 15.0,
    },
    {
        "name": "Niv.3 - La Ville Empoisonnee",
        "bg_idx": 2,
        "sun_bonus": 100,
        "waves": [
            [(2, None), (4, None), (1, None), (3, None)],
            [(4, None), (2, None), (3, None), (1, None), (5, None)],
        ],
        "spawn_interval": (2.5, 4.0),
        "wave_pause": 12.0,
    },
]

# ── Messages ──────────────────────────────────────────────────
WAVE_MESSAGES = [
    "Nouvelle vague !",
    "Les pollueurs arrivent !",
    "Defendons la planete !",
    "Courage, tu peux le faire !",
    "La nature compte sur toi !",
]
WAVE_CLEAR_MESSAGES = [
    "Super ! Vague repoussee !",
    "Excellent ! Continue !",
    "Bien joue ! Prepare-toi !",
    "La nature te remercie !",
    "Fantastique !",
]
VICTORY_MESSAGES = [
    "Bravo ! La nature est sauvee !",
    "Tu as protege la planete !",
    "Les eco-defenseurs ont triomphe !",
]
ECO_FACTS = [
    "8 millions de tonnes de plastique finissent dans les oceans chaque annee.",
    "Un seul arbre absorbe 22 kg de CO2 par an.",
    "Le solaire est l'energie qui croit le plus vite dans le monde.",
    "Les abeilles pollinisent 70% de nos cultures alimentaires.",
    "Seulement 1% de l'eau sur Terre est directement consommable.",
    "La deforestation cause 15% des emissions mondiales de GES.",
    "Recycler une tonne d'aluminium economise 14 000 kWh.",
    "50% des especes animales pourraient disparaitre d'ici 2100.",
    "Les oceans absorbent 30% du CO2 produit par l'humanite.",
    "En 1 heure, le soleil envoie plus d'energie que l'humanite en 1 an.",
]
>>>>>>> f03deb816c8f264faefb816051294ab9ea7d7628
