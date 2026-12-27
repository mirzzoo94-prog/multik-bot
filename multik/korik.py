"""Contact sheets of a storyboard, so Claude can look at the film before it is drawn: python -m multik.korik plan.json folder"""
import json, os, sys
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont
from .yasa import olcham
def _k(a):
    r,i,q,o=a; olcham(r['tur']); from .rejissor import kadr
    try: return kadr(r,i,q*r['shots'][i]['d']).convert('RGB').resize(o)
    except Exception as x: print('kadr xato',i+1,type(x).__name__); return Image.new('RGB',o,'red')
def varaqlar(r,papka,ishchi=None):
    """short: two moments of every shot; long: one"""
    sh=r['tur']=='short'; o=(180,320) if sh else (320,180); ust,qat=(8,3) if sh else (5,6); n=len(r['shots'])-1
    z=0
    for s in r['shots']: s['t0']=z; z+=s['d']          # the sound stage sets this in a real render
    V=[(i,q) for i in range(n) for q in((.3,.75) if sh else (.6,))]; w,h=o[0]+4,o[1]+20; F=[]
    with Pool(ishchi or os.cpu_count(),maxtasksperchild=40) as P: K=P.map(_k,[(r,i,q,o) for i,q in V],chunksize=2)
    f=ImageFont.load_default(15)
    for b in range(0,len(V),ust*qat):
        S=Image.new('RGB',(ust*w,qat*h),'white'); D=ImageDraw.Draw(S)
        for j,((i,q),im) in enumerate(zip(V[b:b+ust*qat],K[b:b+ust*qat])): x,y=j%ust*w,j//ust*h; S.paste(im,(x+2,y+18)); D.text((x+4,y),f'{i+1}'+(' start' if q==.3 else ' end' if sh else ''),fill='black',font=f)
        p=os.path.join(papka,f'v{len(F)}.jpg'); S.save(p,quality=82); F.append(p)
    return F
if __name__=='__main__': os.makedirs(sys.argv[2],exist_ok=True); print('varaq',len(varaqlar(json.load(open(sys.argv[1],encoding='utf8')),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else None)))
