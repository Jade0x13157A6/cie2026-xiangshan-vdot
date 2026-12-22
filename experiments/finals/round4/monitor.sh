#!/bin/bash
set -eu
date
python3 -B -c "from round4.runner import health;print(health())"
ps -C emu -o pid,stat,time,etime,pcpu || true
for d in round4/logs/*.*; do
 [[ -f $d/exec && ! -f $d/status ]] || continue
 echo "${d##*/} $(tail -1 "$d/worker.log"|cut -c1-160)"
 for a in "$d"/*/pid "$d"/steps*/*/pid;do
   [[ -f $a && ! -f ${a%/*}/exit ]] || continue
   tail -1 "${a%/*}/run"|cut -c1-110
   echo
   if [[ -f ${a%/*}/packets.tsv ]];then tail -2 "${a%/*}/packets.tsv"|head -1;fi
 done
done
