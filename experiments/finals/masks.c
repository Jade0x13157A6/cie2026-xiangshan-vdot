#include <stdint.h>
static const int8_t a[16] __attribute__((aligned(16)))={-128,127,-1,2,-3,4,-5,6};
static int8_t w[16] __attribute__((aligned(16)))={-128,127,7,-11,13,-17,19,-23};
static const uint32_t old[4] __attribute__((aligned(16)))={0x7ffffff0,0x80000010,0xdeadbeef,0x12345678};
static uint32_t y[4] __attribute__((aligned(16)));
volatile unsigned legal,illegal;
int compute(void){
  asm volatile(
    "j 2f\n.balign 4\n1: csrr t0,mcause\nli t1,2\nbne t0,t1,9f\n"
    "csrr t0,mepc\nbne t0,t2,9f\ncsrr t1,mtval\nlwu t0,0(t2)\nbne t1,t0,9f\n"
    "csrr t0,vstart\nbnez t0,9f\ncsrr t0,vl\nli t1,8\nbne t0,t1,9f\n"
    "li t3,1\naddi t2,t2,4\ncsrw mepc,t2\nmret\n"
    "9: li t0,2\nla t1,done\nsd t0,0(t1)\nj 9b\n"
    "2: la t0,1b\ncsrw mtvec,t0\nvsetivli zero,8,e8,m1,ta,ma\n"
    :::"t0","memory");
  for(int m=0;m<LIMIT;m++){
    w[8]=m;w[9]=m>>8;
    uint32_t sum[2]={0,0};
    int bad=0;
    for(int g=0;g<4;g++){
      int mask=(m>>(4*g))&15,k=0;
      for(int j=0;j<4;j++)if(mask&(1<<j)){
        if(k<2)sum[g/2]+=(int)a[(g%2)*4+j]*w[g*2+k];
        k++;
      }
      bad|=k!=2;
    }
    for(int acc=0;acc<2;acc++){
      long trapped;
      asm volatile(
        "vl1re8.v v1,(%1)\nvl1re8.v v2,(%2)\nvl1re8.v v3,(%3)\nli t3,0\n"
        "bnez %5,2f\nla t2,1f\n1: .word 0xea2081d7\nj 4f\n"
        "2: la t2,3f\n3: .word 0xee2081d7\n"
        "4: vs1r.v v3,(%4)\nmv %0,t3\n"
        :"=r"(trapped):"r"(a),"r"(w),"r"(old),"r"(y),"r"(acc):"memory","t0","t1","t2","t3");
      if(trapped!=bad)return 1;
      for(int j=0;j<4;j++){
        uint32_t expected=bad?old[j]:(j<2?sum[j]+(acc?old[j]:0):0);
        if(y[j]!=expected)return 1;
      }
      if(bad)illegal++;else legal++;
    }
  }
  return 0;
}
