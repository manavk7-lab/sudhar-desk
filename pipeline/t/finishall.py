# finishall.py NN VID PART DURATION "fix,maybe,ask" ROWS LISTEN DOCJSON — Doc == bcNN/new.txt; then ✎ list, log row, read-along
import json,sys,subprocess as sp,datetime
N,V,P,D,FMA,R,L,F=sys.argv[1:]; f,m,a=FMA.split(','); G=P.translate(str.maketrans('0123456789','૦૧૨૩૪૫૬૭૮૯'))
day=datetime.date.today(); dd=f'{day.day} {day.strftime("%b")}'
o=sp.run(['python3','-I','../doctext.py',F,f'bc{N}/new.txt'],capture_output=True,text=True).stdout.strip(); print(o); assert o.endswith('True')
rp=f'/home/claude/sudhar-desk/review/{V}.json'
om={x['id']:x for x in json.load(open(rp))['items']}; it=json.load(open(f'bc{N}/items.json')); t=open(f'bc{N}/new.txt').read(); nb=0
for x in it:
    assert t.count(x['cur'])==1 and x['cur']!=x['alt'],x
    if x['id'] in om and 'src' in om[x['id']]: x['src']=om[x['id']]['src']
    else: x['src']=x.get('src') or 'book'
    if x['src']=='book': x['heard']=None; nb+=1
json.dump({'v':1,'yt':V,'items':it,'made':f'{day}-claude-bookcheck'},open(rp,'w'),ensure_ascii=False,indent=0)
p='/home/claude/sudhar-desk/pipeline/PROCESS.md'; s=open(p).read(); k="Sarvam pass + book check to follow |"
row=[l for l in s.split('\n') if f'| {V} |' in l]; assert len(row)==1 and k in row[0]
s=s.replace(row[0],row[0].replace(k,f"{dd}: Sarvam pass (2 silent halves, desktop Chrome), judges ({f} fix, {m} maybe, {a} ask left for Manav) and the speaker's book (BOOKCHECK agent {R} rows + {L} listen-only, + book punctuation) in one Doc write from files, checked equal, {len(it)} ✎ |")); open(p,'w').write(s)
print('items',len(it),'book',nb,'checks',sum(x['kind']=='check' for x in it))
q=f'/home/claude/antaryatra/study/t/{V}.js'
r=sp.run(['python3','-I','mkstudy.py',f'../work/bc{N}/new.txt',f'/home/claude/sudhar-desk/sync/{V}.tsv',V,'યોગવશિષ્ઠ સાર‑'+G,D,q],cwd='/home/claude/sv/yt3',capture_output=True,text=True); print(r.stdout.strip()[-120:],r.stderr[-300:]); assert r.returncode==0
s=open(q).read(); z="the Sudhar Desk Doc made from YouTube's captions (not yet hand-checked)"; assert s.count(z)==1
open(q,'w').write(s.replace(z,f"the Sudhar Desk Doc (YouTube captions + Sarvam + checked against the speaker's book, {dd}; not yet hand-checked)"))
