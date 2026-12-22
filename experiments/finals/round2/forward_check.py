from forward import source
from pathlib import Path
import tempfile,sys,subprocess
d=Path(tempfile.mkdtemp(prefix='r2fair.',dir=Path('../../..').resolve()))
print(d,flush=True)
(d/'path').write_text(str(d))
for variant in ('dense','mixed'):
    src,ref=source(variant,2,False)
    (d/(variant+'.c')).write_text(src)
    (d/(variant+'-greedy-opt.bin')).write_bytes(ref)
    subprocess.run([sys.executable,'-B','nemu.py',str(d/'path'),variant],check=True)
