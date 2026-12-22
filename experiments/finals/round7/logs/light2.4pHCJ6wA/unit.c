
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
  /* VDOT16.VV uses all bytes of both sources, including when vd aliases. */
  if ((s->isa.instr.val & 0xfe00707fU) == 0xd2000057U) {
    if (s->src_vmode != SRC_VV || s->vm != 1 ||
        vtype->vsew != 0 || vtype->vlmul != 0 ||
        vl->val != 16 || vstart->val != 0) longjmp_exception(EX_II);
    int32_t sum = 0;
    for (int j = 0; j < 16; ++j) {
      rtlreg_t x = 0, w = 0;
      get_vreg(id_src1->reg, j, &x, 0, 0, 1, 1);
      get_vreg(id_src2->reg, j, &w, 0, 0, 1, 1);
      sum += (int32_t)(int8_t)(uint8_t)x * (int32_t)(int8_t)(uint8_t)w;
    }
    for (int j = 0; j < 16; ++j) {
      rtlreg_t byte = j < 4 ? ((uint32_t)sum >> (8*j)) & 255U : 0;
      set_vreg(id_dest->reg, j, byte, 0, 0, 1);
    }
    rtl_li(s, s0, 0);
    vcsr_write(IDXVSTART, s0);
    vp_set_dirty();
    return;
  }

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
