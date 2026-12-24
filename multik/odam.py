"""Hand-inked characters: uneven brush lines, scribbles, open ends."""
import math, random
from PIL import Image, ImageDraw
from .kamera import smooth, INK, WHITE
def B(**k):
    d=dict(tilt=0,lean=0,la=((-17,-47),(-9,-36)),ra=((17,-47),(9,-36)),ll=((-5,-11),(-5,0)),rl=((6,-11),(6,0)),
           mouth='smile',brow=None,look=(0,0),blink=False,rot=0,lift=0,flip=1,squash=1); d.update(k); return d
def odam(s,x,y,h,kind='ali',seed=0,**k):
    o=B(**k); u=h/100; s.r=random.Random(seed); big=kind=='vali'; w=2.1*u; cr,sr=math.cos(o['rot']),math.sin(o['rot'])
    def T(a,b):
        a=a+o['lean']*-b; b=b*o['squash']-o['lift']; b+=45; a,b=a*cr-b*sr,a*sr+b*cr; b-=45
        return (x+o['flip']*a*u,y+b*u)
    P=lambda l:[T(*q) for q in l]
    ct,st=math.cos(o['tilt']),math.sin(o['tilt']); hy=-57
    H=lambda a,b:T(a*ct-b*st,hy+a*st+b*ct)
    I=lambda l,k=1,**z:s.ink(P(l),w*k,wob=.45*u,**z); J=lambda l,k=1,**z:s.ink([H(*q) for q in l],w*k,wob=.35*u,**z)
    W=1.45 if big else 1
    # legs: quick tapered scribbles
    for side,(kn,ft) in((-1,o['ll']),(1,o['rl'])):
        hx=6*W*side; kx,ky=kn; fx,fy=ft; kx+=(W-1)*5*side; fx+=(W-1)*5*side
        s.fill(P([(hx-3.4,-24),(kx-2.3,ky),(fx-.8,fy),(fx+.8,fy),(kx+2.3,ky),(hx+3.4,-24)]))
        I([(hx-3.4,-24),(kx-2.3,ky),(fx,fy)],.9); I([(hx+3.4,-24),(kx+2.3,ky),(fx,fy)],.9)
        I([(hx-1.6,-23),(kx-.8,ky),(fx,fy-1)],1.35); I([(fx-.8,fy-.6),(fx+4.5,fy+.2)],1.3)
    def arm(side,pts,front):
        e,hn=pts; sx=(8 if not big else 11)*side; ex=e[0]+(W-1)*9*side; hx=hn[0]+(W-1)*9*side
        I([(sx,-54),(ex,e[1]),(hx,hn[1])],1.15); I([(sx+.6*side,-51.5),(ex-1.2*side,e[1]+.4),(hx,hn[1])],.75)
        dx,dy=hx-ex,hn[1]-e[1]; L=math.hypot(dx,dy)or 1; dx/=L;dy/=L
        for a in(-.7,0,.7): I([(hx,hn[1]),(hx+3.6*(dx*math.cos(a)-dy*math.sin(a)),hn[1]+3.6*(dx*math.sin(a)+dy*math.cos(a)))],.85)
    arm(-1,o['la'],0)
    # torso and shorts
    if big: t=[(-9,-57),(-17,-44),(-19,-33),(19,-33),(17,-44),(9,-57)]
    else:   t=[(-7,-57),(-9,-45),(-10.5,-33),(10.5,-33),(9,-45),(7,-57)]
    s.fill(P(t)); I(t[:3]); I(t[3:]); b=t[3][0]
    sh=[(-b,-34),(-b+.6,-21),(-.6,-21.5),(0,-26),(.8,-21.5),(b-.6,-21),(b,-34)]
    s.fill(P(sh)); I([(-b,-34),(-b+.4,-27),(-b+.8,-21)]); I([(b,-34),(b-.4,-27),(b-.8,-21)]); I([(-b+.4,-21),(-4,-20.6),(-.6,-21.4)]); I([(.6,-21.4),(4,-20.6),(b-.4,-21)]); I([(0,-21.5),(.2,-28)],1.1)
    I([(-b-2.5,-33.2),(0,-34),(b+2.2,-34.8)],.95)
    if big:     # bow tie + buttons
        for q in(-1,1):
            s.fill(P([(0,-52.5),(7*q,-56),(7*q,-49)]),INK); I([(0,-52.5),(7*q,-56),(7*q,-49),(0,-52.5)],.9,curve=False)
        for yy in(-45,-39): I([(0,yy),(.4,yy+.3)],1.5,taper=1)
    elif kind=='hakam':
        for q in(-5.5,-1.8,1.9,5.6): I([(q*.8,-56),(q*1.1,-35)],1.7)
    elif kind=='qiz':
        I([(-6,-55),(0,-50),(6,-55)],1); 
        for yy in(-46,-40): I([(0,yy),(.4,yy+.3)],1.4,taper=1)
        s.fill(P([(-b,-35),(b,-35),(b+6,-19),(-b-6,-19)]),INK); I([(-b,-35),(-b-6,-19),(b+6,-19),(b,-35)],.9,curve=False)
    else:       # striped scribble tie
        I([(-2.6,-56),(2.4,-55.6)],1.2); I([(0,-55),(-1.8,-46),(.2,-39.5)],1); I([(.3,-55),(2.4,-46),(.4,-39.5)],1)
        for yy in(-52,-49,-46,-43): I([(-1.3,yy+1.2),(1.6,yy-.6)],1.05)
    # head
    if big: hd=[(-14,-2),(-21,-9),(-20,-21),(-14,-32),(0,-37),(14,-32),(20,-21),(21,-9),(14,-2),(0,1)]
    else: hd=[(20*math.cos(a*math.pi/5+1.9),-19+19.5*math.sin(a*math.pi/5+1.9)) for a in range(10)]
    s.fill([H(*q) for q in smooth(hd)]); J(hd+[hd[0],(hd[1][0]*.97,hd[1][1]*.99)],1.05,taper=.5)
    if big:     # scribbled flat cap
        c=smooth([(-19,-27),(-17,-37),(-4,-43),(12,-41),(19,-34),(20,-28),(0,-31)]); s.fill([H(*q) for q in c],INK)
        J([(-19,-27),(0,-31),(19,-28),(31,-25)],1.9); 
        for a in range(5): J([(-15+a*7,-30),(-12+a*6,-41-(a in(1,2,3))*2.5)],1.1)
    elif kind=='hakam':
        for q in(-1,1): J([(19*q,-26),(22*q,-20),(20*q,-14)],2.6); J([(17*q,-29),(22.5*q,-24)],1.6)
        J([(-4,-37),(0,-42),(4,-39)],.8)
    elif kind=='qiz':
        for q in(-1,1):
            c=smooth([(17*q,-28),(25*q,-37),(34*q,-28),(33*q,-10),(27*q,-2),(24*q,-14)]); s.fill([H(*z) for z in c],INK); J([(16*q,-29),(21*q,-31)],3)
        c=smooth([(-19.5,-24),(-15,-37),(0,-42),(15,-37),(19.5,-24),(9,-33),(-2,-30)]); s.fill([H(*z) for z in c],INK); J([(-19.5,-24),(-2,-30),(9,-33),(19.5,-24)],1.2)
    else:       # three loose locks, combed one way
        J([(-9,-35),(-3,-41),(3,-37),(8,-45)],1.5); J([(-5,-35),(2,-42),(6,-37),(14,-42)],1.6); J([(-1,-36),(6,-39),(9,-33),(15,-37)],1.4); J([(-7,-36),(5,-37)],2)
    lx,ly=o['look']; f=2.5+lx*3.5; ey=-22+ly*3
    for q in(-1,1):
        ex=f+q*7.6
        if o['blink']: J([(ex-3,ey+1),(ex,ey-1.2),(ex+3,ey+1)])
        else: J([(ex,ey-1.2),(ex+.2,ey+1.2)],2 if not big else 1.75,taper=1)
        br=o['brow'] or('unib' if big else None)
        if br:
            z={'angry':2.6,'unib':.9,'sad':-2.6}[br]
            J([(ex-5*q,ey-5.2+z*.6),(ex,ey-6.6),(ex+5*q,ey-6.6-z)],1.9 if big else 1.2)
    m=o['mouth']; my=-10+ly*2
    G=lambda p,k=1.1,**z:J([(f+a,my+b) for a,b in p],k,**z)
    if m=='smile': G([(-12,-3),(-6,3.4),(2,4.4),(9,1),(12.5,-5)])
    elif m=='grin': G([(-9,2.6),(0,3.2),(8,.6),(12,-4)],1.2); G([(3,2.6),(4,5.4),(6.4,4.6),(6.6,1.6)],.7,curve=False)
    elif m=='flat': G([(-7,1),(0,.4),(8,1.4)])
    elif m=='sad': G([(-8,4),(-2,-.6),(4,-.4),(9,4)])
    elif m=='o': s.fill([H(f+3.6*math.cos(a*.4),my+5*math.sin(a*.4)) for a in range(16)],INK)
    else:
        if m=='teeth': q=[(-11,-4),(-1,-3),(8,-5),(7.5,3.6),(-1,5.5),(-10,4)]; s.fill([H(f+a,my+b) for a,b in q]); G(q+q[:1],.9,curve=False); G([(-10,.4),(-1,1.2),(7.5,-.4)],.6); [G([(a,-3.4),(a,4.6)],.55) for a in(-6.3,-1.5,3.4)]
        else: q=smooth([(-11,-5),(0,-3.6),(12,-6),(8,4.5),(0,7.2),(-7,4.5)]); s.fill([H(f+a,my+b) for a,b in q],INK); s.fill([H(f+.5+4.4*math.cos(a*.4),my+4.4+1.9*math.sin(a*.4)) for a in range(16)],(232,84,96))
    if kind=='hakam': J([(f-9,my-3.5),(f-4,my-6.5),(f,my-4.5),(f+4,my-6.5),(f+9,my-3.5)],2.3)
    arm(1,o['ra'],1)
    qx=lambda p,q:T(p[1][0]+(W-1)*9*q,p[1][1])
    return qx(o['la'],-1),qx(o['ra'],1),H(f,-22)
