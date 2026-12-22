"""Generate block GEMV and ordered dequantization in the vector register file."""
import sys,struct,re
from pathlib import Path
import ops
sys.path.insert(0,'round3')
import kernel as K
def q(s):return ''.join(' "'+op+'\\n"\n' for op in s)
def fused(name):
    rv=name=='rvf'
    b=8 if name=='fu8' else 16
    p=b//2
    acc=[8+j//2+j%2*(p//2) for j in range(p)]
    ins=['mv t0,%[a]','mv t1,%[w]']
    if rv:
        # Match the archived strong K4-unrolled RVV output kernel.
        x=K.program('rv16').split('asm volatile(\n')[1].split(' : :')[0]
        body=[a.split('"')[1][:-2] for a in x.splitlines() if '"' in a]
        ins=[i for i in body if i not in ('mv t2,%[d]','vse32.v v8,(t2)')][:-1]
        assert ins[-1]=='bnez t3,1b'
    else:
        ins+=['mv t3,%[n]','vsetivli zero,8,e8,m1,ta,ma']
        ins+=[f'vmv.v.i v{i},0' for i in sorted(acc)]
        unroll=8 if name=='fu64' else 2
        ins+=['1:']
        for t in range(unroll):
            z=t%2
            w=16+8*z
            ins+=[f'vle8.v v{1+z},(t0)','addi t0,t0,8']
            group=4 if name=='fu4' else p
            for j in range(0,p,group):ins+=[f'vl{group}re8.v v{w+j},(t1)',f'addi t1,t1,{group*16}']
            for j,r in enumerate(acc):
                ins+=[f'.word {0xce000057|((z+1)<<15)|((w+j)<<20)|(r<<7):#x}']
        if unroll!=8:ins+=['addi t3,t3,-2','bnez t3,1b']
        ins+=['vsetivli zero,4,e32,m1,tu,ma']
        for j in range(0,p,2):ins+=[f'vslideup.vi v{acc[j]},v{acc[j+1]},2']
    # Preserve the non-FMA FP32 order and mask partial rows by vl.
    ins+=[f'vsetvli zero,%[r],e32,m{b//4},ta,ma','vle32.v v16,(%[s])',
          'vfcvt.f.x.v v8,v8','vfmul.vv v8,v8,v16','vfmul.vf v8,v8,%[scale]','vse32.v v8,(%[d])']
    return ('static __attribute__((noinline,noclone)) void '+name+'''(const int8_t *a,const uint8_t *w,float *out,int n,const float *s,float scale,int rows){
 asm volatile(
'''+q(ins)+''' : : [a]"r"(a), [w]"r"(w), [n]"r"(n), [d]"r"(out), [s]"r"(s), [scale]"f"(scale), [r]"r"((long)(rows<16?rows:16)) : "t0","t1","t3","t4","memory");
}
''').replace('rows<16?rows:16',f'rows<{b}?rows:{b}')
def generate(idx):
    r,k,x,w,gold=K.matrix(idx)
    m=[0,1,2,3,4,6,5,35][idx]
    rows=172 if idx in [4,5] else r
    scale=re.search(r'static const float s'+str(m)+r'\[\].*?=\{([^}]+)',(ops.host()/'0.c').read_text())[1]
    modes=['u16','fu8','fu16','fu4']+(['fu64'] if k==64 else [])+['rvf','rv16']
    print(ops.preamble(), '#include <riscv_vector.h>',Path('round2/dequant.h').read_text(),sep='\n')
    print(K.gemv.arr('input','int8_t',x),K.gemv.arr('gold','int32_t',gold))
    print('static const float scales[]={'+scale+'};')
    for b,rv in [(8,False),(16,False),(16,True)]:
        print(K.gemv.arr('w'+('t' if rv else str(b)),'uint8_t',K.gemv.pack(w,r,k,b,rv)).replace('aligned(32)','aligned(128)'))
    entries=[]
    for name in modes:
        f=name not in ('u16','rv16')
        print(fused(name) if f else K.program(name))
        rv=name.startswith('rv')
        tag='wt' if rv else 'w8' if name=='fu8' else 'w16'
        entries.append('{'+f'{0 if f else name},{name if f else 0},{tag},{8 if name=="fu8" else 16},{k if rv else k//8}'+'}')
    print(f'#define R {r}\n#define ROWS {rows}\n#define K {k}\n#define M {len(modes)}')
    print('static const struct entry{void (*fn)(const int8_t*,const uint8_t*,int32_t*,int);void (*ff)(const int8_t*,const uint8_t*,float*,int,const float*,float,int);const uint8_t *w;int b,n;} list[M]={'+','.join(entries)+'};')
    print(r'''
static int32_t z[R] __attribute__((aligned(128)));
static float y[R+1] __attribute__((aligned(128)));
static volatile float factor=0x1.87b3dep-7f;
static volatile uint64_t stats[2*M][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 float a=factor;
 for(int i=0;i<2*M;i++){
    const struct entry e=list[i<M?i:2*M-i-1];
    for(int j=0;j<=R;j++)y[j]=-100000.f;
    uint64_t u=retired(),c=cycles();
    if(e.ff){
      for(int j=0;j<ROWS;j+=e.b)e.ff(input,e.w+j*K,y+j,e.n,scales+j,a,ROWS-j);
    }else{
      for(int j=0;j<R;j+=e.b)e.fn(input,e.w+j*K,z+j,e.n);
      dequant(y,z,scales,a,ROWS);
    }
    stats[i][0]=cycles()-c;stats[i][1]=retired()-u;
    for(int j=0;j<ROWS;j++)if(y[j]!=((float)gold[j]*scales[j])*a)return 1;
    for(int j=ROWS;j<=R;j++)if(y[j]!=-100000.f)return 2;
 }
 for(int i=0;i<2*M;i++)printf("%d %lu %lu\n",i,stats[i][0],stats[i][1]);
 return 0;
}''')
if __name__=='__main__':generate(int(sys.argv[1]))
