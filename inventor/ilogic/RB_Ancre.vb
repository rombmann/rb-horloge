' RB_Ancre : echappement a ancre suisse complet (a executer dans RB-26.iam, relancable)
' Geometrie calculee et verifiee en 2D (tools : simulation du cycle repos / degagement / impulsion / chute).
'  1. Echappement.ipt : nouveau profil des 15 dents (dent suisse pointue, flanc de repos devant,
'     roue tournant dans le sens horaire dans la cage). Tete R 0,70, pied R 0,48 (inchanges).
'  2. Ancre.ipt : corps + fourchette a cornes (acier, Z 2,39-2,49), palettes d'entree et de sortie
'     (rubis, Z 2,385-2,495), axe R 0,045 Z 2,20-2,86, dard de securite Z 2,32-2,39.
'     Origine de la piece sur l'axe d'ancre.
'     Axe d'ancre sur la ligne roue-balancier, a 0,808 mm du centre de la roue (= 0,70 / cos 30 deg :
'     les palettes embrassent 2,5 dents).
'  3. CageTourbillon.ipt : l'axe de travail "Axe ancre" est deplace sur le nouvel axe.
'  4. Balancier.ipt : grand plateau R 0,68 (Z 2,50-2,60) et cheville rubis R 0,05 a 0,58 mm de l'axe
'     (Z 2,39-2,50, elle descend dans la fourchette). Au repos (AngleBalancier = 0) la cheville est sur la
'     ligne des centres balancier -> ancre. Petit plateau R 0,40 (Z 2,32-2,38) avec croissant R 0,14
'     pour le passage du dard ; pivot inferieur R 0,05 Z 2,24-2,32.
'     Securite (verifiee en 2D) : jeu dard/plateau 0,027 mm en butee, 0,05 mm dans le croissant,
'     angle de securite 0,87 deg < repos 2 deg.
' Reglages : butees d'ancre +-5 deg, repos 2 deg, tirage 12 deg, levee du balancier 50 deg.
' Cotes en mm dans le repere de la cage (Z absolu du mouvement), unites internes Inventor = cm.
Class ThisRule
Const DIR As String = "C:\ProjetSignature\rb-horloge\inventor\cao\"
Const PX As Double = -1.14635, PY As Double = -3.14956   ' axe de l'ancre dans la cage
Const CHX As Double = -0.19837, CHY As Double = -0.54502 ' cheville dans le repere du balancier
Dim tg As TransientGeometry
Dim doc As PartDocument
Dim cd As PartComponentDefinition
Dim asm As AssemblyDocument
Dim acd As AssemblyComponentDefinition
Dim ox As Double, oy As Double   ' origine de la piece en cours, dans le repere de la cage

Sub Main()
  tg = ThisApplication.TransientGeometry
  asm = ThisDoc.Document : acd = asm.ComponentDefinition
  Dim ROUE As Double() = {0.00000, 0.48000, 0.35000, 0.60622, 0.19523, 0.43850, 0.56631, 0.41145, 0.35671, 0.32118, 0.68470, 0.14554, 0.45651, 0.14833, 0.68470, -0.14554, 0.47737, -0.05017, 0.56631, -0.41145, 0.41569, -0.24000, 0.35000, -0.60622, 0.28214, -0.38833, 0.07317, -0.69617, 0.09980, -0.46951, -0.21631, -0.66574, -0.09980, -0.46951, -0.46839, -0.52020, -0.28214, -0.38833, -0.63948, -0.28472, -0.41569, -0.24000, -0.70000, -0.00000, -0.47737, -0.05017, -0.63948, 0.28472, -0.45651, 0.14833, -0.46839, 0.52020, -0.35671, 0.32118, -0.21631, 0.66574, -0.19523, 0.43850, 0.07317, 0.69617}
  Dim CORPS As Double() = {-1.11844, -3.21916, -1.13575, -3.22380, -1.15288, -3.22427, -1.16968, -3.22083, -1.18733, -3.21237, -1.19880, -3.20316, -1.20825, -3.19190, -1.21532, -3.17901, -1.22020, -3.16263, -1.36735, -3.05121, -1.37222, -3.10689, -1.40667, -3.09906, -1.39183, -2.92938, -1.52133, -2.89995, -1.53618, -3.06963, -1.57063, -3.06180, -1.54835, -2.80712, -1.34994, -2.85221, -1.35603, -2.92181, -1.16454, -3.06679, -0.32891, -0.69957, -0.45125, -0.65504, -0.33486, -0.33525, -0.31590, -0.38107, -0.29504, -0.42249, -0.27214, -0.46092, -0.24552, -0.49913, -0.27865, -0.59016, -0.16589, -0.63121, -0.13276, -0.54017, -0.08780, -0.52802, -0.04556, -0.51329, -0.00296, -0.49497, 0.04102, -0.47206, -0.07538, -0.79185, -0.19772, -0.74732, -1.08335, -3.10888, -1.07906, -3.11645, -0.65946, -3.27736, -0.54535, -3.20879, -0.50717, -3.41838, -0.72988, -3.55220, -0.73659, -3.51539, -0.58880, -3.42660, -0.61357, -3.29062, -0.76136, -3.37942, -0.76592, -3.35434}
  Dim PAL_E As Double() = {-1.54748, -3.19881, -1.41797, -3.22824, -1.39183, -2.92938, -1.52133, -2.89995}
  Dim DARD As Double() = {-0.37249, -0.87721, -0.27852, -0.91142, -0.09807, -0.32792, -0.13566, -0.31424}
  Dim PAL_S As Double() = {-0.87072, -3.44513, -0.84595, -3.58111, -0.58880, -3.42660, -0.61357, -3.29062}
  Dim cageOcc As ComponentOccurrence = acd.Occurrences.ItemByName("CageTourbillon:1")
  Dim cage As PartDocument = cageOcc.Definition.Document
  Dim ancOcc As ComponentOccurrence = acd.Occurrences.ItemByName("Ancre:1")
  ThisApplication.SilentOperation = True
  Try
  ' ---------- 1. roue d'echappement ----------
  doc = acd.Occurrences.ItemByName("Echappement:1").Definition.Document : cd = doc.ComponentDefinition
  ox = 0 : oy = 0
  Dim acierR As Asset = cd.Features.Item("Pignon d'echappement").Appearance
  Try : cd.Features.Item("Roue d'echappement").Delete(False, False, False) : Catch : End Try
  Dim sk As PlanarSketch = SkZ(2.4)
  Poly(sk, ROUE)
  Ext(sk, 0.1, PartFeatureOperationEnum.kJoinOperation, "Roue d'echappement").Appearance = acierR
  doc.Update() : doc.Save2(False)

  ' ---------- 2. Ancre.ipt ----------
  doc = ancOcc.Definition.Document : cd = doc.ComponentDefinition
  ox = PX : oy = PY
  For i As Integer = cd.Features.Count To 1 Step -1 : cd.Features.Item(i).Delete() : Next
  For i As Integer = cd.WorkPlanes.Count To 4 Step -1
    Try : cd.WorkPlanes.Item(i).Delete() : Catch : End Try
  Next
  Dim acier As Asset = CopyApp(cage, "RB Acier"), rubis As Asset = CopyApp(cage, "RB Rubis")
  sk = SkZ(2.39) : Poly(sk, CORPS)
  Ext(sk, 0.1, PartFeatureOperationEnum.kNewBodyOperation, "Corps et fourchette").Appearance = acier
  ' palettes 0,005 mm plus hautes et plus basses que le corps : leurs faces restent distinctes (couleur rubis)
  sk = SkZ(2.385) : Poly(sk, PAL_E)
  Ext(sk, 0.11, PartFeatureOperationEnum.kJoinOperation, "Palette d'entree").Appearance = rubis
  sk = SkZ(2.385) : Poly(sk, PAL_S)
  Ext(sk, 0.11, PartFeatureOperationEnum.kJoinOperation, "Palette de sortie").Appearance = rubis
  ' axe Z 2,20-2,86 : pivot inferieur dans la barrette de la serge, pivot superieur dans le coq (RB_Ponts)
  sk = SkZ(2.2)
  sk.SketchCircles.AddByCenterRadius(P2(PX, PY), 0.045 / 10)
  Ext(sk, 0.66, PartFeatureOperationEnum.kJoinOperation, "Axe d'ancre").Appearance = acier
  ' dard de securite : sous la fourchette (Z 2,32-2,39), pointe a 0,342 mm de l'axe du balancier
  sk = SkZ(2.32) : Poly(sk, DARD)
  Ext(sk, 0.07, PartFeatureOperationEnum.kJoinOperation, "Dard").Appearance = acier
  ' palettes fusionnees avec le corps : on colore leurs faces une par une, sinon elles restent acier
  For Each nm As String In New String() {"Palette d'entree", "Palette de sortie"}
    For Each fc As Face In cd.Features.Item(nm).Faces : fc.Appearance = rubis : Next
  Next
  cd.SurfaceBodies.Item(1).Name = "Ancre"
  doc.Update() : doc.Save2(False)

  ' ---------- 3. axe de l'ancre dans la cage ----------
  Dim ccd As PartComponentDefinition = cage.ComponentDefinition
  Dim axe As WorkAxis = ccd.WorkAxes.Item("Axe ancre")
  axe.SetFixed(tg.CreatePoint(PX / 10, PY / 10, 0), tg.CreateUnitVector(0, 0, 1))
  cage.Update() : cage.Save2(False)

  ' ---------- 4. grand plateau et cheville ----------
  doc = acd.Occurrences.ItemByName("Balancier:1").Definition.Document : cd = doc.ComponentDefinition
  ox = 0 : oy = 0
  Dim acierB As Asset = cd.Features.Item("Axe de balancier").Appearance
  Dim rubisB As Asset = CopyApp(cage, "RB Rubis")
  For Each nm As String In New String() {"Croissant", "Petit plateau", "Pivot inferieur", "Cheville", "Plateau"}
    Try : cd.Features.Item(nm).Delete(False, False, False) : Catch : End Try
  Next
  sk = SkZ(2.5) : sk.SketchCircles.AddByCenterRadius(P2(0, 0), 0.68 / 10)
  Ext(sk, 0.1, PartFeatureOperationEnum.kJoinOperation, "Plateau").Appearance = acierB
  sk = SkZ(2.39) : sk.SketchCircles.AddByCenterRadius(P2(CHX, CHY), 0.05 / 10)
  Ext(sk, 0.11, PartFeatureOperationEnum.kJoinOperation, "Cheville").Appearance = rubisB
  ' petit plateau (securite) R 0,40 Z 2,32-2,38, croissant R 0,14 centre a 0,36 mm sur la ligne de la cheville
  sk = SkZ(2.32) : sk.SketchCircles.AddByCenterRadius(P2(0, 0), 0.4 / 10)
  Ext(sk, 0.06, PartFeatureOperationEnum.kJoinOperation, "Petit plateau").Appearance = acierB
  sk = SkZ(2.32) : sk.SketchCircles.AddByCenterRadius(P2(CHX * 0.36 / 0.58, CHY * 0.36 / 0.58), 0.14 / 10)
  Ext(sk, 0.06, PartFeatureOperationEnum.kCutOperation, "Croissant")
  ' pivot inferieur R 0,05 Z 2,24-2,32 (pierre dans le moyeu de la cage, RB_Ponts)
  sk = SkZ(2.24) : sk.SketchCircles.AddByCenterRadius(P2(0, 0), 0.05 / 10)
  Ext(sk, 0.08, PartFeatureOperationEnum.kJoinOperation, "Pivot inferieur").Appearance = acierB
  doc.Update() : doc.Save2(False)
  Finally
    ThisApplication.SilentOperation = False
  End Try

  asm.Update()
  Dim b As Box = ancOcc.RangeBox
  Logger.Info(String.Format("Ancre : X {0:F3}..{1:F3}  Y {2:F3}..{3:F3}  Z {4:F2}..{5:F2} mm", b.MinPoint.X * 10, b.MaxPoint.X * 10, b.MinPoint.Y * 10, b.MaxPoint.Y * 10, b.MinPoint.Z * 10, b.MaxPoint.Z * 10))
End Sub

Function Prox(o As ComponentOccurrence, ent As Object) As Object
  Dim r As Object = Nothing
  o.CreateGeometryProxy(ent, r)
  Return r
End Function
' cotes de la cage -> repere de la piece en cours (origine ox, oy ; axes paralleles a la cage)
Function P2(x As Double, y As Double) As Point2d
  Return tg.CreatePoint2d((x - ox) / 10, (y - oy) / 10)
End Function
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
' reprend l'apparence de la cage (meme nom, memes reglages) dans la piece en cours
Function CopyApp(src As PartDocument, nm As String) As Asset
  For Each a As Asset In doc.AppearanceAssets
    If a.DisplayName = nm Then Return a
  Next
  For Each a As Asset In src.AppearanceAssets
    If a.DisplayName = nm Then Return a.CopyTo(doc)
  Next
  Throw New Exception("apparence introuvable dans la cage : " & nm)
End Function
End Class
