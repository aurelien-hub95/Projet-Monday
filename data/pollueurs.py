"""
Données de gameplay des pollueurs (ennemis).
Pour ajouter un ennemi : ajouter une entrée dans ce dictionnaire.
"""

POLLUEURS = {
    "plastique": {
        "label":  "🛢️ Sac Plastique",
        "emoji":  "🛢️",
        "hp":     100,
        "speed":  0.4,
        "damage": 10,
        "reward": 10,
        "color":  "#888888",
        "desc":   "Ennemi basique, avance lentement",
    },
    "dechet": {
        "label":  "🗑️ Déchet",
        "emoji":  "🗑️",
        "hp":     180,
        "speed":  0.3,
        "damage": 15,
        "reward": 15,
        "color":  "#995500",
        "desc":   "Résistant, se déplace lentement",
    },
    "fumee": {
        "label":  "🏭 Nuage Toxique",
        "emoji":  "🏭",
        "hp":     80,
        "speed":  0.7,
        "damage": 20,
        "reward": 20,
        "color":  "#666699",
        "desc":   "Rapide mais fragile",
    },
    "petrole": {
        "label":  "🛞 Baril Pétrole",
        "emoji":  "🛞",
        "hp":     350,
        "speed":  0.2,
        "damage": 30,
        "reward": 35,
        "color":  "#222222",
        "desc":   "Très résistant, lent",
    },
    "acide": {
        "label":  "☣️ Pluie Acide",
        "emoji":  "☣️",
        "hp":     120,
        "speed":  0.6,
        "damage": 25,
        "reward": 25,
        "color":  "#88bb00",
        "desc":   "Attaque toute la rangée",
    },
    "boss": {
        "label":  "💀 Méga-Pollueur",
        "emoji":  "💀",
        "hp":     800,
        "speed":  0.15,
        "damage": 50,
        "reward": 100,
        "color":  "#cc0000",
        "desc":   "Boss de fin de niveau !",
    },
}
