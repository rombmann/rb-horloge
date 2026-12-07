' RB-26 : generation du rouage et de la minuterie (engrenages droits en developpante 20 deg)
' Chaque piece est modelisee "en place" en Z (cotes absolues du mouvement), origine sur son axe.
' Unites internes Inventor = cm ; toutes les cotes ci-dessous sont en mm (divisees par 10).
Class ThisRule
Const DIR As String = "C:\ProjetSignature\rb-horloge\inventor\cao\"
Dim tg As TransientGeometry
Dim doc As PartDocument
Dim cd As PartComponentDefinition

Sub Main()
  tg = ThisApplication.TransientGeometry
  ' --- finissage (module 0,20) ---
  NewPart() : Gear(80, 0.2, 1.9, 2.1, 0.3, 5, "Roue de barillet", "or")
  Tube(0.3, 5.5, 2.1, 3.1, "Tambour", "acier") : Cyl(0.3, 0.6, 3.15, "Arbre de barillet", "acier")
  Save("Barillet")
  NewPart() : Gear(80, 0.2, 1.55, 1.7, 0.25, 5, "Roue de centre", "or")
  Gear(12, 0.2, 1.85, 2.15, 0.0, 0, "Pignon de centre", "acier")
  Cyl(0.25, 0.8, 2.45, "Arbre de centre", "acier") : Cyl(0.2, 2.45, 4.25, "Tige des minutes", "acier")
  Save("RoueCentre")
  NewPart() : Gear(75, 0.2, 1.2, 1.35, 0.25, 5, "Roue moyenne", "or")
  Gear(10, 0.2, 1.45, 1.8, 0.0, 0, "Pignon moyen", "acier")
  Cyl(0.25, 0.8, 1.45, "Arbre moyen", "acier") : Cyl(0.25, 1.8, 2.3, "Pivot moyen", "acier")
  Save("RoueMoyenne")
  ' --- minuterie (module 0,10) ---
  NewPart() : Gear(10, 0.1, 2.4, 2.55, 0.2, 0, "Chaussee", "acier")
  Tube(0.2, 0.32, 2.55, 4.2, "Canon de chaussee", "acier")
  Save("Chaussee")
  NewPart() : Gear(30, 0.1, 2.4, 2.55, 0.15, 0, "Roue de minuterie", "or")
  Gear(8, 0.1, 2.6, 2.8, 0.0, 0, "Pignon de minuterie", "acier")
  Cyl(0.15, 2.2, 3.0, "Axe de minuterie", "acier")
  Save("RoueMinuterie")
  NewPart() : Gear(32, 0.1, 2.6, 2.8, 0.36, 0, "Roue des heures", "or")
  Tube(0.36, 0.48, 2.8, 3.95, "Canon des heures", "acier")
  Save("RoueHeures")
  ' --- tourbillon : roue fixe (module 0,08) et mobile d'echappement ---
  NewPart() : Gear(96, 0.08, 1.9, 2.05, 0.6, 6, "Roue fixe", "acier")
  Save("RoueFixe")
  NewPart() : Gear(8, 0.08, 1.9, 2.05, 0.0, 0, "Pignon d'echappement", "acier")
  Escape(15, 0.48, 0.7, 2.4, 2.5) : Cyl(0.06, 1.75, 2.75, "Axe d'echappement", "acier")
  Save("Echappement")
  Logger.Info("Rouage genere")
End Sub

' ---------- utilitaires ----------
Sub NewPart()
  Dim tpl As String = ThisApplication.FileManager.GetTemplateFile(DocumentTypeEnum.kPartDocumentObject, SystemOfMeasureEnum.kMetricSystemOfMeasure)
  doc = ThisApplication.Documents.Add(DocumentTypeEnum.kPartDocumentObject, tpl, False)
  doc.UnitsOfMeasure.LengthUnits = UnitsTypeEnum.kMillimeterLengthUnits
  cd = doc.ComponentDefinition
