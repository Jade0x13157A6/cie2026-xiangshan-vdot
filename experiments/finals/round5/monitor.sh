#!/bin/bash
set -eu
date -Is
RUN=. PYTHONPATH=round5 python3 -B -c "from guard import sample;print(sample())"
for d in round5/logs/*.*;do
 [[ -f $d/command && ! -f $d/status ]] || continue
 echo "${d##*/} $(tail -1 "$d/log"|cut -c1-105)"
 for f in "$d"/guard.jsonl "$d"/*/openroad.log; do if test -f "$f";then tail -1 "$f"|cut -c1-166;fi;done
done
