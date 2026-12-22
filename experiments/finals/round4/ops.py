"""Measure non-GEMV changes on position 1, layer 0. No fused FP rounding."""
from pathlib import Path
import struct,sys,re
sys.path.insert(0,'round2')
from inputs import host
H=Path('round2/common.h').read_text()
def part(a,b):return H[H.index(a):H.index(b,H.index(a))]
def wide(s):
    return re.sub(r'\bV\b','vfloat32m4_t',s).replace('m2','m4').replace('exp8','exp16').replace('load8','__riscv_vle32_v_f32m4').replace('store8','__riscv_vse32_v_f32m4')
exp=part('static inline V exp8','static NI void swiglu')
sw=part('static NI void swiglu','static NI void rms')
sw4=wide(sw).replace('i+=8','i+=16').replace('swiglu','sw4')
rope=part('static NI void rope','// Eight time')
# Take even,odd pairs. Signed sine negates exactly the even cross term.
def rotate(name,width):
    n=width*4
    src='''
static NI void NAME(float *a,int len,int pos){
 const size_t n=WIDTH;
 vuint32m2_t id=__riscv_vid_v_u32m2(n);
 vuint32m2_t idx=__riscv_vsrl(__riscv_vand(id,7,n),1,n);
 V c=__riscv_vrgather(load8(rope_c+4*pos,4),idx,n);
 V s=__riscv_vrgather(load8(rope_s+4*pos,4),idx,n);
 V t=__riscv_vreinterpret_v_u32m2_f32m2(__riscv_vsll(__riscv_vxor(id,1,n),31,n));
 s=__riscv_vfsgnjx(s,t,n);
 vuint32m2_t partner=__riscv_vxor(id,1,n);
 for(int i=0;i<len;i+=WIDTH){
   V x=load8(a+i,n);
   V y=__riscv_vrgather(x,partner,n);
   store8(a+i,add(mul(x,c,n),mul(y,s,n),n),n);
 }
}
'''.replace('NAME',name).replace('WIDTH',str(n))
    if width==4:src=wide(src)
    return src
sw2='''
static NI void sw2(void){
  int i=0;
  for(;i+16<=172;i+=16){
    V a=load8(h+i,8),b=load8(h+i+8,8);
    V u=add(exp8(__riscv_vfneg(a,8),8),1.f,8);
    V v=add(exp8(__riscv_vfneg(b,8),8),1.f,8);
    store8(h+i,mul(__riscv_vfdiv(a,u,8),load8(g+i,8),8),8);
    store8(h+i+8,mul(__riscv_vfdiv(b,v,8),load8(g+i+8,8),8),8);
  }
  for(;i<172;i+=8){
    size_t n=__riscv_vsetvl_e32m2(172-i);
    V a=load8(h+i,n);
    V u=add(exp8(__riscv_vfneg(a,n),n),1.f,n);
    store8(h+i,mul(__riscv_vfdiv(a,u,n),load8(g+i,n),n),n);
  }
}
'''
def arr(name,vals):
    return 'static float '+name+'[] __attribute__((aligned(64)))={'+','.join(v.hex()+'f' for v in vals)+'};'
def preamble():
    s=(host()/'0.c').read_text()
    return s[:s.index('static __attribute__((noinline)) void rvvout')]+'\n#endif\n'
def generate():
    data=struct.unpack('<708f',(Path(Path('round4/logs/samples.log').read_text().splitlines()[0])/'sample').read_bytes())
    print(preamble())
    s=(host()/'0.c').read_text()
    for name in ['rope_c','rope_s']:
        z=s.split('static const float '+name+'[2048]')[1].split('={')[1].split('};')[0].strip().split(',')
        print(arr(name,[float.fromhex(v.strip()[:-1]) for v in z[:8]]))
    print(arr('raw',data[:96]),arr('rot',data[96:192]),arr('act',data[192:364]),arr('g',data[364:536]),arr('gold',data[536:]))
    print('static float x[96],h[172];')
    print(H[:H.index('static NI void rms')],wide(exp),sw4,sw2,rope,rotate('rg2',2),rotate('rg4',4))
    print(r'''
static void (*const rotors[])(float*,int,int)={rope,rg2,rg4};
static void (*const fns[])(void)={swiglu,sw4,sw2};
static volatile uint64_t stats[18][2];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 for(int j=0;j<9;j++){
   int m=(j+j/3)%3;
   for(int i=0;i<96;i++)x[i]=raw[i];
   for(int i=0;i<172;i++)h[i]=act[i];
   uint64_t u=retired(),a=cycles();
   rotors[m](x,64,1);rotors[m](x+64,32,1);
   uint64_t b=cycles(),v=retired();
   stats[j][0]=b-a;stats[j][1]=v-u;
   u=retired();a=cycles();fns[m]();b=cycles();v=retired();
   stats[j+9][0]=b-a;stats[j+9][1]=v-u;
   for(int i=0;i<96;i++)if(x[i]!=rot[i])return 1;
   for(int i=0;i<172;i++)if(h[i]!=gold[i])return 2;
 }
 for(int j=0;j<9;j++)printf("%d %lu %lu %lu %lu\n",(j+j/3)%3,stats[j][0],stats[j][1],stats[j+9][0],stats[j+9][1]);
 return 0;
}''')
if __name__=='__main__':generate()
