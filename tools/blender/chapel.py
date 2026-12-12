# Chapelle de campagne : nef blanchie à la chaux, pignon en façade (porte cintrée, oculus), toit de bardeaux sombres,
# contreforts, clocher carré à gauche avec abat-sons et bulbe vert surmonté d'une croix dorée. Hauteur totale 17,2 m.
# Façade vers -Y (= +Z dans Three.js).
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deco_kit as K
from deco_kit import box, cyl, sphere, between, poly, mesh, mat

K.LINE = 0.06
random.seed(3)
LIME = mat("Chaux", "f3efe4")
STONE = mat("PierreTaille", "c3baa8")
STONE2 = mat("Pierre2", "a39d92")
SHING = mat("Bardeau", "4e4038")
SHING2 = mat("Bardeau2", "5e4e44")
WOOD = mat("PorteChene", "7a4a28")
WOODD = mat("BoisSombre", "4e3222")
GLASS = mat("Vitrail", "3a5a8a")
GLASS2 = mat("Vitrail2", "8a3a4a")
COPPER = mat("Cuivre", "4f9a78")
COPPER2 = mat("Cuivre2", "3f826a")
GOLD = mat("Or", "e8b840")
IRON = mat("Fer", "2c2a2a")
LEAF = mat("Feuille", "3f8a3a")

W, L, HW, RH = 7.0, 11.0, 6.0, 4.2          # nef : largeur (X), longueur (Y), murs, hauteur du toit
X0 = 0.8                                     # nef décalée à droite, clocher à gauche
TX, TS, TH = X0 - W / 2 - 1.5, 3.4, 12.0     # clocher : centre X, côté, hauteur du fût
TY = -L / 2 + TS / 2 + 0.4
FY = -L / 2                                  # plan de la façade


def lathe(prof, center, m, seg=16, line=None, smooth=True):
    vs, fs = [], []
    for (r, z) in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            vs.append((center[0] + r * math.cos(a), center[1] + r * math.sin(a), center[2] + z))
    for i in range(len(prof) - 1):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            fs.append([a, b, b + seg, a + seg])
    return mesh(vs, fs, m, line=line, smooth=smooth)


def arch_pts(cx, z0, w, h, n=10):
    pts = [(cx - w / 2, z0), (cx + w / 2, z0)]
    for j in range(n + 1):
        a = math.pi * j / n
        pts.append((cx + math.cos(a) * w / 2, z0 + h - w / 2 + math.sin(a) * w / 2))
    return pts


def front_poly(pts, y, m, thick=0.12, line=None):
    return poly([(u, y, z) for u, z in pts], m, thick=thick, line=line)


def side_poly(pts, x, m, thick=0.12, line=None):
    return poly([(x, u, z) for u, z in pts], m, thick=thick, line=line)


# ------------------------------------------------------------------ nef
box((W, L, HW), (X0, 0, HW / 2), LIME)
box((W + 0.4, L + 0.4, 0.6), (X0, 0, 0.3), STONE2, line=0.04)
mesh([(X0 - W / 2, FY, HW), (X0 + W / 2, FY, HW), (X0, FY, HW + RH - 0.1)], [[0, 1, 2]], LIME, thick=0.2)
mesh([(X0 - W / 2, -FY, HW), (X0 + W / 2, -FY, HW), (X0, -FY, HW + RH - 0.1)], [[0, 1, 2]], LIME, thick=0.2)
# chaînages d'angle
for sx in (-1, 1):
    for sy in (-1, 1):
        for k in range(7):
            lg = k % 2 == 0
            x = X0 + sx * (W / 2 - (0.45 if lg else 0.3))
            box((0.9 if lg else 0.6, 0.12, 0.55), (x, sy * (L / 2 + 0.03), 0.95 + k * 0.72), STONE, line=0.025)
            box((0.12, 0.9 if not lg else 0.6, 0.55), (X0 + sx * (W / 2 + 0.03), sy * (L / 2 - 0.4), 0.95 + k * 0.72),
                STONE, line=0.025)
# toit (faîtage le long de Y, pignon en façade)
OV, OG = 0.6, 0.7
slope = math.atan2(RH, W / 2)
for s in (-1, 1):
    x0, x1 = X0 + s * (W / 2 + OV), X0
    z0, z1 = HW - RH * OV / (W / 2), HW + RH
    mesh([(x0, -L / 2 - OG, z0), (x0, L / 2 + OG, z0), (x1, L / 2 + OG, z1), (x1, -L / 2 - OG, z1)], [[0, 1, 2, 3]],
         SHING, thick=0.25)
    sl = math.hypot(W / 2 + OV, RH * (1 + OV / (W / 2)))
    n = 7
    for k in range(n):
        t = (k + 0.5) / n
        box((sl / n * 1.12, L + 2 * OG + 0.05, 0.13), (x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t + 0.19),
            SHING2 if k % 2 else SHING, rot=(0, s * slope + 0.07 * s, 0), line=0.035)
    between((X0 + s * (W / 2 + OV - 0.1), FY - OG + 0.1, z0 + 0.05), (X0, FY - OG + 0.1, z1 + 0.15), 0.14, WOODD,
            verts=6, line=0.03)
