"""Conversation mode. Two engines behind one door: Claude Code (the owner's own subscription, so only for the owner's private chat) and Gemini (everybody else).
Claude gets no tools and none of our secrets: text in, JSON out. The log is public: never print the texts."""
import base64, json, os, re, shutil, subprocess, tempfile, threading
from . import senariy
from .senariy import Xato
_m=threading.local(); _q=threading.Lock()
def tanla(nom): _m.nom=nom; _m.tushdi=False
def tushdi(): return getattr(_m,'tushdi',False)          # Claude was asked but Gemini had to answer
def _topil():
    with _q:
        p=shutil.which('claude')
        if not p and os.environ.get('GITHUB_ACTIONS'): subprocess.run(['npm','install','-g','--silent','@anthropic-ai/claude-code'],capture_output=True,timeout=300); p=shutil.which('claude')
    if not p: raise Xato("Claude o'rnatilmagan")
    return p
def ajrat(tx):
    a,b=tx.find('{'),tx.rfind('}')
    try: j=json.loads(tx[a:b+1])
    except ValueError: raise Xato('javob buzuq')
    if not isinstance(j,dict): raise Xato('javob buzuq')
    return j
def claude(prompt,sys,rasm=()):
    """rasm: jpg files Claude should look at"""
    E={k:v for k,v in os.environ.items() if k.upper() in('PATH','HOME','USERPROFILE','APPDATA','LOCALAPPDATA','SYSTEMROOT','TEMP','TMP','LANG','CLAUDE_CODE_OAUTH_TOKEN','PATHEXT','COMSPEC')}
    E.update(CLAUDE_CODE_MAX_OUTPUT_TOKENS='64000',DISABLE_AUTOUPDATER='1')
    kir,F=prompt,['--output-format','json']
    if rasm:
        F=['--input-format','stream-json','--output-format','stream-json','--verbose']
        kir=json.dumps(dict(type='user',message=dict(role='user',content=[dict(type='image',source=dict(type='base64',media_type='image/jpeg',data=base64.b64encode(open(f,'rb').read()).decode())) for f in rasm]+[dict(type='text',text=prompt)])))+'\n'
    try:
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            r=subprocess.run([_topil(),'-p','--tools','','--system-prompt',sys,*F,'--model',os.environ.get('CLAUDE_MODEL') or 'opus','--setting-sources','','--strict-mcp-config','--no-session-persistence'],input=kir,capture_output=True,text=True,encoding='utf8',errors='replace',cwd=d,env=E,timeout=900)
        j=json.loads(r.stdout) if not rasm else next((q for q in map(json.loads,filter(str.strip,r.stdout.splitlines())) if q.get('type')=='result'),{})
    except (OSError,ValueError,subprocess.SubprocessError) as x: print('claude',type(x).__name__); raise Xato('Claude javob bermadi') from None
    if j.get('is_error') or not j.get('result'): print('claude xato',r.returncode,j.get('subtype'),j.get('api_error_status')); raise Xato('Claude javob bermadi')
    print('claude ok',len(j['result'])); return ajrat(j['result'])
def model(prompt,sys=None,temp=1.0):
    sys=sys or senariy.SYS
    if getattr(_m,'nom','')=='claude':
        for _ in range(2):
            try: return claude(prompt,sys)
            except Xato as x:
                if 'buzuq' not in str(x): break
        _m.nom='gemini'; _m.tushdi=True
    j=senariy.gemini(prompt,sys,temp)
    if not isinstance(j,dict): raise Xato('javob buzuq')
    return j
