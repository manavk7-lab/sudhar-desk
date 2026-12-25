# addone.py NN VID DOC PART DURATION CAM BOOKPARAS AFTERPART — add a captions-first talk to Sudhar Desk + Infinite, after part AFTERPART
import re,json,sys,subprocess as sp,datetime
n,v,d,p,dur,cam,bk,aft=sys.argv[1:]; dur=int(dur); G=str.maketrans('0123456789','૦૧૨૩૪૫૬૭૮૯'); g=p.translate(G); ga=aft.translate(G); m=round(dur/60)
R='/home/claude/sudhar-desk'; A='/home/claude/antaryatra'; Y='/home/claude/sv/yt3'; day=datetime.date.today(); dd=f'{day.day} {day.strftime("%b")}'
o=sp.run(['python3','reg.py','y'+n,v],cwd=Y,capture_output=True,text=True); print(o.stdout.strip()[-60:],o.stderr[-200:])
it=json.load(open(f'{R}/review/{v}.json'))['items']; w=len(open(f'{Y}/y{n}_final.txt').read().split())
def after(f,rx,new):
    s=open(f).read(); k=re.findall(rx,s); assert len(k)==1,(f,rx,len(k)); open(f,'w').write(s.replace(k[0],k[0]+new))
after(R+'/index.html',r"  \{yt:'[^']+',doc:'[^']+',title:'યોગ વશિષ્ઠ - %s'\},\n"%aft,f"  {{yt:'{v}',doc:'{d}',title:'યોગ વશિષ્ઠ - {p}'}},\n")
after(R+'/pipeline/PROCESS.md',r"\| યોગ વશિષ્ઠ - %s \|[^\n]*\n"%aft,f"| યોગ વશિષ્ઠ - {p} | {v} | camera file {cam}, {m//60} h {m%60} m; book paras {bk} | captions first, {dd}, {len(it)} ✎, {w:,} words; Sarvam pass + book check to follow |\n")
s=open(R+'/index.html').read(); a=re.search(r"APP_VERSION='([^']+)'",s).group(1); b=f'{day}'+(chr(ord(a[-1])+1) if a.startswith(str(day)) else 'a'); open(R+'/index.html','w').write(s.replace(a,b)); open(R+'/version.txt','w').write(b+'\n')
s=open(A+'/js/data.js').read(); c=re.search(r'(\d+) videos so far \(Dec 2026\)',s)
if v in s: print('already in data.js:',v)   # 25 Dec: the Listen/Watch session had put part 26 there first
else:
    k=re.findall(r"\{t:'યોગવશિષ્ઠ સાર‑%s', y:'[^']+'\}"%ga,s); assert len(k)==1; s=s.replace(k[0],k[0]+f",\n  {{t:'યોગવશિષ્ઠ સાર‑{g}', y:'{v}'}}")
    s=s.replace(c.group(0),f'{int(c.group(1))+1} videos so far (Dec 2026)'); open(A+'/js/data.js','w').write(s)
after(A+'/js/study.js',r'  \{ id: "[^"]+", video: "[^"]+", title: "યોગવશિષ્ઠ સાર‑%s"[^\n]*\n'%ga,f'  {{ id: "{v}", video: "{v}", title: "યોગવશિષ્ઠ સાર‑{g}", sub: "યોગવશિષ્ઠ સાર", minutes: {m} }},\n')
r=sp.run(['python3','-I','mkstudy.py',f'y{n}_final.txt',f'{R}/sync/{v}.tsv',v,'યોગવશિષ્ઠ સાર‑'+g,str(dur),f'{A}/study/t/{v}.js'],cwd=Y,capture_output=True,text=True); print(r.stdout.strip()[-120:],r.stderr[-300:]); assert r.returncode==0
print('version',b,c.group(0))
