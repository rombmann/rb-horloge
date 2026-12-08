' RB_Eclatee : regle interne de RB-26.iam
' Vue eclatee axiale du calibre (l'API Inventor ne permet pas de creer les "tweaks" d'un .ipn).
' Chaque niveau est decale le long de Z (axe des mobiles) :
'  - pieces contraintes : decalage de leur contrainte Affleurement (offset negatif = vers le haut)
'  - pieces fixes : translation de leur matrice de placement
' Arguments : Mode = "eclater" | "assembler" | "rendu" (eclate, rend l'image, puis reassemble)
'             | "anim" (240 images d'animation dans Dossier\anim\raw ; Debut, Fin = plage d'images)
'             Dossier = dossier de sortie (defaut C:\ProjetSignature\rb-horloge\renders\bonus)
Class ThisRule
Dim asm As AssemblyDocument
Dim acd As AssemblyComponentDefinition
' [occurrence, contrainte Affleurement ("" = piece fixe), decalage en mm]
Dim T As String(,) = {
  {"Boite:1", "", "-16"},
  {"Platine:1", "", "0"},
  {"Barillet:1", "Flush:8", "5"},
  {"ArbreBarillet:1", "", "5"},
  {"Cliquet:1", "", "5"},
  {"RoueMoyenne:1", "Flush:7", "5"},
  {"RoueCentre:1", "Flush:1", "8"},
  {"RoueFixe:1", "", "12"},
  {"CageTourbillon:1", "Flush:9", "16"},
  {"Echappement:1", "Flush:11", "0"},
  {"Ancre:1", "Flush Ancre", "0"},
  {"Balancier:1", "Flush:10", "5"},
  {"Chaussee:1", "Flush:2", "22"},
  {"RoueMinuterie:1", "Flush:6", "22"},
  {"RoueHeures:1", "Flush:4", "25"},
  {"DisqueJour:1", "", "29"},
  {"DisqueQuantieme:1", "", "29"},
  {"DisqueMois:1", "", "29"},
  {"DisqueLune:1", "", "29"},
  {"Cadran:1", "", "35"},
  {"PontTourbillon:1", "", "43"},
  {"AiguilleHeures:1", "Flush:5", "49"},
  {"AiguilleMinutes:1", "Flush:3", "54"}}

Sub Main()
  asm = ThisDoc.Document : acd = asm.ComponentDefinition
  Dim mode As String = If(RuleArguments.Exists("Mode"), CStr(RuleArguments("Mode")), "eclater")
  Dim d As String = If(RuleArguments.Exists("Dossier"), CStr(RuleArguments("Dossier")), "C:\ProjetSignature\rb-horloge\renders\bonus")
  If mode = "eclater" Or mode = "rendu" Then Appliquer(1)
  If mode = "assembler" Then Appliquer(0)
  If mode = "rendu" Then
    Iso(asm.Views.Item(1))
    Dim opt As NameValueMap = ThisApplication.TransientObjects.CreateNameValueMap()
    opt.Add("TransparentBackground", True)
    asm.Views.Item(1).SaveAsBitmapWithOptions(d & "\eclatee_raw.png", 2400, 3000, opt)
    Appliquer(0)
  End If
  If mode = "anim" Then Anim(d & "\anim\raw", Arg("Debut", 0), Arg("Fin", NIM - 1))
  If mode = "anim" Then iLogicVb.RunRule("RB_Mouvement")   ' remet le rouage lie au parametre Minutes
End Sub
Function Arg(n As String, v As Integer) As Integer
  If RuleArguments.Exists(n) Then Return CInt(RuleArguments(n))
  Return v
End Function

' ---------- animation : NIM images, boucle parfaite ----------
' 0-29 assemble, 30-89 eclatement, 90-149 eclate, 150-209 reassemblage, 210-239 assemble
' la camera fait un tour complet autour de l'axe des mobiles, la cage du tourbillon fait 2 tours,
' le balancier oscille 12 fois, le pignon d'echappement roule sur la roue fixe
Const NIM As Integer = 240
Function Facteur(f As Integer) As Double
  Dim u As Double
  If f < 30 Then
    u = 0
  ElseIf f < 90 Then
    u = (f - 30) / 60.0
  ElseIf f < 150 Then
    u = 1
  ElseIf f < 210 Then
    u = 1 - (f - 150) / 60.0
  Else
    u = 0
  End If
  Return u * u * (3 - 2 * u)   ' depart et arrivee en douceur
End Function
Function Rad(deg As Double) As Double
  Dim r As Double = deg Mod 360
  If r < 0 Then r += 360
  Return r * Math.PI / 180
