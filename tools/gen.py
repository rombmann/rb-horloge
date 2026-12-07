import os, json, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from dial import *
from gifblk import frame, header, header_loop, noop
from sun import table as suntable
O=os.environ.get('RB_OUT','out'); os.makedirs(O,exist_ok=True)
S=lambda v:int(round(v*OUT))
RENDERS=os.environ.get('RB_RENDERS')   # dossier des rendus Inventor (sinon : cadran dessiné en Python)
def load_full(path):
    return Image.open(path).convert('RGBA').resize((W,W),Image.LANCZOS)
BG=load_full(f'{RENDERS}/bg.png') if RENDERS else background()
BGo=BG.convert('RGB').resize((S(D),S(D)),Image.LANCZOS)
# ---------- guillotine layout ----------
def split(reg,rects,prefer='h'):
    x0,y0,x1,y1=reg
    inside=[r for r in rects if r[1][0]>=x0 and r[1][2]<=x1 and r[1][1]>=y0 and r[1][3]<=y1]
    if not inside: return ('static',reg)
    if len(inside)==1 and inside[0][1]==reg: return ('dyn',inside[0][0],reg)
    for d in ([prefer,'v' if prefer=='h' else 'h']):
        lo,hi=(y0,y1) if d=='h' else (x0,x1)
        a,b=(1,3) if d=='h' else (0,2)
        cuts=sorted({r[1][a] for r in inside}|{r[1][b] for r in inside})
        cuts=[c for c in cuts if lo<c<hi and not any(r[1][a]<c<r[1][b] for r in inside)]
        if cuts:
            edges=[lo]+cuts+[hi]; kids=[]
            for i in range(len(edges)-1):
                sub=(x0,edges[i],x1,edges[i+1]) if d=='h' else (edges[i],y0,edges[i+1],y1)
                kids.append(split(sub,inside,'v' if d=='h' else 'h'))
            return (d,reg,kids)
    raise Exception('not guillotine')
tree=split((0,0,D,D),list(R.items()))
statics=[]
def collect(n):
    if n[0]=='static': statics.append(n[1])
    elif n[0] in 'hv':
        for k in n[2]: collect(k)
collect(tree)
os.makedirs(f'{O}/s',exist_ok=True)
for i,(x0,y0,x1,y1) in enumerate(statics):
    BGo.crop((S(x0),S(y0),S(x1),S(y1))).save(f'{O}/s/{i}.png',optimize=True)
json.dump({'tree':tree,'statics':statics},open(f'{O}/layout.json','w'))
print('static tiles',len(statics))
# ---------- tile renderer ----------
PAD=4
def render(name,painter,src=None):
    x0,y0,x1,y1=R[name]
    ox,oy=x0-PAD,y0-PAD
    can=(src if src is not None else BG).crop((int(ox*K),int(oy*K),int((x1+PAD)*K),int((y1+PAD)*K))).copy()
    p=Pen(can,ox,oy); painter(p)
    small=can.convert('RGB').resize((S(x1-x0+2*PAD),S(y1-y0+2*PAD)),Image.LANCZOS)
    return small.crop((S(PAD),S(PAD),S(PAD)+S(x1)-S(x0),S(PAD)+S(y1)-S(y0)))
def palette_from(imgs,n=255):
    w=imgs[0].width; c=Image.new('RGB',(w*len(imgs),imgs[0].height))
    for i,im in enumerate(imgs): c.paste(im,(i*w,0))
    pal=c.quantize(colors=n,method=Image.Quantize.MEDIANCUT).getpalette()[:n*3]; pal+=[0]*(768-len(pal))
    pq=Image.new('P',(1,1)); pq.putpalette(pal); return pal,pq
def Q(im,pq): return np.array(im.quantize(palette=pq,dither=Image.Dither.NONE))
def delta(prev,cur,delay):
    m=prev!=cur
    if not m.any(): m[0,0]=True
    ys,xs=np.where(m); a,b,c,d=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    sub=np.where(m,cur,255)[c:d,a:b]
    return frame(sub.flatten().tolist(),b-a,d-c,left=int(a),top=int(c),delay=delay,disposal=1,transp=255)
