from pathlib import Path
import tempfile,hashlib,subprocess as sp,sys
sys.path.insert(0,'round2')
from inputs import host
d=Path(tempfile.mkdtemp(dir=Path('../../..').resolve(),prefix='r4op.'))
print(d,flush=True)
s=(host()/'0.c').read_text()
s=s.replace('static void forward(','''static FILE *record;
static void capture(int yes,const float *p,int n){if(yes)fwrite(p,4,n,record);}
static void forward(''')
s=s.replace('   rope(q,64,pos);rope(k,32,pos);','''   int want=!mode&&!l&&pos==1;
   capture(want,q,64);capture(want,k,32);
   rope(q,64,pos);rope(k,32,pos);
   capture(want,q,64);capture(want,k,32);''')
s=s.replace('   for(int j=0;j<172;++j)h[j]=','''   capture(want,h,172);capture(want,g,172);
   for(int j=0;j<172;++j)h[j]=''').replace('   mv(pout,m+5,h,mode);','   capture(want,h,172);mv(pout,m+5,h,mode);')
s=s.replace(' enable();',' record=fopen("sample","wb");enable();')
(d/'main.c').write_text(s)
cmd=['gcc','-O2','-DORIGINAL','-DHOST_TEST','-ffp-contract=off','-fno-fast-math','main.c','-lm','-o','samples']
print(*cmd)
sp.run(cmd,cwd=d,check=True)
z=sp.check_output(['./samples'],cwd=d)
assert len(z)==128*2048 and z==(host()/'0-greedy-orig.bin').read_bytes()
assert (d/'sample').stat().st_size==708*4
print('PASS',hashlib.sha256((d/'sample').read_bytes()).hexdigest())
