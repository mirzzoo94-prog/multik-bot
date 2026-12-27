"""Run the bot on GitHub Actions: python bulut.py
A scheduled run answers what is waiting, stays while there is work or a conversation, then stops.
Scenarios and chats are kept in holat.bin, encrypted with the HOLAT_KALIT secret, because the repository is public."""
import hashlib, io, os, subprocess, sys, tarfile, threading, time, traceback
import bot
FAYL=os.path.join(bot.ROOT,'holat.bin'); SUHBAT=40*60; CHEGARA=5*3600
def _ssl(b,*a):
    if not os.environ.get('HOLAT_KALIT'): sys.exit('HOLAT_KALIT yoq')
    r=subprocess.run(['openssl','enc','-aes-256-cbc','-pbkdf2','-iter','200000',*a,'-pass','env:HOLAT_KALIT'],input=b,capture_output=True)
    if r.returncode: raise RuntimeError('shifr xatosi')
    return r.stdout
def ich():
    """newest 20 projects are enough for later changes"""
    F=[bot.HOLAT]+[f for n in sorted(map(int,bot.st['loyiha']),reverse=True)[:20] for f in (os.path.join(bot.DATA,f'{n}.json'),os.path.join(bot.DATA,f'{n}.json.raw'))]; b=io.BytesIO()
    with tarfile.open(fileobj=b,mode='w:xz') as t: [t.add(f,os.path.basename(f)) for f in F if os.path.exists(f)]
    return b.getvalue()
def och():
    if not os.path.exists(FAYL): return
    os.makedirs(bot.DATA,exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(_ssl(open(FAYL,'rb').read(),'-d')),mode='r:xz') as t: t.extractall(bot.DATA,filter='data')
    bot.st.clear(); bot.st.update(bot.yukla())
def yop():
    with bot.qulf: bot.saqla(); b=ich()
    open(FAYL,'wb').write(_ssl(b,'-salt'))
    if not os.environ.get('GITHUB_ACTIONS'): return
    g=lambda *a:subprocess.run(['git',*a],cwd=bot.ROOT,capture_output=True).returncode
    g('add','holat.bin')
    if g('commit','-q','-m','holat')==0:
        for _ in range(4):
            if g('push','-q')==0: return
            g('pull','-q','--rebase','-X','theirs') and g('rebase','--abort'); time.sleep(2)          # our newer state wins
        print('holat saqlanmadi')
def sir(): return hashlib.sha256(('qongiroq'+os.environ['HOLAT_KALIT']).encode()).hexdigest()
def qongiroq(yoq):
    """while we run we read messages ourselves; when we leave, Telegram rings the bell for the next one"""
    url=os.environ.get('QONGIROQ','')
    if not yoq:          # how the last knock went; deleting the webhook erases it
        w=bot.tg('getWebhookInfo') or {}; print('taqillash: bor',bool(w.get('url')),'kutgan',w.get('pending_update_count'),'xato',w.get('last_error_message'),round(time.time()-w['last_error_date']) if w.get('last_error_date') else '-','s oldin'); bot.tg('deleteWebhook',drop_pending_updates=False)
    elif url: print('qongiroq',bool(bot.tg('setWebhook',url=url+'/t',secret_token=sir(),allowed_updates=['message','callback_query'],max_connections=1)))
    if yoq and url and (time.time()/3600+5)%24>=7:          # the first run of the morning wakes the bell; it then stays awake by itself
        try: bot.requests.get(url,timeout=60)
        except bot.requests.RequestException as x: print('qongiroq uxlayapti',type(x).__name__)
def asosiy():
    qongiroq(False)
    try: _asosiy()
    finally: qongiroq(True)
def _asosiy():
    if not bot.TOKEN or not bot.EGA: sys.exit('TELEGRAM_TOKEN va OWNER_ID kerak')
    och(); t0=time.time(); oxirgi=0; yozildi=time.time(); eski=None
    threading.Thread(target=bot.ishchi,daemon=True).start(); [threading.Thread(target=bot.ishchi,args=(Q,),daemon=True).start() for Q in(bot.GAP,bot.REJA)]
    for n,L in bot.st['loyiha'].items():                     # finish what an interrupted run left behind, twice at most
        if L['holat'] in('navbat','video','yangi'):
            L['urinish']=L.get('urinish',0)+1
            if L['urinish']>2: L['holat']='xato'; bot.ayt(L['chat'],"😕 Bu video ikki marta yasalmay qoldi. Senariyni biroz o'zgartirib qayta yuboring."); continue
            bot.navbat(L['chat'],bot.reja_ish if L['holat']=='yangi' else bot.video_ish,n); oxirgi=time.time()
    print('bot ishladi',flush=True); band=False
    while time.time()-t0<CHEGARA:
        r=bot.tg('getUpdates',offset=bot.st['offset'],timeout=25 if oxirgi else 3,allowed_updates=['message','callback_query'])
        for u in r or []:
            bot.st['offset']=u['update_id']+1; oxirgi=time.time()
            try: bot.ishla(u)
            except Exception: traceback.print_exc()
        if r is None: time.sleep(5)
        ish=bot.ishlar()
        if ish or band: oxirgi=time.time()                   # the conversation clock starts again when the work is done
        band=bool(ish); h=repr(bot.st)
        if h!=eski and (r or time.time()-yozildi>30): yop(); eski=h; yozildi=time.time()
        if not ish and time.time()-oxirgi>SUHBAT: break
    yop(); print('tugadi',round(time.time()-t0),'s')
if __name__=='__main__': asosiy()
