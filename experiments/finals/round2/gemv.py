"""Ablate full matrix GEMV. All shapes use the captured activation and a single int32 oracle."""
from pathlib import Path
from inputs import host,run as archive
import sys,struct
# Recorded execution order Q, K, V, O, W1, W3, W2, classifier.
shapes=[(64,64),(32,64),(32,64),(64,64),(176,64),(176,64),(64,176),(512,64)]
def kernel(name,b,kind):
    rv=kind.startswith('rv')
    unroll=4 if kind=='rv4' else 2 if kind in ('u2','pipe') else 1
    load=kind in ('pre','u2','batch','pair','pipe')
    ops=['mv t0,%[a]','mv t1,%[w]','mv t2,%[d]','mv t3,%[n]']
    if rv:
        ops+=[f'vsetivli zero,{b},e32,m{b//4},ta,ma','vmv.v.i v8,0',f'vsetivli zero,{b},e16,m{b//8},ta,ma']
    else:
        ops+=['vsetivli zero,1,e32,m1,ta,ma']+[f'vmv.v.i v{i},0' for i in range(8,8+b)]+['vsetivli zero,8,e8,m1,ta,ma']
    ops+=['1:']
    for turn in range(unroll):
        if rv:
            ops+=[f'lb t4,{turn}(t0)','vle8.v v4,(t1)','vsext.vf2 v6,v4','vwmacc.vx v8,t4,v6',f'addi t1,t1,{b}']
            continue
        a=turn+1
        ops+=[f'vle8.v v{a},(t0)','addi t0,t0,8']
        for idx in range(0,b,8):
            dot=[]
            for j in range(min(b,8)):
                w=24+j if load else 4
                if kind=='pair' and j%2:
                    ops+=[f'vslidedown.vi v{w},v{w-1},8']
                else:
                    ops+=[f'vl1re8.v v{w},(t1)' if kind=='pair' else f'vle8.v v{w},(t1)','addi t1,t1,16' if kind=='pair' else 'addi t1,t1,8']
                dot.append(f'.word {0xca000057|(a<<15)|(w<<20)|((8+idx+j)<<7):#x}')
                if not load or kind=='pipe' and len(dot)>3:ops.append(dot.pop(0))
            ops+=dot
    if rv:ops+=[f'addi t0,t0,{unroll}']
    ops+=[f'addi t3,t3,-{unroll}','bnez t3,1b']
    if rv:
        ops+=[f'vsetivli zero,{b},e32,m{b//4},ta,ma','vse32.v v8,(t2)']
    elif kind=='batch':
        ops+=['vsetivli zero,4,e32,m1,tu,ma']
        for i in range(8,8+b,4):
            ops+=[f'vslideup.vi v{i},v{i+1},1',f'vslideup.vi v{i+2},v{i+3},1',f'vslideup.vi v{i},v{i+2},2',f'vse32.v v{i},(t2)','addi t2,t2,16']
    else:
        ops+=['vsetivli zero,1,e32,m1,ta,ma']
        for i in range(8,8+b):ops+=[f'vse32.v v{i},(t2)','addi t2,t2,4']
    return 'static __attribute__((noinline)) void '+name+'''(const int8_t *a,const uint8_t *w,int32_t *d,int n){
 asm volatile(
'''+''.join(' "'+op+'\\n"\n' for op in ops)+''' : : [a]"r"(a),[w]"r"(w),[d]"r"(d),[n]"r"(n) : "t0","t1","t2","t3","t4","memory");
}
'''
def arr(name,typ,z):
    return 'static const '+typ+' '+name+'[] __attribute__((aligned(32)))={'+','.join(map(str,z))+'};'
def pack(w,r,k,b,rv):
    raw=bytearray(r*k)
    for i in range(r):
        for j in range(k):
            ix=i//b*b*k+(j*b+i%b if rv else j//8*8*b+i%b*8+j%8)
            raw[ix]=w[i//8*8*k+j//8*64+i%8*8+j%8]
    return raw
def gen(index,modes,repeat):
    z=(archive('trace')/'vectors').read_bytes()
    off=sum(k+2*r*k+4*r for r,k in shapes[:index])
    r,k=shapes[index]
    qa=struct.unpack_from(f'{k}b',z,off)
    off+=k
    w=z[off:off+k*r]
    assert pack(w,r,k,8,True)==z[off+k*r:off+2*k*r]
    ref=struct.unpack_from(f'<{r}i',z,off+2*r*k)
    src=Path('../../software/final/apps/vdot-stories260k-ffn/main.c').read_text()
    print(src[:src.index('static __attribute__((noinline)) void rvvdot')])
    print(arr('qa','int8_t',qa),arr('ref','int32_t',ref))
    print(f'#define R {r}\n#define K {k}\n#define M {len(modes)}\n#define T {repeat}')
    init=[]
    layouts={}
    for m in modes:
        kind,b=m.split('_')
        b=int(b)
        assert b in (4,8,16) and r%b==0 and kind in ('dot','rv','rv4','base','pre','batch','u2','pipe','pair')
        rv=kind.startswith('rv')
        if kind=='dot':
            assert b==8
            print(src[src.index('static __attribute__((noinline)) void rvvdot'):src.index('static __attribute__((noinline)) void rvvout')].replace('rvvdot','dot_8'))
        else:print(kernel(m,b,kind))
        if (b,rv) not in layouts:
            sym='w'+str(len(layouts))
            layouts[b,rv]=sym
            print(arr(sym,'uint8_t',pack(w,r,k,b,rv)))
        init.append('{'+f'{m},{layouts[b,rv]},{b},{k if rv else k//8}'+'}')
    print('static struct entry{void (*fn)(const int8_t*,const uint8_t*,int32_t*,int);const uint8_t *w;int b,n;} list[M]={'+','.join(init)+'};')
    print(r'''
static int32_t y[R] __attribute__((aligned(32)));
static unsigned long c[M][T];
int main(void){
 enable();
 for(int t=0;t<T;t++)for(int l=0;l<M;l++){
   int m=(l+t*3)%M;
   const struct entry e=list[m];
   for(int j=0;j<R;j++)y[j]=123456789;
   unsigned long start=cycles();
   for(int j=0;j<R;j+=e.b)e.fn(qa,e.w+j*K,y+j,e.n);
   c[m][t]=cycles()-start;
   for(int j=0;j<R;j++)if(y[j]!=ref[j]){printf("FAIL %d %d\n",m,j);return 1;}
 }
 for(int m=0;m<M;m++){
    printf("%d",m);
    for(int t=0;t<T;t++)printf(" %lu",c[m][t]);
    printf("\n");
 }
 return 0;
}''')
if __name__=='__main__':gen(int(sys.argv[1]),sys.argv[3:],int(sys.argv[2]))
