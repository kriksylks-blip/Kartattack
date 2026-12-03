"""Prépare les images Flow (assets/raw) pour le jeu (assets/img).

- décors : fond magenta retiré (transparence + nettoyage du liseré rose), recadrés au plus juste, PNG
- textures : recadrées et réduites (le jeu les répète en miroir : pas de couture)
- panorama : les deux images bout à bout, fondues aux deux raccords pour boucler sur 360°

python tools/process.py
"""
import json, os
import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), '..')
RAW, OUT = os.path.join(ROOT, 'assets', 'raw'), os.path.join(ROOT, 'assets', 'img')
os.makedirs(OUT, exist_ok=True)

# variante retenue pour chaque image (relue sur planche le 30/11)
PICK = {
    'spr_pine1': 2, 'spr_pine2': 1, 'spr_oak': 2, 'spr_bush': 2, 'spr_rock': 1, 'spr_chalet': 2,
    'spr_stand': 1, 'spr_cow': 1, 'spr_balloon': 1, 'spr_arch': 2,
    'tex_asphalt': 1, 'tex_grass': 1, 'tex_dirt': 1,
    'pano_a': 1, 'pano_b': 1,
    'bar_wood': 1, 'bar_tyres': 2, 'bar_hay': 1,  # pneus 1 (vus de face) refusés le 30/11
    'spr_castle': 2, 'spr_mill': 1, 'spr_chapel': 2, 'spr_sails': 1,
    'spr_portal': 1, 'tex_tunnel': 2,
    # 03/12 : décor en volume (barrières, village, train) et touffes d'herbe
    'tex_wood2': 1, 'tex_hay': 1, 'tex_roof': 2, 'tex_plaster': 2,
    'fac_chalet': 1, 'fac_bakery': 1, 'fac_inn': 1, 'fac_house': 1,
    'trn_loco_side': 2, 'trn_wagon_side': 2, 'trn_loco_front': 1,
    'spr_tuft': 1, 'spr_flowers': 1,
    # 03/12 : animaux, tous tournés vers la droite
    'spr_cow2': 1, 'spr_sheep': 2, 'spr_goat': 2, 'spr_pig': 1, 'spr_hen': 2, 'spr_ducks': 1,
}
# effets : toutes les variantes sont gardées (fx_<nom>_<n>.png)
FX = {'fx_smoke': [1, 2], 'fx_flame_back': [1, 2], 'fx_flame_back_blue': [1, 2], 'fx_flame_side': [1, 2], 'fx_flame_side_blue': [1, 2]}
raw = lambda k: Image.open(os.path.join(RAW, f'{k}_{PICK[k]}.jpg')).convert('RGB')


def unmagenta(im, max_h=420, full_width=False):
    a = np.asarray(im).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # « magentitude » : rouge et bleu forts, vert faible
    m = np.minimum(r, b) - g
    alpha = np.clip((150 - m) / 90, 0, 1)            # m >= 150 : fond ; m <= 60 : objet
    # retirer la teinte rose des bords
    spill = np.clip(np.minimum(r, b) - g - 20, 0, None) * (alpha < 1)
    a[..., 0] -= spill * 0.8; a[..., 2] -= spill * 0.8
    # rogner d'un pixel le bord de la transparence
    al = alpha.copy()
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        al = np.minimum(al, np.roll(alpha, (dy, dx), (0, 1)))
    rgba = np.dstack([np.clip(a, 0, 255), al * 255]).astype(np.uint8)
    out = Image.fromarray(rgba, 'RGBA')
    ys, xs = np.where(al > 0.05)
    # barrières : toute la largeur est gardée (elles se répètent), seules les lignes vides du haut et du bas partent
    out = out.crop((0 if full_width else xs.min(), ys.min(), out.width if full_width else xs.max() + 1, ys.max() + 1))
    if out.height > max_h:
        out = out.resize((round(out.width * max_h / out.height), max_h), Image.LANCZOS)
    return out


