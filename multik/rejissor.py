"""The director: turns one storyboard shot into frames. Poses, props in hands, camera, effects."""
import math, random
from PIL import Image, ImageDraw
from . import kamera
from .kamera import Kam, INK, WHITE, smooth
from .chizma import S, FPS, G, KO, QI, YEL, cl, e, back, mix, yur, yoz, chang, tribuna, odam_tepa, top_, mikrofon, kichik
from .odam import odam
from .joy import chiz_joy, tepadan
from .buyum import chiz, B, rang
KIM=dict(slim=('ali',300),cap=('vali',310),boss=('hakam',305),girl=('qiz',285))
sin=math.sin
KAYF={'happy':dict(mouth='smile'),'neutral':dict(mouth='flat'),'angry':dict(mouth='flat',brow='angry'),'furious':dict(mouth='teeth',brow='angry'),'sad':dict(mouth='sad',brow='sad'),
 'scared':dict(mouth='o',brow='sad'),'shocked':dict(mouth='o'),'smug':dict(mouth='grin',brow='angry'),'evil':dict(mouth='grin',brow='angry'),'love':dict(mouth='smile',blink=True),'excited':dict(mouth='open'),'tired':dict(mouth='flat',brow='sad'),'confused':dict(mouth='o',brow='sad')}
