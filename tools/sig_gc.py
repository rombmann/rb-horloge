import json, sys
import os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','marcheur'))
from bloc_signature import bloc as bloc_marcheur  # bandeau « mécanisme qui apprend à marcher »
OUTDIR=os.environ.get('RB_OUT','out')
L=json.load(open(os.path.join(OUTDIR,'layout.json')))
INK='#1f2933'; G='#6a9a4a'; B=f'1px solid {INK}'; DK='#0d1015'
def T(inner): return f'<table cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;border-spacing:0;">{inner}</table>'
TD='style="padding:0;margin:0;line-height:0;font-size:0;vertical-align:top;"'
def img(src,w,h,alt=''): return f'<img src="{src}" width="{w}" height="{h}" alt="{alt}" style="display:block;width:{w}px;height:{h}px;border:0;margin:0;padding:0;">'
def build_tree(n,url):
    st=L['statics']
    if n[0]=='static':
        x0,y0,x1,y1=n[1]; i=st.index(list(n[1])); return img(url('s',i),x1-x0,y1-y0)
    if n[0]=='dyn':
        name=n[1]; x0,y0,x1,y1=n[2]; return img(url('d',name),x1-x0,y1-y0,'')
    d,reg,kids=n
    if d=='h': return T(''.join(f'<tr><td {TD}>{build_tree(k,url)}</td></tr>' for k in kids))
    return T('<tr>'+''.join(f'<td {TD}>{build_tree(k,url)}</td>' for k in kids)+'</tr>')
def cell(label,value,extra=''):
    return f'''<td {extra} style="border:{B};padding:4px 8px 5px 8px;vertical-align:top;background:#ffffff;">
<div style="font-size:6.5pt;letter-spacing:1px;color:#7b8794;text-transform:uppercase;line-height:1.2;">{label}</div>
<div style="font-size:9pt;color:{INK};line-height:1.3;">{value}</div></td>'''
def build(url,title):
    watch=build_tree(L['tree'],url)
    marcheur=bloc_marcheur(url('g','marcheur'))  # ajouté SOUS la signature : aucune tuile ne bouge
    dig=T('<tr>'+''.join(f'<td {TD}>{x}</td>' for x in [img(url('g','hh'),32,40),img(url('g','colon'),10,40),img(url('g','mm'),32,40),img(url('g','colon'),10,40),img(url('g','ss'),32,40)])+'</tr>')
    bottom=''.join([cell('Calibre','RB-26 Grande Complication'),cell('Tolérance','±&nbsp;0 retard'),cell('CAO','<b style="color:'+G+';">Autodesk&nbsp;Inventor</b>'),
     cell('Formation','<a href="https://www.cpnv.ch/formations/mct" style="color:#0563c1;">cpnv.ch/formations/mct</a>'),
     cell('Site','<a href="https://www.cpnv.ch" style="color:#0563c1;">cpnv.ch</a>'),cell('Feuille','1/1')])
    return f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only"><title>{title}</title></head>
