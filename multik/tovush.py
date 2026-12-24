"""Soundtrack. Everything is picked from pools: a sound is not used again until its neighbours have had a turn,
and each use gets its own pitch and speed, so no two hits, steps or shouts are the same."""
import os, asyncio, hashlib, subprocess, zlib, wave, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np, imageio_ffmpeg
from . import ovoz as Z, musiqa
R=44100; FF=imageio_ffmpeg.get_ffmpeg_exe(); OV=os.environ.get('OVOZ_PAPKA') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'ovozlar')
MUSIQA='happy sneaky tense sad epic none'.split()
G_,P_='en-US-GuyNeural','pt-BR-AntonioNeural'
OVOZ=dict(slim=(G_,1.5),cap=('en-US-ChristopherNeural',1.24),boss=('en-US-RogerNeural',1.1),girl=('en-US-AriaNeural',1.48))
MAQSAD=-7.5                                       # LUFS: as loud as it goes without crackling
TEZ=.84                                            # every voice a little faster than normal speech
# The cast never says a word: only sounds. Keep real words out of these lists.
POOL=dict(yay=['Woohoo!','Wheee!','Yahaaa!','Woo woo!','Hihiii!'],hey=['Eh! Eh!','Oh-oh-oh!','Ah-ah-ah!','Ehhh!','Uh-uh-uh!'],laugh=['Ha ha ha ha ha!','Hee hee hee hee!','Ho ho ho ho!','Heh heh heh!','Hihihihihi!'],
 hmm=['Hmmm...', 'Hmm?', 'Ehhh?', 'Uhhh...', 'Ooooh?'],aha=['Aha!','Ooh! Ooh!','Ohohoho!','Ahaaa!','Ooooh!'],scared=['Aaaah!','Eeeek!','Waaah!','Eh-eh-eh-eh!','Uwaaah!'],shock=['Huh?!','Ooooh?!','Ahhh?!','Whoa!','Eeeh?!'],
 fly=['Aaaaaaah!','Waaaaaah!','Wooooaaah!','Yaaaaaah!','Uwaaaaah!'],fall=['Oof!','Ow!','Aah!','Uff!','Ay ay ay!','Whoa!'],mmm=['Mmm!', 'Ahhh, mmm!', 'Ooooh!', 'Mmmmm!'],dizzy=['Ohhh...','Wooo...','Uuuh...','Bleh...'],
 grr=['Argh!', 'Aaargh!', 'Raaah!', 'Ooorgh!', 'Yaaargh!'],taunt=['Na na na na na!', 'Bleh bleh bleh!', 'Hihihihi!', 'Nyah-nyah-nyah!'],ugh=['Ugh...', 'Ohhh...', 'Ahhh...', 'Uhhh...'],aww=['Awww!','Ohhh!','Mmmm!'],
 fight=['Ow! Ow!','Argh!','Oof! Oof!','Eh! Eh!','Yah! Yah!'],hop=['Hup!','Hey-ah!','Hah!','Hoh!','Yah!'],effort=['Eeeergh!', 'Uuuuh!', 'Oooorgh!', 'Eeeeh-yah!'],hi=['Ooh ooh!','Ehhh!','Woo!','Ahoo!'],tv=['Huh?!','Whoa!','Eeeh?!','Ooooh!'],tv2=['Ohhh!','Waaah!','Ahhh!','Uh-oh-oh!'],
 talk=['Ba-dah bah-doh!', 'Eh-oh-ah-eh?', 'Wah wah-wah wah!', 'Ah-bah-bah-beh!', 'Oh-oh, eh-oh-ah!', 'Meh-meh-moh?', 'Oo-ee-oo-ah!', 'Dah-dee-dah?'])
OLO=dict(x=['Waaaaah!','Woooooo!','Ohohohooo!','Yaaaaah!'],o=['Oh!','Whoa!','Ooooh!','Huh?!'],s=['Boooo!','Awwww...','Uuuuuh!'],kul=['Ha ha ha ha!','Hee hee hee hee!','Ho ho ho ho!'])
_kesh={}
class Tanla:
    """random choice that avoids what was heard lately"""
    def __init__(s,urug): s.r=np.random.default_rng(urug); s.n={}; s.k=0
    def __call__(s,tur,L):
        s.k+=1; w=[(s.n.get((tur,i),-1)+s.r.uniform(0,.5),i) for i in range(len(L))]; i=min(w)[1]; s.n[(tur,i)]=s.k; return L[i]
    def u(s,a,b): return float(s.r.uniform(a,b))