YON=dict(la=((-17,-47),(-9,-36)),ra=((17,-47),(9,-36))); OSIQ=dict(la=((-13,-44),(-12,-29)),ra=((13,-44),(12,-29))); HOLD=dict(ra=((15,-44),(21,-52)))
def harakat(a,t,d,n=0):
    """-> pose, dx (along facing), dy (up), extras"""
    p=cl(t/d); h=.42*d; w=t*15; D=dict
    if a=='talk': return D(mouth='open' if int(t*7+n)%3 else 'smile',tilt=.04*sin(t*5),ra=((17,-46),(20+2*sin(t*7),-50+5*sin(t*5)))),0,0,()
    if a=='shout': return D(mouth='open' if int(t*9)%2 else 'teeth',brow='angry',lean=.1,tilt=.05*sin(t*40),la=((-18,-52),(-24,-44)),ra=((17,-52),(24,-50))),0,0,('sweat',)
    if a in('walk','walk_in'):
        k=cl(t/(d*.7)) if a=='walk_in' else 1; go=k<1 or a=='walk'
        return D(**(yur(t*9,1.05) if go else {}),**(D(la=((-15,-46),(-14+6*sin(t*9),-31)),ra=((15,-46),(14+6*sin(t*9),-31))) if go else {})),(mix(-520,0,k) if a=='walk_in' else 120*(t-d/2)),0,()
    if a in('run','run_in','run_away','chase'):
        x=mix(-760,0,cl(t/(d*.5))) if a=='run_in' else 60+620*max(0,t-.15) if a=='run_away' else 150*(t-d/2); go=a!='run_in' or t<d*.5
        return D(lean=.17 if go else -.08*math.exp(-6*(t-d*.5)),**(D(la=((-17,-50),(-23,-44)),ra=((16,-46),(23,-54)),**yur(w,1.35)) if go else {})),x,0,('dust',) if go else ()
    if a=='sneak': return D(lean=.2,look=(.8*sin(t*3),0),la=((-12,-50),(4,-46)),ra=((12,-50),(20,-46)),**yur(t*5,.8)),70*(t-d/2),0,()
    if a=='jump': return D(la=((-19,-58),(-24,-72)),ra=((19,-58),(24,-72)),squash=1-.1*(abs(sin(t*6))<.15)),0,70*abs(sin(t*6)),()
    if a=='dance':
        q=sin(t*8); return D(tilt=.13*q,lean=.07*q,la=((-18,-52+6*q),(-24,-52-20*q)),ra=((18,-52-6*q),(24,-52+20*q)),ll=((-7,-13),(-9-4*q,-5*max(0,q))),rl=((7,-13),(9-4*q,-5*max(0,-q)))),0,9*abs(q),('notes',)
    if a=='laugh': return D(mouth='open',blink=True,tilt=-.12+.03*sin(t*24),la=((-15,-46),(-4,-38)),ra=((17,-50),(23,-44))),0,8*abs(sin(t*13)),()
    if a=='cry': return D(mouth='sad',brow='sad',blink=int(t*5)%2==0,tilt=.1+.03*sin(t*20),la=((-18,-52),(-14,-68)),ra=((18,-52),(14,-68))),0,0,('tears',)
    if a=='think': return D(tilt=.09,look=(.4,-1),ra=((15,-46),(9,-58)),la=((-15,-44),(4,-42))),0,0,('question',)
    if a=='idea': k=back(t,.25*d,.25*d+.2); return D(mouth='open' if k>.5 else 'flat',look=(0,-1),ra=((mix(15,19,k),-50),(mix(9,22,k),mix(-40,-84,k)))),0,12*sin(math.pi*cl((t-.25*d)/.3)),('bulb',) if k>.3 else ('question',)
    if a=='scared': return D(mouth='o',brow='sad',lean=-.1,tilt=.03*sin(t*55),la=((-20,-58),(-22,-73)),ra=((20,-58),(22,-73))),2*sin(t*60),0,('sweat',)
    if a=='shiver': return D(mouth='teeth',brow='sad',tilt=.03*sin(t*60),la=((-12,-46),(6,-44)),ra=((12,-46),(-6,-40))),3*sin(t*55),0,()
    if a=='shock': k=back(t,.1,.3); return D(mouth='o',lean=-.12*k,la=((-19,-54),(-24,-66)),ra=((19,-54),(24,-66))),-20*k,26*sin(math.pi*cl((t-.1)/.3)),('lines',)
    if a=='point': k=back(t,.15,.4); return D(lean=.06*k,ra=((mix(17,18,k),mix(-47,-51,k)),(mix(9,29,k),mix(-36,-51,k))),mouth='open' if int(t*7)%2 and t<d*.7 else 'flat'),0,0,()
    if a=='wave': return D(ra=((19,-56),(25+5*sin(t*12),-72))),0,0,()
    if a=='celebrate':
        j=.42*d; g=cl(t/j)
        if g<1: return D(mouth='open',blink=.3<g<.8,la=((-14,-60),(-9,-74)),ra=((14,-60),(9,-74)),_turn=int(g*6)%2),0,75*sin(math.pi*g),('swirl',)
        q=t-j; return D(mouth='open',brow='angry',tilt=-.15+.015*sin(t*40),squash=1-.22*math.exp(-9*q)*math.cos(q*26),la=((-20,-46),(-27,-31)),ra=((20,-46),(27,-31)),ll=((-13,-12),(-20,0)),rl=((13,-12),(20,0))),0,0,('ring',)
    if a=='sky_point': k=e(t,.1,.5); return D(tilt=-.12*k,look=(0,-1.5*k),blink=t>.7,la=((mix(-17,-21,k),mix(-47,-64,k)),(mix(-9,-25,k),mix(-36,-93,k))),ra=((mix(17,21,k),mix(-47,-64,k)),(mix(9,25,k),mix(-36,-93,k)))),0,0,()
    if a=='taunt': return D(mouth='grin',tilt=.09*sin(t*7),la=((-21,-54),(-22,-74)),ra=((21,-54),(22,-74))),0,0,()
    if a=='clap': q=abs(sin(t*10))*7; return D(la=((-13,-48),(4-q,-52)),ra=((13,-48),(4+q,-52))),0,0,()
    if a=='bow': k=sin(math.pi*p); return D(lean=.3*k,tilt=.35*k,blink=k>.5),0,0,()
    if a in('punch','push'):
        k=e(t,h*.4,h*.9) if t<h else 1-back(t,h,h+.1); q=back(t,h,h+.1); r=e(t,h+.35,h+.7)
        f=((mix(mix(12,2,k),19,q),-50),(mix(mix(20,-6,k),31,q),-50)); return D(mouth='teeth',brow='angry',lean=mix(-.12*k,.2,q)*(1-r*.7),ra=f,la=f if a=='push' else ((-15,-50),(-4,-54))),16*q,0,('hit',) if h<t<h+.25 else ()
    if a=='kick': k=e(t,.1,h*.9); q=back(t,h,h+.1); return D(mouth='teeth',brow='angry',lean=mix(.1*k,-.15,q),rl=((mix(6,2,k) if t<h else 15,-13),(mix(6,-20,k),mix(0,-15,k)) if t<h else (mix(-20,29,q),mix(-15,-20,q))),la=((-18,-56),(-26,-60)),ra=((18,-54),(25,-58))),0,0,('hit',) if h<t<h+.2 else ()
    if a=='launched':
        if t<h: return D(mouth='o',brow='sad'),0,0,()
        q=(t-h)/(d-h); return D(mouth='o',brow='sad',rot=-7*q,la=((-19,-58),(-25,-70)),ra=((19,-58),(25,-70)),ll=((-9,-13),(-15,-4)),rl=((9,-13),(15,-4))),-900*q,640*sin(math.pi*min(.75,q*.8)),('trail',)
    if a in('fall','slip','faint'):
        k=cl((t-h*.7)/.32); b=abs(sin(cl((t-h*.7-.32)/.3)*math.pi))*8
        return D(mouth='o' if t<h*.7+.5 else 'sad',brow='sad',blink=a=='faint' or t>h*.7+.5,rot=-1.5*k*k,la=((-19,-56),(-24,-68)),ra=((19,-56),(24,-68)),ll=((-4,-13),(-2,-2)),rl=((9,-14),(13,-5))),-20*k,(95*sin(math.pi*k) if a=='slip' else 0)-104*k*k+b,('stars',) if k>=1 else ()
    if a=='lie': return D(rot=-1.5,blink=int(t*2)%3>0,**OSIQ),-20,-104,('stars',)
    if a=='sleep': return D(rot=-1.5,blink=True,mouth='o' if sin(t*3)>0 else 'flat',**OSIQ),-20,-104,('zzz',)
    if a=='sit': return D(ll=((9,-24),(19,-20)),rl=((12,-23),(23,-20)),**OSIQ),0,-60,()
    if a=='eat': q=max(0,sin(t*6)); return D(mouth='open' if q>.5 else 'smile',ra=((16,-46),(mix(20,11,q),mix(-46,-62,q)))),0,0,('crumbs',)
    if a=='hold_up': k=back(t,.1,.35); return D(mouth='open',ra=((mix(17,20,k),mix(-47,-66,k)),(mix(9,22,k),mix(-36,-94,k)))),0,5*abs(sin(t*7)),('shine',)
    if a=='carry': return D(la=((-20,-62),(-16,-90)),ra=((20,-62),(16,-90)),**yur(t*8,.8)),90*(t-d/2),0,()
    if a=='give': k=e(t,.15,.5); return D(ra=((mix(16,18,k),-47),(mix(18,30,k),-47))),0,0,()
    if a=='hide': k=back(t,.3,.6); return D(lean=.1*k,look=(1,0),blink=int(t*3)%5==4),mix(-150,0,k),0,()
    if a=='dizzy': return D(mouth='o',brow='sad',tilt=.2*sin(t*5),lean=.1*math.cos(t*5),**OSIQ),12*sin(t*5),0,('stars',)
    if a=='stomp': q=max(0,sin(t*11)); return D(mouth='teeth',brow='angry',ll=((-6,-12-6*q),(-6,-12*q)),la=((-16,-46),(-17,-31)),ra=((16,-46),(17,-31)),tilt=.04*sin(t*22)),0,0,('steam',)
    if a=='look_around': return D(look=(1.2*sin(t*4),0),tilt=.05*sin(t*4)),0,0,()
    if a=='facepalm': k=e(t,.2,.45); return D(blink=k>.5,mouth='flat',tilt=.12*k,ra=((mix(17,19,k),mix(-47,-56,k)),(mix(9,8,k),mix(-36,-74,k)))),0,0,()
    if a in('hug','handshake'): k=e(t,.1,.5); return D(mouth='smile',blink=a=='hug' and t>.6,ra=((18,-46),(27,-46+(3*sin(t*11) if a=='handshake' else 4))),la=((-15,-46),(22,-42)) if a=='hug' else YON['la']),0,0,('hearts',) if a=='hug' else ()
    if a=='climb': q=sin(t*13); return D(la=((-14,-62),(-6,-78+8*q)),ra=((14,-62),(6,-78-8*q)),ll=((-7,-14+4*q),(-4,-3+4*q)),rl=((7,-14-4*q),(4,-3-4*q))),0,330*p,()
    if a=='fly': return D(rot=1.05+.05*sin(t*5),la=((-14,-62),(-10,-88)),ra=((14,-62),(10,-88)),ll=((-5,-11),(-5,1)),rl=((5,-11),(4,1))),200*(t-d/2),240+22*sin(t*5),('trail',)
    if a=='float': return D(la=((-20,-54),(-26,-50)),ra=((20,-54),(26,-50)),rot=.15*sin(t*2),ll=((-6,-11),(-8,-2)),rl=((7,-13),(10,-5))),0,150+26*sin(t*2.4),()
    if a=='pull': q=sin(t*9); return D(mouth='teeth',brow='angry',lean=-.17-.05*q,la=((5,-48),(24,-46)),ra=((18,-44),(26,-42)),ll=((-9,-12),(-13,0)),rl=((9,-12),(12,0))),-8*q,0,('sweat',)
    if a=='write': q=t*13+n; return D(tilt=.1,look=(.5,1.4),ra=((16,-46),(16+2*sin(q),-37+1.5*math.cos(q*1.3))),la=((-15,-46),(-2,-37))),0,0,('desk','qalam')
    if a=='sit_desk': return D(ra=((15,-46),(9,-37)),la=((-15,-46),(-9,-37)),blink=(t+n)%2.1<.12),0,0,('desk',)
    if a=='look_through': return D(ra=((19,-58),(16,-76)),la=((-18,-58),(4,-74)),lean=.05*sin(t*2),mouth='flat'),0,0,()
    if a=='use_phone': return D(look=(.5,1.3),tilt=.08,ra=((16,-44),(16,-56)),la=((-14,-44),(6,-46))),0,0,()
    if a=='hands_up': return D(la=((-20,-60),(-23,-80)),ra=((20,-60),(23,-80))),0,0,()
    if a=='freeze': return D(la=((-18,-50),(-20,-40)),ra=((18,-50),(20,-40)),blink=1.0<t<1.12),0,0,()
    if a=='walk_away': return D(**OSIQ,tilt=.1,**yur(t*6,.8)),-110*t,0,()
    return D(blink=(t+n*.7)%2.3<.12),0,0,()
