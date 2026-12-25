"""foldpartial.py bcNN VID — after foldstale: a ✎ item that a book/reading row touched only partly (cur gone from new.txt) or that is now there twice.
Takes the whole stretch of final.txt that the item and the rows share, and makes one item of it: cur = the new wording, alt = that stretch with every earlier
✎ item in it undone. Items inside the stretch are folded in."""
import json,sys,hashlib
D,V=sys.argv[1:3]; f=open(D+'/final.txt').read(); t=open(D+'/new.txt').read(); p=D+'/items.json'; it=json.load(open(p))
rev=json.load(open(f'/home/claude/sudhar-desk/review/{V}.json'))['items']; RW=json.load(open(D+'/rows_apply.json'))
R=sorted((f.find(r[0]),f.find(r[0])+len(r[0]),r[1],r[2]) for r in RW)
def f2t(x):            # position in final -> position in new (x not inside a row)
    d=0
    for a,b,n,_ in R:
        if b<=x: d+=len(n)-(b-a)
    return x+d
def t2f(x,end=False):  # position in new -> position in final; inside a row -> that row's start / end
    d=0
    for a,b,n,_ in R:
        s=a+d; e=s+len(n)
        if x>=e: d+=len(n)-(b-a); continue
        if x>s: return b if end else a
        break
    return x-d
chk=f
for a,b,n,_ in reversed(R): chk=chk[:a]+n+chk[b:]
assert chk==t,'new.txt is not final.txt + rows'
rp=[(f.find(z['cur']),z) for z in rev if f.count(z['cur'])==1]; rp=[(a,a+len(z['cur']),z) for a,z in rp]
rid={z['id']:(a,b) for a,b,z in rp}
for x in [x for x in it if t.count(x['cur'])!=1]:
    if x['id'] not in rid: print('NOT FROM BEFORE',x['id'],x['cur']); continue
    a,b=rid[x['id']]; why=[x.get('why') or '']
    if t.count(x['cur'])>1 and not any(r[0]<b and r[1]>a for r in R):   # unchanged, only no longer unique: take a word more on the left
        while t.count(t[f2t(a):f2t(b)])>1: a=f.rfind(' ',0,a-1)+1
    while True:
        a0,b0=a,b
        for r in R:
            if r[0]<b and r[1]>a: a,b=min(a,r[0]),max(b,r[1])
        for c,d,z in rp:
            if c<b and d>a: a,b=min(a,c),max(b,d)
        for y in it:
            i=t.find(y['cur'])
            if y is not x and t.count(y['cur'])==1 and i<f2t(b) and i+len(y['cur'])>f2t(a): a,b=min(a,t2f(i)),max(b,t2f(i+len(y['cur']),True))
        if t.count(t[f2t(a):f2t(b)])>1: a=f.rfind(' ',0,a-1)+1
        if (a,b)==(a0,b0): break
    cur=t[f2t(a):f2t(b)]; alt=f[a:b]
    for c,d,z in sorted([q for q in rp if a<=q[0] and q[1]<=b],key=lambda q:-q[0]): alt=alt[:c-a]+z['alt']+alt[d-a:]
    A,B=f2t(a),f2t(b); gone=[]
    for y in list(it):
        if y is x: continue
        i=t.find(y['cur'])
        if t.count(y['cur'])==1 and i<B and i+len(y['cur'])>A:
            assert A<=i and i+len(y['cur'])<=B,(cur,y['cur']); gone.append(y); it.remove(y); why.append(y.get('why') or '')
    it.remove(x)
    if cur!=alt: it.append(dict(x,cur=cur,alt=alt,why='; '.join(dict.fromkeys(w for w in why if w))[:200],id=hashlib.sha1((cur+alt).encode()).hexdigest()[:8]))
    print('one item',repr(cur[:90]),'|',repr(alt[:90]),'folded',len(gone))
it.sort(key=lambda q:q.get('t') or 0); json.dump(it,open(p,'w'),ensure_ascii=False)
