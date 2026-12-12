# Portail du tunnel : mur de pierres taillées percé d'une grande arche en anse de panier (claveaux, clé de voûte),
# couche de terre et colline d'herbe au sommet avec rochers, buissons et sapins (d'après l'ancienne image).
# Dimensions de la façade du jeu : 92 m de large ; ouverture : demi-ellipse de 28,6 m x 21,2 m centrée en (0, 0).
# Face avant au plan y = 0, tournée vers -Y (= +Z dans Three.js), épaisseur vers +Y (dans la colline).
# Les tunnels du train réutilisent le même modèle réduit (ouverture de 13 m).
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deco_kit as K
from deco_kit import box, cyl, sphere, between, poly, mesh, mat
from mathutils import Vector

K.LINE = 0.16
random.seed(9)
RX, RY = 28.6, 21.2
MORTAR = mat("Mortier", "6f675e")
STONES = [mat("Pierre1", "b4ab9c"), mat("Pierre2", "a39a8c"), mat("Pierre3", "c2b9a8"), mat("Pierre4", "958d82")]
VOUS = [mat("Claveau1", "c9c0ae"), mat("Claveau2", "b8af9e")]
EARTH = mat("Terre", "7a5634")
GRASS = mat("Herbe", "6fae3e")
GRASS2 = mat("Herbe2", "5e9a34")
ROCK = [mat("Rocher1", "9a958c"), mat("Rocher2", "86817a")]
LEAF = [mat("Buisson1", "3f8a3a"), mat("Buisson2", "4f9a3e")]
PINE = mat("Sapin", "2f6e3a")
TRUNK = mat("Tronc", "5a3a26")
OUT = [(-46, 0), (-46, 8), (-41, 16), (-34, 25.5), (-25, 33), (-13, 37.5), (0, 38.8)]
OUT = OUT + [(-x, z) for x, z in reversed(OUT[:-1])]


def ray_out(a):
    d = (math.cos(a), math.sin(a))
    best = None
    for (x0, z0), (x1, z1) in zip(OUT, OUT[1:]):
        ex, ez = x1 - x0, z1 - z0
        den = d[0] * ez - d[1] * ex
        if abs(den) < 1e-9:
            continue
        t = (x0 * ez - z0 * ex) / den
        s = (x0 * d[1] - z0 * d[0]) / den
        if t > 0 and -1e-6 <= s <= 1 + 1e-6 and (best is None or t < best):
            best = t
    return (d[0] * best, d[1] * best)


def inside_out(x, z, m=0.0):
    """Le point est-il sous le profil extérieur (avec une marge m) ?"""
    if abs(x) > 46 - m or z < 0:
        return False
    for (x0, z0), (x1, z1) in zip(OUT, OUT[1:]):
        if x0 <= x <= x1 or x1 <= x <= x0:
            if x1 == x0:
                continue
            zt = z0 + (z1 - z0) * (x - x0) / (x1 - x0)
            return z < zt - m
    return False


# mur : bande entre l'arche et le profil extérieur
NA = 56
vs, fs = [], []
for k in range(NA + 1):
    a = math.pi * k / NA
    ox, oz = ray_out(a)
    vs.append((RX * math.cos(a), 1.6, RY * math.sin(a)))
    vs.append((ox, 1.6, oz))
for k in range(NA):
    fs.append([2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2])
mesh(vs, fs, MORTAR, thick=3.2, line=0.12)