HAR='stand talk shout walk walk_in run run_in run_away chase sneak jump dance laugh cry think idea scared shiver shock point wave celebrate sky_point taunt clap bow punch push kick launched fall slip faint lie sleep sit eat hold_up carry give hide dizzy stomp look_around facepalm hug handshake climb fly float pull use_phone hands_up freeze walk_away write sit_desk look_through fight'.split()
OLCH=dict(extreme_wide=.52,wide=1.08,medium=1.72,close=2.8,extreme_close=4.1); OLCHL=dict(extreme_wide=.46,wide=.84,medium=1.18,close=1.8,extreme_close=2.7)
HARK='static push_in pull_out pan_left pan_right crane_up crane_down crash_zoom shake track roll whip'.split(); BURCH='eye low high dutch'.split()
BHAR='still bounce shake roll_in fly_in fall_down fly_away kicked float grow shrink spin explode drive_in drive_through burn'.split()
FX='confetti rain snow hearts speedlines flash fire smoke stars money lightning sparkle dark'.split()
def tana(a,t,d,sh,i):
    """actor state at time t"""
    kind,h=KIM[a['who']]; act=a['act']; pose=dict(KAYF.get(a.get('mood'),{})); po,dx,dy,ex=harakat(act,t,d,i)
    keep={k:v for k,v in pose.items() if k in('mouth','brow') and act in('walk','walk_in','stand','run','run_in','look_around','carry','give','hold_up','point','wave','sit','use_phone','freeze','float','fly','climb','chase','run_away','sneak','hide','jump','dance','hands_up','walk_away')}
    pose.update(po); pose.update(keep if a.get('mood') else {}); turn=pose.pop('_turn',0)
    for s in sh.get('say',()):
        if s['who']==a['who'] and s.get('a',0)<=t<s.get('b',0): pose['mouth']=('open','teeth','open','o')[int(t*9)%4] if a.get('mood') in('furious','angry') else ('open','smile','o')[int(t*9)%3]
    if a.get('hold') and act in('stand','walk','walk_in','look_around','sneak','laugh','talk','freeze','run','run_in','chase','run_away','jump'): pose['ra']=HOLD['ra']
    fl=1 if a['face']=='right' else -1
    if act=='walk_away': fl=-fl; dx=-dx
    return dict(kind=kind,h=h,x=a['x']+fl*dx,y=G+a.get('y',0)-dy,flip=-fl if turn else fl,pose=pose,ex=ex,dx=dx)
def buyum_holat(b,t,d):
    m=b['m']; x,y,h=b['x'],G+b.get('y',0),b['h']; a=0; sy=1; h_=.42*d; on=True; fl=-1 if b.get('flip') else 1
    if m=='bounce': y-=abs(sin(t*6))*70; sy=1-.18*(abs(sin(t*6))<.2)
    elif m=='shake': x+=5*sin(t*50); a=.05*sin(t*43)
    elif m=='roll_in': k=cl(t/(d*.6)); x=mix(-650,x,1-(1-k)**2); a=(1-k)*-9
    elif m=='fly_in': k=e(t,0,d*.45); x=mix(x-620,x,k); y-=(1-k)*420; a=(1-k)*5
    elif m=='fall_down': k=cl(t/h_); y-=950*(1-k*k); sy=1-.3*math.exp(-6*(t-h_))*abs(math.cos((t-h_)*18)) if k>=1 else 1.08
    elif m=='fly_away': k=max(0,t-.15*d); y-=560*k*k+60*k; x+=60*sin(k*5); a=.1*sin(k*8)
    elif m=='kicked':
        if t>h_: q=t-h_; x+=950*q; y-=560*q-260*q*q; a=q*14
    elif m=='float': y-=170+24*sin(t*2.6); a=.06*sin(t*2)
    elif m=='grow': h*=mix(.15,1,back(t,.15*d,.5*d))
    elif m=='shrink': h*=mix(1,.12,e(t,.2*d,.8*d))
    elif m=='spin': a=t*7
    elif m=='explode': on=t<.45*d; h*=1+.12*abs(sin(t*18))*cl(t/(.45*d))
    elif m=='drive_in': k=e(t,0,d*.6); x=mix(x-1000,x,k); y-=3*abs(sin(t*25))
    elif m=='drive_through': x=mix(-1100,1100,t/d); y-=3*abs(sin(t*25))
    return x,y,h,a,sy,on,fl