TN=Tanla(1)
def tez(x,k): return x if abs(k-1)<.01 else np.interp(np.arange(0,len(x)-1,k),np.arange(len(x)),x)
def xil(x,a=.84,b=1.22): return tez(x,TN.u(a,b))*TN.u(.85,1.1)
def _yol(text,voice): return os.path.join(OV,hashlib.md5((text+voice).encode()).hexdigest()+'.mp3')
def ol(text,voice):
    import edge_tts, time; os.makedirs(OV,exist_ok=True); k=_yol(text,voice)
    for a in range(4):
        if os.path.exists(k): return True
        t=f'{k}.{os.getpid()}.{id(text)}.t'
        try: asyncio.run(edge_tts.Communicate(text,voice).save(t)); os.replace(t,k); return True
        except Exception as x: print('tts',type(x).__name__); time.sleep(1.5+a*2)
    return False
def gap(text,voice,p=1.,cho=1.):
    p=round(p,3); k0=(text,voice,p,cho)
    if k0 in _kesh: return _kesh[k0]
    if not ol(text,voice): return np.zeros(int(.4*R))
    f=[f'aresample=24000,asetrate={int(24000*p)},aresample={R}']; c=cho*p
    while c>2: f.append('atempo=0.5'); c/=2
    while c<.5: f.append('atempo=2'); c*=2
    f.append(f'atempo={1/c:.4f}')
    x=np.frombuffer(subprocess.run([FF,'-v','error','-i',_yol(text,voice),'-af',','.join(f),'-f','f32le','-ac','1','-ar',str(R),'-'],capture_output=True).stdout,np.float32).astype(float); i=np.where(abs(x)>.02)[0]
    x=x[max(0,i[0]-300):i[-1]+2500] if len(i) else np.zeros(1000); x=np.tanh(2.2*x/(abs(x).max()+1e-9)); _kesh[k0]=x/(abs(x).max()+1e-9); return _kesh[k0]          # gently squeezed: quiet syllables come forward
def xor(tur,cho=.95):                              # a crowd: stacked copies of one shout
    text=TN('xor'+tur,OLO[tur]); k0=('xor',text)
    if k0 not in _kesh:
        r=np.random.default_rng(zlib.crc32(text.encode())); base=[gap(text,v,p,cho*(1.6 if tur!='kul' else 1)) for v,p in((G_,1.),(G_,1.25),(G_,1.45),('en-US-AriaNeural',1.5))]; y=np.zeros(int(max(map(len,base))*1.15)+7000)
        for i in range(11): b=tez(base[i%4],r.uniform(.93,1.07)); o=int(r.uniform(0,.13)*R); y[o:o+len(b)]+=b[:len(y)-o]*r.uniform(.5,1)
        _kesh[k0]=y/abs(y).max()
    return xil(_kesh[k0],.94,1.08)
def qosh(*a): n=max(map(len,a)); y=np.zeros(n); [y.__iadd__(np.pad(x,(0,n-len(x)))) for x in a]; return y
def kech(x,s): return np.concatenate([np.zeros(int(s*R)),x])
def ketma(*a): return np.concatenate(a)
def shov(d,g):
    m=int(d*R); X=np.fft.rfft(TN.r.normal(size=m)); f=np.fft.rfftfreq(m,1/R); H=sum(a*np.exp(-((f-c)/w)**2) for c,w,a in((520,170,1),(1000,260,.7),(1800,520,.35))); x=np.fft.irfft(X*H,m); t=np.arange(m)/R; return g*x/x.std()*(1+.35*np.sin(4.4*t))*np.minimum(1,np.minimum(t/.12,(d-t)/.12))
