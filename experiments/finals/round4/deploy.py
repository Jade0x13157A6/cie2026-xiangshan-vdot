"""Public optimizations shared by every layout. Choose short crossover from short.py."""
from whole import modes,layout,K
import whole,narrow,re,sys
from pathlib import Path
def make(mode,steps,options,check=False):
    flags=options.split(',')
    base=','.join(f for f in flags if f not in ('identity','n4','n8') and not f.startswith('heads'))
    s=whole.make(mode,steps,base,check)
    for f in flags:
        if f=='identity':
            for t,v in [('c',1.),('s',0.)]:
                a=s.split('static const float rope_'+t+'[2048]')[1].split('={')[1].split(',')[:4]
                assert [float.fromhex(x.strip()[:-1]) for x in a]==[v]*4
            orig='rope(q,64,pos);rope(k,32,pos);'
            assert s.count(orig)==1
            s=s.replace(orig,'if(pos){'+orig+'}')
        if f in ('n4','n8'):
            width=int(f[1:])
            a=s.index('static __attribute__((noinline)) float scale_bytes(')
            b=s.index('static __attribute__((noinline)) float quant_rvv(',a)
            s=s[:a]+narrow.kernel(width).replace('float narrow'+str(width)+'(','float scale_bytes(')+s[b:]
        if f.startswith('heads'):
            threshold=int(f[5:])
            assert 2<=threshold<=8
            s=s.replace('static void forward(',Path('round4/across.h').read_text()+'\nstatic void forward(')
            assert s.count('   if(pos>0){')==1
            s=s.replace('   if(pos>0){',f'   if(pos>0 && pos<{threshold})across(l,q,ctx,pos+1);\n   else if(pos>0){{')
    return s
if __name__=='__main__':print(make(sys.argv[1],int(sys.argv[2]),sys.argv[3],'kv' in sys.argv[4:]))
