' RB_Animer : regle interne de RB-26.iam
' Fait defiler le parametre Minutes (voir RB_Mouvement) et rafraichit la vue : animation en direct du rouage.
' Lancement depuis Inventor : navigateur iLogic > clic droit sur RB_Animer > Executer la regle
'   -> une liste propose le mode.
' Arguments (optionnels, pour un lancement par programme) :
'   Mode   = "tourbillon" : 1 minute en 360 images (la cage fait 1 tour, l'echappement 12 tours)
'            "minutes"    : 1 heure en 240 images (l'aiguille des minutes fait 1 tour)
'            "heures"     : 12 heures en 240 images (l'aiguille des heures fait 1 tour)
'            "echappement": 6 alternances en 240 images, ralenti au passage du point mort :
'                           la cheville du balancier entre dans la fourchette et fait basculer l'ancre,
'                           la palette libere une dent, la dent pousse l'ancre (impulsion), puis une
'                           autre dent tombe sur l'autre palette. La roue avance de 12 deg par
'                           alternance et tout le rouage (cage, roues, aiguilles) avance par petits pas
'   Images = nombre d'images (remplace la valeur par defaut du mode)
'   Cacher = True (defaut) : masque boite, cadran, disques et pont pendant l'animation
' A la fin, Minutes, AngleBalancier, AngleAncre et la visibilite reviennent a leur etat de depart.
Class ThisRule
Dim asm As AssemblyDocument
Dim acd As AssemblyComponentDefinition
Dim CACHE As String() = {"Boite:1", "Cadran:1", "DisqueJour:1", "DisqueQuantieme:1", "DisqueMois:1", "DisqueLune:1", "PontTourbillon:1"}

Sub Main()
  asm = ThisDoc.Document : acd = asm.ComponentDefinition
  ' rouage bien lie ? (absent, ou une regle de rendu a remplace les equations par des valeurs)
  If Not acd.Parameters.Item("AngleCage").Expression.Contains("Minutes") Then iLogicVb.RunRule("RB_Mouvement")
  Dim P As Parameter = acd.Parameters.Item("Minutes")

  Dim mode As String
  If RuleArguments.Exists("Mode") Then
    mode = CStr(RuleArguments("Mode"))
  Else
    mode = InputListBox("Que veux-tu animer ?", New String() {"tourbillon", "minutes", "heures", "echappement"}, "tourbillon", "RB-26 : animation du rouage", "Mode")
    If mode = "" Then Return
  End If
  Dim duree As Double, n As Integer
  Select Case mode
    Case "minutes" : duree = 60 : n = 240
    Case "heures" : duree = 720 : n = 240
    Case "echappement" : duree = 6 : n = 240     ' duree en alternances
    Case Else : mode = "tourbillon" : duree = 1 : n = 360
  End Select
  If RuleArguments.Exists("Images") Then n = CInt(RuleArguments("Images"))
  Dim cacher As Boolean = Not RuleArguments.Exists("Cacher") OrElse CBool(RuleArguments("Cacher"))

  Dim t0 As Double = P.Value
  Dim pBal As Parameter = acd.Parameters.Item("AngleBalancier"), pAnc As Parameter = acd.Parameters.Item("AngleAncre")
  Dim bal0 As Double = pBal.Value, anc0 As Double = pAnc.Value
  ' echappement : on part d'un multiple du pas d'une dent (24 deg de roue = 24/4320 min) pour garder le calage
  Dim m0 As Double = Math.Floor(t0 * 4320 / 24) * 24 / 4320
  Dim vis As New Dictionary(Of String, Boolean)
  For Each nm As String In CACHE
    Dim o As ComponentOccurrence = acd.Occurrences.ItemByName(nm)
    vis(nm) = o.Visible
    If cacher Then o.Visible = False
  Next
  Dim v As View = ThisApplication.ActiveView
  Dim debut As DateTime = DateTime.Now
  Try
    For i As Integer = 0 To n
      If mode = "echappement" Then
        Echappement(duree * i / n - 0.5, m0, P, pBal, pAnc)   ' depart en bout d'arc libre
      Else
        P.Value = t0 + duree * i / n
      End If
      asm.Update()
      v.Update()
      ThisApplication.UserInterfaceManager.DoEvents()
    Next
  Finally
    P.Value = t0 : pBal.Value = bal0 : pAnc.Value = anc0 : asm.Update()
    For Each nm As String In CACHE : acd.Occurrences.ItemByName(nm).Visible = vis(nm) : Next
    v.Update()
  End Try
  Dim s As Double = (DateTime.Now - debut).TotalSeconds
  Logger.Info(String.Format("RB_Animer : mode {0}, {1} images en {2:F1} s ({3:F0} images/s)", mode, n, s, n / Math.Max(s, 0.001)))
