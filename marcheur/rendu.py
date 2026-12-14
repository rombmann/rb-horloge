# -*- coding: utf-8 -*-
"""
Rendu de l'image animée du « mécanisme qui apprend à marcher » (signature séparée).

Format 600 x 250 px :
  * à gauche (370 px) la jambe, dessinée comme de vraies pièces : biellettes à bouts arrondis,
    deux plaques triangulaires (corps rigides), axes, manivelle verte, liaisons au bâti hachurées,
    trajectoire du pied et sol qui défile à la vitesse du pied ;
  * à droite le panneau des mesures et la courbe d'évolution.

Qualité : la géométrie est dessinée 3 fois plus grand puis réduite (bords lisses) ; le texte est
écrit directement à la taille finale (net, sans flou de réduction) ; une seule palette de 64 couleurs
calculée sur plusieurs images de l'animation (pas de scintillement, dégradés propres).
Dépendances : numpy, Pillow.
"""
import io, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import evolution as ev

L, H = 600, 250                 # taille de l'image
ZL = 370                        # largeur de la zone animée
K = 3                           # sur-échantillonnage de la géométrie
IMAGES = 30                     # images par tour de manivelle
RETARD = 5                      # centièmes de seconde par image -> 1,5 s par tour

FOND = (13, 16, 21); SOMBRE = (58, 66, 76)
ACIER = (198, 206, 215); ACIER_F = (92, 104, 118); PLAQUE = (44, 54, 66); PLAQUE_B = (120, 134, 150)
VERT = (106, 154, 74); VERT_C = (150, 200, 110); VERT_F = (40, 62, 32)
CLAIR = (232, 235, 239); GRIS = (123, 135, 148); GRIS2 = (154, 165, 177)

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
    """Points de la jambe et de sa jambe miroir (même maneton C, comme sur les machines de Jansen)."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    p1, _ = ev.cinematique(genes[None, :], t)
    p2, _ = ev.cinematique(genes[None, :], math.pi - t)
    j1 = {k: (v[0][0], v[1][0]) for k, v in p1.items()}
    j2 = {k: (-v[0][0], v[1][0]) for k, v in p2.items()}
    return j1, j2


BIELLETTES = [("C", "B"), ("C", "D"), ("A", "D"), ("E", "F"), ("D", "F")]   # barres simples
PLAQUES = [("A", "B", "E"), ("D", "F", "P")]                              # triangles rigides


def _texte_espace(d, xy, texte, f, fill, esp=1.5):
    """Texte en capitales espacées (comme les étiquettes de la signature)."""
    x, y = xy
    for c in texte:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + esp


def _panneau(e, s, espece, heure):
    """Partie fixe, à taille réelle : fond, panneau de droite, textes nets."""
    im = Image.new("RGB", (L, H), FOND)
    d = ImageDraw.Draw(im)
    x0 = ZL + 18
    d.line([(ZL, 16), (ZL, H - 16)], fill=SOMBRE)
    _texte_espace(d, (x0, 16), "ESPÈCE DU JOUR", police("sans", 9), GRIS)
    d.text((x0, 29), f"n° {espece}", font=police("gras", 22), fill=CLAIR)
    d.text((x0 + 4 + d.textlength(f"n° {espece}", font=police("gras", 22)), 37), f"génération {e.generation}",
           font=police("sans", 12), fill=VERT_C)
    lignes = [("PAS", f"{_num(s['pas'])} mm", VERT_C), ("PIED AU SOL", f"± {_num(s['planeite'] / 2, 2)} mm", CLAIR),
              ("LEVÉE", f"{_num(s['levee'])} mm", CLAIR), ("HAUTEUR", f"{_num(s['hauteur'], 0)} mm", CLAIR)]
    for i, (k, v, c) in enumerate(lignes):
        y = 66 + i * 19
        _texte_espace(d, (x0, y + 3), k, police("sans", 9), GRIS, 1.2)
        d.text((x0 + 92, y), v, font=police("mono", 13), fill=c)
    # courbe d'évolution de la meilleure note
    cx, cy, cw, ch = x0, 160, L - x0 - 18, 48
    _texte_espace(d, (cx, cy - 15), "PROGRÈS DE LA MARCHE", police("sans", 9), GRIS, 1.2)
    d.rectangle([cx, cy, cx + cw, cy + ch], outline=SOMBRE)
    hist = [h for h in e.historique if h[1] > 0]
    if len(hist) >= 2:
        g = np.array(hist, float)
        gx = np.log1p(g[:, 0]); gx = (gx - gx.min()) / max(gx.max() - gx.min(), 1e-9)
        gy = g[:, 1] / max(g[:, 1].max(), 1e-9)
        pts = [(cx + 2 + u * (cw - 4), cy + ch - 3 - v * (ch - 8)) for u, v in zip(gx, gy)]
        d.line(pts + [(cx + cw - 2, pts[-1][1])], fill=VERT, width=2)
    f7 = police("sans", 9)
    d.text((cx, cy + ch + 3), "1", font=f7, fill=GRIS)
    t = f"génération {e.generation}"
    d.text((cx + cw - d.textlength(t, font=f7), cy + ch + 3), t, font=f7, fill=GRIS)
    d.text((x0, H - 20), f"mis à jour {heure}", font=police("sans", 9), fill=GRIS)
    return im


def _palette(images):
    """Palette commune : calculée sur une mosaïque de plusieurs images de l'animation."""
    choix = images[:: max(1, len(images) // 6)]
    mos = Image.new("RGB", (L, H * len(choix)))
    for i, im in enumerate(choix):
        mos.paste(im, (0, i * H))
    return mos.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def gif(e, espece=1, heure=""):
    """Renvoie le GIF animé (bytes) du meilleur mécanisme de l'évolution e."""
    s = e.stats_meilleur()
    j1, j2 = positions(e.meilleur)
    xs = np.concatenate([np.concatenate([j[k][0] for k in j]) for j in (j1, j2)])
    ys = np.concatenate([np.concatenate([j[k][1] for k in j]) for j in (j1, j2)])
    sol = float(min(j1["P"][1].min(), j2["P"][1].min()))
    marge = 16
    ech = min((ZL - 2 * marge) / (xs.max() - xs.min()), (H - 2 * marge - 14) / (ys.max() - sol))
    ox = ZL / 2 - ech * (xs.max() + xs.min()) / 2
    oy = marge + ech * ys.max()
    P = lambda x, y: ((ox + ech * x) * K, (oy - ech * y) * K)
    ysol = P(0, sol)[1] + 4 * K
    e_b = max(4, 0.11 * ech * ev.M) * K / 2          # demi-largeur des biellettes (px sur-échantillonnés)

    # sol qui défile à la vitesse du pied pendant l'appui : la jambe « marche » sur place
    px = j1["P"][0]
    vit = s["pas"] / (ev.N * ev.APPUI) * ev.N / IMAGES                  # mm par image
    sens = 1 if np.median(np.diff(px[px.size // 4: 3 * px.size // 4])) > 0 else -1
    dep = vit * IMAGES
    pasr = dep / max(1, round(dep / 14))                                 # espacement qui boucle exactement

    traj = positions(e.meilleur, 96)
    t1 = [P(x, y) for x, y in zip(*traj[0]["P"])]
    t2 = [P(x, y) for x, y in zip(*traj[1]["P"])]

    def biellette(d, a, b, coul, bord, w):
        d.line([a, b], fill=bord, width=int(2 * w + 2 * K))
        for p in (a, b):
            d.ellipse([p[0] - w - K, p[1] - w - K, p[0] + w + K, p[1] + w + K], fill=bord)
        d.line([a, b], fill=coul, width=int(2 * w))
        for p in (a, b):
            d.ellipse([p[0] - w, p[1] - w, p[0] + w, p[1] + w], fill=coul)

    def axe(d, p, r, coul):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=coul)
        d.ellipse([p[0] - r * 0.45, p[1] - r * 0.45, p[0] + r * 0.45, p[1] + r * 0.45], fill=FOND)

    def jambe(d, j, i, fantome):
        acier, acier_f = ((70, 80, 92), (40, 47, 56)) if fantome else (ACIER, ACIER_F)
        plaque, plaque_b = ((26, 32, 40), (52, 60, 70)) if fantome else (PLAQUE, PLAQUE_B)
        pt = {k: P(j[k][0][i], j[k][1][i]) for k in j}
        for tri in PLAQUES:                                          # plaques triangulaires
            poly = [pt[k] for k in tri]
            d.polygon(poly, fill=plaque)
            for a, b in zip(poly, poly[1:] + poly[:1]):
                biellette(d, a, b, plaque_b, plaque, e_b * 0.9)
        for a, b in BIELLETTES:
            biellette(d, pt[a], pt[b], acier, acier_f, e_b)
        for k in "ABCDEF":
            axe(d, pt[k], e_b * 0.75, acier_f if not fantome else (50, 58, 68))
        f = pt["P"]                                                  # pied
        r = e_b * 1.5
        d.ellipse([f[0] - r, f[1] - r, f[0] + r, f[1] + r], fill=VERT_F if fantome else VERT)
        return pt

    images = []
    fond = _panneau(e, s, espece, heure)
    for i in range(IMAGES):
        im = Image.new("RGB", (ZL * K, H * K), FOND)
        d = ImageDraw.Draw(im)
        # sol hachuré qui défile
        d.line([(8 * K, ysol), ((ZL - 8) * K, ysol)], fill=GRIS, width=K)
        dec = (sens * vit * i) % pasr
        x = xs.min() - 60 + dec
        while x < xs.max() + 60:
            a = P(x, sol)[0]
            if 8 * K < a < (ZL - 14) * K:
                d.line([(a, ysol + K), (a - 6 * K, ysol + 7 * K)], fill=SOMBRE, width=K)
            x += pasr
        # trajectoires des pieds (halo puis trait)
        for t in (t2, t1):
            d.line(t + t[:1], fill=VERT_F, width=5 * K)
            d.line(t + t[:1], fill=VERT, width=int(1.5 * K))
        jambe(d, j2, i, True)                                       # jambe miroir, en retrait
        pt = jambe(d, j1, i, False)
        # manivelle : disque vert + bras vers le maneton C
        o, c = pt["O"], pt["C"]
        rm = ech * ev.M * K
        d.ellipse([o[0] - rm, o[1] - rm, o[0] + rm, o[1] + rm], outline=VERT_F, width=2 * K)
        biellette(d, o, c, VERT, VERT_F, e_b * 1.1)
        axe(d, c, e_b * 0.75, VERT_F)
        # liaisons au bâti (O et A) : symbole de pivot fixe hachuré
        for k in ("O", "A"):
            for j in (j2, j1):
                q = P(j[k][0][0], j[k][1][0])
                w = e_b * 2.2
                d.polygon([(q[0], q[1]), (q[0] - w, q[1] + w * 1.6), (q[0] + w, q[1] + w * 1.6)], fill=SOMBRE)
                d.line([(q[0] - w * 1.4, q[1] + w * 1.6), (q[0] + w * 1.4, q[1] + w * 1.6)], fill=GRIS2, width=K)
                for h in range(-2, 3):
                    hx = q[0] + h * w * 0.6
                    d.line([(hx, q[1] + w * 1.6), (hx - w * 0.5, q[1] + w * 2.2)], fill=GRIS2, width=K)
                axe(d, q, e_b * 0.9, GRIS2 if k == "A" else VERT)
        petite = im.resize((ZL, H), Image.LANCZOS)
        cadre = fond.copy()
        cadre.paste(petite, (0, 0))
        images.append(cadre)
    pal = _palette(images)
    gifs = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in images]
    b = io.BytesIO()
    gifs[0].save(b, "GIF", save_all=True, append_images=gifs[1:], duration=RETARD * 10, loop=0,
                 optimize=False, disposal=1)
    return b.getvalue()
