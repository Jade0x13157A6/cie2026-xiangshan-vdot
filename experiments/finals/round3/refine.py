"""Require a consistent improvement across K64 and K176 before another full trial."""
from writeback import modes
from pathlib import Path
import sys,re
rows=[]
for i in [4,6]:
    text=(Path(sys.argv[1])/f'mat{i}.log').read_text()
    raw=(Path(text.splitlines()[0])/'run').read_text()
    assert 'HIT GOOD TRAP' in raw and 'Difftest enabled' in raw
    c=[int(n) for n in re.findall(r'^\d+ (\d+) \d+$',raw,re.M)]
    assert len(c)==2*len(modes)
    rows.append([(c[j]+c[-j-1])/2 for j in range(len(modes))])
scores=[]
for j,m in enumerate(modes):
    a,b=[r[j] for r in rows]
    print(m,a,b,2*a+b)
    if a<=rows[0][0] and b<=rows[1][0]:scores.append((2*a+b,m))
s,m=min(scores)
print(m if s<0.99*(2*rows[0][0]+rows[1][0]) else 'pipe16')
