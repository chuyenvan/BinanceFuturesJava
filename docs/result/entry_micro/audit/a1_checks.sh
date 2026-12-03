#!/bin/bash
# A1 EM0 - kiem van hanh (chi doc)
W=~/claude_master/w3/emicro
echo "== reflog vz_e1_wt (moc 2026-12-03 15:30..16:40)"; cd ~/claude_master/vz_e1_wt && git reflog --date=iso -8 | head -8
git log --all --since='2026-12-03 15:30' --format='%h %ci %s' | head
echo "== git status emicro-related"; git status --porcelain | head -5
echo "== refs mtime"; ls -la --time-style=full-iso ~/src/BinanceFuturesJava/.git/refs/heads/research/vz-e1 ~/src/BinanceFuturesJava/.git/refs/remotes/origin/research/vz-e1 ~/src/BinanceFuturesJava/.git/worktrees/vz_e1_wt/index
echo "== python/em0 process"; ps -eo pid,lstart,cmd | grep -E 'em0_|emicro' | grep -v grep
echo "== zip/tmp"; find $W -name '*.zip' | wc -l; ls -A $W/tmp | wc -l; find /tmp -maxdepth 2 -name '*aggTrades*' 2>/dev/null | head -3
echo "== du"; du -sm $W/out/agg $W/out/kl $W; df -m / | tail -1
echo "== max month kl / day agg"; ls $W/out/kl | sed 's/.*_//' | sort | tail -2; ls $W/out/agg | sed 's/.*_//' | sort | tail -2
echo "== url hosts in code"; grep -ho 'https\?://[a-zA-Z0-9./_-]*' $W/code/*.py | sort -u
echo "== forbidden kw in code"; grep -n -E 'subprocess|os\.system|fapi|api\.binance|kaggle|git |103\.157|nohup' $W/code/*.py | head
echo "== brief contains prereg-only tokens?"; grep -c -E '10 ?094|Holm|1e-6|200 ch' $W/BRIEF_EM0.md; grep -c -E '10094|Holm|1e-6|200 chan' $W/CHOICES_EM0.md
