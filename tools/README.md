# Chaîne de fabrication de la signature

Prérequis : Python 3 + `pip install pillow numpy`.

## Sans Inventor (cadran dessiné en Python)
```
cd tools
python gen.py comp tb hm          # tuiles + animations -> out/
python gendig.py                  # chiffres HH:MM:SS -> out/dig
copy out\dig\colon.png out\s\     # (Windows)
python sig_gc.py                  # -> Signature Grande Complication RB-26.html
```

## Avec les rendus Inventor (voir inventor/CAHIER_DES_CHARGES.md)
PowerShell :
```
cd tools
$env:RB_RENDERS = "..\renders"; $env:RB_OUT = "..\gc"; $env:RB_VERSION = "gc2"
python gen.py comp tb hm
python gendig.py
Copy-Item ..\gc\dig\colon.png ..\gc\s\
python sig_gc.py
```
Les guichets (jour, date, mois), la lune, l'aiguille de réserve de marche et la ligne du soleil
restent dessinés par `dial.py` par-dessus le rendu.

Avec des rendus Inventor, `gen.py` stabilise les séquences hm/tb avant l'encodage : un pixel garde sa
valeur tant que sa couleur reste à ±6 niveaux (bruit d'ombres du rendu), ce qui divise les deltas par
~2 sans perte visible. `RB_STAB=0` désactive, `RB_STAB=n` change la tolérance.

### Produire les rendus (Inventor 2027, projet `inventor/cao/RB-26.ipj`)
Dans `RB-26.iam`, règles iLogic internes (sources dans `inventor/ilogic/`) :
- `RB_Rendus` : `Mode=test` (bg, hm 000/135, tb 000/030) ou `all` (841 images) → `renders/raw/` (2340 px, fond transparent)
- `RB_Eclatee` : `Mode=eclater` / `assembler` / `rendu` (vue éclatée) / `anim` (240 images d'animation)
- `RB_Mouvement` : lie tout le rouage au paramètre utilisateur `Minutes` (minutes depuis 12:00) par équations
  (rapports de dents et phases d'engrènement). Changer `Minutes` fait tourner barillet, roues, cage du tourbillon,
  pignon d'échappement (roulant sur la roue fixe), minuterie et aiguilles. `RB_Rendus` et `RB_Eclatee` la relancent à la fin.
- `RB_Barillet.vb` (script, à exécuter une fois dans `RB-26.iam`, relançable) : intérieur du barillet.
  Tambour creux + ressort spiral (13 spires, lame 0,07 mm) + couvercle (corps « Couvercle », masqué) dans `Barillet.ipt` ;
  pièces fixes `ArbreBarillet.ipt` (arbre, bonde, rochet 24 dents) et `Cliquet.ipt` (pilier + bras).
- `RB_Ancre.vb` (script, à exécuter dans `RB-26.iam`, relançable) : échappement à ancre suisse complet,
  géométrie calculée et vérifiée d'abord en 2D (cycle repos / dégagement / impulsion / chute) :
  - `Echappement.ipt` : nouveau profil des 15 dents (dent suisse pointue, flanc de repos devant ; la roue
    tourne dans le sens horaire dans la cage). Ø de tête 1,40 et Ø de pied 0,96 inchangés.
  - `Ancre.ipt` : corps + fourchette à cornes (acier, Z 2,39–2,49), palettes d'entrée et de sortie (rubis,
    tirage 12°), axe Ø 0,09. Axe d'ancre sur la ligne roue–balancier à 0,808 mm de la roue (= 0,70 / cos 30° :
    les palettes embrassent 2,5 dents). Butées ±5°, repos 2°, impulsion ≈ 7°.
  - `CageTourbillon.ipt` : l'axe de travail « Axe ancre » est déplacé sur le nouvel axe (x −1,146 ; y −3,150).
  - `Balancier.ipt` : grand plateau Ø 1,36 et cheville rubis Ø 0,10 à 0,58 mm de l'axe ; levée 50°.

  Contraintes de l'ancre (créées lors de la séparation de l'ancre, conservées) : « Mate Ancre », « Flush Ancre »,
  « Angle Ancre » (paramètre `AngleAncre`). `AngleAncre` et `AngleBalancier` positifs = sens horaire dans la cage ;
  à 0, la cheville est sur la ligne des centres. Sauvegardes d'avant : `inventor/cao/sauvegarde_avant_ancre/`.
  Sécurité : dard d'acier sous la fourchette (Z 2,32–2,39) et petit plateau Ø 0,80 (Z 2,32–2,38) avec croissant
  R 0,14. Jeu dard/plateau 0,027 mm en butée, 0,05 mm dans le croissant ; angle de sécurité 0,87° (< repos 2° :
  un choc ne peut pas décrocher la palette). Vérifié en 2D puis en 3D (contact entre 4,3° et 4,0° d'ancre).
- `RB_Ponts.vb` (script, à exécuter dans `RB-26.iam`, relançable) : ponts, pierres et pivots.
  - Rochet aminci : rochet et bras de cliquet passent à Z 3,26–3,38 (0,12 au lieu de 0,24) pour laisser passer le
    pont de barillet ; le cadran (Z 3,40) ne bouge pas. ⚠ relancer `RB_Barillet` remet l'ancienne épaisseur :
    relancer `RB_Ponts` ensuite. Arbre de barillet prolongé (pivot Ø 0,50 jusqu'à Z 0,60), pilier de cliquet
    prolongé jusqu'à la platine.
  - `PontBarillet.ipt` (nouveau, fixe) : plaque Z 3,11–3,25, pierre rubis Ø 0,60/0,90, deux pieds Ø 0,80 sur la platine.
  - `PontRouage.ipt` (nouveau, fixe) : plaque Z 2,16–2,38 sur roues de centre et moyenne (pierres Ø 0,50/0,80) et
    minuterie (axe planté Ø 0,30), deux pieds.
  - `Platine.ipt` : 4 pierres Ø 0,50/0,90 Z 0,60–1,005 (centre, moyenne, barillet, cage).
  - `CageTourbillon.ipt` : barrette inférieure (pivots d'ancre et d'échappement), coq Z 2,80–2,92 avec 2 pierres,
    pierre du pivot inférieur du balancier, porte-piton + piton, pivot de cage ; trou Ø 0,12 pour l'axe
    d'échappement (supprime l'ancienne interférence cage × échappement).
  - `Echappement.ipt` : axe prolongé jusqu'à Z 2,86. `Ancre.ipt` : axe Z 2,20–2,86 (voir `RB_Ancre`).
  Implantation calculée en 2D : chaque plaque et chaque pied contrôlés contre toutes les pièces de sa tranche de Z.
  Interférences après construction : aucune sur les nouvelles pièces (restent les anciennes : aiguilles et chaussée
  sur l'arbre de centre, contacts de dentures). Limite : le spiral tourne en bloc avec le balancier dans le modèle ;
  dans la réalité, sa dernière spire est pincée dans le piton. Sauvegardes : `inventor/cao/sauvegarde_avant_ponts/`.
- `RB_Animer` : animation en direct dans la fenêtre Inventor (clic droit > Exécuter la règle, puis choix du mode) :
  `tourbillon` (1 min en 360 images), `minutes` (1 h), `heures` (12 h), `echappement` (6 alternances en
  240 images, ralenti au passage du point mort). Tout part de l'angle du balancier : dans la fourchette, la
  cheville impose l'angle de l'ancre ; hors de la fourchette, l'ancre reste en butée. La roue est lue dans les tables
  de la simulation 2D (repos, dégagement, impulsion ≈ 9,9°, chute ≈ 2,2° : 12° par alternance), et tout le rouage
  avance par petits pas. Contrôle d'interférences sur un cycle complet : seulement du contact (≤ 3·10⁻¹¹ mm³).
  Masque boîte, cadran, disques et pont pendant l'animation, puis remet `Minutes`, `AngleBalancier`, `AngleAncre`
  et la visibilité comme avant (~35 images/s).

Puis :
```
py inventor_post.py --watch     # raw 2340 px -> renders/ 1170 px sur fond #0D1015 (lancer pendant les rendus)
py inventor_check.py            # calage des centres (±1 px) contre le cadran Python
py inventor_preview.py 135 30   # comparaison Inventor / Python -> renders/comparaison.png
py inventor_local.py ..\gc      # signature reconstruite comme par le Worker -> renders/local/signature_locale.html
py inventor_anim.py --video     # animation éclatée -> renders/bonus/RB-26_animation.mp4 / .gif
```

## Mise en ligne
1. Commit + push du dossier `gc/`, noter le SHA complet du commit.
2. Cloudflare → Workers & Pages → `rb-horloge` → Edit code : remplacer le SHA dans la ligne
   `const DEPOT_GC = "https://raw.githubusercontent.com/rombmann/rb-horloge/<SHA>/gc";` puis Deploy.
   (Le source complet est `tools/worker_src.js`, avec `VERSION_GC` à remplacer par le SHA.)
3. Tester `https://rb-horloge.rombmann.workers.dev/hm.gif`, `/tb.gif`, `/c/moon.gif`.
4. Recoller dans Outlook la nouvelle `Signature Grande Complication RB-26.html` (le `?v=gc2` force le rafraîchissement).

## Fonctionnement du serveur
Chaque pièce mobile est un GIF en boucle infinie dont le serveur choisit la phase à l'ouverture :
aiguilles = boucle 12 h (1 image clé + 720 différences de 60 s), tourbillon = boucle 60 s (120 positions),
chiffres HH / MM / SS = boucles 24 h / 60 min / 60 s. La 1re et la dernière image d'une boucle ont des
durées calculées pour que chaque tour retombe exactement sur l'heure réelle.
Anti-cache : une pièce animée demandée sans paramètre `t` (adresse fixe de la signature) répond par une
redirection 302 vers la même adresse avec `&t=<unique>`. Les proxys d'images (Outlook / Microsoft) qui
gardent une copie par adresse reçoivent ainsi un GIF neuf à chaque ouverture. Les tuiles fixes `/s/`
et l'ancienne signature ne sont pas redirigées.
