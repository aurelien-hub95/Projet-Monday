"""
sprites.py – Fonctions de dessin pour plantes et ennemis (pygame).
Graphismes originaux conservés, noms mis à jour pour la fusion.
"""
import math
import pygame
from constants import CELL, DARK_GRAY, GRAY, WHITE, ICE_BLUE, PLANT_DATA


def draw_plant(surf, kind, cx, cy):
    """Dessine le sprite d'une plante centré en (cx, cy)."""
    d  = PLANT_DATA[kind]
    c  = d["col_main"]
    cd = d["col_dark"]

    if kind == "catapulte":
        pygame.draw.circle(surf, cd, (cx, cy+10), 28)
        pygame.draw.circle(surf, c,  (cx, cy+10), 24)
        pygame.draw.line(surf, (110,70,20), (cx-18,cy+8), (cx+6,cy-22), 5)
        pygame.draw.circle(surf, (210,90,40), (cx+6,cy-24), 9)
        for ang in [40,160,280]:
            r  = math.radians(ang)
            lx = cx+int(math.cos(r)*28); ly = cy+10+int(math.sin(r)*22)
            pygame.draw.ellipse(surf,(90,200,70),(lx-10,ly-6,20,12))

    elif kind in ("tournesol", "solaire"):
        if kind == "tournesol":
            for i in range(8):
                a = math.radians(i*45)
                pygame.draw.circle(surf,(255,180,0),(cx+int(math.cos(a)*22),cy+int(math.sin(a)*22)),9)
            pygame.draw.circle(surf,(150,75,0),(cx,cy),16)
            pygame.draw.circle(surf,(200,115,15),(cx,cy),12)
            pygame.draw.line(surf,(60,140,40),(cx,cy+16),(cx,cy+42),5)
            pygame.draw.ellipse(surf,(70,160,50),(cx-22,cy+22,18,10))
            pygame.draw.ellipse(surf,(70,160,50),(cx+4,cy+26,18,10))
        else:  # solaire – panneau solaire
            pygame.draw.rect(surf, cd, (cx-28, cy-22, 56, 40), border_radius=4)
            pygame.draw.rect(surf, c,  (cx-26, cy-20, 52, 36), border_radius=3)
            for row in range(3):
                for col in range(4):
                    pygame.draw.rect(surf, (255,230,0),
                        (cx-24+col*13, cy-18+row*11, 11, 9), border_radius=2)
            pygame.draw.line(surf,(140,110,0),(cx,cy+18),(cx,cy+36),4)
            pygame.draw.rect(surf,(100,80,0),(cx-14,cy+32,28,8),border_radius=3)

    elif kind == "cactus":
        pygame.draw.rect(surf,cd,(cx-10,cy-22,20,52),border_radius=6)
        pygame.draw.rect(surf,c,(cx-8,cy-20,16,48),border_radius=5)
        pygame.draw.rect(surf,c,(cx-28,cy-6,22,12),border_radius=4)
        pygame.draw.rect(surf,c,(cx-28,cy-20,12,16),border_radius=4)
        pygame.draw.rect(surf,c,(cx+6,cy,22,12),border_radius=4)
        pygame.draw.rect(surf,c,(cx+16,cy-14,12,16),border_radius=4)
        for sx,sy in [(-8,-24),(8,-24),(-13,-3),(13,-3),(-8,18),(8,18)]:
            pygame.draw.line(surf,WHITE,(cx+sx,cy+sy),(cx+sx,cy+sy-7),2)

    elif kind == "bombe":
        pygame.draw.circle(surf,cd,(cx,cy+5),26)
        pygame.draw.circle(surf,c,(cx,cy+5),22)
        pygame.draw.line(surf,(80,60,20),(cx,cy-18),(cx+8,cy-32),3)
        pygame.draw.circle(surf,(255,210,0),(cx+9,cy-34),5)
        pygame.draw.circle(surf,(255,100,0),(cx+9,cy-34),3)
        for ang in [0,120,240]:
            r=math.radians(ang); lx=cx+int(math.cos(r)*24); ly=cy+5+int(math.sin(r)*20)
            pygame.draw.ellipse(surf,(80,185,60),(lx-8,ly-5,16,10))

    elif kind == "champignon":
        # Chapeau
        pygame.draw.ellipse(surf, cd, (cx-28, cy-24, 56, 36))
        pygame.draw.ellipse(surf, c,  (cx-26, cy-22, 52, 32))
        # Points blancs
        for px2, py2 in [(-12,-14),(0,-18),(12,-14),(-6,-8),(8,-8)]:
            pygame.draw.circle(surf, WHITE, (cx+px2, cy+py2), 5)
        # Pied
        pygame.draw.ellipse(surf, (220,200,180), (cx-14, cy+8, 28, 22))
        pygame.draw.ellipse(surf, WHITE, (cx-12, cy+10, 24, 18))

    elif kind in ("lierre", "mur"):
        pygame.draw.rect(surf,cd,(cx-28,cy-32,56,64),border_radius=8)
        pygame.draw.rect(surf,c,(cx-26,cy-30,52,60),border_radius=7)
        for mx2,my2 in [(-14,-18),(6,-18),(-20,0),(10,0),(-14,18),(6,18)]:
            pygame.draw.circle(surf,(100,160,100),(cx+mx2,cy+my2),8)

    elif kind == "glacon":
        for ang in range(0,360,60):
            r=math.radians(ang); ex=cx+int(math.cos(r)*24); ey=cy+int(math.sin(r)*24)
            pygame.draw.line(surf,c,(cx,cy),(ex,ey),3)
            pygame.draw.circle(surf,c,(ex,ey),5)
        pygame.draw.circle(surf,(210,240,255),(cx,cy),12)
        pygame.draw.circle(surf,c,(cx,cy),9)

    elif kind == "algue":
        # Algue marine – vagues
        for i in range(3):
            ox = cx - 20 + i*20
            pygame.draw.arc(surf, c,
                (ox-12, cy-20, 24, 28), 0, math.pi, 4)
            pygame.draw.arc(surf, cd,
                (ox-10, cy+2, 20, 22), math.pi, 2*math.pi, 3)
        # Bulles
        for bx, by in [(cx-14, cy-28), (cx+4, cy-32), (cx+18, cy-26)]:
            pygame.draw.circle(surf, (180, 230, 255), (bx, by), 5)
            pygame.draw.circle(surf, WHITE, (bx, by), 5, 1)

    elif kind == "guerisseur":
        pygame.draw.circle(surf,c,(cx-9,cy-5),14)
        pygame.draw.circle(surf,c,(cx+9,cy-5),14)
        pygame.draw.polygon(surf,c,[(cx-22,cy-5),(cx,cy+18),(cx+22,cy-5)])
        pygame.draw.rect(surf,WHITE,(cx-4,cy-16,8,26),border_radius=3)
        pygame.draw.rect(surf,WHITE,(cx-12,cy-8,24,8),border_radius=3)

    elif kind == "chene":
        # Tronc
        pygame.draw.rect(surf, (101,67,33), (cx-8, cy+8, 16, 30), border_radius=3)
        # Feuillage (3 cercles)
        pygame.draw.circle(surf, cd, (cx, cy-10), 30)
        pygame.draw.circle(surf, c,  (cx-16, cy+4), 22)
        pygame.draw.circle(surf, c,  (cx+16, cy+4), 22)
        pygame.draw.circle(surf, (80,200,80), (cx, cy-18), 18)

    elif kind == "abeille":
        # Ruche hexagonale
        for ang in range(0, 360, 60):
            r = math.radians(ang)
            x1 = cx + int(math.cos(r)*22); y1 = cy + int(math.sin(r)*22)
            x2 = cx + int(math.cos(r+math.radians(60))*22)
            y2 = cy + int(math.sin(r+math.radians(60))*22)
            pygame.draw.line(surf, cd, (x1,y1), (x2,y2), 3)
        pygame.draw.circle(surf, c, (cx, cy), 18)
        pygame.draw.circle(surf, cd, (cx, cy), 18, 2)
        # Abeille
        pygame.draw.circle(surf, (255,210,0), (cx, cy), 10)
        pygame.draw.line(surf, DARK_GRAY, (cx-8, cy-2), (cx+8, cy-2), 3)
        pygame.draw.line(surf, DARK_GRAY, (cx-6, cy+3), (cx+6, cy+3), 2)


