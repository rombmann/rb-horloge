' RB_Ponts : ponts, pierres et securite du mouvement RB-26 (a executer dans RB-26.iam, relancable)
' Implantation calculee et verifiee en 2D (tools : chaque plaque et chaque pied controles contre toutes les
' pieces du mouvement dans sa tranche de Z, jeu mini 0,15 mm). Cotes en mm, Z absolu (Z 0 = dessous platine,
' Z vers le cadran). Unites internes Inventor = cm.
'  1. Rochet aminci : rochet et bras de cliquet passent de Z 3,13-3,37 (0,24) a Z 3,26-3,38 (0,12) pour
'     liberer la place du pont de barillet (Z 3,11-3,25). Le cadran (Z 3,40) ne bouge pas.
'     Arbre de barillet prolonge vers le bas : pivot R 0,25 Z 0,60-1,90 dans une pierre de la platine.
'     Pilier de cliquet prolonge jusqu'a la platine (Z 1,00).
'  2. PontBarillet.ipt : plaque Z 3,11-3,25 (disque R 2,9 sur le barillet, deux bras vers les pieds),
'     pierre R 0,30-0,45, deux pieds R 0,40 Z 1,00-3,11 poses sur la platine.
'  3. PontRouage.ipt : plaque Z 2,16-2,38 sur roue de centre, roue moyenne et minuterie ;
'     pierres R 0,25-0,40 (centre, moyenne), trou R 0,15 pour l'axe plante de la minuterie, deux pieds.
'  4. Platine.ipt : 4 pierres R 0,25-0,45 Z 0,60-1,005 (centre, moyenne, barillet, cage).
'  5. CageTourbillon.ipt : barrette inferieure (axe d'ancre + roue d'echappement), coq superieur Z 2,80-2,92
'     avec 2 pierres, pierre du pivot inferieur du balancier, porte-piton + piton, pivot de cage.
'     Trou R 0,06 au passage de l'axe d'echappement (supprime l'ancienne interference).
'  6. Echappement.ipt : axe prolonge jusqu'a Z 2,86 (pivot dans le coq).
' Dard et petit plateau : voir RB_Ancre.vb.
Class ThisRule
Const DIR As String = "C:\ProjetSignature\rb-horloge\inventor\cao\"
Const BAX As Double = -7.967, BAY As Double = 3.24      ' barillet (assemblage)
Const CEX As Double = 0, CEY As Double = 7.84           ' roue de centre
Const MOX As Double = 2.598, MOY As Double = -0.777     ' roue moyenne
Const MIX As Double = 2, MIY As Double = 7.84           ' minuterie
Const TBX As Double = 0, TBY As Double = -8.87          ' cage de tourbillon
Const EX As Double = -1.4228, EY As Double = -3.9091    ' roue d'echappement (repere cage)
Const PX As Double = -1.14635, PY As Double = -3.14956  ' axe d'ancre (repere cage)
Dim tg As TransientGeometry
Dim doc As PartDocument
Dim cd As PartComponentDefinition
Dim asm As AssemblyDocument
Dim acd As AssemblyComponentDefinition
Dim ox As Double, oy As Double