def yozuv(K,txt,c,t,sz,sx,sy,an=0,jon=1): K.par=1; yoz(K,txt,K.cx+sx/K.z,K.cy+sy/K.z,sz/K.z,c,back(t,0,.18)*(1+.022*sin(t*28)*jon),an)
def yuz_oldi(K,sd,fx,t):
    W,H=kamera.W,kamera.H; d=K.d; r=random.Random(3); P=lambda q:[(a*S,b*S) for a,b in q]
    if 'confetti' in fx or 'money' in fx:
        for i in range(46):
            x=(r.random()+.05*sin(t*3+i))*W; y=((r.random()+t*r.uniform(.25,.5))%1)*H; a=t*r.uniform(3,8)+i; m='money' in fx; c=(70,190,95) if m else r.choice([YEL,KO,QI,WHITE,(90,220,120)]); z=20 if m else 9; d.polygon(P([(x+z*math.cos(a+j*1.571+(.4 if j%2 else 0)),y+z*.7*sin(a+j*1.571+(.4 if j%2 else 0))) for j in range(4)]),fill=c,outline=INK if m else None)
    if 'rain' in fx:
        for i in range(70): x=r.random()*W*1.2; y=((r.random()+t*r.uniform(1.6,2.2))%1)*H; d.line(P([(x,y),(x-10,y+42)]),fill=(170,205,250),width=4)
    if 'snow' in fx:
        for i in range(60): x=(r.random()+.03*sin(t*2+i))*W; y=((r.random()+t*r.uniform(.12,.25))%1)*H; z=r.uniform(4,9); d.ellipse([v*S for v in(x-z,y-z,x+z,y+z)],fill=WHITE)
    if 'lightning' in fx and int(t*10)%9<2: d.line(P([(W*.6,0),(W*.5,H*.16),(W*.6,H*.18),(W*.45,H*.4)]),fill=(255,245,160),width=16); K.img.paste(WHITE,(0,0),Image.new('L',K.img.size,90))
    if 'flash' in fx and t<.1: d.rectangle((0,0,*K.img.size),fill=WHITE)
def belgi(K,st,hd,ex,t,sd,i):
    """little cartoon marks round an actor; hd = head position"""
    x,y=hd; r=random.Random(sd+i*7); k=st['h']/300; T=y-62*k
    if 'tears' in ex:
        for q in(-1,1):
            for j in range(3): f=(t*1.6+j*.33)%1; K.oval(x+q*(24+45*f)*k,y+(4-60*f+150*f*f)*k,6*k,9*k,(80,180,255))
    if 'sweat' in ex:
        for j in range(3): f=(t*2+j*.33)%1; a=-2.4+j*.8; K.oval(x+(70+40*f)*k*math.cos(a),y+(70+40*f)*k*sin(a),5*k,8*k,(120,200,255))
    if 'question' in ex: yoz(K,'?',x+62*k,T-24*k+5*sin(t*4),74*k,YEL,back(t,.1,.35),12)
    if 'bulb' in ex: K.oval(x,T-62*k,24*k,27*k,INK); K.oval(x,T-62*k,19*k,22*k,YEL); K.fill([(x-10*k,T-40*k),(x+10*k,T-40*k),(x+8*k,T-24*k),(x-8*k,T-24*k)],INK); [K.ink([(x+38*k*math.cos(a),T-62*k+38*k*sin(a)),(x+54*k*math.cos(a),T-62*k+54*k*sin(a))],5*k,c=YEL) for a in(-2.8,-2.1,-1.57,-1,-.3)]
    if 'stars' in ex:
        for j in range(4): a=t*6+j*1.57; X,Y=x+72*k*math.cos(a),T+6*k+16*k*sin(a); p=[(X+(13 if q%2==0 else 5)*k*math.cos(q*.628),Y+(13 if q%2==0 else 5)*k*sin(q*.628)) for q in range(10)]; K.fill(p,YEL); K.ink(p+p[:1],2.5,curve=False,wob=0)
    if 'zzz' in ex: [yoz(K,'Z',x+(30+60*f)*k,y-(60+130*f)*k,(26+34*f)*k,WHITE,1,-10) for j in range(3) for f in((t*.6+j*.33)%1,)]
    if 'hearts' in ex or 'love' in ex:
        for j in range(3): f=(t*.7+j*.33)%1; chiz(K,'heart',x+40*sin(j*2+t*2),T-90*f*k,30*k)
    if 'steam' in ex:
        for q in(-1,1): f=(t*2.4)%1; [K.oval(x+q*(60+60*f+j*9)*k,y-(10+40*f+j*10)*k,(13-j*3)*(1-f*.5)*k,(13-j*3)*(1-f*.5)*k,WHITE) for j in range(3)]
    if 'notes' in ex: [(K.oval(X,Y,8*k,6*k,INK),K.ink([(X+7*k,Y),(X+7*k,Y-30*k),(X+19*k,Y-24*k)],4*k,wob=0)) for j in range(3) for f in((t*.7+j*.33)%1,) for X,Y in((x+(80*sin(j*2.4+1)+10*sin(t*4))*k,T-(20+80*f)*k),)]
    if 'lines' in ex and t<.8: [K.ink([(x+84*k*math.cos(a),y+84*k*sin(a)),(x+118*k*math.cos(a),y+118*k*sin(a))],7*k,c=WHITE) for a in[j*.7 for j in range(9)]]
    if 'shine' in ex: [K.ink([(st['x']+st['flip']*66*k+50*k*math.cos(a+t),st['y']-300*k+50*k*sin(a+t)),(st['x']+st['flip']*66*k+76*k*math.cos(a+t),st['y']-300*k+76*k*sin(a+t))],5*k,c=YEL) for a in[j*.785 for j in range(8)]]
    if 'crumbs' in ex: [K.oval(x+st['flip']*(34+r.uniform(-8,40))*k,y+(30+r.uniform(0,50))*k,4*k,4*k,(250,200,120)) for _ in range(5)]
    if 'hit' in ex:
        X,Y=st['x']+st['flip']*120*k,st['y']-(150 if 1 else 60)*k; p=[(X+(72 if q%2 else 34)*k*math.cos(q*.393),Y+(72 if q%2 else 34)*k*sin(q*.393)) for q in range(16)]; K.fill(p,YEL); K.ink(p+p[:1],6,curve=False,wob=0); K.oval(X,Y,20*k,20*k,WHITE)
    if 'ring' in ex: q=(t*1.0)%1; [K.ink([(st['x']+math.cos(a)*(110+200*q),st['y']+sin(a)*(26+40*q)),(st['x']+math.cos(a+.3)*(110+200*q),st['y']+sin(a+.3)*(26+40*q))],7*(1-q)+1,c=WHITE) for a in[j*.7 for j in range(9)]]
    if 'swirl' in ex: [K.ink([(st['x']+95*k*math.cos(a+t*14+j*2.1),st['y']-(150+j*45-60)*k+16*sin(a+t*14)) for a in(0,.4,.8,1.2)],6,c=WHITE) for j in range(3)]
    if 'trail' in ex: [K.ink([(st['x']+st['flip']*(60+j*6),st['y']-(90+j*30)*k),(st['x']+st['flip']*(230+j*20),st['y']-(70+j*36)*k)],6,c=WHITE) for j in range(4)]
    if 'dust' in ex: [K.oval(st['x']-st['flip']*(50+70*f+j*16),st['y']-8-18*f,(20-j*3)*(1-f),(16-j*3)*(1-f),WHITE) for j in range(3) for f in((t*3+j*.3)%1,)]
