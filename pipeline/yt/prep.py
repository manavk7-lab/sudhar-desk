"""prep.py cNN.tsv KEY — captions -> paragraphs (raw.txt, raw_words.json) and agent input files KEY_in_N.txt"""
import sys,re,json
src,key=sys.argv[1:3]
L=[l.split('\t') for l in open(src,encoding='utf-8').read().split('\n') if l]
W=[]; skip=False
for ms,w in L:
    if w.startswith("["): skip=True; sk=0
    if not skip: W.append([int(ms),w])
    else:
        sk+=1
        if sk>6: skip=False
    if w.endswith(']'): skip=False
# paragraphs: break after a word when the next word starts >= 2.5 s later and the paragraph has >= 40 words,
# or >= 1.5 s with a sentence end and >= 90 words, or forced at >= 170 words at the longest pause in the last 30 words
P=[]; cur=[]
for i,(ms,w) in enumerate(W):
    cur.append(i)
    gap=(W[i+1][0]-ms) if i+1<len(W) else 9e9
    n=len(cur)
    if i+1==len(W) or (gap>=2500 and n>=40) or (gap>=1500 and w[-1] in '.?!' and n>=90):
        P.append(cur); cur=[]
    elif n>=170:
        # cut at the longest pause among the last 40 words
        best=max(cur[-40:-1], key=lambda j:W[j+1][0]-W[j][0]); k=cur.index(best)+1
        P.append(cur[:k]); cur=cur[k:]
raw='\n\n'.join(' '.join(W[j][1] for j in p) for p in P)+'\n'
open(f'{key}_raw.txt','w',encoding='utf-8').write(raw)
json.dump({'words':W,'paras':P},open(f'{key}_words.json','w'),ensure_ascii=False)
# agent files ~2800 words each
chunks=[]; c=[]; n=0
for pi,p in enumerate(P):
    c.append(pi); n+=len(p)
    if n>=2800: chunks.append(c); c=[]; n=0
if c:
    if chunks and n<900: chunks[-1]+=c
    else: chunks.append(c)
for k,ch in enumerate(chunks,1):
    out=[]
    for pi in ch:
        p=P[pi]; s=[]
        for j in p:
            w=W[j][1]; gap=(W[j+1][0]-W[j][0]) if j+1<len(W) else 0
            s.append(w+(f' ⟨{gap/1000:.1f}⟩' if gap>=500 and j!=p[-1] else ''))
        m,sec=divmod(W[p[0]][0]//1000,60)
        out.append(f'p{pi+1:04d} [{m:02d}:{sec:02d}] '+' '.join(s))
    open(f'{key}_in_{k}.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
print(key,'words',len(W),'paras',len(P),'chunks',len(chunks),[sum(len(P[i]) for i in ch) for ch in chunks])
