"""reg.py KEY YT — write sync/YT.tsv (caption word times) and review/YT.json (✎ items) into the repo."""
import sys,json,subprocess
key,yt=sys.argv[1:3]; R='/home/claude/sudhar-desk'
src={'y63':'c63.tsv','y65':'c65.tsv','y66':'c66.tsv'}[key]
L=[l for l in open(src,encoding='utf-8').read().split('\n') if l]
open(f'{R}/sync/{yt}.tsv','w',encoding='utf-8').write(f'# Sudhar Desk sync — YouTube auto-caption word times for {yt} (ms<TAB>word)\n'+'\n'.join(L)+'\n')
rv=f'{R}/review/{yt}.json'
p=subprocess.run(['python3',f'{R}/pipeline/t/merge_review.py',rv,f'{key}_final.txt',f'{key}_items.json','claude-2026-12-14'],capture_output=True,text=True)
print(p.stdout.strip()[-200:],p.stderr.strip()[-300:])
d=json.load(open(rv)); 
for it in d['items']: it['src']='yt'; it['heard']=None
json.dump(d,open(rv,'w',encoding='utf-8'),ensure_ascii=False,indent=0); print(yt,'items',len(d['items']))