SYS="""You are the friendly co-writer inside a Telegram bot that turns stories into wordless comedy cartoons (hand-inked white people in a colourful world). You chat with the user in simple, warm Uzbek (Latin script), like a creative friend: short messages, plain text without markdown, at most one or two questions at a time.
What the cartoon can do: cast of four: slim (skinny hero with a tie), cap (chubby rival with a black cap), girl (clever, pigtails), boss (bald man with a moustache). Any object or animal can be drawn. Nobody speaks words, there is no text on screen, every film opens with the same theme music: these three are fixed rules, explain them kindly if asked to break them. Formats: short (vertical, about 1 minute), long (horizontal, 4-5 minutes).
Help the user shape an idea: conflict, escalation, a surprising funny ending. Offer concrete ideas yourself. If the user already gave a full story, or says to go ahead, do not keep asking: act.
Never plan sexual content, gore, hate, real brands or copyrighted characters; suggest something else.
You only know what is in the conversation. A video is finished only when PROJECT says status tayyor; never claim more.
Return ONLY JSON: {"reply": your Uzbek message, "do": "talk" | "make" | "edit" | "render", "format": "short" | "long", "scenario": "...", "changes": "..."}
talk: just chatting. make: the story is agreed, a new storyboard should be written; put the COMPLETE story in "scenario" (English, 100-300 words, every agreed detail and joke). Choose short unless the user wants long.
edit: the user wants something changed in the current project; put precise instructions in "changes" (English, keep the scene numbers the user gives). render: a storyboard exists (status reja, xato or tayyor) and the user says to draw the video now.
For make and edit, the bot itself then sends the storyboard summary with a button to start drawing, so in "reply" only say in one sentence what you are about to do."""
def javob(H,matn,loyiha):
    p='PROJECT: '+(json.dumps(loyiha,ensure_ascii=False) if loyiha else 'none yet')+'\n\nCONVERSATION SO FAR:\n'+('\n'.join(f'{"USER" if a=="u" else "YOU"}: {b}' for a,b in H) or '(empty)')+f'\n\nNEW MESSAGE FROM THE USER:\n{matn}'
    j=model(p,SYS,.8); do=j.get('do') if j.get('do') in('make','edit','render') else 'talk'
    s,ch=str(j.get('scenario') or '').strip(),str(j.get('changes') or '').strip()
    if do=='make' and len(s)<30 or do=='edit' and not ch or do in('edit','render') and not loyiha: do='talk'
    return dict(reply=str(j.get('reply') or '').strip() or '👍',do=do,tur='long' if j.get('format')=='long' else 'short',scenario=s[:5000],changes=ch[:3000])
TAHRIR="""

EDIT MODE. You get a finished storyboard with numbered shots and the changes the user wants. Do not rewrite the film: return ONLY JSON {"replace": {"7": full new shot object, ...}, "insert_after": {"9": [shot objects], ...}, "delete": [numbers], "custom_props": {only new or changed ones}, "title": only if it must change, "summary_uz": the updated story in simple Uzbek}. Leave out keys you do not need. Touch only the shots the change needs, but touch every one of them. "Faster" means a shorter dur or livelier acts."""
def tahrir(eski,izoh,fn=None):
    S=eski['shots']; j=(fn or model)('STORYBOARD:\n'+json.dumps({k:eski.get(k) for k in('title','summary_uz','custom_props')},ensure_ascii=False)+'\n'+'\n'.join(f'{i}: {json.dumps(s,ensure_ascii=False)}' for i,s in enumerate(S,1))+f'\n\nCHANGES THE USER WANTS:\n{izoh}',senariy.SYS+TAHRIR,*(() if fn else (.7,)))
    D=lambda k:{str(a):b for a,b in j[k].items()} if isinstance(j.get(k),dict) else {}
    R,I=D('replace'),D('insert_after'); X={str(x) for x in j.get('delete') or []} if isinstance(j.get('delete'),list) else set(); C=D('custom_props')
    if not(R or I or X or C): raise Xato("o'zgarish chiqmadi")
    out=[s for s in I.get('0',[]) if isinstance(s,dict)] if isinstance(I.get('0'),list) else []
    for i,s in enumerate(S,1):
        k=str(i)
        if k not in X: out.append({**s,**R[k]} if isinstance(R.get(k),dict) and isinstance(s,dict) else s)
        if isinstance(I.get(k),list): out+=[q for q in I[k] if isinstance(q,dict)]
    y={**eski,'shots':out,'custom_props':{**(eski.get('custom_props') or {}),**C}}
    for k in('title','summary_uz'):
        if isinstance(j.get(k),str) and j[k].strip(): y[k]=j[k]
    return y
KORIK="""The pictures are contact sheets of the film exactly as it will be drawn, each frame labelled with its shot number. Look at them like a demanding director BEFORE the final render, and fix what you SEE:
- people or props covering each other, standing inside each other, cut off by the frame, floating without a reason, far too small or too big; empty or confusing frames; a focus that misses the important thing
- custom props that are not recognisable: redraw them better
- a story beat or joke a viewer without any text would not understand; a flat stretch; several look-alike shots in a row; a weak ending
Keep the story, the title and everything that already works. Change only what is really wrong; if the film is fine, return {}. Leave out summary_uz unless the story changed."""
def koril(raw,rasm):
    """Claude looks at the drawn frames -> repaired storyboard, or None when nothing needs fixing"""
    try: return tahrir(raw,KORIK,lambda p,s:claude(p,s,rasm))
    except Xato as x: print('korik',x); return None
