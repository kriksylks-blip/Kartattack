# Maisons du village : 4 variantes dans un seul GLB (pièces « Maison0 » à « Maison3 »).
# Emprise identique aux anciennes boîtes du jeu : 16 m le long de la piste (X Blender), 10 m de profondeur (Y),
# murs de 8,9 m, faîtage le long de X. Façade vers -Y (= +Z dans Three.js). Chaque maison est construite autour de
# l'origine puis posée en rang pour l'aperçu (le jeu remet la position à zéro).
#   0 chalet (pierre + madriers, balcon, débord de toit)  1 boulangerie (vitrine, store rayé)
#   2 auberge (colombages, enseigne à chope, porte cintrée)  3 maison de bourg (enduit rose, chaînages de pierre)
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deco_kit as K
from deco_kit import box, cyl, sphere, between, poly, mesh, mat

K.LINE = 0.055
random.seed(11)
DX, DY, H = 8.0, 5.0, 8.9
GLASS = mat("Vitre", "34506a")
WOODD = mat("BoisSombre", "4e3222")
WOOD = mat("Bois", "8a5a34")
WOODL = mat("BoisClair", "c08a52")
STONE = [mat("Pierre1", "a39d92"), mat("Pierre2", "bab3a6"), mat("Pierre3", "8f8a82")]
IRON = mat("Fer", "2c2a2a")
LEAF = mat("Feuille", "3f8a3a")
FLOW = [mat("FleurR", "e8342c"), mat("FleurRose", "f06aa8"), mat("FleurO", "ff8a1f"), mat("FleurB", "f6f2e8")]
WARM = mat("Lumiere", "ffd27a")
CHIM = {}


def face_xf(face, u, n, z):
    if face == "F":
        return (u, -DY - n, z), 0.0
    if face == "R":
        return (DX + n, u, z), math.pi / 2
    if face == "L":
        return (-DX - n, -u, z), -math.pi / 2
    return (-u, DY + n, z), math.pi


def fbox(face, u, n, z, su, sn, sz, m, g, bevel=0.0, line=None):
    p, rz = face_xf(face, u, n, z)
    return box((su, sn, sz), p, m, rot=(0, 0, rz), bevel=bevel, group=g, line=line)


def fsph(face, u, n, z, r, m, g, seg=5, line=0.0):
    p, _ = face_xf(face, u, n, z)
    return sphere(r, p, m, seg=seg, group=g, line=line, rings=4)


def fpoly(face, pts, n, m, g, thick=0.1, line=None):
    return poly([face_xf(face, u, n, z)[0] for u, z in pts], m, thick=thick, group=g, line=line)


def flowers(face, u, z, w, g, n=0.35):
    fbox(face, u, n, z, w, 0.45, 0.4, WOOD, g, line=0.03)
    k = max(3, int(w / 0.35))
    for j in range(k):
        uu = u - w / 2 + (j + 0.5) * w / k
        fsph(face, uu, n + random.uniform(-0.12, 0.12), z + 0.3, 0.2, LEAF, g)
        if j % 2 == 0 or random.random() < 0.5:
            fsph(face, uu + random.uniform(-0.1, 0.1), n - 0.1, z + 0.45, 0.15, random.choice(FLOW), g)


def window(face, u, z, g, w=1.3, h=1.6, shut=None, frame=None, fl=True, bars=True):
    """Fenêtre posée sur une face : z = bas de l'ouverture."""
    frame = frame or mat("Cadre", "f4efe2")
    zc = z + h / 2
    fbox(face, u, 0.02, zc, w, 0.1, h, GLASS, g, line=0)
    for s in (-1, 1):
        fbox(face, u + s * (w / 2 + 0.08), 0.09, zc, 0.18, 0.16, h + 0.34, frame, g, line=0.03)
    fbox(face, u, 0.09, z + h + 0.08, w + 0.34, 0.16, 0.18, frame, g, line=0.03)
    fbox(face, u, 0.2, z - 0.06, w + 0.5, 0.4, 0.14, frame, g, line=0.03)
    if bars:
        fbox(face, u, 0.06, zc, 0.07, 0.08, h, frame, g, line=0)
        fbox(face, u, 0.06, z + h * 0.62, w, 0.08, 0.07, frame, g, line=0)
    if shut:
        for s in (-1, 1):
            cu = u + s * (w / 2 + 0.17 + w / 4)
            fbox(face, cu, 0.08, zc, w / 2 + 0.02, 0.09, h + 0.2, shut, g, line=0.03)
            for zz in (zc - h * 0.3, zc + h * 0.3):
                fbox(face, cu, 0.14, zz, w / 2 - 0.08, 0.04, 0.09, mat("Penture", "333030"), g, line=0)
    if fl:
        flowers(face, u, z - 0.35, w + 0.2, g)


