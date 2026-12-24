"""Professional music (Kevin MacLeod, incompetech.com, CC BY 4.0 - the credit goes into the YouTube text).
Every film opens with the same theme; later the score follows the mood, and the theme's own ending closes the film."""
import json, os, subprocess
import numpy as np, imageio_ffmpeg
R=44100; FF=imageio_ffmpeg.get_ffmpeg_exe(); PAPKA=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'musiqa_fon')
MAVZU='Le Grand Chase'; OCH=9.                    # seconds of theme that open every film
TREK=dict(happy=[MAVZU,'Onion Capers','March of the Spoons'],sneaky=['Hidden Agenda','Marty Gots a Plan','Umbrella Pants'],tense=['Krampus Workshop','Division'],sad=['Heartbreaking'],epic=['Strength of the Titans','Darkling'])
_M=os.path.join(PAPKA,'malumot.json'); _u=json.load(open(_M)) if os.path.exists(_M) else {}
def yol(n): return os.path.join(PAPKA,n+'.mp3')
def _oqi(n,bosh,d): 
    b=subprocess.run([FF,'-v','error','-ss',f'{bosh:.3f}','-t',f'{d:.3f}','-i',yol(n),'-f','f32le','-ac','2','-ar',str(R),'-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32).reshape(-1,2).copy()
def malumot(n):
    """(first audible second, last audible second, loudness)"""
    if n not in _u:
        b=subprocess.run([FF,'-v','error','-i',yol(n),'-f','f32le','-ac','1','-ar','8000','-'],capture_output=True).stdout; x=np.frombuffer(b,np.float32); q=800; e=np.sqrt(np.add.reduceat(x**2,np.arange(0,len(x),q))/q); i=np.where(e>.012)[0]; _u[n]=(float(max(0,i[0]*.1-.02)),float((i[-1]+1)*.1),float(np.sqrt(np.mean(np.sort(e**2)[len(e)//2:]))))
        json.dump(_u,open(_M,'w'))
    return _u[n]
def qismlar(reja):
    """[(start,end,track)] - a tune plays at least ENG seconds, silences for jokes are kept"""
    t=0; L=[]; ENG=9 if reja['tur']=='short' else 13          # a tune gets time to breathe
    for s in reja['shots']:
        if s['type']=='end': break
        m='och' if t<OCH else s['music']
        if L and (L[-1][2]==m or m=='none' and t-L[-1][0]<6 or m!='none' and L[-1][2]!='none' and t-L[-1][0]<ENG): L[-1][1]=t+s['d']
        else: L.append([t,t+s['d'],m])
        t+=s['d']
    n={}; q=[]
    for a,b,m in L:
        if m=='none':
            if b-a<=4: continue
            m='sneaky'
        if m=='och': tr=MAVZU
        else: k=n.get(m,len(reja['shots'])%len(TREK[m]) if m!='happy' else 0); tr=TREK[m][k%len(TREK[m])]; n[m]=k+1
        q.append((a,b,tr))
    return q
def chal(buf,reja,T,D):
    """buf: float32 (n,2), filled in place"""
    joy={}
    for a,b,tr in qismlar(reja):
        s0,s1,rms=malumot(tr); p=joy.get(tr,s0); d=b-a+.35
        if p+d>s1-1: p=s0
        x=_oqi(tr,p,d); joy[tr]=p+b-a
        if not len(x): continue
        x*=.13/max(rms,.01); f=min(len(x)//2,int(.35*R)); r=np.linspace(0,1,f,dtype=np.float32)[:,None]; x[-f:]*=r[::-1]
        if a>0: x[:f//3]*=np.linspace(0,1,f//3,dtype=np.float32)[:,None]
        i=int(a*R); e=min(len(buf),i+len(x)); buf[i:e]+=x[:e-i]
    if reja['shots'][-1]['type']=='end':           # the real last bars of the theme land on THE END
        s0,s1,rms=malumot(MAVZU); d=min(3.2,reja['shots'][-1]['d']+.6); x=_oqi(MAVZU,s1-d,d)*(.13/rms); f=int(.25*R); x[:f]*=np.linspace(0,1,f,dtype=np.float32)[:,None]; i=max(0,int((D-.05-d)*R)); e=min(len(buf),i+len(x)); buf[i:e]*=.25; buf[i:e]+=x[:e-i]
def mualliflik(reja):
    L=[]; [L.append(t) for _,_,t in qismlar(reja) if t not in L]; L=L or [MAVZU]
    return 'Music: '+', '.join(f'"{t}"' for t in L)+' Kevin MacLeod (incompetech.com)\nLicensed under Creative Commons: By Attribution 4.0 License\nhttp://creativecommons.org/licenses/by/4.0/'