def ton(f,d,g,sh='sin',en=5): t=np.arange(int(d*R))/R; p=2*np.pi*np.cumsum(np.broadcast_to(f(t) if callable(f) else f,t.shape))/R; y=np.sin(p); y=np.tanh(4*y) if sh=='kv' else y; return g*y*np.exp(-en*t/d)*np.minimum(1,np.minimum(t/.006,(d-t)/.01))
S_,N_=Z.sweep,Z.nois
def shamol(d=.22,k=9,g=.35,a=1): m=int(d*R); x=np.convolve(TN.r.normal(size=m),np.ones(k)/k,'same'); x/=abs(x).max(); q=np.arange(m)/m; return g*x*np.sin(np.pi*q**a)**2
# families: each entry is a different way to make the same kind of sound
OILA=dict(
 zarba=[lambda:qosh(S_(210,42,.4,.95,5),N_(.09,.7,4,6)),lambda:qosh(S_(150,55,.25,.9,6),N_(.05,.8,2,7),kech(S_(900,300,.08,.3),.01)),lambda:qosh(N_(.13,.9,7,5),S_(320,70,.2,.7,6)),lambda:qosh(S_(120,38,.5,1,4),ton(lambda t:640-300*t,.35,.25,en=7)),lambda:qosh(N_(.05,.9,2,8),kech(N_(.07,.6,5,6),.03),S_(260,60,.22,.7)),lambda:qosh(S_(95,60,.3,.9,5),*[ton(f,.5,.12,en=8) for f in(523,1307,2093)]),lambda:qosh(S_(400,90,.12,.8,4),kech(S_(170,50,.3,.8),.05))],
 shuv=[lambda:shamol(),lambda:shamol(.32,5,.3,.6),lambda:shamol(.28,18,.45,1.6),lambda:qosh(shamol(.26,8,.25),S_(300,900,.22,.12,1)),lambda:qosh(shamol(.3,12,.3),S_(1200,350,.26,.12,1)),lambda:shamol(.18,4,.3,2)],
 prujina=[lambda:Z.boing(),lambda:ton(lambda t:260+120*np.sin(2*np.pi*(18-20*t)*t),.5,.4),lambda:ton(lambda t:150+500*t+60*np.sin(2*np.pi*22*t),.4,.38),lambda:qosh(*[kech(S_(300+q*70,190+q*50,.11,.4,3),q*.1) for q in range(4)]),lambda:ton(lambda t:420*np.exp(-2*t)+50*np.sin(2*np.pi*15*t),.55,.4),lambda:ton(lambda t:700-500*t+90*np.sin(2*np.pi*11*t),.45,.32,'kv')],
 yiqil=[lambda:S_(1500,260,.5,.25,1),lambda:ton(lambda t:1100-900*t+40*np.sin(2*np.pi*9*t),.6,.22,en=1),lambda:qosh(*[kech(S_(900-q*130,760-q*120,.09,.25,2),q*.085) for q in range(6)]),lambda:S_(700,120,.45,.3,1)],
 chiqish=[lambda:S_(300,1300,.35,.22,1),lambda:qosh(*[kech(S_(400+q*140,480+q*160,.08,.25,2),q*.07) for q in range(5)]),lambda:ton(lambda t:300+1500*t*t*4,.4,.22,en=1),lambda:S_(180,900,.25,.3,1)],
 pop=[lambda:S_(500,1500,.1,.4,2),lambda:qosh(S_(900,400,.07,.4,2),N_(.03,.2,2,8)),lambda:S_(300,1100,.08,.45,3),lambda:Z.pluck(84,.2,.4),lambda:qosh(S_(650,1300,.06,.35),kech(S_(800,1700,.06,.35),.08))],
 kulgili=[lambda:qosh(*[kech(ton(lambda t,f=f:f*(1-.15*t*3),.26 if j<3 else .7,.22,'kv',2),j*.27) for j,f in enumerate((311,294,277,262))]),lambda:ton(lambda t:500-380*t,.7,.25,'kv',1),lambda:qosh(Z.pluck(48,.4,.4),kech(Z.pluck(43,.6,.4),.25)),lambda:qosh(*[kech(S_(240,150,.1,.35),j*.16) for j in range(3)])],
)
SFXD=dict(whistle=lambda:qosh(*[ton(lambda t,f=f:f+110*np.sign(np.sin(2*np.pi*32*t)),.6,.12,en=.3) for f in(2850,2920)]),boing=lambda:O('prujina'),pop=lambda:O('pop'),boom=lambda:qosh(O('zarba'),N_(.9,.8,14,5)),thud=lambda:O('zarba')*.8,whoosh=lambda:O('shuv'),fail=lambda:O('kulgili'),
 cheer=lambda:qosh(shov(1.6,.12),.6*xor('x')),boo=lambda:.6*xor('s'),gasp=lambda:.7*xor('o'),laugh=lambda:.65*xor('kul'),
 cricket=lambda:ketma(*[qosh(*[kech(S_(4300,4200,.035,.1,1),j*.055) for j in range(4)],np.zeros(int(.6*R))) for _ in range(2)]),drum=lambda:qosh(*[kech(S_(130,58,.28,.6,5),i*TN.u(.1,.14)) for i in range(5)]),bell=lambda:sum(ton(f,.9,.14) for f in(1760,2637,3520)),
 honk=lambda:qosh(ton(415,.35,.2,'kv',1),ton(520,.35,.15,'kv',1)),splash=lambda:qosh(N_(.7,.5,5,4),*[kech(S_(500,1200,.06,.2),.2+j*.09) for j in range(4)]),magic=lambda:qosh(*[kech(Z.pluck(72+m,.7,.2),i*.055) for i,m in enumerate(TN('mg',[(0,4,7,12,16,19,24),(24,19,16,12,19,24,28),(0,2,4,6,8,10,12),(0,7,12,19,24,31)]))]),heartbeat=lambda:qosh(*[kech(S_(90,45,.2,.9,4),s) for s in(0,.17,.75,.92)]),
 scratch=lambda:qosh(S_(900,150,.18,.4,1),kech(S_(200,1100,.14,.4,1),.17),N_(.32,.25,3,2)),slide=lambda:O('yiqil'),bird=lambda:TN('qush',[Z.chirp,lambda:qosh(*[kech(S_(3200,2400,.09,.2,2),j*.14) for j in range(4)]),lambda:qosh(S_(2000,2900,.2,.2,1),kech(S_(2900,2100,.25,.2,1),.24))])(),cash=lambda:qosh(N_(.05,.4,2,6),kech(Z.pluck(88,.6,.25),.06),kech(Z.pluck(93,.7,.25),.13)),
 siren=lambda:ton(lambda t:700+260*np.sin(2*np.pi*1.3*t),1.6,.2,en=.5),glass=lambda:qosh(N_(.25,.4,2,7),*[kech(S_(f,f*.97,.3,.14,5),i*.03) for i,f in enumerate((3100,4200,2500,5200))]),
 knock=lambda:qosh(*[kech(qosh(S_(300,160,.07,.7),N_(.03,.3,4,8)),j*.17) for j in range(3)]),door=lambda:qosh(ton(lambda t:240+160*t+30*np.sin(2*np.pi*27*t),.5,.18,'kv',1),kech(S_(140,60,.2,.8),.5)),clock=lambda:qosh(*[kech(S_(2400 if j%2 else 1900,1500,.03,.4,3),j*.3) for j in range(5)]),phone=lambda:qosh(*[kech(ton(lambda t:1000+250*np.sign(np.sin(2*np.pi*22*t)),.35,.16,'kv',.5),j*.5) for j in range(2)]),engine=lambda:ton(lambda t:55+45*t+8*np.sin(2*np.pi*13*t),1.2,.4,'kv',.8),
 dog=lambda:qosh(*[kech(Z.ovoz((330,520,260),.14,'oa',.4,.6),j*.24) for j in range(2)]),cat=lambda:Z.ovoz((620,880,520),.6,'ieau',0,.45),cow=lambda:Z.ovoz((150,170,130),1.1,'muo',.2,.5),rooster=lambda:Z.ovoz((500,700,620,950,600),1.0,'uiuio',.2,.4),duck=lambda:qosh(*[kech(Z.ovoz((300,250),.13,'ea',.8,.5),j*.19) for j in range(3)]),monkey=lambda:qosh(*[kech(Z.ovoz((500+j*60,760+j*60),.1,'ua',0,.45),j*.14) for j in range(5)]),
 thunder=lambda:qosh(N_(1.6,.9,40,3),N_(.2,.5,6,4)),wind=lambda:shamol(1.4,26,.5),bubble=lambda:qosh(*[kech(S_(TN.u(300,600),TN.u(800,1400),.07,.35,2),j*.1) for j in range(6)]),squeak=lambda:qosh(S_(1500,2300,.09,.3,1),kech(S_(2200,1600,.1,.3,1),.13)),crunch=lambda:qosh(*[kech(N_(.06,.6,4,5),j*.07) for j in range(3)]),slurp=lambda:qosh(S_(300,1100,.5,.2,1),N_(.5,.3,6,1)),snap=lambda:N_(.03,.8,2,8),trumpet=lambda:qosh(*[kech(ton(f,.16 if j<3 else .5,.3,'kv',1.5),j*.15) for j,f in enumerate((392,392,392,523))]),rattle=lambda:qosh(*[kech(N_(.03,.4,3,6),j*.05) for j in range(9)]),zap=lambda:ton(lambda t:1800*np.exp(-6*t)+300*np.sin(2*np.pi*60*t),.35,.3,'kv',2),steam=lambda:N_(.9,.35,2,2))
