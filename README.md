# The Last Garden — Plantes vs Déchets

Projet réalisé dans le cadre du module **TI250 / PITI250 – Earth Tech Project**  
EFREI Paris · Année 2025–2026

---

## Le projet

Tower defense 2D en Python où le joueur défend un jardin contre des vagues de pollution. Les plantes servent à attaquer, bloquer ou générer des ressources. Les ennemis représentent des types réels de pollution (plastique, fumée, déchets chimiques…).

3 niveaux, chacun avec un écosystème différent : forêt, rivière, ville industrielle.

---

## Équipe

| Rôle                             | Nom |
|----------------------------------|-----|
| Chef de Projet & Expert Physique | Aurélien Rigault |
| Lead Dev                         | Rayan Merabeth |
| Developpement motion du jeu      | Octave Rayrole |
| Game Designer                    | Maxime Marsaud |
| UI/UX                            | Louis Vermeren |

---

## Lancer le jeu

Python 3.8+ suffit, aucune bibliothèque externe à installer.

```bash
cd the_last_garden_refactored
python main.py
```

---

## Structure du code

```
the_last_garden_refactored/
├── main.py                      # Lance la fenêtre et le moteur
├── core/
│   ├── constants.py             # Toutes les données : grille, plantes, ennemis, niveaux
│   └── engine.py                # Boucle de jeu, état global, logique de niveau
├── entities/
│   ├── defender.py              # Une plante posée sur la grille
│   ├── pollueur.py              # Un ennemi (déplacement, attaque, mort)
│   ├── projectile.py            # Les tirs
│   ├── sun_token.py             # Soleils à collecter
│   ├── slow_puddle.py           # Zones de ralentissement
│   └── explosion.py             # Effet visuel d'explosion
└── ui/screens/
    ├── menu_screen.py
    ├── game_screen.py           # HUD, grille, barre de plantes
    ├── shop_screen.py           # Écran entre les niveaux
    ├── victory_screen.py
    ├── defeat_screen.py
    └── encyclopedia_overlay.py  # Fiches écologiques des plantes et ennemis
```

**Règle simple pour s'y retrouver :**
- Tu veux changer une valeur (coût, vitesse, HP…) → `constants.py`
- Tu veux changer une règle du jeu → `engine.py`
- Tu veux changer le comportement d'une plante ou d'un ennemi → le fichier dans `entities/`
- Tu veux changer ce que le joueur voit → `ui/screens/`

---

## Plantes

| Plante | Coût | Rôle |
|--------|------|------|
| 🌻 Tournesol | 50 | Génère de l'énergie |
| 🌳 Chêne | 100 | Tir linéaire (glands) |
| 🌵 Cactus | 75 | Tir rapide |
| 🍄 Champignon | 50 | Explosion en zone |
| 🌊 Algue Marine | 125 | Ralentit les ennemis |
| 🌿 Lierre Mur | 50 | Bloqueur résistant |
| 🐝 Ruche Abeilles | 175 | Tir sur 3 lignes |
| ☀️ Panneau Solaire | 150 | Gros générateur d'énergie |

---

## Quelques constantes importantes

```python
WINDOW_W, WINDOW_H = 1200, 700
GRID_COLS, GRID_ROWS = 9, 5
CELL_W, CELL_H = 100, 90
GRID_X, GRID_Y = 212, 140
TICK_MS = 50          # boucle toutes les 50ms → 20 FPS
INITIAL_SUN = 150
GARDEN_HP_MAX = 500
```

Déplacement des ennemis : `déplacement = vitesse × dt / 50`  
Collisions : AABB (les rectangles se chevauchent sur X et Y simultanément)

---

## Dimension écologique

Chaque ennemi déclenche un message pédagogique basé sur un fait réel (ex : *"Un sac plastique met 450 ans à se décomposer"*). Une encyclopédie en jeu présente le lore écologique de chaque plante et ennemi. Les niveaux représentent trois écosystèmes menacés par la pollution humaine.