# Train de luxe d'époque (esprit grands express des années 1920, sans nom ni logo) : locomotive à vapeur vert sapin et
# laiton, tender, voiture-salon bleu nuit à filets dorés et fenêtres éclairées.
# Un modèle par lancement : bash tools/blender/blender.sh tools/blender/train.py assets/models <loco|tender|coach>
# Repère : origine au centre de la voiture, au niveau du rail ; AVANT vers -Y (= +Z dans Three.js), écartement 1,5 m.
# Longueurs (tampons compris) : loco 12 m, tender 7 m, voiture 14,4 m. Roues motrices de la loco : pièces « Roue0..2 »
# (pivot sur l'essieu, axe X) que le jeu fait tourner.
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deco_kit as K
from deco_kit import box, cyl, sphere, between, poly, mesh, mat
from mathutils import Vector

K.LINE = 0.05
random.seed(11)
WHAT = K.ARGS[1] if len(K.ARGS) > 1 else "coach"

GREEN = mat("Vert", "1d4a33")
GREEN2 = mat("Vert2", "163a28")
BRASS = mat("Laiton", "d9ad45", rough=0.5)
BLACK = mat("Noir", "1d1d22")
IRON = mat("Fer", "3a3c42")
RED = mat("Rouge", "a8231c")
NAVY = mat("Bleu", "1b2a4e")
NAVY2 = mat("Bleu2", "15213e")
GOLD = mat("Or", "d6ad4a", rough=0.5)
ROOF = mat("Toit", "4b4f58")
GLASS = mat("LumFenetre", "ffd890", emit=1.0)        # « Lum… » : le jeu garde la lueur (émissive)
CURTAIN = mat("Rideau", "7a1f2b")
WOOD = mat("Boiserie", "6b4428")
LAMP = mat("LumLampe", "fff2c0", emit=1.5)
COAL = mat("Charbon", "26262a")
STEAM_GREY = mat("Gris", "8a8d94")


def x_cyl(r, w, pos, m, verts=24, line=None, group="main"):
    """Cylindre d'axe X (roue, essieu)."""
    return cyl(r, w, pos, m, rot=(0, math.pi / 2, 0), verts=verts, line=line, group=group)


def y_cyl(r, l, pos, m, verts=24, line=None, r2=None, group="main"):
    """Cylindre d'axe Y (chaudière, tampon)."""
    return cyl(r, l, pos, m, rot=(math.pi / 2, 0, 0), verts=verts, line=line, r2=r2, group=group)


def buffers(y, z=1.05, out=-1):
    """Deux tampons à plateau au bout de la caisse (out = -1 : vers l'avant -Y)."""
    for x in (-0.85, 0.85):
        y_cyl(0.11, 0.45, (x, y + out * 0.22, z), IRON, verts=10, line=0.02)
        y_cyl(0.2, 0.06, (x, y + out * 0.46, z), BLACK, verts=16, line=0.02)


def wheel(r, pos, w=0.16, spokes=10, rim=RED, group="main"):
    """Roue à rayons : bandage noir, jante, rayons et moyeu (axe X)."""
    x, y, z = pos
    s = 1 if x > 0 else -1
    f = w / 2                                                        # face extérieure de la roue
    x_cyl(r, w, (x, y, z), BLACK, line=0.02, group=group)            # bandage
    x_cyl(r * 0.9, 0.02, (x + s * (f + 0.01), y, z), rim, verts=28, line=0, group=group)                    # jante (anneau visible)
    x_cyl(r * 0.79, 0.02, (x + s * (f + 0.025), y, z), mat("Jante", "3a0f0c"), verts=28, line=0, group=group)   # fond sombre
    for k in range(spokes):                                          # rayons devant le fond
        a = 2 * math.pi * k / spokes
        p1 = (x + s * (f + 0.045), y + math.cos(a) * r * 0.15, z + math.sin(a) * r * 0.15)
        p2 = (x + s * (f + 0.045), y + math.cos(a) * r * 0.82, z + math.sin(a) * r * 0.82)
        between(p1, p2, max(0.03, r * 0.05), rim, verts=5, line=0, group=group)
    x_cyl(r * 0.2, 0.06, (x + s * (f + 0.05), y, z), rim, verts=14, line=0.012, group=group)
    x_cyl(r * 0.09, 0.08, (x + s * (f + 0.08), y, z), BRASS, verts=10, line=0, group=group)


