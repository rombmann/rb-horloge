# -*- coding: utf-8 -*-
"""
Une exécution dans le cloud (GitHub Actions, toutes les 10 minutes) :
  1. relit l'état de l'évolution sur le serveur Cloudflare (GET /marcheur/etat) ;
  2. à minuit (heure suisse), archive le champion et fait naître une nouvelle espèce, avec les critères
     votés par les lecteurs pendant la journée ;
  3. intègre les jambes envoyées par les lecteurs (page /contribuer : calculées dans leur navigateur) ;
  4. calcule les générations correspondant au temps écoulé (1 génération = 3 min, soit 480 par jour,
     avec un rattrapage si GitHub a sauté ou retardé une exécution) ;
  5. dessine l'animation (GIF) et le panneau des mesures (PNG net), et les renvoie au serveur
     avec le nouvel état (PUT).

Variables d'environnement :
  MARCHEUR_SECRET  code partagé avec le Worker (secret GitHub, jamais écrit dans le dépôt)
  MARCHEUR_URL     adresse du Worker (par défaut rb-horloge.rombmann.workers.dev)

Essai sur PC sans serveur : py cloud.py --local   (état dans etat.json, images bandeau.gif et panneau.png)
"""
import datetime, json, os, sys, time, urllib.error, urllib.request
import numpy as np
from zoneinfo import ZoneInfo
import evolution as ev
import rendu

URL = os.environ.get("MARCHEUR_URL", "https://rb-horloge.rombmann.workers.dev").rstrip("/")
SECRET = os.environ.get("MARCHEUR_SECRET", "")
PERIODE = 180          # secondes de temps réel par génération
MAX_GEN = 60           # rattrapage maximal en une exécution (3 h)
LOCAL = "--local" in sys.argv
ICI = os.path.dirname(os.path.abspath(__file__))
try:
    SUISSE = ZoneInfo("Europe/Zurich")
except Exception:      # Windows sans base des fuseaux : heure du PC
    SUISSE = None


def requete(methode, chemin, corps=None, typ=None):
    r = urllib.request.Request(URL + chemin, data=corps, method=methode)
    r.add_header("Authorization", "Bearer " + SECRET)
    r.add_header("User-Agent", "rb-marcheur")
    if typ:
        r.add_header("Content-Type", typ)
    with urllib.request.urlopen(r, timeout=30) as rep:
        return rep.read()


def lire_etat():
    if LOCAL:
        f = os.path.join(ICI, "etat.json")
        return json.load(open(f)) if os.path.exists(f) else None
    try:
        return json.loads(requete("GET", "/marcheur/etat"))
    except urllib.error.HTTPError as x:
        if x.code == 404:
            return None
        raise


def lire_votes():
    if LOCAL:
        return {}
    try:
        return json.loads(requete("GET", "/marcheur/votes"))
    except Exception as x:
        print("votes illisibles :", x)
        return {}


def lire_contributions():
    """Jambes calculées par les lecteurs dans leur navigateur (page /contribuer), vérifiées par le Worker."""
    if LOCAL:
        f = os.path.join(ICI, "contributions.json")
        return json.load(open(f))["liste"] if os.path.exists(f) else []
    try:
        return json.loads(requete("GET", "/marcheur/contributions")).get("liste", [])
    except Exception as x:
        print("contributions illisibles :", x)
        return []


def poids_votes(compte, depart):
    """Poids (pas, plat, compact) d'après les votes reçus depuis la naissance de l'espèce."""
    d = [max(0, compte.get(k, 0) - depart.get(k, 0)) for k in ("pas", "plat", "compact")]
    tot = sum(d)
    if tot == 0:
        return (1 / 3, 1 / 3, 1 / 3)
    return tuple((v + 1) / (tot + 3) for v in d)    # +1 par critère : pas d'extrême avec 1 seul vote


