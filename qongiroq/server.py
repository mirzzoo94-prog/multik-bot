"""Door bell for the bot: Telegram knocks here, this starts the GitHub run, the run reads the message itself.
We answer 503 on purpose: Telegram then keeps the message, and the bot picks it up with getUpdates."""
import hashlib, hmac, json, os, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
KALIT=os.environ.get('GH_KALIT','').strip(); API=os.environ.get('GH_API','https://api.github.com')
# path: (repository, sha256 of the webhook secret; the secrets themselves are not here)
BOTLAR={'/t':('mirzzoo94-prog/multik-bot','d1b743e43cb482ac155cb371f3a1349b9ac35fbb6c7e9409ced67838ec916cde'),
        '/b':('mirzzoo94-prog/bolalar-video-bot','72bb1b2f991f176f023cf0c2f9ed598aef74e50f0d837fdbb6e6cb4be77a94d5')}
oxirgi={}; qulf=threading.Lock()
def uygot(yol):
    ombor=BOTLAR[yol][0]
    with qulf:
        if time.time()-oxirgi.get(yol,0)<30: return 'yaqinda'
        q=urllib.request.Request(f'{API}/repos/{ombor}/actions/workflows/bot.yml/dispatches',data=b'{"ref":"main"}',method='POST',headers={'Authorization':'Bearer '+KALIT,'Accept':'application/vnd.github+json','User-Agent':'bell'})
        try:
            with urllib.request.urlopen(q,timeout=20) as r: oxirgi[yol]=time.time(); print('uygotildi',yol,r.status,flush=True); return 'ok'
        except Exception as x: oxirgi[yol]=time.time()-15; print('xato',yol,getattr(x,'code',type(x).__name__),flush=True); return 'xato'
class H(BaseHTTPRequestHandler):
    def _j(s,k,t): b=t.encode(); s.send_response(k); s.send_header('Content-Length',str(len(b))); s.end_headers(); s.command!='HEAD' and s.wfile.write(b)
    def do_GET(s): s._j(200,('kalit bor' if KALIT else 'kalit yoq')+f', {len(BOTLAR)} bot')
    do_HEAD=do_GET
    def do_POST(s):
        print('taqillash',s.path if s.path in BOTLAR else '?',flush=True)
        s.rfile.read(min(int(s.headers.get('Content-Length') or 0),1<<20)); x=s.headers.get('X-Telegram-Bot-Api-Secret-Token','')
        if s.path not in BOTLAR or not hmac.compare_digest(hashlib.sha256(x.encode()).hexdigest(),BOTLAR[s.path][1]): return s._j(403,'yoq')
        uygot(s.path); s._j(503,'keyinroq')
    def log_message(s,*a): pass
def uygondik():
    """Render puts us to sleep after 15 quiet minutes and the knock that wakes us can get lost. Waking up means somebody knocked: ring for every bot (an empty run ends in seconds)."""
    for y in BOTLAR: print('uygondik',y,uygot(y),flush=True)
if __name__=='__main__': threading.Thread(target=uygondik,daemon=True).start(); ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','10000'))),H).serve_forever()