def door(face, u, g, w=1.5, h=2.5, m=None, arch=False, frame=None):
    m = m or WOOD
    frame = frame or mat("PierreTaille", "c9c0ae")
    pts = [(u - w / 2, 0.15), (u + w / 2, 0.15)]
    if arch:
        for j in range(11):
            a = math.pi * j / 10
            pts.append((u + math.cos(a) * w / 2, h - w / 2 + math.sin(a) * w / 2))
    else:
        pts += [(u + w / 2, h), (u - w / 2, h)]
    fpoly(face, pts, 0.06, m, g, thick=0.12, line=0.035)
    for k in range(1, 4):
        uu = u - w / 2 + k * w / 4
        fbox(face, uu, 0.13, (h - 0.2) / 2 + 0.1, 0.04, 0.03, h - (0.5 if arch else 0.25), WOODD, g, line=0)
    for zz in (0.7, h - 0.8):
        fbox(face, u - w * 0.12, 0.14, zz, w * 0.7, 0.04, 0.1, IRON, g, line=0)
    fsph(face, u + w * 0.32, 0.18, 1.15, 0.07, mat("Laiton", "e0b040"), g)
    if arch:
        for j in range(9):
            a = math.pi * j / 8
            fbox(face, u + math.cos(a) * (w / 2 + 0.2), 0.12, h - w / 2 + math.sin(a) * (w / 2 + 0.2),
                 0.42, 0.22, 0.42, frame, g, line=0.03)
        for s in (-1, 1):
            for zz in (0.45, 1.25):
                fbox(face, u + s * (w / 2 + 0.22), 0.12, zz, 0.42, 0.22, 0.7, frame, g, line=0.03)
    else:
        for s in (-1, 1):
            fbox(face, u + s * (w / 2 + 0.12), 0.1, h / 2 + 0.1, 0.24, 0.2, h + 0.1, frame, g, line=0.03)
        fbox(face, u, 0.1, h + 0.22, w + 0.6, 0.24, 0.26, frame, g, line=0.03)
    fbox(face, u, 0.5, 0.08, w + 0.8, 0.9, 0.16, STONE[1], g, line=0.03)


def walls(g, m_low, m_up=None, split=4.2):
    box((2 * DX, 2 * DY, split if m_up else H), (0, 0, (split if m_up else H) / 2), m_low, group=g)
    if m_up:
        box((2 * DX, 2 * DY, H - split), (0, 0, split + (H - split) / 2), m_up, group=g)
    box((2 * DX + 0.3, 2 * DY + 0.3, 0.5), (0, 0, 0.25), STONE[2], group=g, line=0.04)


def roof_z(y, rh):
    return H + rh * (1 - abs(y) / DY)


