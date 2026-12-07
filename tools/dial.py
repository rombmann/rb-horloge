import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
D=260; OUT=1.5; SS=3; K=OUT*SS
W=int(D*K)
C=(130,130)
import os as _os
def _font_path(kind, bold):
    """Trouve une police sur Linux (DejaVu) ou Windows (Arial / Consolas / Georgia)."""
    cands = {
        ('sans', False): ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', r'C:\Windows\Fonts\arial.ttf'],
        ('sans', True): ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', r'C:\Windows\Fonts\arialbd.ttf'],
        ('serif', False): ['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', r'C:\Windows\Fonts\georgia.ttf'],
        ('serif', True): ['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', r'C:\Windows\Fonts\georgiab.ttf'],
        ('mono', True): ['/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', r'C:\Windows\Fonts\consolab.ttf'],
    }[(kind, bold)]
    for c in cands:
        if _os.path.exists(c): return c
    raise FileNotFoundError('police introuvable : ' + str(cands))
def F(sz,b=False,serif=False): return ImageFont.truetype(_font_path('serif' if serif else 'sans',b),max(1,int(sz*K)))
GREEN=(106,154,74); LUME=(140,206,104)
SILVER=(214,219,225); SILVER_D=(130,137,146); SILVER_L=(245,247,250)
GOLD=(214,178,104); GOLD_L=(245,215,150); RUBY=(176,22,48); BLUE=(42,72,168)
DIAL=(18,22,29); BGC=(13,16,21)
# ---------- rects (display units, even numbers) ----------
R={'hm':(78,32,182,136),'tb':(88,140,172,224),'day':(28,66,72,82),'date':(36,90,64,106),
   'pr':(186,48,234,112),'moon':(36,150,80,194),'month':(180,160,228,188),'sun':(90,226,170,238)}
HM_C=(130,84); TB_C=(130,182); MOON_C=(58,172); PR_C=(210,96)
class Pen:
    def __init__(s,img,ox=0,oy=0): s.img=img; s.d=ImageDraw.Draw(img); s.ox=ox; s.oy=oy
    def P(s,x,y): return ((x-s.ox)*K,(y-s.oy)*K)
    def circ(s,c,r,**kw): s.d.ellipse([s.P(c[0]-r,c[1]-r),s.P(c[0]+r,c[1]+r)],**kw)
    def line(s,a,b,col,w): s.d.line([s.P(*a),s.P(*b)],fill=col,width=max(1,int(w*K)))
    def poly(s,pts,**kw): s.d.polygon([s.P(*p) for p in pts],**kw)
    def text(s,p,t,font,col,anchor='mm'): s.d.text(s.P(*p),t,font=font,fill=col,anchor=anchor)
    def rect(s,a,b,**kw): s.d.rectangle([s.P(*a),s.P(*b)],**kw)
    def rrect(s,a,b,r,**kw): s.d.rounded_rectangle([s.P(*a),s.P(*b)],radius=r*K,**kw)
    def refresh(s): s.d=ImageDraw.Draw(s.img)
