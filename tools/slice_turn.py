"""Découpe une planche « 8 angles » (2 rangées de 4, fond magenta) en 8 sprites détourés.

python tools/slice_turn.py assets/raw/fox_turn_2.jpg fox
-> assets/img/sprites/fox_0.png ... fox_7.png + assets/img/sprites/fox.json

Ordre de la planche (tour complet) : 0 face, 1 trois-quarts avant (nez à gauche), 2 profil (nez à gauche),
3 trois-quarts arrière (nez à gauche, s'éloigne), 4 dos, 5 trois-quarts arrière (nez à droite),
6 profil (nez à droite), 7 trois-quarts avant (nez à droite).
Toutes les vues gardent la même échelle (aucun redimensionnement) : le jeu utilise un seul rapport pixels/mètre.
"""
import json, os, sys
import numpy as np
from PIL import Image

src, name = sys.argv[1], sys.argv[2]
# --mirror : les vues 5, 6, 7 (côté droit) sont les miroirs des vues 3, 2, 1 (15/12 : Flow inverse souvent la rangée du bas)
MIRROR = '--mirror' in sys.argv
ROOT = os.path.join(os.path.dirname(__file__), '..')
OUT = os.path.join(ROOT, 'assets', 'img', 'sprites')
os.makedirs(OUT, exist_ok=True)

a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
m = np.minimum(r, b) - g                                  # « magentitude »
alpha = np.clip((150 - m) / 90, 0, 1)
spill = np.clip(np.minimum(r, b) - g - 20, 0, None) * (alpha < 1)
a[..., 0] -= spill * 0.8; a[..., 2] -= spill * 0.8
al = alpha.copy()
for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
    al = np.minimum(al, np.roll(alpha, (dy, dx), (0, 1)))
rgba = np.dstack([np.clip(a, 0, 255), al * 255]).astype(np.uint8)
occ = al > 0.3
H, W = occ.shape


def segments(profile, min_gap, min_len):
    """Plages occupées d'un profil, en fusionnant les trous plus petits que min_gap."""
    on = profile > 0
    segs, s = [], None
    for i, v in enumerate(on):
        if v and s is None: s = i
        if not v and s is not None: segs.append([s, i]); s = None
    if s is not None: segs.append([s, len(on)])
    merged = []
    for sg in segs:
        if merged and sg[0] - merged[-1][1] < min_gap: merged[-1][1] = sg[1]
        else: merged.append(sg)
    return [sg for sg in merged if sg[1] - sg[0] >= min_len]


rows = segments(occ.sum(axis=1), 12, 40)
assert len(rows) == 2, f'{len(rows)} rangées trouvées au lieu de 2'
views = []
for (y0, y1) in rows:
    cols = segments(occ[y0:y1].sum(axis=0), 6, 30)
    # s'il y a plus de 4 plages (queue ou écharpe détachée), on fusionne les plus proches
    while len(cols) > 4:
        gaps = [cols[i + 1][0] - cols[i][1] for i in range(len(cols) - 1)]
        i = int(np.argmin(gaps)); cols[i][1] = cols[i + 1][1]; del cols[i + 1]
    # s'il y en a moins (deux vues qui se touchent), on coupe la plus large là où il y a le moins de dessin
    prof = occ[y0:y1].sum(axis=0)
    while len(cols) < 4:
        i = int(np.argmax([c[1] - c[0] for c in cols])); c0, c1 = cols[i]
        lo, hi = c0 + (c1 - c0) // 5, c1 - (c1 - c0) // 5
        cut = lo + int(np.argmin(prof[lo:hi]))
        cols[i:i + 1] = [[c0, cut], [cut, c1]]
    assert len(cols) == 4, f'{len(cols)} vues dans une rangée au lieu de 4'
    for (x0, x1) in cols:
        sub = occ[y0:y1, x0:x1]
        ys = np.where(sub.any(axis=1))[0]
        views.append((x0, y0 + ys.min(), x1, y0 + ys.max() + 1))

meta = {'frames': []}
for n, (x0, y0, x1, y1) in enumerate(views):
    im = Image.fromarray(rgba[y0:y1, x0:x1], 'RGBA')
    if MIRROR and n >= 5:
        x0, y0, x1, y1 = views[8 - n]
        im = Image.fromarray(rgba[y0:y1, x0:x1], 'RGBA').transpose(Image.FLIP_LEFT_RIGHT)
    im.save(os.path.join(OUT, f'{name}_{n}.png'), optimize=True)
    meta['frames'].append({'w': im.width, 'h': im.height})
json.dump(meta, open(os.path.join(OUT, f'{name}.json'), 'w'), indent=1)
print(name, [(f['w'], f['h']) for f in meta['frames']])
