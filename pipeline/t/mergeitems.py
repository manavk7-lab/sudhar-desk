# merge ✎ items whose spans overlap: usage mergeitems.py new.txt items.json
import json,sys
t=open(sys.argv[1]).read(); it=json.load(open(sys.argv[2])); n=0
while True:
    S=sorted((t.find(x['cur']),i) for i,x in enumerate(it) if t.count(x['cur'])==1)
    for (p,i),(q,j) in zip(S,S[1:]):
        a,b=it[i],it[j]; e=p+len(a['cur'])
        if q<e:
            f=q+len(b['cur']); o=t[q:min(e,f)]
            if f>e and a['alt'].endswith(o): alt=a['alt'][:-len(o)]+b['alt']
            elif f>e and b['alt'].startswith(o): alt=a['alt']+b['alt'][len(o):]
            elif f<=e and a['alt'].count(b['cur'])==1: alt=a['alt'].replace(b['cur'],b['alt'])
            else: sys.exit('cannot merge %s %s'%(a,b))
            a['cur']=t[p:max(e,f)]; a['alt']=alt; a['why']+='; '+b['why']; assert t.count(a['cur'])==1
            it.pop(j); n+=1; print('merged',a['cur'],'|',alt); break
    else: break
json.dump(it,open(sys.argv[2],'w'),ensure_ascii=False,indent=0); print('merged',n,'items',len(it))
