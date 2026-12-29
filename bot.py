"""Multik bot: a scenario in, a finished cartoon out. Runs on this PC with long polling.
start: python bot.py      (.env holds TELEGRAM_TOKEN and OWNER_ID, .env.gemini holds GEMINI_API_KEY)"""
import json, os, re, socket, subprocess, sys, tempfile, threading, time, traceback, queue
import requests
ROOT=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(ROOT,'data'); TMP=os.path.join(ROOT,'tmp')
for f in ('.env','.env.gemini'):
    if os.path.exists(os.path.join(ROOT,f)):
        for l in open(os.path.join(ROOT,f),encoding='utf-8-sig'):
            if '=' in l and not l.startswith('#'): k,v=l.strip().split('=',1); os.environ.setdefault(k.strip(),v.strip().strip('"'))
os.environ['MULTIK_TMP']=TMP
from multik import senariy, musiqa, insta, suhbat
TOKEN=os.environ.get('TELEGRAM_TOKEN',''); EGA={int(x) for x in os.environ.get('OWNER_ID','').replace(' ','').split(',') if x}
HOLAT=os.path.join(DATA,'holat.json'); qulf=threading.RLock(); ISH=queue.Queue(); GAP=queue.Queue(); REJA=queue.Queue()          # storyboards are written while another film is drawn; GAP: chat answers do not wait behind a render
BULUT=bool(os.environ.get('GITHUB_ACTIONS'))
KB={'keyboard':[['💬 Suhbatlashib yasash'],['📱 Short','🎬 Long'],['ℹ️ Yordam']],'resize_keyboard':True}
NOM={'short':'📱 Short (tik, taxminan 1 daqiqa)','long':'🎬 Long (yotiq, 4-5 daqiqa)'}
YORDAM=("Salom! Men senariyingizdan multik yasayman 🎬\n\n1. 📱 Short yoki 🎬 Long ni tanlang.\n2. Senariyni yozing (o'zbekcha bo'laveradi).\n3. Men uni sahnalarga bo'lib, qisqacha aytib beraman. ✅ Yasa ni bossangiz, video tayyorlayman.\n\n"
 "💬 Suhbatlashib yasash: g'oyani oddiy gaplashib birga o'ylaymiz, keyin multikni ham gaplashib o'zgartirasiz.\n\nQahramonlar: 🧍 ozg'in (galstukli), 🧍 semiz (kepkali), 👧 qiz, 👨 bosh (mo'ylovli: hakam, o'qituvchi, politsiya, sotuvchi...).\n\n"
 "Video yoqmasa, ✏️ O'zgartir ni bosib nimani o'zgartirishni yozing.\nQahramonlar so'z aytmaydi, tovush va harakat bilan gaplashadi.\n\n"+("⏱ Birinchi javob 1-3 daqiqada keladi (bot uyg'onadi), keyin darrov javob beradi." if BULUT else "⏱ Short: 5-10 daqiqa, Long: 25-45 daqiqa.\n⚠️ Bot kompyuter yoniq paytda ishlaydi."))
def tg(method,files=None,**p):
    p={k:v for k,v in p.items() if v is not None}          # Telegram refuses null fields
    for a in range(4):
        op={}
        try:
            if files: op={k:(n,open(f,'rb'),m) for k,(n,f,m) in files.items()}
            r=requests.post(f'https://api.telegram.org/bot{TOKEN}/{method}',data=p if files else None,json=None if files else p,files=op or None,timeout=(30,900) if files else 70); j=r.json()
            if j.get('ok'): return j['result']
            if r.status_code==429: time.sleep(j.get('parameters',{}).get('retry_after',5)+1); continue
            print('telegram',method,j.get('description')); return None
        except (requests.RequestException,ValueError) as x: print('tarmoq',method,type(x).__name__); time.sleep(4)      # str(x) would show the token
        finally: [f.close() for _,f,_ in op.values()]
