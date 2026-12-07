# Calibre RB-26 Grande Complication — cahier des charges Inventor

Objectif : modéliser dans Autodesk Inventor le vrai calibre dont la signature e-mail montre le cadran,
puis produire les rendus que la chaîne `tools/` découpe en tuiles GIF animées.

## 1. Repère et échelle (À RESPECTER AU CENTIÈME)

- Origine = centre de la montre. Axe Y vers 12 h, axe X vers 3 h. Vue de dessus = vue côté cadran.
- Boîte : Ø 44,00 mm (rayon 22,00). Cadran : rayon 20,12 mm.
- Les positions ci-dessous correspondent EXACTEMENT au découpage en tuiles de la signature.

| Élément | Centre X (mm) | Centre Y (mm) | Dimension |
|---|---|---|---|
| Sous-cadran heures/minutes (aiguilles centrées ici) | 0,00 | +7,84 | rayon 8,53 |
| Ouverture tourbillon + anneau des secondes | 0,00 | −8,87 | rayon 7,16 |
| Cage du tourbillon (encombrement max) | 0,00 | −8,87 | rayon 4,86 |
| Guichet JOUR (champ blanc, texte ajouté par le script) | −13,64 | +9,55 | 7,50 × 2,73 |
| Guichet DATE (champ blanc) | −13,64 | +5,46 | 4,78 × 2,73 |
| Guichet MOIS (champ blanc) + 4 points bissextile dessous | +12,62 | −6,40 | 8,19 × 2,56 |
| Ouverture phase de lune (fond bleu nuit étoilé, lune ajoutée par le script) | −12,28 | −7,16 | rayon 3,41 |
| Réserve de marche : axe de l'aiguille (échelle 0–24–48 h sur arc de −60° à +60°) | +13,64 | +5,80 | rayon 5,12 |
| Bande lever/coucher du soleil (laisser le cadran nu) | 0,00 | −17,40 | 13,64 × 2,05 |

Contraintes : l'aiguille des minutes ≤ 7,1 mm, celle des heures ≤ 4,8 mm (elles doivent rester dans le sous-cadran).
Aucun élément mobile hors de la zone de sa tuile.

## 2. Rouage (rapports exacts — à générer avec le Design Accelerator, engrenages droits)

| Mobile | Roue Z | Pignon Z | Module | Vitesse |
|---|---|---|---|---|
| Barillet | 80 | — | 0,20 | ≈ 1 tr / 6 h 40 |
| Roue de centre (axe des minutes, sous le sous-cadran) | 80 | 12 | 0,20 | 1 tr / h |
| Roue moyenne | 75 | 10 | 0,20 | 8 tr / h |
| Roue de seconde = porteuse de la cage du tourbillon | — | 10 | 0,20 | 1 tr / min |
| Roue fixe du tourbillon (vissée sur la platine) | 96 | — | 0,08 | fixe |
| Pignon d'échappement (roule autour de la roue fixe) | — | 8 | 0,08 | 12 tr/min par rapport à la cage |
| Roue d'échappement à ancre suisse | 15 dents | — | — | 21 600 alternances/h (3 Hz) |
| Minuterie : chaussée Z10 → roue de minuterie Z30, pignon Z8 → roue des heures Z32 | | | 0,10 | 1 tr / 12 h |

Entraxes (module 0,20) : centre–moyenne 9,00 mm, moyenne–seconde 8,50 mm.
Positions : roue de centre (0 ; +7,84), roue de seconde / tourbillon (0 ; −8,87),
roue moyenne au point d'intersection ≈ (+2,60 ; −0,78) mm.
Échappement : 12 tr/min × 15 dents × 2 = 360 alternances/min = 21 600 A/h ✔.

## 3. Pièces à modéliser (ordre conseillé)

1. Boîte Ø44 (lunette, carrure), verre masqué pour les rendus.
2. Cadran Ø40,25 noir guilloché (clous de Paris), avec : sous-cadran (chiffres XII, III, VI, IX, index, piste minutes,
   « RB-26 », « GRANDE COMPLICATION »), ouverture tourbillon avec anneau secondes 0–60, guichets, ouverture lune,
   échelle de réserve de marche, piste des minutes extérieure (60 index).
3. Aiguilles feuille (heures, minutes) avec index luminescents verts (#8CCE68).
4. Rouage (section 2).
5. Tourbillon : cage 3 bras (titane/acier), balancier Ø ≈ 5,4 mm à 3 bras + vis, spiral bleui, ancre, roue d'échappement,
   pont supérieur fixe en arc traversant l'ouverture, petite flèche verte sur un bras de la cage (= trotteuse).
6. Minuterie, barillet, platine (cachés sous le cadran mais présents dans l'assemblage).

Couleurs : fond de rendu #0D1015, cadran #12161D, argent #D6DBE1, vert CPNV #6A9A4A, or #D6B268, rubis #B01630.

## 4. Rendus à produire (dossier `renders/`)

Caméra ORTHOGRAPHIQUE, vue de dessus, centrée sur (0;0), largeur de champ 44,34 mm, image 1170 × 1170 px,
fond #0D1015. Éclairage et caméra STRICTEMENT identiques pour toutes les images.
⚠️ Pas de bruit aléatoire : privilégier `View.SaveAsBitmap` en style visuel « Réaliste » (ombres + réflexions),
ou Inventor Studio avec un nombre d'itérations FIXE + débruitage. Un bruit qui change d'une image à l'autre
fait exploser le poids des GIF et provoque du scintillement.

| Fichier | Contenu |
|---|---|
| `renders/bg.png` | montre complète, aiguilles masquées |
| `renders/hm/000.png` … `719.png` | index i : aiguille des minutes à 6 × (i mod 60)°, heures à 0,5 × i° (sens horaire depuis 12 h) |
| `renders/tb/000.png` … `119.png` | index j : cage à 3 × j° ; balancier +110° si j pair, −110° si impair ; échappement entraîné |

Générer ces séries avec une règle iLogic (contraintes angulaires pilotées + SaveAsBitmap en boucle).
