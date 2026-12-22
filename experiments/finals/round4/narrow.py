"""One RNE division per element. Convert to INT16 directly, then pack the low bytes."""
from ops import *
import maxima
def block(width):
    # 64 consecutive floats, either 4 independent divisions of 16 or 2 of 32.
    s=['mv t0,%[x]',f'vsetvli t1,zero,e32,m{width},ta,ma']
    regs=range(8,24,width)
    for j in regs:s += [f'vle32.v v{j},(t0)',f'addi t0,t0,{16*width}']
    for j in regs:s += [f'vfdiv.vf v{j},v{j},%[s]']
    s+=['vsetvli t1,zero,e16,m4,ta,ma','vfncvt.x.f.w v0,v8','vfncvt.x.f.w v4,v16','vsetvli t1,zero,e8,m4,ta,ma','vnsrl.wx v24,v0,zero','vse8.v v24,(%[out])']
    return '\n'.join('  "'+op+'\\n"' for op in s)
def kernel(width):
    return '''static __attribute__((noinline)) float narrow'''+str(width)+'''(const float *x,int8_t *out,int k,int kp,float mx){
 float s=mx/127.0f;if(s<1e-12f)s=1e-12f;
 int j=0;
 for(;j+64<=k;j+=64){
  asm volatile(
'''+block(width)+'''
   : : [x]"r"(x+j),[s]"f"(s),[out]"r"(out+j):"t0","t1","memory");
 }
 while(j<k){
  unsigned long vl;
  asm volatile("vsetvli %[vl],%[n],e32,m4,ta,ma\\n"
               "vle32.v v8,(%[x])\\n"
               "vfdiv.vf v8,v8,%[s]\\n"
               "vsetvli zero,%[vl],e16,m2,ta,ma\\n"
               "vfncvt.x.f.w v16,v8\\n"
               "vsetvli zero,%[vl],e8,m1,ta,ma\\n"
               "vnsrl.wx v20,v16,zero\\n"
               "vse8.v v20,(%[out])\\n"
       :[vl]"=&r"(vl):[n]"r"((unsigned long)(k-j)),[x]"r"(x+j),[s]"f"(s),[out]"r"(out+j):"memory");
  j+=(int)vl;
 }
 for(;j<kp;j++)out[j]=0;
 return s;
}
'''
if __name__=='__main__':
    data=struct.unpack('<708f',(Path(Path('round4/logs/samples.log').read_text().splitlines()[0])/'sample').read_bytes())
    print(preamble())
    s=maxima.split_quant((host()/'0.c').read_text())
    print(s[s.index('static __attribute__((noinline)) float scale_bytes'):s.index('static __attribute__((noinline)) float quant_rvv')])
    print(kernel(4),kernel(8))
    print(arr('raw',data[:64]),arr('act',data[536:]))
    print(r'''
static float (*const kernels[])(const float*,int8_t*,int,int,float)={scale_bytes,narrow4,narrow8};
static int8_t a[192],b[192];
static float edge[192];
static volatile uint64_t stats[18][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 asm volatile("csrwi frm,0":::"memory");
 for(int z=0;z<6;z++){
   int k=z==0?64:z==1?172:z==2?63:z==3?65:z==4?129:191;
   int kp=(k+15)&~15;
   for(int i=0;i<k;i++)edge[i]=z==2?0.f:z==3?1e-20f:(i==0?-127.f:(float)(i%127)-63.5f);
   float *x=z==0?raw:z==1?act:edge;
   float mx=0.f;
   for(int i=0;i<k;i++){float y=x[i]<0.f?-x[i]:x[i];if(y>mx)mx=y;}
   float g=scale_bytes(x,a,k,kp,mx);
   for(int i=0;i<9;i++){
     int m=(i+i/3)%3;
     uint64_t u=retired(),c=cycles();
     float v=kernels[m](x,b,k,kp,mx);
     uint64_t d=cycles(),t=retired();
     if(z<2){stats[z*9+i][0]=d-c;stats[z*9+i][1]=t-u;}
     if(v!=g)return 1;
     for(int j=0;j<kp;j++)if(a[j]!=b[j])return 2;
   }
 }
 for(int z=0;z<2;z++)for(int i=0;i<9;i++)
    printf("%d %d %lu %lu\n",z,(i+i/3)%3,stats[z*9+i][0],stats[z*9+i][1]);
 return 0;
}''')