def ayt(c,t,**k): k.setdefault('reply_markup',KB); return tg('sendMessage',chat_id=c,text=t[:4000],**k)
def yukla():
    try: st=json.load(open(HOLAT,encoding='utf8'))
    except (FileNotFoundError,ValueError): st={}
    for k,v in dict(offset=0,chat={},loyiha={},n=0,guruh=[],azo={},sorov={}).items(): st.setdefault(k,v)
    return st
def saqla():
    with qulf:
        os.makedirs(DATA,exist_ok=True); json.dump(st,open(HOLAT+'.t','w',encoding='utf8'),ensure_ascii=False); os.replace(HOLAT+'.t',HOLAT)
st=yukla()
def tugma(n,tayyor=False): return {'inline_keyboard':[[{'text':'🔁 Qayta yasa' if tayyor else '✅ Yasa','callback_data':f'yasa:{n}'},{'text':"✏️ O'zgartir",'callback_data':f'ozg:{n}'}]]+([] if tayyor else [[{'text':'🎲 Boshqacha qil','callback_data':f'yana:{n}'},{'text':'❌ Bekor','callback_data':f'bekor:{n}'}]])}
RJ={}; OLD=[]; KUT=set(); LQ={}          # storyboards on their way per project; chats of the renders ahead; renders waiting for their storyboard; a lock per project
def lq(n):
    with qulf: return LQ.setdefault(str(n),threading.RLock())
def reja_ish(c,n,izoh=None):
    n=str(n)
    try:
        with lq(n): return _reja_ish(c,n,izoh)
    finally:
        with qulf: RJ[n]=max(0,RJ.get(n,0)-1)
def _reja_ish(c,n,izoh):
    L=st['loyiha'][str(n)]; p=os.path.join(DATA,f'{n}.json'); eski=None
    if izoh and os.path.exists(p+'.raw'): eski=json.load(open(p+'.raw',encoding='utf8'))
    tg('sendChatAction',chat_id=c,action='typing')
    suhbat.tanla('claude' if claude_bor(c) else 'gemini')
    try: r,raw=senariy.yoz_reja(L['matn']+('\n(Earlier wishes: '+'; '.join(L['izoh'])+')' if L['izoh'] else ''),L['tur'],eski,izoh)
    except senariy.Xato as x: return ayt(c,f"😕 Senariyni sahnalarga bo'lib bo'lmadi ({x}). Birozdan keyin qayta urinib ko'ring.",reply_markup=tugma(n))
    if izoh: L['izoh'].append(izoh)
    json.dump(r,open(p,'w',encoding='utf8'),ensure_ascii=False); json.dump(raw,open(p+'.raw','w',encoding='utf8'),ensure_ascii=False); L.pop('korildi',None); d=senariy.uzunlik(r); keyin=n in KUT; L['holat']='navbat' if keyin else 'reja'; saqla()
    ayt(c,f"🎬 {r['title']}\n\n{r['summary']}\n\n🎥 {len(r['shots'])-1} ta sahna, {int(d//60)}:{int(d%60):02d}\n\n"+("🎨 Endi chizaman." if keyin else "Yasaymi?"),reply_markup=None if keyin else tugma(n))
def korik_ish(c,n,p):
    """the owner's films: Claude looks at the frames and repairs the storyboard before the render"""
    L=st['loyiha'][str(n)]
    if L.get('korildi') or not claude_bor(c) or not os.path.exists(p+'.raw'): return
    m=ayt(c,"👀 Chizishdan oldin kadrlarni ko'rib chiqyapman...",reply_markup=None); son=0
    for q in range(2 if L['tur']=='short' else 1):
        r=json.load(open(p,encoding='utf8')); raw=json.load(open(p+'.raw',encoding='utf8'))
        if len(raw.get('shots') or [])!=len(r['shots'])-1: break          # numbers on the sheets would not match
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            subprocess.run([sys.executable,'-m','multik.korik',p,d]+([] if BULUT else ['2']),cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=600)
            F=sorted(os.path.join(d,f) for f in os.listdir(d)); y=suhbat.koril(raw,F) if F else None
        if not y: break
        try: r2=senariy.tozala(y,L['tur'])
        except senariy.Xato: break
        json.dump(r2,open(p,'w',encoding='utf8'),ensure_ascii=False); json.dump(y,open(p+'.raw','w',encoding='utf8'),ensure_ascii=False); son+=1
    L['korildi']=1; saqla()
    if m: tg('editMessageText',chat_id=c,message_id=m['message_id'],text="👀 Kadrlarni ko'rdim, kamchiliklarini tuzatdim." if son else "👀 Kadrlarni ko'rib chiqdim.")
