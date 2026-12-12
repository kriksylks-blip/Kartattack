# Moulin à vent : tour octogonale effilée à colombages (enduit blanc, poutres sombres), socle de pierre, porte, fenêtres
# à volets, toit conique en ardoise. Les ailes forment une pièce à part, « Ailes », pivot sur le moyeu (axe Y Blender
# = axe Z dans Three.js) : le jeu les fait tourner. Hauteur au faîte ~21 m, envergure des ailes ~22 m. Face avant -Y.
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deco_kit as K
from deco_kit import box, cyl, sphere, between, poly, mesh, mat
from mathutils import Vector, Matrix

K.LINE = 0.08
random.seed(5)
PLASTER = mat("Enduit", "efe4cc")
TIMBER = mat("Colombage", "5a3a26")
STONE = [mat("Pierre1", "9a958c"), mat("Pierre2", "b0aaa0"), mat("Pierre3", "86817a")]
SLATE = mat("Ardoise", "4f5866")
SLATE2 = mat("Ardoise2", "5d6878")
WOOD = mat("Bois", "8a5530")
SHUT = mat("Volet", "3f7f4a")
GLASS = mat("Vitre", "2c3e50")
CLOTH = mat("Toile", "e6d8b8")
N, H, R0, R1 = 8, 15.0, 3.3, 2.4


def rad(z):
    return R0 + (R1 - R0) * z / H


def corner(i, z, out=0.0):
    a = 2 * math.pi * (i + 0.5) / N - math.pi / 2
    r = (rad(z) + out) / math.cos(math.pi / N) * math.cos(math.pi / N)
    return Vector((math.cos(a) * (rad(z) + out), math.sin(a) * (rad(z) + out), z))


# fût octogonal enduit
verts, faces = [], []
for z in (0.0, H):
    for i in range(N):
        verts.append(tuple(corner(i, z)))
for i in range(N):
    faces.append([i, (i + 1) % N, N + (i + 1) % N, N + i])
faces.append(list(range(N, 2 * N)))
mesh(verts, faces, PLASTER)
# colombages : poteaux d'angle, lisses horizontales, croix de Saint-André sur les faces latérales
for i in range(N):
    between(corner(i, 1.2, 0.08), corner(i, H, 0.08), 0.16, TIMBER, verts=6, line=0.04)
LEVELS = [1.2, 5.6, 10.2, H - 0.1]
for z in LEVELS:
    for i in range(N):
        between(corner(i, z, 0.1), corner(i + 1, z, 0.1), 0.15, TIMBER, verts=6, line=0.04)
for li in range(len(LEVELS) - 1):
    for i in range(N):
        if i == N - 1:               # face avant (porte, fenêtres) : pas de croix
            continue
        if (i + li) % 2:
            continue
        za, zb = LEVELS[li], LEVELS[li + 1]
        between(corner(i, za, 0.09), corner(i + 1, zb, 0.09), 0.11, TIMBER, verts=6, line=0.035)
        between(corner(i + 1, za, 0.09), corner(i, zb, 0.09), 0.11, TIMBER, verts=6, line=0.035)
# socle de pierres en anneau
for ring in range(2):
    nst = 22
    for j in range(nst):
        a = 2 * math.pi * (j + ring * 0.5) / nst
        r = R0 + 0.25
        box((1.0, 0.55, 0.62), (math.cos(a) * r, math.sin(a) * r, 0.31 + ring * 0.6), random.choice(STONE),
            rot=(0, 0, a + math.pi / 2), bevel=0.1, line=0.04)
# face avant (-Y, entre les coins 1 et 2) : porte cintrée, fenêtres à volets
fa, fb = corner(-1, 0), corner(0, 0)
front_mid = (fa + fb) / 2
nrm = Vector((front_mid.x, front_mid.y, 0)).normalized()


def on_front(z, dx=0.0, out=0.0):
    tang = (corner(0, z) - corner(-1, z)).normalized()
    mid = (corner(-1, z) + corner(0, z)) / 2
    return mid + tang * dx + nrm * out, tang


p, tg = on_front(1.3, out=0.1)
door = []
for j in range(13):
    a = math.pi * j / 12
    door.append(p + tg * (math.cos(a) * 0.75) + Vector((0, 0, 1.0 + math.sin(a) * 0.75)))
door = [p + tg * 0.75 + Vector((0, 0, -0.5)), *door, p - tg * 0.75 + Vector((0, 0, -0.5))]
poly(door, WOOD, thick=0.14, line=0.05)
for zz in (1.0, 1.8):
    q, _ = on_front(zz, out=0.2)
    box((1.4, 0.06, 0.1), tuple(q), TIMBER, rot=(0, 0, math.atan2(tg.y, tg.x)), line=0.02)
