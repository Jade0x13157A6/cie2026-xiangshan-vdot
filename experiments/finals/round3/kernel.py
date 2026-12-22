"""Generate VLEN=128 GEMV kernels. Payload per weight register is a pair of rows."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'round2'))
import gemv
variants={'rv16':(16,'rv4'),'old':(8,'base'),'sw':(8,'pair'),'p4':(4,'one'),'p8':(8,'one'),'p16':(16,'one'),'g8':(8,'group'),'g16':(16,'group'),'u16':(16,'unroll'),'pack16':(16,'pack'),'pipe16':(16,'pipe')}
def program(name):
    b,kind=variants[name]
    if name in ('rv16','old','sw'):return gemv.kernel(name,b,kind)
    ops=['mv t0,%[a]','mv t1,%[w]','mv t2,%[d]','mv t3,%[n]','vsetivli zero,8,e8,m1,ta,ma']
    np=b//2
    ops += [f'vmv.v.i v{8+j},0' for j in range(np)]+['1:']
    unroll=2 if kind in ('unroll','pipe') else 1
    for t in range(unroll):
        a=1+t
        w=16+8*t
        ops += [f'vle8.v v{a},(t0)','addi t0,t0,8']
        if kind!='one':
            ops += [f'vl{np}re8.v v{w},(t1)',f'addi t1,t1,{np*16}']
        else:
            for j in range(np):ops += [f'vl1re8.v v{w+j},(t1)','addi t1,t1,16']
        if kind=='pipe' and t==0:continue
        for z in ([0,1] if kind=='pipe' else [t]):
            for j in range(np):
                word=0xce000057|((z+1)<<15)|((16+8*z+j)<<20)|((8+j)<<7)
                ops+=[f'.word {word:#010x}']
    ops += [f'addi t3,t3,-{unroll}','bnez t3,1b']
    if kind=='pack':
        ops+=['vsetivli zero,4,e32,m1,tu,ma']
        for j in range(8,8+np,2):ops+=[f'vslideup.vi v{j},v{j+1},2']
        for j in range(8,8+np,2):ops+=[f'vse32.v v{j},(t2)','addi t2,t2,16']
    else:
        ops+=['vsetivli zero,2,e32,m1,ta,ma']
        for j in range(8,8+np):ops+=[f'vse32.v v{j},(t2)','addi t2,t2,8']
    return 'static __attribute__((noinline,noclone)) void '+name+'''(const int8_t *a,const uint8_t *w,int32_t *d,int n){
 asm volatile(
'''+''.join(' "'+op+'\\n"\n' for op in ops)+''' : : [a]"r"(a),[w]"r"(w),[d]"r"(d),[n]"r"(n) : "t0","t1","t2","t3","memory");
}
'''
def matrix(idx):
    import struct
    z=(gemv.archive('trace')/'vectors').read_bytes()
    off=sum(k+2*r*k+4*r for r,k in gemv.shapes[:idx])
    r,k=gemv.shapes[idx]
    qa=struct.unpack_from(f'{k}b',z,off)
    off+=k
    w=z[off:off+k*r]
    ref=struct.unpack_from(f'<{r}i',z,off+2*r*k)
    return r,k,qa,w,ref
def generate(idx,names):
    r,k,qa,w,ref=matrix(idx)
    f=Path('../../software/final/apps/vdot-stories260k-ffn/main.c').read_text()
    print(f[:f.index('static __attribute__((noinline)) void rvvdot')])
    print(gemv.arr('input','int8_t',qa),gemv.arr('gold','int32_t',ref))
    layouts=set()
    entries=[]
    for name in names:
        b,kind=variants[name]
        rv=name=='rv16'
        tag='w'+str(b)+('t' if rv else '')
        if tag not in layouts:print(gemv.arr(tag,'uint8_t',gemv.pack(w,r,k,b,rv)))
        layouts.add(tag)
        print(program(name))
        entries.append('{'+f'{name},{tag},{b},{k if rv else k//8}'+'}')
    print(f'#define R {r}\n#define K {k}\n#define M {len(names)}')
    print('static const struct entry{void (*fn)(const int8_t*,const uint8_t*,int32_t*,int); const uint8_t *w;int b,n;} list[M]={'+','.join(entries)+'};')
    print(r'''
static int32_t y[R] __attribute__((aligned(32)));
static volatile uint64_t stats[M][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 for(int i=0;i<M;i++){
   const struct entry e=list[i];
   for(int j=0;j<R;j++)y[j]=123456789;
   uint64_t a=retired(),c=cycles();
   for(int j=0;j<R;j+=e.b)e.fn(input,e.w+j*K,y+j,e.n);
   stats[i][0]=cycles()-c;stats[i][1]=retired()-a;
   for(int j=0;j<R;j++)if(y[j]!=gold[j]){printf("FAIL %d %d\n",i,j);return 1;}
 }
 for(int i=0;i<M;i++)printf("%d %lu %lu\n",i,stats[i][0],stats[i][1]);
 return 0;
}''')
if __name__=='__main__':generate(int(sys.argv[1]),sys.argv[2:] or list(variants))