def video_ish(c,n):
    n=str(n)
    try: _video_ish(c,n)
    finally:
        KUT.discard(n)
        if OLD: OLD.pop(0)
def _video_ish(c,n):
    p=os.path.join(DATA,f'{n}.json'); L=st['loyiha'][n]; kutdi=False
    while RJ.get(n): kutdi=True; time.sleep(.5)
    if kutdi and not os.path.exists(p): L['holat']='xato'; return saqla()          # the storyboard failed and the user knows
    if not os.path.exists(p): return ayt(c,"Bu loyihaning rejasi topilmadi. Senariyni qayta yuboring.")
    with lq(n):
        try: korik_ish(c,n,p)
        except Exception as x: print('korik xato',type(x).__name__)          # a review must never stop the film
        r=json.load(open(p,encoding='utf8')); KUT.discard(n)
    p=os.path.join(DATA,f'chiz_{n}.json'); json.dump(r,open(p,'w',encoding='utf8'),ensure_ascii=False)          # an edit during the drawing must not touch this film
    d=senariy.uzunlik(r); out=os.path.join(DATA,f'multik_{n}.mp4'); L['holat']='video'; saqla()
    m=ayt(c,f"🎨 Chizyapman... taxminan {max(3,round(d*24*(.07 if BULUT else .2)/60))} daqiqa.",reply_markup=None); t0=time.time(); oxir=0; log=[]
    os.makedirs(TMP,exist_ok=True); fl=0x4000 if os.name=='nt' else 0          # below-normal priority: the PC stays usable
    P=subprocess.Popen([sys.executable,'-u','-m','multik.yasa',p,out,'4' if BULUT else '2'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace',creationflags=fl,env={**os.environ,'PYTHONIOENCODING':'utf-8'})
    for l in P.stdout:
        log.append(l); q=re.match(r'sahna (\d+)/(\d+)',l)
        if q and m and time.time()-oxir>25: oxir=time.time(); a,b=map(int,q.groups()); tg('editMessageText',chat_id=c,message_id=m['message_id'],text=f"🎨 Chizyapman... {a}/{b} sahna tayyor")
    if P.wait() or not os.path.exists(out): L['holat']='xato'; saqla(); print(''.join(log[-15:])); return ayt(c,"😕 Video yasashda xato chiqdi. Qayta urinib ko'rish uchun tugmani bosing.",reply_markup=tugma(n))
    w,h=('720','1280') if L['tur']=='short' else ('1280','720'); tg('sendChatAction',chat_id=c,action='upload_video')
    ok=tg('sendVideo',files={'video':(f'multik_{n}.mp4',out,'video/mp4')},chat_id=str(c),caption=r['title'][:900],width=w,height=h,duration=str(int(d)),supports_streaming='true',reply_markup=json.dumps(tugma(n,True)))
    if not ok: L['holat']='xato'; saqla(); return ayt(c,"Video tayyor, lekin Telegramga yuborib bo'lmadi. Tugmani bossangiz, qayta urinaman.",reply_markup=tugma(n))
    L['holat']='tayyor'; saqla(); ayt(c,'📋 YouTube uchun:\n\n'+r['title']+('\n\n' if L['tur']=='long' else ' #shorts\n\n')+r['description']+'\n\n'+musiqa.mualliflik(r)+'\n\n'+', '.join(r['tags'])); insta_ish(c,r); print('yuborildi',n,round(time.time()-t0),'s')
def insta_ish(c,r):
    try: t,e=insta.xabar(r); ayt(c,t,entities=e)
    except Exception as x: print('insta xato',type(x).__name__)          # the film is already delivered
def claude_bor(c): return c in EGA and bool(os.environ.get('CLAUDE_CODE_OAUTH_TOKEN'))      # a subscription serves its owner only, never the members
def gap_ish(c,t):
    """one turn of the conversation"""
    g=st['chat'].get(str(c),{}).get('gap')
    if g is None: return
    tg('sendChatAction',chat_id=c,action='typing'); n=g.get('n'); L=st['loyiha'].get(n) if n else None; p=os.path.join(DATA,f'{n}.json'); ma=None
    if L:
        ma=dict(status=L['holat'],format=L['tur'],scenario=L['matn'],changes=L['izoh'][-5:])
        if os.path.exists(p): r=json.load(open(p,encoding='utf8')); ma.update(title=r['title'],summary=r['summary'],shots=len(r['shots'])-1)
    suhbat.tanla('claude' if claude_bor(c) else 'gemini')
    try: j=suhbat.javob(g['H'],t,ma)
    except senariy.Xato: return ayt(c,"😕 Hozir javob bera olmadim. Birozdan keyin yana yozing.")
    if suhbat.tushdi() and not g.get('aytildi'): g['aytildi']=1; ayt(c,"ℹ️ Claude hozir javob bermadi (limit tugagan bo'lishi mumkin), Gemini davom ettiryapti.")
    g['H']=(g['H']+[['u',t[:2000]],['b',j['reply'][:2000]]])[-24:]; saqla(); ayt(c,j['reply'])
    if j['do']=='make':
        st['n']+=1; n=str(st['n']); st['loyiha'][n]=dict(tur=j['tur'],matn=j['scenario'],izoh=[],chat=c,holat='yangi',gap=1); g['n']=n; saqla(); navbat(c,reja_ish,n)
    elif j['do']=='edit': navbat(c,reja_ish,n,j['changes'])
    elif j['do']=='render':
        if L['holat'] in('navbat','video'): return ayt(c,'Bu video allaqachon yasalyapti 🙂')
        if not os.path.exists(p) and not RJ.get(n): navbat(c,reja_ish,n)
        L['holat']='navbat'; saqla(); navbat(c,video_ish,n)
def ishlar(): return ISH.unfinished_tasks+GAP.unfinished_tasks+REJA.unfinished_tasks
def ishchi(Q=ISH):
    while True:
        f,*a=Q.get()
        try: f(*a)
        except Exception: traceback.print_exc(); ayt(a[0],"😕 Kutilmagan xato chiqdi. Yana bir marta urinib ko'ring.")
        finally: Q.task_done()
def navbat(c,f,*a):
    n=str(a[0])
    if f is reja_ish:
        with qulf: RJ[n]=RJ.get(n,0)+1
        k=REJA.unfinished_tasks; REJA.put((f,c,*a))
        if k: ayt(c,f"⏳ Oldin boshlangan {k} ta rejani tugatib, keyin shunisini yozaman.")
        return
    with qulf: oldin=list(OLD); OLD.append(c); KUT.add(n)
    ISH.put((f,c,*a))
    if any(q!=c for q in oldin): ayt(c,"⏳ Hozir boshqa foydalanuvchining videosi chizilyapti. U tugashi bilan sizniki boshlanadi.")
    elif oldin: ayt(c,"⏳ Oldingi videongizni chizib bo'lib, darrov shunisini boshlayman.")
    elif RJ.get(n): ayt(c,"✍️ Rejasini yozib bo'lishim bilan darrov chizaman.")
def ruxsat(c,u): return u in EGA or c in st['guruh'] or str(u) in st['azo']
def sora(c,f):
    """a stranger pressed Start in private: ask the owner once"""
    u=str(f['id']); ism=(' '.join(x for x in(f.get('first_name'),f.get('last_name')) if x) or 'Nomsiz')[:60]; un=f.get('username')
    if u in st['sorov']: return ayt(c,"⏳ So'rovingiz egasiga yuborilgan, javobini kuting.",reply_markup=None)
    if len(st['sorov'])>=30: return
    st['sorov'][u]=ism+(f' (@{un})' if un else ''); saqla(); ayt(c,"Bu shaxsiy bot. Egasidan ruxsat so'radim, ruxsat bersa yozaman.",reply_markup=None)
    for e in EGA: ayt(e,f"👤 Botdan foydalanmoqchi: {st['sorov'][u]}\n\nRuxsat berasizmi?",reply_markup={'inline_keyboard':[[{'text':'✅ Ruxsat','callback_data':f'ber:{u}'},{'text':"❌ Yo'q",'callback_data':f'rad:{u}'}]]})
def azolar(c):
    if not st['azo']: return ayt(c,"Hozircha botdan faqat siz foydalanasiz.\n\nOdam qo'shish: u botga kirib Start bossin, sizga so'rov keladi.")
    ayt(c,"👥 Foydalanuvchilar. Olib tashlash uchun ismini bosing:",reply_markup={'inline_keyboard':[[{'text':'❌ '+i,'callback_data':f'chiq:{k}'}] for k,i in st['azo'].items()]})
def yangi(c,tur,matn):
    st['n']+=1; n=st['n']; st['loyiha'][str(n)]=dict(tur=tur,matn=matn,izoh=[],chat=c,holat='yangi'); st['chat'][str(c)]={}; saqla(); ayt(c,"✍️ Senariyni o'qib, sahnalarga bo'lyapman. "+("Taxminan 1 daqiqa." if tur=='short' else "Taxminan 5 daqiqa.")); navbat(c,reja_ish,n)
def xabar(m):
    c=m['chat']['id']; u=m.get('from',{}).get('id'); t=(m.get('text') or m.get('caption') or '').strip(); t=re.sub(r'@\w+bot\b','',t,flags=re.I).strip()
    if not t: return
    if t.startswith('/start') and u in EGA and c<0 and c not in st['guruh']: st['guruh'].append(c); saqla()
    if not ruxsat(c,u): 
        if t.startswith('/start'): (sora(c,m['from']) if c>0 and u else ayt(c,'Bu shaxsiy bot.',reply_markup=None))
        return
    s=st['chat'].setdefault(str(c),{}); k=t.lower()
    if t.startswith('/azolar') and u in EGA and c>0: return azolar(c)
    if t.startswith(('/start','/help')) or 'yordam' in k and len(t)<14: return ayt(c,YORDAM)
    if k in('💬 suhbatlashib yasash','/suhbat'):
        s.clear(); s['gap']=dict(H=[]); saqla(); return ayt(c,("🤖 Claude shu yerda! " if claude_bor(c) else "💬 Suhbatni boshladik! ")+"Qanday multik yasaymiz? G'oyangizni oddiy qilib yozing, yoki «o'zing taklif qil» deng.\n\nYangi suhbat boshlash uchun shu tugmani yana bosing.")
    if k in('📱 short','short','/short','🎬 long','long','/long'): s.clear(); s['tur']='short' if 'short' in k else 'long'; saqla(); return ayt(c,f"{NOM[s['tur']]}\n\n✍️ Endi senariyni yozing: kim, qayerda, nima bo'ladi va qanday tugaydi.")
    if s.get('ozg'): n=s.pop('ozg'); saqla(); ayt(c,"✍️ O'zgartiryapman..."); return navbat(c,reja_ish,n,t)
    if 'gap' in s: return GAP.put((gap_ish,c,t))
    if s.get('tur'):
        if len(t)<12: return ayt(c,"Biroz batafsilroq yozing: kim, qayerda, nima bo'ladi?")
        return yangi(c,s['tur'],t)
    if len(t)>=25: s['matn']=t; saqla(); return ayt(c,"Senariyni oldim. Qaysi turda yasay?",reply_markup={'inline_keyboard':[[{'text':'📱 Short','callback_data':'tur:short'},{'text':'🎬 Long','callback_data':'tur:long'}]]})
    if c>0: ayt(c,"Avval 📱 Short yoki 🎬 Long ni tanlang, keyin senariyni yozing.")
def bosish(q):
    c=q['message']['chat']['id']; tg('answerCallbackQuery',callback_query_id=q['id'])
    if not ruxsat(c,q['from']['id']): return
    a,b=q['data'].split(':'); s=st['chat'].setdefault(str(c),{})
    if a in('ber','rad','chiq'):
        if q['from']['id'] not in EGA: return
        if a=='chiq':
            i=st['azo'].pop(b,None); saqla(); return ayt(c,f"{i} olib tashlandi." if i else 'Bu odam ro\'yxatda yo\'q.')
        i=st['sorov'].pop(b,None)
        if not i: return ayt(c,"Bu so'rovga javob berilgan.")
        if a=='ber': st['azo'][b]=i
        saqla(); ayt(c,f"✅ {i} endi botdan foydalana oladi.\nRo'yxat: /azolar" if a=='ber' else f"❌ {i} rad etildi."); return ayt(int(b),"✅ Ruxsat berildi!\n\n"+YORDAM) if a=='ber' else None
    if a=='tur': 
        if s.get('matn'): yangi(c,b,s['matn'])
        return
    L=st['loyiha'].get(b)
    if not L or L['chat']!=c: return ayt(c,'Bu loyiha topilmadi.')
    if a=='yasa':
        if L['holat'] in('navbat','video'): return ayt(c,'Bu video allaqachon yasalyapti 🙂')
        if not os.path.exists(os.path.join(DATA,b+'.json')) and not RJ.get(b): navbat(c,reja_ish,b)
        L['holat']='navbat'; saqla(); navbat(c,video_ish,b)
    elif a=='ozg' and L.get('gap'): g=s.get('gap') or dict(H=[]); g['n']=b; s.clear(); s['gap']=g; saqla(); ayt(c,"✏️ Nimani o'zgartiray? Yozing.")
    elif a=='ozg': s.clear(); s['ozg']=b; saqla(); ayt(c,"✏️ Nimani o'zgartiray? Yozing.")
    elif a=='yana': ayt(c,'🎲 Boshqacha variant oʻylayapman...'); navbat(c,reja_ish,b)
    elif a=='bekor': s.clear(); saqla(); ayt(c,'❌ Bekor qilindi.')
def ishla(u):
    if 'message' in u: xabar(u['message'])
    elif 'callback_query' in u: bosish(u['callback_query'])
def uygoq():
    """keep this PC from sleeping while the bot runs; Windows goes back to normal when it stops"""
    if os.name!='nt': return
    import ctypes
    while True: ctypes.windll.kernel32.SetThreadExecutionState(0x80000001); time.sleep(50)
def asosiy():
    s=socket.socket()
    try: s.bind(('127.0.0.1',47653))         # one copy only
    except OSError: (print('bot allaqachon ishlayapti'),sys.exit(3))
    if not TOKEN or not EGA: (print('.env da TELEGRAM_TOKEN va OWNER_ID kerak'),sys.exit(3))
    threading.Thread(target=ishchi,daemon=True).start(); [threading.Thread(target=ishchi,args=(Q,),daemon=True).start() for Q in(GAP,REJA)]
    for n,L in st['loyiha'].items():                       # finish what a restart interrupted
        if L['holat'] in('navbat','video'): navbat(L['chat'],video_ish,n)
        elif L['holat']=='yangi': navbat(L['chat'],reja_ish,n)
    threading.Thread(target=uygoq,daemon=True).start()
    print('bot ishladi',flush=True)
    while True:
        r=tg('getUpdates',offset=st['offset'],timeout=50,allowed_updates=['message','callback_query'])
        if r is None: time.sleep(5); continue
        for u in r:
            st['offset']=u['update_id']+1; saqla()
            try: ishla(u)
            except Exception: traceback.print_exc()
if __name__=='__main__': asosiy()
