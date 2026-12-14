"""assemble.py KEY — join the agents' paragraphs (KEY_out_*.json) into KEY_final.txt, check every paragraph against the
captions, and make the ✎ items for word changes (KEY_items.json) plus KEY_orig.txt (final punctuation, caption words) for
revertcheck. A paragraph whose words changed too much (or is missing) falls back to the captions + rule fixes."""
import json,re,sys,glob,difflib,hashlib
key=sys.argv[1]
D=json.load(open(f'{key}_words.json',encoding='utf-8')); W=D['words']; P=D['paras']
OUT={}; NOTES=[]
for f in sorted(glob.glob(f'{key}_out_*.json')):
    o=json.load(open(f,encoding='utf-8')); OUT.update(o.get('paras',{})); NOTES+=o.get('notes',[])
PUN='.,?!;:।॥'
def bare(w): return w.strip(PUN+'"\'“”‘’()[]-–—…')
FILL={'હેને','હને','હેં','હેંને'}
def rulefix(words):
    out=[]
    for w in words:
        b=bare(w)
        if b in FILL:
            if out and w[-1] in '.?!' and out[-1][-1] not in '.?!,': out[-1]+=w[-1]
            continue
        rep={'જોવે':'જોઈએ','નહિ':'નહીં','નહી':'નહીં','કઈ':'કંઈ','કાઈ':'કંઈ','કઈક':'કંઈક','અહી':'અહીં','અહિયા':'અહીંયા','છતા':'છતાં','ઉભો':'ઊભો'}.get(b)
        out.append(w.replace(b,rep) if rep else w)
    return out
paras=[]; orig=[]; items=[]; fallback=[]; stats={'changed_words':0}
def hid(*x): return hashlib.md5('|'.join(x).encode()).hexdigest()[:8]
for pi,p in enumerate(P):
    pid=f'p{pi+1:04d}'
    raw=[W[j][1] for j in p]; ms=[W[j][0] for j in p]
    txt=OUT.get(pid)
    if txt is not None and txt.strip()=='' and all(bare(w) in FILL|{'હા'} for w in [W[j][1] for j in p]):
        txt=None; fin=[]; paras.append(''); orig.append(''); continue
    if txt:
        txt=re.sub(r'⟨[^⟩]*⟩','',txt); txt=re.sub(r'["“”]','',txt); txt=re.sub(r'\s+',' ',txt).strip()
        fin=txt.split()
    else: fin=None
    A=[bare(w) for w in raw]
    ok=False
    if fin:
        B=[bare(w) for w in fin]
        sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
        changed=sum(max(i2-i1,j2-j1) for op,i1,i2,j1,j2 in sm.get_opcodes() if op!='equal')
        ok = changed <= max(12, 0.25*len(A)) or pid in __import__('os').environ.get('SD_ACCEPT','').split(',')
    if not ok:
        fallback.append(pid); fin=rulefix(raw); B=[bare(w) for w in fin]
        if fin and fin[-1][-1] not in '.?!': fin[-1]+='.'
        sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
    # orig paragraph: final tokens where words are equal, caption words where they differ
    o=[]; regions=[]
    for op,i1,i2,j1,j2 in sm.get_opcodes():
        if op=='equal': o+=fin[j1:j2]
        else:
            o+=raw[i1:i2]; regions.append((i1,i2,j1,j2))
    paras.append(' '.join(fin)); orig.append(' '.join(o))
    for i1,i2,j1,j2 in regions:
        stats['changed_words']+=max(i2-i1,j2-j1)
        items.append({'pi':pi,'j1':j1,'j2':j2,'alt_words':raw[i1:i2],'t':ms[i1] if i1<len(ms) else ms[-1],
                      'pid':pid,'fb':pid in fallback})
# RULES 12: a paragraph never ends in the middle of a sentence — join it to the next one
fp=[]; op=[]
for a,b in zip(paras,orig):
    if not a: continue
    if fp and fp[-1].rstrip()[-1:] not in '.?!': fp[-1]+=' '+a; op[-1]+=' '+b
    else: fp.append(a); op.append(b)
final='\n\n'.join(fp)+'\n'; origt='\n\n'.join(op)+'\n'
final=re.sub(r' +([.,?!])',r'\1',final); origt=re.sub(r' +([.,?!])',r'\1',origt)
open(f'{key}_final.txt','w',encoding='utf-8').write(final); open(f'{key}_orig.txt','w',encoding='utf-8').write(origt)
# items: cur = changed final tokens with context, unique in final; alt = same context with caption words
F=final; PL=[p.split() for p in paras]
def flex(s): return r'\s+'.join(re.escape(x) for x in s.split())
def count(s): return len(re.findall(flex(s),F)) if s.strip() else 0
noteby={}
for n in NOTES: noteby.setdefault(n.get('p'),[]).append(n)
out=[]; bad=0
from collections import defaultdict
byp=defaultdict(list)
for it in items: byp[it['pi']].append(it)
for pi,its in byp.items():
    fin=PL[pi]; its.sort(key=lambda x:x['j1'])
    # windows [a,b) in fin; regions inside keep their own replacement
    groups=[]
    for it in its:
        L=1; a=max(0,it['j1']-L); b=min(len(fin),it['j2']+L)
        if groups and a<=groups[-1]['b']: g=groups[-1]; g['b']=max(g['b'],b); g['regs'].append(it)
        else: groups.append({'a':a,'b':b,'regs':[it]})
    changed=True
    while changed:
        changed=False
        for g in groups:
            def mk(g):
                cur=' '.join(fin[g['a']:g['b']]); seq=[]; k=g['a']
                for r in g['regs']: seq+=fin[k:r['j1']]+r['alt_words']; k=r['j2']
                seq+=fin[k:g['b']]; return cur,' '.join(seq)
            g['cur'],g['alt']=mk(g)
            if count(g['cur'])!=1 and not g.get('stuck'):
                if g['a']>0 or g['b']<len(fin):
                    g['a']=max(0,g['a']-1); g['b']=min(len(fin),g['b']+1); changed=True
                else: g['stuck']=True
        # merge groups that now overlap
        m=[]
        for g in groups:
            if m and g['a']<=m[-1]['b']: m[-1]['b']=max(m[-1]['b'],g['b']); m[-1]['regs']+=g['regs']; m[-1].pop('stuck',None); changed=True
            else: m.append(g)
        groups=m
    for g in groups:
        if count(g['cur'])!=1: bad+=1; continue
        whys=[]
        for it in g['regs']:
            j1,j2=it['j1'],it['j2']
            nb=[x for x in noteby.get(it['pid'],[]) if set(bare(w) for w in x.get('to','').split()) & set(bare(w) for w in fin[j1:j2]) or (not fin[j1:j2] and set(bare(w) for w in x.get('from','').split()) & set(bare(w) for w in it['alt_words']))]
            w=nb[0]['why'] if nb else ('rule fix (captions only)' if it['fb'] else 'change from the clean-up (captions only)')
            if not fin[j1:j2] and any(bare(x) in FILL for x in it['alt_words']): w='filler deleted (RULES 7)'
            if w not in whys: whys.append(w)
        out.append({'id':hid(g['cur'],g['alt']),'cur':g['cur'],'alt':g['alt'],'kind':'applied','conf':'likely','why':'; '.join(whys)[:200],'heard':None,'t':g['regs'][0]['t']})
json.dump(out,open(f'{key}_items.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(key,'paras',len(P),'fallback',len(fallback),fallback[:8],'items',len(out),'not unique',bad,'changed words',stats['changed_words'],
      'words',len(final.split()))
