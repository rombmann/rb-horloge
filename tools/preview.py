from dial import *
bg=background()
im=bg.copy(); p=Pen(im)
draw_hm(p,6,52); draw_tb(p,40,30); draw_day(p,0); draw_date(p,7); draw_month(p,11,2); draw_pr(p,0.55); draw_moon(p,0.18); draw_sun(p,'08:05','16:46')
im.convert('RGB').resize((int(D*OUT),int(D*OUT)),Image.LANCZOS).save('preview.png')
im.convert('RGB').resize((780,780),Image.LANCZOS).save('preview_big.png')
