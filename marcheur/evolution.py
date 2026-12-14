# -*- coding: utf-8 -*-
"""
Le mécanisme qui apprend à marcher : cinématique + algorithme génétique.

Mécanisme étudié : jambe à 8 barres du type « Theo Jansen » (1 manivelle, 2 triangles rigides).
L'algorithme part de mécanismes tirés AU HASARD : il ne connaît pas les cotes de Jansen.

Repère (mm) : manivelle en O = (0, 0), rayon M = 15 mm (fixe : il donne l'échelle).
Pivot fixe A = (-a, -l). Points mobiles :
  C    = bout de manivelle            (O, M, angle t)
  B    = cercle(A, b) ∩ cercle(C, j)   balancier haut
  D    = cercle(A, c) ∩ cercle(C, k)   balancier bas
  E    = cercle(A, d) ∩ cercle(B, e)   triangle rigide A-B-E
  F    = cercle(E, f) ∩ cercle(D, g)
  P    = cercle(F, h) ∩ cercle(D, i)   PIED (triangle rigide D-F-P)

Tout est vectorisé avec numpy (population × positions de manivelle) : une génération de
60 mécanismes se calcule en environ 1 ms.
Dépendance : numpy uniquement.
"""
import json, math, os, time
import numpy as np

M = 15.0                                   # rayon de manivelle (mm)
GENES = "a l b c d e f g h i j k".split()  # cotes qui évoluent
BORNES = np.array([[20, 60], [-20, 20]] + [[20, 90]] * 10, float)
JANSEN = np.array([38, 7.8, 41.5, 39.3, 40.1, 55.8, 39.4, 36.7, 65.7, 49.0, 50.0, 61.9])  # référence
N = 72                                     # positions de manivelle par tour (5°)
ANGLE_MIN = math.radians(8)                # angle de transmission minimal (la jambe de Jansen descend à 8,7° en D)
APPUI = 0.5                                # fraction du tour où le pied est au sol

# sens de solution de chaque intersection (choisi pour retrouver la jambe de Jansen, cf. _branches)
SENS = {"B": 1, "D": -1, "E": 1, "F": -1, "P": -1}


def _inter(x1, y1, r1, x2, y2, r2, s):
    """Intersection de deux cercles (vectorisée). Renvoie x, y, validité (bool) et cos de l'angle
    entre les deux barres à l'articulation (angle de transmission)."""
    dx, dy = x2 - x1, y2 - y1
    d2 = dx * dx + dy * dy
    d = np.sqrt(np.maximum(d2, 1e-12))
    a = (r1 * r1 - r2 * r2 + d2) / (2 * d)
    h2 = r1 * r1 - a * a
    ok = h2 > 0
    h = np.sqrt(np.maximum(h2, 0))
    mx, my = x1 + a * dx / d, y1 + a * dy / d
    x = mx - s * h * dy / d
    y = my + s * h * dx / d
    cosang = (r1 * r1 + r2 * r2 - d2) / (2 * r1 * r2)
    return x, y, ok, cosang


def cinematique(g, t):
    """g : (P, 12) cotes ; t : (N,) angles de manivelle.
    Renvoie dict de points {nom: (x, y)} de forme (P, N), plus validité (P, N)."""
    G = {n: g[:, i:i + 1] for i, n in enumerate(GENES)}
    P = g.shape[0]
    cx = np.broadcast_to(M * np.cos(t), (P, t.size))
    cy = np.broadcast_to(M * np.sin(t), (P, t.size))
    ax, ay = -G["a"] + 0 * cx, -G["l"] + 0 * cx
    ok = np.ones((P, t.size), bool)
    lim = math.cos(ANGLE_MIN)

    def J(p1, r1, p2, r2, nom):
        nonlocal ok
        x, y, v, ca = _inter(p1[0], p1[1], r1, p2[0], p2[1], r2, SENS[nom])
        ok &= v & (np.abs(ca) < lim)
        return x, y

    B = J((ax, ay), G["b"], (cx, cy), G["j"], "B")
    D = J((ax, ay), G["c"], (cx, cy), G["k"], "D")
    E = J((ax, ay), G["d"], B, G["e"], "E")
    F = J(E, G["f"], D, G["g"], "F")
    Pd = J(F, G["h"], D, G["i"], "P")
    return {"O": (0 * cx, 0 * cy), "A": (ax, ay), "C": (cx, cy), "B": B, "D": D, "E": E,
            "F": F, "P": Pd}, ok


T = np.linspace(0, 2 * math.pi, N, endpoint=False)


