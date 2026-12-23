# finishbook.py NN VID GUJNUM DURATION SARVAM_COUNT ROWS LISTEN DOCJSON
import json,sys,subprocess as sp
N,V,G,D,SC,R,L,F=sys.argv[1:]
o=sp.run(['python3','-I','../doctext.py',F,f'bc{N}/new.txt'],capture_output=True,text=True).stdout.strip(); print(o); assert o.endswith('True')
rp=f'/home/claude/sudhar-desk/review/{V}.json'
om={x['id']:x for x in json.load(open(rp))['items']}; it=json.load(open(f'bc{N}/items.json')); nb=0
for x in it:
    if x['id'] in om and 'src' in om[x['id']]: x['src']=om[x['id']]['src']
    else: x['src']=x.get('src') or 'book'
    if x['src']=='book': x['heard']=None; nb+=1
json.dump({'v':1,'yt':V,'items':it,'made':'2026-12-22-claude-bookcheck'},open(rp,'w'),ensure_ascii=False,indent=0)
p='/home/claude/sudhar-desk/pipeline/PROCESS.md'; s=open(p).read(); a=f"Doc written and checked equal, {SC} ✎; book check to follow |"
row=[l for l in s.split('\n') if f'| {V} |' in l]; assert len(row)==1 and a in row[0]
s=s.replace(row[0],row[0].replace(a,f"Doc written and checked equal, {SC} ✎; same day: checked against the speaker's book (BOOKCHECK agent {R} rows + {L} listen-only, + book punctuation), Doc written and checked equal, {len(it)} ✎ |")); open(p,'w').write(s)
print('items',len(it),'book',nb)
q=f'/home/claude/antaryatra/study/t/{V}.js'
r=sp.run(['python3','-I','mkstudy.py',f'../work/bc{N}/new.txt',f'/home/claude/sudhar-desk/sync/{V}.tsv',V,'યોગવશિષ્ઠ સાર‑'+G,D,q],cwd='/home/claude/sv/yt3',capture_output=True,text=True); print(r.stdout.strip()[-200:],r.stderr[-300:]); assert r.returncode==0
s=open(q).read(); a="the Sudhar Desk Doc made from YouTube's captions (not yet hand-checked)"; assert s.count(a)==1
open(q,'w').write(s.replace(a,"the Sudhar Desk Doc (YouTube captions + Sarvam + checked against the speaker's book, 22 Dec; not yet hand-checked)"))