def ground_row(im):
    """Hauteur relative de l'horizon : première ligne (en remontant) qui n'est plus de la prairie unie."""
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    rows = a.mean(axis=1)
    std = a.std(axis=1).mean(axis=1)
    h = a.shape[0]
    y = h - 1
    while y > 0 and rows[y, 1] > rows[y, 2] + 15 and std[y] < 22:
        y -= 1
    return (y + 1) / h


meta = {}
for k in PICK:
    if k.startswith('bar_'):
        im = unmagenta(raw(k), 256, full_width=True)
        im.save(os.path.join(OUT, k + '.png'), optimize=True)
        meta[k] = {'w': im.width, 'h': im.height}
    elif k.startswith('spr_'):
        im = unmagenta(raw(k), 512 if k in ('spr_stand', 'spr_arch', 'spr_portal') else 420)
        im.save(os.path.join(OUT, k + '.png'), optimize=True)
        meta[k] = {'w': im.width, 'h': im.height}
        if k == 'spr_portal':
            # ouverture du tunnel : zone transparente qui touche le bas, mesurée en fractions de l'image
            al = np.asarray(im)[..., 3] < 128
            h, w = al.shape
            row = al[h - 3]                                   # juste au-dessus du bas
            mid = w // 2
            l = mid
            while l > 0 and row[l - 1]: l -= 1
            r = mid
            while r < w - 1 and row[r + 1]: r += 1
            t = h - 3
            while t > 0 and al[t - 1, mid]: t -= 1
            meta[k].update({'openL': round(l / w, 4), 'openR': round((r + 1) / w, 4), 'openTop': round(t / h, 4)})
    elif k.startswith('fac_') or k.startswith('trn_'):
        # façades et flancs du train : image entière, collée sur une face de bloc 3D
        im = raw(k).resize((1024, 572), Image.LANCZOS)
        im.save(os.path.join(OUT, k + '.jpg'), quality=86)
        meta[k] = {'w': im.width, 'h': im.height}
    elif k.startswith('tex_'):
        im = raw(k)
        if k == 'tex_fence':
            im = im.resize((768, 428), Image.LANCZOS)
        else:
            m = min(im.size); im = im.crop((0, 0, m, m)).resize((512, 512), Image.LANCZOS)
        im.save(os.path.join(OUT, k + '.jpg'), quality=88)
        meta[k] = {'w': im.width, 'h': im.height}

for k, vs in FX.items():
    for v in vs:
        im = unmagenta(Image.open(os.path.join(RAW, f'{k}_{v}.jpg')).convert('RGB'), 256)
        im.save(os.path.join(OUT, f'{k}_{v}.png'), optimize=True)
        meta[f'{k}_{v}'] = {'w': im.width, 'h': im.height}

# panorama : A + B, fondus aux raccords (A->B au milieu, B->A au bord, pour boucler)
A, B = raw('pano_a'), raw('pano_b')
H = 768
A = A.resize((round(A.width * H / A.height), H), Image.LANCZOS)
B = B.resize((round(B.width * H / B.height), H), Image.LANCZOS)
F = 200  # largeur du fondu
a, b = np.asarray(A).astype(np.float32), np.asarray(B).astype(np.float32)
t = np.linspace(0, 1, F)[None, :, None]
mid = a[:, -F:] * (1 - t) + b[:, :F] * t           # fin de A -> début de B
wrap = b[:, -F:] * (1 - t) + a[:, :F] * t          # fin de B -> début de A
pano = np.concatenate([wrap[:, F // 2:], a[:, F:-F], mid, b[:, F:-F], wrap[:, :F // 2]], axis=1)
P = Image.fromarray(pano.clip(0, 255).astype(np.uint8))
P.save(os.path.join(OUT, 'pano.jpg'), quality=86)
meta['pano'] = {'w': P.width, 'h': P.height, 'horizon': round((ground_row(A) + ground_row(B)) / 2, 3),
                'sky': [int(v) for v in np.asarray(P)[:8].reshape(-1, 3).mean(0)]}

json.dump(meta, open(os.path.join(OUT, 'meta.json'), 'w'), indent=1)
print(json.dumps(meta['pano']), len(meta), 'images')
