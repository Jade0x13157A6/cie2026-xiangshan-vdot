"""Generate one scalar greedy trace including all Q/ctx/K/V vectors and the real dimensions."""
from pathlib import Path
import tempfile,hashlib,subprocess as sp,sys,struct
sys.path.insert(0,'round2')
from inputs import host
d=Path(tempfile.mkdtemp(dir=Path('../../..').resolve(),prefix='r4oracle.'))
print(d,flush=True)
src=(host()/'0.c').read_text()
src=src.replace('static void forward(', 'static FILE *record;\nstatic void forward(')
src=src.replace('   mv(pout,m+3,ctx,mode);','''   if(!mode){
     fwrite(q,4,64,record);fwrite(ctx,4,64,record);
     fwrite(keys[l][pos],4,32,record);fwrite(vals[l][pos],4,32,record);
   }
   mv(pout,m+3,ctx,mode);''')
src=src.replace(' enable();',' record=fopen("kv","wb");enable();')
(d/'oracle.c').write_text(src)
cmd=['gcc','-O2','-DORIGINAL','-DHOST_TEST','-ffp-contract=off','-fno-fast-math','oracle.c','-lm','-o','oracle']
print(*cmd)
sp.run(cmd,cwd=d,check=True)
z=sp.check_output(['./oracle'],cwd=d)
assert len(z)==128*2048 and z==(host()/'0-greedy-orig.bin').read_bytes()==(host()/'0-greedy-opt.bin').read_bytes()
(d/'logits').write_bytes(z)
assert (d/'kv').stat().st_size==128*5*192*4
tok=[max(range(512),key=v.__getitem__) for v in struct.iter_unpack('<512f',z)]
(d/'tokens').write_text(' '.join(map(str,tok))+'\n')
print(tok[:16])
for f in ('oracle.c','kv','logits','tokens'):print(f,hashlib.sha256((d/f).read_bytes()).hexdigest())
print('PASS 128 greedy positions')
