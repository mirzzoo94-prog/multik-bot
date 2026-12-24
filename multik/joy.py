"""Places. Each is drawn through the camera with parallax, so every zoom stays sharp."""
import math, random
from PIL import Image
from .kamera import INK, WHITE
from .chizma import KO, QI, YEL, S, G, mix, yoz, stadion, tashqari, reklama, tribuna, tepa, bayroq
VAQT={'day':((40,125,225),(195,236,250)),'sunset':((70,55,150),(255,165,115)),'night':((10,12,48),(52,60,135)),'storm':((45,50,75),(130,140,160))}
def osmon(K,v,t):
    A,C=VAQT.get(v,VAQT['day']); K.par=.1; Y0,Y1=K.pt(0,-1400)[1],K.pt(0,20)[1]; w,h=K.img.size
    st=Image.new('RGB',(1,32)); [st.putpixel((0,i),tuple(int(A[j]+(C[j]-A[j])*(i/31)**1.2) for j in range(3))) for i in range(32)]
    K.img.paste(A,(0,0,w,h)); K.img.paste(st.resize((w,max(2,int(Y1-Y0))),Image.BILINEAR),(0,int(Y0)))
    if Y1<h: K.d.rectangle((0,Y1-1,w,h),fill=C)
    if v=='night':
        r=random.Random(2); [K.oval(r.uniform(-900,900),r.uniform(-1300,-250),2.5+1.5*math.sin(t*3+i),2.5+1.5*math.sin(t*3+i),(255,250,210)) for i in range(70)]
        K.oval(200,-560,70,70,(255,248,215)); K.oval(228,-575,62,62,tuple(int(A[j]+(C[j]-A[j])*.55) for j in range(3)))
    elif v!='storm': K.oval(210,-560,96,96,(255,225,130)); K.oval(210,-560,70,70,(255,246,190))
    K.par=.2; c={'night':(80,88,160),'storm':(85,90,112),'sunset':(255,215,200)}.get(v,WHITE)
    for x,y,q in((-300,-640,1.2),(90,-770,.9),(470,-560,1.3),(-700,-520,1),(850,-690,1.1)):
        for a,b,g in((-60,8,34),(-15,-12,48),(38,0,42),(78,12,26)): K.oval(x+a*q+t*7,y+b*q,g*q,g*q*.7,c)
def yer(K,c,c2=None,y=-20):
    K.par=1; K.fill([(-6000,y),(6000,y),(6000,3000),(-6000,3000)],c)
    if c2: K.fill([(-6000,-6),(6000,-6),(6000,95),(-6000,95)],c2)
def daraxt(K,x,q,c=(25,150,95),y=30):
    K.fill([(x-9*q,y),(x-6*q,-120*q),(x+6*q,-120*q),(x+9*q,y)],(110,70,60)); K.oval(x,-170*q,64*q,84*q,c); K.oval(x-16*q,-192*q,28*q,38*q,tuple(min(255,v+32) for v in c))
def archa(K,x,q,c=(25,110,90),snow=False):
    K.fill([(x-7*q,30),(x+7*q,30),(x+7*q,-50*q),(x-7*q,-50*q)],(95,60,50))
    for i in range(3): y=-40*q-i*62*q; w=(78-i*18)*q; K.fill([(x-w,y),(x,y-100*q),(x+w,y)],c); snow and K.fill([(x-w*.45,y-55*q),(x,y-100*q),(x+w*.45,y-55*q)],WHITE)