End Function
Sub Anim(dossier As String, f0 As Integer, f1 As Integer)
  Dim tg As TransientGeometry = ThisApplication.TransientGeometry
  Dim v As View = asm.Views.Item(1)
  ' cadrage calcule une fois sur l'etat eclate, puis distance fixe pour toute l'animation
  Appliquer(1) : Iso(v)
  Dim c As Inventor.Camera = v.Camera
  Dim tx As Double = c.Target.X, ty As Double = c.Target.Y, tz As Double = c.Target.Z
  Dim ex As Double = (c.Eye.X - tx) * 1.08, ey As Double = (c.Eye.Y - ty) * 1.08, ez As Double = (c.Eye.Z - tz) * 1.08
  Dim opt As NameValueMap = ThisApplication.TransientObjects.CreateNameValueMap()
  opt.Add("TransparentBackground", True)
  Dim P As Parameters = acd.Parameters
  For f As Integer = f0 To f1
    Appliquer(Facteur(f))
    Dim cage As Double = 720.0 * f / NIM
    P.Item("AngleCage").Value = Rad(cage)
    P.Item("AngleBalancier").Value = Rad(110 * Math.Sin(2 * Math.PI * 12 * f / NIM))
    P.Item("AngleEchappement").Value = Rad(Mesh(0, 96, 200 + cage, 8) - cage)
    asm.Update()
    Dim a As Double = -2 * Math.PI * f / NIM
    ' travelling : camera rapprochee (x0,5) et visee sur la montre assemblee, reculee quand tout est eclate
    Dim k As Double = Facteur(f)
    Dim s As Double = 0.5 + 0.38 * k
    Dim z As Double = 0.15 + (tz - 0.15) * k
    c.Target = tg.CreatePoint(tx, ty, z)
    c.Eye = tg.CreatePoint(tx + s * (ex * Math.Cos(a) - ey * Math.Sin(a)), ty + s * (ex * Math.Sin(a) + ey * Math.Cos(a)), z + s * ez)
    c.UpVector = tg.CreateUnitVector(0, 0, 1)
    c.Apply()
    v.SaveAsBitmapWithOptions(dossier & "\" & f.ToString("000") & ".png", 1620, 2025, opt)
  Next
  Appliquer(0)
  P.Item("AngleCage").Value = 0 : P.Item("AngleBalancier").Value = 0 : P.Item("AngleEchappement").Value = 0
  asm.Update()
End Sub
' phase d'un mobile B (zB dents) engrene avec A (zA dents, angle phiA), B situe dans la direction beta
Function Mesh(phiA As Double, zA As Integer, beta As Double, zB As Integer) As Double
  Dim p As Double = 360.0 / zA
  Dim eps As Double = (phiA - beta) Mod p
  If eps < 0 Then eps += p
  Return beta + 180 + 180.0 / zB - eps * zA / zB
End Function

' k = 1 : eclate ; k = 0 : assemble ; entre les deux : eclatement partiel.
' Les pieces fixes gardent leur Z d'origine dans l'attribut "RB/z0".
Sub Appliquer(k As Double)
  For i As Integer = 0 To T.GetUpperBound(0)
    Dim o As ComponentOccurrence = acd.Occurrences.ItemByName(T(i, 0))
    Dim dz As Double = k * CDbl(T(i, 2)) / 10
    If T(i, 1) = "" Then
      Dim m As Matrix = o.Transformation
      m.Cell(3, 4) = Z0(o) + dz
      o.Transformation = m
    Else
      CType(acd.Constraints.Item(T(i, 1)), FlushConstraint).Offset.Value = -dz
    End If
  Next
  asm.Update()
End Sub
Function Z0(o As ComponentOccurrence) As Double
  Dim s As AttributeSet
  If o.AttributeSets.NameIsUsed("RB") Then
    s = o.AttributeSets.Item("RB")
  Else
    s = o.AttributeSets.Add("RB")
    s.Add("z0", ValueTypeEnum.kDoubleType, o.Transformation.Cell(3, 4))
  End If
  Return CDbl(s.Item("z0").Value)
End Function

' camera perspective de trois-quarts, cadran vers le haut
Sub Iso(v As View)
  Dim tg As TransientGeometry = ThisApplication.TransientGeometry
  v.DisplayMode = DisplayModeEnum.kRealisticRendering
  v.ShowGroundPlane = False : v.ShowGroundReflections = False : v.ShowGroundShadows = False
  v.ShowObjectShadows = True : v.ShowAmbientShadows = True
  Dim c As Inventor.Camera = v.Camera
  c.Perspective = True
  c.Target = tg.CreatePoint(0, 0, 1.8)
  c.Eye = tg.CreatePoint(8, -17, 8)
  c.UpVector = tg.CreateUnitVector(0, 0, 1)
  c.Apply()
  c.Fit() : c.Apply()
End Sub
End Class
