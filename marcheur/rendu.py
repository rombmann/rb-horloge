# -*- coding: utf-8 -*-
"""
Rendu du « mécanisme qui apprend à marcher » (signature séparée), en DEUX images :

  * gif(e)      -> l'animation seule (370 x 250 px) : la jambe dessinée comme de vraies pièces
                   (biellettes, plaques triangulaires, axes, manivelle, pivots au bâti), trajectoire
                   du pied et sol qui défile. Aucun texte : un GIF n'a que 256 couleurs, le texte y
                   devient baveux.
  * panneau(e)  -> le panneau des mesures en PNG couleurs vraies, dessiné en DOUBLE résolution
                   (460 x 500 px, affiché en 230 x 250) : texte parfaitement net, même sur les écrans
                   haute densité (portables récents, téléphones).

Police : Inter (installée sur la machine GitHub), sinon DejaVu ; sur le PC Windows, Segoe UI pour les essais.
Dépendances : numpy, Pillow.
"""
import glob, io, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import evolution as ev

ZL, H = 370, 250                # taille de l'animation (px)
PL = 230                        # largeur du panneau des mesures (px, affiché)
S2 = 2                          # le panneau est dessiné en double résolution
K = 3                           # sur-échantillonnage de la géométrie
IMAGES = 30                     # images par tour de manivelle
RETARD = 5                      # centièmes de seconde par image -> 1,5 s par tour

FOND = (13, 16, 21); SOMBRE = (58, 66, 76)
ACIER = (198, 206, 215); ACIER_F = (92, 104, 118); PLAQUE = (44, 54, 66); PLAQUE_B = (120, 134, 150)
VERT = (106, 154, 74); VERT_C = (150, 200, 110); VERT_F = (40, 62, 32)
CLAIR = (232, 235, 239); GRIS = (123, 135, 148); GRIS2 = (154, 165, 177)