def bogie(y, r=0.46):
    box((2.3, 2.6, 0.38), (0, y, 0.62), IRON, bevel=0.04)
    for dy in (-0.85, 0.85):
        for x in (-0.8, 0.8):
            wheel(r, (x, y + dy, r), w=0.12, spokes=8, rim=IRON)
    for x in (-1.12, 1.12):                                          # ressorts / boîtes d'essieu
        box((0.12, 0.5, 0.3), (x, y - 0.85, 0.55), BLACK, line=0.02)
        box((0.12, 0.5, 0.3), (x, y + 0.85, 0.55), BLACK, line=0.02)


def arched_roof(y0, y1, w, z0, rise, m, n=12, line=None):
    """Toit cintré extrudé le long de Y."""
    verts, faces = [], []
    prof = [(-w / 2 + w * i / n, z0 + rise * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
    for y in (y0, y1):
        for x, z in prof:
            verts.append((x, y, z))
        for x, z in reversed(prof):
            verts.append((x * 0.999, y, z0 - 0.08))
    m2 = 2 * (n + 1)
    for i in range(m2):
        faces.append([i, (i + 1) % m2, m2 + (i + 1) % m2, m2 + i])
    faces.append(list(range(m2))[::-1])
    faces.append(list(range(m2, 2 * m2)))
    return mesh(verts, faces, m, line=line)


# ================================================================ voiture-salon
if WHAT == "coach":
    L = 13.4
    box((2.5, L - 0.4, 0.45), (0, 0, 1.0), BLACK, bevel=0.03)                     # châssis
    for y in (-4.9, 4.9):
        bogie(y)
    box((2.96, L, 2.7), (0, 0, 2.55), NAVY, bevel=0.07)                          # caisse
    box((3.0, L - 0.2, 0.5), (0, 0, 1.5), NAVY2, bevel=0.03)                     # soubassement plus sombre
    for z in (1.78, 3.62):                                                       # filets dorés
        for x in (-1.505, 1.505):
            box((0.03, L - 0.3, 0.07), (x, 0, z), GOLD, line=0)
    for x in (-1.505, 1.505):
        box((0.03, L - 0.3, 0.035), (x, 0, 1.33), GOLD, line=0)
    # fenêtres : cadre en boiserie, vitre éclairée, rideaux relevés
    NW, step = 8, 1.36
    for side in (-1, 1):
        xs = side * 1.49
        for k in range(NW):
            y = (k - (NW - 1) / 2) * step
            box((0.04, 1.0, 0.96), (xs + side * 0.01, y, 2.72), WOOD, line=0.015)
            box((0.04, 0.84, 0.8), (xs + side * 0.025, y, 2.72), GLASS, line=0)
            for dy in (-0.33, 0.33):
                box((0.04, 0.18, 0.8), (xs + side * 0.04, y + dy, 2.72), CURTAIN, line=0)
            box((0.05, 0.84, 0.06), (xs + side * 0.04, y, 3.1), CURTAIN, line=0)   # cantonnière
        # écusson doré (cercle sur fond bleu) sous les fenêtres du milieu, sans inscription
        x_cyl(0.3, 0.04, (side * 1.52, 0, 2.05), GOLD, verts=24, line=0.015)
        x_cyl(0.22, 0.05, (side * 1.53, 0, 2.05), NAVY2, verts=24, line=0)
        x_cyl(0.08, 0.06, (side * 1.54, 0, 2.05), GOLD, verts=12, line=0)
        # portes aux deux bouts : panneau plus sombre, poignée dorée, marchepied
        for y in (-(L / 2 - 0.55), L / 2 - 0.55):
            box((0.04, 0.75, 2.2), (side * 1.5, y, 2.35), NAVY2, line=0.015)
            box((0.04, 0.5, 0.55), (side * 1.52, y, 2.95), GLASS, line=0)
            box((0.05, 0.05, 0.25), (side * 1.53, y + 0.25, 2.2), GOLD, line=0)
            box((0.5, 0.6, 0.06), (side * 1.45, y, 0.95), IRON, line=0.015)
    arched_roof(-L / 2 - 0.05, L / 2 + 0.05, 3.08, 3.9, 0.55, ROOF, line=0.05)
    for k in range(6):                                                           # ventilations sur le toit
        cyl(0.13, 0.3, (0, (k - 2.5) * 2.0, 4.55), ROOF, verts=10, line=0.02)
        cyl(0.2, 0.06, (0, (k - 2.5) * 2.0, 4.72), ROOF, verts=10, line=0.02)
    for y in (-L / 2 - 0.15, L / 2 + 0.15):                                      # soufflets d'intercirculation
        box((1.3, 0.35, 2.3), (0, y, 2.5), BLACK, line=0.02)
    buffers(-L / 2, out=-1)
    buffers(L / 2, out=1)
    K.export("train_coach", views=(30, 90, 150), target=(0, 0, 2.3), dist=22)

# ================================================================ tender
elif WHAT == "tender":
    L = 6.2
    box((2.5, L, 0.4), (0, 0, 1.0), BLACK, bevel=0.03)
    for y in (-2.0, 0, 2.0):
        for x in (-0.8, 0.8):
            wheel(0.5, (x, y, 0.5), w=0.12, spokes=8, rim=RED)
    for x in (-1.15, 1.15):
        box((0.14, L - 0.6, 0.45), (x, 0, 0.6), BLACK, line=0.02)              # longerons extérieurs
    box((2.9, L, 1.9), (0, 0, 2.15), GREEN, bevel=0.06)                          # caisse à eau
    for x in (-1.455, 1.455):
        box((0.03, L - 0.3, 0.06), (x, 0, 2.85), BRASS, line=0)
        box((0.03, L - 0.3, 0.06), (x, 0, 1.45), BRASS, line=0)
        box((0.03, L - 1.2, 1.1), (x, 0, 2.12), GREEN2, line=0)                 # panneau en creux
    box((2.98, L + 0.04, 0.12), (0, 0, 3.12), BLACK, line=0.02)                  # rebord
    # tas de charbon
    for n in range(26):
        p = (random.uniform(-1.0, 1.0), random.uniform(-L / 2 + 0.6, L / 2 - 1.6), 3.15 + random.uniform(0, 0.35))
        sphere(random.uniform(0.3, 0.55), p, COAL, sc=(1, 1, 0.6), seg=7, rings=4, line=0.02)
    box((2.4, 1.0, 0.6), (0, L / 2 - 0.6, 3.4), GREEN, bevel=0.04)               # trappe à eau à l'arrière
    cyl(0.3, 0.12, (0, L / 2 - 0.6, 3.75), BRASS, verts=14, line=0.02)
    buffers(L / 2, out=1)
    box((2.9, 0.2, 0.45), (0, L / 2 + 0.05, 1.05), RED, line=0.02)
    K.export("train_tender", views=(30, 90, 150), target=(0, 0, 2.0), dist=14)

# ================================================================ locomotive
else:
    # châssis : tablier noir, bande rouge, traverses avant / arrière
    box((2.8, 11.0, 0.18), (0, -0.2, 1.62), BLACK, bevel=0.02)
    box((2.84, 11.0, 0.3), (0, -0.2, 1.4), RED, line=0.03)
    box((2.95, 0.25, 0.55), (0, -5.8, 1.15), RED, bevel=0.03)                    # traverse avant
    buffers(-5.92, out=-1)
    box((2.9, 0.25, 0.5), (0, 5.4, 1.15), RED, bevel=0.03)
    # chaudière : vert sapin cerclé de laiton, boîte à fumée noire à l'avant
    y_cyl(0.95, 6.8, (0, -1.5, 2.6), GREEN, verts=32, line=0.05)
    for y in (-4.4, -3.0, -1.6, -0.2, 1.2):
        y_cyl(0.975, 0.09, (0, y, 2.6), BRASS, verts=32, line=0)
    y_cyl(1.0, 1.2, (0, -5.0, 2.6), BLACK, verts=32, line=0.05)                 # boîte à fumée
    y_cyl(0.82, 0.1, (0, -5.62, 2.6), IRON, verts=32, line=0.03)                # porte
    y_cyl(0.1, 0.16, (0, -5.72, 2.6), BRASS, verts=10, line=0.015)
    between((-0.35, -5.7, 2.6), (0.35, -5.7, 2.6), 0.035, BRASS, verts=6, line=0)
    # cheminée à collerette cuivrée, dôme et sablière en laiton, sifflet
    cyl(0.3, 1.0, (0, -5.0, 3.9), BLACK, verts=20, line=0.04)
    cyl(0.45, 0.22, (0, -5.0, 4.45), mat("Cuivre", "b5652e", rough=0.5), r2=0.32, verts=20, line=0.03)
    cyl(0.4, 0.5, (0, -2.3, 3.65), BRASS, verts=20, line=0.035)
    sphere(0.4, (0, -2.3, 3.9), BRASS, sc=(1, 1, 0.6), seg=20, line=0.035)
    cyl(0.32, 0.4, (0, -0.6, 3.6), GREEN, verts=18, line=0.03)
    sphere(0.32, (0, -0.6, 3.8), BRASS, sc=(1, 1, 0.55), seg=18, line=0.03)
    cyl(0.06, 0.45, (0, 0.8, 3.75), BRASS, verts=8, line=0.015)
    # lanternes avant (éclairées)
    for x, z in ((-0.95, 1.95), (0.95, 1.95), (0, 3.75)):
        box((0.28, 0.28, 0.34), (x, -5.75 if z < 3 else -5.45, z), BLACK, line=0.02)
        box((0.2, 0.05, 0.2), (x, -5.9 if z < 3 else -5.6, z), LAMP, line=0)
    # cylindres à l'avant, de chaque côté
    for x in (-1.25, 1.25):
        y_cyl(0.36, 1.3, (x, -4.2, 1.05), BLACK, verts=18, line=0.03)
        y_cyl(0.37, 0.07, (x, -4.82, 1.05), BRASS, verts=18, line=0)
        y_cyl(0.37, 0.07, (x, -3.58, 1.05), BRASS, verts=18, line=0)
    # petites roues du bogie avant et sous la cabine
    for y in (-4.6, -3.6):
        for x in (-0.8, 0.8):
            wheel(0.42, (x, y, 0.42), w=0.12, spokes=8)
    for x in (-0.8, 0.8):
        wheel(0.5, (x, 4.3, 0.5), w=0.12, spokes=8)
    # roues motrices : trois essieux, chacun une pièce qui tourne (construite autour de l'origine)
    R = 0.85
    for k, y in enumerate((-1.95, 0.0, 1.95)):
        g = "Roue%d" % k
        for x in (-0.9, 0.9):
            wheel(R, (x, 0, 0), w=0.16, spokes=12, group=g)
            s = 1 if x > 0 else -1
            poly([(x + s * 0.15, math.cos(a) * 0.74, math.sin(a) * 0.74) for a in            # contrepoids en croissant
                  [math.pi * (1.25 + 0.5 * i / 8) for i in range(9)]] + [(x + s * 0.15, 0, -0.32)], RED, thick=0.03, line=0, group=g)
        K.ORIGINS[g] = (0, y, R)
    # garde-boue au-dessus des roues motrices
    for x in (-1.2, 1.2):                                            # garde-boue : demi-cercles au-dessus du tablier
        for y in (-1.95, 0.0, 1.95):
            pts = [(x, y + math.cos(a) * 0.95, 1.71 + math.sin(a) * 0.32) for a in [math.pi * i / 12 for i in range(13)]]
            poly(pts, GREEN, thick=0.12, line=0.03)
            between((x, y - 0.95, 1.72), (x, y + 0.95, 1.72), 0.025, BRASS, verts=6, line=0)
    # cabine : parois vertes, fenêtres, toit cintré noir
    box((2.8, 2.8, 2.3), (0, 3.4, 2.85), GREEN, bevel=0.05)
    for x in (-1.405, 1.405):
        box((0.03, 2.6, 0.06), (x, 3.4, 2.0), BRASS, line=0)
        box((0.04, 1.0, 0.8), (x, 3.0, 3.3), BLACK, line=0.015)                 # ouverture latérale
        box((0.03, 1.1, 0.06), (x, 3.0, 3.74), BRASS, line=0)
    for x in (-0.75, 0.75):                                                      # fenêtres rondes à l'avant de la cabine
        y_cyl(0.28, 0.06, (x, 1.98, 3.4), GLASS, verts=18, line=0.02)
        y_cyl(0.32, 0.05, (x, 1.99, 3.4), BRASS, verts=18, line=0)
    arched_roof(1.85, 4.95, 3.0, 4.0, 0.4, BLACK, line=0.04)
    # main courante en laiton le long de la chaudière
    for x in (-1.0, 1.0):
        between((x, -4.4, 3.0), (x, 1.6, 3.0), 0.03, BRASS, verts=6, line=0)
    K.export("train_loco", views=(30, 90, 150), target=(0, 0, 2.2), dist=17)
