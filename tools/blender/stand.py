# Tribune en bois : 4 gradins de planches, escalier sur le côté, garde-corps, auvent rayé rouge et blanc à lambrequin,
# fanions, quelques spectateurs. Longueur 16 m (axe X, le long de la piste), face avant vers -Y (vers la piste).
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deco_kit as K
from deco_kit import box, cyl, sphere, between, poly, mesh, mat, pennants
from mathutils import Vector

K.LINE = 0.05
random.seed(3)
WOOD = [mat("Bois1", "a8703f"), mat("Bois2", "94602f"), mat("Bois3", "b98049"), mat("Bois4", "8a5530")]
FRAME = mat("Charpente", "6e4426")
RED = mat("ToileRouge", "d8322c")
WHITE = mat("ToileBlanche", "f6f0e4")
L = 16.0
HALF = L / 2
TIERS = 4
STEP_D, STEP_H = 1.15, 0.68
Y0 = -2.6                       # bord avant du premier gradin


def plank(x0, x1, y, z, w=0.32, t=0.09, m=None):
    box((x1 - x0, w, t), ((x0 + x1) / 2, y, z), m or random.choice(WOOD))


# gradins : assise (2 planches) + contremarche, sur des chevalets tous les 2,7 m
for k in range(TIERS):
    y = Y0 + k * STEP_D
    z = 0.55 + k * STEP_H
    for seg in range(2):                                  # planches en deux longueurs (raccord au milieu)
        x0, x1 = (-HALF, 0.02) if seg == 0 else (-0.02, HALF)
        plank(x0, x1, y + 0.2, z)
        plank(x0, x1, y + 0.55, z)
        box((x1 - x0, 0.06, STEP_H), ((x0 + x1) / 2, y + 0.02, z - STEP_H / 2 - 0.02), random.choice(WOOD), line=0)
    # marchepied devant le gradin
    plank(-HALF, HALF, y - 0.25, z - STEP_H * 0.55, w=0.28)
NPOST = 7
for i in range(NPOST):
    x = -HALF + 0.25 + i * (L - 0.5) / (NPOST - 1)
    for k in range(TIERS):
        y = Y0 + k * STEP_D + 0.6
        z = 0.55 + k * STEP_H
        box((0.22, 0.22, z), (x, y, z / 2), FRAME)
    # limon en diagonale sous les gradins
    between((x, Y0 - 0.2, 0.1), (x, Y0 + (TIERS - 1) * STEP_D + 0.8, 0.55 + (TIERS - 1) * STEP_H), 0.1, FRAME, verts=6)
# dossier du dernier rang + garde-corps arrière
yb = Y0 + TIERS * STEP_D
zt = 0.55 + (TIERS - 1) * STEP_H
for j in range(3):
    plank(-HALF, HALF, yb - 0.05, zt + 0.35 + j * 0.32, w=0.06, t=0.24)
# côtés : panneaux de planches verticales en escalier, rampe ; escalier à droite (+X)
for sx in (-1, 1):
    for k in range(TIERS):
        y = Y0 + k * STEP_D
        top = 0.55 + k * STEP_H + 0.9
        for n in range(4):
            yy = y + 0.1 + n * 0.27
            box((0.07, 0.24, top), (sx * (HALF + 0.05), yy, top / 2), random.choice(WOOD))
    between((sx * (HALF + 0.1), Y0 - 0.1, 1.5), (sx * (HALF + 0.1), yb, 0.55 + (TIERS - 1) * STEP_H + 1.5), 0.08,
            FRAME, verts=6)
for k in range(TIERS + 1):                                 # escalier
    box((1.2, 0.34, 0.08), (HALF + 0.8, Y0 - 0.7 + k * STEP_D * 0.9, 0.1 + k * STEP_H), random.choice(WOOD),
        bevel=0.02)
    box((0.1, 0.1, 0.1 + k * STEP_H), (HALF + 1.35, Y0 - 0.7 + k * STEP_D * 0.9, (0.1 + k * STEP_H) / 2), FRAME)
between((HALF + 1.4, Y0 - 0.7, 1.1), (HALF + 1.4, Y0 - 0.7 + TIERS * STEP_D * 0.9, 1.1 + TIERS * STEP_H), 0.06, FRAME,
        verts=6)

