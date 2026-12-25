"""secondhear.py items.json out.json — for a talk heard again from a better sound (engines S, Y new; O = the old Sarvam):
drop places that bring nothing new: number written as a digit; S = O and Y = the Doc (the first round already judged exactly this)."""
import sys,json,re
sys.path.insert(0,'t')
from fuse import key
DIG={'1':'એક','2':'બે','3':'ત્રણ','4':'ચાર','5':'પાંચ','6':'છ','7':'સાત','8':'આઠ','9':'નવ','10':'દસ','12':'બાર','14':'ચૌદ','16':'સોળ','18':'અઢાર','24':'ચોવીસ','25':'પચીસ','50':'પચાસ','100':'સો','1000':'હજાર'}
G=str.maketrans('૦૧૨૩૪૫૬૭૮૯','0123456789')
def n(s):
    o=[]
    for w in (s or '').split():
        w=w.strip('.,?!()'); d=w.translate(G); w=DIG.get(d,w)
        k=key(w)
        if k: o.append(k)
    return ''.join(o)
it=json.load(open(sys.argv[1])); keep=[]; c={'digit':0,'judged before':0}
for x in it:
    r=x['read']; D,S,Y,O=[n(v) for v in (x['old'],r.get('S'),r.get('Y'),r.get('O'))]
    if S==D: c['digit']+=1; continue
    if S==O and Y==D: c['judged before']+=1; continue
    keep.append(x)
json.dump(keep,open(sys.argv[2],'w'),ensure_ascii=False); print(len(it),'->',len(keep),c)
import collections
def cat(x):
    r=x['read']; D,S,Y,O=[n(v) for v in (x['old'],r.get('S'),r.get('Y'),r.get('O'))]
    return ('S=Y' if S==Y else 'Y=Doc' if Y==D else 'Y other')+(' O=S' if O==S else ' O=Doc' if O==D else ' O other')
print(collections.Counter(cat(x) for x in keep))