SFX=list(SFXD)
def O(n): return xil(TN(n,OILA[n])())
def sfx(n): return xil(SFXD[n](),.88,1.16)
POL=dict(snow=lambda:N_(.09,.4,7,3),forest=lambda:qosh(N_(.06,.3,3,5),S_(200,110,.07,.12)),desert=lambda:N_(.1,.35,12,3),beach=lambda:N_(.1,.35,12,3),space=lambda:S_(500,900,.1,.16,2),park=lambda:N_(.06,.25,5,5))
def qadam(joy,P): k=TN('qd',[1,1.18,.88,1.32,.95,1.08]); y=POL[joy]() if joy in POL else TN('qadam',[lambda:Z.qadam(P*k),lambda:qosh(S_(380*P,200*P,.05,.2),N_(.03,.15,3,7)),lambda:S_(200*P,110*P,.08,.26),lambda:Z.pluck(55+int(6*P*k),.1,.24)])(); return xil(y)
def fraza(M,t,who,tur,cho=1.,g=1.):
    v,p=OVOZ[who]; M.v(t,g*gap(TN(tur,POOL[tur]),v,p*TN('p'+who,[.93,.98,1.03,1.08,1.13]),round(cho*TEZ,2)))
def harakat_tovush(M,a,t0,d,joy):
    w,act=a['who'],a['act']; h=t0+.42*d; P=dict(slim=1.4,cap=.9,boss=1.,girl=1.6)[w]; f=dict(slim=520,cap=235,boss=270,girl=640)[w]*TN.u(.9,1.12)
    mu=lambda pts,dr,v,g=.5:M.v(t0+.08,Z.ovoz([f*x*TN.u(.9,1.12) for x in pts],dr,v,.2 if f<300 else 0,g)); qad=lambda st,b,g:[M(t0+st*i,qadam(joy,P)*g) for i in range(int(b/st)+1)]; F=lambda t,tur,cho=1.,g=1.:fraza(M,t,w,tur,cho,g)
    if act in('walk','walk_in','carry','walk_away'): qad(.35,d*(.7 if act=='walk_in' else .95),.9)
    elif act in('run','run_in','run_away','chase'): qad(.15,d*(.5 if act=='run_in' else .95),.8); act=='run_in' and M(t0+d*.5,O('shuv')); act=='run_away' and F(t0+.2,'fly',.8,.8)
    elif act=='sneak': [M(t0+.55*i,Z.pluck(TN('sn',[40,43,45,47,42,38]),.2,.35)) for i in range(int(d/.55)+1)]
    elif act=='jump': [M(t0+.52*i,O('chiqish')) for i in range(int(d/.52)+1)]; F(t0+.1,'yay')
    elif act=='talk': F(t0+.08,'talk'); d>2 and F(t0+1.15,'talk',.9)
    elif act=='shout': F(t0+.05,'hey',1,1.1)
    elif act=='laugh': F(t0+.05,'laugh')
    elif act=='cry': mu((1.3,1.5,1.1,1.35,1),min(1.6,d-.1),TN('yg',['uaua','aeaea','oaoa','uauiua']),.6)
    elif act=='think': F(t0+.1,'hmm',1.15)
    elif act=='idea': M(t0+.25*d,TN('g\'oya',[lambda:sfx('bell'),lambda:sfx('magic'),lambda:O('pop')])()); F(t0+.25*d+.1,'aha')
    elif act in('scared','shock'): F(t0+.08,act); act=='shock' and M(t0+.03,TN('shk',[lambda:O('prujina'),lambda:sfx('scratch'),lambda:O('chiqish'),lambda:sfx('trumpet')])()*.7)
    elif act=='shiver': mu((1,1.05,1),min(d-.1,1.5),'uiuiuiuiui',.35); M(t0+.1,sfx('rattle')*.6)
    elif act=='celebrate':
        M(t0+.1,O('shuv')); M(h,O('zarba'))
        F(h+.04,'yay',1.4,1.1)
        M(h+.15,.4*xor('x'))
    elif act in('punch','push','kick'): M(h-.25,O('shuv')); M(h,O('zarba')); F(h-.12,'hop',.8)
    elif act=='launched': M(h,O('chiqish')); F(h+.05,'fly',1.3)
    elif act in('fall','slip','faint'): act=='slip' and M(t0+.2*d,sfx('squeak')); M(t0+.28*d+.3,O('zarba')); F(t0+.28*d,'fall'); M(t0+.28*d+.5,TN('yq',[lambda:O('prujina'),lambda:sfx('glass'),lambda:O('pop'),lambda:sfx('rattle')])()*.6)
    elif act=='sleep': [M.v(t0+.1+1.3*i,Z.ovoz([f*x for x in((.55,.5) if i%2 else (.7,.62,.8))],.6,'ou'[i%2],.3,.4)) for i in range(int(d/1.3)+1)]
    elif act=='eat': [M(t0+.15+.52*i,TN('ye',[lambda:N_(.09,.4,5,5),lambda:sfx('crunch')*.6,lambda:N_(.12,.35,9,4)])()) for i in range(int(d/.52))]; F(t0+.5,'mmm',1.1,.9)
    elif act=='hold_up': M(t0+.1,TN('hu',[lambda:sfx('magic'),lambda:sfx('trumpet'),lambda:sfx('bell')])())
    elif act=='dizzy': M(t0,O('yiqil')*.6); F(t0+.2,'dizzy',1.2,.9)
    elif act=='stomp': [M(t0+.285*i,O('zarba')*.5) for i in range(int(d/.285))]; F(t0+.1,'grr',1.1)
    elif act=='write': [M(t0+.22*i,xil(N_(.12,.16,2,3),.7,1.4)) for i in range(int(d/.22))]
    elif act=='taunt': F(t0+.2,'taunt')
    elif act=='clap': [M(t0+.31*i,xil(N_(.05,.45,3,8))) for i in range(int(d/.31))]
    elif act in('fly','float'): M(t0,shamol(min(d,1.4),20,.35))
    elif act=='pull': M(t0+.1,sfx('squeak')); F(t0+.15,'effort',1.2)
    elif act=='dance': [M(t0+.25*i,xil(N_(.04,.25,2,8),.6,1.5)) for i in range(int(d/.25))]; d>1.8 and F(t0+.5,'yay')
    elif act=='facepalm': M(t0+.42,xil(N_(.06,.7,3,8))); F(t0+.6,'ugh',1.1)
    elif act=='point': M(t0+.12,O('pop'))
    elif act=='climb': [M(t0+.24*i,O('pop')*.6) for i in range(int(d/.24))]
    elif act=='hug': F(t0+.4,'aww',1.1)
    elif act=='wave': F(t0+.2,'hi')
    elif act=='sky_point': M(t0+.2,sfx('magic'))
