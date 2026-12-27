"""Scenario text (any language) -> storyboard JSON, by Gemini, then checked and repaired here."""
import json, os, re, time, difflib, urllib.request, urllib.error
from .rejissor import HAR, KAYF, KIM, OLCH, HARK, BURCH, BHAR, FX
from .joy import JOY, MAXSUS
from .buyum import B
from .tovush import SFX, MUSIQA
MODELS=[m.strip() for m in os.environ.get('GEMINI_MODEL','gemini-3.5-flash,gemini-3.5-flash-lite,gemini-flash-lite-latest').split(',') if m.strip()]
JOYLAR=list(JOY)+MAXSUS
SYS=f"""You are the writer-director of a hit wordless comedy cartoon series. Style: hand-inked WHITE stick-like people living in a bright COLOURFUL world.
The user gives a scenario in any language (usually Uzbek). Turn it into a detailed storyboard as JSON. Keep every plot point, joke and ending the user asked for, then enrich it: clear conflict, escalation, reactions, a surprising funny ending. Never a flat "A does something, B does something" story.
The cast never speaks: they use sounds and body language. Title, description and tags are in ENGLISH.

CAST ("who"): slim (skinny cheerful guy with a tie, the hero), cap (chubby stubborn guy with a black cap, his rival), girl (clever girl with pigtails), boss (bald man with a moustache: referee, teacher, policeman, father, seller...). At most one of each in a shot. If the user names a real or other person, let one of these four play that role.

Each shot is an object:
type: scene | insert (one prop, huge, on speed lines) | crowd (cheering or crying fans) | split (diagonal split screen, two angry faces) | top (drone view from above) | tv (two people at home watch the previous shot on TV and freak out)
place: {' | '.join(JOYLAR)}
time: day | sunset | night | storm
crowd: x (happy) | o (amazed) | s (sad)     (used in stadium, crowd shots)
dur: seconds, 1.2 to 3.6
size: {' | '.join(OLCH)}
move: {' | '.join(HARK)}
angle: {' | '.join(BURCH)}
focus: a "who", a prop name, or all
actors: [{{who, x (-300 left .. 300 right), face (left|right), act, mood, hold (prop name or null)}}]   Two actors stand 180-260 apart; for punch/push/kick/give/hug/handshake 150-190 apart, facing each other.
act: {' | '.join(HAR)}
  Contact happens at 42% of the shot: pair punch/push/kick with launched/fall/slip of the other actor in the SAME shot. fight = both actors in a dust cloud. walk_in/run_in enter the frame. celebrate = run-up spin jump and a wide landing.
mood: {' | '.join(KAYF)}
props: [{{name, x, y (0 = on the ground, negative = higher), motion, h (height, optional; people are 300)}}]
prop names ready to use: {' '.join(B)}
  Any OTHER thing you need: invent a name and draw it in the top-level "custom_props".
motion: {' | '.join(BHAR)}    (fall_down lands and explode bursts at 42-45% of the shot)
fx: list of {' '.join(FX)}
NO TEXT ON SCREEN: never plan captions, signs, comic words or subtitles. The pictures alone must make the story clear, so show results by props, faces and actions. Custom props carry no writing (a grade or a price may be a number of up to 3 digits).
NOBODY SPEAKS A WORD: the cast communicates with sounds, faces and gestures only. Use act talk or shout for wordless chatter. Never plan dialogue.
sfx: list of extra sounds {' '.join(SFX)}   (actions already make their own sounds). Vary them: never the same sound more than twice in a film, choose what fits the thing on screen (dog barks, door creaks, phone rings...)
music: {' | '.join(MUSIQA)}   (keep one mood for at least 3 shots in a row; none = a silence of one shot before a big joke)
extras: 0-8, how many background people watch behind the cast (their mood is "crowd"). Use it in streets, schools, shops, parks, parties so the world feels alive.
color: background colour for insert, crowd, split and speedlines (red blue yellow green orange purple pink teal)
score: only in the stadium, like "1:0"

CINEMA RULES
- At least 25 clearly different camera set-ups. Never repeat the same size+move+angle twice in a row. Mix extreme_wide establishing shots, wide, medium, close reactions, extreme_close eyes, inserts, top views, low and dutch angles, crash_zoom, whip, crane_down.
- Open with a spectacular establishing shot, usually extreme_wide or wide with crane_down. First conflict within 8 seconds.
- After every big action cut to a reaction close-up. Put a silent pause (music none, freeze) before the best jokes.
- Tell the story through at least 3 different places or times of day whenever the plot allows it (before, during, after; outside the building, inside, home).
- Every object, animal or vehicle the user names must appear exactly as named: if it is not in the ready list, draw it as a custom prop. Animals and machines can move with motions (roll_in, bounce, fly_in, shake, drive_through).
- Give characters something to DO in the background too; vary the act of the same character from shot to shot. Use write and sit_desk for school or office work, look_through with a held binoculars or telescope, eat with held food.
- Continuity: a character keeps the same side of the frame inside a scene, and holds what they held.
- In medium, close and extreme_close shots focus on a "who" or a prop.
- No real brands, no logos, no copyrighted characters, no blood, nothing sexual, no hate.

custom_props: {{name: {{"h": world height, "shapes": [...]}}}} drawn in a box x -50..50, y -100 (top) to 0 (bottom), back to front, 4 to 14 shapes, bold and recognisable:
 ["o",cx,cy,rx,ry,color] oval, ["p",[x,y,x,y,...],color] polygon, ["s",[x,y,...],color] smooth blob, ["l",[x,y,x,y,...],width,color] line, ["t",x,y,size,"TEXT",color].
 Colours: red blue yellow green darkgreen orange purple pink brown darkbrown black white gray lightgray cyan teal beige gold navy cream or "#rrggbb".
 Example cat: {json.dumps(B['cat'][1][:7])}

Return ONLY JSON: {{"title": catchy English YouTube title, "description": 2 English sentences plus 3 hashtags, "tags": [10 English tags], "summary_uz": the story in simple Uzbek (Latin script), 4-7 short sentences, "custom_props": {{}}, "shots": [...]}}"""
class Xato(Exception): pass
def gemini(prompt,sys=SYS,temp=1.0,rounds=3):
    key=os.environ.get('GEMINI_API_KEY','')
    if not key: raise Xato('GEMINI_API_KEY yoq')
    body=json.dumps({"systemInstruction":{"parts":[{"text":sys}]},"contents":[{"role":"user","parts":[{"text":prompt}]}],"generationConfig":{"temperature":temp,"responseMimeType":"application/json","maxOutputTokens":60000}}).encode()
    for rnd in range(rounds):
        if rnd: time.sleep(40*rnd)
        for m in MODELS:
            try:
                q=urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent',data=body,headers={'Content-Type':'application/json','x-goog-api-key':key})
                with urllib.request.urlopen(q,timeout=280) as r: d=json.loads(r.read())
                tx=''.join(p.get('text','') for p in d['candidates'][0]['content']['parts'] if not p.get('thought')); j=json.loads(re.sub(r'^```(json)?|```$','',tx.strip()))
                print('gemini',m,'ok',len(tx)); return j
            except urllib.error.HTTPError as x: print('gemini',m,x.code)      # the log is public: never print the texts
            except Exception as x: print('gemini',m,type(x).__name__)
    raise Xato('Gemini javob bermadi')
