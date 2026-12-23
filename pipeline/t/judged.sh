#!/bin/bash
# judged.sh NN VID — after the judges: final text, merged ✎ list, book-check folder (nothing is written to the Doc yet)
cd $(dirname $0); export SD_REPO=/home/claude/sudhar-desk; N=$1 V=$2; RV=$SD_REPO/review/$V.json; F=vy$N/final.txt
python3 t/finalvid.py y$N 2>&1 | tail -5; python3 t/showdec2.py y$N | grep "^!!"
bash finalize.sh $N $V 2>&1 | tail -5; echo "dbl: $(grep -coP '[,.?!]{2,}|\s[,.?!]' $F)"
cp $RV vy$N/rv_before.json
python3 t/merge_review.py $RV $F vy$N/items_all_final.json asr 2>&1 | tail -3; python3 ../dropov.py $F $RV vy$N/items_all_final.json 2>&1 | tail -3
timeout 60 python3 ../fixov.py $F vy$N/doc_exact.txt $RV 2>&1 | tail -4 || echo "FIXOV HUNG"
python3 t/restorechecks.py $RV $F vy$N/items_all_final.json
python3 - <<P
import json,collections
it=json.load(open('$RV'))['items']; json.dump(it,open('vy$N/rv_items.json','w'),ensure_ascii=False); al=json.load(open('vy$N/items_all_final.json')); al=al if isinstance(al,list) else al['items']
ids={x['id']:x for x in it}; print(len(it),collections.Counter(x['kind'] for x in it),'no time',sum(x.get('t') is None for x in it))
for x in al:
    if x['kind']=='check' and ids.get(x['id'],{}).get('kind')!='check': print('  ASK NOT ON LIST',x['cur'],'|',x['alt'])
P
python3 t/overlapcheck.py $F vy$N/rv_items.json | tail -2; python3 t/lastcheck.py $F vy$N/rv_items.json | tail -3
rm -rf bc$N; mkdir bc$N; cp $F bc$N/; cp ../book/yv${N}_gu.txt bc$N/book_gu.txt; cp vy$N/sar.txt vy$N/book.txt bc$N/
python3 t/unbracket.py bc$N/final.txt vy$N/doc_orig.txt bc$N/book_gu.txt bc$N/unbr.json | tail -1; python3 t/bookbrackets.py bc$N/final.txt bc$N/book_gu.txt bc$N/bb.json | tail -1; cp bc$N/bb.json bc$N/bookcheck_out_z.json
