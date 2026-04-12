"""
Constantes techniques du jeu (fenêtre, grille, timing, couleurs).
Les données de gameplay (défenseurs, pollueurs, niveaux) sont dans data/.
"""

# ── Fenêtre ────────────────────────────────────────────────────
WINDOW_W = 1200
WINDOW_H = 700

# ── Grille de jeu ──────────────────────────────────────────────
GRID_COLS = 9
GRID_ROWS = 5
CELL_W    = 100
CELL_H    = 90
GRID_X    = 200          # Décalage gauche (zone de sélection)
GRID_Y    = 120          # Décalage haut
LANE_Y_OFFSETS = [GRID_Y + r * CELL_H + CELL_H // 2 for r in range(GRID_ROWS)]

# ── Timing (ms) ────────────────────────────────────────────────
TICK_MS          = 50     # Rafraîchissement boucle (20 FPS)
WAVE_INTERVAL    = 30000  # 30 s entre vagues
SPAWN_INTERVAL   = 4000   # Délai min entre spawn pollueurs
SUN_SPAWN_INTERVAL = 7000 # Soleil automatique toutes les 7 s

# ── Ressources ─────────────────────────────────────────────────
INITIAL_SUN = 150
SUN_VALUE   = 25

# ── Couleurs ───────────────────────────────────────────────────
C_BG            = "#0d1f0d"
C_GRID_EVEN     = "#1a3a1a"
C_GRID_ODD      = "#1f4020"
C_GRID_HOVER    = "#2a5a2a"
C_GRID_SELECTED = "#4a9e4a"
C_TEXT          = "#e8f5e8"
C_TEXT_DIM      = "#8ab88a"
C_SUN           = "#ffd700"
C_ENERGY_BAR    = "#00cc66"
C_HP_BAR_BG     = "#440000"
C_HP_BAR        = "#cc2222"
C_HP_ECO        = "#22cc44"
C_WAVE_TEXT     = "#ff6600"
C_VICTORY       = "#00ff88"
C_DEFEAT        = "#ff2244"
C_PANEL_BG      = "#0a1a0a"
C_PANEL_BORDER  = "#2a5a2a"

# ── Messages d'ambiance ────────────────────────────────────────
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
