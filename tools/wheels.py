"""Roues qui tournent : pour chaque vue du pilote, fabrique 4 images où les pneus tournent.

Usage : python tools/wheels.py fox
Lit assets/img/sprites/<nom>_<i>.png et écrit <nom>_<i>_r<p>.png (p = 0..3, phase de rotation).
Les pneus sont repérés comme les zones sombres et grises du bas de l'image.
- pneu vu de profil (il a un moyeu gris au milieu) : crampons ajoutés qui tournent autour du moyeu ;
- pneu vu de face ou de dos : on fait défiler les crampons dessinés, d'une période de crampon par cycle.
"""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

name = sys.argv[1]
base = 'assets/img/sprites/'
meta = json.load(open(base + name + '.json', encoding='utf-8'))
PH = 4
# sens de la vue : le nez du kart vers la gauche (-1) ou la droite (+1) ; vue de face (+1) ou de dos (-1)
FACING = {0: 0, 1: -1, 2: -1, 3: -1, 4: 0, 5: 1, 6: 1, 7: 1, 8: 0, 9: 0}
FRONT = {0: 1, 1: 1, 2: 1, 3: -1, 4: -1, 5: -1, 6: 1, 7: 1, 8: -1, 9: -1}


def period(lum):
    """période des crampons (en pixels) par autocorrélation du profil vertical"""
    x = lum - lum.mean()
    lags = range(1, min(45, len(x) // 2))
    ac = np.array([np.dot(x[:-l], x[l:]) / (len(x) - l) for l in lags])
    neg = np.nonzero(ac < 0)[0]                      # après le premier passage sous zéro,
    if not len(neg): return 12
    st = neg[0]
    return int(lags[st + np.argmax(ac[st:])])        # le pic suivant donne l'écart entre deux crampons


for i in range(len(meta['frames'])):
    im = np.asarray(Image.open(f'{base}{name}_{i}.png').convert('RGBA')).astype(np.float32)
    h, w = im.shape[:2]
    rgb, a = im[..., :3], im[..., 3]
    mx, mn = rgb.max(-1), rgb.min(-1)
    yy, xx = np.mgrid[0:h, 0:w]
    m = (mx < 95) & (mx - mn < 38) & (a > 200) & (yy > h * 0.5)
    m = ndimage.binary_opening(m, iterations=2)          # enlève les traits de contour fins
    lab, n = ndimage.label(m)
    comps = []
    for c in range(1, n + 1):
        cm = lab == c
        area = cm.sum()
        if area < 250: continue
        filled = ndimage.binary_fill_holes(cm)
        ys, xs = np.nonzero(cm)
        prof = filled.sum() > area * 1.12                 # un trou au milieu = moyeu = pneu de profil
        comps.append((cm, prof, xs.mean(), ys.mean(), np.ptp(xs) + 1, np.ptp(ys) + 1, ys.min(), ys.max()))
    soft = ndimage.gaussian_filter(sum((c[0] for c in comps), np.zeros((h, w), bool)).astype(np.float32), 0.8)
    lum = rgb.mean(-1)
    kinds = []
    for p in range(PH):
        out = rgb.copy()
        for cm, prof, cx, cy, cw, ch, y0, y1 in comps:
            if prof:
                sgn = FACING[i] or 1
                ang = np.arctan2((yy - cy) / (ch / 2), (xx - cx) / (cw / 2))
                v = ndimage.gaussian_filter(np.sin(ang * 10 + sgn * p / PH * 2 * np.pi), 0.6)
                out = np.where(cm[..., None], np.clip(rgb + (v * 24)[..., None], 0, 255), out)
            else:
                # profil vertical moyen des crampons, puis décalage d'un quart de période par phase
                rows = np.array([lum[y][cm[y]].mean() if cm[y].any() else 0 for y in range(y0, y1 + 1)])
                P = period(rows)
                sh = FRONT[i] * p * P / PH                   # face : le pneu défile vers le bas ; dos : vers le haut
                crop = rgb[y0:y1 + 1]
                moved = ndimage.shift(crop, (sh, 0, 0), order=1, mode='wrap')
                mm = ndimage.shift(cm[y0:y1 + 1].astype(np.float32), (sh, 0), order=1, mode='wrap') > 0.99
                full = rgb.copy(); full[y0:y1 + 1] = moved
                ok = np.zeros_like(cm); ok[y0:y1 + 1] = mm      # on ne prend que des pixels venus du pneu lui-même
                out = np.where((cm & ok)[..., None], full, out)
                if p == 0: kinds.append(P)
        out = rgb + (out - rgb) * soft[..., None]
        res = im.copy(); res[..., :3] = out
        Image.fromarray(res.astype(np.uint8), 'RGBA').save(f'{base}{name}_{i}_r{p}.png', optimize=True)
    print(i, 'pneus :', len(comps), 'de profil :', sum(c[1] for c in comps), 'périodes :', kinds)
