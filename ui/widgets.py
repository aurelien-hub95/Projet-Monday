"""
Widgets tkinter réutilisables partagés entre les écrans.
Chaque fonction retourne les IDs canvas créés pour pouvoir les effacer si besoin.
"""

from core.constants import C_TEXT


def make_button(canvas, x, y, text, color, command,
                width=300, height=50, text_color="white",
                font=("Arial", 14, "bold"), hover_color="#55aa55"):
    """
    Bouton rectangulaire centré sur (x, y).
    Retourne (rect_id, text_id).
    """
    hw, hh = width // 2, height // 2
    rect = canvas.create_rectangle(
        x - hw, y - hh, x + hw, y + hh,
        fill=color, outline="#aaffaa", width=2
    )
    label = canvas.create_text(x, y, text=text, font=font, fill=text_color)

    for item in (rect, label):
        canvas.tag_bind(item, "<Button-1>", lambda e: command())
        canvas.tag_bind(item, "<Enter>",
                        lambda e, r=rect: canvas.itemconfig(r, fill=hover_color))
        canvas.tag_bind(item, "<Leave>",
                        lambda e, r=rect, c=color: canvas.itemconfig(r, fill=c))

    return rect, label


def make_defender_card(canvas, engine, dtype, data, x, y, on_click):
    """
    Carte de défenseur dans la sidebar.
    Retourne la liste des IDs canvas créés.
    """
    tag = f"card_{dtype}"
    selected   = engine.selected_defender == dtype
    affordable = engine.sun >= data["cost"]

    bg     = "#3a7a3a" if selected else "#224422"
    border = "#4a9e4a" if selected else ("#2a5a2a" if affordable else "#444444")
    tcol   = "#e8f5e8" if affordable else "#666666"
    ccol   = "#ffd700" if affordable else "#886600"

    ids = []
    ids.append(canvas.create_rectangle(
        x - 85, y, x + 85, y + 95,
        fill=bg, outline=border, width=2, tags=tag
    ))
    ids.append(canvas.create_text(
        x - 50, y + 28, text=data["emoji"],
        font=("Arial", 28), tags=tag
    ))
    ids.append(canvas.create_text(
        x + 10, y + 12, text=data["label"].split(" ", 1)[-1],
        font=("Arial", 9, "bold"), fill=tcol, anchor="w", tags=tag
    ))
    ids.append(canvas.create_text(
        x + 10, y + 30, text=data["desc"],
        font=("Arial", 8), fill="#8ab88a", anchor="w", width=90, tags=tag
    ))
    ids.append(canvas.create_text(
        x + 10, y + 58, text=f"☀️ {data['cost']}",
        font=("Arial", 10, "bold"), fill=ccol, anchor="w", tags=tag
    ))
    ids.append(canvas.create_text(
        x + 60, y + 58, text=f"❤️ {data['hp']}",
        font=("Arial", 9), fill="#aa4444", anchor="w", tags=tag
    ))

    rect_id = ids[0]
    for cid in ids:
        canvas.tag_bind(cid, "<Button-1>", lambda e, d=dtype: on_click(d))
        canvas.tag_bind(cid, "<Enter>",
                        lambda e, r=rect_id: canvas.itemconfig(r, fill="#2a5a2a"))
        canvas.tag_bind(cid, "<Leave>",
                        lambda e, r=rect_id, b=bg: canvas.itemconfig(r, fill=b))

    return ids
