' RB_Rendus : regle interne de RB-26.iam
' Pose le mouvement (cinematique exacte du rouage) et produit les rendus du cahier des charges, section 4.
' Arguments (RuleArguments, tous optionnels) :
'   Mode   = "test" (bg + hm 000,135 + tb 000,030) | "bg" | "hm" | "tb" | "all"
'   Debut, Fin = plage d'index pour hm / tb (defaut : serie complete)
'   Dossier = racine de sortie (defaut C:\ProjetSignature\rb-horloge\renders\raw)
' Les images sont rendues a 2340 x 2340 px, fond transparent ; tools\inventor_post.py les ramene
' a 1170 x 1170 sur fond #0D1015 (double resolution = calage exact au pixel).
Class ThisRule
Dim asm As AssemblyDocument
Dim acd As AssemblyComponentDefinition

Sub Main()
  asm = ThisDoc.Document
  acd = asm.ComponentDefinition
  Dim mode As String = If(RuleArguments.Exists("Mode"), CStr(RuleArguments("Mode")), "test")
  Dim dossier As String = If(RuleArguments.Exists("Dossier"), CStr(RuleArguments("Dossier")), "C:\ProjetSignature\rb-horloge\renders\raw")
  Dim v As View = SetCamera()
  If mode = "test" Then
    Bg(v, dossier)
    For Each i As Integer In New Integer() {0, 135} : Hm(v, dossier, i) : Next
    For Each j As Integer In New Integer() {0, 30} : Tb(v, dossier, j) : Next
  End If
  If mode = "bg" Or mode = "all" Then Bg(v, dossier)
  If mode = "hm" Or mode = "all" Then
    For i As Integer = Arg("Debut", 0) To Arg("Fin", 719) : Hm(v, dossier, i) : Next
  End If
  If mode = "tb" Or mode = "all" Then
    For j As Integer = Arg("Debut", 0) To Arg("Fin", 119) : Tb(v, dossier, j) : Next
  End If
  Pose(0, 0, 0) : Hands(True)
  iLogicVb.RunRule("RB_Mouvement")   ' remet le rouage lie au parametre Minutes
  Logger.Info("Rendus termines (" & mode & ")")
End Sub

Function Arg(n As String, d As Integer) As Integer
  If RuleArguments.Exists(n) Then Return CInt(RuleArguments(n))
  Return d
End Function

' ---------- camera fixe : orthographique, dessus, champ 44,34 mm ----------
Function SetCamera() As View
  Dim v As View = asm.Views.Item(1)
  v.DisplayMode = DisplayModeEnum.kRealisticRendering
  v.ShowGroundPlane = False : v.ShowGroundReflections = False : v.ShowGroundShadows = False
  v.ShowObjectShadows = True : v.ShowAmbientShadows = True
  Dim tg As TransientGeometry = ThisApplication.TransientGeometry
  Dim cam As Inventor.Camera = v.Camera
  cam.Perspective = False
  cam.Target = tg.CreatePoint(0, 0, 0)
  cam.Eye = tg.CreatePoint(0, 0, 20)
  cam.UpVector = tg.CreateUnitVector(0, 1, 0)
  cam.SetExtents(4.434, 4.434)
  cam.Apply()
  Return v
End Function
Sub Shot(v As View, f As String)
  asm.Update()
  v.Update()
  Dim opt As NameValueMap = ThisApplication.TransientObjects.CreateNameValueMap()
  opt.Add("TransparentBackground", True)
  v.SaveAsBitmapWithOptions(f, 2340, 2340, opt)
End Sub
Sub Hands(vis As Boolean)
  acd.Occurrences.ItemByName("AiguilleMinutes:1").Visible = vis
  acd.Occurrences.ItemByName("AiguilleHeures:1").Visible = vis
End Sub
Sub Bg(v As View, d As String)
  Pose(0, 0, 110) : Hands(False) : Shot(v, d & "\bg.png") : Hands(True)
End Sub
' hm : index i -> minutes 6 x (i mod 60) deg, heures 0,5 x i deg
Sub Hm(v As View, d As String, i As Integer)
  Pose(i, 0, 110) : Shot(v, d & "\hm\" & i.ToString("000") & ".png")
End Sub
' tb : index j -> cage 3 x j deg ; balancier +110 si j pair, -110 si impair ; echappement entraine
Sub Tb(v As View, d As String, j As Integer)
  Pose(0, 3 * j, If(j Mod 2 = 0, 110, -110)) : Shot(v, d & "\tb\" & j.ToString("000") & ".png")
End Sub

' ---------- cinematique (angles en degres, sens horaire depuis 12 h) ----------
Function M360(a As Double) As Double
  Dim r As Double = a Mod 360
  If r < 0 Then r += 360
  Return r
End Function
Function PMod(a As Double, p As Double) As Double
  Dim r As Double = a Mod p
  If r < 0 Then r += p
  Return r
End Function
' Phase d'un mobile B engrene avec A : A (zA dents, angle phiA) au centre CA, B (zB) dans la direction beta
Function Mesh(phiA As Double, zA As Integer, beta As Double, zB As Integer) As Double
  Dim eps As Double = PMod(phiA - beta, 360.0 / zA)
  Return M360(beta + 180 + 180.0 / zB - eps * zA / zB)
End Function
Function DirDeg(ax As Double, ay As Double, bx As Double, by As Double) As Double
  Return M360(Math.Atan2(bx - ax, by - ay) * 180 / Math.PI)
End Function
Sub SetA(n As String, deg As Double)
  acd.Parameters.Item(n).Value = M360(deg) * Math.PI / 180
End Sub
' tMin : minutes depuis 12:00 ; cage, bal : degres
Sub Pose(tMin As Double, cage As Double, bal As Double)
  Dim m As Double = 6 * tMin
  SetA("AngleMinutes", m) : SetA("AngleCentre", m) : SetA("AngleChaussee", m)
  SetA("AngleHeures", 0.5 * tMin)
  ' finissage : barillet 80 <- pignon de centre 12 ; roue de centre 80 -> pignon moyen 10
  SetA("AngleBarillet", Mesh(m, 12, DirDeg(0, 7.84, -7.967, 3.24), 80))
  SetA("AngleMoyenne", Mesh(m, 80, DirDeg(0, 7.84, 2.598, -0.777), 10))
  ' minuterie : chaussee 10 -> roue de minuterie 30 ; pignon 8 -> roue des heures 32
  Dim phMin As Double = Mesh(m, 10, 90, 30)
  SetA("AngleMinuterie", phMin)
  SetA("AngleRoueHeures", Mesh(phMin, 8, 270, 32))
  ' tourbillon : cage, balancier (relatif cage), pignon d'echappement roulant sur la roue fixe 96
  SetA("AngleCage", cage)
  SetA("AngleBalancier", bal)
  Dim beta As Double = 200 + cage
  Dim phE As Double = Mesh(0, 96, beta, 8)
  SetA("AngleEchappement", phE - cage)
End Sub
End Class
