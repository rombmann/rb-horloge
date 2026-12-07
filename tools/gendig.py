import os, json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from gifblk import frame, header_loop, noop
O=os.path.join(os.environ.get('RB_OUT','out'),'dig'); os.makedirs(O,exist_ok=True)
Sc=2; H=40*Sc; Wd=32*Sc; Wc=10*Sc
BG=(13,16,21); WH=(232,235,239); GR=(106,154,74); SG=(150,200,120)
from dial import _font_path
FB=ImageFont.truetype(_font_path('mono',True),26*Sc)
base_y=29*Sc
def tile(txt,col):
    im=Image.new('RGB',(Wd,H),BG); ImageDraw.Draw(im).text((Wd/2,base_y),txt,font=FB,fill=col,anchor='ms'); return im
col=Image.new('RGB',(Wc,H),BG); ImageDraw.Draw(col).text((Wc/2,base_y),':',font=FB,fill=GR,anchor='ms'); col.save(f'{O}/colon.png')
samp=Image.new('RGB',(Wd*3,H)); samp.paste(tile('18',WH),(0,0)); samp.paste(tile('47',SG),(Wd,0)); samp.paste(tile('09',WH),(2*Wd,0))
pal=samp.quantize(colors=40,method=Image.Quantize.MEDIANCUT).getpalette()[:120]; pal+=[0]*(768-len(pal))
pq=Image.new('P',(1,1)); pq.putpalette(pal)
open(f'{O}/head.bin','wb').write(header_loop(Wd,H,pal))
open(f'{O}/noop.bin','wb').write(noop())
for name,n,c in [('hh',24,WH),('mm',60,WH),('ss',60,SG)]:
    blob=bytearray(); offs=[]
    for i in range(n):
        q=np.array(tile(f'{i:02d}',c).quantize(palette=pq,dither=Image.Dither.NONE)).flatten().tolist()
        blk=frame(q,Wd,H,delay=100,disposal=1); offs.append([len(blob),len(blk)]); blob+=blk
    open(f'{O}/{name}.bin','wb').write(blob); json.dump(offs,open(f'{O}/{name}.json','w'))
    print(name,len(blob))
