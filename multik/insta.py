"""The Instagram caption: hook, description, music credit, 5 hashtags (Instagram allows no more than 5)."""
import re
from multik import musiqa
DOIM=['cartoon','animation','funny']
def matn(r):
    d=r.get('description') or ''; teg=[]
    for t in DOIM+re.findall(r'#(\w+)',d)+[re.sub(r'\W','',t) for t in r.get('tags') or []]:
        t=t.lower()
        if t and t not in teg and t not in ('short','shorts','youtube','youtubeshorts'): teg.append(t)
    d=re.sub(r'\s+',' ',re.sub(r'#\w+','',d)).strip()
    q=[r['title']+' 😂',d]
    if r.get('tur')=='long': q.append('▶️ Full film on YouTube')
    q+=['🎵 '+musiqa.mualliflik(r),' '.join('#'+t for t in teg[:5])]
    return '\n\n'.join(x for x in q if x)[:2200]
def xabar(r):
    """(text, entities): the caption is a code block, so one tap copies it"""
    bosh='📸 Instagram uchun'+(" (eng kulgili 30-60 soniyasini vertikal qilib kesib quying)" if r.get('tur')=='long' else ' (Reels)')+". Nusxalash uchun matnni bosing:\n\n"
    m=matn(r); u=lambda s:len(s.encode('utf-16-le'))//2          # Telegram counts UTF-16 units
    return bosh+m,[dict(type='pre',offset=u(bosh),length=u(m))]
