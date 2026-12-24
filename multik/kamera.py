"""Camera: every point goes through pan, zoom, roll and parallax, so close-ups stay sharp."""
import math, random
from PIL import Image, ImageDraw, ImageFont
INK=(28,26,34); WHITE=(255,255,255)
def smooth(p, closed=True, n=7):
    out=[]; m=len(p)
    for i in range(m if closed else m-1):
        g=(lambda k:p[k%m]) if closed else (lambda k:p[max(0,min(m-1,k))])
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for j in range(n):
            t=j/n
            out.append(tuple(.5*(2*b[q]+(c[q]-a[q])*t+(2*a[q]-5*b[q]+4*c[q]-d[q])*t*t+(3*b[q]-a[q]-3*c[q]+d[q])*t**3) for q in (0,1)))
    if not closed: out.append(p[-1])
    return out
W,H=720,1280
class Kam:
    def __init__(s,S,cx,cy,z,roll=0,sky=((70,60,150),(255,150,120),(255,225,150))):
        s.S=S; s.cx,s.cy,s.z=cx,cy,z; s.c,s.n=math.cos(roll),math.sin(roll); s.par=1; s.r=random.Random(0)
        s.img=Image.new('RGB',(round(W*S),round(H*S))); s.d=ImageDraw.Draw(s.img); s.sky=sky
    def pt(s,x,y):
        z=s.z**s.par; a=(x-s.cx*s.par)*z; b=(y-s.cy*s.par-(1-s.par)*-150)*z
        return ((a*s.c-b*s.n+W/2)*s.S,(a*s.n+b*s.c+H/2)*s.S)
    @property
    def k(s): return s.z**s.par*s.S
    def ink(s,p,w,taper=.35,wob=.5,c=INK,curve=True):
        r=s.r; p=[(x+r.uniform(-wob,wob),y+r.uniform(-wob,wob)) for x,y in p]
        q=smooth(p,False,7) if curve else p
        if not curve: q=[(a[0]+(b[0]-a[0])*i/4,a[1]+(b[1]-a[1])*i/4) for a,b in zip(p,p[1:]) for i in range(4)]+[p[-1]]
        a,b=r.uniform(0,6),r.uniform(5,9); N=len(q)-1; k=w*s.k/2; pr=None; d=s.d
        for i,(x,y) in enumerate(q):
            t=i/N; R=max(.6,k*min(1,taper+(1-taper)*min(t,1-t)*7)*(1+.22*math.sin(a+b*t))); X,Y=s.pt(x,y)
            if pr:
                x0,y0,R0=pr; dx,dy=X-x0,Y-y0; L=math.hypot(dx,dy)or 1; nx,ny=-dy/L,dx/L
                d.polygon([(x0+nx*R0,y0+ny*R0),(X+nx*R,Y+ny*R),(X-nx*R,Y-ny*R),(x0-nx*R0,y0-ny*R0)],fill=c)
            d.ellipse((X-R,Y-R,X+R,Y+R),fill=c); pr=(X,Y,R)
    def fill(s,p,c=WHITE): s.d.polygon([s.pt(*q) for q in p],fill=c)
    def oval(s,x,y,a,b,c): s.fill([(x+a*math.cos(t*.2244),y+b*math.sin(t*.2244)) for t in range(28)],c)
    def dunyo(s,t=0,ground=True):
        A,B,C=s.sky; h=s.img.height; st=Image.new('RGB',(1,64))
        for i in range(64):
            v=i/63; u,w,f=(A,B,v*2) if v<.5 else (B,C,v*2-1); st.putpixel((0,i),tuple(int(u[j]+(w[j]-u[j])*f) for j in range(3)))
        s.par=.12; Y0=s.pt(0,-1000)[1]; Y1=s.pt(0,60)[1]
        s.img.paste(A,(0,0,*s.img.size)); st=st.resize((s.img.width,max(2,int(Y1-Y0))),Image.BILINEAR); s.img.paste(st,(0,int(Y0)))
        if Y1<h: s.d.rectangle((0,Y1-1,s.img.width,h),fill=C)
        s.oval(130,-430,125,125,(255,205,130)); s.oval(130,-430,92,92,(255,240,175))
        s.par=.25
        for x,y,q in((-300,-560,1.2),(60,-690,.9),(420,-500,1.3),(-650,-420,1)):
            x+=t*6
            for a,b,r in((-60,8,34),(-15,-12,48),(38,0,42),(78,12,26)): s.oval(x+a*q,y+b*q,r*q,r*q*.7,(255,238,225))
        s.par=.45
        for x,y,a,b,c in((-560,-20,420,330,(150,85,170)),(250,-10,480,390,(125,75,165)),(800,-20,380,300,(160,90,170))): s.oval(x,y,a,b,c)
        s.par=.65
        for x,a,b,c in((-450,380,200,(235,95,110)),(120,340,150,(240,115,105)),(600,400,215,(225,85,115))): s.oval(x,10,a,b,c)
        for x,q,c,rf in((-330,1,(255,200,80),(60,140,170)),(-200,.75,(80,190,190),(250,240,220)),(330,1.05,(255,235,205),(210,60,80)),(470,.8,(120,205,150),(70,60,120))):
            s.fill([(x-48*q,40),(x-48*q,-120*q),(x+48*q,-120*q),(x+48*q,40)],c); s.fill([(x-64*q,-116*q),(x,-195*q),(x+64*q,-116*q)],rf)
            for e in(-20,20): s.fill([(x+e*q-10*q,-92*q),(x+e*q+10*q,-92*q),(x+e*q+10*q,-64*q),(x+e*q-10*q,-64*q)],(60,50,95))
        s.par=.85
        for x,q,c in((-520,1.2,(20,140,130)),(-90,.8,(35,165,140)),(200,.9,(15,125,125)),(560,1.3,(30,155,135)),(-820,1,(35,165,140)),(850,1,(20,140,130))):
            s.fill([(x-9*q,30),(x-6*q,-120*q),(x+6*q,-120*q),(x+9*q,30)],(95,55,75)); s.oval(x,-165*q,62*q,82*q,c); s.oval(x-16*q,-185*q,28*q,38*q,tuple(min(255,v+28) for v in c))
        s.par=1
        if ground: s.yer(-3000,3000)
    def yer(s,x0,x1):
        s.fill([(x0,-62),(x1,-62),(x1,900),(x0,900)],(70,185,130)); s.fill([(x0,-28),(x1,-28),(x1,95),(x0,95)],(255,214,130)); s.fill([(x0,95),(x1,95),(x1,108),(x0,108)],(225,165,95))
        r=random.Random(3)
        for _ in range(60):
            x=r.uniform(-900,900); y=r.choice([r.uniform(-55,-35),r.uniform(130,420)]); c=r.choice([(255,90,110),(255,235,110),(170,95,230),(255,255,255)]); q=.7+max(0,y)/260
            if not x0<x<x1: continue
            s.fill([(x-1.5*q,y),(x+1.5*q,y),(x+1.5*q,y+15*q),(x-1.5*q,y+15*q)],(25,120,90))
            for a in range(5): s.oval(x+5*q*math.cos(a*1.257),y+5*q*math.sin(a*1.257),3.8*q,3.8*q,c)
    def nur(s,c1,c2,t,n=22):          # manga speed lines, screen space
        w,h=s.img.size; s.d.rectangle((0,0,w,h),fill=c1); r=random.Random(int(t*12))
        for i in range(n):
            a=i*6.2832/n+r.uniform(-.1,.1); d=r.uniform(.03,.1); R=1.3*h
            s.d.polygon([(w/2+.3*w*math.cos(a),h/2+.3*w*math.sin(a)),(w/2+R*math.cos(a-d),h/2+R*math.sin(a-d)),(w/2+R*math.cos(a+d),h/2+R*math.sin(a+d))],fill=c2)
