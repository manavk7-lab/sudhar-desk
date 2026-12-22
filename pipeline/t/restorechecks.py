"""restorechecks.py REVIEW.json TEXT.txt items_all_final.json — after overlap merging (fixov / mergeitems) a listen
question can end up as an item whose cur == alt, i.e. the question is lost. Put the judge's question back; drop
items that only cancelled out. Changes only the ✎ list."""
import json,sys
rp,tp,ap=sys.argv[1:]; j=json.load(open(rp)); t=open(tp,encoding='utf-8-sig').read(); a=json.load(open(ap)); a=a if isinstance(a,list) else a['items']
out=[]; r=d=k=0
for x in j['items']:
    if x['cur']!=x['alt']: out.append(x); continue
    p=t.find(x['cur']); e=p+len(x['cur']); c=[]
    for y in a:
        if y.get('kind')!='check' or y['cur']==y['alt'] or t.count(y['cur'])!=1: continue
        q=t.find(y['cur'])
        if p>=0 and q<e and q+len(y['cur'])>p: c.append((q,y))
    c.sort(key=lambda z:z[0])
    if not c:
        if x['kind']=='check': out.append(x); k+=1; print('no question found, kept',x['cur'])
        else: d+=1; print('dropped',x['cur'])
        continue
    s=min(z[0] for z in c); en=max(q+len(y['cur']) for q,y in c); alt=''; pos=s; ok=True
    for q,y in c:
        cur,al=y['cur'],y['alt']
        if q<pos:
            o=t[q:pos]
            if al.startswith(o): cur,al,q=cur[len(o):],al[len(o):],pos
            else:
                # the earlier part changed the shared words: trim the shared words off the later question
                w=0
                while w<min(len(cur),len(al)) and cur[w]==al[w]: w+=1
                if q+w>=pos-0: al=al[pos-q:]; cur=cur[pos-q:]; q=pos
                else: ok=False; break
        alt+=t[pos:q]+al; pos=q+len(cur)
    if not ok: c=c[:1]; s=c[0][0]; en=s+len(c[0][1]['cur']); alt=c[0][1]['alt']
    y=c[0][1]; cur=t[s:en]; assert t.count(cur)==1,cur
    out.append(dict(x,id=y['id'],cur=cur,alt=alt,kind='check',conf='unsure',why='; '.join(z[1]['why'] for z in c),heard=y.get('heard'),t=y.get('t') or x['t'],src='asr')); r+=1; print('restored',cur,'=>',alt)
ids=set(); 
for x in out: assert x['id'] not in ids,x['id']; ids.add(x['id'])
j['items']=out; json.dump(j,open(rp,'w'),ensure_ascii=False,indent=0); print('restored',r,'dropped',d,'kept',k,'items',len(out))
