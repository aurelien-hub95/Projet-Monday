import tkinter as tk
import random
import time
from core.constants import *


class EncyclopediaOverlay:


    def __init__(self, root, canvas, engine, from_menu=False):
        self.root = root
        self.canvas = canvas
        self.engine = engine
        self.from_menu = from_menu
        self._tab = "defenders"

        # Cadre overlay
        self._frame = tk.Frame(root, bg="#0a1a0a",
                                highlightbackground="#4a9e4a",
                                highlightthickness=3)
        self._frame.place(x=80, y=40, width=WINDOW_W - 160, height=WINDOW_H - 80)

        self._draw()

    def _draw(self):
        for w in self._frame.winfo_children():
            w.destroy()

        c = tk.Canvas(self._frame, bg="#0a1a0a", highlightthickness=0)
        c.pack(side="left", fill="both", expand=True)

        # Titre
        c.create_text(510, 30, text="📖 Encyclopédie Écologique",
                       font=("Arial", 22, "bold"), fill=C_VICTORY)

        # Onglets
        tab_colors = {
            "defenders": "#2a6a2a" if self._tab == "defenders" else "#1a3a1a",
            "enemies":   "#6a2a2a" if self._tab == "enemies"   else "#3a1a1a",
        }
        btn_d = c.create_rectangle(150, 60, 450, 95,
                                    fill=tab_colors["defenders"],
                                    outline="#4a9e4a", width=2)
        txt_d = c.create_text(300, 77, text="🌱 Plantes Défenseures",
                               font=("Arial", 12, "bold"), fill="white")
        btn_e = c.create_rectangle(470, 60, 770, 95,
                                    fill=tab_colors["enemies"],
                                    outline="#cc4444", width=2)
        txt_e = c.create_text(620, 77, text="♻️ Déchets Ennemis",
                               font=("Arial", 12, "bold"), fill="white")

        for item in (btn_d, txt_d):
            c.tag_bind(item, "<Button-1>", lambda e: self._switch_tab("defenders"))
        for item in (btn_e, txt_e):
            c.tag_bind(item, "<Button-1>", lambda e: self._switch_tab("enemies"))

        # Bouton fermer
        close_r = c.create_rectangle(880, 60, 1000, 95,
                                      fill="#3a1a1a", outline="#cc4444", width=2)
        close_t = c.create_text(940, 77, text="✖ Fermer",
                                  font=("Arial", 12, "bold"), fill="#ff6666")
        for item in (close_r, close_t):
            c.tag_bind(item, "<Button-1>", lambda e: self._close())

        # Niveau débloqué
        unlocked = max(getattr(self.engine, "high_level", 0), self.engine.level_index)
        c.create_text(510, 108,
                       text=f"Niveaux atteints : {unlocked + 1}/3  —  Complétez des niveaux pour débloquer plus d'entrées !",
                       font=("Arial", 10, "italic"), fill=C_TEXT_DIM)

        # Contenu selon onglet
        y = 130
        if self._tab == "defenders":
            for key, data in DEFENDERS.items():
                locked = data.get("unlock_level", 0) > unlocked
                y = self._draw_entry(c, y,
                                      emoji=data["emoji"],
                                      name=data["label"],
                                      desc=data.get("lore", data["desc"]),
                                      extra=self._build_defender_extra(data),
                                      locked=locked,
                                      color="#1a3a1a",
                                      border="#2a6a2a")
        else:
            for key, data in POLLUEURS.items():
                locked = data.get("unlock_level", 0) > unlocked
                y = self._draw_entry(c, y,
                                      emoji=data["emoji"],
                                      name=data["label"],
                                      desc=data.get("eco_message", data["desc"]),
                                      extra=f"HP : {data['hp']}  |  Dégâts : {data['damage']}  |  Récompense : {data['reward']} pts",
                                      locked=locked,
                                      color="#2a1a1a",
                                      border="#6a2a2a")

        c.configure(scrollregion=(0, 0, 1020, max(y + 20, 620)))

        # Scrollbar + scroll molette
        sb = tk.Scrollbar(self._frame, orient="vertical", command=c.yview)
        sb.pack(side="right", fill="y")
        c.configure(yscrollcommand=sb.set)
        # ← CORRECTION : scroll à la molette souris
        c.bind("<MouseWheel>", lambda e: c.yview_scroll(int(-1*(e.delta/120)), "units"))
        c.bind("<Button-4>", lambda e: c.yview_scroll(-1, "units"))   # Linux
        c.bind("<Button-5>", lambda e: c.yview_scroll(1, "units"))    # Linux

    def _draw_entry(self, c, y, emoji, name, desc, extra, locked, color, border):
        h = 90
        if locked:
            c.create_rectangle(30, y, 990, y + h,
                                fill="#111111", outline="#333333", width=2)
            c.create_text(510, y + h // 2,
                           text="🔒 Entrée verrouillée — Progressez pour la débloquer",
                           font=("Arial", 13, "italic"), fill="#555555")
        else:
            c.create_rectangle(30, y, 990, y + h,
                                fill=color, outline=border, width=2)
            c.create_text(75, y + h // 2, text=emoji,
                           font=("Arial", 30))
            c.create_text(130, y + 18, text=name,
                           font=("Arial", 13, "bold"), fill=C_TEXT, anchor="w")
            c.create_text(130, y + 42, text=desc,
                           font=("Arial", 10), fill="#aaddaa", anchor="w",
                           width=820)
            c.create_text(130, y + 70, text=extra,
                           font=("Arial", 9, "italic"), fill=C_TEXT_DIM, anchor="w")
        return y + h + 8

    def _build_defender_extra(self, data):
        parts = [
            f"Coût : {data['cost']} ☀️",
            f"HP : {data['hp']}",
        ]
        action = data.get("action")
        val = data.get("action_val", 0)
        cd = data.get("cooldown", 0) / 1000

        if action == "sun":
            parts.append(f"Production : +{val} ☀️ / {cd:.1f}s")
        elif action in ("shoot", "shoot_multi"):
            parts.append(f"Dégâts : {val}  |  Cadence : {cd:.1f}s")
        elif action == "explode":
            parts.append(f"Dégâts explosion : {val}  |  Portée : {data['range']}px")
        elif action == "slow":
            parts.append(f"Ralentissement : {int(val * 100)}%  |  Durée : 3s")
        elif action == "block":
            parts.append("Bloque les ennemis — pas de dégâts")

        return "  |  ".join(parts)

    def _switch_tab(self, tab):  # ← déjà existant, juste pour repère
        self._tab = tab
        self._draw()

    def _close(self):
        self._frame.destroy()



