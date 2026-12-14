import json,sys,re
# ext.py out.tsv file1.json [file2.json ...] — collect "ms word" lines from saved get_page_text outputs, keeping order
seq=[]; seen=set()
for f in sys.argv[2:]:
    t=json.load(open(f))[0]['text']
    lines=re.findall(r'^(\d+) (\S+)$',t,re.M)
    if 'tail reversed' in t[:300]: lines=lines[::-1]
    # drop a possibly cut last line of a forward piece / first of a reversed piece
    if 'tail reversed' in t[:300]: lines=lines[1:]
    else: lines=lines[:-1] if 'CAPEND' not in t else lines
    seq.append(lines)
# merge: forward pieces in order; overlap resolved by first time of next piece
out=[]
for lines in seq:
    if out:
        last=int(out[-1][0])
        # find where this piece passes the end of out (by position: match the last 5 tokens)
        tail=out[-5:]; k=None
        for i in range(len(lines)-5):
            if lines[i:i+5]==tail: k=i+5; break
        if k is None: k=next(i for i,l in enumerate(lines) if int(l[0])>last)
        lines=lines[k:]
    out+=lines
open(sys.argv[1],'w').write('\n'.join(f'{a}\t{b}' for a,b in out)+'\n'); print(sys.argv[1],'words',len(out))
