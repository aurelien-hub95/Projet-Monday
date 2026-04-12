"""
Définition des niveaux et de leurs vagues.
Pour ajouter un niveau : ajouter une entrée dans LEVELS.
"""

LEVELS = [
    {
        "name":      "Niveau 1 — La Forêt Menacée",
        "bg_color":  "#1a3a1a",
        "sun_bonus": 0,
        "waves": [
            ["plastique", "plastique", "dechet"],
            ["plastique", "plastique", "plastique", "dechet"],
            ["dechet", "fumee", "plastique", "plastique"],
        ],
    },
    {
        "name":      "Niveau 2 — La Rivière Polluée",
        "bg_color":  "#0a2a3a",
        "sun_bonus": 25,
        "waves": [
            ["plastique", "fumee", "dechet", "fumee"],
            ["petrole", "plastique", "fumee", "dechet"],
            ["petrole", "petrole", "fumee", "fumee", "dechet"],
        ],
    },
    {
        "name":      "Niveau 3 — La Ville Empoisonnée",
        "bg_color":  "#2a1a0a",
        "sun_bonus": 50,
        "waves": [
            ["fumee", "acide", "dechet", "petrole"],
            ["acide", "acide", "fumee", "petrole", "plastique"],
            ["petrole", "acide", "fumee", "dechet", "boss"],
        ],
    },
]