def mesures(g):
    """Grandeurs de la marche pour chaque mécanisme (dict de tableaux (P,))."""
    pts, ok = cinematique(g, T)
    valide = ok.all(axis=1)
    px, py = pts["P"]
    W = int(N * APPUI)
    # phase d'appui = la fenêtre de W positions consécutives où le pied est le plus bas
    idx = (np.arange(N)[:, None] + np.arange(W)[None, :]) % N          # (N, W)
    ymoy = py[:, idx].mean(axis=2)                                       # (P, N)
    debut = ymoy.argmin(axis=1)
    fen = idx[debut]                                                     # (P, W)
    r = np.arange(g.shape[0])[:, None]
    xa, ya = px[r, fen], py[r, fen]
    planeite = ya.max(1) - ya.min(1)                                     # mm
    dxs = np.diff(xa, axis=1)
    net = np.abs(xa[:, -1] - xa[:, 0])
    total = np.abs(dxs).sum(1) + 1e-9
    pas = net * (net / total)                     # un pied qui recule pendant l'appui est pénalisé
    regul = dxs.std(1) / (np.abs(dxs).mean(1) + 1e-9)                    # vitesse du pied au sol
    vol = np.ones((g.shape[0], N), bool)
    vol[r, fen] = False
    # vol : on ignore 3 positions de part et d'autre du contact (transition)
    marge = (np.arange(N)[None, :] - debut[:, None]) % N
    coeur_vol = (marge >= W + 3) & (marge < N - 3)
    yv = np.where(coeur_vol, py, np.nan)
    levee = np.nanmax(yv, 1) - ya.max(1)
    penetration = np.maximum(0, ya.max(1) - np.nanmin(yv, 1))
    ys = np.stack([pts[k][1] for k in "ABCDEFP"], 0)
    hauteur = ys.max(axis=(0, 2)) - ys.min(axis=(0, 2))                  # encombrement vertical
    return dict(valide=valide, ok_frac=ok.mean(1), pas=pas, planeite=planeite, levee=levee,
                penetration=penetration, regul=regul, hauteur=hauteur, debut=debut)


def note(m, votes):
    """Note de marche. votes = poids (pas, plat, compact), somme 1."""
    vp, vf, vc = votes
    s = (m["pas"] ** (1 + vp)
         * np.exp(-0.25 * (1 + 3 * vf) * m["planeite"])
         * np.exp(-0.5 * m["penetration"])
         * np.minimum(1, np.maximum(m["levee"], 0) / 12.0)   # lever le pied d au moins 12 mm
         * np.exp(-0.5 * m["regul"])
         * (100.0 / np.maximum(m["hauteur"], 1)) ** (2 * vc))
    s = np.nan_to_num(s, nan=0.0)
    return np.where(m["valide"], s, -1 + m["ok_frac"])   # invalide : < 0, gradué pour guider


class Evolution:
    def __init__(self, taille=60, graine=None):
        self.rng = np.random.default_rng(graine)
        lo, hi = BORNES[:, 0], BORNES[:, 1]
        self.pop = lo + self.rng.random((taille, len(GENES))) * (hi - lo)
        self.generation = 0
        self.historique = []          # meilleure note par génération (sous-échantillonnée)
        self.meilleur = None
        self.votes = (1 / 3, 1 / 3, 1 / 3)
        self.evaluer()

    def evaluer(self):
        self.m = mesures(self.pop)
        self.notes = note(self.m, self.votes)
        i = int(np.argmax(self.notes))
        self.meilleur = self.pop[i].copy()

    def generation_suivante(self):
        rng, P = self.rng, self.pop.shape[0]
        lo, hi = BORNES[:, 0], BORNES[:, 1]
        ordre = np.argsort(-self.notes)
        elite = self.pop[ordre[:2]]
        # sélection par tournoi (3 candidats)
        c = rng.integers(0, P, (P - 2, 2, 3))
        gagn = c[np.arange(P - 2)[:, None], np.arange(2)[None, :], self.notes[c].argmax(2)]
        p1, p2 = self.pop[gagn[:, 0]], self.pop[gagn[:, 1]]
        # croisement BLX-0.3 puis mutation gaussienne
        u = rng.random(p1.shape) * 1.6 - 0.3
        enf = p1 + u * (p2 - p1)
        mut = rng.random(enf.shape) < 0.15
        enf += mut * rng.normal(0, 0.04, enf.shape) * (hi - lo)
        # quelques immigrants au hasard pour garder de la diversité
        n_imm = max(1, P // 20)
        enf[-n_imm:] = lo + rng.random((n_imm, len(GENES))) * (hi - lo)
        self.pop = np.clip(np.vstack([elite, enf]), lo, hi)
        self.generation += 1
        self.evaluer()
        if self.generation % 10 == 0 or self.generation < 50:
            self.historique.append([self.generation, float(self.notes.max())])
            self.historique = self.historique[-400:]

    def stats_meilleur(self):
        m = mesures(self.meilleur[None, :])
        return {k: float(v[0]) for k, v in m.items()} | {"note": float(note(m, self.votes)[0])}

    # --- sauvegarde de l'état (stocké sur le serveur entre deux exécutions dans le cloud) ---
    def vers_dict(self):
        return {"generation": self.generation, "pop": np.round(self.pop, 4).tolist(),
                "historique": self.historique, "votes": list(self.votes),
                "etat_rng": self.rng.bit_generator.state}

    @classmethod
    def depuis_dict(cls, d):
        e = cls.__new__(cls)
        e.rng = np.random.default_rng()
        e.rng.bit_generator.state = d["etat_rng"]
        e.pop = np.array(d["pop"], float)
        e.generation, e.historique, e.votes = d["generation"], d["historique"], tuple(d["votes"])
        e.evaluer()
        return e


def _branches():
    """Outil de mise au point : vérifie que SENS redonne bien la jambe de Jansen."""
    pts, ok = cinematique(JANSEN[None, :], T)
    print("valide sur tout le tour :", bool(ok.all()))
    for k in "ABDEFP":
        print(k, round(float(pts[k][0][0, 0]), 1), round(float(pts[k][1][0, 0]), 1))
    m = mesures(JANSEN[None, :])
    print({k: round(float(v[0]), 2) for k, v in m.items()})


if __name__ == "__main__":
    _branches()
