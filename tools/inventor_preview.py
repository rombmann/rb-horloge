"""Apercu de la signature avec les rendus Inventor, a comparer a tools/preview.py (version Python).

Assemble comme le fait gen.py : fond = renders/bg.png, tuile hm = renders/hm/<i>.png, tuile tb = renders/tb/<j>.png,
puis guichets, lune, reserve de marche et soleil dessines par dial.py par-dessus.
Usage : py tools/inventor_preview.py [i_hm] [j_tb]    -> renders/preview_inventor.png et renders/comparaison.png
"""
import os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from dial import *
import dial as _d
RD = os.path.join(HERE, '..', 'renders')
i = int(sys.argv[1]) if len(sys.argv) > 1 else 135
j = int(sys.argv[2]) if len(sys.argv) > 2 else 30

def tile(dst, src, key):
    x0, y0, x1, y1 = _d.R[key]
    box = (int(x0 * K), int(y0 * K), int(x1 * K), int(y1 * K))
    dst.paste(src.crop(box), box[:2])

im = Image.open(os.path.join(RD, 'bg.png')).convert('RGBA')
tile(im, Image.open(os.path.join(RD, 'hm', f'{i:03d}.png')).convert('RGBA'), 'hm')
tile(im, Image.open(os.path.join(RD, 'tb', f'{j:03d}.png')).convert('RGBA'), 'tb')
p = Pen(im)
draw_day(p, 0); draw_date(p, 7); draw_month(p, 11, 2); draw_pr(p, 0.55); draw_moon(p, 0.18); draw_sun(p, '08:05', '16:46')
im.convert('RGB').save(os.path.join(RD, 'preview_inventor.png'))
# version Python dans le meme etat (2 h 15, cage a 3 x j deg)
py = background(); q = Pen(py)
draw_hm(q, i // 60, i % 60); draw_tb(q, 3 * j, 110 if j % 2 == 0 else -110)
draw_day(q, 0); draw_date(q, 7); draw_month(q, 11, 2); draw_pr(q, 0.55); draw_moon(q, 0.18); draw_sun(q, '08:05', '16:46')
a = im.convert('RGB').resize((780, 780), Image.LANCZOS); b = py.convert('RGB').resize((780, 780), Image.LANCZOS)
c = Image.new('RGB', (1580, 820), (255, 255, 255)); c.paste(a, (0, 40)); c.paste(b, (800, 40))
d = ImageDraw.Draw(c); f = F(3.2, True)
d.text((390, 20), 'INVENTOR (rendus)', fill=(30, 34, 40), anchor='mm', font=f); d.text((1190, 20), 'PYTHON (actuel)', fill=(30, 34, 40), anchor='mm', font=f)
c.save(os.path.join(RD, 'comparaison.png'))
print('ok')
