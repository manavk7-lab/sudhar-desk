#!/bin/bash
# waitrun.sh NN KEY1 — wait until the first recorded part of KEY1 is in the cache, then run runNN.sh
cd $(dirname $0); export SD_WORK=$PWD
python3 -I - "$2" <<'P'
import sys,json,time,urllib.request,urllib.parse
U=open('/home/claude/sv/work/gasurl.txt').read().strip(); CK=open('/home/claude/sv/work/capkey.txt').read().strip()
while True:
    try:
        if json.load(urllib.request.urlopen(U+'?'+urllib.parse.urlencode({'action':'getcap','ck':CK,'key':sys.argv[1],'part':0}),timeout=60)).get('data'): break
    except Exception: pass
    time.sleep(60)
P
echo "started $(date +%T)"; exec ./run$1.sh
