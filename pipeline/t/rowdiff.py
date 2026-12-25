import json,sys,re,difflib,glob
n=sys.argv[1]; P='.,?!;:।॥'
for f in sorted(glob.glob(f'bc{n}/bookcheck_out_[ab].json')):
    R=json.load(open(f)); w=0
    for r in R:
        a=[x.strip(P) for x in r[0].split()]; b=[x.strip(P) for x in r[1].split()]
        if a==b: continue
        w+=1; sm=difflib.SequenceMatcher(None,a,b,autojunk=False); o=[]
        for op,i1,i2,j1,j2 in sm.get_opcodes():
            if op!='equal': o.append(' '.join(a[max(0,i1-1):i2])+' → '+' '.join(b[max(0,j1-1):j2]))
        print(('S ' if r[3]=='sure' else 'l ' if r[3]=='likely' else '? ')+' ; '.join(o)+'  | '+r[2][:60])
    print(f,'rows',len(R),'word changes',w)
