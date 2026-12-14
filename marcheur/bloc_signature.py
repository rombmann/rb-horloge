# -*- coding: utf-8 -*-
"""Bloc HTML du bandeau « mécanisme qui apprend à marcher », ajouté SOUS la signature existante
(dernière ligne du grand tableau, 4 colonnes) : aucune tuile du cadran ne bouge.

  py bloc_signature.py            -> imprime le bloc (adresse du serveur)
  py bloc_signature.py --apercu   -> écrit apercu_signature.html (image locale bandeau.gif)
"""
import os, sys
SERVEUR = "https://rb-horloge.rombmann.workers.dev"
G = "#6a9a4a"


def bloc(src):
    lien = lambda c, t: f'<a href="{SERVEUR}/v/{c}" style="color:{G};text-decoration:none;font-weight:bold;">{t}</a>'
    return f'''<tr><td colspan="4" bgcolor="#0d1015" style="padding:0;border:0;background:#0d1015;line-height:0;font-size:0;"><img src="{src}" width="716" height="132" alt="Le mécanisme qui apprend à marcher – inventé en direct par un algorithme génétique" style="display:block;width:716px;height:132px;border:0;"></td></tr>
<tr><td colspan="4" bgcolor="#0d1015" style="padding:5px 14px 7px 14px;border:0;background:#0d1015;font-family:Arial,Helvetica,sans-serif;font-size:7pt;letter-spacing:1.5px;color:#9aa5b1;">VOTEZ POUR L'ESPÈCE DE DEMAIN&nbsp;:&nbsp; {lien("pas", "PAS LONG")} &nbsp;·&nbsp; {lien("plat", "PIED PLAT")} &nbsp;·&nbsp; {lien("compact", "COMPACT")} &nbsp;<span style="color:#7b8794;">· VOTE ANONYME</span></td></tr>
'''


if __name__ == "__main__":
    if "--apercu" in sys.argv:
        ici = os.path.dirname(os.path.abspath(__file__))
        sig = open(os.path.join(ici, "..", "Signature Grande Complication RB-26.html"), encoding="utf-8").read()
        i = sig.rstrip().rfind("</table>")
        out = sig[:i] + bloc("bandeau.gif") + sig[i:]
        open(os.path.join(ici, "apercu_signature.html"), "w", encoding="utf-8").write(out)
        print("apercu_signature.html écrit")
    else:
        print(bloc(f"{SERVEUR}/marcheur.gif?v=gc2"))
