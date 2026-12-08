' RB_Barillet : interieur du barillet de RB-26 (a executer dans RB-26.iam, relancable)
' Cotes en mm (origine = axe du barillet, Z absolu du mouvement), unites internes Inventor = cm.
'  Barillet.ipt (tourne avec la roue de 80 dents, AngleBarillet) :
'    fond Z 1,90-2,10 ; tambour paroi R 5,00-5,50, Z 2,10-3,10 ;
'    ressort de barillet : 13 spires, lame 0,07 mm, Z 2,20-2,90, de R 0,95 (bonde) a R 5,00 (paroi) ;
'    couvercle R 0,30-5,00, Z 2,95-3,10 (corps separe "Couvercle", masque par defaut)
'  ArbreBarillet.ipt (fixe pendant la marche) : arbre R 0,30 Z 1,90-3,37 ; bonde R 0,95 Z 2,15-2,95 ;
'    rochet 24 dents en dents de scie R 2,50-2,80, Z 3,13-3,37 (sous le cadran, Z 3,40)
'  Cliquet.ipt (fixe) : pilier R 0,30 pose sur la platine a 8,76 mm de l'axe (hors de la roue R 8,20),
'    bras Z 3,13-3,37 dont le bec tombe dans un creux du rochet
' Sens (vus cote cadran) : le barillet tourne en sens anti-horaire (il engrene sur le pignon de centre,
' qui tourne en sens horaire avec l'aiguille des minutes). Le ressort s'ouvre donc en sens horaire de la
' bonde vers la paroi : en se detendant il pousse le tambour en sens anti-horaire. Le remontage tourne
' l'arbre en sens anti-horaire ; le cliquet bloque le sens horaire (couple du ressort sur l'arbre).
Class ThisRule
Const DIR As String = "C:\ProjetSignature\rb-horloge\inventor\cao\"
Const BX As Double = -7.967, BY As Double = 3.24
Dim tg As TransientGeometry
Dim doc As PartDocument
Dim cd As PartComponentDefinition
Dim acd As AssemblyComponentDefinition

Sub Main()
  tg = ThisApplication.TransientGeometry
  acd = ThisDoc.Document.ComponentDefinition

  ' ---------- 1. tambour + ressort + couvercle dans Barillet.ipt ----------
  doc = acd.Occurrences.ItemByName("Barillet:1").Definition.Document
  cd = doc.ComponentDefinition
  For Each nm As String In New String() {"Couvercle de barillet", "Ressort de barillet", "Tambour", "Fond de barillet", "Arbre de barillet"}
    Try : cd.Features.Item(nm).Delete() : Catch : End Try
  Next
  Tube(0.3, 5.5, 1.9, 2.1, "Fond de barillet", "or", PartFeatureOperationEnum.kJoinOperation)
  Tube(5.0, 5.5, 2.1, 3.1, "Tambour", "or", PartFeatureOperationEnum.kJoinOperation)
  Spiral(0.95, 5.0, 13, 0.07, 2.2, 2.9)
  Dim cov As ExtrudeFeature = Tube(0.3, 5.0, 2.95, 3.1, "Couvercle de barillet", "or", PartFeatureOperationEnum.kNewBodyOperation)
  cd.SurfaceBodies.Item(1).Name = "Tambour et roue"
  cov.SurfaceBodies.Item(1).Name = "Couvercle"
  cov.SurfaceBodies.Item(1).Visible = False
  doc.Update() : doc.Save2(False)
  Info("Barillet")

  ' ---------- 2. arbre, bonde et rochet ----------
  Dim isNew As Boolean = StartPart("ArbreBarillet")
  Cyl(0, 0, 0.3, 1.9, 3.37, "Arbre de barillet", "acier")
  Cyl(0, 0, 0.95, 2.15, 2.95, "Bonde", "acier")
  Dim st As Double = 2 * Math.PI / 24
  Dim pts As New List(Of Point2d)
  For k As Integer = 0 To 23
    Dim a As Double = Math.PI - st + k * st          ' face radiale d'une dent a 180 deg (en face du cliquet)
    pts.Add(PolarPt(2.5, -a)) : pts.Add(PolarPt(2.8, -(a + 0.97 * st)))   ' rampes en sens horaire : remontage anti-horaire
  Next
  Dim sk As PlanarSketch = SkZ(3.13) : ClosedPoly(sk, pts)
  Ext(sk, 0.24, PartFeatureOperationEnum.kJoinOperation, "Rochet").Appearance = App("acier")
  EndPart("ArbreBarillet", isNew)

  ' ---------- 3. cliquet ----------
  isNew = StartPart("Cliquet")
  Cyl(-8.75, 0.35, 0.3, 1.9, 3.37, "Pilier de cliquet", "acier")
  Dim arm As New List(Of Point2d) From {P2(-8.75, 0.15), P2(-3.2, 0.15), P2(-2.62, 0.03), P2(-2.75, 0.25), P2(-3.2, 0.55), P2(-8.75, 0.55)}
  sk = SkZ(3.13) : ClosedPoly(sk, arm)
  Ext(sk, 0.24, PartFeatureOperationEnum.kJoinOperation, "Bras de cliquet").Appearance = App("acier")
  EndPart("Cliquet", isNew)
  ThisDoc.Document.Update()
End Sub

' ---------- pieces neuves : creees une fois, puis reconstruites en place ----------
Function StartPart(nm As String) As Boolean
  Dim o As ComponentOccurrence = Nothing
  Try : o = acd.Occurrences.ItemByName(nm & ":1") : Catch : End Try
  If o Is Nothing Then
    Dim tpl As String = ThisApplication.FileManager.GetTemplateFile(DocumentTypeEnum.kPartDocumentObject, SystemOfMeasureEnum.kMetricSystemOfMeasure)
    doc = ThisApplication.Documents.Add(DocumentTypeEnum.kPartDocumentObject, tpl, False)
    doc.UnitsOfMeasure.LengthUnits = UnitsTypeEnum.kMillimeterLengthUnits
    cd = doc.ComponentDefinition
    Return True
  End If
  doc = o.Definition.Document : cd = doc.ComponentDefinition
  For i As Integer = cd.Features.Count To 1 Step -1 : cd.Features.Item(i).Delete() : Next
  Return False
End Function
Sub EndPart(nm As String, isNew As Boolean)
  If isNew Then
    doc.SaveAs(DIR & nm & ".ipt", False) : doc.Close(True)
    Dim m As Matrix = tg.CreateMatrix()
    m.SetTranslation(tg.CreateVector(BX / 10, BY / 10, 0))
    Dim o As ComponentOccurrence = acd.Occurrences.Add(DIR & nm & ".ipt", m)
    o.Grounded = True
  Else
    doc.Update() : doc.Save2(False)
  End If
  Info(nm)
End Sub
Sub Info(nm As String)
  Dim d As PartDocument = If(nm = "Barillet", doc, CType(acd.Occurrences.ItemByName(nm & ":1").Definition.Document, PartDocument))
  For Each b As SurfaceBody In d.ComponentDefinition.SurfaceBodies
    Logger.Info(String.Format("{0} / {1}: Rmax {2:F2} mm, Z {3:F2}..{4:F2}, volume {5:F3} mm3", nm, b.Name, Math.Max(b.RangeBox.MaxPoint.X, b.RangeBox.MaxPoint.Y) * 10, b.RangeBox.MinPoint.Z * 10, b.RangeBox.MaxPoint.Z * 10, b.Volume(0.0001) * 1000))
  Next
End Sub

' ---------- ressort spirale d'Archimede : bord interieur r(t) = r0 + p t / 2pi, epaisseur e ----------
Sub Spiral(r0 As Double, r1 As Double, n As Integer, e As Double, z0 As Double, z1 As Double)
  Dim p As Double = (r1 - e - r0) / n
  Dim nPts As Integer = n * 40
  Dim sk As PlanarSketch = SkZ(z0)
  Dim ins As ObjectCollection = ThisApplication.TransientObjects.CreateObjectCollection()
  For i As Integer = 0 To nPts
    Dim t As Double = 2 * Math.PI * n * i / nPts
    ins.Add(PolarPt(r0 + p * t / (2 * Math.PI), Math.PI / 2 - t))
  Next
  Dim sA As SketchSpline = sk.SketchSplines.Add(ins)
  Dim tEnd As Double = 2 * Math.PI * n
  Dim l1 As SketchLine = sk.SketchLines.AddByTwoPoints(sA.EndSketchPoint, PolarPt(r0 + p * n + e, Math.PI / 2 - tEnd))
  Dim outs As ObjectCollection = ThisApplication.TransientObjects.CreateObjectCollection()
  outs.Add(l1.EndSketchPoint)
  For i As Integer = nPts - 1 To 1 Step -1
    Dim t As Double = 2 * Math.PI * n * i / nPts
    outs.Add(PolarPt(r0 + e + p * t / (2 * Math.PI), Math.PI / 2 - t))
  Next
  outs.Add(PolarPt(r0 + e, Math.PI / 2))
  Dim sB As SketchSpline = sk.SketchSplines.Add(outs)
  sk.SketchLines.AddByTwoPoints(sB.EndSketchPoint, sA.StartSketchPoint)
  Dim f As ExtrudeFeature = Ext(sk, z1 - z0, PartFeatureOperationEnum.kNewBodyOperation, "Ressort de barillet")
  f.Appearance = App("bleu")
  f.SurfaceBodies.Item(1).Name = "Ressort"
End Sub

' ---------- utilitaires (memes conventions que RB_Rouage) ----------
Function P2(x As Double, y As Double) As Point2d
  Return tg.CreatePoint2d(x / 10, y / 10)
End Function
Function PolarPt(r As Double, a As Double) As Point2d
  Return tg.CreatePoint2d(r * Math.Cos(a) / 10, r * Math.Sin(a) / 10)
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
Sub Cyl(cx As Double, cy As Double, r As Double, z0 As Double, z1 As Double, nm As String, kind As String)
  Dim sk = SkZ(z0) : sk.SketchCircles.AddByCenterRadius(P2(cx, cy), r / 10)
  Ext(sk, z1 - z0, PartFeatureOperationEnum.kJoinOperation, nm).Appearance = App(kind)
End Sub
Function Tube(ri As Double, ro As Double, z0 As Double, z1 As Double, nm As String, kind As String, op As PartFeatureOperationEnum) As ExtrudeFeature
  Dim sk = SkZ(z0)
  sk.SketchCircles.AddByCenterRadius(P2(0, 0), ro / 10)
  sk.SketchCircles.AddByCenterRadius(P2(0, 0), ri / 10)
  Dim f As ExtrudeFeature = Ext(sk, z1 - z0, op, nm)
  f.Appearance = App(kind)
  Return f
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
Function App(kind As String) As Asset
  Dim nm As String, r As Integer, g As Integer, b As Integer, refl As Double, gl As Double
  Select Case kind
    Case "or" : nm = "RB Or" : r = 214 : g = 178 : b = 104 : refl = 0.55 : gl = 0.8
    Case "bleu" : nm = "RB Acier bleui" : r = 42 : g = 72 : b = 168 : refl = 0.45 : gl = 0.85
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
    CType(a.Item("generic_is_metal"), BooleanAssetValue).Value = True
  End If
  Return a
End Function
End Class
