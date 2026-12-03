"""Masque de l'écharpe pour la faire flotter au vent dans le jeu.

Usage : python tools/scarf.py fox
Écrit assets/img/sprites/<nom>_<i>_scarf.png : niveau de gris = liberté de mouvement
(0 = fixe, 255 = bout de l'écharpe qui flotte le plus). Le jeu déplace les pixels de la texture
selon ce masque (onde qui court le long de l'écharpe).
On repère le rouge vif de l'écharpe dans la moitié haute (pour ne pas prendre les feux arrière),
puis on élargit un peu la zone dans le vide autour, pour que l'écharpe puisse s'y déplacer.
"""
import sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

name = sys.argv[1]
base = 'assets/img/sprites/'
meta = json.load(open(base + name + '.json', encoding='utf-8'))
for i in range(len(meta['frames'])):
    im = np.asarray(Image.open(f'{base}{name}_{i}.png').convert('RGBA')).astype(np.float32)
    h, w = im.shape[:2]
    r, g, b, a = im[..., 0], im[..., 1], im[..., 2], im[..., 3]
    yy, xx = np.mgrid[0:h, 0:w]
    red = (r > 160) & (g < 0.4 * r) & (b < 0.45 * r) & (a > 128) & (yy < h * 0.6) & (yy > h * 0.25)
    red = ndimage.binary_opening(red, iterations=2)   # enlève les traits de contour rougeâtres
    lab, n = ndimage.label(red)
    keep = np.zeros_like(red)
    for c in range(1, n + 1):
        if (lab == c).sum() > 200: keep |= lab == c
    if not keep.any():
        Image.fromarray(np.zeros((h, w), np.uint8)).save(f'{base}{name}_{i}_scarf.png'); print(i, 'pas d\'écharpe'); continue
    # le nœud = point de l'écharpe le plus proche de l'axe du personnage ; le bout = le plus loin
    ys, xs = np.nonzero(keep)
    cx = w / 2
    knot = np.array([ys[np.argmin(np.abs(xs - cx))], xs[np.argmin(np.abs(xs - cx))]])
    d = np.hypot(yy - knot[0], xx - knot[1])
    dmax = d[keep].max()
    free = np.clip((d - dmax * 0.25) / (dmax * 0.75), 0, 1) ** 1.2   # 0 au nœud, 1 au bout
    # zone élargie (écharpe + vide autour) pour laisser de la place au mouvement
    grow = ndimage.binary_dilation(keep, iterations=10) & ((a < 40) | keep)
    soft = ndimage.gaussian_filter(grow.astype(np.float32), 3)
    m = np.clip(soft * 1.6, 0, 1) * free
    Image.fromarray((m * 255).astype(np.uint8)).save(f'{base}{name}_{i}_scarf.png', optimize=True)
    print(i, 'écharpe :', int(keep.sum()), 'px')
