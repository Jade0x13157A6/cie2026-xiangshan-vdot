"""One real pair of heads at five context lengths, alternating order with equal append."""
from ops import *
def generate(lengths):
    root=Path(Path('round4/logs/oracle.log').read_text().splitlines()[0])
    z=(root/'kv').read_bytes()
    data=[struct.unpack_from('<192f',z,5*t*768) for t in range(128)]
    print(preamble())
    print('#define STEPS 128\n#define NL',len(lengths))
    print('static float keys[1][16][32][8],vals[1][128][32],scores[128],y[16];')
    print(arr('queries',[x for n in lengths for x in data[n-1][:16]]),arr('ref',[x for n in lengths for x in data[n-1][64:80]]))
    print(arr('inputs',[x for row in data for x in row[128:]]))
    print('static volatile int lengths[]={'+','.join(map(str,lengths))+'};')
    print(H[:H.index('static NI void swiglu')],part('static NI float qk8','static NI int argmax'))
    s=(host()/'0.c').read_text()
    print(s[s.index('static void value8'):s.index('#endif\nstatic void forward')])
    print(Path('round4/pair.h').read_text())
    print(r'''
static volatile uint64_t stats[4*NL][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
static NI void append(int t){
 for(int i=0;i<32;i++){
   keys[0][t/8][i][t%8]=inputs[64*t+i];
   vals[0][t][i]=inputs[64*t+32+i];
 }
}
int main(void){
 enable();
 for(int t=0;t<lengths[NL-1];t++)append(t);
 for(int j=0;j<NL;j++){
   int n=lengths[j];
   for(int pass=0;pass<4;pass++){
     int id=4*j+pass,m=pass==1||pass==2;
     float *q=queries+j*16;
     append(n-1);
     uint64_t u=retired(),a=cycles();
     if(m)pair_heads(0,0,q,y,n);
     else for(int i=0;i<2;i++){
       float mx=qk8(0,0,q+i*8,n);
       float s=soft(n,mx);
       value8(y+i*8,s,scores,&vals[0][0][0],n);
     }
     stats[id][0]=cycles()-a;stats[id][1]=retired()-u;
     for(int i=0;i<16;i++)if(y[i]!=ref[j*16+i])return 1;
   }
 }
 for(int j=0;j<NL;j++)for(int k=0;k<4;k++)
   printf("%d %d %lu %lu\n",lengths[j],k,stats[4*j+k][0],stats[4*j+k][1]);
 return 0;
}''')
if __name__=='__main__':generate([int(i) for i in sys.argv[1:]] or [2,8,16,32,64,128])
