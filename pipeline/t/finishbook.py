"""finishbook.py NN "how" DOCJSON — like finishtalk.py, for a second round with the book on a talk that is already posted (the row gets one more sentence).
Last step for any talk in talks.json (finishall.py is only for Yog Vashisth), after the Doc was written:
Doc == bcNN/new.txt, then review/VID.json, the PROCESS.md row ("Sarvam pass to follow" -> how) and the read-along. Commit and push after it."""
import json,sys,subprocess as sp,datetime
N,HOW,F=sys.argv[1:4]; C=json.load(open('talks.json'))[N]; V=C['vid']; day=datetime.date.today(); dd=f'{day.day} {day.strftime("%b")}'; R='/home/claude/sudhar-desk'
o=sp.run(['python3','-I','../doctext.py',F,f'bc{N}/new.txt'],capture_output=True,text=True).stdout.strip(); print(o[-22:]); assert o.endswith('True')
rp=f'{R}/review/{V}.json'; om={x['id']:x for x in json.load(open(rp))['items']}; it=json.load(open(f'bc{N}/items.json')); t=open(f'bc{N}/new.txt').read(); new=0; k=[]
for x in it:
    assert t.count(x['cur'])==1,x
    if x['cur']==x['alt']: continue   # changed and changed back
    if not x.get('src'): x['src']='book'; x['heard']=None; new+=1
    k.append(x)
ids=[x['id'] for x in k]; assert len(set(ids))==len(ids); assert all(x.get('t') is not None for x in k)
json.dump({'v':1,'yt':V,'items':k,'made':f'{day}-claude-bookcheck'},open(rp,'w'),ensure_ascii=False,indent=0)
p=R+'/pipeline/PROCESS.md'; s=open(p).read(); row=[l for l in s.split('\n') if f'| {V} |' in l]; assert len(row)==1 and row[0].endswith(' |')
s=s.replace(row[0],row[0][:-2]+f"; then {dd}: {HOW}, Doc written from files and read back equal, {len(k)} ✎, {len(t.split()):,} words |"); open(p,'w').write(s)
print('items',len(it),'->',len(k),'from the reading',new,'checks',sum(x['kind']=='check' for x in k))
q=f'/home/claude/antaryatra/study/t/{V}.js'
r=sp.run(['python3','-I','mkstudy.py',f'../work/bc{N}/new.txt',f'{R}/sync/{V}.tsv',V,C['app'],str(C['dur']),q,C['sub']],cwd='/home/claude/sv/yt3',capture_output=True,text=True); print(r.stdout.strip()[-120:],r.stderr[-300:]); assert r.returncode==0
s=open(q).read(); z="the Sudhar Desk Doc made from YouTube's captions (not yet hand-checked)"; assert s.count(z)==1
open(q,'w').write(s.replace(z,f"the Sudhar Desk Doc (YouTube captions + Sarvam + a full reading + the printed book, {dd}; not yet hand-checked)"))
