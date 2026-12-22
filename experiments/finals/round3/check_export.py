"""Compile the portable header with the independent real-matrix correctness harness."""
import sys
from pathlib import Path
import kernel
header=Path('round3/shanhai_dot2acc16.h').read_text()
kernel.program=lambda name:header.replace('#pragma once','')+'\n#define u16 shanhai_dot2acc16\n'
kernel.generate(int(sys.argv[1]),['u16'])