def janjal(K,x,t):
    r=random.Random(int(t*12)); P=[(x+170*math.cos(i*.628+t*1.5)*r.uniform(.85,1.1),-140+115*sin(i*.628+t*1.5)*r.uniform(.85,1.1)) for i in range(10)]
    for i in range(6):
        a=r.uniform(0,6.28); X,Y=x+280*math.cos(a),-140+210*sin(a); K.ink([(x+140*math.cos(a),-140+100*sin(a)),(X,Y)],10)
        if i%2: K.ink([(X,Y),(X+18*math.cos(a+1.2),Y+18*sin(a+1.2))],15)
        else: K.oval(X,Y,21,21,INK); K.oval(X,Y,15,15,WHITE)
    for q,c in((88,INK),(80,WHITE)): [K.oval(a,b,q,q*.92,c) for a,b in P]
    K.oval(x,-140,165,120,WHITE); [K.ink([(x+r.uniform(-120,120)+60*math.cos(j*.9),-140+r.uniform(-70,70)+30*sin(j*.9)) for j in range(4)],5) for _ in range(5)]
    for i in range(6): X,Y,z=x+r.uniform(-250,250),r.uniform(-360,20),r.uniform(14,28); p=[(X+(z if j%2 else z*.42)*math.cos(j*.628),Y+(z if j%2 else z*.42)*sin(j*.628)) for j in range(10)]; K.fill(p,YEL); K.ink(p+p[:1],3,curve=False,wob=0)
def yangi(cx,cy,z,roll=0,sh=0,t=0,hand=1.):
    r=random.Random(int(t*24)); q=hand*3/z; return Kam(S,cx+q*sin(t*1.3)+r.uniform(-sh,sh),cy+q*math.cos(t*1.7)+r.uniform(-sh,sh),z,math.radians(roll+.4*hand*sin(t*.9)))
def kam_yol(sh,t,d,holat,buy):
    W,H=kamera.W,kamera.H; tik=W<H; sz=sh['size']; z=(OLCH if tik else OLCHL)[sz]; f=sh.get('focus','all'); m=sh['move']; ST=list(holat.values()); yaqin=sz in('close','extreme_close')
    tr=m=='track'
    if sz in('wide','extreme_wide') and len(ST)>1: f='all'          # a wide shot shows everyone
    def X(st): return st['x'] if tr or abs(st['dx'])<200 and not yaqin else st['x'] if yaqin else st['x']-st['flip']*st['dx']*.5
    if f in holat:
        st=holat[f]; lying=abs(st['pose'].get('rot',0))>1.2; cx=X(st); fy=st['y']-(60 if lying else 246 if yaqin else 165)*st['h']/300; cy=fy if yaqin else max(fy,-900)
        if lying and yaqin: cx+=-st['flip']*95
        if yaqin: cx+=st['flip']*(8 if sz=='close' else 7)
    elif f in buy: x,y,h=buy[f][:3]; cx,cy=x,y-h/2; z=min(z,(H*.62)/max(60,h)) if not yaqin else min((H*.5)/max(40,h),z*1.4)
    else:
        xs=[X(s) for s in ST]+[b[0] for b in buy.values() if abs(b[0])<420] or [0]; lo,hi=min(xs),max(xs); lo,hi=max(lo,-560),min(hi,560); cx=(lo+hi)/2; cy=-175; z=min(z,W*.92/(hi-lo+215)); up=max([G-s['y'] for s in ST]+[0]); cy-=min(up,420)*.55
    if sz=='extreme_wide': cy=-330 if tik else -230
    elif sz=='wide' and f not in buy: cy-=45 if tik else 25
    if not tik and not yaqin: cy=min(cy,60-H/2/z+130)
    k=e(t,0,d); roll=0; s=0; a=sh['angle']
    if a=='low': cy-=55/z**.5; z*=1.1; roll=-4
    elif a=='high': cy+=60/z**.5; z*=.95; roll=3
    elif a=='dutch': roll=9
    if m=='push_in': z*=mix(.9,1.22,k)
    elif m=='pull_out': z*=mix(1.35,.82,k)
    elif m=='pan_left': cx+=mix(90,-45,k)/z
    elif m=='pan_right': cx+=mix(-90,45,k)/z
    elif m=='crane_up': cy+=mix(60,-230,k)/z**.5
    elif m=='crane_down': q=e(t,0,d*.65); cy+=mix(-330 if sh['place'] in('room','school','shop','office','interview') else -760,0,q)/z**.4
    elif m=='crash_zoom': z*=mix(.55,1.18,back(t,.22,.42)); s=4*math.exp(-6*abs(t-.42))
    elif m=='shake': s=5
    elif m=='roll': roll+=mix(-13,13,k)
    elif m=='whip': cx+=mix(-900,0,back(t,0,.28))/z
    for st in ST:
        if 'hit' in st['ex'] or 'ring' in st['ex'] and t<d*.42+.4: s=max(s,7)
    for b in sh['props']:
        if b['m']=='fall_down': s=max(s,12*math.exp(-6*(t-.42*d))) if t>.42*d else s
        if b['m']=='explode' and t>.45*d: s=max(s,16*math.exp(-4*(t-.45*d)))
    return yangi(cx,cy,z,roll,s/z**.4,t)