def roof(g, m1, m2, rh=4.2, ov=0.9, og=0.9, gable=None, barge=None, courses=7):
    """Toit à deux pans, faîtage le long de X ; pignons à x = ±DX."""
    L = 2 * (DX + og)
    slope = math.atan2(rh, DY)
    for s in (-1, 1):
        y0, y1 = s * (DY + ov), 0.0
        z0, z1 = H - rh * ov / DY, H + rh
        mesh([(-L / 2, y0, z0), (L / 2, y0, z0), (L / 2, y1, z1), (-L / 2, y1, z1)], [[0, 1, 2, 3]], m1, group=g,
             thick=0.28)
        # rangs de tuiles / bardeaux en escalier
        sl = math.hypot(DY + ov, rh * (1 + ov / DY))
        for k in range(courses):
            t = (k + 0.5) / courses
            y = y0 + (y1 - y0) * t
            z = z0 + (z1 - z0) * t + 0.2
            box((L + 0.05, sl / courses * 1.12, 0.14), (0, y, z), m2 if k % 2 else m1,
                rot=(-s * slope - 0.07 * s, 0, 0), group=g, line=0.035)
    between((-L / 2 - 0.1, 0, H + rh + 0.25), (L / 2 + 0.1, 0, H + rh + 0.25), 0.26, m2, verts=8, group=g,
            line=0.04)
    for sx in (-1, 1):
        gm = gable or K._MATS.get("_gable")
        mesh([(sx * DX, -DY, H), (sx * DX, DY, H), (sx * DX, 0, H + rh - 0.05)], [[0, 1, 2]], gm, group=g,
             thick=0.2)
        if barge:
            for s in (-1, 1):
                between((sx * (DX + og - 0.1), s * (DY + ov), H - rh * ov / DY + 0.05),
                        (sx * (DX + og - 0.1), 0, H + rh + 0.15), 0.16, barge, verts=6, group=g, line=0.03)


def chimney(g, key, x, y, rh, m=None):
    m = m or mat("Brique", "9a5a44")
    top = roof_z(y, rh) + 1.9
    box((1.1, 1.1, top - H), (x, y, H + (top - H) / 2), m, group=g)
    box((1.4, 1.4, 0.25), (x, y, top + 0.05), STONE[2], group=g, line=0.04)
    CHIM[key] = (x, y, top + 0.3)


def dormer(g, x, rh, mw, mr, shut=None):
    yf = -DY + 1.6
    zb = roof_z(yf, rh) - 0.4
    w, hh = 2.6, 2.4
    box((w, DY - 1.6, hh + 0.4), (x, yf + (DY - 1.6) / 2, zb + (hh + 0.4) / 2), mw, group=g)
    for s in (-1, 1):
        mesh(
             [(x + s * (w / 2 + 0.35), yf - 0.4, zb + hh + 0.25), (x, yf - 0.4, zb + hh + 1.3),
              (x, yf + 2.8, zb + hh + 1.3), (x + s * (w / 2 + 0.35), yf + 2.8, zb + hh + 0.25)],
             [[0, 1, 2, 3]], mr, group=g, thick=0.18)
    mesh([(x - w / 2, yf, zb + hh + 0.3), (x + w / 2, yf, zb + hh + 0.3), (x, yf, zb + hh + 1.2)], [[0, 1, 2]], mw,
         group=g, thick=0.1)
    fr = mat("Cadre", "f4efe2")
    box((1.1, 0.1, 1.3), (x, yf - 0.04, zb + 1.2), GLASS, group=g, line=0)
    for s in (-1, 1):
        box((0.16, 0.16, 1.6), (x + s * 0.63, yf - 0.1, zb + 1.2), fr, group=g, line=0.03)
    box((1.5, 0.16, 0.16), (x, yf - 0.1, zb + 2.0), fr, group=g, line=0.03)
    box((1.6, 0.35, 0.14), (x, yf - 0.18, zb + 0.4), fr, group=g, line=0.03)
    box((0.07, 0.08, 1.3), (x, yf - 0.07, zb + 1.2), fr, group=g, line=0)
    if shut:
        for s in (-1, 1):
            box((0.6, 0.09, 1.45), (x + s * 1.05, yf - 0.08, zb + 1.2), shut, group=g, line=0.03)


