"""Extract the actual new C branch for a host unit test, with mocked architectural I/O."""
from pathlib import Path
import os,random,subprocess as sp
out=Path(os.environ['RUN'])
root=Path(os.environ['R7'])
src=(root/'NEMU/src/isa/riscv64/instr/rvv/vcompute.h').read_text()
fn=src[src.index('  /* VDOT16.VV'):src.index('  /* Two signed dot8 products')]
code=r'''
#include <stdint.h>
#include <stdio.h>
#include <assert.h>
#include <string.h>
typedef uint64_t rtlreg_t;
static struct {struct {struct {uint32_t val;} instr;} isa; int src_vmode,vm;} state,*s=&state;
static struct {int vlmul,vsew;} vt,*vtype=&vt;
static struct {int val;} l,st,*vl=&l,*vstart=&st;
static struct {int reg;} a,b,d,*id_src1=&a,*id_src2=&b,*id_dest=&d;
static uint8_t rf[32][16];
static int trap,dirty,writes,s0;
#define SRC_VV 1
#define longjmp_exception(x) do {trap=1;return;}while(0)
#define get_vreg(i,j,p,...) (*(p)=rf[i][j])
#define set_vreg(i,j,v,...) (writes++,rf[i][j]=(v))
#define rtl_li(s,r,v) ((r)=(v))
#define vcsr_write(x,y) (st.val=(y))
#define vp_set_dirty() (dirty=1)
static void helper(void){
'''+fn+r'''
trap=2;
}
int main(void){
  unsigned long long xl,xh,wl,wh;
  int alias,sew,mul,len,start,rc,n=0;
  unsigned gold;
  while(scanf("%llx%llx%llx%llx%d%d%d%d%d%d%x",&xh,&xl,&wh,&wl,&alias,&sew,&mul,&len,&start,&rc,&gold)==11){
    a.reg=1;b.reg=2;d.reg=alias;
    memset(rf,0xa5,sizeof rf);
    for(int j=0;j<16;j++){
      rf[1][j]=(j<8?xl:xh)>>(8*(j%8));
      rf[2][j]=(j<8?wl:wh)>>(8*(j%8));
    }
    uint8_t expected[16];
    memcpy(expected,rf[alias],16);
    if(!rc)for(int j=0;j<16;j++)expected[j]=j<4?gold>>(j*8):0;
    state.isa.instr.val=0xd2208057u|(alias<<7);state.src_vmode=1;state.vm=1;
    vt.vsew=sew;vt.vlmul=mul;l.val=len;st.val=start;trap=dirty=writes=0;
    helper();
    assert(trap==rc && dirty==!rc && writes==16*!rc && st.val==start);
    assert(!memcmp(expected,rf[alias],16));n++;
  }
  printf("PASS host C helper, mocked RF and traps: %d\n",n);
  assert(n==40);
}
'''
(out/'unit.c').write_text(code)
rng=random.Random(7)
seq=[([-128]*16,[-128]*16),([-128]*16,[127]*16),([0]*16,[0]*16),([127]*16,[127]*16)]
seq += [([rng.randrange(-128,128) for i in range(16)],[rng.randrange(-128,128) for i in range(16)]) for _ in range(28)]
invalid=[(1,0,8,0),(0,7,8,0),(0,1,16,0),(0,0,8,0),(0,0,15,0),(0,0,0,0),(0,0,16,1),(0,0,16,16)]
def pack(a):return sum((x&255)<<(8*i) for i,x in enumerate(a))
with (out/'vectors').open('w') as f:
    for i,(x,w) in enumerate(seq+seq[:8]):
        sew,mul,vl,start=invalid[i-32] if i>=32 else (0,0,16,0)
        gold=sum(a*b for a,b in zip(x,w))&0xffffffff
        print(*(format(pack(k),'x') for k in [x[8:],x[:8],w[8:],w[:8]]),[1,2,3,31][i%4],sew,mul,vl,start,int(i>=32),format(gold,'x'),file=f)
sp.run(['gcc','-O0','-Wall','-Werror','unit.c','-o','unit'],cwd=out,check=True)
with (out/'vectors').open() as f:sp.run(['./unit'],cwd=out,stdin=f,check=True)
