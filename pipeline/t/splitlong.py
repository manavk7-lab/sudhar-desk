"""splitlong.py KEY [MAX] — after assemble.py: a paragraph longer than MAX words (joined parts) is split at sentence ends, never inside a ✎ item"""
import sys,re,json
K=sys.argv[1]; M=int(sys.argv[2]) if len(sys.argv)>2 else 190; t=open(K+'_final.txt').read(); it=json.load(open(K+'_items.json'))
sp=[]
for x in it:
    i=t.find(x['cur']); assert t.count(x['cur'])==1,x['cur']; sp.append((i,i+len(x['cur'])))
cut=[]
pos=0
for p in t.split('\n\n'):
    w=[m for m in re.finditer(r'\S+',p)]; n=len(w)
    if n>M:
        k=round(n/120); last=0
        for q in range(1,k):
            want=q*n/k; best=None
            for i in range(last+45,n-45):
                if w[i].group()[-1] in '.?!' and not any(a<pos+w[i].end()<b for a,b in sp):
                    c=abs(i-want)
                    if best is None or c<best[0]: best=(c,i)
            if best and best[0]<n/k*0.6: cut.append(pos+w[best[1]].end()); last=best[1]
    pos+=len(p)+2
for c in sorted(cut,reverse=True):
    assert t[c]==' '; t=t[:c]+'\n\n'+t[c+1:]
for x in it: assert t.count(x['cur'])==1,x['cur']
open(K+'_final.txt','w').write(t); P=t.strip().split('\n\n'); print(K,'cuts',len(cut),'paras',len(P),'longest',max(len(p.split()) for p in P))