def sahna(sh,t,sd):
    d=sh['d']; cs=sh.get('custom'); holat={a['who']:tana(a,t,d,sh,i) for i,a in enumerate(sh['actors'])}; buy={b['n']:buyum_holat(b,t,d) for b in sh['props']}
    # tug of war / hugging partners stand close whatever the script says
    K=kam_yol(sh,t,d,holat,buy); fx=sh['fx']
    if 'speedlines' in fx: c=rang(sh.get('color') or 'orange'); K.nur(c,tuple(min(255,int(v*1.0+55)) for v in c),t); K.par=1
    else:
        chiz_joy(K,sh['place'],t+sh['t0']*.3,sh['time'],sh['crowd'],sh.get('score','0:0'))
        if 'dark' in fx: K.img.paste((8,8,30),(0,0),Image.new('L',K.img.size,130))
        sc=(tuple(int(v*.72) for v in K.img.getpixel(tuple(int(min(max(0,q),K.img.size[i]-1)) for i,q in enumerate(K.pt(0,G+70))))))
        if sh.get('extras') and sh['place']!='stadium_outside':
            r=random.Random(sh['place']); m=sh['crowd']; nn=sh['extras']; zn=[a['x'] for a in sh['actors']]
            for i in range(nn):
                x=(i-(nn-1)/2)*(900/max(4,nn))+r.uniform(-30,30); c=r.choice([KO,QI,YEL,(60,180,85),(150,80,210),(255,140,45)]); kichik(K,x,G-22,r.uniform(175,225),c,t*(1 if m=='x' else .4),i+1,.35 if m=='x' else .05,1 if m=='s' else 0,flip=1 if x<0 else -1)
            K.img.paste((60,60,110),(0,0),Image.new('L',K.img.size,46))
        if 'stars' in fx or 'sparkle' in fx: [chiz(K,'star',K.cx+(i*97%9-4)*85/K.z**.6,K.cy-(i*61%7-1)*80/K.z**.6,(20+22*abs(sin(t*6+i)))/K.z**.3) for i in range(9)]
        for st in holat.values(): K.oval(st['x'],G+5,60*st['h']/300*max(.35,1-(G-st['y'])/500),11,sc)
        for n,b in buy.items():
            if b[1]<=G+2 or b[1]>-500: K.oval(b[0],G+b[2]*0+4,min(120,b[2]*.45),9,sc)
    jang=[a['who'] for a in sh['actors'] if a['act']=='fight']
    if len(jang)==1 and len(sh['actors'])>1: jang=[a['who'] for a in sh['actors']][:2]
    def bl(b):
        x,y,h,a,sy,on,fl=buy[b['n']]
        if on: 
            if b['m']=='burn': chiz(K,b['n'],x,y,h,cs,a,fl,sy); chiz(K,'fire',x+4*sin(t*20),y,h*(1.05+.08*sin(t*17)))
            else: chiz(K,b['n'],x,y,h,cs,a,fl,sy)
        else:
            q=t-.45*d; k=cl(q/.8)
            if q<.12: p=[(x+(330 if i%2 else 130)*math.cos(i*.393),y-h/2+(330 if i%2 else 130)*sin(i*.393)) for i in range(16)]; K.fill(p,YEL)
            chang(K,x,y-h*.35,k,12,max(200,h*1.6))
        if b['m']=='fall_down' and .42*d<t<.42*d+.5: chang(K,x,y,cl((t-.42*d)/.5),8,b['h']+60)
    for b in sh['props']:
        if b['h']>=150: bl(b)
    for i,a in enumerate(sh['actors']):
        w=a['who']; st=holat[w]
        if w in jang: continue
        hl=a.get('hold'); hh=min(95,(cs or {}).get(hl,B.get(hl,(70,)))[0]) if hl else 0; bosh=a['act']=='carry'
        la,ra,hd=odam(K,st['x'],st['y'],st['h'],st['kind'],sd+i*50,flip=st['flip'],**st['pose'])
        if hl:
            if bosh: chiz(K,hl,st['x'],st['y']-88*st['h']/100+8,min(150,(cs or {}).get(hl,B.get(hl,(90,)))[0]),cs)
            elif a['act']=='look_through': chiz(K,hl,hd[0]+st['flip']*24*st['h']/300,hd[1]+hh*.5,hh,cs,flip=st['flip'])
            else: chiz(K,hl,ra[0]+st['flip']*4,ra[1]+hh*.35,hh,cs,flip=st['flip'])
        if 'desk' in st['ex']:
            X,Y=st['x'],st['y']; hl or 'qalam' not in st['ex'] or chiz(K,'pencil',ra[0]+10*st['flip'],ra[1]+8,46,flip=st['flip'])
            p=[(X-88,Y-104),(X+88,Y-104),(X+100,Y-84),(X-100,Y-84)]; K.fill([(X-90,Y-84),(X+90,Y-84),(X+84,Y+8),(X-84,Y+8)],(215,140,80)); K.ink([(X-90,Y-84),(X+90,Y-84),(X+84,Y+8),(X-84,Y+8),(X-90,Y-84)],5,curve=False,wob=0); K.fill(p,(245,180,110)); K.ink(p+p[:1],5,curve=False,wob=0); K.fill([(X-30,Y-101),(X+22,Y-101),(X+26,Y-88),(X-34,Y-88)],WHITE); K.ink([(X-24,Y-95),(X+12,Y-95)],2.5,wob=0)
        belgi(K,st,hd,st['ex']+(('love',) if a.get('mood')=='love' else ()),t,sd,i)
    if jang: janjal(K,sum(holat[w]['x'] for w in jang)/len(jang),t)
    for b in sh['props']:
        if b['h']<150: bl(b)
    if sh['place']=='interview' and sh['actors']: q=next(iter(holat.values())); mikrofon(K,q['x']+118,q['y']-190,3*sin(t*4))
    if 'fire' in fx: [chiz(K,'fire',x+6*sin(t*12+x),G+60,150+30*sin(t*15+x)) for x in(-420,-250,250,420)]
    if 'smoke' in fx: chang(K,0,-40,cl(.1+t/d),12,330)
    if 'hearts' in fx: [chiz(K,'heart',K.cx+(i*97%7-3)*110/K.z**.5,K.cy+(420-900*((t*.45+i*.17)%1))/K.z**.8,46/K.z**.4) for i in range(8)]
    if 'zz' in fx: [chiz(K,'star',K.cx+(i*97%9-4)*85/K.z**.6,K.cy-(i*61%7-1)*80/K.z**.6,(20+22*abs(sin(t*6+i)))/K.z**.3) for i in range(9)]
    return K