def main():
    if not LOCAL and not SECRET:
        sys.exit("MARCHEUR_SECRET manquant")
    maintenant = time.time()
    heure = datetime.datetime.now(SUISSE)
    jour = heure.strftime("%Y-%m-%d")
    etat = lire_etat()

    if etat is None:                                    # tout premier lancement
        etat = {"espece": 1, "jour": jour, "depart_votes": lire_votes(), "derniere": maintenant,
                "archives": [], "evolution": ev.Evolution().vers_dict()}
        n = 1
    else:
        n = int(min(MAX_GEN, max(1, round((maintenant - etat["derniere"]) / PERIODE))))
    e = ev.Evolution.depuis_dict(etat["evolution"])

    if etat["jour"] != jour:                            # minuit passé : nouvelle espèce
        etat["archives"].append({"espece": etat["espece"], "jour": etat["jour"], "generation": e.generation,
                                 "genes": dict(zip(ev.GENES, map(float, e.meilleur))),
                                 "mesures": e.stats_meilleur(), "criteres": list(e.votes)})
        etat["archives"] = etat["archives"][-366:]
        compte = lire_votes()
        poids = poids_votes(compte, etat.get("depart_votes", {}))
        e = ev.Evolution()
        e.votes = poids
        e.evaluer()
        etat.update(espece=etat["espece"] + 1, jour=jour, depart_votes=compte or etat.get("depart_votes", {}))
        print(f"nouvelle espèce {etat['espece']}, critères {tuple(round(p, 2) for p in poids)}")
        n = 1

    # --- contributions des lecteurs : chaque jambe reçue remplace un des moins bons mécanismes ---
    nouvelles = [c for c in lire_contributions() if c["id"] > etat.get("contrib_traite", 0)][-50:]
    cj = etat.get("contrib_jour") or {}
    if cj.get("jour") != jour:
        cj = {"jour": jour, "n": 0}
    if nouvelles:
        pires = np.argsort(e.notes)                      # du moins bon au meilleur
        for c, i in zip(nouvelles, pires):
            e.pop[i] = np.clip(np.array(c["genes"], float), ev.BORNES[:, 0], ev.BORNES[:, 1])
        e.evaluer()
        etat["contrib_traite"] = max(c["id"] for c in nouvelles)
        cj["n"] += len(nouvelles)
        etat["genes_lecteurs"] = (etat.get("genes_lecteurs", []) + [[c["id"], c["genes"]] for c in nouvelles])[-200:]
        print(f"{len(nouvelles)} contribution(s) de lecteurs intégrée(s) (jusqu'au n° {etat['contrib_traite']})")
    etat["contrib_jour"] = cj

    t0 = time.time()
    for _ in range(n):
        e.generation_suivante()
    calcul = time.time() - t0
    # le champion actuel vient-il d'un lecteur ? (les 2 meilleurs sont recopiés tels quels d'une génération à l'autre)
    etat["champion_contrib"] = next((cid for cid, g in reversed(etat.get("genes_lecteurs", []))
                                     if np.allclose(e.meilleur, g, atol=1e-6)), None)
    t0 = time.time()
    gif = rendu.gif(e)
    png = rendu.panneau(e, etat["espece"], heure.strftime("%d.%m.%Y · %H:%M"),
                        contributions=cj["n"], champion_lecteur=etat["champion_contrib"] is not None)
    dessin = time.time() - t0
    etat["evolution"], etat["derniere"] = e.vers_dict(), maintenant
    texte = json.dumps(etat, separators=(",", ":")).encode()

    if LOCAL:
        open(os.path.join(ICI, "bandeau.gif"), "wb").write(gif)
        open(os.path.join(ICI, "panneau.png"), "wb").write(png)
        open(os.path.join(ICI, "etat.json"), "wb").write(texte)
    else:
        requete("PUT", "/marcheur.gif", gif, "image/gif")
        requete("PUT", "/marcheur.png", png, "image/png")
        requete("PUT", "/marcheur/etat", texte, "application/json")
    s = e.stats_meilleur()
    print(f"espèce {etat['espece']} · génération {e.generation} (+{n}) · note {s['note']:.1f} · "
          f"pas {s['pas']:.1f} mm · planéité {s['planeite']:.2f} mm · calcul {calcul:.2f} s · "
          f"dessin {dessin:.2f} s · GIF {len(gif) // 1024} Ko · PNG {len(png) // 1024} Ko · état {len(texte) // 1024} Ko")


if __name__ == "__main__":
    main()