<body style="background:#ffffff;margin:20px;">
<table cellpadding="0" cellspacing="0" border="0" width="720" style="border-collapse:collapse;font-family:Arial,Helvetica,sans-serif;border:2px solid {INK};">
 <tr>
  <td colspan="2" bgcolor="{DK}" style="background:{DK};background-image:linear-gradient({DK},{DK});padding:26px 10px 18px 24px;vertical-align:top;border:{B};border-right:0;">
   <div style="font-size:7pt;letter-spacing:3px;color:#7b8794;">CALIBRE RB-26 · GRANDE COMPLICATION</div>
   <div style="font-size:22pt;font-weight:bold;letter-spacing:1px;color:#e8ebef;line-height:1.25;padding-top:4px;">Romain Bachmann</div>
   <div style="font-size:8pt;font-weight:bold;letter-spacing:1.5px;color:{G};">STAGIAIRE · MODULES COMPLÉMENTAIRES TECHNIQUES</div>
   <div style="font-size:7.5pt;color:#9aa5b1;line-height:1.6;padding-top:14px;">Tourbillon · quantième perpétuel · phase de lune<br>réserve de marche · lever et coucher du soleil</div>
   <table cellpadding="0" cellspacing="0" border="0" style="margin-top:10px;border-collapse:collapse;"><tr>
    <td style="border:1px solid {G};border-left:4px solid {G};padding:4px 10px;font-size:7pt;letter-spacing:1.5px;color:#9aa5b1;line-height:1.3;">CONÇU ET RENDU EN 3D SOUS <b style="color:#e8ebef;">AUTODESK</b>&nbsp;<b style="color:{G};">INVENTOR&nbsp;2027</b></td>
   </tr><tr><td style="height:4px;line-height:4px;font-size:0;">&nbsp;</td></tr><tr>
    <td style="border:1px solid {G};border-left:4px solid {G};padding:4px 10px;font-size:7pt;letter-spacing:1.5px;color:#9aa5b1;line-height:1.3;">ANIMÉ EN DIRECT PAR UN <b style="color:#e8ebef;">SERVEUR</b>&nbsp;<b style="color:{G};">CLOUDFLARE&nbsp;WORKERS</b></td>
   </tr></table>
   <table cellpadding="0" cellspacing="0" border="0" style="margin-top:18px;border-collapse:collapse;"><tr>
    <td style="border-top:1px solid #3a424c;padding-top:10px;vertical-align:middle;">
     <div style="font-size:6.5pt;letter-spacing:2px;color:#7b8794;line-height:1.5;">HEURE SUISSE<br>EN DIRECT</div>
    </td>
    <td style="border-top:1px solid #3a424c;padding:10px 0 0 14px;vertical-align:middle;">{dig}</td>
   </tr></table>
  </td>
  <td colspan="2" width="260" bgcolor="{DK}" style="background:{DK};background-image:linear-gradient({DK},{DK});padding:12px 14px 12px 0;vertical-align:middle;border:{B};border-left:0;">{watch}</td>
 </tr>
 <tr>
  <td rowspan="2" width="96" style="border:{B};border-left:5px solid {G};padding:3px;text-align:center;vertical-align:middle;background:#ffffff;">
   <img src="{url('s','vd')}" alt="Canton de Vaud" width="55" height="88" style="width:55px;height:88px;border:0;">
  </td>
  {cell('Établissement','<b>Centre professionnel du Nord vaudois</b><br>Département de l\'enseignement et de la formation (DEF)','width="330"')}
  {cell('Adresse','Ruelle Vautier 10<br>1400 Yverdon-les-Bains','colspan="2"')}
 </tr>
 <tr>
  {cell('Téléphone','<a href="tel:+41763605709" style="color:'+INK+';text-decoration:none;">+41&nbsp;76&nbsp;360&nbsp;57&nbsp;09</a>')}
  {cell('E-mail','<a href="mailto:romain.bachmann@eduvaud.ch" style="color:'+INK+';text-decoration:none;">romain.bachmann@eduvaud.ch</a>','colspan="2"')}
 </tr>
 <tr><td colspan="4" style="padding:0;border:{B};">
  <table cellpadding="0" cellspacing="0" border="0" width="100%" style="border-collapse:collapse;font-family:Arial,Helvetica,sans-serif;"><tr>{bottom}</tr></table>
 </td></tr>
{marcheur}</table>
</body></html>'''
BASE='https://rb-horloge.rombmann.workers.dev'; V='?v='+os.environ.get('RB_VERSION','gc1')
def live(kind,x):
    if kind=='s': return f'{BASE}/s/{x}.png{V}'
    if kind=='g': return f'{BASE}/s/colon.png{V}' if x=='colon' else f'{BASE}/{x}.gif{V}'
    return f'{BASE}/{x}.gif{V}' if x in ('hm','tb') else f'{BASE}/c/{x}.gif{V}'
open('Signature Grande Complication RB-26.html','w',encoding='utf-8').write(build(live,'Signature – Romain Bachmann'))