End Sub

' Cycle de l'echappement a ancre suisse (geometrie de RB_Ancre), u = nombre d'alternances ecoulees.
' Tout part de l'angle du balancier phi (0 = cheville sur la ligne des centres balancier -> ancre) :
'  balancier : ralenti au passage pour bien voir le travail de la cheville. Autour du point mort
'              (|s| < W, s = u - alternance en cours) phi varie lineairement de -LEVEE/2 a +LEVEE/2 ;
'              dehors il monte en sinus jusqu'a l'amplitude AMP (arc libre, vitesse nulle aux extremes).
'  ancre     : tant que la cheville est dans la fourchette (|phi| < LEVEE/2), angle impose par la
'              cheville : theta = -atan(r sin phi / (L - r cos phi)) ; sinon en butee a +-5 deg.
'  roue      : lue dans les tables T1 / T2 = resultat de la simulation 2D (rotation maximale de la roue
'              avant contact avec une palette, pour chaque angle d'ancre). Repos, degagement (petit
'              recul du au tirage), impulsion (~9,9 deg), chute (~2,2 deg) : 12 deg par alternance.
'              Minutes en decoule (1 deg de roue = 1/4320 min) : la cage et tout le rouage avancent
'              par petits pas.
'  CALAGE : decalage angulaire entre la roue telle que dessinee et la position de reference de la
'  simulation (12 deg de phase de dent + 20 deg d'orientation de la ligne des centres - 10 deg
'  d'orientation de la roue a Minutes = 0).
' Sens : AngleAncre et AngleBalancier positifs = sens horaire dans la cage, d'ou les signes moins.
Const W As Double = 0.2, AMP As Double = 200, LEVEE As Double = 50.4864, CALAGE As Double = 22.005
Const R_CH As Double = 0.58, L_FO As Double = 3.35181, BUTEE As Double = 5
Shared ReadOnly T1 As Double() = {5.0, 0.220, 4.9, 0.200, 4.8, 0.200, 4.7, 0.180, 4.6, 0.180, 4.5, 0.160, 4.4, 0.160, 4.3, 0.140, 4.2, 0.140, 4.1, 0.120, 4.0, 0.100, 3.9, 0.100, 3.8, 0.080, 3.7, 0.080, 3.6, 0.060, 3.5, 0.060, 3.4, 0.040, 3.3, 0.020, 3.2, 0.020, 3.1, 0.000, 3.0, 0.000, 2.9, 0.160, 2.8, 0.320, 2.7, 0.480, 2.6, 0.640, 2.5, 0.800, 2.4, 0.960, 2.3, 1.120, 2.2, 1.280, 2.1, 1.440, 2.0, 1.580, 1.9, 1.740, 1.8, 1.900, 1.7, 2.060, 1.6, 2.200, 1.5, 2.360, 1.4, 2.520, 1.3, 2.660, 1.2, 2.820, 1.1, 2.980, 1.0, 3.120, 0.9, 3.280, 0.8, 3.420, 0.7, 3.580, 0.6, 3.720, 0.5, 3.880, 0.4, 4.020, 0.3, 4.180, 0.2, 4.320, 0.1, 4.460, 0.0, 4.620, -0.1, 4.760, -0.2, 4.900, -0.3, 5.060, -0.4, 5.200, -0.5, 5.340, -0.6, 5.480, -0.7, 5.620, -0.8, 5.760, -0.9, 5.920, -1.0, 6.060, -1.1, 6.200, -1.2, 6.340, -1.3, 6.480, -1.4, 6.620, -1.5, 6.740, -1.6, 6.880, -1.7, 7.020, -1.8, 7.160, -1.9, 7.300, -2.0, 7.440, -2.1, 7.560, -2.2, 7.700, -2.3, 7.840, -2.4, 7.960, -2.5, 8.100, -2.6, 8.240, -2.7, 8.360, -2.8, 8.500, -2.9, 8.620, -3.0, 8.760, -3.1, 8.880, -3.2, 9.000, -3.3, 9.140, -3.4, 9.260, -3.5, 9.380, -3.6, 9.520, -3.7, 9.640, -3.8, 9.760, -3.9, 9.880, -4.0, 12.120, -4.1, 12.120, -4.2, 12.140, -4.3, 12.160, -4.4, 12.160, -4.5, 12.180, -4.6, 12.180, -4.7, 12.200, -4.8, 12.220, -4.9, 12.220, -5.0, 12.240}
Shared ReadOnly T2 As Double() = {-5.0, 12.240, -4.9, 12.220, -4.8, 12.220, -4.7, 12.200, -4.6, 12.180, -4.5, 12.180, -4.4, 12.160, -4.3, 12.160, -4.2, 12.140, -4.1, 12.120, -4.0, 12.120, -3.9, 12.100, -3.8, 12.100, -3.7, 12.080, -3.6, 12.060, -3.5, 12.060, -3.4, 12.040, -3.3, 12.020, -3.2, 12.020, -3.1, 12.000, -3.0, 12.000, -2.9, 12.100, -2.8, 12.180, -2.7, 12.280, -2.6, 12.360, -2.5, 12.460, -2.4, 12.560, -2.3, 12.660, -2.2, 12.740, -2.1, 12.840, -2.0, 12.940, -1.9, 13.040, -1.8, 13.140, -1.7, 13.240, -1.6, 13.340, -1.5, 13.460, -1.4, 13.560, -1.3, 13.660, -1.2, 13.760, -1.1, 13.880, -1.0, 13.980, -0.9, 14.100, -0.8, 14.200, -0.7, 14.320, -0.6, 14.440, -0.5, 14.540, -0.4, 14.660, -0.3, 14.780, -0.2, 14.900, -0.1, 15.020, -0.0, 15.140, 0.1, 15.280, 0.2, 15.400, 0.3, 15.520, 0.4, 15.660, 0.5, 15.780, 0.6, 15.920, 0.7, 16.040, 0.8, 16.180, 0.9, 16.320, 1.0, 16.460, 1.1, 16.600, 1.2, 16.740, 1.3, 16.900, 1.4, 17.040, 1.5, 17.200, 1.6, 17.340, 1.7, 17.500, 1.8, 17.660, 1.9, 17.820, 2.0, 17.980, 2.1, 18.140, 2.2, 18.320, 2.3, 18.480, 2.4, 18.660, 2.5, 18.840, 2.6, 19.020, 2.7, 19.200, 2.8, 19.400, 2.9, 19.580, 3.0, 19.780, 3.1, 19.980, 3.2, 20.180, 3.3, 20.400, 3.4, 20.600, 3.5, 20.820, 3.6, 21.040, 3.7, 21.280, 3.8, 21.520, 3.9, 21.760, 4.0, 24.100, 4.1, 24.120, 4.2, 24.140, 4.3, 24.140, 4.4, 24.160, 4.5, 24.160, 4.6, 24.180, 4.7, 24.180, 4.8, 24.200, 4.9, 24.200, 5.0, 24.220}

