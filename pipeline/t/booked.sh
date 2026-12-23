#!/bin/bash
# booked.sh NN VID [extra bookpunct args] — after the BOOKCHECK agent: apply rows + book punctuation, checks (Doc not written yet)
cd $(dirname $0); export SD_REPO=/home/claude/sudhar-desk; N=$1 V=$2; shift 2
python3 -I t/applybookcheck.py $N $V 2>&1 | grep -E "^rows|LISTEN|SKIP|failed|bad|problems|not found|NOT"
python3 t/bookpunct.py bc$N/new.txt bc$N/book_gu.txt bc$N/items.json $SD_REPO/sync/$V.tsv --dry "$@" 2>&1 | cut -c1-150
