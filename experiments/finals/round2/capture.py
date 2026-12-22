"""Extract prefill snapshots and quantized inputs from the validated scalar forward."""
from pathlib import Path
from inputs import host,run as archive
import subprocess as sp,tempfile,hashlib,sys
out=Path(tempfile.mkdtemp(prefix='r2trace.',dir=Path('../../..').resolve()))
print(out,flush=True)
d=Path(sys.argv[1]) if len(sys.argv)>1 else host()
src=(d/'0.c').read_text()
src=src.replace('static void mv_core(', 'static FILE *vectors,*kv; static int step;\nstatic void mv_core(')
src=src.replace(' float s=qscale;', ''' if(!step && !mode && (m-mats<7 || m==mats+35)){
  fwrite(qa,1,m->kp,vectors);
  fwrite(m->d,1,m->kp*m->rp,vectors);
  fwrite(m->t,1,m->kp*m->rp,vectors);
 }
 float s=qscale;''')
src=src.replace(' for(int j=0;j<m->rows;++j)out',' if(!step && !mode && (m-mats<7 || m==mats+35))fwrite(iz,4,m->rp,vectors);\n for(int j=0;j<m->rows;++j)out')
src=src.replace('   mv(pout,m+3,ctx,mode);','''   if(!mode && !l && (pos==7 || pos==127)){
     fwrite(q,4,8,kv);fwrite(ctx,4,8,kv);
     fwrite(keys[l],128,pos+1,kv);fwrite(vals[l],128,pos+1,kv);
   }
   mv(pout,m+3,ctx,mode);''')
src=src.replace(' enable();',' vectors=fopen("vectors","wb");kv=fopen("kv","wb");enable();').replace('     forward(token','     step=pos;forward(token')
(out/'trace.c').write_text(src)
cmd=['gcc','-O2','-DORIGINAL','-DHOST_TEST','-ffp-contract=off','-fno-fast-math','trace.c','-lm','-o','trace']
print(*cmd)
sp.run(cmd,cwd=out,check=True)
z=sp.check_output(['./trace'],cwd=out)
assert z==(d/'0-greedy-orig.bin').read_bytes() and len(z)==128*2048
for fname in ['trace.c','kv','vectors']:
    a=(out/fname).read_bytes()
    print(fname,len(a),hashlib.sha256(a).hexdigest())
print('128 greedy scalar logits matched')
