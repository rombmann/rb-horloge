"""Controle d'alignement des rendus Inventor contre le cadran Python (tolerance +-1 px a 1170 px).

Mesure dans les images (sans rien supposer du modele) :
  - centre de la boite (bord exterieur, rendu brut transparent)
  - centre du sous-cadran et de l'anneau du tourbillon (ajustement de cercle sur le rehaut argent)
  - centres des champs blancs JOUR / DATE / MOIS et du disque de lune
  - centre du rubis des aiguilles (hm) et du rubis de la cage (tb)
puis compare aux positions de tools/dial.py (1 unite = 4,5 px a 1170 px).
Usage : py tools/inventor_check.py
"""
import os, sys, math
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import dial
R = os.path.join(HERE, '..', 'renders')
K = 4.5  # px par unite dial.py a 1170 px

def px0(u): return (u[0] * K - 0.5, u[1] * K - 0.5)                # coordonnee continue -> indice pixel

def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(float)

def fit_circle(pts):
    x, y = pts[:, 0], pts[:, 1]
    A = np.c_[2 * x, 2 * y, np.ones(len(x))]
    c = np.linalg.lstsq(A, x * x + y * y, rcond=None)[0]
    return c[0], c[1], math.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)

def ring(img, c, r, band=10):
    """points de luminosite max le long de rayons, au voisinage du rayon r"""
    lum = img.mean(-1); pts = []
    for a in np.linspace(0, 2 * np.pi, 180, endpoint=False):
        rs = np.arange(r - band, r + band, 0.5)
        xs = c[0] + rs * np.cos(a); ys = c[1] + rs * np.sin(a)
        v = lum[ys.round().astype(int), xs.round().astype(int)]
        if v.max() > 90:
            k = v.argmax(); pts.append((xs[k], ys[k]))
    return fit_circle(np.array(pts))

def blob(img, c, half, test):
    x0, y0 = int(c[0] - half[0]), int(c[1] - half[1])
    sub = img[y0:int(c[1] + half[1]), x0:int(c[0] + half[0])]
    m = test(sub)
    ys, xs = np.nonzero(m)
    return xs.mean() + x0, ys.mean() + y0, (xs.min() + x0, ys.min() + y0, xs.max() + x0, ys.max() + y0)

def edges(img, c, half, thr=175):
    """centre d'un champ clair par ses bords (mediane des bords de chaque ligne / colonne) :
    insensible a une ombre ou a un index qui touche un coin, contrairement au barycentre"""
    x0, y0 = int(c[0] - half[0]), int(c[1] - half[1])
    m = img[y0:int(c[1] + half[1]), x0:int(c[0] + half[0])].mean(-1) > thr
    rows = [np.nonzero(r)[0] for r in m]; cols = [np.nonzero(k)[0] for k in m.T]
    ys = [i for i, r in enumerate(rows) if len(r) > m.shape[1] * 0.5]
    mid = (ys[0] + ys[-1]) / 2                       # bords gauche/droit pris sur la moitie basse du champ :
    L = [(rows[i].min(), rows[i].max()) for i in ys if i >= mid]  # l'ombre de la boite et l'index de 10 h touchent le coin haut-gauche
    T = [(k.min(), k.max()) for k in cols if len(k) > m.shape[0] * 0.3]
    l, r = np.median([a for a, b in L]), np.median([b for a, b in L])
    t, b = np.median([a for a, b in T]), np.median([b for a, b in T])
    return (l + r) / 2 + x0, (t + b) / 2 + y0

white = lambda s: (s.min(-1) > 175) & (s.max(-1) - s.min(-1) < 30)
navy = lambda s: (s[..., 2] > s[..., 0] + 12) & (s.mean(-1) < 90)
ruby = lambda s: (s[..., 0] > 80) & (s[..., 0] > 1.8 * s[..., 1]) & (s[..., 0] > 1.6 * s[..., 2])

REF = {}
MODE = ['ref']
def report(name, got, exp):
    if MODE[0] == 'ref':
        REF[name] = got
    elif name in REF:
        exp = REF[name]
    dx, dy = got[0] - exp[0], got[1] - exp[1]
    ok = 'OK ' if max(abs(dx), abs(dy)) <= 1.0 else 'ECART'
    print(f'  {ok} {name:26s} mesure ({got[0]:7.2f};{got[1]:7.2f})  attendu ({exp[0]:7.2f};{exp[1]:7.2f})  ecart ({dx:+.2f};{dy:+.2f}) px')

def check_bg(img, label):
    print(label)
    for nm, key in [('sous-cadran (rehaut)', 'hm'), ('anneau tourbillon', 'tb')]:
        c = px0(dial.HM_C if key == 'hm' else dial.TB_C)
        r = (50 if key == 'hm' else 42) * K
        cx, cy, rr = ring(img, c, r)
        report(nm + f' r={rr/K*22/129:.2f}mm', (cx, cy), c)
    for nm, key in [('guichet JOUR', 'day'), ('guichet DATE', 'date')]:
        x0, y0, x1, y1 = dial.R[key]; c = px0(((x0 + x1) / 2, (y0 + y1) / 2))
        cx, cy = edges(img, c, ((x1 - x0) / 2 * K + 6, (y1 - y0) / 2 * K + 6))
        report(nm, (cx, cy), c)
    x0, y0, x1, y1 = dial.R['month']; c = px0(((x0 + x1) / 2, y0 + 8))
    cx, cy = edges(img, c, ((x1 - x0) / 2 * K + 6, 9 * K))
    report('guichet MOIS', (cx, cy), c)
    c = px0(dial.MOON_C)
    cx, cy, bb = blob(img, c, (22 * K, 22 * K), navy)
    report('disque de lune', (cx, cy), c)

if __name__ == '__main__':
    raw = os.path.join(R, 'raw', 'bg.png')
    if os.path.exists(raw):
        a = np.asarray(Image.open(raw).convert('RGBA'))[..., 3] > 127
        ys, xs = np.nonzero(a)
        print('Boite (rendu brut 2340 px) : centre', ((xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2), 'attendu (1169.5, 1169.5) ; diametre', xs.max() - xs.min() + 1, 'attendu 2322.1')
    check_bg(np.asarray(dial.background().convert('RGB').resize((1170, 1170))).astype(float), 'Reference : cadran Python (dial.py)')
    MODE[0] = 'inv'
    check_bg(load(os.path.join(R, 'bg.png')), 'Inventor : renders/bg.png  (ecart mesure par rapport au cadran Python)')
    MODE[0] = 'ref'
    print('Rubis des aiguilles (hm)')
    for i in (0, 135):
        img = load(os.path.join(R, 'hm', f'{i:03d}.png'))
        c = px0(dial.HM_C); cx, cy, _ = blob(img, c, (8, 8), ruby); report(f'hm/{i:03d}.png', (cx, cy), c)
    print('Rubis de la cage (tb)')
    for j in (0, 30):
        img = load(os.path.join(R, 'tb', f'{j:03d}.png'))
        c = px0(dial.TB_C); cx, cy, _ = blob(img, c, (8, 8), ruby); report(f'tb/{j:03d}.png', (cx, cy), c)
