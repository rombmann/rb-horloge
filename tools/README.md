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
- `RB_Animer` : animation en direct dans la fenêtre Inventor (clic droit > Exécuter la règle, puis choix du mode) :
  `tourbillon` (1 min en 360 images), `minutes` (1 h), `heures` (12 h). Masque boîte, cadran, disques et pont
  pendant l'animation, puis remet `Minutes` et la visibilité comme avant (~35 images/s).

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
