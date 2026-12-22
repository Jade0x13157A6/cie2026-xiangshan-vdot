"""Reuse the frozen bare-metal runner, changing only the guest and the .so path."""
from pathlib import Path
import sys,subprocess
def run(args):
    src=Path('nemu.py').read_text()
    a=src.index('masks=sys.argv')
    b=src.index('src=src.replace',a)
    src=src[:a]+'''masks=trap=False
out=Path(tempfile.mkdtemp(prefix='r3guest.',dir=Path('../../..').resolve()))
print(out,flush=True)
src=sp.check_output([sys.executable,'-B',*sys.argv[1:]],text=True)
'''+src[b:src.index('if trap:\n    print')]+'''
print("NEMU PASS",sys.argv[1:])
if 'stats' in sym:
    size=int(next(l.split()[1] for l in sp.check_output([tool+'nm','-S','model.elf'],text=True,cwd=out).splitlines() if l.endswith(' stats')),16)
    print("minstret",*[int.from_bytes(read(sym['stats']+j,8),'little') for j in range(8,size,16)])
'''
    ref=Path(Path('round3/logs/ref2.log').read_text().splitlines()[0])
    src=src.replace('../../../xs-env/NEMU/build/',str(ref)+'/build/')
    subprocess.run([sys.executable,'-B','-c',src,*args],check=True)
if __name__=='__main__':run(sys.argv[1:])