def pol(c,r,deg): a=math.radians(deg-90); return (c[0]+r*math.cos(a),c[1]+r*math.sin(a))
# ---------- background ----------
def background():
    im=Image.new('RGBA',(W,W),BGC+(255,)); p=Pen(im)
    # case
    for r,col in [(129,(60,66,74)),(127,(150,157,166)),(125,(92,99,108)),(122,(200,206,212)),(120,(60,66,74))]:
        p.circ(C,r,fill=col)
    # dial with clous de Paris
    p.circ(C,118,fill=DIAL)
    tex=Image.new('RGBA',(W,W),(0,0,0,0)); tp=Pen(tex)
    step=4
    for k in range(-80,80):
        x=k*step
        tp.line((C[0]+x-200,C[1]-200),(C[0]+x+200,C[1]+200),(30,36,46,255),0.5)
        tp.line((C[0]+x+200,C[1]-200),(C[0]+x-200,C[1]+200),(10,13,18,255),0.5)
    m=Image.new('L',(W,W),0); Pen(m).circ(C,117,fill=255)
    im.paste(tex,(0,0),ImageChops.multiply(m,tex.split()[3]))
    p.refresh()
    # outer railway minute track
    for i in range(60):
        a=pol(C,115,i*6); b=pol(C,111 if i%5 else 108,i*6)
        p.line(a,b,SILVER if i%5==0 else SILVER_D,0.9 if i%5==0 else 0.4)
    # ---- HM subdial ----
    p.circ(HM_C,50,fill=(26,31,40)); 
    for r in range(4,50,3): p.circ(HM_C,r,outline=(31,37,47),width=max(1,int(0.4*K)))
    p.circ(HM_C,50,outline=SILVER,width=int(1.2*K)); p.circ(HM_C,47.5,outline=SILVER_D,width=max(1,int(0.3*K)))
    for i in range(60):
        a=pol(HM_C,46.5,i*6); b=pol(HM_C,44.5 if i%5 else 41,i*6)
        p.line(a,b,SILVER_L if i%5==0 else SILVER_D,1.4 if i%5==0 else 0.35)
    fr=F(6.5,serif=True)
    for h,lab in [(12,'XII'),(3,'III'),(6,'VI'),(9,'IX')]:
        p.text(pol(HM_C,35,h*30),lab,fr,SILVER_L)
    p.text((HM_C[0],HM_C[1]-17),'RB-26',F(4.2,True),SILVER)
    p.text((HM_C[0],HM_C[1]+22),'GRANDE COMPLICATION',F(2.6),GREEN)
    # ---- tourbillon aperture + seconds ring ----
    p.circ(TB_C,42,fill=(24,29,38)); p.circ(TB_C,42,outline=SILVER,width=int(1.1*K))
    for i in range(60):
        a=pol(TB_C,41,i*6); b=pol(TB_C,39 if i%5 else 37,i*6)
        p.line(a,b,SILVER_L if i%5==0 else SILVER_D,0.9 if i%5==0 else 0.3)
    for v in (15,30,45,60):
        p.text(pol(TB_C,33.5,v*6),str(v),F(3.4,True),SILVER)
    p.circ(TB_C,30,fill=(10,12,16)); 
    rs=np.random.RandomState(1)
    for y in range(-30,31,4):
        for x in range(-30,31,4):
            if x*x+y*y<27*27: p.circ((TB_C[0]+x+(y//4%2)*2,TB_C[1]+y),2.1,outline=(26,30,38),width=max(1,int(0.35*K)))
    p.circ(TB_C,30,outline=SILVER_D,width=int(0.8*K))
    p.text((TB_C[0],TB_C[1]-25),'TOURBILLON',F(2.4,True),SILVER_D)
    # ---- day & date windows ----
    for key,lab in [('day','JOUR'),('date','DATE')]:
        x0,y0,x1,y1=R[key]
        p.rrect((x0+1,y0+1),(x1-1,y1-1),2,fill=(236,238,240),outline=SILVER_D,width=max(1,int(0.6*K)))
        p.text(((x0+x1)/2,y0-4),lab,F(2.8,True),SILVER_D)
    # ---- month window + leap dots ----
    x0,y0,x1,y1=R['month']
    p.rrect((x0+1,y0+1),(x1-1,y0+15),2,fill=(236,238,240),outline=SILVER_D,width=max(1,int(0.6*K)))
    p.text(((x0+x1)/2,y0-4),'MOIS',F(2.8,True),SILVER_D)
    p.text(((x0+x1)/2,y1+5),'BISSEXTILE',F(2.6),SILVER_D)
    # ---- moon aperture ----
    p.circ(MOON_C,20,fill=(14,22,46)); p.circ(MOON_C,20,outline=SILVER,width=int(1.0*K))
    for _ in range(24):
        a=rs.uniform(0,360); r=rs.uniform(2,18); pt=pol(MOON_C,r,a); p.circ(pt,rs.uniform(0.2,0.5),fill=(200,210,235))
    p.text((MOON_C[0],MOON_C[1]+26),'PHASE DE LUNE',F(2.6,True),SILVER_D)
    # ---- power reserve scale ----
    for i in range(9):
        deg=-60+i*15
        a=pol(PR_C,30,deg); b=pol(PR_C,27 if i%2 else 25,deg)
        p.line(a,b,SILVER_L if i%2==0 else SILVER_D,0.9 if i%2==0 else 0.4)
    p.d.arc([p.P(PR_C[0]-30,PR_C[1]-30),p.P(PR_C[0]+30,PR_C[1]+30)],start=-150,end=-30,fill=SILVER_D,width=max(1,int(0.5*K)))
    for v,deg in [('0',-60),('24',0),('48',60)]:
        p.text(pol(PR_C,21.5,deg),v,F(3.2,True),SILVER)
    p.text((PR_C[0],PR_C[1]+8),'RÉSERVE',F(2.6,True),SILVER_D)
    p.text((PR_C[0],PR_C[1]+11.5),'DE MARCHE',F(2.6,True),SILVER_D)
    return im
# ---------- dynamic painters (draw onto tile canvas with origin) ----------
def leaf(p,c,ang,L,w,col=(235,238,241,255)):
    a=math.radians(ang-90); nx,ny=-math.sin(a),math.cos(a)
    tip=(c[0]+L*math.cos(a),c[1]+L*math.sin(a)); back=(c[0]-L*0.18*math.cos(a),c[1]-L*0.18*math.sin(a))
    mid=(c[0]+L*0.45*math.cos(a),c[1]+L*0.45*math.sin(a))
    sh=[(x+1.2,y+1.6) for x,y in [back,(mid[0]+nx*w,mid[1]+ny*w),tip,(mid[0]-nx*w,mid[1]-ny*w)]]
    layer=Image.new('RGBA',p.img.size,(0,0,0,0)); lp=Pen(layer,p.ox,p.oy); lp.poly(sh,fill=(0,0,0,150))
    p.img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(1.2*K))); p.refresh()
    p.poly([back,(mid[0]+nx*w,mid[1]+ny*w),tip,(mid[0]-nx*w,mid[1]-ny*w)],fill=col,outline=(90,96,104,255))
    p.poly([back,tip,(mid[0]-nx*w,mid[1]-ny*w)],fill=(175,182,190,255))
    l0=(c[0]+L*0.32*math.cos(a),c[1]+L*0.32*math.sin(a)); l1=(c[0]+L*0.84*math.cos(a),c[1]+L*0.84*math.sin(a))
    p.line(l0,l1,LUME,w*0.75)
def draw_hm(p,h,m):
    leaf(p,HM_C,(h%12)*30+m*0.5,28,3.6)
    leaf(p,HM_C,m*6,42,2.8)
    p.circ(HM_C,3.2,fill=SILVER_L,outline=(90,96,104)); p.circ(HM_C,1.2,fill=RUBY)
def draw_tb(p,cage_deg,bal):
    c=TB_C
    # rotating cage: three-arm lyre bridge
    layer=Image.new('RGBA',p.img.size,(0,0,0,0)); lp=Pen(layer,p.ox,p.oy)
    # escape wheel + pinion (rotating with cage, offset)
    ew=pol(c,14,cage_deg+200)
    for i in range(15):
        a=cage_deg*3+i*24
        lp.line(pol(ew,4,a),pol(ew,7,a+10),GOLD+(255,),0.9)
    lp.circ(ew,4.2,fill=GOLD+(255,)); lp.circ(ew,1.4,fill=RUBY+(255,))
    # pallet fork
    pf=pol(c,9,cage_deg+150); lp.line(ew,pf,SILVER+(255,),1.2); lp.line(pf,c,SILVER+(255,),1.2)
    # balance wheel (centre) oscillating
    ba=bal
    lp.circ(c,15,outline=GOLD+(255,),width=int(1.9*K)); lp.circ(c,14.2,outline=GOLD_L+(255,),width=max(1,int(0.35*K)))
    for k in range(3): lp.line(c,pol(c,14,ba+k*120),GOLD+(255,),1.2)
    for k in range(8): lp.circ(pol(c,15.4,ba+k*45+10),0.9,fill=GOLD_L+(255,))
    # hairspring
    pts=[]
    for k in range(240):
        u=k/239; rr=2.5+9.5*u; a=math.radians(u*360*5+ba*(1-u)+cage_deg)
        pts.append(p.P(c[0]+rr*math.cos(a),c[1]+rr*math.sin(a)))
    lp.d.line(pts,fill=(90,125,220,255),width=max(1,int(0.35*K)))
    # cage arms (over balance)
    for k in range(3):
        a=cage_deg+k*120
        arm=[pol(c,4,a-10),pol(c,27,a-3.2),pol(c,28.5,a),pol(c,27,a+3.2),pol(c,4,a+10)]
        lp.poly(arm,fill=SILVER+(255,),outline=SILVER_D+(255,))
        lp.circ(pol(c,26.5,a),1.6,fill=BLUE+(255,))
    lp.circ(c,28.5,outline=SILVER+(255,),width=int(1.3*K))
    # seconds pointer on cage (green tip)
    lp.line(pol(c,24,cage_deg),pol(c,36,cage_deg),LUME+(255,),1.4)
    lp.circ(pol(c,36,cage_deg),1.1,fill=LUME+(255,))
    lp.circ(c,3.4,fill=SILVER_L+(255,)); lp.circ(c,1.5,fill=RUBY+(255,))
    sh=layer.split()[3].filter(ImageFilter.GaussianBlur(1.5*K)); sh=ImageChops.offset(sh,int(1.2*K),int(1.6*K)).point(lambda v:int(v*0.6))
    shl=Image.new('RGBA',p.img.size,(0,0,0,255)); shl.putalpha(sh)
    p.img.alpha_composite(shl); p.img.alpha_composite(layer); p.refresh()
    # fixed upper bridge (static, over cage)
    br=[(c[0]-33,c[1]+15),(c[0]-8,c[1]+2.5),(c[0]+8,c[1]+2.5),(c[0]+33,c[1]+15),(c[0]+33,c[1]+18),(c[0]+8,c[1]+5.5),(c[0]-8,c[1]+5.5),(c[0]-33,c[1]+18)]
    layer=Image.new('RGBA',p.img.size,(0,0,0,0)); lp=Pen(layer,p.ox,p.oy)
    lp.poly(br,fill=(196,201,207,255),outline=SILVER_D+(255,))
    lp.circ((c[0],c[1]+4),3.0,fill=(196,201,207,255),outline=SILVER_D+(255,)); lp.circ((c[0],c[1]+4),1.2,fill=RUBY+(255,))
    for x in (-29,29): lp.circ((c[0]+x,c[1]+15.5),1.4,fill=BLUE+(255,))
    sh=layer.split()[3].filter(ImageFilter.GaussianBlur(1.2*K)); sh=ImageChops.offset(sh,int(1*K),int(1.4*K)).point(lambda v:int(v*0.6))
    shl=Image.new('RGBA',p.img.size,(0,0,0,255)); shl.putalpha(sh)
    p.img.alpha_composite(shl); p.img.alpha_composite(layer); p.refresh()
DAYS=['LUN','MAR','MER','JEU','VEN','SAM','DIM']
MONTHS=['JANV.','FÉVR.','MARS','AVRIL','MAI','JUIN','JUIL.','AOÛT','SEPT.','OCT.','NOV.','DÉC.']
def draw_day(p,i):
    x0,y0,x1,y1=R['day']; p.text(((x0+x1)/2,(y0+y1)/2+0.3),DAYS[i],F(7.5,True),(30,34,40))
def draw_date(p,d):
    x0,y0,x1,y1=R['date']; p.text(((x0+x1)/2,(y0+y1)/2+0.3),str(d),F(8,True),(30,34,40))
def draw_month(p,mi,leap):
    x0,y0,x1,y1=R['month']; p.text(((x0+x1)/2,y0+8.3),MONTHS[mi],F(6.2,True),(30,34,40))
    for k in range(4):
        cx=(x0+x1)/2-9+k*6
        p.circ((cx,y1-5),1.6,fill=GREEN if k==leap else (60,66,74),outline=SILVER_D)
def draw_pr(p,frac):
    deg=-60+120*frac
    a=math.radians(deg-90)
    tip=pol(PR_C,28,deg); 
    p.line(PR_C,tip,SILVER_L,1.3); p.line(pol(PR_C,18,deg),tip,LUME,1.6)
    p.circ(PR_C,2.4,fill=SILVER_L,outline=(90,96,104)); p.circ(PR_C,0.9,fill=RUBY)
def draw_moon(p,phase):  # phase 0..1 (0=new, .5=full)
    r=13; c=MOON_C
    S=int(2*r*K)+2
    yy,xx=np.mgrid[0:S,0:S]; cx=cy=(S-1)/2
    nx=(xx-cx)/(r*K); ny=(yy-cy)/(r*K); inside=nx*nx+ny*ny<=1
    nz=np.sqrt(np.clip(1-nx*nx-ny*ny,0,1))
    ang=2*math.pi*phase
    lx,lz=math.sin(ang),-math.cos(ang)   # sun direction
    lit=np.clip(nx*lx+nz*lz,0,1)
    rs=np.random.RandomState(7); tex=np.ones_like(nx)
    for _ in range(14):
        ux,uy,ur=rs.uniform(-0.8,0.8),rs.uniform(-0.8,0.8),rs.uniform(0.08,0.25)
        tex-=0.18*np.exp(-((nx-ux)**2+(ny-uy)**2)/(ur*ur))
    val=np.clip(lit**0.6*tex,0,1)
    base=np.array([238,230,200]); dark=np.array([38,44,64])
    rgb=dark[None,None,:]*(1-val[...,None])+base[None,None,:]*val[...,None]
    a=np.where(inside,255,0).astype('uint8')
    moon=Image.fromarray(np.dstack([rgb.astype('uint8'),a]),'RGBA').filter(ImageFilter.GaussianBlur(0.6))
    px,py=p.P(c[0]-r,c[1]-r); p.img.alpha_composite(moon,(int(px),int(py))); p.refresh()
def draw_sun(p,rise,sett):
    x0,y0,x1,y1=R['sun']
    p.text(((x0+x1)/2,(y0+y1)/2),f'☀ {rise}   ☾ {sett}',F(4.6,True),SILVER)
