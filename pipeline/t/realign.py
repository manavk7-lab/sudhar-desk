"""realign.py TEXT.txt items.json — repair ✎ items whose `cur` is no longer in the text exactly once (a later change touched
only punctuation inside them, or the phrase now occurs twice). The place is found from the item's time (between its
neighbours), the words are matched without punctuation, and the span is widened by whole words until it is unique."""
import json,sys,re
tp,ip=sys.argv[1:3]; old_t=open(sys.argv[3],encoding="utf-8-sig").read() if len(sys.argv)>3 else ''; t=open(tp,encoding='utf-8-sig').read(); it=json.load(open(ip))
T=[(m.group(),m.start(),m.end()) for m in re.finditer(r'\S+',t)]; bare=lambda w: re.sub(r'[^\w઀-૿]','',w); B=[bare(w) for w,_,_ in T]
good=sorted((x['t'],t.find(x['cur'])) for x in it if t.count(x['cur'])==1 and x.get('t') is not None)
def pos(ms):
    lo=[g for g in good if g[0]<=ms][-3:]; hi=[g for g in good if g[0]>ms][:3]; z=[g[1] for g in lo+hi]; z.sort(); return z[len(z)//2]
def place(x):
    if x.get('t') is not None: return pos(x['t'])
    a=x['alt'].strip()
    return old_t.find(a)*len(t)//max(1,len(old_t)) if old_t.count(a)==1 else None
n=0
for x in it:   # no line break at the ends of an item
    x['alt']=x['alt'].strip('\n') if not x['cur'].startswith('\n\n') else x['alt']
    if x['cur']!=x['cur'].strip('\n') and t.count(x['cur'].strip('\n'))==1: x['cur']=x['cur'].strip('\n')
for x in it:
    if t.count(x['cur'])==1: continue
    c=[bare(w) for w in x['cur'].split()]; p=place(x); H=[i for i in range(len(B)-len(c)+1) if B[i:i+len(c)]==c]
    if not H:   # words joined or split since (જગત રહિતપણું → જગતરહિતપણું): compare without spaces
        z=''.join(c); H=[]
        for i in range(len(B)):
            u='';k=i
            while k<len(B) and len(u)<len(z): u+=B[k]; k+=1
            if u==z and B[i]: H.append((i,k))
        if not H: print('NOT FOUND',x); continue
        i,k=min(H,key=lambda h:abs(T[h[0]][1]-(p or 0))); c=['']*(k-i); H=[i]
    if p is None and len(H)>1: print('WHERE?',len(H),x); continue
    p=T[H[0]][1] if p is None else p
    i=min(H,key=lambda i:abs(T[i][1]-p)); a,b=i,i+len(c)-1
    if abs(T[a][1]-p)>4000: print('FAR',x['cur'],T[a][1],p)
    alt=x['alt']; L=True
    while t.count(t[T[a][1]:T[b][2]])!=1:
        if L and a>0 and '\n' not in t[T[a-1][2]:T[a][1]]: a-=1; alt=T[a][0]+' '+alt
        elif b+1<len(T) and '\n' not in t[T[b][2]:T[b+1][1]]: b+=1; alt=alt+' '+T[b][0]
        L=not L
    old=x['cur']; x['cur']=t[T[a][1]:T[b][2]]; x['alt']=alt; n+=1; print('realigned',old,'=>',x['cur'],'|',alt)
json.dump(it,open(ip,'w'),ensure_ascii=False,indent=0); print('realigned',n)
