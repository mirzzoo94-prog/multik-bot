"""Wordless voices, effects and music, all synthesised."""
import numpy as np, wave
R=44100
V=dict(a=(800,1250),o=(480,850),u=(330,720),i=(300,2300),e=(480,1900),m=(220,900))
def ovoz(f,dur,v,growl=0,g=.5):
    """f: pitch points, v: string of vowels glided through."""
    n=int(dur*R); t=np.linspace(0,1,n); t2=np.arange(n)/R
    f0=np.interp(t,np.linspace(0,1,len(f)),f)*(1+.018*np.sin(2*np.pi*6*t2))
    ph=2*np.pi*np.cumsum(f0)/R; k=np.linspace(0,1,len(v)) if len(v)>1 else [0]
    F=[np.interp(t,k,[V[c][q] for c in v]) for q in(0,1)]; x=np.zeros(n)
    for h in range(1,36):
        fr=h*f0; a=np.exp(-((fr-F[0])/170)**2)+.6*np.exp(-((fr-F[1])/230)**2)+.07*np.exp(-((fr-2900)/500)**2)+.05/h
        x+=np.where(fr<9000,a,0)*np.sin(h*ph)
    if growl: x*=1+growl*np.sin(2*np.pi*31*t2)
    env=np.minimum(1,np.minimum(t2/.025,(dur-t2)/.07)); x*=env
    return g*x/(abs(x).max()+1e-9)
def sweep(a,b,dur,g=.4,dec=4):
    n=int(dur*R); t=np.arange(n)/R; f=np.geomspace(a,b,n)
    return g*np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-dec*t/dur)*np.minimum(1,t/.004)
def nois(dur,g=.3,k=20,dec=5):
    n=int(dur*R); x=np.random.default_rng(1).normal(size=n+k); x=np.convolve(x,np.ones(k)/k,'valid')[:n]
    return g*x/abs(x).max()*np.exp(-dec*np.arange(n)/n)
def qadam(p=1): return sweep(260*p,120*p,.09,.22)
def guppi(): y=sweep(170,45,.35,.8,5); z=nois(.35,.3,30,9); return y+z[:len(y)]
def boing():
    n=int(.55*R); t=np.arange(n)/R; f=190+170*t/.55+70*np.sin(2*np.pi*13*t)*np.exp(-4*t)
    return .4*np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-5*t)
def chirp(): return np.concatenate([np.concatenate([sweep(2300,3600,.07,.22,2),np.zeros(1800)]) for _ in range(3)])
def pluck(m,d=.3,g=.12):
    t=np.arange(int(d*R))/R; f=440*2**((m-69)/12)
    return g*(np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t)+.15*np.sin(6*np.pi*f*t))*np.exp(-11*t)*np.minimum(1,t/.003)
class Miks:
    def __init__(s,dur): s.b=np.zeros(int(dur*R)+R)
    def __call__(s,at,x):
        i=int(at*R); e=min(len(s.b),i+len(x)); s.b[i:e]+=x[:e-i]
    def save(s,path,dur):
        x=s.b[:int(dur*R)]; x=np.tanh(x*1.1); x=x/abs(x).max()*.89; x[-R//3:]*=np.linspace(1,0,R//3)
        with wave.open(path,'wb') as w: w.setparams((1,2,R,0,'NONE','x')) or w.writeframes((x*32767).astype('<i2').tobytes())
