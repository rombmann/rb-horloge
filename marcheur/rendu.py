# -*- coding: utf-8 -*-
"""
Rendu du bandeau GIF de la signature : la paire de jambes du meilleur mécanisme, animée,
avec ses mesures et la courbe d'évolution. Dépendances : numpy, Pillow.

Format : 716 x 132 px, fond sombre (même charte que le cadran de la signature).
Seule la zone de gauche bouge : Pillow n'enregistre que la partie qui change entre deux images,
le fichier reste léger.
"""
import io, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import evolution as ev

L, H = 716, 132                 # taille du bandeau
ZL = 300                        # largeur de la zone animée
K = 2                           # sur-échantillonnage (anticrénelage)
IMAGES = 30                     # images par tour de manivelle
RETARD = 5                      # centièmes de seconde par image -> 1,5 s par tour

FOND = (13, 16, 21); TRAIT = (201, 209, 217); VERT = (106, 154, 74); GRIS = (123, 135, 148)
CLAIR = (232, 235, 239); SOMBRE = (58, 66, 76); GRIS2 = (154, 165, 177)

_POLICES = {
    "sans": ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", r"C:\Windows\Fonts\arial.ttf"],
    "gras": ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\arialbd.ttf"],
    "mono": ["/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", r"C:\Windows\Fonts\consolab.ttf"],
}


def police(nom, taille):
    for p in _POLICES[nom]:
        if os.path.exists(p):
            return ImageFont.truetype(p, taille)
    return ImageFont.load_default()