between((X0, -L / 2 - OG - 0.1, HW + RH + 0.22), (X0, L / 2 + OG + 0.1, HW + RH + 0.22), 0.22, SHING2, verts=8,
        line=0.04)
# croix de faîtage sur le pignon
between((X0, FY - OG, HW + RH + 0.2), (X0, FY - OG, HW + RH + 1.4), 0.07, IRON, verts=6, line=0.015)
between((X0 - 0.4, FY - OG, HW + RH + 1.0), (X0 + 0.4, FY - OG, HW + RH + 1.0), 0.06, IRON, verts=6, line=0.015)
# porte cintrée, encadrement de pierre, marches
front_poly(arch_pts(X0, 0.6, 1.8, 3.2, 12), FY - 0.06, WOOD, thick=0.12, line=0.035)
for k in range(1, 4):
    box((0.05, 0.04, 2.5), (X0 - 0.9 + k * 0.45, FY - 0.13, 1.85), WOODD, line=0)
for zz in (1.2, 2.6):
    box((1.3, 0.05, 0.1), (X0 - 0.15, FY - 0.14, zz), IRON, line=0)
sphere(0.08, (X0 + 0.55, FY - 0.18, 1.7), GOLD, seg=6, line=0)
for j in range(11):
    a = math.pi * j / 10
    box((0.45, 0.24, 0.45), (X0 + math.cos(a) * 1.15, FY - 0.1, 0.6 + 3.2 - 0.9 + math.sin(a) * 1.15),
        STONE if j != 5 else STONE2, rot=(0, -a + math.pi / 2, 0), line=0.03)
for s in (-1, 1):
    for k in range(3):
        box((0.45, 0.24, 0.75), (X0 + s * 1.15, FY - 0.1, 0.98 + k * 0.78), STONE, line=0.03)
for k in range(3):
    box((3.2 - k * 0.5, 0.6, 0.2), (X0, FY - 0.9 + k * 0.3, 0.1 + k * 0.2), STONE2, line=0.03)
# oculus
cyl(0.85, 0.2, (X0, FY - 0.05, 7.6), STONE, rot=(math.pi / 2, 0, 0), verts=20, line=0.035)
cyl(0.62, 0.24, (X0, FY - 0.07, 7.6), GLASS, rot=(math.pi / 2, 0, 0), verts=20, line=0)
for k in range(4):
    a = k * math.pi / 4
    box((1.24, 0.1, 0.08), (X0, FY - 0.2, 7.6), STONE, rot=(0, a, 0), line=0)
# contreforts et baies latérales en plein cintre
for sx in (-1, 1):
    xw = X0 + sx * W / 2
    for y in (-2.2, 2.2):
        box((0.9, 0.8, 3.6), (xw + sx * 0.45, y, 1.8), STONE2, line=0.035)
        box((0.7, 0.8, 1.4), (xw + sx * 0.35, y, 4.2), STONE2, rot=(0, -sx * 0.35, 0), line=0.035)
    for y in (0.0, -4.0 if sx > 0 else 4.0, 4.0 if sx > 0 else None):
        if y is None:
            continue
        side_poly(arch_pts(y, 2.3, 1.1, 2.8, 8), xw + sx * 0.06, GLASS if y else GLASS2, thick=0.1, line=0)
        for j in range(9):
            a = math.pi * j / 8
            box((0.12, 0.3, 0.3), (xw + sx * 0.08, y + math.cos(a) * 0.7, 2.3 + 2.8 - 0.55 + math.sin(a) * 0.7), STONE,
                line=0.02)
        box((0.4, 1.6, 0.14), (xw + sx * 0.15, y, 2.25), STONE, line=0.025)
        box((0.12, 0.06, 2.5), (xw + sx * 0.1, y, 3.5), IRON, line=0)

# ------------------------------------------------------------------ clocher
box((TS, TS, TH), (TX, TY, TH / 2), LIME)
box((TS + 0.4, TS + 0.4, 0.6), (TX, TY, 0.3), STONE2, line=0.04)
for z in (6.5, TH - 0.1):
    box((TS + 0.35, TS + 0.35, 0.3), (TX, TY, z), STONE, line=0.035)
for sx in (-1, 1):
    for sy in (-1, 1):
        for k in range(10):
            lg = k % 2 == 0
            box((0.75 if lg else 0.5, 0.12, 0.55), (TX + sx * (TS / 2 - (0.38 if lg else 0.25)), TY + sy * (TS / 2 + 0.03),
                                                     0.95 + k * 1.0), STONE, line=0.025)
            box((0.12, 0.5 if lg else 0.75, 0.55), (TX + sx * (TS / 2 + 0.03), TY + sy * (TS / 2 - (0.25 if lg else 0.38)),
                                                    0.95 + k * 1.0), STONE, line=0.025)
