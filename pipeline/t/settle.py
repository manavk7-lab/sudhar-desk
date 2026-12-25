"""settle.py NN VID ID CUR ALT WHY — a judge's question answered by the word that fits (Manav, 23 Dec): writes CUR (new) for ALT (now in the text)
in vyNN/final.txt + bcNN/final.txt and turns the ✎ question ID into a done change, in rv_items.json and in the repo's review file."""
import json,sys
N,V,I,cur,alt,why=sys.argv[1:7]
for p in (f'vy{N}/final.txt',f'bc{N}/final.txt'):
    s=open(p).read(); assert s.count(alt)==1,(p,s.count(alt)); open(p,'w').write(s.replace(alt,cur))
for p in (f'vy{N}/rv_items.json',f'/home/claude/sudhar-desk/review/{V}.json'):
    d=json.load(open(p)); it=d if isinstance(d,list) else d['items']; k=[x for x in it if x['id']==I]; assert len(k)==1
    k[0].update(cur=cur,alt=alt,kind='applied',conf='likely',why=why); json.dump(d,open(p,'w'),ensure_ascii=False,**({} if isinstance(d,list) else {'indent':0}))
print('settled',cur)
