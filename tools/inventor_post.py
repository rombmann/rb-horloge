"""Post-traitement des rendus Inventor (regle iLogic RB_Rendus).

Les rendus bruts sont produits a 2340 x 2340 px avec fond transparent dans renders/raw/.
Ce script les pose sur le fond #0D1015 et les reduit a 1170 x 1170 (Lanczos) dans renders/.
A double resolution, Inventor place la boite (O 44,00 mm) au pixel pres ; en rendu direct a
1170 px son centre etait decale d'1 px.

Usage :
  py tools/inventor_post.py              # convertit tout ce qui est dans renders/raw
  py tools/inventor_post.py --watch      # convertit au fil de l'eau et efface les bruts (grosse serie)
"""
import os, sys, time
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders')
RAW = os.path.join(ROOT, 'raw')
BG = (13, 16, 21, 255)
N = 1170


def convert(src, dst):
    im = Image.open(src).convert('RGBA')
    base = Image.new('RGBA', im.size, BG)
    base.alpha_composite(im)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    base.convert('RGB').resize((N, N), Image.LANCZOS).save(dst, optimize=True)


def pending():
    for dp, _, fs in os.walk(RAW):
        for f in sorted(fs):
            if f.endswith('.png'):
                src = os.path.join(dp, f)
                yield src, os.path.join(ROOT, os.path.relpath(src, RAW))


def stable(path):
    try:
        s1 = os.path.getsize(path); time.sleep(0.3); return s1 > 0 and s1 == os.path.getsize(path)
    except OSError:
        return False


if __name__ == '__main__':
    watch = '--watch' in sys.argv
    done = 0
    idle = 0
    while True:
        work = False
        for src, dst in pending():
            if watch and not stable(src):
                continue
            try:
                convert(src, dst)
            except OSError:
                continue  # fichier encore en cours d'ecriture
            done += 1; work = True
            if watch:
                try: os.remove(src)
                except FileNotFoundError: pass  # deja traite par un autre convertisseur
        if not watch:
            break
        idle = 0 if work else idle + 1
        if idle > 600:  # 10 min sans nouveau rendu
            break
        time.sleep(1)
    print('converties :', done)