# claveaux et clé de voûte
NV = 25
for k in range(NV):
    a0, a1 = math.pi * (k + 0.06) / NV, math.pi * (k + 0.94) / NV
    ext = 4.4 if k == NV // 2 else (3.4 if k % 2 else 3.0)
    pts = [(RX * math.cos(a0), RY * math.sin(a0)), ((RX + ext) * math.cos(a0), (RY + ext) * math.sin(a0)),
           ((RX + ext) * math.cos(a1), (RY + ext) * math.sin(a1)), (RX * math.cos(a1), RY * math.sin(a1))]
    poly([(x, -0.45, z) for x, z in pts], VOUS[k % 2] if k != NV // 2 else STONES[2], thick=1.0, line=0.12)
# pierres d'imposte (pieds de l'arche)
for s in (-1, 1):
    for j in range(3):
        box((3.6, 1.0, 1.5), (s * (RX + 1.8), -0.4, 0.75 + j * 1.62), VOUS[j % 2], line=0.12)

# appareil de pierres taillées
z = 0.2
row = 0
while z < 40:
    hgt = random.uniform(1.4, 1.9)
    x = -46 + (row % 2) * 1.4
    while x < 46:
        ln = random.uniform(2.4, 4.3)
        cx, cz = x + ln / 2, z + hgt / 2
        e = (cx / (RX + 4.6)) ** 2 + (cz / (RY + 4.6)) ** 2
        ok = e > 1.0 and all(inside_out(px, pz, 0.4) for px, pz in
                              ((x, z), (x + ln, z), (x, z + hgt), (x + ln, z + hgt)))
        if ok and abs(abs(cx) - RX - 1.8) < 2.2 and cz < 5.2:
            ok = False
        if ok:
            box((ln - 0.22, 0.6, hgt - 0.2), (cx, -0.2 - random.uniform(0, 0.12), cz), random.choice(STONES), line=0.1)
        x += ln
    z += hgt
    row += 1

# terre et colline d'herbe sur le sommet
top = []
for (x0, z0), (x1, z1) in zip(OUT[1:-2], OUT[2:-1]):
    n = max(2, int(math.hypot(x1 - x0, z1 - z0) / 2.0))
    for j in range(n):
        t = j / n
        top.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
top.append(OUT[-2])
top = [(OUT[0][0] - 0.5, OUT[1][1] - 1.0)] + top + [(OUT[-1][0] + 0.5, OUT[-2][1] - 1.0)]
ev, ef, gv, gf = [], [], [], []
for k, (x, z) in enumerate(top):
    hh = 2.6 + random.uniform(-0.5, 0.7) if 0 < k < len(top) - 1 else 0.6
    ev += [(x, -0.95, z - 2.2), (x, -0.95, z + 0.4)]
    gv += [(x, -1.6, z + 0.2), (x, -1.2, z + hh), (x, 5.0, z + hh + 0.3), (x, 14.0, z + hh - 1.5), (x, 14.0, z - 4)]
for k in range(len(top) - 1):
    ef.append([2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1])
    for r in range(4):
        a, b = 5 * k + r, 5 * (k + 1) + r
        gf.append([a, b, b + 1, a + 1])
mesh(ev, ef, EARTH, thick=0.6, line=0.1)
mesh(gv, gf, GRASS, smooth=True, line=0.14)
# touffes d'herbe et cailloux dans la terre
for k in range(40):
    x, z = random.choice(top[2:-2])
    sphere(random.uniform(0.5, 0.9), (x + random.uniform(-1, 1), -1.4, z + random.uniform(0.3, 1.6)),
           random.choice([GRASS, GRASS2]), sc=(1.6, 1, 0.7), seg=6, rings=4, line=0.08)
for k in range(14):
    x, z = random.choice(top[2:-2])
    box((random.uniform(0.6, 1.2), 0.5, random.uniform(0.4, 0.7)), (x, -1.0, z - random.uniform(0.6, 1.8)),
        random.choice(ROCK), rot=(0, random.uniform(-0.5, 0.5), 0), line=0.06)


def on_top(x, back):
    """Hauteur de l'herbe au sommet à l'abscisse x."""
    best = min(top, key=lambda p: abs(p[0] - x))
    return best[1] + 2.4 + (0.3 if back > 2 else 0)


# rochers, buissons et sapins sur la colline
for x, back, s in ((-30, 2.0, 2.6), (-8, 1.0, 1.8), (14, 3.0, 2.2), (30, 1.6, 3.0), (34, 4.0, 2.0)):
    zt = on_top(x, back)
    for j in range(2):
        box((s * random.uniform(0.9, 1.4), s * 0.9, s * random.uniform(0.6, 0.9)),
            (x + j * s * 0.8, back + j * 0.6, zt + s * 0.2), ROCK[j % 2],
            rot=(random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), random.uniform(0, 3)), bevel=0.25, line=0.1)
for x, back in ((-36, 1.5), (-21, 2.5), (-15, 1.0), (4, 2.0), (20, 1.5), (25, 3.5), (39, 1.2), (-40, 2.0)):
    zt = on_top(x, back)
    for j in range(4):
        sphere(random.uniform(1.2, 1.9), (x + random.uniform(-1.6, 1.6), back + random.uniform(-0.6, 1.0),
                                          zt + random.uniform(0.2, 1.0)), random.choice(LEAF), seg=8, line=0.1)
for x, back, h in ((-38, 4.0, 10.0), (-31, 6.0, 12.0), (-24, 4.5, 9.0), (27, 6.5, 12.5), (36, 4.0, 9.5), (8, 8.0, 8.0)):
    zt = on_top(x, back) - 0.4
    cyl(0.45, 2.0, (x, back, zt + 1.0), TRUNK, verts=8, line=0.08)
    for j in range(4):
        r = h * 0.32 * (1 - j * 0.2)
        cyl(r, h * 0.38, (x, back, zt + 1.6 + j * h * 0.2 + h * 0.19), PINE, r2=r * 0.15, verts=10, smooth=False,
            line=0.1)

K.export("portal", views=(0, 30, -30), target=(0, 0, 20), dist=150, lens=40, elev=8)
