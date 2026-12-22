#!/bin/bash
set -euo pipefail
export PYTHONDONTWRITEBYTECODE=1
for probe in trap regs issue;do
 python3 round3/nemu.py round3/check.py "$probe"
done
for name in old sw rv16 p16 g16 u16 pack16 pipe16 g8;do
 python3 round3/nemu.py round3/fair.py "$name" 2
done
