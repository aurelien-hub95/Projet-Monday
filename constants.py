"""
Constantes globales du jeu Plantes vs Déchets
"""

# ── Fenêtre ────────────────────────────────────────────────────
WINDOW_W = 1200
WINDOW_H = 700

# ── Grille de jeu ──────────────────────────────────────────────
GRID_COLS = 9
GRID_ROWS = 5
CELL_W = 100
CELL_H = 90
GRID_X = 15           # Petit décalage gauche (défenseurs en haut maintenant)
GRID_Y = 140          # Plus grand décalage haut (barre défenseurs + HUD)
LANE_Y_OFFSETS = [GRID_Y + r * CELL_H + CELL_H // 2 for r in range(GRID_ROWS)]

# ── Timing (ms) ────────────────────────────────────────────────
TICK_MS = 50
WAVE_INTERVAL = 30000
SPAWN_INTERVAL = 4000
SUN_SPAWN_INTERVAL = 7000

# ── Ressources ─────────────────────────────────────────────────
INITIAL_SUN = 150
SUN_VALUE = 25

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
C_ECO_MSG      = "#ffdd44"   # Couleur messages écologiques

# ── Déchets (ennemis) ──────────────────────────────────────────
# eco_message : affiché quand l'ennemi apparaît
POLLUEURS = {
    "plastique": {
        "label": "🛢️ Sac Plastique",
        "emoji": "🛢️",
        "hp": 100,
        "speed": 0.4,
        "damage": 10,
        "reward": 10,
        "color": "#888888",
        "desc": "Ennemi basique, avance lentement",
        "eco_message": "🛢️ Un sac plastique en vue ! Il met 450 ans à se décomposer et menace la vie marine…",
        "unlock_level": 0,
    },
    "dechet": {
        "label": "🗑️ Ordures",
        "emoji": "🗑️",
        "hp": 180,
        "speed": 0.3,
        "damage": 15,
        "reward": 15,
        "color": "#995500",
        "desc": "Résistant, se déplace lentement",
        "eco_message": "🗑️ Une vague d'ordures ! Les déchets mal triés polluent les nappes phréatiques…",
        "unlock_level": 0,
    },
    "fumee": {
        "label": "🌫️ Nuage Toxique",
        "emoji": "🌫️",
        "hp": 80,
        "speed": 0.7,
        "damage": 20,
        "reward": 20,
        "color": "#666699",
        "desc": "Rapide mais fragile",
        "eco_message": "🌫️ Nuage toxique ! Les émissions industrielles causent 7 millions de morts par an…",
        "unlock_level": 0,
    },
    "petrole": {
        "label": "🛞 Baril de Pétrole",
        "emoji": "🛞",
        "hp": 350,
        "speed": 0.2,
        "damage": 30,
        "reward": 35,
        "color": "#222222",
        "desc": "Très résistant, lent",
        "eco_message": "🛞 Baril de pétrole ! Une seule goutte contamine 1 000 litres d'eau potable…",
        "unlock_level": 1,
    },
    "acide": {
        "label": "☣️ Déchet Chimique",
        "emoji": "☣️",
        "hp": 120,
        "speed": 0.6,
        "damage": 25,
        "reward": 25,
        "color": "#88bb00",
        "desc": "Attaque toute la rangée",
        "eco_message": "☣️ Déchet chimique ! Ces substances restent dangereuses pendant des siècles dans les sols…",
        "unlock_level": 2,
    },
    "boss": {
        "label": "💀 Méga-Déchet",
        "emoji": "💀",
        "hp": 800,
        "speed": 0.15,
        "damage": 50,
        "reward": 100,
        "color": "#cc0000",
        "desc": "Boss de fin de niveau !",
        "eco_message": "💀 ALERTE ! Le Méga-Déchet représente des décennies de pollution industrielle incontrôlée !",
        "unlock_level": 2,
    },
}

# ── Défenseurs (plantes) ───────────────────────────────────────
DEFENDERS = {
    "tournesol": {
        "label": "🌻 Tournesol",
        "emoji": "🌻",
        "cost": 50,
        "hp": 80,
        "cooldown": 500,
        "color": "#ffcc00",
        "action": "sun",
        "action_val": 25,
        "desc": "Produit de l'énergie solaire",
        "lore": "Le tournesol suit le soleil toute la journée (héliotropisme). Il stocke l'énergie solaire et la redistribue à ses alliés. Symbole des énergies renouvelables !",
        "range": 0,
        "projectile": None,
        "unlock_level": 0,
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
        "desc": "Tire des glands sur les déchets",
        "lore": "Un chêne centenaire peut absorber 22 kg de CO₂ par an et accueillir plus de 500 espèces. Il attaque les déchets avec ses glands !",
        "range": CELL_W * 9,
        "projectile": "🟤",
        "unlock_level": 0,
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
        "lore": "Le cactus survit dans des conditions extrêmes grâce à ses réserves d'eau. Il protège l'écosystème désertique et combat les déchets avec ses épines acérées.",
        "range": CELL_W * 9,
        "projectile": "▸",
        "unlock_level": 0,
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
        "desc": "Explose et détruit les déchets proches",
        "lore": "Les champignons décomposent la matière organique et assainissent les sols pollués. Certaines espèces peuvent même dégrader le plastique !",
        "range": CELL_W * 1.5,
        "projectile": None,
        "unlock_level": 1,
    },
    "algue": {
        "label": "🌊 Algue Marine",
        "emoji": "🌊",
        "cost": 125,
        "hp": 100,
        "cooldown": 2000,
        "color": "#0099cc",
        "action": "slow",
        "action_val": 0.5,
        "desc": "Ralentit les déchets",
        "lore": "Les algues produisent 50% de l'oxygène de la planète et absorbent du CO₂. Elles ralentissent les déchets avec leurs filaments visqueux.",
        "range": CELL_W * 2,
        "projectile": "💧",
        "unlock_level": 1,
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
        "desc": "Bloque les déchets, très résistant",
        "lore": "Le lierre grimpe sur les murs et les protège de l'humidité. Il crée des corridors verts en ville et résiste à presque tout. Un vrai mur végétal !",
        "range": 0,
        "projectile": None,
        "unlock_level": 0,
    },
    "abeille": {
        "label": "🐝 Ruche Abeilles",
        "emoji": "🐝",
        "cost": 175,
        "hp": 120,
        "cooldown": 1200,
        "color": "#ffaa00",
        "action": "shoot_multi",
        "action_val": 25,
        "desc": "Tire dans 3 directions",
        "lore": "Les abeilles pollinisent 70% de nos cultures. Sans elles, pas de fruits ni légumes ! Ici elles défendent la planète en attaquant sur plusieurs rangées.",
        "range": CELL_W * 9,
        "projectile": "🐝",
        "unlock_level": 2,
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
        "desc": "Gros générateur d'énergie",
        "lore": "Un panneau solaire produit de l'électricité propre pendant 25 ans. L'énergie solaire pourrait couvrir tous les besoins mondiaux si on couvrait 0,3% des déserts !",
        "range": 0,
        "projectile": None,
        "unlock_level": 2,
    },
}

# ── Niveaux ────────────────────────────────────────────────────
LEVELS = [
    {
        "name": "Niveau 1 — La Forêt Menacée 🌲",
        "bg_color": "#1a3a1a",
        "waves": [
            ["plastique", "plastique", "dechet"],
            ["plastique", "plastique", "plastique", "dechet"],
            ["dechet", "fumee", "plastique", "plastique"],
        ],
        "sun_bonus": 0,
    },
    {
        "name": "Niveau 2 — La Rivière Polluée 🌊",
        "bg_color": "#0a2a3a",
        "waves": [
            ["plastique", "fumee", "dechet", "fumee"],
            ["petrole", "plastique", "fumee", "dechet"],
            ["petrole", "petrole", "fumee", "fumee", "dechet"],
        ],
        "sun_bonus": 25,
    },
    {
        "name": "Niveau 3 — La Ville Empoisonnée 🏙️",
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
    "🚨 Nouvelle vague de déchets !",
    "⚠️ Les déchets attaquent !",
    "🌍 Protégez la planète !",
    "💪 Tenez bon, les plantes !",
    "🌿 La nature a besoin de vous !",
    "♻️ Recyclez-les tous !",
]

VICTORY_MESSAGES = [
    "🎉 Bravo ! La nature est sauvée !",
    "🌍 Vous avez protégé la planète !",
    "🌱 Les plantes ont triomphé des déchets !",
    "♻️ La Terre vous remercie !",
]

ECO_FACTS = [
    "💡 8 millions de tonnes de plastique finissent dans les océans chaque année.",
    "🌳 Un seul arbre absorbe 22 kg de CO₂ par an.",
    "☀️ Le solaire est l'énergie qui croît le plus vite dans le monde.",
    "🐝 Les abeilles pollinisent 70% de nos cultures alimentaires.",
    "💧 Seulement 1% de l'eau sur Terre est directement consommable.",
    "🌿 La déforestation cause 15% des émissions mondiales de gaz à effet de serre.",
    "♻️ Recycler une tonne d'aluminium économise 14 000 kWh d'électricité.",
    "🦋 50% des espèces animales pourraient disparaître d'ici 2100.",
    "🌊 Les océans absorbent 30% du CO₂ produit par l'humanité.",
    "🚗 Les transports représentent 24% des émissions mondiales de CO₂.",
]
