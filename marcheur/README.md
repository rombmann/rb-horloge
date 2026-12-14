# Le mécanisme qui apprend à marcher

Un **algorithme génétique** invente en continu une **jambe mécanique à 8 barres** (type Theo Jansen).
Le calcul tourne gratuitement dans le cloud, sur **GitHub Actions**, toutes les 10 minutes. Le dépôt
est public, donc les minutes de calcul sont illimitées. Chaque jour à minuit (heure suisse), une nouvelle
« espèce » part de barres tirées **au hasard**. Le meilleur mécanisme du moment est affiché, animé, dans
un bandeau sous la signature e-mail. Les lecteurs votent pour les critères de l'espèce du lendemain.

```
GitHub Actions (toutes les 10 min, marcheur/cloud.py)
   1. GET  /marcheur/etat   ◄── relit l'évolution (population, génération, archives)
   2. calcule les générations du temps écoulé (1 génération = 3 min → 480 par jour)
   3. PUT  /marcheur.gif + /marcheur/etat  ──► Worker Cloudflare (stockage KV)
Signature e-mail ──► GET /marcheur.gif → redirection anti-cache → dernier bandeau
Lien de vote ─────►  /v/pas | /v/plat | /v/compact  (bouton « Confirmer », POST) ──► totaux dans le KV
À minuit ─────────►  GET /marcheur/votes → critères de la nouvelle espèce
```

Pourquoi pas le Worker lui-même : l'offre gratuite de Cloudflare limite chaque requête à **10 ms de
processeur**. Une génération y tiendrait, mais pas le dessin des 30 images du GIF (≈ 0,2 s).
GitHub Actions donne une vraie machine Linux, avec Python, numpy et Pillow, pendant 5 minutes à chaque passage.

## Fichiers