Sub Main()
  tg = ThisApplication.TransientGeometry
  asm = ThisDoc.Document : acd = asm.ComponentDefinition
  Dim PB As Double() = {-5.8004, -6.2229, -5.8135, -6.3366, -5.8490, -6.4573, -5.9056, -6.5696, -5.9737, -6.6615, -6.0648, -6.7483, -6.1700, -6.8173, -6.2859, -6.8664, -6.3973, -6.8924, -6.5115, -6.8999, -6.6366, -6.8865, -6.7573, -6.8510, -6.8696, -6.7944, -6.9615, -6.7263, -7.0483, -6.6352, -7.1119, -6.5400, -7.1629, -6.4250, -7.1842, -6.3478, -7.1966, -6.2686, -7.1999, -6.1885, -7.1924, -6.0973, -7.1761, -6.0188, -7.1510, -5.9427, -7.1173, -5.8700, -7.0693, -5.7927, -8.0224, 0.3406, -8.2040, 0.3497, -8.3925, 0.3714, -8.5792, 0.4054, -8.7633, 0.4515, -8.9440, 0.5095, -9.1205, 0.5793, -9.2920, 0.6604, -9.4579, 0.7526, -9.6174, 0.8554, -9.7698, 0.9685, -9.9145, 1.0912, -10.0509, 1.2232, -10.1783, 1.3638, -10.2963, 1.5125, -10.4043, 1.6685, -10.5162, 1.8576, -16.5979, 0.0528, -16.6526, -0.0127, -16.7055, -0.0639, -16.8250, -0.1495, -16.9589, -0.2102, -17.1021, -0.2436, -17.2000, -0.2500, -17.3100, -0.2419, -17.4177, -0.2177, -17.5095, -0.1831, -17.6064, -0.1303, -17.6945, -0.0639, -17.7639, 0.0055, -17.8303, 0.0936, -17.8780, 0.1793, -17.9177, 0.2823, -17.9400, 0.3778, -17.9499, 0.4877, -17.9436, 0.5979, -17.9244, 0.6941, -17.8881, 0.7983, -17.8433, 0.8856, -17.7639, 0.9945, -17.6566, 1.0950, -17.5427, 1.1671, -17.4177, 1.2177, -17.2979, 1.2436, -17.1755, 1.2496, -17.0537, 1.2356, -16.9393, 1.2032, -10.8577, 3.0080, -10.8670, 3.2400, -10.8573, 3.4770, -10.8283, 3.7124, -10.7912, 3.8985, -10.7280, 4.1271, -10.6463, 4.3498, -10.5466, 4.5650, -10.4544, 4.7309, -10.3516, 4.8904, -10.2087, 5.0797, -10.0509, 5.2568, -9.8791, 5.4203, -9.6945, 5.5693, -9.4984, 5.7027, -9.3341, 5.7976, -9.1205, 5.9007, -8.9885, 5.9541, -8.8088, 6.0151, -8.6716, 6.0531, -8.4861, 6.0932, -8.2984, 6.1210, -8.1567, 6.1338, -7.9670, 6.1400, -7.7773, 6.1338, -7.5885, 6.1152, -7.4012, 6.0843, -7.2164, 6.0412, -7.0799, 6.0010, -6.9455, 5.9541, -6.7701, 5.8815, -6.5999, 5.7976, -6.4761, 5.7274, -6.3166, 5.6246, -6.2016, 5.5407, -6.0549, 5.4203, -5.9164, 5.2906, -5.7867, 5.1521, -5.6663, 5.0054, -5.5557, 4.8512, -5.4796, 4.7309, -5.3874, 4.5650, -5.3063, 4.3935, -5.2365, 4.2170, -5.1919, 4.0818, -5.1428, 3.8985, -5.1057, 3.7124, -5.0860, 3.5714, -5.0705, 3.3823, -5.0686, 3.1451, -5.0860, 2.9086, -5.1227, 2.6742, -5.1658, 2.4894, -5.2365, 2.2630, -5.3255, 2.0431, -5.4321, 1.8313, -5.5557, 1.6288, -5.6955, 1.4372, -5.8504, 1.2576, -6.0195, 1.0912, -6.2016, 0.9393, -6.3955, 0.8027, -6.5999, 0.6824, -6.8135, 0.5793, -7.0343, 0.4941, -6.0812, -5.6392, -6.0132, -5.6970, -5.9589, -5.7559, -5.9056, -5.8304, -5.8672, -5.9007, -5.8371, -5.9750, -5.8135, -6.0634, -5.8023, -6.1428}
  Dim PR As Double() = {10.1992, -6.5343, 10.1887, -6.6253, 10.1664, -6.7141, 10.1328, -6.7993, 10.0883, -6.8793, 10.0338, -6.9529, 9.9701, -7.0187, 9.8984, -7.0756, 9.8198, -7.1227, 9.7358, -7.1591, 9.6478, -7.1842, 9.5572, -7.1977, 9.4657, -7.1992, 9.3747, -7.1887, 9.2859, -7.1664, 9.2007, -7.1328, 9.1207, -7.0883, 9.0559, -7.0411, 8.9891, -6.9785, 8.9378, -6.9170, 8.8881, -6.8400, 8.8490, -6.7573, 8.8239, -6.6812, 8.8060, -6.5914, 8.8000, -6.5042, 2.8199, -1.5456, 2.7024, -1.5702, 2.5849, -1.5769, 2.4548, -1.5641, 2.3408, -1.5345, 2.2209, -1.4825, 2.1214, -1.4196, 2.0231, -1.3334, 1.9477, -1.2430, 1.8805, -1.1308, 1.8324, -1.0092, 1.8048, -0.8814, 1.7984, -0.7508, 1.8134, -0.6209, 1.8493, -0.4952, 1.9052, -0.3770, 1.9762, -0.2736, -0.2227, 7.0197, -0.3381, 7.0601, -0.4370, 7.1109, -0.5284, 7.1742, -0.6108, 7.2489, -0.6827, 7.3337, -0.7430, 7.4271, -0.7905, 7.5276, -0.8245, 7.6335, -0.8459, 7.7567, -0.8490, 7.8817, -0.8337, 8.0058, -0.7955, 8.1394, -0.7430, 8.2529, -0.6744, 8.3574, -0.5911, 8.4508, -0.4951, 8.5309, -0.4129, 8.5830, -0.3253, 8.6253, -0.2334, 8.6573, -0.1385, 8.6786, -0.0417, 8.6890, 0.0556, 8.6882, 0.1522, 8.6763, 0.2467, 8.6534, 0.3381, 8.6199, 0.4250, 8.5761, 0.5063, 8.5227, 0.5811, 8.4604, 0.6481, 8.3899, 0.7067, 8.3122, 0.7561, 8.2284, 0.7953, 8.1400, 1.7354, 8.1400, 1.8231, 8.1987, 1.9220, 8.2323, 2.0262, 8.2391, 2.1286, 8.2188, 2.2276, 8.1689, 2.3050, 8.0988, 2.3643, 8.0051, 2.3947, 7.9052, 2.3981, 7.8008, 2.3720, 7.6930, 2.3173, 7.5965, 2.2386, 7.5189, 9.8463, 4.8040, 9.9111, 4.8376, 9.9859, 4.8664, 10.1314, 4.8966, 10.2800, 4.8954, 10.4250, 4.8629, 10.5300, 4.8173, 10.6170, 4.7622, 10.7030, 4.6868, 10.7690, 4.6077, 10.8227, 4.5198, 10.8629, 4.4250, 10.8907, 4.3140, 10.8999, 4.2115, 10.8940, 4.1086, 10.8731, 4.0078, 10.8376, 3.9111, 10.7820, 3.8111, 10.7109, 3.7215, 10.6352, 3.6517, 10.5500, 3.5938, 10.4573, 3.5490, 10.3590, 3.5183, 10.2458, 3.5015, 10.1428, 3.5023, 10.0299, 3.5210, 9.9427, 3.5490, 9.8700, 3.5827, 9.7923, 3.6310, 9.7299, 3.6813, 9.6737, 3.7385, 9.6180, 3.8111, 9.5773, 3.8802, 9.5438, 3.9564, 0.6881, 7.1166, 2.8379, -0.0139, 2.9635, -0.0654, 3.0746, -0.1344, 3.1819, -0.2301, 3.2632, -0.3325, 3.3320, -0.4588, 3.3740, -0.5826, 3.3953, -0.7116, 3.3944, -0.8528, 9.3745, -5.8113, 9.5229, -5.8004, 9.6027, -5.8076, 9.6812, -5.8239, 9.7573, -5.8490, 9.8300, -5.8827, 9.9529, -5.9662, 10.0109, -6.0215, 10.0622, -6.0830, 10.1062, -6.1500, 10.1422, -6.2216, 10.1699, -6.2968, 10.1887, -6.3747, 10.1985, -6.4542}
  Dim COQ As Double() = {-1.4228, -4.2091, -1.4813, -4.2033, -1.5192, -4.1932, -1.5555, -4.1782, -1.5895, -4.1585, -4.0088, -2.4256, -4.0490, -2.3826, -4.0801, -2.3327, -4.1008, -2.2776, -4.1104, -2.2196, -4.1084, -2.1608, -4.0951, -2.1036, -4.0708, -2.0500, -4.0366, -2.0022, -4.0088, -1.9744, -3.9610, -1.9402, -3.9258, -1.9228, -3.8886, -1.9102, -3.8502, -1.9026, -3.7914, -1.9006, -3.7525, -1.9058, -3.7146, -1.9159, -1.0507, -2.9186, -1.0214, -2.9331, -0.9815, -2.9616, -0.9584, -2.9847, -0.9385, -3.0107, -0.9154, -3.0539, -0.9049, -3.0849, -0.8985, -3.1169, -0.8963, -3.1496, -0.8985, -3.1822, -0.9049, -3.2143, -1.1387, -4.0055, -1.1630, -4.0591, -1.1848, -4.0917, -1.2250, -4.1347, -1.2561, -4.1585, -1.2901, -4.1782, -1.3264, -4.1932, -1.3643, -4.2033}
  Dim BARRE As Double() = {-1.0054, -3.2009, -1.3639, -4.1859, -1.6458, -4.0833, -1.2873, -3.0983}
  Dim PORTE As Double() = {3.7110, -2.2750, 2.0600, -0.0750, 2.2600, 0.0750, 3.9110, -2.1250}
  Dim cage As PartDocument = acd.Occurrences.ItemByName("CageTourbillon:1").Definition.Document
  Dim plat As PartDocument = acd.Occurrences.ItemByName("Platine:1").Definition.Document
  Dim appPont As Asset = plat.ComponentDefinition.Features.Item("Platine").Appearance
  Dim etape As String = ""
  ThisApplication.SilentOperation = True
  Try
  etape = "1"
  ' ---------- 1. rochet aminci, arbre et pilier prolonges ----------
  doc = acd.Occurrences.ItemByName("ArbreBarillet:1").Definition.Document : cd = doc.ComponentDefinition
  ox = BAX : oy = BAY
  cd.WorkPlanes.Item("Work Plane6").SetFixed(tg.CreatePoint(0, 0, 0.326), tg.CreateUnitVector(1, 0, 0), tg.CreateUnitVector(0, 1, 0))
  CType(cd.Features.Item("Rochet"), ExtrudeFeature).Extent.Distance.Expression = "0.12 mm"
  Dim app As Asset = cd.Features.Item("Arbre de barillet").Appearance
  Del("Pivot inferieur")
  Dim sk As PlanarSketch = SkZ(0.6) : Circ(sk, BAX, BAY, 0.25)
  Ext(sk, 1.3, PartFeatureOperationEnum.kJoinOperation, "Pivot inferieur").Appearance = app
  doc.Update() : doc.Save2(False)
  doc = acd.Occurrences.ItemByName("Cliquet:1").Definition.Document : cd = doc.ComponentDefinition
  cd.WorkPlanes.Item("Work Plane4").SetFixed(tg.CreatePoint(0, 0, 0.326), tg.CreateUnitVector(1, 0, 0), tg.CreateUnitVector(0, 1, 0))
  CType(cd.Features.Item("Bras de cliquet"), ExtrudeFeature).Extent.Distance.Expression = "0.12 mm"
  app = cd.Features.Item("Pilier de cliquet").Appearance
  Del("Pied de pilier")
  sk = SkZ(1.0) : Circ(sk, BAX - 8.75, BAY + 0.35, 0.3)
  Ext(sk, 0.9, PartFeatureOperationEnum.kJoinOperation, "Pied de pilier").Appearance = app
  doc.Update() : doc.Save2(False)

  etape = "2"
  ' ---------- 2. pont de barillet ----------
  doc = Piece("PontBarillet") : cd = doc.ComponentDefinition : ox = 0 : oy = 0
  Vider()
  Dim aP As Asset = Copie(appPont), rub As Asset = CopyApp(cage, "RB Rubis")
  sk = SkZ(3.11) : Poly(sk, PB)
  Ext(sk, 0.14, PartFeatureOperationEnum.kNewBodyOperation, "Plaque").Appearance = aP
  sk = SkZ(3.11) : Circ(sk, BAX, BAY, 0.45)
  Ext(sk, 0.14, PartFeatureOperationEnum.kCutOperation, "Logement pierre")
  sk = SkZ(3.11) : Circ(sk, BAX, BAY, 0.3) : Circ(sk, BAX, BAY, 0.45)
  Rubis(Ext(sk, 0.145, PartFeatureOperationEnum.kJoinOperation, "Pierre de barillet"), rub)
  sk = SkZ(1.0) : Circ(sk, -17.2, 0.5, 0.4) : Circ(sk, -6.5, -6.2, 0.4)
  Ext(sk, 2.11, PartFeatureOperationEnum.kJoinOperation, "Pieds").Appearance = aP
  cd.SurfaceBodies.Item(1).Name = "Pont de barillet"
  doc.Update() : doc.Save2(False)

  etape = "3"
  ' ---------- 3. pont de rouage ----------
  doc = Piece("PontRouage") : cd = doc.ComponentDefinition : ox = 0 : oy = 0
  Vider()
  aP = Copie(appPont) : rub = CopyApp(cage, "RB Rubis")
  sk = SkZ(2.16) : Poly(sk, PR)
  Ext(sk, 0.22, PartFeatureOperationEnum.kNewBodyOperation, "Plaque").Appearance = aP
  sk = SkZ(2.16) : Circ(sk, CEX, CEY, 0.4) : Circ(sk, MOX, MOY, 0.4) : Circ(sk, MIX, MIY, 0.15)
  Ext(sk, 0.22, PartFeatureOperationEnum.kCutOperation, "Logements et trou de minuterie")
  sk = SkZ(2.16) : Circ(sk, CEX, CEY, 0.25) : Circ(sk, CEX, CEY, 0.4) : Circ(sk, MOX, MOY, 0.25) : Circ(sk, MOX, MOY, 0.4)
  Rubis(Ext(sk, 0.225, PartFeatureOperationEnum.kJoinOperation, "Pierres"), rub)
  sk = SkZ(1.0) : Circ(sk, 10.2, 4.2, 0.4) : Circ(sk, 9.5, -6.5, 0.4)
  Ext(sk, 1.16, PartFeatureOperationEnum.kJoinOperation, "Pieds").Appearance = aP
  cd.SurfaceBodies.Item(1).Name = "Pont de rouage"
  doc.Update() : doc.Save2(False)

  etape = "4"
  ' ---------- 4. pierres de la platine ----------
  doc = plat : cd = doc.ComponentDefinition : ox = 0 : oy = 0
  rub = CopyApp(cage, "RB Rubis")
  Del("Pierres") : Del("Logements pierres")
  sk = SkZ(0.6)
  For Each c As Double() In New Double()() {New Double() {CEX, CEY}, New Double() {MOX, MOY}, New Double() {BAX, BAY}, New Double() {TBX, TBY}}
    Circ(sk, c(0), c(1), 0.45)
  Next
  Ext(sk, 0.4, PartFeatureOperationEnum.kCutOperation, "Logements pierres")
  sk = SkZ(0.6)
  For Each c As Double() In New Double()() {New Double() {CEX, CEY}, New Double() {MOX, MOY}, New Double() {BAX, BAY}, New Double() {TBX, TBY}}
    Circ(sk, c(0), c(1), 0.25) : Circ(sk, c(0), c(1), 0.45)
  Next
  Rubis(Ext(sk, 0.405, PartFeatureOperationEnum.kJoinOperation, "Pierres"), rub)
  doc.Update() : doc.Save2(False)

  etape = "5"
  ' ---------- 5. cage : barrette, coq, pierres, piton ----------
  doc = cage : cd = doc.ComponentDefinition : ox = 0 : oy = 0
  Dim ac As Asset = CopyApp(cage, "RB Acier") : rub = CopyApp(cage, "RB Rubis")
  For Each nm As String In New String() {"Pivot de cage", "Piton", "Porte-piton", "Pierre de balancier", "Trou de balancier", "Pierres du coq", "Trous du coq", "Coq", "Pierre d'ancre", "Trous echappement-ancre", "Bout de barrette", "Barrette inferieure"}
    Del(nm)
  Next
  sk = SkZ(2.15) : Poly(sk, BARRE)
  Ext(sk, 0.15, PartFeatureOperationEnum.kJoinOperation, "Barrette inferieure").Appearance = ac
  sk = SkZ(2.15) : Circ(sk, PX, PY, 0.15)
  Ext(sk, 0.15, PartFeatureOperationEnum.kJoinOperation, "Bout de barrette").Appearance = ac
  sk = SkZ(2.1) : Circ(sk, EX, EY, 0.06) : Circ(sk, PX, PY, 0.045)
  Ext(sk, 0.3, PartFeatureOperationEnum.kCutOperation, "Trous echappement-ancre")
  sk = SkZ(2.3) : Circ(sk, PX, PY, 0.045) : Circ(sk, PX, PY, 0.12)
  Rubis(Ext(sk, 0.08, PartFeatureOperationEnum.kJoinOperation, "Pierre d'ancre"), rub)
  For Each fc As Face In cd.Features.Item("Pivot d'echappement").Faces : fc.Appearance = rub : Next
  sk = SkZ(2.8) : Poly(sk, COQ)
  Ext(sk, 0.12, PartFeatureOperationEnum.kJoinOperation, "Coq").Appearance = ac
  sk = SkZ(2.8) : Circ(sk, EX, EY, 0.06) : Circ(sk, PX, PY, 0.045)
  Ext(sk, 0.12, PartFeatureOperationEnum.kCutOperation, "Trous du coq")
  sk = SkZ(2.8) : Circ(sk, EX, EY, 0.06) : Circ(sk, EX, EY, 0.15) : Circ(sk, PX, PY, 0.045) : Circ(sk, PX, PY, 0.12)
  Rubis(Ext(sk, 0.16, PartFeatureOperationEnum.kJoinOperation, "Pierres du coq"), rub)
  sk = SkZ(2.24) : Circ(sk, 0, 0, 0.05)
  Ext(sk, 0.06, PartFeatureOperationEnum.kCutOperation, "Trou de balancier")
  sk = SkZ(2.3) : Circ(sk, 0, 0, 0.05) : Circ(sk, 0, 0, 0.18)
  Rubis(Ext(sk, 0.01, PartFeatureOperationEnum.kJoinOperation, "Pierre de balancier"), rub)
  sk = SkZ(2.96) : Poly(sk, PORTE)
  Ext(sk, 0.08, PartFeatureOperationEnum.kJoinOperation, "Porte-piton").Appearance = ac
  sk = SkZ(2.88) : Circ(sk, 2.16, 0, 0.07)
  Ext(sk, 0.16, PartFeatureOperationEnum.kJoinOperation, "Piton").Appearance = ac
  sk = SkZ(0.6) : Circ(sk, 0, 0, 0.25)
  Ext(sk, 0.4, PartFeatureOperationEnum.kJoinOperation, "Pivot de cage").Appearance = ac
  doc.Update() : doc.Save2(False)

  etape = "6"
  ' ---------- 6. axe d'echappement prolonge (Z 1,75-2,86) ----------
  doc = acd.Occurrences.ItemByName("Echappement:1").Definition.Document : cd = doc.ComponentDefinition
  CType(cd.Features.Item("Axe d'echappement"), ExtrudeFeature).Extent.Distance.Expression = "1.11 mm"
  doc.Update() : doc.Save2(False)
  Catch ex As Exception
    Logger.Error("etape " & etape & " : " & ex.Message)
  Finally
    ThisApplication.SilentOperation = False
  End Try
  asm.Update()
  For Each nm As String In New String() {"PontBarillet:1", "PontRouage:1"}
    Dim b As Box = acd.Occurrences.ItemByName(nm).RangeBox
    Logger.Info(String.Format("{0} : X {1:F2}..{2:F2}  Y {3:F2}..{4:F2}  Z {5:F2}..{6:F2} mm", nm, b.MinPoint.X * 10, b.MaxPoint.X * 10, b.MinPoint.Y * 10, b.MaxPoint.Y * 10, b.MinPoint.Z * 10, b.MaxPoint.Z * 10))
  Next
