"""mkstudy.py DOCTXT CAPTSV YT TITLE DURATION OUT.js — a Listen·Watch·Read talk file: Doc words timed by the caption words."""
import sys,json,re,difflib,base64
doc,cap,yt,title,dur,out=sys.argv[1:7]
s=open(doc,'rb').read()
try: t=s.decode('utf-8')
except: t=''
if sum(1 for c in t if '઀'<=c<='૿')<100: t=base64.b64decode(s).decode('utf-8')
t=t.lstrip('﻿').replace('\r','')
paras=[p.split() for p in re.split(r'\n\s*\n|\n',t) if p.strip()]
C=[l.split('\t') for l in open(cap,encoding='utf-8').read().split('\n') if l and not l.startswith('#')]
PUN='.,?!;:।॥"\'“”‘’()[]-–—…'
bare=lambda w:w.strip(PUN)
cw=[bare(w) for ms,w in C]; ct=[int(ms)/1000 for ms,w in C]
D=[(pi,w) for pi,p in enumerate(paras) for w in p]
dw=[bare(w) for pi,w in D]
T=[None]*len(D)
for a,i,n in difflib.SequenceMatcher(None,dw,cw,autojunk=False).get_matching_blocks():
    for k in range(n): T[a+k]=ct[i+k]
heard=sum(1 for x in T if x is not None)/len(T)
# fill gaps by interpolation
import bisect
known=[k for k,x in enumerate(T) if x is not None]
for k in range(len(T)):
    if T[k] is None:
        b=bisect.bisect(known,k); prev=known[b-1] if b>0 else None; nxt=known[b] if b<len(known) else None
        if prev is None: T[k]=T[nxt]
        elif nxt is None: T[k]=T[prev]
        else: T[k]=T[prev]+(T[nxt]-T[prev])*(k-prev)/(nxt-prev)
words=[[pi,w,round(T[k],2)] for k,(pi,w) in enumerate(D)]
J={'id':yt,'title':title,'sub':'યોગ વશિષ્ઠ','video':yt,'videoOffset':0,'duration':int(dur),'audio':[],'words':words}
open(out,'w',encoding='utf-8').write(f"// One talk for the Listen · Watch · Read page (study/index.html?t={yt}) — made by mkstudy.py (sudhar-desk pipeline/yt).\n// Text: the Sudhar Desk Doc made from YouTube's captions (not yet hand-checked). Times: the video's caption words matched to it ({heard*100:.0f}% heard). No audio master: the video is the clock.\nwindow.__STUDY__ = "+json.dumps(J,ensure_ascii=False,separators=(',',':'))+";\n")
print(yt,'paras',len(paras),'words',len(words),f'heard {heard:.1%}', 'minutes',round(int(dur)/60))
