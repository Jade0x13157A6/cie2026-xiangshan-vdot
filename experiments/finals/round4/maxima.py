"""Fuse maxima into producer loops. Quantization still uses the original division and ties to even."""
from ops import *
def split_quant(s):
    i=s.index('static __attribute__((noinline)) float quant_rvv(')
    j=s.index(' float s=mx/127.0f;',i)
    end=s.index('\n#endif',j)
    q='static __attribute__((noinline)) float scale_bytes(const float *x,int8_t *out,int k,int kp,float mx){\n'+s[j:end]
    return s[:i]+q+'\n'+s[i:j]+' return scale_bytes(x,out,k,kp,mx);\n}'+s[end:]
def producer(swname='sw4'):
    fn=dict(sw4=sw4,swiglu=sw)[swname]
    n=16 if swname=='sw4' else 8
    typ=f'vfloat32m{n//4}_t'
    fn=fn.replace(f'void {swname}(void){{',f'float sw_max(void){{\n {typ} peak=__riscv_vfmv_v_f_f32m{n//4}(0.f,{n});')
    expr='mul(__riscv_vfdiv(a,b,n),load8(g+i,n),n)'
    if n==16:expr=wide(expr)
    assert fn.count(expr)==1
    i=fn.index('\n',fn.index(expr))
    a=fn.rindex('\n',0,i)
    fn=fn[:a]+f'\n   {typ} v='+expr+';\n   peak=__riscv_vfmax_tu(peak,peak,__riscv_vfabs(v,n),n);'+fn[a:i].replace(expr,'v')+fn[i:]
    fn=fn[:fn.rindex('}')]+f' return scalar(__riscv_vfredmax(peak,seed(0.f),{n}));\n}}\n'
    return fn
rms=part('static NI void rms','static NI void rope')
rmax=rms[:rms.rindex(' for(int i=0;i<64')].replace('void rms','float rms_max')+'''
 V peak=__riscv_vfmv_v_f_f32m2(0.f,8);
 for(int i=0;i<64;i+=8){
    V t=mul(mul(load8(a+i,8),s,8),load8(w+i,8),8);
    peak=__riscv_vfmax(peak,__riscv_vfabs(t,8),8);
    store8(o+i,t,8);
 }
 return scalar(__riscv_vfredmax(peak,seed(0.f),8));
}
'''
if __name__=='__main__':
    data=struct.unpack('<708f',(Path(Path('round4/logs/samples.log').read_text().splitlines()[0])/'sample').read_bytes())
    print(preamble())
    s=split_quant((host()/'0.c').read_text())
    print(s[s.index('static float sq('):s.index('static float ex(')])
    print(s[s.index('static __attribute__((noinline)) float scale_bytes'):s.index('#endif\nstatic int8_t qa')])
    print(arr('raw',data[:64]),arr('act',data[192:364]),arr('g',data[364:536]),arr('gold',data[536:]))
    print('static float y[64],h[172];')
    print(H[:H.index('static NI void swiglu')],wide(exp),sw4,producer(),rms,rmax)
    print(r'''
static int8_t buf[2][176];
static float scale[2];
static volatile uint64_t stats[8][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 for(int j=0;j<4;j++){
   int m=(j==1||j==2);
   for(int i=0;i<172;i++)h[i]=act[i];
   uint64_t u=retired(),a=cycles();
   if(m)scale[1]=scale_bytes(y,buf[1],64,64,rms_max(y,raw,act));
   else{rms(y,raw,act);scale[0]=quant_rvv(y,buf[0],64,64);}
   stats[j][0]=cycles()-a;stats[j][1]=retired()-u;
   if(j%2){
     if(scale[0]!=scale[1])return 1;
     for(int i=0;i<64;i++)if(buf[0][i]!=buf[1][i])return 2;
   }
   u=retired();a=cycles();
   if(m)scale[1]=scale_bytes(h,buf[1],172,176,sw_max());
   else{sw4();scale[0]=quant_rvv(h,buf[0],172,176);}
   stats[j+4][0]=cycles()-a;stats[j+4][1]=retired()-u;
   for(int i=0;i<172;i++)if(h[i]!=gold[i])return 3;
   if(j%2){
     if(scale[0]!=scale[1])return 4;
     for(int i=0;i<176;i++)if(buf[0][i]!=buf[1][i])return 5;
   }
 }
 for(int j=0;j<8;j++)printf("%d %lu %lu\n",j,stats[j][0],stats[j][1]);
 return 0;
}'''.replace('buf[2][176]','buf[4][176]').replace('scale[2]','scale[4]').replace('scale[1]=scale_bytes(h,buf[1]','scale[3]=scale_bytes(h,buf[3]').replace('scale[0]=quant_rvv(h,buf[0]','scale[2]=quant_rvv(h,buf[2]').replace('scale[0]!=scale[1])return 4','scale[2]!=scale[3])return 4').replace('buf[0][i]!=buf[1][i])return 5','buf[2][i]!=buf[3][i])return 5'))
