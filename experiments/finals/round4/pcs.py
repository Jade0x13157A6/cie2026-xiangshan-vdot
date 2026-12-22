"""Re-use the R3 flash entry and unmodified AM image. Capture the precise dynamic PC sequence."""
from pathlib import Path
import sys
src=Path('round3/replay.py').read_text()
src=src[:src.index('start=None')]+'''
seq=[]
for i in range(600000):
    pc=state[82]
    seq.append(pc)
    if pc==end and seq.count(end)==2:break
    step(1)
else:raise RuntimeError('missing end')
a=seq.index(begin)
assert seq.count(begin)==2
Path(sys.argv[2]).write_text(''.join(f'{pc:x}\\n' for pc in seq[a:]))
'''
exec(src)
