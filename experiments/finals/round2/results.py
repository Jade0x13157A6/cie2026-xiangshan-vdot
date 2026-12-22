"""Extract only complete Difftest runs, preserving both orders and original log paths."""
from pathlib import Path
import re,sys,csv,hashlib
logs=Path(__file__).parent/'logs'
def read(name):
    txt=(logs/(name+'.log')).read_text()
    raw=Path(txt.splitlines()[0])/'run'
    if not raw.is_file():raw=logs/(name+'.raw')
    s=raw.read_text()
    assert 'HIT GOOD TRAP' in s and 'Difftest enabled' in s
    assert not re.search('different at pc|HIT BAD TRAP|FAIL',s)
    print(name,raw,hashlib.sha256(raw.read_bytes()).hexdigest())
    return s
if 'matrices' in sys.argv:
    z=read('matrices')
    vals={(int(i),int(m)):(int(a),int(b)) for i,m,a,b in re.findall(r'(?m)^([0-7])([0-3]) (\d+) (\d+)$',z)}
    assert len(vals)==32
    print('matrix rv4_16 base_8 pre_8 pair_8 best_acc speedup_vs_rv4_16')
    for i,name in enumerate(('Q','K','V','O','W1','W3','W2','CLS')):
        pairs=[vals[i,m] for m in range(4)]
        med=[sum(x)/2 for x in pairs]
        best=min(range(1,4),key=med.__getitem__)
        print(name,*('/'.join(map(str,x)) for x in pairs),('','base_8','pre_8','pair_8')[best],round(med[0]/med[best],4))
if 'feedback' in sys.argv:
    for kind in sys.argv[sys.argv.index('feedback')+1:]:
        z=read('feedback-'+kind)
        vals={(int(m),int(i)):(int(t),int(c),int(ins)) for m,i,t,c,ins in re.findall(r'mode=(\d+) pos=(\d+) token=(\d+) cycles=(\d+) ins=(\d+)',z)}
        assert len(vals)==4 and all(vals[0,i][0]==vals[1,i][0] for i in range(2))
        sums=[sum(vals[m,i][1] for i in range(2)) for m in range(2)]
        print(kind,vals,sums,'speedup',sums[0]/sums[1])