def _num(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def positions(genes, n=IMAGES):
    """Points des deux jambes (jambe + jambe symétrique qui partage la même manivelle)."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    p1, _ = ev.cinematique(genes[None, :], t)
    p2, _ = ev.cinematique(genes[None, :], math.pi - t)       # jambe miroir : même maneton C
    j1 = {k: (v[0][0], v[1][0]) for k, v in p1.items()}
    j2 = {k: (-v[0][0], v[1][0]) for k, v in p2.items()}
    return j1, j2


BARRES = [("O", "C"), ("A", "B"), ("C", "B"), ("A", "D"), ("C", "D"), ("A", "E"), ("B", "E"),
          ("E", "F"), ("D", "F"), ("F", "P"), ("D", "P")]


def _fond(e, s, espece, heure):
    im = Image.new("RGB", (L * K, H * K), FOND)
    d = ImageDraw.Draw(im)
    f = lambda n, t: police(n, t * K)
    x0 = (ZL + 14) * K
    d.line([(ZL * K, 10 * K), (ZL * K, (H - 10) * K)], fill=SOMBRE, width=K)
    d.text((x0, 10 * K), "LE MÉCANISME QUI APPREND À MARCHER", font=f("sans", 9), fill=GRIS)
    d.text((x0, 24 * K), f"Espèce n° {espece}  ·  génération {e.generation}", font=f("gras", 14), fill=CLAIR)
    lignes = [("PAS", f"{_num(s['pas'])} mm"), ("PLANÉITÉ AU SOL", f"{_num(s['planeite'], 2)} mm"),
              ("LEVÉE DU PIED", f"{_num(s['levee'])} mm"), ("HAUTEUR", f"{_num(s['hauteur'], 0)} mm")]
    for i, (k, v) in enumerate(lignes):
        y = (50 + i * 15) * K
        d.text((x0, y), k, font=f("sans", 8), fill=GRIS)
        d.text((x0 + 96 * K, y - 2 * K), v, font=f("mono", 11), fill=VERT if i == 0 else CLAIR)
    d.text((x0, (H - 18) * K), f"Inventé par un algorithme génétique, calculé dans le cloud (GitHub Actions) · {heure}",
           font=f("sans", 8), fill=GRIS2)
    # courbe d'évolution de la note
    cx0, cy0, cw, ch = (L - 196) * K, 46 * K, 180 * K, 46 * K
    d.text((cx0, 31 * K), "NOTE DE MARCHE", font=f("sans", 8), fill=GRIS)
    d.rectangle([cx0, cy0, cx0 + cw, cy0 + ch], outline=SOMBRE, width=K)
    hist = [h for h in e.historique if h[1] > 0]
    if len(hist) >= 2:
        g = np.array(hist, float)
        gx = np.log1p(g[:, 0]); gx = (gx - gx.min()) / max(gx.max() - gx.min(), 1e-9)
        gy = g[:, 1] / max(g[:, 1].max(), 1e-9)
        pts = [(cx0 + 2 * K + u * (cw - 4 * K), cy0 + ch - 2 * K - v * (ch - 6 * K)) for u, v in zip(gx, gy)]
        d.line(pts, fill=VERT, width=2 * K, joint="curve")
        d.text((cx0, cy0 + ch + 3 * K), "génération 1", font=f("sans", 7), fill=GRIS)
        t = f"{e.generation}"
        d.text((cx0 + cw - d.textlength(t, font=f("sans", 7)), cy0 + ch + 3 * K), t, font=f("sans", 7), fill=GRIS)
    return im


def _palette():
    """Palette fixe : chaque couleur de la charte et ses dégradés vers le fond (anticrénelage)."""
    coul = [TRAIT, VERT, GRIS, CLAIR, SOMBRE, GRIS2, (120, 130, 140), (52, 80, 40)]
    pal = [FOND]
    for c in coul:
        for k in range(1, 21):
            u = k / 20
            pal.append(tuple(round(f + u * (v - f)) for f, v in zip(FOND, c)))
    pal = pal[:256]
    im = Image.new("P", (1, 1))
    im.putpalette([x for c in pal for x in c] + [0] * (768 - 3 * len(pal)))
    return im


def gif(e, espece=1, heure=""):
    """Renvoie le GIF (bytes) du meilleur mécanisme de l'évolution e."""
    s = e.stats_meilleur()
    j1, j2 = positions(e.meilleur)
    tous = np.concatenate([np.concatenate([j[k][0] for k in j]) for j in (j1, j2)])
    tousy = np.concatenate([np.concatenate([j[k][1] for k in j]) for j in (j1, j2)])
    sol = float(min(j1["P"][1].min(), j2["P"][1].min()))
    marge = 10
    ech = min((ZL - 2 * marge) / (tous.max() - tous.min()), (H - 2 * marge - 6) / (tousy.max() - sol))
    ox = ZL / 2 - ech * (tous.max() + tous.min()) / 2
    oy = marge + ech * tousy.max()
    P = lambda x, y: ((ox + ech * x) * K, (oy - ech * y) * K)
    ysol = P(0, sol)[1] + 1.5 * K

    # défilement du sol : vitesse du pied pendant l'appui -> la jambe « marche »
    w = ev.mesures(e.meilleur[None, :])
    vit = s["pas"] / (ev.N * ev.APPUI) * ev.N / IMAGES        # mm par image
    px = j1["P"][0]
    sens = 1 if np.median(np.diff(px[px.size // 4: 3 * px.size // 4])) > 0 else -1
    dep = vit * IMAGES                                         # mm par tour
    pasr = dep / max(1, round(dep / 12))                       # espacement qui boucle exactement

    fond = _fond(e, s, espece, heure)
    traj1 = [P(x, y) for x, y in zip(*positions(e.meilleur, 72)[0]["P"])]
    traj2 = [P(x, y) for x, y in zip(*positions(e.meilleur, 72)[1]["P"])]
    images = []
    for i in range(IMAGES):
        im = fond.copy()
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, ZL * K - K, H * K], fill=FOND)
        # sol hachuré qui défile
        d.line([(4 * K, ysol), ((ZL - 4) * K, ysol)], fill=SOMBRE, width=K)
        dec = (sens * vit * i) % pasr
        x = tous.min() - 40 + dec
        while x < tous.max() + 40:
            a = P(x, sol)[0]
            if 4 * K < a < (ZL - 10) * K:
                d.line([(a, ysol), (a - 5 * K, ysol + 5 * K)], fill=SOMBRE, width=K)
            x += pasr
        for traj in (traj1, traj2):
            d.line(traj + traj[:1], fill=(52, 80, 40), width=2 * K)
        for j, coul in ((j2, (120, 130, 140)), (j1, TRAIT)):
            for a, b in BARRES:
                pa, pb = P(j[a][0][i], j[a][1][i]), P(j[b][0][i], j[b][1][i])
                d.line([pa, pb], fill=VERT if a == "O" else coul, width=2 * K)
            for k in "BCDEF":
                x0, y0 = P(j[k][0][i], j[k][1][i])
                d.ellipse([x0 - 2 * K, y0 - 2 * K, x0 + 2 * K, y0 + 2 * K], fill=FOND, outline=coul, width=K)
            x0, y0 = P(j["P"][0][i], j["P"][1][i])
            d.ellipse([x0 - 3 * K, y0 - 3 * K, x0 + 3 * K, y0 + 3 * K], fill=VERT)
        # bâti : pivots fixes O et A (triangles de liaison au bâti)
        for k in ("O", "A"):
            for j in (j1, j2):
                x0, y0 = P(j[k][0][0], j[k][1][0])
                d.polygon([(x0, y0), (x0 - 4 * K, y0 + 7 * K), (x0 + 4 * K, y0 + 7 * K)], outline=GRIS2)
                d.ellipse([x0 - 2 * K, y0 - 2 * K, x0 + 2 * K, y0 + 2 * K], fill=VERT if k == "O" else GRIS2)
        images.append(im.resize((L, H), Image.LANCZOS))
    # palette commune à toutes les images (pas de scintillement)
    pal = _palette()
    gifs = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in images]
    b = io.BytesIO()
    gifs[0].save(b, "GIF", save_all=True, append_images=gifs[1:], duration=RETARD * 10, loop=0,
                 optimize=False, disposal=1)
    return b.getvalue()