def woodpile(g, u, w, hgt, face="F", n=0.8):
    for r in range(int(hgt / 0.32)):
        for j in range(int(w / 0.34)):
            uu = u - w / 2 + 0.17 + j * 0.34 + (0.17 if r % 2 else 0)
            if uu > u + w / 2 - 0.1:
                continue
            p, rz = face_xf(face, uu, n, 0.2 + r * 0.3)
            cyl(0.15, 1.0, p, random.choice([WOODL, mat("Buche", "a8784a")]), rot=(math.pi / 2, 0, rz), verts=7,
                group=g, line=0.02, smooth=False)


# ------------------------------------------------------------------ 0 : chalet alpin
def chalet(g):
    stone = mat("MurPierre", "b8b0a2")
    logs = mat("Madrier", "a8693a")
    walls(g, stone, logs)
    for face, span in (("F", DX), ("R", DY), ("L", DY), ("B", DX)):
        for zz in [4.45 + k * 0.55 for k in range(8)]:
            p0, rz = face_xf(face, -span, 0.04, zz)
            p1, _ = face_xf(face, span, 0.04, zz)
            between(p0, p1, 0.1, mat("MadrierFonce", "8e5530"), verts=6, group=g, line=0.02)
        # pierres apparentes et chaînage d'angle
        for k in range(16 if face in "FB" else 10):
            u = random.uniform(-span + 0.6, span - 0.6)
            z = random.uniform(0.8, 3.9)
            fbox(face, u, 0.03, z, random.uniform(0.6, 1.1), 0.12, random.uniform(0.35, 0.55), random.choice(STONE),
                 g, line=0.025)
        for s in (-1, 1):
            for k in range(6):
                fbox(face, s * (span - 0.4 - (0.25 if k % 2 else 0)), 0.05, 0.75 + k * 0.6,
                     0.8 + (0.5 if k % 2 else 0), 0.14, 0.52, STONE[k % 3], g, line=0.03)
    shut = mat("VoletRouge", "c8352c")
    door("F", 2.2, g, w=1.5, h=2.5, m=WOOD)
    for u in (-5.2, -2.0, 5.6):
        window("F", u, 1.3, g, w=1.2, h=1.4, shut=shut, frame=mat("CadreBois", "e8d8b8"))
    # balcon sur toute la façade
    BZ = 4.5
    box((2 * DX + 0.6, 1.5, 0.22), (0, -DY - 0.75, BZ), WOODD, group=g)
    for x in (-7.4, -2.5, 2.5, 7.4):
        between((x, -DY, BZ - 1.4), (x, -DY - 1.3, BZ - 0.1), 0.12, WOODD, verts=6, group=g, line=0.03)
    nb = 44
    for j in range(nb):
        x = -DX - 0.15 + (j + 0.5) * (2 * DX + 0.3) / nb
        box((0.24, 0.07, 1.0), (x, -DY - 1.42, BZ + 0.6), WOODL, group=g, line=0.02)
    box((2 * DX + 0.6, 0.2, 0.14), (0, -DY - 1.42, BZ + 1.15), WOODD, group=g, line=0.03)
    box((2 * DX + 0.6, 0.12, 0.12), (0, -DY - 1.42, BZ + 0.15), WOODD, group=g, line=0.02)
    for x in (-5.5, 0.0, 5.5):
        window("F", x, 5.2, g, w=1.3, h=1.6, shut=shut, frame=mat("CadreBois", "e8d8b8"), fl=False)
    for x in (-5.5, -1.8, 1.8, 5.5):
        flowers("F", x, BZ + 1.35, 2.4, g, n=1.42)
    for face in ("R", "L"):
        window(face, 0, 5.4, g, w=1.1, h=1.4, shut=shut, frame=mat("CadreBois", "e8d8b8"))
        window(face, -2.5, 1.4, g, w=1.0, h=1.2, shut=shut, frame=mat("CadreBois", "e8d8b8"), fl=False)
    woodpile(g, -1.6, 2.0, 1.3, n=0.65)
    rh = 3.4
    K._MATS["_gable"] = logs
    roof(g, mat("Bardeau", "5a4a40"), mat("Bardeau2", "6c5a4c"), rh=rh, ov=1.7, og=1.6, gable=logs,
         barge=WOODD, courses=8)
    for face in ("R", "L"):
        for k in range(9):
            u = -3.6 + k * 0.9
            hgt = rh * (1 - abs(u) / DY) - 0.2
            fbox(face, u, 0.06, H + hgt / 2, 0.14, 0.08, hgt, WOODD, g, line=0.02)
    chimney(g, 0, 4.5, 2.0, rh, m=mat("CheminPierre", "8f8a82"))


