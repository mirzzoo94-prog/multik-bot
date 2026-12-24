"""Drawing helpers: text, flags, balls, crowds, the stadium inside and outside, drone view."""
import os
from .kamera import *
from .odam import odam
S,FPS=1.5,24
cl=lambda v:max(0,min(1,v))
def e(t,a,b): v=cl((t-a)/(b-a)); return v*v*(3-2*v)
def back(t,a,b): v=cl((t-a)/(b-a))-1; return 1+2.7*v**3+1.7*v*v
mix=lambda a,b,k:a+(b-a)*k
F=ImageFont.truetype(os.path.join(os.path.dirname(__file__),'Fredoka.ttf'),100)
RED,YEL=(225,50,70),(255,205,40)
def yur(f,am=1):
    def L(p): x=12*am*math.sin(p); y=-7*max(0,math.cos(p))*am; return ((x*.5+3,-12+y*.5),(x,y))
    a,b=L(f),L(f+math.pi); return dict(ll=((a[0][0]-4,a[0][1]),(a[1][0]-4,a[1][1])),rl=((b[0][0]+4,b[0][1]),(b[1][0]+4,b[1][1])),lift=2*abs(math.sin(f)))
def yoz(K,txt,x,y,size,c,k=1,ang=0):
    px=max(8,int(size*k*K.k)); f=F.font_variant(size=px); f.set_variation_by_axes([700]); X,Y=K.pt(x,y)
    im=Image.new('L',(int(px*len(txt)*.8)+40,int(px*1.7)),0); m=ImageDraw.Draw(im); C=(im.width/2,im.height/2); w=max(3,px//9)
    m.text(C,txt,font=f,fill=255,anchor='mm',stroke_width=w); a=im.rotate(ang,expand=True,resample=Image.BILINEAR)
    im.paste(0,(0,0,*im.size)); m.text(C,txt,font=f,fill=255,anchor='mm'); b=im.rotate(ang,expand=True,resample=Image.BILINEAR)
    o=(int(X-a.width/2),int(Y-a.height/2)); K.img.paste(INK,o,a); K.img.paste(c,o,b)
KO,QI=(40,110,235),(230,45,60)      # blue side, red side
G=18
def bayroq(K,x,y,L,c,t,q=1,sad=0,w=4):
    K.ink([(x,y),(x+3,y-L)],w,curve=False,taper=1,wob=0); a=L*.62*q; h=L*.4; n=7; top=[];bot=[]
    for i in range(n+1):
        u=i/n; wv=math.sin(t*9-u*5+x)*h*.13*u*(1-sad); X=x+3+a*u*(1-.75*sad); Y=y-L+wv+sad*u*L*.45
        top.append((X,Y)); bot.append((X-sad*a*.1*u,Y+h))
    K.fill(top+bot[::-1],c); m=[((p[0]+z[0])/2,p[1]*.36+z[1]*.64) for p,z in zip(top,bot)]; m2=[(p[0]*.64+z[0]*.36,p[1]*.64+z[1]*.36) for p,z in zip(top,bot)]
    K.fill(m2+m[::-1],WHITE); K.ink(top+bot[::-1]+top[:1],w*.7,curve=False,wob=0)
    if sad>.6: return
    cx,cy=(m[3][0]+m2[4][0])/2,(m[3][1]+m2[4][1])/2; g=h*.27; K.oval(cx,cy,g+w*.5,g+w*.5,INK); K.oval(cx,cy,g,g,WHITE)
    for e_ in(-.35,.35): K.oval(cx+e_*g,cy-.15*g,.13*g,.17*g,INK)
def top_(K,x,y,r,a=0,sx=1,sy=1):
    P=lambda u,v:(x+u*r*sx,y+v*r*sy)
    K.fill([P(1.09*math.cos(i*.1963),1.09*math.sin(i*.1963)) for i in range(32)],INK); K.fill([P(math.cos(i*.1963),math.sin(i*.1963)) for i in range(32)])
    pen=[(.34*math.cos(a+i*1.2566),.34*math.sin(a+i*1.2566)) for i in range(5)]; K.fill([P(*p) for p in pen],INK)
    for i in range(5):
        g=a+i*1.2566; K.ink([P(.34*math.cos(g),.34*math.sin(g)),P(.7*math.cos(g),.7*math.sin(g))],r*.07,wob=0,taper=1)
        K.fill([P(.68*math.cos(g),.68*math.sin(g))]+[P(math.cos(g+d),math.sin(g+d)) for d in(-.33,-.15,.15,.33)],INK)
def chang(K,x,y,k,n=9,R=150):
    r=random.Random(n)
    P=[(x+R*k**.45*math.cos(i*6.283/n+r.uniform(-.2,.2))*r.uniform(.6,1),y+R*.42*k**.45*math.sin(i*6.283/n)*r.uniform(.5,1)-30*k,(R*.36*r.uniform(.7,1.2))*(1-k)**.8) for i in range(n+4)]
    if 0<k<1:
        for a,b,z in P: K.oval(a,b,z+5,z+5,INK)
        for a,b,z in P: K.oval(a,b,z,z,WHITE)
def tekis(K,x,y,r,a=0):              # burst ball: a limp skin
    c,s_=math.cos(a),math.sin(a); P=lambda u,v:(x+(u*c-v*s_)*r,y+(u*s_+v*c)*r)
    q=smooth([(-1.25,.1),(-.9,-.22),(-.35,-.1),(0,-.42),(.3,-.12),(.85,-.3),(1.2,.05),(.7,.22),(0,.16),(-.7,.25)],True,5); q=[P(*p) for p in q]
    K.fill(q); K.fill([P(*p) for p in((-.3,-.08),(0,-.36),(.28,-.08),(.1,.08),(-.15,.08))],INK); K.fill([P(*p) for p in((-1.15,.08),(-.85,-.17),(-.7,.1))],INK); K.fill([P(*p) for p in((1.1,.05),(.83,-.22),(.68,.08))],INK); K.ink(q+q[:1],r*.1,curve=False,wob=0)
MO=dict(x='xursand',o='hayron',s='hafa')
def stadion(K,t,L='x',Rr='x',en=1.,hisob='0:0',pitch=True,board=True):
    d=K.d; img=K.img; K.par=.12; Y0=K.pt(0,-1300)[1]; Y1=K.pt(0,0)[1]; A_,C=(25,60,150),(150,225,245)
    st=Image.new('RGB',(1,32)); [st.putpixel((0,i),tuple(int(A_[j]+(C[j]-A_[j])*i/31) for j in range(3))) for i in range(32)]
    img.paste(A_,(0,0,*img.size)); img.paste(st.resize((img.width,max(2,int(Y1-Y0))),Image.BILINEAR),(0,int(Y0)))
    K.par=.25
    for x,y,q in((-300,-900,1.2),(160,-1010,.9),(480,-820,1.2)):
        for a,b,r in((-60,8,34),(-15,-12,48),(38,0,42),(78,12,26)): K.oval(x+a*q+t*5,y+b*q,r*q,r*q*.7,WHITE)
    K.par=.5
    for x in(-560,560):
        K.ink([(x,-300),(x,-1130)],16,c=(50,55,90),curve=False,wob=0,taper=1); K.fill([(x-95,-1200),(x+95,-1200),(x+95,-1090),(x-95,-1090)],(50,55,90))
        for i in range(8): K.oval(x-70+i%4*47,-1172+i//4*54,18,18,(255,250,200))
    K.par=.62; rows=9; vis=(K.pt(0,0)[0]); k=K.k; w=img.width; h=img.height
    K.fill([(-1500,-40),(0,-40),(0,-760),(-1500,-760)],(30,75,175)); K.fill([(0,-40),(1500,-40),(1500,-760),(0,-760)],(175,30,55))
    for i in range(rows): 
        y=-66-i*76; K.fill([(-1500,y),(0,y),(0,y+9),(-1500,y+9)],(70,130,225)); K.fill([(0,y),(1500,y),(1500,y+9),(0,y+9)],(225,80,95))
    r=23
    for i in range(rows-1,-1,-1):
        for j in range(-24,24):
            x=j*62+(31 if i%2 else 8)+7*math.sin(j*7+i*3); hh=(j*37+i*101)%97/97; left=x<0; m=L if left else Rr
            q=(en(x) if callable(en) else en)*(1 if m=='x' else .12); y=-112-i*76-abs(math.sin(t*(7+2*hh)+hh*20))*20*q; X,Y=K.pt(x,y); R=r*k
            if X<-2*R or X>w+2*R or Y<-3*R or Y>h+3*R: continue
            c=KO if left else QI; lw=max(1,int(3*k)); W2=max(1,int(5*k))
            if m=='x' and hh>.35:
                s_=5*math.sin(t*10+hh*9)*k
                for e_ in(-1,1): d.line((X+e_*.6*R,Y+1.5*R,X+e_*1.45*R+s_,Y-1.1*R),fill=INK,width=W2)
            d.ellipse((X-.95*R,Y+.75*R,X+.95*R,Y+3.2*R),fill=WHITE,outline=INK,width=lw); d.rectangle((X-.62*R,Y+.85*R,X+.62*R,Y+1.25*R),fill=c)
            d.ellipse((X-R,Y-R,X+R,Y+R),fill=WHITE,outline=INK,width=lw)
            if hh<.3: d.chord((X-R,Y-1.05*R,X+R,Y+.9*R),185,355,fill=INK if hh<.18 else c)
            elif hh<.65: 
                for e_ in(-.4,0,.4): d.line((X+e_*R,Y-.85*R,X+e_*1.3*R,Y-1.4*R),fill=INK,width=lw)
            for e_ in(-.36,.36): d.ellipse((X+e_*R-.12*R,Y-.32*R,X+e_*R+.12*R,Y-.02*R),fill=INK)
            if m=='x': d.chord((X-.45*R,Y-.15*R,X+.45*R,Y+.68*R),0,180,fill=INK)
            elif m=='o': d.ellipse((X-.18*R,Y+.2*R,X+.18*R,Y+.62*R),fill=INK)
            else: d.arc((X-.4*R,Y+.28*R,X+.4*R,Y+.9*R),200,340,fill=INK,width=lw)
    for j,(x,i) in enumerate(((-820,2),(-610,5),(-440,1),(-300,4),(-150,2),(140,3),(290,1),(430,5),(600,2),(830,4))):
        m=L if x<0 else Rr; bayroq(K,x+12*math.sin(t*3+j)*(m=='x'),-90-i*76,190,KO if x<0 else QI,t,1 if x<0 else -1,0 if m=='x' else .95 if m=='s' else .5)
    K.fill([(-1500,-800),(1500,-800),(1500,-740),(-1500,-740)],(235,240,250)); K.fill([(-1500,-745),(1500,-745),(1500,-735),(-1500,-735)],(60,65,110))
    img.paste((22,24,80),(0,0),Image.new('L',img.size,105 if pitch=='x' else 92))
    if board: tablo(K,0,-905,hisob)
    K.par=.9
    for i in range(-8,9): K.fill([(i*220,-72),(i*220+220,-72),(i*220+220,-8),(i*220,-8)],[(255,205,50),(20,150,140),(250,250,250),(150,80,210)][i%4]); K.ink([(i*220+50,-40),(i*220+90,-52),(i*220+130,-30),(i*220+170,-44)],7,wob=0)
    K.par=1
    if pitch: maydon(K)
def tablo(K,x,y,s_,q=1):
    K.fill([(x-175*q,y-85*q),(x+175*q,y-85*q),(x+175*q,y+85*q),(x-175*q,y+85*q)],INK); K.fill([(x-162*q,y-72*q),(x+162*q,y-72*q),(x+162*q,y+72*q),(x-162*q,y+72*q)],(35,40,75))
    K.fill([(x-150*q,y-52*q),(x-108*q,y-52*q),(x-108*q,y+52*q),(x-150*q,y+52*q)],KO); K.fill([(x+150*q,y-52*q),(x+108*q,y-52*q),(x+108*q,y+52*q),(x+150*q,y+52*q)],QI); yoz(K,s_,x,y,95*q,YEL)
def maydon(K):
    K.fill([(-4000,-14),(4000,-14),(4000,1200),(-4000,1200)],(60,180,85))
    for i in range(-14,14,2): K.fill([(i*170,-14),(i*170+170,-14),(i*170+40,1200),(i*170-250,1200)],(85,200,100))
    K.fill([(-4000,-2),(4000,-2),(4000,8),(-4000,8)],WHITE); K.fill([(-5,3),(5,3),(-50,900),(-75,900)],WHITE)
def muxlis(K,x,y,r,c,n,m,t,arms=True,sd=0):     # close-up fan
    rr=random.Random(n); b=abs(math.sin(t*8+n*1.7))*r*.45*(m=='x'); y-=b; K.r.seed(n*31+sd)
    if arms and m=='x':
        for q in(-1,1): K.ink([(x+q*r*.7,y+1.7*r),(x+q*r*1.5,y+.7*r),(x+q*r*(1.35+.15*math.sin(t*11+n)),y-r*.9)],r*.15); hx,hy=x+q*r*1.35,y-r*.95; [K.ink([(hx,hy),(hx+a*r*.3,hy-r*.3)],r*.1) for a in(-.6,.1,.8)]
    bd=smooth([(-.6,.8),(-1.05,1.7),(-1.1,3.6),(1.1,3.6),(1.05,1.7),(.6,.8)],True,5); bd=[(x+u*r,y+v*r) for u,v in bd]; K.fill(bd); K.ink(bd+bd[:1],r*.1,curve=False,wob=0)
    K.fill([(x-.75*r,y+.8*r),(x+.75*r,y+.8*r),(x+.8*r,y+1.25*r),(x-.8*r,y+1.25*r)],c); K.fill([(x+.2*r,y+1.1*r),(x+.65*r,y+1.1*r),(x+.7*r,y+2.3*r),(x+.25*r,y+2.3*r)],c)
    for v in(1.45,1.8,2.15): K.fill([(x+.24*r,y+v*r),(x+.68*r,y+v*r),(x+.68*r,y+(v+.13)*r),(x+.24*r,y+(v+.13)*r)],WHITE)
    a=rr.uniform(.92,1.05); hd=[(x+r*a*math.cos(i*.628+1.9)+rr.uniform(-.04,.04)*r,y+r*math.sin(i*.628+1.9)) for i in range(10)]; K.fill(smooth(hd)); K.ink(hd+hd[:2],r*.1,taper=.6)
    h=n%5
    if h==0: [K.ink([(x+q*r*.35,y-.85*r),(x+q*r*.5,y-1.45*r)],r*.17) for q in(-2,-1,0,1,2)]
    elif h==1: K.fill([(x+1.02*r*math.cos(i*.21+3.3),y-.1*r+1.02*r*math.sin(i*.21+3.3)) for i in range(14)],c); K.ink([(x-1.05*r,y-.25*r),(x,y-.42*r),(x+1.05*r,y-.25*r)],r*.16)
    elif h==2: [K.oval(x+r*.95*math.cos(i*.45+3.3),y+r*.95*math.sin(i*.45+3.3),r*.3,r*.3,INK) for i in range(7)]
    elif h==3: K.ink([(x-.8*r,y-.6*r),(x,y-1.05*r),(x+.8*r,y-.6*r)],r*.35); [K.ink([(x+q*r*.95,y-.4*r),(x+q*r*1.35,y+.2*r),(x+q*r*1.2,y+.8*r)],r*.25) for q in(-1,1)]
    else: K.ink([(x-.1*r,y-r),(x+.15*r,y-1.4*r),(x+.4*r,y-1.2*r)],r*.09)
    for q in(-.36,.36):
        if m=='x' and n%3==0: K.ink([(x+(q-.15)*r,y-.1*r),(x+q*r,y-.28*r),(x+(q+.15)*r,y-.1*r)],r*.1)
        else: K.oval(x+q*r,y-.18*r,.1*r,.15*r,INK)
        if m!='s': K.fill([(x+q*1.5*r-.14*r,y+.1*r),(x+q*1.5*r+.14*r,y+.1*r),(x+q*1.5*r+.14*r,y+.24*r),(x+q*1.5*r-.14*r,y+.24*r)],c)
        else: K.ink([(x+(q-.17)*r,y-.45*r+.12*r*(q<0)),(x+(q+.17)*r,y-.45*r+.12*r*(q>0))],r*.09); f=(t*1.3+n*.3+q)%1; K.oval(x+q*r,y+(.05+.75*f)*r,.09*r,.14*r,(80,180,255))
    if m=='x': K.fill([(x+u*r,y+v*r) for u,v in smooth([(-.5,.18),(0,.25),(.5,.18),(.3,.68),(-.3,.68)],True,5)],INK); K.oval(x,y+.58*r,.2*r,.09*r,(232,84,96))
    elif m=='o': K.oval(x,y+.45*r,.17*r,.24*r,INK)
    else: K.ink([(x-.35*r,y+.62*r),(x,y+.38*r),(x+.35*r,y+.62*r)],r*.1)
def tribuna(K,t,c,m,sd,x0=0,n=5):
    K.d.rectangle((0,0,*K.img.size),fill=tuple(int(v*.72) for v in c))
    for i in range(-1,7): K.fill([(x0-900,i*170-560),(x0+900,i*170-560),(x0+900,i*170-545),(x0-900,i*170-545)],tuple(min(255,v+30) for v in c))
    q=1 if x0<=0 else -1; sad=0 if m=='x' else .95 if m=='s' else .5
    for i,(a,y) in enumerate(((-250,-190),(60,-260),(250,-150))): bayroq(K,x0+a,y,430,c,t+i,q,sad,7)
    for row in range(3):
        for i in range(n): muxlis(K,x0+(i-(n-1)/2)*165+(row%2)*70-30,-150+row*205,62+row*7,c,i*3+row*7+(11 if x0>0 else 0),m,t,row!=2 or i%2==0,sd)
def kichik(K,x,y,h,c,t,n=0,yur_=1,sad=0,flag=False,flip=1):      # tiny passer-by
    u=h/100; b=abs(math.sin(t*9+n))*4*u*yur_; f=math.sin(t*9+n)*12*u*yur_; y0=y; y-=b; w=max(3*u,1.6)
    if flag: bayroq(K,x+flip*16*u,y-30*u,120*u,c,t+n,flip,.95*sad,w)
    for q in(-1,1): K.ink([(x+q*5*u,y-26*u),(x+q*4*u+q*f,y0)],w*1.5,wob=0,taper=1,curve=False)
    K.oval(x,y-40*u,16*u,22*u,INK); K.oval(x,y-40*u,13*u,19*u,WHITE); hy=y-(76-7*sad)*u; hx=x+flip*4*sad*u
    K.oval(hx,hy,24*u,23*u,INK); K.oval(hx,hy,21*u,20*u,WHITE); K.fill([(x-13*u,y-57*u),(x+13*u,y-57*u),(x+13*u,y-50*u),(x-13*u,y-50*u)],c)
    if n%3==0: K.fill([(hx+22*u*math.cos(a*.3+3.3),hy+22*u*math.sin(a*.3+3.3)) for a in range(10)],INK if n%2 else c)
    else: [K.ink([(hx+q*6*u,hy-19*u),(hx+q*9*u,hy-31*u)],w,wob=0,curve=False) for q in(-1,0,1)]
    for q in(-1,1): K.oval(hx+(q*7+flip*4)*u,hy-2*u+4*sad*u,2.4*u,3.4*u,INK)
    K.ink([(hx+(flip*4-7)*u,hy+(8+4*sad)*u),(hx+flip*4*u,hy+(12-6*sad+4*sad)*u),(hx+(flip*4+7)*u,hy+(8+4*sad)*u)],w*.9,wob=0,taper=1)
def tashqari(K,t,sak=0,kech=0,jon=1):      # the arena from the outside; sak = jump height
    im=K.img; A1,C1=((40,120,220),(190,235,250)) if not kech else ((38,28,85),(255,140,100)); K.par=.1; Y0,Y1=K.pt(0,-1500)[1],K.pt(0,0)[1]
    st=Image.new('RGB',(1,32)); [st.putpixel((0,i),tuple(int(A1[j]+(C1[j]-A1[j])*(i/31)**1.3) for j in range(3))) for i in range(32)]; im.paste(A1,(0,0,*im.size)); im.paste(st.resize((im.width,max(2,int(Y1-Y0))),Image.BILINEAR),(0,int(Y0)))
    D=lambda c:tuple(int(v*(1-.42*kech)+(60 if i==2 else 30)*.42*kech) for i,v in enumerate(c))
    if kech: K.oval(-150,-330,95,95,(255,190,110))
    else: K.oval(230,-700,100,100,(255,225,120)); K.oval(230,-700,74,74,(255,246,190))
    K.par=.2
    for x,y,q in((-280,-760,1.3),(120,-900,1),(420,-640,1.2),(-560,-600,1)):
        for a,b,g in((-60,8,34),(-15,-12,48),(38,0,42),(78,12,26)): K.oval(x+a*q+t*7,y+b*q,g*q,g*q*.7,D(WHITE))
    K.par=.4; rr=random.Random(6)
    for i in range(-14,15):
        x=i*85; h_=rr.uniform(150,400); c=D(rr.choice([(120,150,220),(240,170,120),(150,205,200),(225,130,150),(250,215,140)])); K.fill([(x-38,0),(x-38,-h_),(x+38,-h_),(x+38,0)],c)
        for a in range(int(h_//46)): 
            for b in(-18,12): K.fill([(x+b,-h_+20+a*46),(x+b+13,-h_+20+a*46),(x+b+13,-h_+40+a*46),(x+b,-h_+40+a*46)],(255,235,150) if (a*3+b+i)%4==0 or kech and (a+i)%3 else D((90,100,160)))
    K.par=1; K.fill([(-6000,-30),(6000,-30),(6000,2500),(-6000,2500)],D((95,200,110)))
    K.fill([(-620,60),(620,60),(760,150),(-760,150)],D((225,215,200))); K.fill([(-95,60),(95,60),(420,1500),(-420,1500)],D((240,225,195)))
    # arena
    N=22; WD,HT=640,360; sy=-sak; k_=1+.10*sak/60
    P=lambda u,v:(u*WD*(1+.10*v)*(1-.03*(k_-1)*10),62+34*math.sqrt(max(0,1-u*u))+sy-v*HT*k_*(1-.13*u*u))
    K.oval(0,80,690,60,D((150,165,130)))
    # far rim with crowd
    for i in range(0 if kech else 60):
        u=-.93+i*.0316; x,y=P(u,1); jy=abs(math.sin(t*8+i*1.9))*14*jon; c=KO if u<0 else QI; y-=30*math.sqrt(1-u*u)+jy
        K.oval(x,y,15,15,INK); K.oval(x,y,11.5,11.5,D(WHITE)); K.fill([(x-10,y+12),(x+10,y+12),(x+10,y+30),(x-10,y+30)],D(c))
    for i,u in enumerate((-.8,-.55,-.3,.28,.52,.78)): x,y=P(u,1); bayroq(K,x,y-10,150,D(KO if u<0 else QI),t+i,1 if u<0 else -1,.95*(jon<.2),6)
    for i in range(N):
        a,b=-1+2*i/N,-1+2*(i+1)/N; c=D((KO if i<N/2 else QI) if i%2 else (245,245,250)); K.fill([P(a,0),P(b,0),P(b,1),P(a,1)],c)
        K.fill([P(a+.02,.42),P(b-.02,.42),P(b-.02,.7),P(a+.02,.7)],(255,225,120) if kech or i%3 else D((255,240,190)))
    for i in range(N+1): K.ink([P(-1+2*i/N,0),P(-1+2*i/N,1.04)],7,wob=0,taper=1,curve=False)
    for v,w in((0,8),(.36,6),(.76,6),(1,14)): K.ink([P(-1+q/10,v) for q in range(21)],w,wob=0,taper=1)
    for u in(-.9,-.45,.45,.9):
        x,y=P(u,1); K.ink([(x,y),(x*1.04,y-190)],13,wob=0,taper=1,curve=False); K.fill([(x*1.04-52,y-255),(x*1.04+52,y-255),(x*1.04+52,y-185),(x*1.04-52,y-185)],INK)
        for q in range(8): K.oval(x*1.04-37+q%4*25,y-236+q//4*32,10,10,(255,250,190) if kech<1 else (90,90,110))
    x,y=P(0,0); K.fill([(-88,y+4),(-88,y-150),(0,y-205),(88,y-150),(88,y+4)],INK); K.fill([(-70,y+4),(-70,y-138),(0,y-182),(70,y-138),(70,y+4)],(60,45,110)); 
    K.fill([(-215,y-272),(215,y-272),(215,y-198),(-215,y-198)],INK); yoz(K,'STADIUM',0,y-235,54,YEL)
    for x,q in((-900,1.5),(-760,1.1),(790,1.2),(930,1.6),(-1080,1.3),(1120,1.3)): K.fill([(x-9*q,110),(x-6*q,-60*q),(x+6*q,-60*q),(x+9*q,110)],D((95,60,75))); K.oval(x,-110*q,66*q,86*q,D((25,150,95))); K.oval(x-16*q,-130*q,30*q,40*q,D((60,185,120)))
    return P
def odam_tepa(K,x,y,r,kind,a,t=0,yur_=0):     # seen from straight above
    c,s_=math.cos(a),math.sin(a); P=lambda u,v:(x+(u*c-v*s_)*r,y+(u*s_+v*c)*r); K.oval(x+r*.5,y+r*.5,r*1.1,r*.9,(45,145,70)); w=r*.2
    f=math.sin(t*14)*.8*yur_
    for q in(-1,1): K.ink([P(0,q*.45),P(q*f+.2,q*.5)],w*1.7,wob=0,taper=1,curve=False); K.ink([P(0,q*.9),P(.55-q*f*.6,q*1.35)],w*1.2,wob=0,taper=1,curve=False)
    g=1.35 if kind=='vali' else 1.05
    K.fill([P(.55*math.cos(i*.4)*1.1,g*math.sin(i*.4)) for i in range(16)],INK); K.fill([P(.4*math.cos(i*.4),(g-.16)*math.sin(i*.4)) for i in range(16)],WHITE)
    if kind=='hakam': [K.ink([P(-.35,q),P(.35,q)],w,wob=0,taper=1,curve=False) for q in(-.8,.8)]
    K.fill([P(.86*math.cos(i*.4),.86*math.sin(i*.4)) for i in range(16)],INK); K.fill([P(.7*math.cos(i*.4),.7*math.sin(i*.4)) for i in range(16)],WHITE)
    if kind=='ali': [K.ink([P(-.5,q*.3),P(.15,q*.35),P(.6,q*.2-.15)],w*1.5,wob=0) for q in(-1.3,-.4,.5,1.3)]
    if kind=='vali': K.fill([P(.8*math.cos(i*.4),.8*math.sin(i*.4)) for i in range(16)],INK); K.fill([P(.4,-.62),P(1.35,-.45),P(1.35,.45),P(.4,.62)],INK)
def tepa(K,t,m='x',jon=1.):          # drone view of the whole ground
    d=K.d; K.par=1; d.rectangle((0,0,*K.img.size),fill=(200,195,185)); w,h=K.img.size
    PW,PH=330,560
    for g,c in((1.0,INK),(.985,None)):
        for hf,col in((-1,KO),(1,QI)):
            q=[(840*g*math.cos(a*.1571),hf*1120*g*math.sin(a*.1571)) for a in range(21)]; K.fill(q,c or tuple(int(v*.75) for v in col))
    n=0
    for ring in range(8):
        a_,b_=455+ring*48,685+ring*54; cnt=int(46+ring*6)
        for i in range(cnt):
            g=(i+.5*(ring%2))*6.2832/cnt; n+=1; j_=1+.18*jon*abs(math.sin(t*8+n*1.3)); x,y=a_*math.cos(g),b_*math.sin(g); X,Y=K.pt(x,y); R=16*K.k*j_
            if not(-R<X<w+R and -R<Y<h+R): continue
            d.ellipse((X-1.3*R,Y-R*.8,X+1.3*R,Y+R*.8),fill=KO if y<0 else QI); d.ellipse((X-R,Y-R,X+R,Y+R),fill=(225,225,235),outline=INK,width=max(1,int(3*K.k)))
            if n%3: d.pieslice((X-R,Y-R,X+R,Y+R),160,380,fill=INK)
    for hf in(-1,1):
        for i in(-1,1): bayroq(K,i*250,hf*760+90,170,KO if hf<0 else QI,t+i,-i,0 if m=='x' else .5)
    K.fill([(-PW-75,-PH-75),(PW+75,-PH-75),(PW+75,PH+75),(-PW-75,PH+75)],(255,205,50)); K.fill([(-PW-62,-PH-62),(PW+62,-PH-62),(PW+62,PH+62),(-PW-62,PH+62)],(70,190,90))
    for i in range(10): 
        if i%2: K.fill([(-PW-62,-PH+i*PH/5),(PW+62,-PH+i*PH/5),(PW+62,-PH+(i+1)*PH/5),(-PW-62,-PH+(i+1)*PH/5)],(90,210,108))
    L=lambda p:K.ink(p,7,c=WHITE,wob=0,taper=1,curve=False)
    L([(-PW,-PH),(PW,-PH),(PW,PH),(-PW,PH),(-PW,-PH)]); L([(-PW,0),(PW,0)]); L([(95*math.cos(i*.2094),95*math.sin(i*.2094)) for i in range(31)])
    for hf in(-1,1):
        L([(-165,hf*PH),(-165,hf*(PH-150)),(165,hf*(PH-150)),(165,hf*PH)]); L([(-75,hf*PH),(-75,hf*(PH-58)),(75,hf*(PH-58)),(75,hf*PH)])
        K.fill([(-62,hf*PH),(62,hf*PH),(62,hf*(PH+42)),(-62,hf*(PH+42))],(225,235,240)); K.ink([(-62,hf*PH),(-62,hf*(PH+42)),(62,hf*(PH+42)),(62,hf*PH)],6,wob=0,taper=1,curve=False)
        for q in range(-50,60,16): K.ink([(q,hf*PH),(q,hf*(PH+42))],2,wob=0,taper=1,curve=False)
def reklama(K,t):
    K.par=1; K.d.rectangle((0,0,*K.img.size),fill=(245,240,232)); K.par=.92
    for i in range(-7,8):
        for j in range(-9,3):
            x,y=i*128+(j%2)*64,j*104; c=[KO,QI,(20,150,140),(250,170,30),(150,80,210)][(i*2+j*3)%5]; q=(i*3+j*5)%4
            if q==0: K.oval(x,y,27,27,c); K.oval(x,y,15,15,(245,240,232))
            elif q==1: K.fill([(x+(30 if a%2 else 13)*math.cos(a*.628+.3),y+(30 if a%2 else 13)*math.sin(a*.628+.3)) for a in range(10)],c)
            elif q==2: K.fill([(x-42,y-16),(x+42,y-16),(x+42,y+16),(x-42,y+16)],c); K.fill([(x-32,y-4),(x+32,y-4),(x+32,y+4),(x-32,y+4)],WHITE)
            else: K.ink([(x-38,y+8),(x-14,y-14),(x+10,y+12),(x+38,y-12)],11,c=c,wob=0,taper=.8)
    K.par=1; K.fill([(-2000,14),(2000,14),(2000,1500),(-2000,1500)],(70,80,150)); K.fill([(-2000,2),(2000,2),(2000,16),(-2000,16)],(45,50,105))
def mikrofon(K,x,y,sh=0):            # a reporter's hand from the right edge
    y+=sh; a=[(x+420,y+150),(x+210,y+118),(x+42,y+52)]; K.ink(a,58,taper=1,wob=0); K.ink(a,47,c=WHITE,taper=1,wob=0); K.ink([(x+120,y+62),(x+98,y+112)],7,wob=0)
    K.ink([(x+40,y+70),(x+4,y+4)],22,wob=0,taper=1,curve=False); K.fill([(x-8,y+22),(x+34,y+4),(x+52,y+44),(x+10,y+62)],YEL); K.ink([(x-8,y+22),(x+34,y+4),(x+52,y+44),(x+10,y+62),(x-8,y+22)],5,curve=False,wob=0)
    K.oval(x-4,y-8,25,25,INK); K.oval(x-4,y-8,18,18,(110,115,140)); K.oval(x+46,y+62,27,25,INK); K.oval(x+46,y+62,21,19,WHITE); [K.ink([(x+30+i*9,y+48),(x+34+i*9,y+66)],4,wob=0) for i in range(3)]
