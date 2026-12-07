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
