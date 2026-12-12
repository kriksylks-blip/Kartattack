# Arche de départ : deux gros rondins cerclés, poutre en travers, banderole à damier qui ondule, fanions.
# Largeur 32 m (piste 23 m + marge), hauteur ~16 m. Centre au sol au milieu de la piste ; la piste passe selon Y.
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deco_kit as K
from deco_kit import box, cyl, sphere, between, poly, mesh, mat, pennants
from mathutils import Vector

K.LINE = 0.09
WOOD = [mat("Bois1", "8a5530"), mat("Bois2", "7b4a2a"), mat("Bois3", "9a6238")]
DARK = mat("BoisSombre", "5a3420")
IRON = mat("Fer", "3d3a3a")
ROPE = mat("CordeEpaisse", "c9a66b")
STONE = [mat("Pierre1", "9a958c"), mat("Pierre2", "b0aaa0"), mat("Pierre3", "86817a")]
WHITE = mat("Damier", "f4f1ea")
BLACK = mat("DamierNoir", "222226")
RED = mat("Drapeau", "e0342c")

PX, PH, PR = 13.6, 15.0, 1.15        # position, hauteur, rayon des poteaux


def log_post(x):
    # fût du rondin : 14 pans légèrement irréguliers (écorce), bout arrondi
    random.seed(int(x * 10))
    verts, faces, n, rings = [], [], 14, 7
    for k in range(rings + 1):
        z = PH * k / rings
        for i in range(n):
            a = 2 * math.pi * i / n
            r = PR * (1 - 0.06 * k / rings) * (1 + random.uniform(-0.04, 0.04))
            verts.append((x + math.cos(a) * r, math.sin(a) * r, z))
    for k in range(rings):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            faces.append([a, b, b + n, a + n])
    faces.append(list(range(n))[::-1])
    mesh(verts, faces, WOOD[0], smooth=True)
    sphere(PR * 0.94, (x, 0, PH), WOOD[2], sc=(1, 1, 0.45))
    # cernes du bout et rainures d'écorce (baguettes sombres verticales)
    for i in range(7):
        a = 2 * math.pi * (i + 0.3) / 7
        r = PR * 0.98
        between((x + math.cos(a) * r, math.sin(a) * r, 0.8), (x + math.cos(a) * r * 0.95, math.sin(a) * r * 0.95,
                 PH - 0.6), 0.05, DARK, verts=5, line=0)
    # cerclages de fer et de corde
    for z, m, t in ((2.2, IRON, 0.14), (7.5, ROPE, 0.22), (12.6, IRON, 0.14)):
        cyl(PR * 1.04 + 0.02, t * 2.6, (x, 0, z), m, verts=20, bevel=0.03)
    # socle de pierres
    for i in range(9):
        a = 2 * math.pi * i / 9 + random.uniform(-0.2, 0.2)
        d = PR + 0.45
        s = random.uniform(0.55, 0.85)
        box((s * 1.3, s, s * 0.8), (x + math.cos(a) * d, math.sin(a) * d, s * 0.35), random.choice(STONE),
            rot=(0, 0, a + random.uniform(-0.3, 0.3)), bevel=0.12)
    # petit drapeau rouge au sommet
    between((x, 0, PH + 0.3), (x, 0, PH + 4.2), 0.08, DARK, verts=8)
    sphere(0.16, (x, 0, PH + 4.3), mat("Laiton", "e0b040"))
    sgn = -1 if x > 0 else 1
    flag = [(x, 0, PH + 4.0), (x + sgn * 2.4, 0.15, PH + 3.4), (x, 0, PH + 2.8)]
    poly(flag, RED, thick=0.05, line=0.04)


for sx in (-1, 1):
    log_post(sx * PX)
# poutre en travers : un rondin couché, posé sur les poteaux, dépasse un peu
between((-PX - 1.6, 0, PH - 0.9), (PX + 1.6, 0, PH - 0.9), 0.75, WOOD[1], verts=14)
for sx in (-1, 1):
    cyl(0.72, 0.1, (sx * (PX + 1.62), 0, PH - 0.9), WOOD[2], rot=(0, math.pi / 2, 0), verts=14, line=0.04)
    # jambe de force en diagonale
    between((sx * (PX - 0.9), 0, PH - 4.6), (sx * (PX - 4.2), 0, PH - 1.2), 0.32, WOOD[2], verts=10)

# banderole à damier : 18 x 3 cases, ondule doucement (vent) et creuse un peu au milieu
X0, X1, Z1, ROWS, COLS = -10.8, 10.8, PH - 2.2, 3, 18
CELL = (X1 - X0) / COLS
ZH = CELL * ROWS


def bpos(u, v):          # u 0..1 le long, v 0..1 de haut en bas
    x = X0 + (X1 - X0) * u
    z = Z1 - ZH * v - 0.7 * 4 * u * (1 - u) * (0.3 + 0.7 * v)
    y = 0.35 * math.sin(u * math.pi * 3.0 + v * 0.8) * (0.4 + 0.6 * v)
    return (x, y, z)


SUB = 3
for c in range(COLS):
    for r in range(ROWS):
        vs, fs = [], []
        for i in range(SUB + 1):
            for j in range(SUB + 1):
                vs.append(bpos((c + i / SUB) / COLS, (r + j / SUB) / ROWS))
        for i in range(SUB):
            for j in range(SUB):
                a = i * (SUB + 1) + j
                fs.append([a, a + SUB + 1, a + SUB + 2, a + 1])
        mesh(vs, fs, WHITE if (c + r) % 2 == 0 else BLACK, thick=0.06, line=0, smooth=True)
# ourlet rouge en haut et en bas, cordes qui pendent de la poutre
for v, nm in ((0.0, "haut"), (1.0, "bas")):
    pts = [Vector(bpos(u / 40, v)) + Vector((0, 0, 0.12 if v == 0 else -0.12)) for u in range(41)]
    for i in range(40):
        between(pts[i], pts[i + 1], 0.13, RED, verts=8, line=0.03)
for u in (0.0, 0.25, 0.5, 0.75, 1.0):
    top = Vector(bpos(u, 0))
    between(top, (top.x, 0, PH - 1.5), 0.06, ROPE, verts=6, line=0.02)
    # bords de la banderole tenus aux poteaux
for sx, u in ((-1, 0.0), (1, 1.0)):
    for v in (0.0, 1.0):
        p = Vector(bpos(u, v))
        between(p, (sx * (PX - PR), 0, p.z + 0.4), 0.06, ROPE, verts=6, line=0.02)
# guirlandes de fanions sous la banderole et en diagonale des poteaux
pennants((-PX + PR, 0.3, PH - 7.2), (PX - PR, 0.3, PH - 7.2), 1.8, size=0.9, gap=1.1)
pennants((-PX + PR, -0.2, PH - 1.0), (PX - PR, -0.2, PH - 1.0), 0.6, size=0.7, gap=1.1)

K.export("arch", views=(0, 30, 75), target=(0, 0, 7.5), dist=55, lens=40, elev=8)
