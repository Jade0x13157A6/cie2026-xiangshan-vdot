"""One program. Only the selector and offline layout of d0..d35 may differ."""
from pathlib import Path
import kernel,sys,re,struct
from inputs import host
from forward import source
from gemv import pack
modes=('old','sw','rv16','p16','g16','u16','pack16','pipe16','g8')
def image(mode,steps):
    assert 1<=steps<=128
    src,ref=source('dense',steps,True)
    base=(host()/'0.c').read_text()
    legacy=base[base.index('static __attribute__((noinline)) void denseacc'):base.index('static __attribute__((noinline)) void sparse10')]
    legacy=legacy.replace('void denseacc','void old')
    code=legacy+''.join(kernel.program(m) for m in modes[1:])
    code+='''
typedef void (*fn_t)(const int8_t*,const uint8_t*,int32_t*,int);
typedef struct { fn_t fn; int rows,shift; } Op;
static const Op table[] __attribute__((aligned(64)))={'''+','.join('{%s,%d,%d}'%(m,kernel.variants[m][0],0 if m=='rv16' else 3) for m in modes)+'''};
static volatile unsigned selector=0x5ab20000u+'''+str(modes.index(mode))+'''u;
static Op selected;
'''
    src=src[:src.index('static __attribute__((noinline)) void rvvout')]+code+src[src.index('#endif\n#define STEPS'):]
    src=src.replace('static float qscale;', '#include <riscv_vector.h>\n'+Path('round2/dequant.h').read_text()+'\nstatic float qscale;')
    src=src[:src.index(' if(!mode){')]+'''
 const Op op=selected;
 for(int j=0;j<m->rp;j+=op.rows)op.fn(qa,m->d+j*m->kp,iz+j,m->kp>>op.shift);
 dequant(out,iz,m->s,s,m->rows);
'''+src[src.index('\n}',src.index(' for(int j=0;j<m->rows;')):]
    src=src.replace('static unsigned long c[2][COUNT],ins[2][COUNT];','static volatile uint64_t stats[COUNT][2];')
    src=src.replace(' for(int mode=0;mode<2;mode++){',' selected=table[selector-0x5ab20000u];\n { int mode=0;')
    src=src.replace('c[mode][pos]','stats[pos][0]').replace('ins[mode][pos]','stats[pos][1]')
    src=src.replace('for(int mode=0;mode<2;mode++)for(int pos','for(int pos').replace('",mode,pos,gold','",selector-0x5ab20000u,pos,gold')
    # Drop unused validation layout from flash. Keep the Mat descriptor ABI.
    src=re.sub(r'^static const uint8_t t\d+\[\].*\n','',src,flags=re.M)
    src=re.sub(r',t(\d+),s\1,',r',0,s\1,',src)
    dims=[64,64,64,64,64,176,64]*5+[64]
    def layout(m):
        k=dims[int(m[2])]
        data=bytes(map(int,m[3].split(',')))
        r=len(data)//k
        b=kernel.variants[mode][0]
        assert r%b==0 and k%16==0
        z=pack(data,r,k,b,mode=='rv16')
        if mode=='old':assert data==z
        return m[1]+','.join(map(str,z))
    src,n=re.subn(r'(static const uint8_t d(\d+)\[\] __attribute__\(\(aligned\(16\)\)\)=\{)([0-9,]+)',layout,src)
    assert n==36 and 'selected=table' in src
    return src
if __name__=='__main__':print(image(sys.argv[1],int(sys.argv[2])))
