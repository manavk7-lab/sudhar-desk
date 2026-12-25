"""addtalk.py N — add a captions-first talk of any series to Sudhar Desk + Infinite (settings in talks.json: vid, doc, desk title, after (desk VID),
app title, sub, after_app (study id), dur, row). Like addone.py, which is only for Yog Vashisth."""
import re,json,sys,subprocess as sp,datetime,os
n=sys.argv[1]; C=json.load(open('talks.json'))[n]; v=C['vid']
R='/home/claude/sudhar-desk'; A='/home/claude/antaryatra'; Y='/home/claude/sv/yt3'; day=datetime.date.today(); dd=f'{day.day} {day.strftime("%b")}'
o=sp.run(['python3','reg.py','y'+n,v],cwd=Y,capture_output=True,text=True); print(o.stdout.strip()[-80:],o.stderr[-200:]); assert o.returncode==0
it=json.load(open(f'{R}/review/{v}.json'))['items']; w=len(open(f'{Y}/y{n}_final.txt').read().split())
s=open(R+'/index.html').read(); assert v not in s
k=re.findall(r"  \{yt:'%s',[^\n]*\},?\n"%re.escape(C['after']),s); assert len(k)==1; last=k[0].rstrip('\n'); new=f"  {{yt:'{v}',doc:'{C['doc']}',title:'{C['desk']}'}}"
s=s.replace(k[0],last+('' if last.endswith(',') else ',')+'\n'+new+(',' if last.endswith(',') else '')+'\n')
a=re.search(r"APP_VERSION='([^']+)'",s).group(1); b=f'{day}'+(chr(ord(a[-1])+1) if a.startswith(str(day)) else 'a'); s=s.replace(a,b); open(R+'/index.html','w').write(s); open(R+'/version.txt','w').write(b+'\n')
p=open(R+'/pipeline/PROCESS.md').read(); row=f"| {C['desk']} | {v} | {C['row']} | captions first, {dd}, {len(it)} ✎, {w:,} words; Sarvam pass to follow |\n"
H="### પ્રણવ યોગ સિદ્ધ ગીતા (talks 3–7, recorded 25 Nov 2026)\n\n| Talk | Video | What | Status |\n|---|---|---|---|\n"
if 'પ્રણવ' in C['desk']:
    # rows of this series stand in the order of their numbers
    rows=re.findall(r'\| પ્રણવ યોગ સિદ્ધ ગીતા - (\d+) \|[^\n]*\n',p); num=int(re.search(r'- (\d+)$',C['desk']).group(1)); nxt=[x for x in map(int,rows) if x>num]
    if nxt: q=re.search(r'\| પ્રણવ યોગ સિદ્ધ ગીતા - %d \|'%min(nxt),p).start(); p=p[:q]+row+p[q:]
    elif rows: p=p.rstrip('\n')+'\n'+row
    else: p=p.rstrip('\n')+'\n\n'+H+row
else:
    q=re.findall(r"\| [^\n|]*\| %s \|[^\n]*\n"%re.escape(C['after']),p); assert len(q)==1; p=p.replace(q[0],q[0]+row)
open(R+'/pipeline/PROCESS.md','w').write(p)
d=open(A+'/js/data.js').read()
if v not in d:
    k=re.findall(r"\{t:'[^']+', y:'%s'\}"%re.escape(C['after_app']),d); assert len(k)==1; open(A+'/js/data.js','w').write(d.replace(k[0],k[0]+f",\n  {{t:'{C['app']}', y:'{v}'}}")); print('added to data.js')
S=open(A+'/js/study.js').read(); assert v not in S
k=re.findall(r'  \{ id: "%s"[^\n]*\n'%re.escape(C['study_after']),S); assert len(k)==1
open(A+'/js/study.js','w').write(S.replace(k[0],k[0]+f'  {{ id: "{v}", video: "{v}", title: "{C["app"]}", sub: "{C["sub"]}", minutes: {round(C["dur"]/60)} }},\n'))
r=sp.run(['python3','-I','mkstudy.py',f'y{n}_final.txt',f'{R}/sync/{v}.tsv',v,C['app'],str(C['dur']),f'{A}/study/t/{v}.js',C['sub']],cwd=Y,capture_output=True,text=True); print(r.stdout.strip()[-120:],r.stderr[-300:]); assert r.returncode==0
print('version',b)
