"""Render a checked storyboard to an mp4: python -m multik.yasa plan.json out.mp4"""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time
from multiprocessing import Pool
import imageio_ffmpeg
from . import kamera
from .chizma import S, FPS
FF=imageio_ffmpeg.get_ffmpeg_exe()
VERS='3'          # raise when the look or the sound changes
def olcham(tur): kamera.W,kamera.H=(720,1280) if tur=='short' else (1280,720)
def _bitta(a):
    reja,i,yol=a; olcham(reja['tur']); from .rejissor import kadr
    W,H=kamera.W,kamera.H; s=reja['shots'][i]; n=round(s['d']*FPS); oldin=None
    p=subprocess.Popen([FF,'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{round(W*S)}x{round(H*S)}','-r',str(FPS),'-i','-','-vf',f'scale={W}:{H}:flags=area','-c:v','libx264','-preset','veryfast','-crf','21' if reja['tur']=='short' else '24','-threads','1','-pix_fmt','yuv420p',yol],stdin=subprocess.PIPE)
    for k in range(n):
        try: b=kadr(reja,i,k/FPS).tobytes(); oldin=b
        except Exception as x:
            if k==0 or oldin is None: print('kadr xato',i,s['type'],type(x).__name__,x)
            b=oldin or bytes([28,26,34])*(round(W*S)*round(H*S))
        p.stdin.write(b)
    p.stdin.close(); p.wait(); return i
def _butun(f): return os.path.exists(f) and b'moov' in open(f,'rb').read()          # an interrupted clip has no index
def _tovush(a):
    from . import tovush
    D=tovush.yasa(*a); return D,a[0]
def bosh_mb():
    if os.name!='nt': return 9999
    import ctypes
    class M(ctypes.Structure): _fields_=[('n',ctypes.c_ulong),('l',ctypes.c_ulong)]+[(k,ctypes.c_ulonglong) for k in 'abcdefg']
    m=M(); m.n=ctypes.sizeof(M); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.b/1e6
def yasa(reja,chiqish,ishchi=None,xabar=None):
    """work files live in a folder named after the plan, so a stopped render carries on where it was"""
    t0=time.time(); olcham(reja['tur'])
    reja['shots']=[s for s in reja['shots'] if s['type']!='impact']          # plans from before: no words on screen
    if os.name=='nt': import ctypes; ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)      # no sleep while rendering
    d=os.path.join(os.environ.get('MULTIK_TMP') or tempfile.gettempdir(),'ish_'+hashlib.md5((VERS+json.dumps(reja,sort_keys=True)).encode()).hexdigest()[:12]); os.makedirs(d,exist_ok=True); wav=os.path.join(d,'a.wav'); vaqt=os.path.join(d,'vaqt.json')
    if os.path.exists(vaqt): reja=json.load(open(vaqt,encoding='utf8')); D=sum(s['d'] for s in reja['shots'])
    else:
        with Pool(1) as P: D,reja=P.apply(_tovush,((reja,wav),))          # own process: its memory is freed before drawing
        json.dump(reja,open(vaqt+'.t','w',encoding='utf8')); os.replace(vaqt+'.t',vaqt)
    n=len(reja['shots']); F=[os.path.join(d,f'{i:03}.mp4') for i in range(n)]; L=sorted(((reja,i,F[i]) for i in range(n) if not _butun(F[i])),key=lambda q:-reja['shots'][q[1]]['d']); k=n-len(L); w=min(ishchi or os.cpu_count(),max(1,int(bosh_mb()//330)))
    print('tovush',round(time.time()-t0),'s; uzunlik',round(D,1),'; tayyor',k,'; ishchi',w,flush=True)
    if L:
        with Pool(w,maxtasksperchild=25) as P:
            for _ in P.imap_unordered(_bitta,L): k+=1; xabar(k,n) if xabar else print(f'sahna {k}/{n}',flush=True)
    open(os.path.join(d,'l.txt'),'w').write(''.join(f"file '{i:03}.mp4'\n" for i in range(n)))
    subprocess.run([FF,'-y','-loglevel','error','-f','concat','-safe','0','-i',os.path.join(d,'l.txt'),'-i',wav,'-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',chiqish],check=True)
    lim=47e6
    if os.path.getsize(chiqish)>lim:        # Telegram bots may send 50 MB
        kb=int(lim*8/D/1000)-190; q=chiqish+'.s.mp4'; subprocess.run([FF,'-y','-loglevel','error','-i',chiqish,'-c:v','libx264','-preset','veryfast','-b:v',f'{kb}k','-maxrate',f'{int(kb*1.2)}k','-bufsize',f'{kb*2}k','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',q],check=True); os.replace(q,chiqish)
    shutil.rmtree(d,ignore_errors=True)
    print('tayyor',round(time.time()-t0),'s',round(os.path.getsize(chiqish)/1e6,1),'MB'); return D
if __name__=='__main__': yasa(json.load(open(sys.argv[1],encoding='utf8')),sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else None)