def draw_enemy(surf, shape, color, color2, cx, cy):
    """Dessine un ennemi centré en (cx, cy). Graphismes originaux conservés."""
    s = 33

    if shape == "trash":
        pts = [(cx-s,cy+s),(cx+s,cy+s),(cx+s-5,cy-s+8),(cx-s+5,cy-s+8)]
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, color2, pts, 2)
        pygame.draw.ellipse(surf, color2, (cx-9,cy-s-2,18,12))
        pygame.draw.line(surf, color2, (cx-s+5,cy-s+8),(cx-4,cy-s+2), 2)
        pygame.draw.line(surf, color2, (cx+s-5,cy-s+8),(cx+4,cy-s+2), 2)
        pygame.draw.line(surf,(210,60,20),(cx-10,cy-8),(cx+10,cy+8),3)
        pygame.draw.line(surf,(210,60,20),(cx+10,cy-8),(cx-10,cy+8),3)

    elif shape == "bottle":
        pygame.draw.ellipse(surf, color, (cx-s+4, cy+4, (s-4)*2, s))
        pygame.draw.rect(surf, color, (cx-s//2+2, cy-s+4, s-4, s+4))
        pygame.draw.rect(surf, color2, (cx-s//4+2, cy-s-8, s//2-4, 14), border_radius=3)
        pygame.draw.rect(surf,(220,245,220),(cx-s+10,cy+8,s*2-20,14),border_radius=2)
        pygame.draw.line(surf,(160,230,160),(cx-s//2+4,cy-s+8),(cx-s//2+4,cy+2),2)

    elif shape == "sun":
        for i in range(8):
            a1 = math.radians(i*45)
            a2 = math.radians(i*45+22)
            a3 = math.radians(i*45+44)
            x1=cx+int(math.cos(a1)*(s-2)); y1=cy+int(math.sin(a1)*(s-2))
            x2=cx+int(math.cos(a2)*(s+14)); y2=cy+int(math.sin(a2)*(s+14))
            x3=cx+int(math.cos(a3)*(s-2)); y3=cy+int(math.sin(a3)*(s-2))
            pygame.draw.polygon(surf,color2,[(x1,y1),(x2,y2),(x3,y3)])
        pygame.draw.circle(surf, color,  (cx,cy), s)
        pygame.draw.circle(surf, color2, (cx,cy), s-5)
        pygame.draw.circle(surf,(60,45,0),(cx-6,cy-5),5)
        pygame.draw.circle(surf,(60,45,0),(cx+6,cy-5),5)
        pygame.draw.line(surf,(60,45,0),(cx-7,cy+5),(cx+7,cy+5),3)
        pygame.draw.line(surf,(60,45,0),(cx-5,cy+5),(cx-3,cy+9),2)
        pygame.draw.line(surf,(60,45,0),(cx+5,cy+5),(cx+3,cy+9),2)

    elif shape == "coal":
        import random; rng = random.Random(42)
        pts = []
        for i in range(10):
            a = math.radians(i*36)
            r2 = s - 2 + rng.randint(-5,5)
            pts.append((cx+int(math.cos(a)*r2), cy+int(math.sin(a)*r2)))
        pygame.draw.polygon(surf, color, pts)
        pygame.draw.polygon(surf, color2, pts, 2)
        pygame.draw.line(surf,(120,115,135),(cx-8,cy-10),(cx+2,cy-4),3)
        pygame.draw.line(surf,(100,95,115),(cx+4,cy+4),(cx+10,cy+10),2)
        for ox,oy,r2 in [(0,-s-6,5),(3,-s-12,4),(-2,-s-18,3)]:
            sc = pygame.Surface((r2*2+1,r2*2+1),pygame.SRCALPHA)
            pygame.draw.circle(sc,(75,75,85,160),(r2,r2),r2)
            surf.blit(sc,(cx+ox-r2,cy+oy-r2))

    elif shape == "gas":
        parts = [(0,0,s+4),(-s+6,4,s-4),(s-6,4,s-4),(0,s-4,s-6),(0,-s+6,s-6)]
        for ox,oy,r2 in parts:
            sc = pygame.Surface((r2*2+1,r2*2+1),pygame.SRCALPHA)
            pygame.draw.circle(sc,(*color,200),(r2,r2),r2)
            surf.blit(sc,(cx+ox-r2,cy+oy-r2))
        pygame.draw.circle(surf,(30,100,15),(cx-8,cy-4),5)
        pygame.draw.circle(surf,(30,100,15),(cx+8,cy-4),5)
        pygame.draw.circle(surf,color2,(cx-8,cy-4),3)
        pygame.draw.circle(surf,color2,(cx+8,cy-4),3)
        pygame.draw.arc(surf,(30,100,15),
                        pygame.Rect(cx-8,cy+2,16,10),
                        math.pi,0,2)

    elif shape == "tire":
        pygame.draw.circle(surf, color,     (cx,cy), s+5)
        pygame.draw.circle(surf, color2,    (cx,cy), s+1)
        pygame.draw.circle(surf, DARK_GRAY, (cx,cy), s-7)
        pygame.draw.circle(surf, GRAY,      (cx,cy), s-13)
        for ang in range(0,360,60):
            r=math.radians(ang)
            pygame.draw.line(surf,DARK_GRAY,(cx,cy),
                             (cx+int(math.cos(r)*(s-7)),cy+int(math.sin(r)*(s-7))),3)