def yaqin(v,L,df):
    v=str(v or '').strip().lower().replace(' ','_').replace('-','_')
    if v in L: return v
    m=difflib.get_close_matches(v,list(L),1,.72); return m[0] if m else df
def son(v,a,b,df):
    try: return max(a,min(b,float(v)))
    except (TypeError,ValueError): return df
def ascii_(s,n): return re.sub(r'^(\d{2,6})\1(?=\W*$)',r'\1',_asc(s,n))
def _asc(s,n): return re.sub(r"[^A-Za-z0-9 .,!?'¿¡áéíóúñÁÉÍÓÚÑ:$&+=-]",'',str(s or '').replace('’',"'")).strip()[:n]
def tozala(j,tur):
    """never trust the model: clamp, repair and drop"""
    cs={}
    for n,c in (j.get('custom_props') or {}).items():
        sh=[s for s in (c.get('shapes') if isinstance(c,dict) else []) or [] if isinstance(s,list) and s and s[0] in('o','p','s','l','t') and not (s[0]=='t' and not re.fullmatch(r'[\d+%$?!]{1,4}',str(s[4] if len(s)>4 else '')))]
        if sh: cs[re.sub(r'\W+','_',n.lower())]=(son(c.get('h'),30,460,110),sh[:24])
    nomlar=list(B)+list(cs); out=[]; joy='street'; vaqt='day'; mus='happy'
    for s in (j.get('shots') or [])[:260]:
        if not isinstance(s,dict): continue
        ty=yaqin(s.get('type'),('scene','insert','crowd','split','top','tv'),'scene'); joy=yaqin(s.get('place'),JOYLAR,joy); vaqt=yaqin(s.get('time'),('day','sunset','night','storm'),vaqt); mus=yaqin(s.get('music'),MUSIQA,mus)
        A=[];bor=set()
        for a in (s.get('actors') or [])[:4]:
            if not isinstance(a,dict): continue
            w=yaqin(a.get('who'),KIM,None)
            if not w or w in bor: continue
            bor.add(w); h=re.sub(r'\W+','_',str(a.get('hold') or '').lower()); h=h if h in nomlar else (yaqin(h,nomlar,None) if h and h not in('null','none') else None)
            A.append(dict(who=w,x=son(a.get('x'),-420,420,0),face='left' if str(a.get('face')).lower()=='left' else 'right',act=yaqin(a.get('act'),HAR,'stand'),mood=yaqin(a.get('mood'),KAYF,None),hold=h))
        A.sort(key=lambda a:a['x'])
        for p,q in zip(A,A[1:]):          # keep people from standing inside each other
            if q['x']-p['x']<135: m=(q['x']+p['x'])/2; p['x'],q['x']=m-75,m+75
        P=[];pb=set()
        for b in (s.get('props') or [])[:7]:
            if not isinstance(b,dict): continue
            n=re.sub(r'\W+','_',str(b.get('name') or '').lower()); n=n if n in nomlar else yaqin(n,nomlar,None)
            if not n or n in pb: continue
            pb.add(n); h0=(cs.get(n) or B[n])[0]; P.append(dict(n=n,x=son(b.get('x'),-520,520,0),y=son(b.get('y'),-700,120,0),h=son(b.get('h'),max(26,h0*.5),min(620,h0*2.2),h0),m=yaqin(b.get('motion'),BHAR,'still')))
        if any(a['act'] in('write','sit_desk') for a in A): P=[b for b in P if b['n'] not in('table','desk')]
        for b in P:                       # small things on the ground go beside people, not over them
            if ty=='scene' and b['h']<150 and b['y']>-60 and b['m'] in('still','shake','spin','bounce','grow','shrink'):
                for a in A:
                    if abs(a['x']-b['x'])<95: b['x']=a['x']+(125 if a['face']=='right' else -125)
        if ty=='insert' and not P: ty='scene'
        if str(s.get('type')).lower()=='impact': continue
        if ty=='top' and not A: ty='scene'
        d=son(s.get('dur'),1.1,4.2,2.2) 
        if any(a['act']=='celebrate' for a in A): d=max(d,2.9)
        if any(a['act'] in('punch','push','kick','launched','slip','fall') for a in A): d=max(d,1.9)
        F=str(s.get('focus') or 'all').lower(); F=yaqin(F,[a['who'] for a in A]+[b['n'] for b in P]+['all'],'all'); size=yaqin(s.get('size'),OLCH,'medium')
        if F=='all' and size in('close','extreme_close') and A: F=A[0]['who']
        for f in P:
            if f['n']==F: break
        say=[]
        sc=str(s.get('score') or ''); cr=str(s.get('crowd') or 'x').lower()[:1]
        out.append(dict(type=ty,place=joy,time=vaqt,crowd=cr if cr in 'xos' else 'x',d=round(d*24)/24,size=size,move=yaqin(s.get('move'),HARK,'static'),angle=yaqin(s.get('angle'),BURCH,'eye'),focus=F,actors=A,props=P,fx=[yaqin(f,FX,None) for f in (s.get('fx') or []) if yaqin(f,FX,None)][:4],word=None,say=say,sfx=[yaqin(f,SFX,None) for f in (s.get('sfx') or []) if yaqin(f,SFX,None)][:3],music=mus,color=str(s.get('color') or '') or None,extras=int(son(s.get('extras'),0,8,0)),score=sc if re.fullmatch(r'\d{1,2}:\d{1,2}',sc) else '0:0',custom=cs))
    if len(out)<6: raise Xato('sahnalar kam')
    for i,s in enumerate(out[1:],1):          # no two identical set-ups in a row
        p=out[i-1]
        if s['type']==p['type']=='scene' and (s['size'],s['move'],s['angle'])==(p['size'],p['move'],p['angle']): s['move']=HARK[(HARK.index(s['move'])+1+i)%len(HARK)]; s['angle']=BURCH[(BURCH.index(s['angle'])+1)%len(BURCH)]
    out[-1]['iris']=True; out[-1]['d']=max(out[-1]['d'],2.4)
    out.append(dict(type='end',place=joy,time=vaqt,crowd='x',d=1.5,size='wide',move='static',angle='eye',focus='all',actors=[],props=[],fx=[],word=None,say=[],sfx=[],music='none',color=None,score='0:0',custom={}))
    tg=[ascii_(t,30) for t in (j.get('tags') or []) if ascii_(t,30)][:15]
    return dict(tur=tur,title=ascii_(j.get('title'),90) or 'Funny Cartoon',description=str(j.get('description') or '')[:600],tags=tg,summary=str(j.get('summary_uz') or '')[:1500],shots=out)
