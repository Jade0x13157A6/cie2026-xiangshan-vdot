"""Measure full matrices with reversible traversal, including dense via two legal S24ACC ops."""
import kernel as K
import sys,struct
from pathlib import Path
G=K.gemv

def two4(data):
    # For 16 rows, each K8 tile has 8 row pairs. First half covers columns 0,1,4,5.
    packed=bytearray()
    for i in range(0,len(data),128):
        for half in (0,2):
            for j in range(i,i+128,16):
                for row in (0,8):
                    for grp in (0,4):
                        s=j+row+grp+half
                        packed+=data[s:s+2]
                packed+=bytes([0x33 if half==0 else 0xcc])*2+bytes(6)
    return packed

def extra(name):
    pair4=name=='s24x2'
    ops=['mv t0,%[a]','mv t1,%[w]','mv t2,%[d]','mv t3,%[n]','vsetivli zero,8,e8,m1,ta,ma']
    rows=16 if pair4 else 8
    ops += [f'vmv.v.i v{8+j},0' for j in range(8)]+['1:','vle8.v v1,(t0)','addi t0,t0,8']
    if pair4:
        ops+=['vl8re8.v v16,(t1)','addi t1,t1,128','vl8re8.v v24,(t1)','addi t1,t1,128']
        for j in range(16):ops += [f'.word {0xee008057|((16+j)<<20)|((8+j%8)<<7):#x}']
    else:
        ops+=['vl4re8.v v16,(t1)','addi t1,t1,64']
        ops+=[f'vslidedown.vi v{20+j},v{16+j},8' for j in range(4)]
        for j in range(8):
            w=16+j//2+4*(j%2)
            ops += [f'.word {0xca008057|(w<<20)|((8+j)<<7):#x}']
    ops+=['addi t3,t3,-1','bnez t3,1b']
    if not pair4:ops+=['vsetivli zero,1,e32,m1,ta,ma']
    for j in range(8):ops+=[f'vse{8 if pair4 else 32}.v v{8+j},(t2)',f'addi t2,t2,{rows//2}']
    return 'static __attribute__((noinline,noclone)) void '+name+'''(const int8_t *a,const uint8_t *w,int32_t *d,int n){
 asm volatile(
'''+''.join(' "'+op+'\\n"\n' for op in ops)+''' : : [a]"r"(a),[w]"r"(w),[d]"r"(d),[n]"r"(n) : "t0","t1","t2","t3","memory");
}
'''

def generate(i,names):
    r,k,qa,w,ref=K.matrix(i)
    f=Path('../../software/final/apps/vdot-stories260k-ffn/main.c').read_text()
    print(f[:f.index('static __attribute__((noinline)) void rvvdot')])
    print(G.arr('input','int8_t',qa),G.arr('gold','int32_t',ref))
    seen=set()
    entries=[]
    for name in names:
        b=16 if name=='s24x2' else 8 if name=='swg' else K.variants[name][0]
        rv=name=='rv16'
        tag='w'+str(b)+('t' if rv else 's' if name=='s24x2' else '')
        if tag not in seen:
            z=G.pack(w,r,k,b,rv)
            if name=='s24x2':z=two4(z)
            print(G.arr(tag,'uint8_t',z).replace('aligned(32)','aligned(128)'))
            seen.add(tag)
        print(extra(name) if name in ('s24x2','swg') else K.program(name))
        entries.append('{'+f'{name},{tag},{b},{k if rv else k//8},{k*2 if name=="s24x2" else k}'+'}')
    print(f'#define R {r}\n#define M {len(entries)}')
    print('static const struct entry{void (*fn)(const int8_t*,const uint8_t*,int32_t*,int); const uint8_t *w;int b,n,stride;} list[M]={'+','.join(entries)+'};')
    print(r'''
static int32_t y[R] __attribute__((aligned(128)));
static volatile uint64_t stats[2*M][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 for(int i=0;i<2*M;i++){
   const struct entry e=list[i<M?i:2*M-i-1];
   for(int j=0;j<R;j++)y[j]=123456789;
   uint64_t a=retired(),c=cycles();
   for(int j=0;j<R;j+=e.b)e.fn(input,e.w+j*e.stride,y+j,e.n);
   stats[i][0]=cycles()-c;stats[i][1]=retired()-a;
   for(int j=0;j<R;j++)if(y[j]!=gold[j]){printf("FAIL %d %d\n",i,j);return 1;}
 }
 for(int i=0;i<2*M;i++)printf("%d %lu %lu\n",i,stats[i][0],stats[i][1]);
 return 0;
}''')
if __name__=='__main__':generate(int(sys.argv[1]),sys.argv[2:] or ['rv16','old','sw','swg','s24x2','p16','g16','u16','pack16','pipe16'])