# auvent : poteaux avant (bas) et arrière (haut), toit à rayes qui bombe un peu, lambrequin festonné
YF, YR, ZF, ZR = Y0 - 0.7, yb + 0.3, 5.6, 7.4
for i in range(4):
    x = -HALF + i * L / 3
    x = max(-HALF + 0.1, min(HALF - 0.1, x))
    for y, z in ((YF, ZF), (YR, ZR)):
        cyl(0.13, z, (x, y, z / 2), FRAME, verts=10)
        sphere(0.2, (x, y, z + 0.15), mat("Laiton", "e0b040"), line=0.03)
NS = 12
for s in range(NS):
    x0, x1 = -HALF - 0.4 + s * (L + 0.8) / NS, -HALF - 0.4 + (s + 1) * (L + 0.8) / NS
    vs, fs, nn = [], [], 8
    for j in range(nn + 1):
        t = j / nn
        y = YF - 0.4 + (YR - YF + 0.6) * t
        z = ZF + (ZR - ZF) * t + 0.45 * math.sin(math.pi * t)
        vs += [(x0, y, z), (x1, y, z)]
    for j in range(nn):
        a = 2 * j
        fs.append([a, a + 1, a + 3, a + 2])
    mesh(vs, fs, RED if s % 2 == 0 else WHITE, thick=0.06, smooth=True, line=0.03)
# lambrequin : festons demi-ronds le long du bord avant, couleurs alternées
NF = NS * 2
for f in range(NF):
    x0 = -HALF - 0.4 + f * (L + 0.8) / NF
    w = (L + 0.8) / NF
    pts = [(x0, YF - 0.4, ZF), (x0 + w, YF - 0.4, ZF)]
    for j in range(9):
        a = math.pi * j / 8
        pts.append((x0 + w / 2 + math.cos(a) * w / 2, YF - 0.4, ZF - 0.35 - math.sin(a) * 0.45))
    poly(pts, RED if (f // 2) % 2 == 0 else WHITE, thick=0.05, line=0.025)
pennants((-HALF - 0.4, YF - 0.5, ZF - 0.2), (HALF + 0.4, YF - 0.5, ZF - 0.2), 0.8, size=0.6, gap=0.8)
# fanions en guirlande entre les poteaux de devant, sous l'auvent
for i in range(3):
    xa = -HALF + 0.1 + i * L / 3
    xb = -HALF + (i + 1) * L / 3 - (0.1 if i == 2 else 0)
    pennants((xa, YF, 3.6), (xb, YF, 3.6), 0.7, size=0.5, gap=0.75)

# spectateurs : corps arrondi (couleur de maillot), tête, cheveux ; certains lèvent les bras
SKIN = [mat("Peau1", "f2c9a0"), mat("Peau2", "d9a074"), mat("Peau3", "a86e46"), mat("Peau4", "f6d7b8")]
SHIRT = ["e8342c", "2f8fe0", "ffd23a", "3cb44b", "ff8a1f", "9b59d0", "f4f0e6", "1fc9d6", "e63ab8"]
HAIR = [mat("Cheveux1", "3a2414"), mat("Cheveux2", "8a5a2a"), mat("Cheveux3", "e0c070"), mat("Cheveux4", "1e1a18")]
for k in range(TIERS):
    y = Y0 + k * STEP_D + 0.35
    z = 0.55 + k * STEP_H + 0.05
    x = -HALF + 0.5
    while x < HALF - 0.4:
        if random.random() < 0.62:
            sm = mat("Maillot" + str(random.randrange(len(SHIRT))), random.choice(SHIRT))
            sphere(0.3, (x, y, z + 0.42), sm, sc=(1, 0.8, 1.25), seg=8, line=0.03)
            sk = random.choice(SKIN)
            sphere(0.24, (x, y - 0.03, z + 0.95), sk, seg=8, line=0.03)
            sphere(0.25, (x, y + 0.03, z + 1.03), random.choice(HAIR), sc=(1, 1, 0.6), seg=8, line=0.0)
            if random.random() < 0.35:            # bras levés
                for sx in (-1, 1):
                    between((x + sx * 0.25, y, z + 0.6), (x + sx * 0.4, y - 0.05, z + 1.25), 0.07, sm, verts=6, line=0.02)
                    sphere(0.08, (x + sx * 0.42, y - 0.05, z + 1.3), sk, seg=8, line=0.0)
        x += random.uniform(0.62, 0.9)

K.export("stand", views=(0, 30, 160), target=(0, 0, 3.4), dist=34, lens=40, elev=10)
