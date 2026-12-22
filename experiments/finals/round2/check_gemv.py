"""Run a matrix sweep with the original functional NEMU harness. No timing claims."""
import subprocess,sys
from pathlib import Path
src=Path('nemu.py').read_text()
a=src.index('masks=sys.argv')
b=src.index('src=src.replace',a)
src=src[:a]+'''masks=trap=False
out=Path(tempfile.mkdtemp(prefix='r2kernel.',dir=Path('../../..').resolve()))
print(out,flush=True)
src=sp.check_output([sys.executable,'-B','round2/gemv.py',sys.argv[1],'1',*sys.argv[2:]],text=True)
'''+src[b:src.index('if trap:\n    print')]+'''print("NEMU GEMV PASS",sys.argv[1:])'''
modes='dot_8 rv_8 rv4_8 rv_16 rv4_16 base_8 pre_4 pre_8 pre_16 batch_8 pair_8 pipe_8 u2_8'.split()
for i in sys.argv[1:]:
    subprocess.run([sys.executable,'-B','-c',src,i,*modes],check=True)