for z, dx in ((7.6, 0.0), (12.0, 0.0)):
    q, t = on_front(z, dx, out=0.06)
    ang = math.atan2(t.y, t.x)
    box((0.8, 0.12, 1.1), tuple(q), GLASS, rot=(0, 0, ang), line=0.04)
    box((0.95, 0.16, 0.12), tuple(q + Vector((0, 0, -0.62))), WOOD, rot=(0, 0, ang), line=0.03)
    for s in (-1, 1):
        box((0.42, 0.08, 1.15), tuple(q + t * (s * 0.66) + nrm * 0.04), SHUT, rot=(0, 0, ang), bevel=0.03, line=0.03)
# fenêtres rondes sur les côtés
for i in (1, 5):
    z = 8.0
    mid = (corner(i, z) + corner(i + 1, z)) / 2
    n2 = Vector((mid.x, mid.y, 0)).normalized()
    rot = Vector((0, 0, 1)).rotation_difference(n2).to_euler()
    cyl(0.42, 0.2, mid + n2 * 0.05, TIMBER, rot=rot, verts=16, line=0.03)
    cyl(0.3, 0.24, mid + n2 * 0.06, GLASS, rot=rot, verts=16, line=0)
# toit conique en ardoise : rangs de bardeaux (anneaux décalés), épi au sommet
RT, HT = 3.0, 4.6
for k in range(7):
    z0 = H - 0.2 + k * HT * 0.85 / 7
    r0 = RT * (1 - k / 7.3)
    cyl(r0, HT / 7 * 1.25, (0, 0, z0 + HT / 14), SLATE if k % 2 == 0 else SLATE2, r2=r0 * 0.82, verts=16,
        smooth=False, line=0.05)
cyl(RT * 0.15, HT * 0.25, (0, 0, H + HT * 0.9), SLATE, r2=0.02, verts=12, line=0.04)
between((0, 0, H + HT), (0, 0, H + HT + 1.4), 0.06, TIMBER, verts=6, line=0.02)
sphere(0.18, (0, 0, H + HT + 0.9), mat("Laiton", "e0b040"), line=0.03)
# capot de l'arbre des ailes + arbre
HUB = Vector((0, -RT - 0.4, H + 1.2))
between((0, -1.0, H + 1.2), HUB + Vector((0, -0.3, 0)), 0.32, WOOD, verts=12)
box((1.1, 1.2, 1.0), (0, -RT + 0.2, H + 1.2), SLATE2, bevel=0.15, line=0.05)

# ------------------------------------------------------------------ ailes (construites autour de l'origine)
K.ORIGINS["Ailes"] = tuple(HUB)
G = "Ailes"
cyl(0.55, 0.5, (0, -0.3, 0), WOOD, rot=(math.pi / 2, 0, 0), verts=16, group=G, bevel=0.06)
sphere(0.28, (0, -0.6, 0), TIMBER, group=G, line=0.03)
SPAN = 11.0
for k in range(4):
    a = k * math.pi / 2 + 0.3
    d = Vector((math.cos(a), 0, math.sin(a)))
    side = Vector((-math.sin(a), 0, math.cos(a)))       # côté où se trouve la toile
    between(d * 0.3, d * SPAN, 0.17, WOOD, verts=8, group=G)
    # cadre de la vergue : barres transversales et deux longerons
    for j in range(14):
        t = 2.2 + j * (SPAN - 2.4) / 13
        between(d * t - side * 0.3, d * t + side * 1.75, 0.06, WOOD, verts=5, group=G, line=0.025)
    for off in (1.75, -0.3):
        between(d * 2.2 + side * off, d * SPAN + side * off, 0.07, WOOD, verts=5, group=G, line=0.025)
    # toile tendue (un peu en retrait), un peu creusée par le vent
    vs, fs = [], []
    for j in range(9):
        t = 2.3 + j * (SPAN - 2.6) / 8
        for u in (0.05, 0.85, 1.65):
            bulge = -0.18 * math.sin(math.pi * (u - 0.05) / 1.6)
            vs.append(tuple(d * t + side * u + Vector((0, 0.05 + bulge, 0))))
    for j in range(8):
        for u in range(2):
            a0 = j * 3 + u
            fs.append([a0, a0 + 1, a0 + 4, a0 + 3])
    mesh(vs, fs, CLOTH, group=G, thick=0.04, smooth=True, line=0.025)

K.export("mill", views=(0, 35, 120), target=(0, 0, 10), dist=58, lens=40, elev=8)