End Sub
Sub Save(nm As String)
  doc.SaveAs(DIR & nm & ".ipt", False)
  Dim rb As Box = cd.RangeBox
  Logger.Info(String.Format("{0}: Rmax {1:F2} mm, Z {2:F2}..{3:F2}", nm, rb.MaxPoint.X * 10, rb.MinPoint.Z * 10, rb.MaxPoint.Z * 10))
  doc.Close(True)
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
Function App(kind As String) As Asset
  Dim nm As String, r As Integer, g As Integer, b As Integer, refl As Double, gl As Double
  Select Case kind
    Case "or" : nm = "RB Or" : r = 214 : g = 178 : b = 104 : refl = 0.55 : gl = 0.8
    Case "bleu" : nm = "RB Acier bleui" : r = 42 : g = 72 : b = 168 : refl = 0.45 : gl = 0.85
    Case "rubis" : nm = "RB Rubis" : r = 176 : g = 22 : b = 48 : refl = 0.3 : gl = 0.95
    Case Else : nm = "RB Acier" : r = 214 : g = 219 : b = 225 : refl = 0.6 : gl = 0.85
  End Select
  Dim a As Asset = Nothing
  Try : a = doc.AppearanceAssets.Item(nm) : Catch : End Try
  If a Is Nothing Then
    a = doc.Assets.Add(AssetTypeEnum.kAssetTypeAppearance, "Generic", nm, nm)
    CType(a.Item("generic_diffuse"), ColorAssetValue).Value = ThisApplication.TransientObjects.CreateColor(r, g, b)
    CType(a.Item("generic_reflectivity_at_0deg"), FloatAssetValue).Value = refl
    CType(a.Item("generic_reflectivity_at_90deg"), FloatAssetValue).Value = Math.Min(1, refl + 0.3)
    CType(a.Item("generic_glossiness"), FloatAssetValue).Value = gl
    CType(a.Item("generic_is_metal"), BooleanAssetValue).Value = (kind <> "rubis")
  End If
  Return a
End Function
Sub Cyl(r As Double, z0 As Double, z1 As Double, nm As String, kind As String)
  Dim sk = SkZ(z0) : sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0, 0), r / 10)
  Ext(sk, z1 - z0, PartFeatureOperationEnum.kJoinOperation, nm).Appearance = App(kind)
End Sub
Sub Tube(ri As Double, ro As Double, z0 As Double, z1 As Double, nm As String, kind As String)
  Dim sk = SkZ(z0)
  sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0, 0), ro / 10)
  sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0, 0), ri / 10)
  Ext(sk, z1 - z0, PartFeatureOperationEnum.kJoinOperation, nm).Appearance = App(kind)
End Sub
Function Inv(a As Double) As Double
  Return Math.Tan(a) - a
End Function
Function PolarPt(r As Double, a As Double) As Point2d
  Return tg.CreatePoint2d(r * Math.Cos(a) / 10, r * Math.Sin(a) / 10)
End Function
Sub ClosedPoly(sk As PlanarSketch, pts As List(Of Point2d))
  Dim first As SketchPoint = Nothing, prev As SketchPoint = Nothing
  For i As Integer = 0 To pts.Count - 1
    Dim ln As SketchLine
    If i = 0 Then
      ln = sk.SketchLines.AddByTwoPoints(pts(0), pts(1)) : first = ln.StartSketchPoint
    ElseIf i < pts.Count - 1 Then
      ln = sk.SketchLines.AddByTwoPoints(prev, pts(i + 1))
    Else
      ln = sk.SketchLines.AddByTwoPoints(prev, first)
    End If
    prev = ln.EndSketchPoint
  Next
