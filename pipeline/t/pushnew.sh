#!/bin/bash
# pushnew.sh "message" — commit + push both repos after addone.py
T="

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01BqwzUN3pa6NduV51YfZwQo"
cd /home/claude/sudhar-desk; git add -A; git commit -qm "$1$T"; git pull -q --rebase; git push -q 2>&1|tail -1; echo "sudhar-desk $(git log -1 --format=%h) $(git status -sb|head -1)"
cd /home/claude/antaryatra; git stash -q -u; git pull -q --rebase; git stash pop -q; node scripts/build-talks.mjs | grep -i "thoughts\|error"; node scripts/build-catalog.mjs >/dev/null; node scripts/stamp.mjs >/dev/null; git add -A; git commit -qm "$1$T"; git push -q 2>&1|tail -1; echo "antaryatra $(git log -1 --format=%h) $(git status -sb|head -1)"