# ------------------------------------------------------------------ 1 : boulangerie
def bakery(g):
    plaster = mat("EnduitCreme", "f0dfbc")
    green = mat("VertBoutique", "2f6b4a")
    walls(g, plaster)
    box((2 * DX + 0.2, 2 * DY + 0.2, 0.25), (0, 0, 4.2), mat("Bandeau", "d8c8a4"), group=g, line=0.035)
    # vitrine
    fbox("F", -2.9, 0.05, 2.0, 7.0, 0.12, 3.0, green, g)
    fbox("F", -2.9, 0.04, 2.05, 6.3, 0.12, 2.3, GLASS, g, line=0)
    for k in range(1, 4):
        fbox("F", -2.9 - 3.15 + k * 1.575, 0.12, 2.05, 0.1, 0.1, 2.3, green, g, line=0.02)
    fbox("F", -2.9, 0.35, 0.65, 6.6, 0.6, 0.18, green, g, line=0.03)
    # pains en vitrine (étagère devant la vitre)
    for k in range(9):
        p, _ = face_xf("F", -5.8 + k * 0.72, 0.42, 0.92)
        sphere(0.3, p, mat("Pain", "d4903c"), sc=(1.3, 0.8, 0.6), seg=8, group=g, line=0.02)
    # enseigne et store rayé
    fbox("F", -2.9, 0.12, 4.05, 7.2, 0.18, 0.75, green, g, line=0.04)
    for k in range(7):
        p, _ = face_xf("F", -5.4 + k * 0.83, 0.25, 4.05)
        sphere(0.25, p, mat("Dore", "e8b84a"), sc=(1.4, 0.4, 0.7), seg=8, group=g, line=0.015)
    RED, WHT = mat("StoreRouge", "d8352c"), mat("StoreBlanc", "f6f2e8")
    n = 12
    for k in range(n):
        u0 = -6.4 + k * 7.0 / n
        um = u0 + 7.0 / n / 2
        m = RED if k % 2 == 0 else WHT
        mesh([face_xf("F", u0, 0.0, 3.6)[0], face_xf("F", u0 + 7 / n, 0.0, 3.6)[0],
              face_xf("F", u0 + 7 / n, 1.8, 2.9)[0], face_xf("F", u0, 1.8, 2.9)[0]], [[0, 1, 2, 3]], m, group=g,
             thick=0.05, line=0.025)
        mesh([face_xf("F", u0, 1.8, 2.9)[0], face_xf("F", u0 + 7 / n, 1.8, 2.9)[0],
              face_xf("F", um, 1.8, 2.45)[0]], [[0, 1, 2]], m, group=g, thick=0.04, line=0.02)
    door("F", 3.8, g, w=1.5, h=2.7, m=green, frame=mat("Cadre", "f4efe2"))
    fbox("F", 3.8, 0.05, 2.0, 0.9, 0.1, 1.1, GLASS, g, line=0)
    window("F", 6.6, 1.3, g, w=1.0, h=1.5, shut=mat("VoletBleu", "3f6fa8"), fl=False)
    # enseigne suspendue (bretzel doré) sur potence
    between(face_xf("F", 5.5, 0.0, 4.9)[0], face_xf("F", 5.5, 1.5, 4.9)[0], 0.05, IRON, verts=6, group=g, line=0.015)
    between(face_xf("F", 5.5, 0.0, 4.3)[0], face_xf("F", 5.5, 1.1, 4.9)[0], 0.035, IRON, verts=6, group=g, line=0.01)
    for a in range(10):
        t = 2 * math.pi * a / 10
        p, _ = face_xf("F", 5.5 + math.cos(t) * 0.45, 1.3, 4.1 + math.sin(t) * 0.38)
        sphere(0.15, p, mat("Bretzel", "c87a2c"), seg=6, group=g, line=0.015)
    # étage
    for u in (-5.0, 0.0, 5.0):
        window("F", u, 5.3, g, w=1.3, h=1.7, shut=mat("VoletBleu", "3f6fa8"))
    for face in ("R", "L"):
        window(face, 0, 5.3, g, w=1.2, h=1.5, shut=mat("VoletBleu", "3f6fa8"))
        window(face, 1.5, 1.4, g, w=1.1, h=1.4, shut=mat("VoletBleu", "3f6fa8"), fl=False)
    # table devant la boutique avec paniers de pains
    p, _ = face_xf("F", 1.0, 1.2, 0.85)
    box((1.8, 0.8, 0.1), p, WOODL, group=g, line=0.03)
    for s in (-1, 1):
        for t in (-1, 1):
            q, _ = face_xf("F", 1.0 + s * 0.8, 1.2 + t * 0.3, 0.42)
            box((0.08, 0.08, 0.84), q, WOOD, group=g, line=0.02)
    for s in (-0.45, 0.45):
        q, _ = face_xf("F", 1.0 + s, 1.2, 1.05)
        cyl(0.35, 0.3, q, mat("Osier", "b0844c"), r2=0.42, verts=10, group=g, line=0.02)
        for j in range(3):
            q2, _ = face_xf("F", 1.0 + s + (j - 1) * 0.18, 1.2, 1.28)
            sphere(0.17, q2, mat("Pain", "d4903c"), sc=(1.5, 0.7, 0.6), seg=8, group=g, line=0.015)
    rh = 4.2
    roof(g, mat("Tuile", "b8532f"), mat("Tuile2", "a44a2a"), rh=rh, ov=0.9, og=0.6, gable=plaster)
    chimney(g, 1, -4.5, 2.2, rh)


