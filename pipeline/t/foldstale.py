"""foldstale.py bcNN — after applybookcheck + mergeitems: a ✎ item whose text a reading row changed again (cur no longer in new.txt) is folded into
the item of that row (its alt gets the older wording), and an item whose cur is there more than once gets more words around it (from the first text)."""
import json,sys,re
D=sys.argv[1]; t=open(D+'/new.txt').read(); p=D+'/items.json'; it=json.load(open(p)); left=[]
def words(s,i,n,back):
    if back: m=re.search(r'(?:\S+\s+){%d}$'%n,s[:i]); return m.group(0) if m else ''
    m=re.match(r'(?:\s*\S+){1}(?:\s+\S+){%d}'%(n-1),s[i:]); return m.group(0) if m else ''
for x in list(it):
    if t.count(x['cur'])!=0: continue
    ys=[y for y in it if y is not x and t.count(y['cur'])==1 and y['alt'].count(x['cur'])==1]
    if len(ys)==1: y=ys[0]; y['alt']=y['alt'].replace(x['cur'],x['alt']); y['why']=(y.get('why','')+'; '+x.get('why','')).strip('; '); y.setdefault('heard',x.get('heard')); it.remove(x); print('folded',x['cur'],'->',y['cur'][:60]); continue
    left.append((x['id'],x['cur'],x['alt'],x.get('t')))
json.dump(it,open(p,'w'),ensure_ascii=False)
for l in left: print('LEFT',l)
for x in it:
    if t.count(x['cur'])>1: print('TWICE',x['id'],x['cur'],x['alt'],x.get('t'),[t[max(0,m.start()-60):m.end()+30] for m in re.finditer(re.escape(x['cur']),t)])
