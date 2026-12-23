#!/bin/bash
# pushpart.sh PART VID — commit + push both repos after finishall.py
T="

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01BqwzUN3pa6NduV51YfZwQo"
cd /home/claude/sudhar-desk; git add review/$2.json pipeline; git commit -qm "Yog Vashisth $1: Sarvam pass + checked against the speaker's book$T"; git pull -q --rebase --autostash 2>&1|tail -1; git push -q 2>&1|tail -1; echo "sudhar-desk $(git log -1 --format=%h) $(git status -sb|head -1)"
cd /home/claude/antaryatra; git add study/t/$2.js; git stash -q; git pull -q --rebase; git stash pop -q; node scripts/build-talks.mjs | grep -i "thoughts\|error"; node scripts/build-catalog.mjs >/dev/null; node scripts/stamp.mjs >/dev/null; git add -A; git commit -qm "Yog Vashisth $1 read-along: Sarvam + book check$T"; git push -q 2>&1|tail -1; echo "antaryatra $(git log -1 --format=%h) $(git status -sb|head -1)"
