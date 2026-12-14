# -*- coding: utf-8 -*-
"""
Signature séparée « Le mécanisme qui apprend à marcher » (indépendante de la signature horlogerie).

  py marcheur/signature_marcheur.py            -> écrit « Signature Marcheur.html » à la racine du dépôt
  py marcheur/signature_marcheur.py --apercu   -> idem avec l'image locale marcheur/bandeau.gif (essai)

Même charte que la signature RB-26 (fond sombre, vert, cartouche blanc), largeur 604 px.
Deux images côte à côte, servies par le Worker avec la redirection anti-cache : l'animation (GIF 370 x 250)
et le panneau des mesures (PNG net en double résolution 460 x 500, affiché en 230 x 250).
"""
import os, sys

SERVEUR = "https://rb-horloge.rombmann.workers.dev"
V = "?v=m1"
INK = "#1f2933"; G = "#6a9a4a"; DK = "#0d1015"; B = f"1px solid {INK}"
ICI = os.path.dirname(os.path.abspath(__file__))


def cell(label, value, extra=""):
    return f'''<td {extra} style="border:{B};padding:4px 8px 5px 8px;vertical-align:top;background:#ffffff;">
<div style="font-size:6.5pt;letter-spacing:1px;color:#7b8794;text-transform:uppercase;line-height:1.2;">{label}</div>
<div style="font-size:9pt;color:{INK};line-height:1.3;">{value}</div></td>'''


def badge(html):
    return (f'<td style="border:1px solid {G};border-left:4px solid {G};padding:4px 10px;font-size:7pt;'
            f'letter-spacing:1.5px;color:#9aa5b1;line-height:1.3;">{html}</td>')


def signature(src_anim, src_panneau):
    sombre = f'bgcolor="{DK}" style="background:{DK};background-image:linear-gradient({DK},{DK});'
    return f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only"><title>Signature – Romain Bachmann</title></head>
<body style="background:#ffffff;margin:20px;">
<table cellpadding="0" cellspacing="0" border="0" width="604" style="border-collapse:collapse;font-family:Arial,Helvetica,sans-serif;border:2px solid {INK};">
 <tr>
  <td colspan="3" {sombre}padding:20px 22px 14px 22px;vertical-align:top;">
   <div style="font-size:7pt;letter-spacing:3px;color:#7b8794;">UN ROBOT QUI APPREND À MARCHER</div>
   <div style="font-size:20pt;font-weight:bold;letter-spacing:1px;color:#e8ebef;line-height:1.25;padding-top:4px;">Romain Bachmann</div>
   <div style="font-size:8pt;font-weight:bold;letter-spacing:1.5px;color:{G};">STAGIAIRE · MODULES COMPLÉMENTAIRES TECHNIQUES</div>
   <div style="font-size:7.5pt;color:#9aa5b1;line-height:1.6;padding-top:10px;">Chaque matin, l'ordinateur invente une jambe de robot au hasard.<br>Toute la journée, il essaie des variantes et garde les meilleures. Voici où il en est&nbsp;:</div>
   <table cellpadding="0" cellspacing="0" border="0" style="margin-top:10px;border-collapse:collapse;"><tr>
    {badge(f'CALCULÉ DANS LE CLOUD · <b style="color:#e8ebef;">GITHUB</b>&nbsp;<b style="color:{G};">ACTIONS</b> · <b style="color:#e8ebef;">CLOUDFLARE</b>&nbsp;<b style="color:{G};">WORKERS</b>')}
   </tr></table>
  </td>
 </tr>
 <tr><td colspan="3" {sombre}padding:0;line-height:0;font-size:0;"><table cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;border-spacing:0;"><tr>
  <td style="padding:0;line-height:0;font-size:0;vertical-align:top;"><img src="{src_anim}" width="370" height="250" alt="Le robot qui apprend à marcher – animation" style="display:block;width:370px;height:250px;border:0;margin:0;"></td>
  <td style="padding:0;line-height:0;font-size:0;vertical-align:top;"><img src="{src_panneau}" width="230" height="250" alt="Le robot du jour en chiffres" style="display:block;width:230px;height:250px;border:0;margin:0;"></td>
 </tr></table></td></tr>
 <tr><td colspan="3" {sombre}padding:10px 22px 12px 22px;border-top:1px solid #3a424c;">
  <table cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;"><tr>
   <td bgcolor="{G}" style="background:{G};padding:7px 14px;"><a href="{SERVEUR}/contribuer" style="color:{DK};text-decoration:none;font-size:8.5pt;font-weight:bold;letter-spacing:1px;">&#9654;&nbsp; AIDEZ-LE À MIEUX MARCHER</a></td>
   <td style="padding:0 0 0 12px;font-size:7.5pt;color:#9aa5b1;line-height:1.35;">15 secondes, avec votre ordinateur.<br>Si votre robot gagne, il apparaît ici.</td>
  </tr></table></td></tr>
 <tr>
  <td rowspan="2" width="80" style="border:{B};border-left:5px solid {G};padding:3px;text-align:center;vertical-align:middle;background:#ffffff;">
   <img src="{SERVEUR}/s/vd.png?v=gc2" alt="Canton de Vaud" width="46" height="74" style="width:46px;height:74px;border:0;">
  </td>
  {cell('Établissement', '<b>Centre professionnel du Nord vaudois</b><br>Département de l\'enseignement et de la formation (DEF)')}
  {cell('Adresse', 'Ruelle Vautier 10<br>1400 Yverdon-les-Bains')}
 </tr>
 <tr>
  {cell('Téléphone', '<a href="tel:+41763605709" style="color:' + INK + ';text-decoration:none;">+41&nbsp;76&nbsp;360&nbsp;57&nbsp;09</a>')}
  {cell('E-mail', '<a href="mailto:romain.bachmann@eduvaud.ch" style="color:' + INK + ';text-decoration:none;">romain.bachmann@eduvaud.ch</a>')}
 </tr>
</table>
</body></html>'''


if __name__ == "__main__":
    if "--apercu" in sys.argv:
        out, srcs = os.path.join(ICI, "apercu_signature.html"), ("bandeau.gif", "panneau.png")
    else:
        out, srcs = os.path.join(ICI, "..", "Signature Marcheur.html"), (f"{SERVEUR}/marcheur.gif{V}", f"{SERVEUR}/marcheur.png{V}")
    open(out, "w", encoding="utf-8").write(signature(*srcs))
    print("écrit :", os.path.normpath(out))
