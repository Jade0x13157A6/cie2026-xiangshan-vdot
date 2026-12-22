"""Recompute context fractions and pairwise local encoding intersections."""
import csv,re
from pathlib import Path
src=Path('../../../xs-env/XiangShan/rocket-chip/src/main/scala/rocket/Instructions.scala')
patterns=re.findall(r'^\s*def\s+(\w+)\s*=\s*BitPat\("b([01?]{32})"\)',src.read_text(),re.M)
custom=[(n,b) for n,b in patterns if n.startswith('VDOT')]
assert len(custom)==4
print('32-bit patterns:',len(patterns))
for name,p in custom:
    clashes=[n for n,b in patterns if n!=name and all(x==y or '?' in (x,y) for x,y in zip(p,b))]
    print(name,p,clashes)
    assert not clashes
rows=list(csv.DictReader(open('../../results/stage4/stories260k-context-512/positions.csv')))
assert [int(r['pos']) for r in rows]==list(range(148))
for a,b in [(0,16),(16,64),(64,128),(128,148)]:
    c,g=[sum(int(r[key]) for r in rows[a:b]) for key in ['cycles','gemv']]
    print(a,b-1,c,g,c/(b-a),g/(b-a),100*g/c)