STAB=int(os.environ.get('RB_STAB','6'))  # tolerance de stabilisation (niveaux sur 255), 0 = desactivee
def stabilise(imgs,t=STAB):
    """Rendus Inventor : supprime le bruit d'eclairage entre images (ombres, occlusion ambiante).
    Un pixel garde sa valeur precedente tant que sa vraie couleur reste a +-t niveaux de celle-ci :
    l'ecart avec le rendu reste borne a t (aucune derive), et les deltas ne contiennent plus que le vrai mouvement."""
    if t<=0: return imgs
    out=[np.asarray(imgs[0]).astype(np.int16)]
    for im in imgs[1:]:
        cur=np.asarray(im).astype(np.int16); prev=out[-1]
        keep=(np.abs(cur-prev).max(-1)<=t)[...,None]
        out.append(np.where(keep,prev,cur))
    return [Image.fromarray(a.astype(np.uint8)) for a in out]
def seq(name,states,painter,period_delay):
    """keyframes for every state + deltas i->i+1 (cyclic)"""
    os.makedirs(f'{O}/{name}/k',exist_ok=True)
    if RENDERS and os.path.isdir(f'{RENDERS}/{name}'):
        imgs=stabilise([render(name,lambda p: None,load_full(f'{RENDERS}/{name}/{s:03d}.png')) for s in states])
    else:
        imgs=[render(name,lambda p,s=s: painter(p,s)) for s in states]
    pal,pq=palette_from([imgs[i] for i in np.linspace(0,len(imgs)-1,6).astype(int)])
    w,h=imgs[0].size
    open(f'{O}/{name}/head.bin','wb').write(header_loop(w,h,pal))
    q=[Q(im,pq) for im in imgs]
    for i,a in enumerate(q):
        open(f'{O}/{name}/k/{i}.bin','wb').write(frame(a.flatten().tolist(),w,h,delay=period_delay,disposal=1))
    blob=bytearray(); offs=[]
    for i in range(len(q)):
        blk=delta(q[i],q[(i+1)%len(q)],period_delay); offs.append([len(blob),len(blk)]); blob+=blk
    open(f'{O}/{name}/d.bin','wb').write(blob); json.dump(offs,open(f'{O}/{name}/d.json','w'))
    print(name,len(q),'keyframe ~',os.path.getsize(f'{O}/{name}/k/0.bin'),'deltas',len(blob))
def singles(name,items,painter):
    os.makedirs(f'{O}/{name}',exist_ok=True)
    imgs={k:render(name,lambda p,v=v: painter(p,v)) for k,v in items}
    pal,pq=palette_from(list(imgs.values())[:8],127)
    for k,im in imgs.items():
        w,h=im.size
        open(f'{O}/{name}/{k}.gif','wb').write(header(w,h,pal)+frame(Q(im,pq).flatten().tolist(),w,h)+b'\x3B')
    print(name,len(imgs))
what=sys.argv[1:] or ['comp','tb','hm','dig']
if 'comp' in what:
    singles('day',[(i,i) for i in range(7)],draw_day)
    singles('date',[(d,d) for d in range(1,32)],draw_date)
    singles('month',[(f'{mi}_{l}',(mi,l)) for mi in range(12) for l in range(4)],lambda p,v: draw_month(p,*v))
    singles('pr',[(h,h) for h in range(24)],lambda p,h: draw_pr(p,1-((h-8)%24)/24))
    singles('moon',[(i,i) for i in range(30)],lambda p,i: draw_moon(p,i/30))
    st=suntable(); singles('sun',list(st.items()),lambda p,v: draw_sun(p,*v))
if 'tb' in what:
    seq('tb',list(range(120)),lambda p,j: draw_tb(p,3*j,110 if j%2==0 else -110),50)
if 'hm' in what:
    seq('hm',list(range(720)),lambda p,i: draw_hm(p,i//60,i%60),6000)
