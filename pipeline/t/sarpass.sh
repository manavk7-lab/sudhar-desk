#!/bin/bash
# sarpass.sh NN VID K1 K2 — set up the Sarvam pass of a captions-first Doc (Doc text = ../yt3/yNN_final.txt)
set -e; cd $(dirname $0); export SD_REPO=/home/claude/sudhar-desk; N=$1 V=$2; shift 2
mkdir -p vy$N; for x in doc doc_orig doc_exact; do cp ../yt3/y${N}_final.txt vy$N/$x.txt; done; echo '[]' > vy$N/backbone_items.json; cp vy89/mantra_draft.json vy$N/; ln -sfn vy$N v$N
rm -rf audio/myv$N; ./mkmy.sh $N "$@" | tail -1
bash t/fusem.sh vy$N audio/myv$N $V /home/claude/sv/book/yv${N}_gu.txt "$@" 2>&1 | tail -9; wc -c vy$N/sar.txt vy$N/doc.txt