# ------------------------------------------------------------------ 2 : auberge à colombages
def inn(g):
    plaster = mat("EnduitClair", "f2e6cc")
    beam = mat("Poutre", "6a4226")
    walls(g, plaster)
    box((2 * DX + 0.3, 2 * DY + 0.3, 0.3), (0, 0, 4.2), beam, group=g, line=0.04)
    box((2 * DX + 0.3, 2 * DY + 0.3, 0.26), (0, 0, H - 0.1), beam, group=g, line=0.04)
    for face, span in (("F", DX), ("R", DY), ("L", DY), ("B", DX)):
        npost = 7 if face in "FB" else 5
        us = [-span + 0.15 + k * (2 * span - 0.3) / (npost - 1) for k in range(npost)]
        for u in us:
            fbox(face, u, 0.06, (4.2 + H) / 2, 0.3, 0.16, H - 4.2, beam, g, line=0.03)
        for k in range(npost - 1):
            if face == "F" and k in (2, 3):
                continue
            a, b = us[k] + 0.15, us[k + 1] - 0.15
            d = 1 if k % 2 else -1
            p0, _ = face_xf(face, a if d > 0 else b, 0.05, 4.35)
            p1, _ = face_xf(face, b if d > 0 else a, 0.05, H - 0.25)
            between(p0, p1, 0.12, beam, verts=4, group=g, line=0.025)
        if face != "F":
            for k in range(npost - 1):
                p0, _ = face_xf(face, us[k], 0.05, 6.55)
                p1, _ = face_xf(face, us[k + 1], 0.05, 6.55)
                between(p0, p1, 0.11, beam, verts=4, group=g, line=0.02)
    door("F", -2.0, g, w=2.2, h=3.1, m=mat("PorteChene", "7a4a28"), arch=True)
    for s in (-1, 1):                                  # lanternes
        p, _ = face_xf("F", -2.0 + s * 1.85, 0.25, 2.9)
        box((0.36, 0.36, 0.5), p, WARM, group=g, line=0.03)
        box((0.48, 0.48, 0.1), (p[0], p[1], p[2] + 0.3), IRON, group=g, line=0.02)
        box((0.12, 0.3, 0.12), (p[0], p[1] + 0.2, p[2] + 0.15), IRON, group=g, line=0.01)
    for u in (-6.1, 2.4, 5.6):
        window("F", u, 1.3, g, w=1.2, h=1.5, frame=beam)
    for u in (-6.1, -3.3, 3.3, 6.1):
        window("F", u, 5.3, g, w=1.1, h=1.5, frame=beam)
    # potence et enseigne à chope
    pt = lambda n, z: face_xf("F", 0.6, n, z)[0]
    between(pt(0, 6.2), pt(1.9, 6.2), 0.06, IRON, verts=6, group=g, line=0.015)
    between(pt(0, 5.5), pt(1.4, 6.2), 0.04, IRON, verts=6, group=g, line=0.01)
    for k in range(5):
        a = math.pi * k / 4
        p, _ = face_xf("F", 0.6, 0.9 + math.cos(a) * 0.3, 6.45 + math.sin(a) * 0.25)
        sphere(0.06, p, IRON, seg=6, group=g, line=0)
    for s in (-0.4, 0.4):
        between(pt(1.4 + s, 6.2), pt(1.4 + s, 5.95), 0.02, IRON, verts=4, group=g, line=0)
    sp, rz = face_xf("F", 0.6, 1.4, 5.25)
    box((0.1, 1.3, 1.4), sp, mat("Panneau", "5a3a22"), rot=(0, 0, rz + math.pi / 2), group=g, line=0.035)
    for s in (-1, 1):
        mp, _ = face_xf("F", 0.6 + s * 0.08, 1.4, 5.2)
        cyl(0.26, 0.6, mp, mat("Chope", "c8903c"), verts=10, group=g, line=0.02)
        sphere(0.24, (mp[0], mp[1], mp[2] + 0.35), mat("Mousse", "fbf6e8"), sc=(1.1, 1.1, 0.6), seg=8, group=g,
               line=0.015)
    # tonneaux
    for u, z in ((1.0, 0.55), (1.9, 0.55), (1.45, 1.5)):
        p, _ = face_xf("F", u, 0.9, z)
        cyl(0.42, 0.95, p, mat("Tonneau", "9a6236"), rot=(0, 0, 0), verts=12, group=g, line=0.025)
        for dz in (-0.3, 0.3):
            cyl(0.45, 0.08, (p[0], p[1], p[2] + dz), IRON, verts=12, group=g, line=0)
    for face in ("R", "L"):
        window(face, 0, 5.3, g, w=1.1, h=1.5, frame=beam)
        window(face, -2.0, 1.4, g, w=1.1, h=1.4, frame=beam)
    rh = 4.6
    roof(g, mat("TuileBrune", "8e4a2e"), mat("TuileBrune2", "7c4028"), rh=rh, ov=1.0, og=0.8, gable=plaster,
         barge=beam)
    dormer(g, -3.5, rh, plaster, mat("TuileBrune", "8e4a2e"))
    dormer(g, 3.5, rh, plaster, mat("TuileBrune", "8e4a2e"))
    chimney(g, 2, 0.0, 2.4, rh)
    # lierre sur l'angle gauche
    for k in range(26):
        p, _ = face_xf("F", -DX + 0.3 + random.uniform(-0.2, 0.9), 0.15, random.uniform(0.6, 4.0 + k * 0.1))
        sphere(random.uniform(0.18, 0.3), p, random.choice([LEAF, mat("Lierre", "2f6e30")]), seg=5, group=g, line=0)


