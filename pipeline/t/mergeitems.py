# merge ✎ items whose spans overlap: usage mergeitems.py new.txt items.json
import json,sys
import re,difflib
def ratio(x,y): b=lambda z: re.sub(r'[^\w\u0a80-\u0aff]','',' '.join(z)); return difflib.SequenceMatcher(None,b(x),b(y)).ratio()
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
            else:   # the shared words differ in punctuation or spelling: cut them off one side by word count
                A=a['alt'].split(); Bw=b['alt'].split(); alt=None; O=o.split(); m=len(O)+3
                if f>e:   # the words of A's end and of B's start that stand for the shared words (B's version is kept)
                    c=[(ratio(A[-ii:],O)+ratio(Bw[:jj],O),-abs(ii-jj),ii,jj) for ii in range(1,min(m,len(A))+1) for jj in range(1,min(m,len(Bw))+1)]
                    r,_,ii,jj=max(c)
                    if r>=1.2: alt=" ".join(A[:-ii]+Bw)
                else:   # b lies inside a: its words in a's old text (spelt or punctuated differently) become b's old text
                    C=b['cur'].split(); c=[(ratio(A[u:u+z],C),-abs(z-len(C)),u,z) for u in range(len(A)) for z in range(max(1,len(C)-2),len(C)+4) if u+z<=len(A)]
                    r,_,u,z=max(c)
                    if r>=0.85: alt=" ".join(A[:u]+Bw+A[u+z:])
                if alt is None: sys.exit('cannot merge %s %s'%(a,b))
                print('CHECK merge:',end=' ')
            a['cur']=t[p:max(e,f)]; a['alt']=alt; a['why']+='; '+b['why']; assert t.count(a['cur'])==1
            it.pop(j); n+=1; print('merged',a['cur'],'|',alt); break
    else: break
json.dump(it,open(sys.argv[2],'w'),ensure_ascii=False,indent=0); print('merged',n,'items',len(it))