def uylar(K,n=(255,200,80)):
    K.par=.4; r=random.Random(6)
    for i in range(-14,15):
        x=i*85; h=r.uniform(170,460); c=r.choice([(120,150,220),(240,170,120),(150,205,200),(225,130,150),(250,215,140)]); K.fill([(x-38,20),(x-38,-h),(x+38,-h),(x+38,20)],c)
        for a in range(int(h//46)):
            for b in(-20,8): K.fill([(x+b,-h+18+a*46),(x+b+14,-h+18+a*46),(x+b+14,-h+40+a*46),(x+b,-h+40+a*46)],(255,235,150) if (a*3+b+i)%3==0 else (90,100,160))
def street(K,t,v):
    uylar(K); K.par=.7
    for i,(x,q,c,rf) in enumerate(((-760,1.1,(120,205,200),(60,70,130)),(-420,1.25,(255,200,80),(60,140,170)),(-90,1.05,(250,150,150),(120,60,120)),(260,1.3,(255,235,205),(210,60,80)),(610,1.1,(130,200,150),(90,60,120)),(930,1.2,(255,170,110),(60,110,170)))):
        K.fill([(x-120*q,30),(x-120*q,-250*q),(x+120*q,-250*q),(x+120*q,30)],c); K.fill([(x-138*q,-246*q),(x,-350*q),(x+138*q,-246*q)],rf)
        for e in(-62,62): K.fill([(x+e*q-30*q,-215*q),(x+e*q+30*q,-215*q),(x+e*q+30*q,-150*q),(x+e*q-30*q,-150*q)],(255,240,170) if v=='night' else (120,200,230))
        K.fill([(x-26*q,30),(x-26*q,-100*q),(x+26*q,-100*q),(x+26*q,30)],(120,75,60)); [K.fill([(x+(-110+j*44)*q,-128*q),(x+(-66+j*44)*q,-128*q),(x+(-70+j*44)*q,-104*q),(x+(-106+j*44)*q,-104*q)],rf if j%2 else WHITE) for j in range(5)] if i%2 else 0
    yer(K,(215,205,200),y=-26); K.fill([(-6000,88),(6000,88),(6000,3000),(-6000,3000)],(88,92,115)); K.fill([(-6000,78),(6000,78),(6000,92),(-6000,92)],(170,160,160))
    for i in range(-14,15): K.fill([(i*220,250),(i*220+110,250),(i*220+95,272),(i*220-15,272)],WHITE); K.par=1
def tepalar(K,c1,c2):
    K.par=.4; [K.oval(x,40,a,b,c1) for x,a,b in((-560,420,330),(220,500,390),(850,400,300))]; K.par=.62; [K.oval(x,50,a,b,c2) for x,a,b in((-420,380,210),(160,350,150),(660,420,220))]
def park(K,t,v):
    tepalar(K,(120,190,160),(90,205,130)); K.par=.8; [daraxt(K,x,q,c) for x,q,c in((-700,1.4,(25,150,95)),(-330,1.1,(50,175,100)),(30,.9,(240,140,60)),(330,1.3,(25,150,95)),(640,1.1,(235,90,110)),(980,1.4,(50,175,100)))]
    yer(K,(105,205,100),(248,215,140)); r=random.Random(3)
    for _ in range(70):
        x=r.uniform(-1300,1300); y=r.uniform(130,460); c=r.choice([(255,90,110),(255,235,110),(170,95,230),WHITE]); [K.oval(x+6*math.cos(a*1.257),y+6*math.sin(a*1.257),4.5,4.5,c) for a in range(5)]; K.oval(x,y,3.5,3.5,(255,190,40))
def beach(K,t,v):
    K.par=.5; K.fill([(-4000,-190),(4000,-190),(4000,300),(-4000,300)],(40,150,205)); [K.ink([(x+20*math.sin(t+i),y),(x+45+20*math.sin(t+i),y-7),(x+90+20*math.sin(t+i),y)],5,c=(190,235,250),wob=0) for i,(x,y) in enumerate(((-520,-150),(-180,-110),(120,-160),(420,-120),(700,-90),(-760,-80)))]
    yer(K,(250,222,150),y=-34); K.fill([(x,-40+7*math.sin(x*.02+t*2)) for x in range(-2400,2500,80)]+[(2400,-14),(-2400,-14)],WHITE)
    for x,q in((-420,1.2),(560,1.4)):
        K.ink([(x,40),(x+20*q,-150*q),(x+60*q,-300*q)],26*q,c=(150,100,65),wob=0,taper=.8); [K.ink([(x+60*q,-300*q),(x+(60+90*math.cos(a))*q,(-330+60*math.sin(a))*q),(x+(60+165*math.cos(a))*q,(-270+90*math.sin(a))*q)],24*q,c=(35,160,95),wob=0,taper=.2) for a in(-2.9,-2.2,-1.2,-.4,.3,3.0)]
    r=random.Random(5); [K.oval(r.uniform(-1200,1200),r.uniform(120,460),7,5,r.choice([(255,150,130),(230,190,110),WHITE])) for _ in range(40)]
def forest(K,t,v):
    K.par=.4; r=random.Random(4); [K.fill([(x-16,60),(x-12,-900),(x+12,-900),(x+16,60)],(60,125,115)) for x in range(-1200,1250,90)]; K.par=.62; [archa(K,x,r.uniform(1.5,2.1),(30,125,100)) for x in range(-1100,1150,190)]; K.par=.85; [daraxt(K,x,r.uniform(1.5,2),r.choice([(25,150,95),(50,175,100),(20,125,90)])) for x in(-820,-440,480,860)]
    yer(K,(75,165,95),(120,190,105)); [(K.fill([(x-8,y),(x+8,y),(x+8,y-24),(x-8,y-24)],(250,235,210)),K.oval(x,y-28,24,15,(230,60,70)),K.oval(x-8,y-32,4,3,WHITE),K.oval(x+9,y-28,4,3,WHITE)) for x,y in((-380,190),(300,260),(90,400),(-150,380),(620,180))]
def desert(K,t,v):
    K.par=.45; [K.oval(x,60,a,b,(240,180,100)) for x,a,b in((-500,460,240),(300,560,300),(950,420,220))]; K.par=.7; [K.oval(x,60,a,b,(248,200,120)) for x,a,b in((-200,420,130),(560,460,170))]; K.par=.85
    for x,q in((-480,1.2),(430,1.5),(900,1)): [K.ink(p,34*q,c=(50,150,90),wob=0,taper=1) for p in([(x,40),(x,-190*q)],[(x,-70*q),(x-60*q,-80*q),(x-62*q,-140*q)],[(x,-100*q),(x+58*q,-108*q),(x+60*q,-165*q)])]
    yer(K,(250,212,135)); r=random.Random(5); [K.ink([(x,y),(x+50,y-8),(x+100,y)],4,c=(228,180,100),wob=0) for x,y in((r.uniform(-1200,1200),r.uniform(60,460)) for _ in range(26))]
def snow(K,t,v):
    tepalar(K,(175,205,235),(215,232,248)); K.par=.8; [archa(K,x,q,(35,125,110),True) for x,q in((-650,1.6),(-330,1.2),(340,1.5),(640,1.2),(980,1.7))]; yer(K,(242,248,255),(222,236,250))
def oyna(K,x,y,w,h,v):
    c=VAQT.get(v,VAQT['day'])[1]; K.fill([(x-w-10,y-h-10),(x+w+10,y-h-10),(x+w+10,y+h+10),(x-w-10,y+h+10)],WHITE); K.fill([(x-w,y-h),(x+w,y-h),(x+w,y+h),(x-w,y+h)],c); K.oval(x+w*.35,y-h*.35,w*.28,w*.28,(255,245,190)); K.ink([(x,y-h),(x,y+h)],7,c=WHITE,wob=0,taper=1); K.ink([(x-w,y),(x+w,y)],7,c=WHITE,wob=0,taper=1)
def ichki(K,w1,w2,f1,f2,kenglik=90):
    K.par=.85; K.fill([(-4000,-3000),(4000,-3000),(4000,30),(-4000,30)],w1); [K.fill([(i*kenglik*2,-3000),(i*kenglik*2+kenglik,-3000),(i*kenglik*2+kenglik,30),(i*kenglik*2,30)],w2) for i in range(-14,14)] if w2 else 0
    K.par=1; K.fill([(-6000,-24),(6000,-24),(6000,3000),(-6000,3000)],f1); K.fill([(-6000,-40),(6000,-40),(6000,-22),(-6000,-22)],f2)
def room(K,t,v):
    ichki(K,(255,190,120),(255,176,106),(150,100,150),(235,225,215),45); K.par=.85; oyna(K,-330,-330,95,115,v); oyna(K,560,-330,95,115,v); K.fill([(120,-470),(260,-470),(260,-330),(120,-330)],INK); K.fill([(130,-460),(250,-460),(250,-340),(130,-340)],(120,205,230)); K.oval(190,-395,30,36,WHITE)
    K.fill([(330,20),(350,20),(350,-240),(330,-240)],(110,70,60)); K.fill([(285,-240),(395,-240),(370,-330),(310,-330)],(255,225,110)); K.par=1; K.oval(0,130,430,75,(235,95,110)); K.oval(0,130,370,58,(250,205,110))
def school(K,t,v):
    ichki(K,(250,236,200),None,(205,160,110),(150,105,70)); K.par=.85; K.fill([(-330,-480),(330,-480),(330,-190),(-330,-190)],(140,90,60)); K.fill([(-314,-464),(314,-464),(314,-206),(-314,-206)],(35,115,90))
    yoz(K,'2+2=5',-150,-390,56,WHITE); K.ink([(60,-300),(120,-400),(180,-300),(60,-300)],6,c=WHITE,curve=False); K.ink([(-250,-270),(-180,-300),(-110,-260),(-40,-290)],5,c=(255,225,110)); oyna(K,560,-340,90,110,v); oyna(K,-560,-340,90,110,v); K.par=1
def shop(K,t,v):
    ichki(K,(185,225,235),None,(235,225,215),(90,120,160)); K.par=.85; r=random.Random(8)
    for y in(-520,-410,-300,-190,-80):
        K.fill([(-1200,y),(1200,y),(1200,y+14),(-1200,y+14)],(140,90,60))
        for i in range(-22,22): x=i*54; c=r.choice([QI,KO,YEL,(60,180,85),(150,80,210),(255,140,45)]); h=r.uniform(45,78); K.fill([(x-19,y),(x-19,y-h),(x+19,y-h),(x+19,y)],c) if r.random()<.6 else K.oval(x,y-24,22,24,c); K.fill([(x-12,y-30),(x+12,y-30),(x+12,y-16),(x-12,y-16)],WHITE)
    K.par=1
def office(K,t,v):
    uylar(K); K.par=.8; [K.fill([(x-14,-3000),(x+14,-3000),(x+14,30),(x-14,30)],(95,105,140)) for x in range(-1200,1300,300)]; K.fill([(-3000,-560),(3000,-560),(3000,-3000),(-3000,-3000)],(225,228,238)); K.fill([(-3000,-110),(3000,-110),(3000,40),(-3000,40)],(225,228,238)); yer(K,(120,135,175)); K.fill([(-6000,-34),(6000,-34),(6000,-18),(-6000,-18)],(70,80,120))
def space(K,t,v):
    K.img.paste((16,12,48),(0,0,*K.img.size)); K.par=.1; r=random.Random(2); [K.oval(r.uniform(-900,900),r.uniform(-1500,200),2+r.random()*3,2+r.random()*3,r.choice([WHITE,(255,240,170),(170,200,255)])) for _ in range(120)]
    K.par=.2; K.oval(200,-620,130,130,(60,150,230)); K.oval(170,-650,50,36,(80,200,120)); K.oval(240,-580,44,30,(80,200,120)); K.oval(-330,-820,62,62,(240,150,90)); K.ink([(-440,-800),(-330,-800),(-220,-845)],12,c=(250,220,150),wob=0)
    K.par=.6; [K.oval(x,50,a,b,(140,140,170)) for x,a,b in((-450,400,130),(380,460,170))]; yer(K,(190,190,212)); [(K.oval(x,y,a,a*.3,(155,155,182)),K.oval(x,y+4,a*.8,a*.2,(140,140,168))) for x,y,a in((-360,90,80),(250,170,110),(-80,300,130),(600,80,70),(-700,240,120))]
def stage(K,t,v):
    ichki(K,(70,30,90),None,(150,95,65),(250,190,60)); K.par=.85; [K.fill([(x,-3000),(x+60,-3000),(x+70,30),(x-10,30)],(205,35,60) if i%2 else (165,20,50)) for i,x in enumerate(range(-1200,1200,60)) if abs(x+30)>260]; K.fill([(-3000,-3000),(3000,-3000),(3000,-640),(-3000,-640)],(205,35,60)); [K.oval(x,-640,66,46,(165,20,50)) for x in range(-1200,1300,130)]; K.par=1; K.oval(0,60,330,60,(250,215,130)); [K.oval(x,112,13,13,(255,240,160)) for x in range(-1000,1010,80)]
def ring(K,t,v):
    K.img.paste((28,22,60),(0,0,*K.img.size)); K.par=.6; r=random.Random(4)
    for j in range(8):
        for i in range(-22,23): x=i*58+(j%2)*28; y=-150-j*66-abs(math.sin(t*7+i*1.7+j))*9; K.oval(x,y,22,22,(75,70,125)); K.oval(x,y+38,26,26,(60,55,105))
    K.par=1; K.fill([(-520,-10),(520,-10),(640,220),(-640,220)],(225,232,245)); K.fill([(-640,220),(640,220),(640,330),(-640,330)],KO); K.fill([(-6000,330),(6000,330),(6000,3000),(-6000,3000)],(40,34,80))
    for x in(-500,500): K.fill([(x-13,0),(x+13,0),(x+13,-250),(x-13,-250)],QI if x<0 else KO)
    [K.ink([(-500,y),(500,y)],9,c=c,wob=0,taper=1) for y,c in((-230,QI),(-165,WHITE),(-100,KO))]
JOY=dict(street=street,park=park,beach=beach,forest=forest,desert=desert,snow=snow,room=room,school=school,shop=shop,office=office,space=space,stage=stage,ring=ring)
MAXSUS=['stadium','stadium_outside','interview']
YERRANG=dict(street=((215,205,200),(88,92,115)),park=((105,205,100),(248,215,140)),beach=((250,222,150),(40,150,205)),forest=((75,165,95),(25,125,90)),desert=((250,212,135),(235,185,105)),snow=((242,248,255),(215,230,248)),room=((235,95,110),(150,100,150)),school=((205,160,110),(185,140,95)),shop=((235,225,215),(210,200,190)),office=((120,135,175),(105,120,160)),space=((190,190,212),(155,155,182)),stage=((150,95,65),(205,35,60)),ring=((225,232,245),(40,110,235)),interview=((70,80,150),(55,65,130)),stadium_outside=((95,200,110),(225,215,200)))
def chiz_joy(K,nom,t,v='day',kayf='x',hisob='0:0'):
    """v: time of day; kayf: crowd mood x happy / o amazed / s sad."""
    if nom=='stadium':
        m=kayf if isinstance(kayf,(tuple,list)) else (kayf,kayf); stadion(K,t,m[0],m[1],1.2 if 'x' in m else .4,hisob)
    elif nom=='stadium_outside': tashqari(K,t,0,1 if v in('night','sunset') else 0,1)
    elif nom=='interview': reklama(K,t)
    else:
        if nom not in('space','ring','shop','school','stage','room'): osmon(K,v,t)
        JOY[nom](K,t,v)
        if v in('night','storm') and nom not in('space','ring','stage'): K.img.paste((14,16,62),(0,0),Image.new('L',K.img.size,95 if v=='night' else 60))
        elif v=='sunset' and nom not in('space','ring','stage','room','shop','school'): K.img.paste((255,110,70),(0,0),Image.new('L',K.img.size,38))
    K.par=1
def tepadan(K,nom,t):           # generic drone view
    if nom=='stadium': return tepa(K,t,'x',1)
    a,b=YERRANG.get(nom,YERRANG['park']); K.par=1; K.d.rectangle((0,0,*K.img.size),fill=a); r=random.Random(9)
    if nom in('street','beach'): K.fill([(300,-4000),(760,-4000),(760,4000),(300,4000)],b); [K.fill([(520,y),(540,y),(540,y+90),(520,y+90)],WHITE) for y in range(-2000,2000,180)]
    else: [K.oval(r.uniform(-900,900),r.uniform(-1300,1300),r.uniform(40,130),r.uniform(30,90),b) for _ in range(26)]
    if nom in('park','street','forest'):
        for i in range(34):
            x,y=r.uniform(-900,900),r.uniform(-1300,1300)
            if math.hypot(x,y)>330 and not(230<x<830 and nom=='street'): K.oval(x+14,y+16,66,62,tuple(int(v*.75) for v in a)); K.oval(x,y,62,60,(25,150,95)); K.oval(x-14,y-14,28,26,(60,185,120))