# ------------------------------------------------------------------ 3 : maison de bourg
def townhouse(g):
    plaster = mat("EnduitRose", "eab8a0")
    stone = mat("PierreTaille", "c9c0ae")
    shut = mat("VoletVert", "3f7f4a")
    walls(g, plaster)
    box((2 * DX + 0.2, 2 * DY + 0.2, 0.22), (0, 0, 4.3), stone, group=g, line=0.035)
    box((2 * DX + 0.4, 2 * DY + 0.4, 0.3), (0, 0, H - 0.05), stone, group=g, line=0.04)
    for face, span in (("F", DX), ("R", DY), ("L", DY), ("B", DX)):
        for s in (-1, 1):
            for k in range(11):
                long = k % 2 == 0
                fbox(face, s * (span - (0.55 if long else 0.35)), 0.04, 0.85 + k * 0.74, 1.1 if long else 0.7, 0.12,
                     0.62, stone, g, line=0.025)
    door("F", 0.0, g, w=1.6, h=2.8, m=mat("PorteBleue", "35567a"), frame=stone)
    # auvent de la porte
    for s in (-1, 1):
        mesh([face_xf("F", 0, 0, 3.75)[0], face_xf("F", s * 1.4, 0, 3.3)[0], face_xf("F", s * 1.4, 1.1, 3.3)[0],
              face_xf("F", 0, 1.1, 3.75)[0]], [[0, 1, 2, 3]], mat("Ardoise", "4f5866"), group=g, thick=0.1)
        between(face_xf("F", s * 1.2, 0, 2.7)[0], face_xf("F", s * 1.2, 0.9, 3.3)[0], 0.05, IRON, verts=5, group=g,
                line=0.01)
    for u in (-5.3, -2.7, 2.7, 5.3):
        window("F", u, 1.3, g, w=1.1, h=1.7, shut=shut, frame=stone, fl=abs(u) > 3)
    for u in (-5.3, -2.7, 0.0, 2.7, 5.3):
        window("F", u, 5.3, g, w=1.1, h=1.8, shut=shut, frame=stone)
    for face in ("R", "L"):
        for u in (-2.2, 2.2):
            window(face, u, 5.3, g, w=1.1, h=1.7, shut=shut, frame=stone)
        window(face, 0, 1.4, g, w=1.1, h=1.6, shut=shut, frame=stone, fl=False)
    # banc et pots de fleurs
    p, _ = face_xf("F", -4.0, 0.7, 0.5)
    box((2.0, 0.5, 0.1), p, WOOD, group=g, line=0.03)
    for s in (-1, 1):
        q, _ = face_xf("F", -4.0 + s * 0.85, 0.7, 0.25)
        box((0.1, 0.45, 0.5), q, WOODD, group=g, line=0.02)
    q, _ = face_xf("F", -4.0, 0.33, 0.85)
    box((2.0, 0.08, 0.5), q, WOOD, group=g, line=0.02)
    for u in (-1.6, 1.6, 4.0):
        q, _ = face_xf("F", u, 0.55, 0.3)
        cyl(0.3, 0.6, q, mat("TerreCuite", "c0603a"), r2=0.38, verts=10, group=g, line=0.02)
        sphere(0.42, (q[0], q[1], q[2] + 0.55), LEAF, seg=8, group=g, line=0.02)
        for j in range(3):
            sphere(0.12, (q[0] + random.uniform(-0.25, 0.25), q[1] - 0.25, q[2] + 0.6 + random.uniform(0, 0.25)),
                   random.choice(FLOW), seg=6, group=g, line=0.01)
    rh = 4.4
    roof(g, mat("Ardoise", "4f5866"), mat("Ardoise2", "5d6878"), rh=rh, ov=0.8, og=0.5, gable=plaster, courses=8)
    dormer(g, 0.0, rh, plaster, mat("Ardoise", "4f5866"), shut=shut)
    chimney(g, 3, -5.0, -2.0, rh)
    chimney(g, "3b", 5.0, -2.0, rh)


for k, fn in enumerate((chalet, bakery, inn, townhouse)):
    g = f"Maison{k}"
    fn(g)
    K.ORIGINS[g] = ((k - 1.5) * 22, 0, 0)

for k, v in CHIM.items():
    print("BLENDER cheminée", k, "three", (round(v[0], 2), round(v[2], 2), round(-v[1], 2)))
K.export("houses", views=(0, 30, 150), target=(0, 0, 6), dist=95, lens=40, elev=10)