| Fichier | Rôle |
|---|---|
| `evolution.py` | cinématique de la jambe, mesures de la marche, note, algorithme génétique, état sauvegardable |
| `rendu.py` | image animée 600 × 250 px, environ 300 Ko (jambe en vraies pièces, mesures, courbe d'évolution) |
| `cloud.py` | une exécution : relire l'état, minuit, générations, bandeau, renvoi au serveur |
| `requirements.txt` | numpy, Pillow |
| `../.github/workflows/marcheur.yml` | planification GitHub Actions (toutes les 10 min + bouton manuel) |
| `../worker.js` | le Worker Cloudflare, avec les routes du marcheur (fonction `marcheur`) |
| `signature_marcheur.py` | signature séparée → `Signature Marcheur.html` ; `--apercu` écrit `apercu_signature.html` |

Essai sur PC sans serveur : `py cloud.py --local`. Chaque lancement compte comme une exécution : l'état
est gardé dans `etat.json` et l'image écrite dans `bandeau.gif`.

## Le calcul

### Cinématique (`evolution.py`)
Manivelle en O, rayon **M = 15 mm** (fixe, donne l'échelle). Pivot fixe A = (−a, −l).
Chaque articulation est l'intersection de deux cercles (deux barres de longueur connue) :

| Point | Intersection | Remarque |
|---|---|---|
| C | bout de manivelle | tourne avec l'angle t |
| B | cercle(A, b) ∩ cercle(C, j) | balancier haut |
| D | cercle(A, c) ∩ cercle(C, k) | balancier bas |
| E | cercle(A, d) ∩ cercle(B, e) | triangle rigide A-B-E |
| F | cercle(E, f) ∩ cercle(D, g) | |
| P (pied) | cercle(F, h) ∩ cercle(D, i) | triangle rigide D-F-P |

Les **12 cotes** a, l, b … k sont les « gènes ». Un mécanisme est **refusé** s'il ne peut pas faire un tour
complet (deux cercles qui ne se coupent plus = la jambe se bloque) ou si l'**angle de transmission** à une
articulation descend sous **8°** (point mort). La jambe de Jansen elle-même descend à 8,7° en D.

Tout est vectorisé avec numpy (population × 72 positions de manivelle) : **≈ 1,3 ms par génération sur PC**.
Une exécution complète (jusqu'à 60 générations + dessin du GIF) prend moins d'une demi-seconde de calcul.

### Mesures de la marche (un tour de manivelle, pas de 5°)
- **Phase d'appui** : la moitié du tour (36 positions consécutives) où le pied est le plus bas.
- **Pas** : déplacement horizontal du pied pendant l'appui. Il est pénalisé si le pied recule en cours d'appui.
- **Planéité** : écart de hauteur du pied pendant l'appui (0 = parfaitement plat, le corps ne tangue pas).
- **Levée** : hauteur du pied au-dessus du sol pendant le retour. Elle doit atteindre au moins 12 mm pour franchir un obstacle.
- **Pénétration** : le pied qui passerait sous le sol pendant le retour.
- **Régularité** : variation de la vitesse du pied au sol. Plusieurs pieds au sol en même temps doivent avancer à la même vitesse, sinon ils glissent.
- **Hauteur** : encombrement vertical du mécanisme.

### Note (à maximiser)
```
note = pas^(1+vp) · exp(−0,25·(1+3·vf)·planéité) · exp(−0,5·pénétration)
       · min(1, levée/12) · exp(−0,5·régularité) · (100/hauteur)^(2·vc)
```
`vp, vf, vc` = poids des votes (pas long / pied plat / compact), somme = 1, ⅓ chacun sans vote.
Un mécanisme invalide reçoit une note négative graduée (part du tour réalisable − 1), ce qui guide les premières
générations vers des mécanismes qui tournent.

### Algorithme génétique
Population 60 · 2 élites conservées · sélection par tournoi de 3 · croisement BLX-0,3 · mutation
gaussienne (15 % des gènes, σ = 4 % de la plage) · 3 immigrants aléatoires par génération (diversité).

### Validation
- Avec les cotes publiées de Theo Jansen, le calcul retrouve une jambe valide sur tout le tour :
  pas **62,6 mm**, planéité **1,72 mm**, levée **20,6 mm** (manivelle 15 mm).
- Partis du hasard, 3 essais sur PC donnent après 1 500 générations des jambes de pas 43 à 47 mm, planéité
  0,2 à 0,4 mm. Un autre essai à 1 800 générations : pas 55,8 mm, planéité 0,11 mm, levée 12,4 mm.
  L'algorithme ne copie pas Jansen : il trouve d'autres solutions, adaptées à la note choisie.

## Mise en service (avec l'accord de Romain)
1. **Le code secret.** Il est partagé entre GitHub et Cloudflare. Romain l'invente lui-même, par exemple avec
   `py -c "import secrets; print(secrets.token_urlsafe(32))"`, et le saisit lui-même aux deux endroits :
   - GitHub : dépôt `rb-horloge` → Settings → Secrets and variables → Actions → *New repository secret*
     `MARCHEUR_SECRET` ;
   - Cloudflare : Worker `rb-horloge` → Settings → Variables and Secrets → type *Secret*, `MARCHEUR_SECRET`.
2. **Cloudflare.** Créer un espace KV (ex. `rb-marcheur`), le lier au Worker sous le nom **`MARCHEUR`**
   (Settings → Bindings), puis coller `worker.js` dans l'éditeur et déployer. Tant que le KV n'est pas lié,
   les nouvelles routes restent inactives et la signature actuelle fonctionne comme avant.
   **Fait le 14.12.2026** : KV `rb-marcheur` lié sous `MARCHEUR`, version du Worker 0f34a845.
3. **GitHub.** Pousser le dépôt (le workflow ne s'exécute que sur la branche `main` de GitHub), puis onglet
   *Actions* → *Marcheur* → *Run workflow* pour le premier lancement. Ensuite, il tourne seul.

**Limites à connaître**
- **Retards de GitHub.** Les tâches planifiées peuvent être retardées de quelques minutes, voire sautées
  aux heures chargées. `cloud.py` calcule les générations d'après le temps réellement écoulé (rattrapage
  jusqu'à 3 h), donc le rythme de 480 générations par jour est respecté.
- **Mise en veille après 60 jours.** Sur un dépôt public, GitHub désactive les tâches planifiées après
  **60 jours sans activité** dans le dépôt (aucun commit). Il prévient par e-mail avant. Un commit, ou le
  bouton *Enable workflow*, les relance.
- **Quotas gratuits KV.** 1 000 écritures par jour. Le calcul en fait 2 par passage (bandeau + état),
  soit environ 290 par jour, plus les votes : largement en dessous.
- **Votes.** Deux votes exactement simultanés peuvent n'en compter qu'un (lecture puis écriture), sans
  conséquence ici. Aucune donnée personnelle n'est enregistrée, seulement des totaux.

## Signature séparée
Le marcheur a **sa propre signature**, indépendante de la signature horlogerie RB-26 (qui reste inchangée) :
`py marcheur/signature_marcheur.py` écrit `Signature Marcheur.html` à la racine du dépôt. Même charte (fond
sombre, vert, cartouche blanc), largeur 604 px. L'image utilise la même redirection anti-cache que les autres
pièces animées (sinon le nouvel Outlook garde l'ancienne image en mémoire jusqu'à son redémarrage).
Les liens de vote mènent à une page avec un bouton **Confirmer** : les robots anti-virus des messageries
(Outlook Safe Links, etc.) ouvrent les liens mais n'envoient pas les formulaires, ils ne votent donc pas.

### Qualité de l'image
La géométrie est dessinée 3 fois plus grand puis réduite (bords lisses). Le texte est écrit directement à la
taille finale, donc net. Une palette commune de 64 couleurs est calculée sur plusieurs images (pas de scintillement).
30 images par tour de manivelle. Sans la grille de fond, qui coûtait 150 Ko, le GIF pèse environ 300 Ko.
