# Mission : modéliser le Calibre RB-26 Grande Complication dans Inventor et l'intégrer à ma signature e-mail

## Contexte
Je suis Romain Bachmann, étudiant en mécanique (MCT, CPNV). Ma signature e-mail contient une montre
« Grande Complication » animée en direct (heure suisse réelle, tourbillon, quantième perpétuel, phase de lune…).
Aujourd'hui le cadran est dessiné en Python. Je veux le remplacer par un VRAI calibre modélisé dans
Autodesk Inventor Professional 2027 (sur ce PC, Windows, GPU RTX 5060), avec un rouage aux rapports exacts.

Tout le projet est sur GitHub : https://github.com/rombmann/rb-horloge (public, branche main).
- `inventor/CAHIER_DES_CHARGES.md` : géométrie EXACTE en mm, rouage, pièces, couleurs, rendus à produire. C'EST LA RÉFÉRENCE.
- `tools/` : chaîne Python qui découpe les rendus en tuiles GIF animées + génère la signature (voir `tools/README.md`).
- `tools/worker_src.js` : code du serveur Cloudflare Worker `rb-horloge` (déjà en ligne).
- `gc/` : tuiles actuellement en ligne (version dessinée en Python). NE PAS les écraser avant validation.

## Ce que tu dois faire, dans l'ordre
1. Cloner le dépôt (GitHub Desktop ou `git clone`), lire `inventor/CAHIER_DES_CHARGES.md` et `tools/README.md` en entier.
2. Créer un projet Inventor `RB-26` (dossier `inventor/cao/` du dépôt). Respecter le repère : origine au centre,
   Y vers 12 h, X vers 3 h, toutes les cotes en mm au centième près.
3. Modéliser dans cet ordre : boîte → cadran (avec TOUTES les ouvertures et guichets aux positions du tableau) →
   aiguilles → rouage via le Design Accelerator (engrenages droits, modules et nombres de dents du cahier des charges) →
   tourbillon (cage 3 bras, balancier, spiral, ancre, roue d'échappement 15 dents, pont supérieur, flèche verte) →
   minuterie → barillet/platine. Créer l'assemblage `RB-26.iam` avec des contraintes angulaires pilotables pour :
   aiguille des minutes, aiguille des heures, cage du tourbillon, balancier.
4. Vérifier le rouage : le rapport roue de centre → cage doit donner exactement 60 (1 tr/h → 1 tr/min),
   la minuterie exactement 12. Me montrer le calcul.
5. Écrire une règle iLogic qui produit les rendus définis section 4 du cahier des charges :
   caméra orthographique de dessus, champ 44,34 mm, 1170×1170 px, fond #0D1015, éclairage fixe,
   rendu SANS bruit aléatoire (préférer `View.SaveAsBitmap` en style « Réaliste »).
   Fichiers : `renders/bg.png`, `renders/hm/000.png`…`719.png`, `renders/tb/000.png`…`119.png`.
6. TEST AVANT LA GROSSE SÉRIE : produire seulement `bg.png`, `hm/000.png`, `hm/135.png`, `tb/000.png`, `tb/030.png`,
   les superposer au cadran actuel (`python tools/preview.py` donne la version Python pour comparaison) et vérifier que
   les centres du sous-cadran, du tourbillon, des guichets et de la lune tombent pile au même endroit
   (tolérance ±1 px à 1170 px). Me montrer les images et attendre mon accord.
7. Après mon accord : lancer toute la série (840 images), puis la chaîne Python décrite dans `tools/README.md`
   avec `RB_RENDERS=..\renders`, `RB_OUT=..\gc_inventor` (PAS `..\gc`), `RB_VERSION=gc2`.
8. Contrôler : poids des fichiers (`gc_inventor/hm/d.bin` idéalement < 1,2 Mo, `tb/d.bin` < 600 Ko ; sinon réduire le bruit
   ou les reflets), et ouvrir `Signature Grande Complication RB-26.html` en local pour vérifier l'alignement des tuiles.
9. Me montrer le résultat et attendre mon accord AVANT toute mise en ligne. Ensuite seulement :
   renommer `gc_inventor` en `gc`, commit + push, noter le SHA, et me guider pour remplacer le SHA dans la ligne
   `const DEPOT_GC = ...` du Worker sur le tableau de bord Cloudflare (ou le faire si tu as l'accès), puis Deploy et tester
   `https://rb-horloge.rombmann.workers.dev/hm.gif` et `/tb.gif`.

## Règles
- Je veux des explications détaillées à chaque étape, rien de vague.
- Ne jamais pousser sur GitHub ni modifier le Worker sans mon accord explicite.
- Ne pas supprimer l'ancienne version : les mails déjà envoyés l'utilisent encore.
- Si une cote ou un rapport du cahier des charges te semble impossible, arrête-toi et explique-moi pourquoi
  avant de changer quoi que ce soit (la position des tuiles ne doit pas bouger).
- Bonus si tout marche : une présentation Inventor (.ipn) avec la vue éclatée du mouvement, et un rendu Inventor Studio
  « hero » haute qualité de la montre pour mon portfolio.
