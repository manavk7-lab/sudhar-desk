#!/bin/bash
# wrapbook.sh NN VID [extra bookpunct args] — book punctuation for real, checks, file pieces for the Doc write
cd $(dirname $0); export SD_REPO=/home/claude/sudhar-desk; N=$1 V=$2; shift 2
cp bc$N/items.json bc$N/items_bak.json; python3 t/bookpunct.py bc$N/new.txt bc$N/book_gu.txt bc$N/items.json $SD_REPO/sync/$V.tsv "$@" > bc$N/bookpunct.log 2>&1 || { echo "BOOKPUNCT FAILED"; tail -3 bc$N/bookpunct.log; exit 1; }; head -3 bc$N/bookpunct.log
python3 t/addtimes.py bc$N/new.txt $SD_REPO/sync/$V.tsv bc$N/items.json | tail -1; python3 t/realign.py bc$N/new.txt bc$N/items.json bc$N/final.txt; python3 t/addtimes.py bc$N/new.txt $SD_REPO/sync/$V.tsv bc$N/items.json | tail -1; timeout 60 python3 t/mergeitems.py bc$N/new.txt bc$N/items.json | tail -3
python3 -c "import json;p='bc$N/items.json';it=json.load(open(p));k=[x for x in it if x['cur']!=x['alt'] or x['kind']=='check'];print('drop cancelled',[x['cur'] for x in it if x not in k]);json.dump(k,open(p,'w'),ensure_ascii=False,indent=0)"
python3 t/overlapcheck.py bc$N/new.txt bc$N/items.json | tail -3; python3 t/lastcheck.py bc$N/new.txt bc$N/items.json | tail -4
python3 - <<P
import json
it=json.load(open('bc$N/items.json')); al=json.load(open('vy$N/items_all_final.json')); al=al if isinstance(al,list) else al['items']; I={x['id']:x for x in it}
print('items',len(it),'same',sum(x['cur']==x['alt'] for x in it),'no time',[x['cur'] for x in it if x.get('t') is None],'checks',sum(x['kind']=='check' for x in it))
for x in al:
    if x['kind']=='check' and I.get(x['id'],{}).get('kind')!='check': print('  ASK CHANGED',x['cur'],'|',x['alt'],'=>',I.get(x['id']))
P
echo "dbl $(grep -coP '[,.?!]{2,}|\s[,.?!]' bc$N/new.txt)"; mkdir -p scratch; python3 t/docwrite.py bc$N/new.txt scratch/w$N
