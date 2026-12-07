"""Montage de l'animation eclatee (regle iLogic RB_Eclatee, Mode=anim).

renders/bonus/anim/raw/NNN.png (1620 x 2025, fond transparent)
  -> renders/bonus/anim/NNN.png (1080 x 1350, fond sombre degrade aux couleurs de la signature)
  -> renders/bonus/RB-26_animation.mp4 (H.264, 24 i/s, boucle de 10 s)
  -> renders/bonus/RB-26_animation.gif (540 x 675, 12 i/s, pour un apercu leger)
Usage : py tools/inventor_anim.py [--video]
"""
import os, sys, glob, subprocess
import numpy as np
from PIL import Image

B = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'renders', 'bonus')
RAW, OUT = os.path.join(B, 'anim', 'raw'), os.path.join(B, 'anim')
W, H = 1620, 2025


def fond():
    yy, xx = np.mgrid[0:H, 0:W]
    t = np.clip(np.hypot((xx - W / 2) / W, (yy - H * 0.47) / H) / 0.8, 0, 1)[..., None]
    c = (np.array([38, 44, 54]) * (1 - t) + np.array([10, 12, 16]) * t).astype(np.uint8)
    return Image.fromarray(np.dstack([c, np.full((H, W), 255, np.uint8)]), 'RGBA')


if __name__ == '__main__':
    bg = fond()
    for p in sorted(glob.glob(os.path.join(RAW, '*.png'))):
        im = bg.copy(); im.alpha_composite(Image.open(p).convert('RGBA'))
        im.convert('RGB').resize((1080, 1350), Image.LANCZOS).save(os.path.join(OUT, os.path.basename(p)))
    print('images :', len(glob.glob(os.path.join(OUT, '*.png'))))
    if '--video' in sys.argv:
        src = os.path.join(OUT, '%03d.png')
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', src, '-c:v', 'libx264',
                        '-pix_fmt', 'yuv420p', '-crf', '18', '-movflags', '+faststart',
                        os.path.join(B, 'RB-26_animation.mp4')], check=True)
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '24', '-i', src, '-vf',
                        'fps=12,scale=540:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=192[p];[b][p]paletteuse=dither=sierra2_4a',
                        '-loop', '0', os.path.join(B, 'RB-26_animation.gif')], check=True)
        for f in ('RB-26_animation.mp4', 'RB-26_animation.gif'):
            print(f, os.path.getsize(os.path.join(B, f)) // 1024, 'Ko')
