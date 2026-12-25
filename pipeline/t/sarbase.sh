#!/bin/bash
# sarbase.sh NN CAPS.tsv KEY:START … — base text of a talk from Sarvam: words with times (sarts.py, overlaps merged) -> ../yt3/cNN.tsv -> prep.py -> ydiff.py
cd $(dirname $0); export SD_REPO=/home/claude/sudhar-desk; N=$1 C=$PWD/$2; shift 2; D=audio/sb$N; rm -rf $D; mkdir -p $D sb$N; S=""
for x in "$@"; do k=${x%%:*}; for f in $PWD/audio/m$k/${k}_cuts.json $PWD/audio/m$k/${k}_p*; do ln -sfn $f $D/; done; S="$S,$x"; done
python3 t/sarts.py $D sb$N ${S#,} | tail -4
python3 - <<P
import json
W=json.load(open('sb$N/sarw.json')); open('../yt3/c$N.sar.tsv','w').write(''.join(f'{int(w[0])}\t{w[2]}\n' for w in W)); print('words',len(W),'last',W[-1][:3])
P
cat sb$N/seams.txt | cut -c1-600
cd ../yt3; rm -f y${N}_in_*.txt; python3 prep.py c$N.sar.tsv y$N; python3 ../work/t/ydiff.py y$N $C
