"""ydiff.py KEY CAPS.tsv — after prep.py KEY (base = Sarvam's words with times): KEY_in_N.txt get, under each paragraph, every place where YouTube's captions
differ in a word (not only in spelling signs or punctuation). For the proofreaders of a talk whose base text is Sarvam's."""
import re,sys,json,glob,difflib
sys.path.insert(0,'/home/claude/sv/work/t')
from fuse import key
K,C=sys.argv[1:3]; N={'1':'એક','2':'બે','3':'ત્રણ','4':'ચાર','5':'પાંચ','6':'છ','7':'સાત','8':'આઠ','9':'નવ','10':'દસ'}
FILL={'હેને','હને','હેં','હેંને','હ','હા'}
def nk(w):
    w=re.sub(r'[^\w\u0a80-\u0aff]','',w); return '' if not w or w in FILL else key(N.get(w,w))
D=json.load(open(f'{K}_words.json')); W=D['words']; P=D['paras']; A=[nk(w[1]) for w in W]
c=[l.rstrip('\n').split('\t') for l in open(C) if l[:1].isdigit()]; c=[(int(a),b) for a,b in c]; B=[nk(b) for a,b in c]
ia=[i for i,k in enumerate(A) if k]; ib=[i for i,k in enumerate(B) if k]
sm=difflib.SequenceMatcher(None,[A[i] for i in ia],[B[i] for i in ib],autojunk=False); print('ratio',round(sm.ratio(),3))
pof={}
for pi,p in enumerate(P):
    for j in p: pof[j]=pi
out={}; n=0
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op=='equal': continue
    a=[ia[i] for i in range(i1,i2)]; b=[ib[j] for j in range(j1,j2)]
    if ''.join(A[i] for i in a)==''.join(B[j] for j in b): continue
    at=a[0] if a else ia[min(i1,len(ia)-1)]; s=(W[at][0])//1000; n+=1
    lo=ia[max(0,i1-3):i1]; hi=ia[i2:i2+3]
    out.setdefault(pof[at],[]).append(f"   [{s//60:02d}:{s%60:02d}] {' '.join(W[i][1] for i in lo)} ⟪{' '.join(W[i][1] for i in a)}⟫ {' '.join(W[i][1] for i in hi)} | Y: {' '.join(c[j][1] for j in b)}")
for f in sorted(glob.glob(f'{K}_in_*.txt')):
    L=[]
    for l in open(f).read().split('\n'):
        if not re.match(r'p\d{4} ',l): continue
        L.append(re.sub(r' ⟨[^⟩]*⟩','',l)); L+=out.get(int(l[1:5])-1,[])
    open(f,'w').write('\n'.join(L)+'\n'); print(f,len(L))
print('places',n)