# abat-sons cintrés sur les 4 faces, cloche
for (nx, ny) in ((0, -1), (0, 1), (-1, 0), (1, 0)):
    for k, zb in enumerate((8.4,)):
        pts = arch_pts(0, zb, 1.3, 2.3, 8)
        if nx == 0:
            poly([(TX + u, TY + ny * (TS / 2 + 0.05), z) for u, z in pts], mat("Ombre", "2a2422"), thick=0.08, line=0)
            for j in range(4):
                box((1.2, 0.08, 0.12), (TX, TY + ny * (TS / 2 + 0.12), zb + 0.35 + j * 0.42), WOODD,
                    rot=(ny * 0.5, 0, 0), line=0.015)
        else:
            poly([(TX + nx * (TS / 2 + 0.05), TY + u, z) for u, z in pts], mat("Ombre", "2a2422"), thick=0.08, line=0)
            for j in range(4):
                box((0.08, 1.2, 0.12), (TX + nx * (TS / 2 + 0.12), TY, zb + 0.35 + j * 0.42), WOODD,
                    rot=(0, -nx * 0.5, 0), line=0.015)
# horloge sur la face avant, sous les abat-sons
cyl(0.7, 0.14, (TX, TY - TS / 2 - 0.06, 7.4), mat("Cadran", "f6f0dc"), rot=(math.pi / 2, 0, 0), verts=20, line=0.03)
for k in range(12):
    a = k * math.pi / 6
    box((0.06, 0.04, 0.14), (TX + math.cos(a) * 0.55, TY - TS / 2 - 0.15, 7.4 + math.sin(a) * 0.55), IRON,
        rot=(0, -a + math.pi / 2, 0), line=0)
box((0.07, 0.04, 0.45), (TX, TY - TS / 2 - 0.17, 7.58), IRON, line=0)
box((0.38, 0.04, 0.06), (TX + 0.16, TY - TS / 2 - 0.17, 7.4), IRON, line=0)
# petite fenêtre et porte latérale du clocher
poly([(TX + u, TY - TS / 2 - 0.05, z) for u, z in arch_pts(0, 3.6, 0.6, 1.2, 6)], GLASS, thick=0.08, line=0.02)
# bulbe : base octogonale, bulbe, lanternon, flèche
lathe([(TS / 2 + 0.2, 0), (TS / 2 + 0.2, 0.4), (TS / 2 - 0.2, 0.55)], (TX, TY, TH), COPPER2, seg=8, smooth=False,
      line=0.04)
prof = []
for j in range(13):
    t = j / 12
    z = 0.5 + t * 2.6
    r = (TS / 2 - 0.15) * (0.75 + 0.55 * math.sin(math.pi * min(1, t * 1.25))) * (1 - t) ** 0.6 + 0.12
    prof.append((r, z))
lathe(prof, (TX, TY, TH), COPPER, seg=16, line=0.045)
for k in range(8):                                      # côtes du bulbe
    a = 2 * math.pi * k / 8
    pts = [(TX + (r + 0.02) * math.cos(a), TY + (r + 0.02) * math.sin(a), TH + z) for r, z in prof[1:-1]]
    for i in range(len(pts) - 1):
        between(pts[i], pts[i + 1], 0.06, COPPER2, verts=4, line=0)
cyl(0.18, 0.5, (TX, TY, TH + 3.25), COPPER2, verts=8, line=0.025)
sphere(0.22, (TX, TY, TH + 3.6), GOLD, seg=10, line=0.025)
between((TX, TY, TH + 3.6), (TX, TY, TH + 5.2), 0.06, GOLD, verts=6, line=0.015)
between((TX - 0.45, TY, TH + 4.75), (TX + 0.45, TY, TH + 4.75), 0.055, GOLD, verts=6, line=0.015)

# ------------------------------------------------------------------ abords : buissons, banc, petit muret
for (x, y, r) in ((X0 + 2.8, FY - 1.2, 0.8), (X0 - 2.5, FY - 1.0, 0.7), (X0 + W / 2 + 1.6, 3.0, 1.0),
                  (TX - 1.2, TY + 3.0, 0.9)):
    for k in range(4):
        sphere(r * random.uniform(0.6, 1.0), (x + random.uniform(-0.6, 0.6), y + random.uniform(-0.4, 0.4),
                                              r * 0.6 + random.uniform(0, 0.4)), LEAF, seg=8, line=0.03)
box((1.8, 0.45, 0.1), (X0 + 4.6, FY + 2.0, 0.5), mat("Banc", "8a5a34"), rot=(0, 0, math.pi / 2), line=0.03)
for k in (-0.75, 0.75):
    box((0.45, 0.1, 0.5), (X0 + 4.6, FY + 2.0 + k, 0.25), WOODD, line=0.02)

K.export("chapel", views=(0, 35, 140), target=(0, 0, 7.5), dist=45, lens=40, elev=8)