End Sub
' Engrenage droit en developpante : z dents, module m, de z0 a z1 (mm), alesage rb (0 = plein),
' nb de bras (0 = toile pleine). La dent n0 est centree sur +Y (12 h) pour le calage angulaire.
Sub Gear(z As Integer, m As Double, z0 As Double, z1 As Double, bore As Double, arms As Integer, nm As String, kind As String)
  Dim alpha As Double = 20 * Math.PI / 180
  Dim rp As Double = m * z / 2, ra As Double = rp + m, rf As Double = rp - 1.25 * m
  Dim rbse As Double = rp * Math.Cos(alpha)
  Dim psiP As Double = Math.PI / (2 * z)
  Dim pts As New List(Of Point2d)
  Dim rStart As Double = Math.Max(rbse, rf)
  Dim nF As Integer = 5
  For k As Integer = 0 To z - 1
    Dim phi As Double = Math.PI / 2 + 2 * Math.PI * k / z
    Dim flank As New List(Of Double()) ' {r, psi}
    For i As Integer = 0 To nF
      Dim r As Double = rStart + (ra - rStart) * i / nF
      Dim a As Double = Math.Acos(Math.Min(1, rbse / r))
      Dim psi As Double = Math.Max(0.15 * psiP, psiP + Inv(alpha) - Inv(a))
      flank.Add(New Double() {r, psi})
    Next
    ' fond de dent cote droit puis flanc droit (angle decroissant = sens horaire)
    If rf < rStart Then pts.Add(PolarPt(rf, phi - flank(0)(1)))
    For i As Integer = 0 To nF : pts.Add(PolarPt(flank(i)(0), phi - flank(i)(1))) : Next
    For i As Integer = nF To 0 Step -1 : pts.Add(PolarPt(flank(i)(0), phi + flank(i)(1))) : Next
    If rf < rStart Then pts.Add(PolarPt(rf, phi + flank(0)(1)))
  Next
  ' les points sont parcourus dans le sens trigo : flanc "phi-psi" de la dent k puis... on reordonne
  Dim ordered As New List(Of Point2d)
  ' chaque dent ajoute ses points de (phi-psi) a (phi+psi) -> sens trigo, les dents se suivent en trigo : OK
  ordered.AddRange(pts)
  Dim sk = SkZ(z0)
  ClosedPoly(sk, ordered)
  If bore > 0 Then sk.SketchCircles.AddByCenterRadius(tg.CreatePoint2d(0, 0), bore / 10)
  Dim f = Ext(sk, z1 - z0, PartFeatureOperationEnum.kJoinOperation, nm)
  f.Appearance = App(kind)
  If arms > 0 Then
    ' croisillons : fenetres en secteurs d'anneau entre le moyeu et la serge
    Dim rin As Double = Math.Max(bore + 0.5, rp * 0.18), rout As Double = rf - Math.Max(0.35, rp * 0.08)
    Dim armW As Double = Math.Max(0.25, rp * 0.07)
    Dim ske = SkZ(z0 - 0.05)
    For k As Integer = 0 To arms - 1
      Dim a0 As Double = 2 * Math.PI * k / arms, a1 As Double = 2 * Math.PI * (k + 1) / arms
      Dim di As Double = armW / 2 / rin, d_o As Double = armW / 2 / rout
      Dim c = tg.CreatePoint2d(0, 0)
      Dim arcO = ske.SketchArcs.AddByCenterStartEndPoint(c, PolarPt(rout, a0 + d_o), PolarPt(rout, a1 - d_o), True)
      Dim arcI = ske.SketchArcs.AddByCenterStartEndPoint(c, PolarPt(rin, a0 + di), PolarPt(rin, a1 - di), True)
      ske.SketchLines.AddByTwoPoints(arcO.StartSketchPoint, arcI.StartSketchPoint)
      ske.SketchLines.AddByTwoPoints(arcO.EndSketchPoint, arcI.EndSketchPoint)
    Next
    Ext(ske, z1 - z0 + 0.1, PartFeatureOperationEnum.kCutOperation, nm & " croisillons")
  End If
End Sub
' Roue d'echappement a ancre suisse (dents en crochet simplifiees), dent n0 sur +Y
Sub Escape(n As Integer, rr As Double, rt As Double, z0 As Double, z1 As Double)
  Dim pts As New List(Of Point2d)
  Dim st As Double = 2 * Math.PI / n
  For k As Integer = 0 To n - 1
    Dim a As Double = Math.PI / 2 + k * st
    pts.Add(PolarPt(rr, a))
    pts.Add(PolarPt(rt, a + 0.58 * st))
    pts.Add(PolarPt(rt - 0.04, a + 0.75 * st))
  Next
  Dim sk = SkZ(z0)
  ClosedPoly(sk, pts)
  Ext(sk, z1 - z0, PartFeatureOperationEnum.kJoinOperation, "Roue d'echappement").Appearance = App("acier")
End Sub
End Class
