' RB_Mouvement : regle interne de RB-26.iam
' Rend le rouage fonctionnel : tous les mobiles sont lies par equations a UN seul parametre,
' "Minutes" (minutes ecoulees depuis 12:00). Changer Minutes fait tourner toute la chaine.
' Angles en degres, sens horaire vu du cadran, 0 = dent n0 a 12 h (convention de RB_Rouage).
'
'  barillet Z80  <- pignon de centre Z12   : -12/80
'  roue de centre Z80 -> pignon moyen Z10   : 1 tr/h -> 8 tr/h (sens inverse)
'  roue moyenne Z75 -> pignon de seconde Z10 (cage) : 8 tr/h x 7,5 = 1 tr/min
'  chaussee Z10 -> roue de minuterie Z30, pignon Z8 -> roue des heures Z32 : 1/12
'  pignon d'echappement Z8 roulant sur la roue fixe Z96 : 12 tr/min par rapport a la cage
' Les phases de depart (dents en prise) sont calculees par Mesh() a Minutes = 0.
' Les regles RB_Rendus / RB_Eclatee ecrasent ces equations par des valeurs : elles relancent
' cette regle a la fin pour les remettre.
Class ThisRule
Dim acd As AssemblyComponentDefinition

Sub Main()
  acd = ThisDoc.Document.ComponentDefinition
  Dim P As Parameters = acd.Parameters
  Dim u As UserParameter = Nothing
  Try : u = P.UserParameters.Item("Minutes") : Catch : End Try
  If u Is Nothing Then
    u = P.UserParameters.AddByValue("Minutes", 0, UnitsTypeEnum.kUnitlessUnits)
    u.Comment = "Minutes depuis 12:00 : pilote tout le rouage (RB_Mouvement)"
  End If

  ' phases a Minutes = 0
  Dim cC As Double = 0                                                          ' roue de centre
  Dim cB As Double = Mesh(cC, 12, DirDeg(0, 7.84, -7.967, 3.24), 80)            ' barillet
  Dim cM As Double = Mesh(cC, 80, DirDeg(0, 7.84, 2.598, -0.777), 10)           ' roue moyenne
  Dim cG As Double = Mesh(cM, 75, DirDeg(2.598, -0.777, 0, -8.87), 10)          ' cage (pignon de seconde)
  Dim cN As Double = Mesh(cC, 10, 90, 30)                                       ' roue de minuterie
  Dim cH As Double = Mesh(cN, 8, 270, 32)                                       ' roue des heures
  Dim cE As Double = M360(Mesh(0, 96, DirDeg(0, -8.87, -1.423, -12.779) + cG, 8) - cG) ' echappement (relatif cage)

  ' vitesses en degres par minute
  Lin("AngleCentre", cC, 6)
  Lin("AngleChaussee", cC, 6)
  Lin("AngleMinutes", 0, 6)
  Lin("AngleHeures", 0, 0.5)
  Lin("AngleBarillet", cB, -6 * 12 / 80.0)
  Lin("AngleMoyenne", cM, -6 * 80 / 10.0)
  Lin("AngleCage", cG, 6 * 80 / 10.0 * 75 / 10.0)
  Lin("AngleMinuterie", cN, -6 * 10 / 30.0)
  Lin("AngleRoueHeures", cH, 6 * 10 / 30.0 * 8 / 32.0)
  Lin("AngleEchappement", cE, 6 * 80 / 10.0 * 75 / 10.0 * 96 / 8.0)
  ThisDoc.Document.Update()
  Logger.Info("RB_Mouvement : rouage lie au parametre Minutes")
End Sub

' angle = c + k * Minutes, ramene dans [0 ; 360[ par l'expression elle-meme
Sub Lin(nm As String, c As Double, k As Double)
  Dim cs As String = F(c), ks As String = F(k)
  Dim x As String = "(" & cs & " + " & ks & " * Minutes)"
  acd.Parameters.Item(nm).Expression = "(" & x & " - 360 * floor(" & x & " / 360)) * 1 deg"
End Sub
Function F(v As Double) As String
  Return v.ToString("0.0########", System.Globalization.CultureInfo.CurrentCulture)
End Function

Function M360(a As Double) As Double
  Dim r As Double = a Mod 360
  If r < 0 Then r += 360
  Return r
End Function
Function DirDeg(ax As Double, ay As Double, bx As Double, by As Double) As Double
  Return M360(Math.Atan2(bx - ax, by - ay) * 180 / Math.PI)
End Function
' phase d'un mobile B (zB dents) engrene avec A (zA dents, angle phiA), B situe dans la direction beta vue de A
Function Mesh(phiA As Double, zA As Integer, beta As Double, zB As Integer) As Double
  Dim p As Double = 360.0 / zA
  Dim eps As Double = (phiA - beta) Mod p
  If eps < 0 Then eps += p
  Return M360(beta + 180 + 180.0 / zB - eps * zA / zB)
End Function
End Class