_POLICES = {   # (motifs de fichiers, variante si police variable)
    "sans": (["/usr/share/fonts/**/Inter-Regular.*", "/usr/share/fonts/**/InterVariable.*",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", r"C:\Windows\Fonts\segoeui.ttf"], "Regular"),
    "demi": (["/usr/share/fonts/**/Inter-SemiBold.*", "/usr/share/fonts/**/InterVariable.*",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\seguisb.ttf"], "SemiBold"),
    "gras": (["/usr/share/fonts/**/Inter-Bold.*", "/usr/share/fonts/**/InterVariable.*",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\segoeuib.ttf"], "Bold"),
}


def police(nom, taille):
    motifs, variante = _POLICES[nom]
    for m in motifs:
        for p in sorted(glob.glob(m, recursive=True)):
            if p.lower().endswith((".ttf", ".otf")) and "italic" not in p.lower():
                f = ImageFont.truetype(p, taille)
                if "Variable" in p:
                    try:
                        f.set_variation_by_name(variante)
                    except Exception:
                        pass
                return f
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


def _espace(d, xy, texte, f, fill, esp):
    """Capitales espacées (comme les étiquettes de la signature)."""
    x, y = xy
    for c in texte:
        d.text((x, y), c, font=f, fill=fill)
        x += d.textlength(c, font=f) + esp


def panneau(e, espece=1, heure="", contributions=0, champion_lecteur=False):
    """Panneau en langage simple : PNG (bytes) 460 x 500 px, à afficher en 230 x 250."""
    s = e.stats_meilleur()
    k = S2
    im = Image.new("RGB", (PL * k, H * k), FOND)
    d = ImageDraw.Draw(im)
    x0, xd = 18 * k, (PL - 18) * k
    d.line([(0, 16 * k), (0, (H - 16) * k)], fill=SOMBRE, width=k)
    _espace(d, (x0, 15 * k), "ROBOT DU JOUR", police("demi", 8 * k), GRIS, 1.6 * k)
    d.text((x0, 26 * k), f"n° {espece}", font=police("gras", 24 * k), fill=CLAIR)
    d.text((x0, 56 * k), f"amélioré {e.generation} fois", font=police("sans", 11 * k), fill=VERT_C)
    lignes = [("LONGUEUR DU PAS", f"{_num(s['pas'])} mm", VERT_C), ("SECOUSSES", f"{_num(s['planeite'])} mm", CLAIR),
              ("LEVÉE DU PIED", f"{_num(s['levee'])} mm", CLAIR), ("TAILLE", f"{_num(s['hauteur'], 0)} mm", CLAIR),
              ("PERSONNES QUI ONT AIDÉ", f"{contributions}", VERT_C)]
    fv, fl = police("demi", 12.5 * k), police("demi", 8.5 * k)
    for i, (lab, val, c) in enumerate(lignes):
        y = (80 + i * 18) * k
        if i:
            d.line([(x0, y - 4 * k), (xd, y - 4 * k)], fill=(28, 34, 42), width=k)
        _espace(d, (x0, y + 2 * k), lab, fl, GRIS, 1.2 * k)
        d.text((xd - d.textlength(val, font=fv), y - 1 * k), val, font=fv, fill=c)
    # courbe d'évolution de la meilleure note
    cx, cy, cw, ch = x0, 188 * k, xd - x0, 36 * k
    _espace(d, (cx, cy - 13 * k), "SES PROGRÈS AUJOURD'HUI", fl, GRIS, 1.2 * k)
    d.rectangle([cx, cy, cx + cw, cy + ch], outline=SOMBRE, width=k)
    hist = [h for h in e.historique if h[1] > 0]
    if len(hist) >= 2:
        g = np.array(hist, float)
        gx = np.log1p(g[:, 0]); gx = (gx - gx.min()) / max(gx.max() - gx.min(), 1e-9)
        gy = g[:, 1] / max(g[:, 1].max(), 1e-9)
        pts = [(cx + 3 * k + u * (cw - 6 * k), cy + ch - 4 * k - v * (ch - 10 * k)) for u, v in zip(gx, gy)]
        pts.append((cx + cw - 3 * k, pts[-1][1]))
        d.polygon(pts + [(cx + cw - 3 * k, cy + ch - 2 * k), (pts[0][0], cy + ch - 2 * k)], fill=VERT_F)
        d.line(pts, fill=VERT, width=2 * k, joint="curve")
    f7 = police("sans", 8.5 * k)
    if champion_lecteur:                                 # pastille verte dessinée (pas de symbole de police)
        yc = (H - 18) * k + 6 * k
        d.ellipse([x0, yc - 3 * k, x0 + 6 * k, yc + 3 * k], fill=VERT_C)
        d.text((x0 + 11 * k, (H - 18) * k), "ce robot vient d'un lecteur", font=f7, fill=VERT_C)
    elif heure:
        d.text((x0, (H - 18) * k), f"mis à jour {heure}", font=f7, fill=GRIS)
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return b.getvalue()


def _palette(images):
    """Palette commune : calculée sur une mosaïque de plusieurs images de l'animation."""
    choix = images[:: max(1, len(images) // 6)]
    mos = Image.new("RGB", (ZL, H * len(choix)))
    for i, im in enumerate(choix):
        mos.paste(im, (0, i * H))
    return mos.quantize(colors=64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def gif(e):
    """Renvoie le GIF animé (bytes) du meilleur mécanisme de l'évolution e (sans texte)."""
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
        images.append(im.resize((ZL, H), Image.LANCZOS))
    pal = _palette(images)
    gifs = [im.quantize(palette=pal, dither=Image.Dither.NONE) for im in images]
    b = io.BytesIO()
    gifs[0].save(b, "GIF", save_all=True, append_images=gifs[1:], duration=RETARD * 10, loop=0,
                 optimize=False, disposal=1)
    return b.getvalue()