def yirik(sh,t,sd):               # product shot of one prop
    n=sh['props'][0]['n'] if sh['props'] else 'star'; d=sh['d']; K=yangi(0,-150,mix(1,1.12,t/d),5,1.5,t); c=rang(sh.get('color') or 'orange'); K.nur(c,tuple(min(255,v+55) for v in c),t); K.par=1
    tik=kamera.W<kamera.H; h0=(sh.get('custom') or {}).get(n,B.get(n,(80,)))[0]; big=(430 if tik else 340)*back(t,0,.2)*(1+.02*sin(t*9)); wide=n in('car','bus','bed','table','bench','boat','plane','police_car','ufo','burst_ball','cannon'); big*=(.62 if wide and tik else 1); chiz(K,n,0,-150+big/2+(40 if tik else 20),big,sh.get('custom'),.05*sin(t*5)); return K
def olomon(sh,t,sd):
    d=sh['d']; m=sh['crowd'] if isinstance(sh['crowd'],str) else sh['crowd'][0]; c=rang(sh.get('color') or 'blue'); K=yangi(mix(-40,40,t/d),-60+10*sin(t*7),mix(1.0,1.14,t/d),4,0,t); K.par=1; tribuna(K,t,c,m,sd,0,5 if kamera.W<kamera.H else 9); return K
def ikki(sh,t,sd):
    A=(sh['actors']+[dict(who='slim',x=0,face='right',act='stand',mood='angry'),dict(who='cap',x=0,face='left',act='stand',mood='angry')])
    if len(sh['actors'])<2: A=[a for a in A if a['who'] in('slim','cap')][-2:]
    ims=[]; tik=kamera.W<kamera.H
    for i,a in enumerate(A[:2]):
        kind,h=KIM[a['who']]; z=(mix(3.2,3.9,t/sh['d'])) if tik else mix(2.3,2.8,t/sh['d']); f=1 if i==0 else -1; K=yangi(f*6,-225*h/300,z,-5,0,t+i*2); c=[(30,90,220),(215,35,55)][i]; K.nur(c,tuple(min(255,v+40) for v in c),t+i); K.par=1
        p={**KAYF.get(a.get('mood') or 'angry',{})}; odam(K,0,0,h,kind,sd+i*50,flip=f,look=(1,.1),**{**p,**({'blink':True} if .5+i*.2<t<.6+i*.2 else {})}); ims.append(K)
    a,b=ims; w,h=a.img.size; m=Image.new('L',(w,h),0); D=ImageDraw.Draw(m); k=e(t,0,.18)
    if tik: D.polygon([(0,0),(w,0),(w,h*.42),(0,h*.56)],fill=255); A2=a.img.transform((w,h),Image.AFFINE,(1,0,mix(w,0,k),0,1,h*.25)); B2=b.img.transform((w,h),Image.AFFINE,(1,0,-mix(w,0,k),0,1,-h*.24)); L=(0,h*.56,w,h*.42)
    else: D.polygon([(0,0),(w*.57,0),(w*.43,h),(0,h)],fill=255); A2=a.img.transform((w,h),Image.AFFINE,(1,0,w*.25,0,1,mix(h,0,k))); B2=b.img.transform((w,h),Image.AFFINE,(1,0,-w*.25,0,1,-mix(h,0,k))); L=(w*.57,0,w*.43,h)
    B2.paste(A2,(0,0),m); ImageDraw.Draw(B2).line(L,fill=WHITE,width=16); a.img=B2; a.d=ImageDraw.Draw(B2); return a
