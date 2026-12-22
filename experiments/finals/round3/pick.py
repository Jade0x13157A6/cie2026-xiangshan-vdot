"""Preregistered selection from shape-weighted forward+reverse sweeps. No peak picking."""
from pathlib import Path
import sys,re
from traffic import names
root=Path(sys.argv[1])
scores=dict.fromkeys(names,0)
for label,multiplicity in [('K',10),('Q',10),('W1',10),('W2',5),('CLS',1)]:
    path=root/(label+'.log')
    lines=path.read_text().splitlines()
    assert any('HIT GOOD TRAP' in s for s in lines)
    run=(Path(lines[0])/'run').read_text()
    assert 'Difftest enabled' in run and 'HIT GOOD TRAP' in run
    rows=[tuple(map(int,m)) for m in re.findall(r'^(\d+) (\d+) (\d+)$',run,re.M)]
    assert len(rows)==2*len(names) and all(j==record[0] for j,record in enumerate(rows))
    for j,m in enumerate(names):
        a,b=rows[j],rows[-j-1]
        scores[m]+=multiplicity*(a[1]+b[1])/2
        print(label,m,*a[1:],*b[1:])
for m in names:print('weighted',m,scores[m])
winner=min(names[5:],key=scores.get)
print('pair',winner)