Function AncreDe(phi As Double) As Double
  If Math.Abs(phi) >= LEVEE / 2 Then Return -Math.Sign(phi) * BUTEE
  Dim a As Double = phi * Math.PI / 180
  Return -Math.Atan2(R_CH * Math.Sin(a), L_FO - R_CH * Math.Cos(a)) * 180 / Math.PI
End Function
' rotation de la roue (deg) pour un angle d'ancre th ; table parcourue dans le sens de l'alternance
Function RoueDe(th As Double, T As Double(), descend As Boolean) As Double
  Dim x As Double = If(descend, (BUTEE - th) / 0.1, (th + BUTEE) / 0.1)
  Dim nb As Integer = T.Length \ 2
  x = Math.Max(0, Math.Min(nb - 1, x))
  Dim i As Integer = Math.Min(nb - 2, CInt(Math.Floor(x)))
  Dim f As Double = x - i, w0 As Double = T(2 * i + 1), w1 As Double = T(2 * i + 3)
  If Math.Abs(w1 - w0) > 1 Then Return If(f > 0.999, w1, w0)   ' chute : la roue saute d'un coup
  Return w0 + (w1 - w0) * f
End Function
Sub Echappement(u As Double, m0 As Double, pMin As Parameter, pBal As Parameter, pAnc As Parameter)
  Dim k As Integer = CInt(Math.Floor(u + 0.5))            ' alternance en cours, point mort en u = k
  Dim s As Double = u - k                                  ' -0,5 .. +0,5
  Dim sens As Double = If(k Mod 2 = 0, 1, -1)              ' alternances paires : phi croissant
  Dim phi As Double
  If Math.Abs(s) <= W Then
    phi = LEVEE / 2 * s / W
  Else
    phi = Math.Sign(s) * (LEVEE / 2 + (AMP - LEVEE / 2) * Math.Sin(Math.PI / 2 * (Math.Abs(s) - W) / (0.5 - W)))
  End If
  phi *= sens
  Dim th As Double = AncreDe(phi)
  Dim rot As Double = 24 * Math.Floor(k / 2.0) + If(sens > 0, RoueDe(th, T1, True), RoueDe(th, T2, False))
  pMin.Value = m0 + (CALAGE + rot) / 4320.0
  pBal.Value = -phi * Math.PI / 180
  pAnc.Value = -th * Math.PI / 180
End Sub
End Class