End Sub

' piece du mouvement : ouverte si elle existe deja dans l'assemblage, sinon creee et placee (fixe, repere = assemblage)
Function Piece(nm As String) As PartDocument
  For Each o As ComponentOccurrence In acd.Occurrences
    If o.Name = nm & ":1" Then Return o.Definition.Document
  Next
  Dim p As PartDocument = Nothing
  Try
    p = ThisApplication.Documents.Open(DIR & nm & ".ipt", False)
  Catch
    Dim tpl As String = ThisApplication.FileManager.GetTemplateFile(DocumentTypeEnum.kPartDocumentObject, SystemOfMeasureEnum.kMetricSystemOfMeasure)
    p = ThisApplication.Documents.Add(DocumentTypeEnum.kPartDocumentObject, tpl, False)
    p.SaveAs(DIR & nm & ".ipt", False)
  End Try
  Dim occ As ComponentOccurrence = acd.Occurrences.Add(DIR & nm & ".ipt", tg.CreateMatrix())
  occ.Grounded = True
  Return occ.Definition.Document
End Function
Sub Vider()
  For i As Integer = cd.Features.Count To 1 Step -1 : cd.Features.Item(i).Delete() : Next
  For i As Integer = cd.WorkPlanes.Count To 4 Step -1
    Try : cd.WorkPlanes.Item(i).Delete() : Catch : End Try
  Next