class Buslar:
    """effects, voices and stereo music on their own tracks; mixed in short blocks to spare memory"""
    def __init__(s,D): s.n=int(D*R)+R; s.B={k:np.zeros(s.n,np.float32) for k in 'fv'}; s.m=np.zeros((s.n,2),np.float32)
    def _q(s,b,at,x):
        i=max(0,int(at*R)); e=min(s.n,i+len(x))
        if e>i: s.B[b][i:e]+=x[:e-i]
    def __call__(s,at,x): s._q('f',at,x)
    def v(s,at,x): s._q('v',at,x)
    def save(s,yol,D):
        n=int(D*R); q=882; e=np.array([np.sqrt(np.mean(s.B['v'][i:i+q]**2)+.25*np.mean(s.B['f'][i:i+q]**2)) for i in range(0,n,q)],np.float32); e=np.convolve(np.clip(e/.1,0,1),np.ones(11)/11,'same')
        def blok(i):
            j=min(n,i+R*5); t=np.arange(i,j); du=np.interp(t,np.arange(len(e))*q,e).astype(np.float32)[:,None]; och=np.interp(t/R,[0,musiqa.OCH-1.5,musiqa.OCH],[1.9,1.7,1.]).astype(np.float32)[:,None]
            return (1.5*s.B['v'][i:j]+.95*s.B['f'][i:j])[:,None]+s.m[i:j]*och*(1-.6*du)
        # one loud, clean master: cut rumble, lift the range small speakers play, squeeze, limit
        fl='highpass=f=75,equalizer=f=2800:t=q:w=1.1:g=4,acompressor=threshold=-24dB:ratio=5:attack=4:release=90:makeup=5,volume=%.2fdB,alimiter=limit=0.89:attack=2:release=40:level=0'
        def usta(db,chiq): 
            P=subprocess.Popen([FF,'-y','-hide_banner','-f','f32le','-ar',str(R),'-ac','2','-i','-','-af',(fl%db)+',ebur128',*chiq],stdin=subprocess.PIPE,stderr=subprocess.PIPE,stdout=subprocess.DEVNULL); import threading; er=[]; th=threading.Thread(target=lambda:er.append(P.stderr.read())); th.start()
            for i in range(0,n,R*5): b=blok(i); i+R*5>=n and b[-R//5:].__imul__(np.linspace(1,0,R//5,dtype=np.float32)[:,None]); P.stdin.write(b.astype(np.float32).tobytes())
            P.stdin.close(); P.wait(); th.join(); import re; return float(re.findall(rb'I:\s+(-?[\d.]+) LUFS',er[0])[-1])
        db=0.
        for _ in range(3):
            x=usta(db,['-f','null','-']); db+=MAQSAD-x
            if abs(MAQSAD-x)<.6: break
        s.lufs=usta(db,['-c:a','pcm_s16le',yol]); print('balandlik',s.lufs,'LUFS')
def tayyorla(reja):
    """fetch every voice this film may need at once instead of one by one"""
    J=dict(talk='talk',jump='yay',shout='hey',laugh='laugh',think='hmm',idea='aha',scared='scared',shock='shock',run_away='fly',launched='fly',punch='hop',push='hop',kick='hop',fall='fall',slip='fall',faint='fall',eat='mmm',dizzy='dizzy',stomp='grr',taunt='taunt',pull='effort',dance='yay',celebrate='yay',facepalm='ugh',hug='aww',wave='hi',fight='fight'); L=set()
    for s in reja['shots']:
        for a in s['actors']:
            if a['act'] in J: L|={(x,OVOZ[a['who']][0]) for x in POOL[J[a['act']]]}
        if s['type']=='tv': L|={(x,OVOZ['slim'][0]) for x in POOL['tv']}|{(x,OVOZ['cap'][0]) for x in POOL['tv2']}
    L|={(x,v) for k in OLO.values() for x in k for v in(G_,'en-US-AriaNeural')}; L=[q for q in L if not os.path.exists(_yol(*q))]
    with ThreadPoolExecutor(8) as P: list(P.map(lambda q:ol(*q),L))
def nutq(reja):
    """start times; spoken lines of older plans turn into wordless chatter"""
    t=0
    for s in reja['shots']:
        for q in s['say']:
            for a in s['actors']:
                if a['who']==q['who'] and a['act'] in('stand','freeze','point'): a['act']='talk'
        s['say']=[]; s['t0']=t; t+=s['d']
    return t
def yasa(reja,yol):
    global TN
    TN=Tanla(zlib.crc32(json.dumps(reja['shots'],sort_keys=True).encode())); tayyorla(reja); D=nutq(reja); T=[s['t0'] for s in reja['shots']]; M=Buslar(D+1); musiqa.chal(M.m,reja,T,D); pj=None; marta={}
    for i,s in enumerate(reja['shots']):
        t,d=s['t0'],s['d']; ty=s['type']; acts=[a['act'] for a in s['actors']]
        if s['place']!=pj and i: M(t-.1,O('shuv'))
        pj=s['place']
        if s['move'] in('whip','crash_zoom'): M(t+(.2 if s['move']=='crash_zoom' else 0),O('shuv'))
        if s['place'] in('stadium','ring','stadium_outside') or ty=='crowd': M(t,shov(d,{'x':.085,'o':.045,'s':.02}[s['crowd']]*(1.3 if ty=='crowd' else .8)))
        if ty=='crowd': M(t+.1,sfx({'x':'cheer','o':'gasp','s':'boo'}[s['crowd']]))
        elif ty=='insert': M(t,O('shuv')); M(t+.1,TN('ins',[lambda:sfx('magic'),lambda:O('pop'),lambda:sfx('bell'),lambda:O('prujina'),lambda:sfx('drum')])()*.7)
        elif ty=='split': M(t,O('shuv')); M(t+.1,TN('spl',[lambda:sfx('drum'),lambda:sfx('scratch'),lambda:sfx('trumpet'),lambda:O('zarba')])()*.8)
        elif ty=='tv': fraza(M,t+.45*d,'slim','tv'); fraza(M,t+.45*d+.15,'cap','tv2',1,.8)
        if s['place'] in('park','forest','beach') and s['time']=='day' and i%3==0: M(t+.2,sfx('bird')*.4)
        if s['time']=='night' and s['place'] in('park','forest','street') and i%3==0: M(t,sfx('cricket')*.5)
        if ty in('scene','top'):
            for a in s['actors']: harakat_tovush(M,a,t,d,s['place'])
            if 'fight' in acts:
                for k in range(int(d/.25)): M(t+.05+k*.25,O(TN('jg',['zarba','prujina','shuv','zarba','pop','yiqil']))*.65)
                fraza(M,t+.25,'slim','fight'); d>1.6 and fraza(M,t+1.1,'cap','fight')
        for b in s['props'] if ty=='scene' else ():
            m=b['m']; h=t+.42*d
            if m=='fall_down': M(t,O('yiqil')*.9); M(h,O('zarba')*min(1.1,.5+b['h']/250))
            elif m=='explode': M(t+.45*d,sfx('boom'))
            elif m=='bounce': [M(t+.26+.523*k,O('prujina')*.6) for k in range(int(d/.523))]
            elif m in('fly_in','fly_away','kicked'): M(h if m=='kicked' else t,O('shuv'))
            elif m in('drive_in','drive_through'): M(t,xil(N_(d*.9,.25,60,1))); M(t+.3,sfx(TN('mash',['honk','engine','engine']))*.6)
            elif m=='roll_in': M(t,sfx('rattle')*.6)
            elif m in('grow','shrink'): M(t+.15*d,O('chiqish' if m=='grow' else 'yiqil'))
            elif m=='float': M(t,sfx('bubble')*.5)
        if 'rain' in s['fx']: M(t,N_(d,.09,3,.1))
        if 'lightning' in s['fx']: M(t+.1,sfx('thunder')*.7)
        if 'fire' in s['fx']: M(t,N_(d,.12,9,.2))
        for k,n in enumerate(s['sfx']):
            marta[n]=marta.get(n,0)+1
            if marta[n]<=(2 if n not in('boom','thud','whoosh','boing','pop','slide') else 9): M(t+.1+k*.35,sfx(n)*.9)          # a joke sound works twice at most
        if s.get('iris'): M(t+d-.6,O('yiqil')*.7)
    M.save(yol,D); return D
