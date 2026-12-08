' RB_Animer : regle interne de RB-26.iam
' Fait defiler le parametre Minutes (voir RB_Mouvement) et rafraichit la vue : animation en direct du rouage.
' Lancement depuis Inventor : navigateur iLogic > clic droit sur RB_Animer > Executer la regle
'   -> une liste propose le mode.
' Arguments (optionnels, pour un lancement par programme) :
'   Mode   = "tourbillon" : 1 minute en 360 images (la cage fait 1 tour, l'echappement 12 tours)
'            "minutes"    : 1 heure en 240 images (l'aiguille des minutes fait 1 tour)
'            "heures"     : 12 heures en 240 images (l'aiguille des heures fait 1 tour)
'   Images = nombre d'images (remplace la valeur par defaut du mode)
'   Cacher = True (defaut) : masque boite, cadran, disques et pont pendant l'animation
' A la fin, Minutes et la visibilite des pieces reviennent a leur etat de depart.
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
    mode = InputListBox("Que veux-tu animer ?", New String() {"tourbillon", "minutes", "heures"}, "tourbillon", "RB-26 : animation du rouage", "Mode")
    If mode = "" Then Return
  End If
  Dim duree As Double, n As Integer
  Select Case mode
    Case "minutes" : duree = 60 : n = 240
    Case "heures" : duree = 720 : n = 240
    Case Else : mode = "tourbillon" : duree = 1 : n = 360
  End Select
  If RuleArguments.Exists("Images") Then n = CInt(RuleArguments("Images"))
  Dim cacher As Boolean = Not RuleArguments.Exists("Cacher") OrElse CBool(RuleArguments("Cacher"))

  Dim t0 As Double = P.Value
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
      P.Value = t0 + duree * i / n
      asm.Update()
      v.Update()
      ThisApplication.UserInterfaceManager.DoEvents()
    Next
  Finally
    P.Value = t0 : asm.Update()
    For Each nm As String In CACHE : acd.Occurrences.ItemByName(nm).Visible = vis(nm) : Next
    v.Update()
  End Try
  Dim s As Double = (DateTime.Now - debut).TotalSeconds
  Logger.Info(String.Format("RB_Animer : mode {0}, {1} images en {2:F1} s ({3:F0} images/s)", mode, n, s, n / Math.Max(s, 0.001)))
End Sub
End Class