End Sub
Sub Del(nm As String)
  Try : cd.Features.Item(nm).Delete(False, False, False) : Catch : End Try
End Sub
Sub Rubis(f As ExtrudeFeature, a As Asset)
  f.Appearance = a
  For Each fc As Face In f.Faces : fc.Appearance = a : Next
End Sub
Function Copie(a As Asset) As Asset
  For Each x As Asset In doc.AppearanceAssets
    If x.DisplayName = a.DisplayName Then Return x
  Next
  Return a.CopyTo(doc)
End Function
Function P2(x As Double, y As Double) As Point2d
  Return tg.CreatePoint2d((x - ox) / 10, (y - oy) / 10)
End Function
Sub Circ(sk As PlanarSketch, x As Double, y As Double, r As Double)
  sk.SketchCircles.AddByCenterRadius(P2(x, y), r / 10)
End Sub
Function SkZ(z As Double) As PlanarSketch
  Dim wp As WorkPlane = cd.WorkPlanes.AddFixed(tg.CreatePoint(0, 0, z / 10), tg.CreateUnitVector(1, 0, 0), tg.CreateUnitVector(0, 1, 0))
  wp.Visible = False
  Return cd.Sketches.Add(wp)
End Function
Function Ext(sk As PlanarSketch, h As Double, op As PartFeatureOperationEnum, nm As String) As ExtrudeFeature
  Dim ed As ExtrudeDefinition = cd.Features.ExtrudeFeatures.CreateExtrudeDefinition(sk.Profiles.AddForSolid(), op)
  ed.SetDistanceExtent(h / 10, PartFeatureExtentDirectionEnum.kPositiveExtentDirection)
  Dim f As ExtrudeFeature = cd.Features.ExtrudeFeatures.Add(ed)
  f.Name = nm
  Return f
End Function
Sub Poly(sk As PlanarSketch, c As Double())
  Dim n As Integer = c.Length \ 2
  Dim first As SketchPoint = Nothing, prev As SketchPoint = Nothing
  For i As Integer = 0 To n - 1
    Dim ln As SketchLine
    If i = 0 Then
      ln = sk.SketchLines.AddByTwoPoints(P2(c(0), c(1)), P2(c(2), c(3))) : first = ln.StartSketchPoint
    ElseIf i < n - 1 Then
      ln = sk.SketchLines.AddByTwoPoints(prev, P2(c(2 * i + 2), c(2 * i + 3)))
    Else
      ln = sk.SketchLines.AddByTwoPoints(prev, first)
    End If
    prev = ln.EndSketchPoint
  Next
End Sub
Function CopyApp(src As PartDocument, nm As String) As Asset
  For Each a As Asset In doc.AppearanceAssets
    If a.DisplayName = nm Then Return a
  Next
  For Each a As Asset In src.AppearanceAssets
    If a.DisplayName = nm Then Return a.CopyTo(doc)
  Next
  Throw New Exception("apparence introuvable : " & nm)
End Function
End Class