def uzunlik(r): return sum(s['d'] for s in r['shots'])
def yoz_reja(matn,tur,eski=None,izoh=None):
    """tur: short (about a minute) or long (about five minutes, written act by act)"""
    from .suhbat import model, tahrir
    if izoh and eski and eski.get('shots'):          # change only the shots that need it
        try: j=tahrir(eski,izoh); return tozala(j,tur),j
        except Xato as x: print('tahrir',x)
    if tur=='short':
        p=f'FORMAT: vertical Short, 55-75 seconds in total, 30 to 36 shots.\n\nSCENARIO FROM THE USER:\n{matn}'
        if izoh: p+=f'\n\nYour previous storyboard:\n{json.dumps(eski,ensure_ascii=False)}\n\nTHE USER WANTS THESE CHANGES (apply them, keep the rest):\n{izoh}'
        for q in range(3):
            j=model(p,temp=1.0-.2*q)
            try: r=tozala(j,tur)
            except Xato: continue
            if len(r['shots'])>=24 or q==2: return r,j
        raise Xato('reja chiqmadi')
    pl='You plan a 5 minute wordless comedy cartoon with the cast slim (skinny hero), cap (chubby rival), girl (clever), boss (bald man with a moustache). The user gives a scenario in any language. Keep all their plot points and expand it into 5 acts with rising conflict, running gags, a low point and a surprising ending. Return ONLY JSON {"title":..., "description":..., "tags":[...], "summary_uz": the story in simple Uzbek, 6-10 short sentences, "acts":[{"story": 120-180 words in English: exactly what happens, places, gags, how it ends and leads on}]} with exactly 5 acts.'
    q=f'SCENARIO:\n{matn}'+(f'\n\nPrevious plan:\n{json.dumps((eski or {}).get("plan"),ensure_ascii=False)}\n\nCHANGES THE USER WANTS:\n{izoh}' if izoh else ''); plan=model(q,pl); acts=[a.get('story','') if isinstance(a,dict) else str(a) for a in plan.get('acts',[])][:6]
    if len(acts)<3: raise Xato('reja chiqmadi')
    J=dict(title=plan.get('title'),description=plan.get('description'),tags=plan.get('tags'),summary_uz=plan.get('summary_uz'),custom_props={},shots=[]); oxiri='nothing yet'
    for i,a in enumerate(acts):
        p=f'FORMAT: horizontal YouTube film in {len(acts)} acts. Write ONLY act {i+1}: 24 to 28 shots, 55-70 seconds.\nWHOLE STORY:\n'+'\n'.join(f'Act {k+1}: {x}' for k,x in enumerate(acts))+f'\n\nThe last shots of the previous act: {oxiri}\nCustom props already drawn (reuse by name): {list(J["custom_props"])}\n\nNow the storyboard of act {i+1}. '+('It ends the film.' if i==len(acts)-1 else 'Do not end the film; finish on a hook.')
        j=model(p); J['custom_props'].update(j.get('custom_props') or {}); J['shots']+=j.get('shots') or []; oxiri=json.dumps((j.get('shots') or [])[-2:],ensure_ascii=False)[:1500]
    return tozala(J,tur),dict(J,plan=plan)