def dron(sh,t,sd):
    d=sh['d']; k=e(t,0,d); m=sh['move']; u=1 if sh['place']=='stadium' else 1.9; z=mix(2.4,.7*u,k**.7) if m in('pull_out','crane_up','static') else mix(.7*u,2.6,k); K=yangi(0,0,z,mix(-22,10,k),0,t); tepadan(K,sh['place'],t); r=25 if sh['place']!='stadium' else 18; q=r/60
    for i,a in enumerate(sh['actors']): 
        st=tana(a,t,d,sh,i); x,y=st['x']*q*1.4,(-1)**i*34*q; f=0 if st['flip']>0 else math.pi
        if a['act']=='fight':
            if i==0: P=[(50*math.cos(j*.7+t*4),48*sin(j*.7+t*4)) for j in range(9)]; [K.oval(a_,b_,36,36,INK) for a_,b_ in P]; [K.oval(a_,b_,31,31,WHITE) for a_,b_ in P]; K.ink([(34*math.cos(j*.8+t*9)*(1-j*.08),34*sin(j*.8+t*9)*(1-j*.08)) for j in range(12)],5)
        else: odam_tepa(K,x,y,r,'ali' if st['kind']=='qiz' else st['kind'],f,t,1 if 'run' in a['act'] or 'walk' in a['act'] or a['act']=='chase' else 0)
    for b in sh['props']:
        if b['n']=='ball': top_(K,b['x']*q*1.4,20*q,14*q*2,t*5)
        elif b['h']<260: chiz(K,b['n'],b['x']*q*1.4,40*q,b['h']*q*1.2,sh.get('custom'))
    return K
def televizor(sh,t,sd,ichki=None):
    d=sh['d']; tik=kamera.W<kamera.H; K=yangi(0,-250 if tik else -190,mix(1.2,1.0,e(t,0,d))*(1 if tik else .78),0,0,t,.5); chiz_joy(K,'room',t); K.fill([(-250,-30),(250,-30),(250,70),(-250,70)],(150,85,60)); K.fill([(-245,-420),(245,-420),(245,-30),(-245,-30)],INK)
    if ichki is not None:
        a,b=K.pt(-222,-398),K.pt(222,-52); w,h=ichki.size; ih=int(w*346/444); q=ichki.crop((0,max(0,(h-ih)//2),w,min(h,(h+ih)//2))).resize((max(2,int(b[0]-a[0])),max(2,int(b[1]-a[1]))),Image.BILINEAR); K.img.paste(q,(int(a[0]),int(a[1])))
    [K.ink([(q*20,-420),(q*85,-520)],7,wob=0,curve=False) for q in(-1,1)]; up=back(t,.45*d,.45*d+.2)
    for x,c,n,q in((-165,KO,0,1),(150,QI,1,1.12)):
        y=(250 if tik else 170)-26*abs(sin(t*9+n))*up
        for g in(-1,1): K.ink([(x+g*70,y+40),(x+g*mix(120,125,up),y+mix(90,-60,up)),(x+g*mix(70,95,up),y+mix(110,-170,up))],15)
        K.oval(x,y+130,105*q,130,INK); K.oval(x,y+130,97*q,122,WHITE); K.fill([(x-62,y+4),(x+62,y+4),(x+66,y+36),(x-66,y+36)],c); K.oval(x,y-60,82,80,INK); K.oval(x,y-60,74,72,WHITE)
        if n: K.fill([(x+82*math.cos(i*.21+3.1),y-52+86*sin(i*.21+3.1)) for i in range(16)],INK)
        else: [K.ink([(x+g*17,y-55),(x+g*24,y-150)],22) for g in range(-3,4)]
    y0=330 if tik else 250; K.fill([(-420,y0),(420,y0),(420,900),(-420,900)],(40,140,150)); K.fill([(-420,y0),(420,y0),(420,y0+35),(-420,y0+35)],(70,175,180))
    if t>.45*d: r=random.Random(7); q=t-.45*d; [(K.oval(x,y,13,11,INK),K.oval(x,y,10,8,(255,245,190))) for x,y in((r.uniform(-60,60)+r.uniform(-330,330)*q,y0-30-r.uniform(350,800)*q+900*q*q) for _ in range(26))]
    return K
def zarba(sh,t,sd):
    K=Kam(S,0,0,1); w,h=K.img.size; c=rang(sh.get('color') or 'red'); K.d.rectangle((0,0,w,h),fill=c); m=max(w,h); K.d.polygon([(w/2+(.72 if i%2 else .27)*m*(1+.04*sin(t*40))*math.cos(i*.262),h/2+(.72 if i%2 else .27)*m*sin(i*.262)) for i in range(24)],fill=YEL if c!=YEL else WHITE)
    if sh.get('word'): W=kamera.W; n=max(3,len(sh['word']['t'])); yozuv(K,sh['word']['t'],WHITE if c!=WHITE else INK,t,min(230,W*.8/(n*.62)),0,0,-6)
    return K
def kadr(reja,i,t):
    sh=reja['shots'][i]; sd=int(t*8); ty=sh['type']
    if ty=='end':
        K=Kam(S,0,0,1); K.d.rectangle((0,0,*K.img.size),fill=INK); yozuv(K,sh.get('text','THE END'),YEL,t,min(125,kamera.W*.7/5),0,0,4); return K.img
    if ty=='insert': K=yirik(sh,t,sd)
    elif ty=='crowd': K=olomon(sh,t,sd)
    elif ty=='split': K=ikki(sh,t,sd)
    elif ty=='top': K=dron(sh,t,sd)
    elif ty=='impact': return zarba(sh,t,sd).img
    elif ty=='tv':
        j=next((q for q in range(i-1,-1,-1) if reja['shots'][q]['type'] in('scene','split','insert')),None); K=televizor(sh,t,sd,sahna_img(reja,j,t) if j is not None else None)
    else: K=sahna(sh,t,sd)
    yuz_oldi(K,sd,sh['fx'],t); im=K.img; w,h=im.size
    if sh.get('iris') and t>sh['d']-.6:
        R=mix(.62*math.hypot(w,h),0,e(t,sh['d']-.6,sh['d']-.05)); m=Image.new('L',(w//4,h//4),255); ImageDraw.Draw(m).ellipse(((w/2-R)/4,(h*.52-R)/4,(w/2+R)/4,(h*.52+R)/4),fill=0); im.paste(INK,(0,0),m.resize((w,h)))
    return im
def sahna_img(reja,j,t):
    s=reja['shots'][j]; t=min(t,s['d']-.05); return kadr(reja,j,t)
