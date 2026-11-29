#include <klib.h>
#include <stdint.h>
#define MAX_DIM 256
#define MAX_WEIGHTS (64*256)
#define BLOCK 8
#define MODES 5
#define WARM 2
#define MEASURED 3
static int8_t input[MAX_DIM] __attribute__((aligned(16)));
static int8_t logical[MAX_WEIGHTS] __attribute__((aligned(16)));
static uint8_t dense[MAX_WEIGHTS] __attribute__((aligned(16)));
static uint8_t transposed[MAX_WEIGHTS] __attribute__((aligned(16)));
static uint8_t aligned[MAX_WEIGHTS] __attribute__((aligned(16)));
/* Whole-register reads consume 16 bytes from each 10-byte record.
 * Explicit final guard keeps the last read within this object. */
static uint8_t compact[MAX_WEIGHTS*5/8+16] __attribute__((aligned(16)));
static int32_t ref[MAX_DIM] __attribute__((aligned(16)));
static int32_t out[MAX_DIM] __attribute__((aligned(16)));
static const char *names[MODES]={"rvvdot","rvvout","denseacc","sparse10","sparse16"};
static uint32_t rng;
static uint32_t next(void) { rng^=rng<<13; rng^=rng>>17; rng^=rng<<5; return rng; }
static uint64_t cycles(void) { uint64_t x; asm volatile("csrr %0, mcycle":"=r"(x)::"memory"); return x; }
static void enable(void) { asm volatile("lui t0, 0x2\naddiw t0,t0,512\ncsrs mstatus,t0\ncsrwi vcsr,0\ncsrwi vstart,0\n":::"t0","memory"); }
/* All five kernels process the identical logical pruned matrix. Preparation is untimed. */
static void prepare(int rows, int k) {
  static const uint8_t masks[6]={3,5,6,9,10,12};
  rng=0x31415926U+(uint32_t)k;
  for(int j=0;j<k;++j) input[j]=(int8_t)(uint8_t)next();
  for(int r=0;r<rows;++r) for(int j=0;j<k;j+=4) {
    unsigned mask=masks[next()%6];
    for(int x=0;x<4;++x) {
      int8_t v=(int8_t)(uint8_t)next(); if(!v) v=1;
      logical[r*k+j+x]=(mask&(1U<<x))?v:0;
    }
  }
  for(int r=0;r<rows;++r) { int32_t s=0; for(int j=0;j<k;++j) s+=(int32_t)input[j]*logical[r*k+j]; ref[r]=s; }
  for(int b=0;b<rows/BLOCK;++b) {
    for(int j=0;j<k;++j) for(int r=0;r<BLOCK;++r)
      transposed[b*k*BLOCK+j*BLOCK+r]=(uint8_t)logical[(b*BLOCK+r)*k+j];
    for(int t=0;t<k/8;++t) {
      int tile=b*(k/8)+t;
      for(int r=0;r<BLOCK;++r) for(int j=0;j<8;++j)
        dense[tile*64+r*8+j]=(uint8_t)logical[(b*BLOCK+r)*k+t*8+j];
      for(int pair=0;pair<4;++pair) {
        uint8_t rec[16]={0};
        for(int g=0;g<4;++g) {
          unsigned mask=0; int n=0;
          for(int j=0;j<4;++j) {
            int8_t w=logical[(b*BLOCK+pair*2+g/2)*k+t*8+(g%2)*4+j];
            if(w) { mask|=1U<<j; rec[g*2+n++]=(uint8_t)w; }
          }
          rec[8+g/2]|=(uint8_t)(mask<<(4*(g%2)));
        }
        int record=tile*4+pair;
        for(int j=0;j<10;++j) compact[record*10+j]=rec[j];
        for(int j=0;j<16;++j) aligned[record*16+j]=rec[j];
      }
    }
  }
}
static __attribute__((noinline)) void rvvdot(const int8_t *a, const uint8_t *w, int32_t *d, int n) {
  asm volatile(
    "mv t0, %[a]\n"
    "mv t1, %[w]\n"
    "mv t2, %[d]\n"
    "mv t3, %[n]\n"
    "vsetivli zero, 1, e32, m1, ta, ma\n"
    "vmv.v.i v8, 0\n"
    "vmv.v.i v9, 0\n"
    "vmv.v.i v10, 0\n"
    "vmv.v.i v11, 0\n"
    "vmv.v.i v12, 0\n"
    "vmv.v.i v13, 0\n"
    "vmv.v.i v14, 0\n"
    "vmv.v.i v15, 0\n"
    "1:\n"
    "vsetivli zero, 8, e8, m1, ta, ma\n"
    "vle8.v v1, (t0)\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v16, v1, v4\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v18, v1, v4\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v20, v1, v4\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v22, v1, v4\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v24, v1, v4\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v26, v1, v4\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v28, v1, v4\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    "vwmul.vv v30, v1, v4\n"
    "vsetivli zero, 8, e16, m1, ta, ma\n"
    "vwredsum.vs v8, v16, v8\n"
    "vwredsum.vs v9, v18, v9\n"
    "vwredsum.vs v10, v20, v10\n"
    "vwredsum.vs v11, v22, v11\n"
    "vwredsum.vs v12, v24, v12\n"
    "vwredsum.vs v13, v26, v13\n"
    "vwredsum.vs v14, v28, v14\n"
    "vwredsum.vs v15, v30, v15\n"
    "addi t0, t0, 8\n"
    "addi t3, t3, -1\n"
    "bnez t3, 1b\n"
    "vsetivli zero, 1, e32, m1, ta, ma\n"
    "vse32.v v8, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v9, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v10, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v11, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v12, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v13, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v14, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v15, (t2)\n"
    : : [a] "r"(a), [w] "r"(w), [d] "r"(d), [n] "r"(n)
    : "t0", "t1", "t2", "t3", "t4", "memory");
}
static __attribute__((noinline)) void rvvout(const int8_t *a, const uint8_t *w, int32_t *d, int n) {
  asm volatile(
    "mv t0, %[a]\n"
    "mv t1, %[w]\n"
    "mv t2, %[d]\n"
    "mv t3, %[n]\n"
    "vsetivli zero, 8, e32, m2, ta, ma\n"
    "vmv.v.i v8, 0\n"
    "vsetivli zero, 8, e16, m1, ta, ma\n"
    "1:\n"
    "lb t4, (t0)\n"
    "vle8.v v4, (t1)\n"
    "vsext.vf2 v6, v4\n"
    "vwmacc.vx v8, t4, v6\n"
    "addi t0, t0, 1\n"
    "addi t1, t1, 8\n"
    "addi t3, t3, -1\n"
    "bnez t3, 1b\n"
    "vsetivli zero, 8, e32, m2, ta, ma\n"
    "vse32.v v8, (t2)\n"
    : : [a] "r"(a), [w] "r"(w), [d] "r"(d), [n] "r"(n)
    : "t0", "t1", "t2", "t3", "t4", "memory");
}
static __attribute__((noinline)) void denseacc(const int8_t *a, const uint8_t *w, int32_t *d, int n) {
  asm volatile(
    "mv t0, %[a]\n"
    "mv t1, %[w]\n"
    "mv t2, %[d]\n"
    "mv t3, %[n]\n"
    "vsetivli zero, 1, e32, m1, ta, ma\n"
    "vmv.v.i v8, 0\n"
    "vmv.v.i v9, 0\n"
    "vmv.v.i v10, 0\n"
    "vmv.v.i v11, 0\n"
    "vmv.v.i v12, 0\n"
    "vmv.v.i v13, 0\n"
    "vmv.v.i v14, 0\n"
    "vmv.v.i v15, 0\n"
    "vsetivli zero, 8, e8, m1, ta, ma\n"
    "1:\n"
    "vle8.v v1, (t0)\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca408457\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca4084d7\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca408557\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca4085d7\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca408657\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca4086d7\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca408757\n"
    "vle8.v v4, (t1)\n"
    "addi t1, t1, 8\n"
    ".word 0xca4087d7\n"
    "addi t0, t0, 8\n"
    "addi t3, t3, -1\n"
    "bnez t3, 1b\n"
    "vsetivli zero, 1, e32, m1, ta, ma\n"
    "vse32.v v8, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v9, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v10, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v11, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v12, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v13, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v14, (t2)\n"
    "addi t2, t2, 4\n"
    "vse32.v v15, (t2)\n"
    : : [a] "r"(a), [w] "r"(w), [d] "r"(d), [n] "r"(n)
    : "t0", "t1", "t2", "t3", "t4", "memory");
}
static __attribute__((noinline)) void sparse10(const int8_t *a, const uint8_t *w, int32_t *d, int n) {
  asm volatile(
    "mv t0, %[a]\n"
    "mv t1, %[w]\n"
    "mv t2, %[d]\n"
    "mv t3, %[n]\n"
    "vsetivli zero, 2, e32, m1, ta, ma\n"
    "vmv.v.i v8, 0\n"
    "vmv.v.i v9, 0\n"
    "vmv.v.i v10, 0\n"
    "vmv.v.i v11, 0\n"
    "vsetivli zero, 8, e8, m1, ta, ma\n"
    "1:\n"
    "vle8.v v1, (t0)\n"
    "vl1re8.v v4, (t1)\n"
    "addi t1, t1, 10\n"
    ".word 0xee408457\n"
    "vl1re8.v v4, (t1)\n"
    "addi t1, t1, 10\n"
    ".word 0xee4084d7\n"
    "vl1re8.v v4, (t1)\n"
    "addi t1, t1, 10\n"
    ".word 0xee408557\n"
    "vl1re8.v v4, (t1)\n"
    "addi t1, t1, 10\n"
    ".word 0xee4085d7\n"
    "addi t0, t0, 8\n"
    "addi t3, t3, -1\n"
    "bnez t3, 1b\n"
    "vsetivli zero, 2, e32, m1, ta, ma\n"
    "vse32.v v8, (t2)\n"
    "addi t2, t2, 8\n"
    "vse32.v v9, (t2)\n"
    "addi t2, t2, 8\n"
    "vse32.v v10, (t2)\n"
    "addi t2, t2, 8\n"
    "vse32.v v11, (t2)\n"
    : : [a] "r"(a), [w] "r"(w), [d] "r"(d), [n] "r"(n)
    : "t0", "t1", "t2", "t3", "t4", "memory");
}
static __attribute__((noinline)) void sparse16(const int8_t *a, const uint8_t *w, int32_t *d, int n) {
  asm volatile(
    "mv t0, %[a]\n"
    "mv t1, %[w]\n"
    "mv t2, %[d]\n"
    "mv t3, %[n]\n"
    "vsetivli zero, 2, e32, m1, ta, ma\n"
    "vmv.v.i v8, 0\n"
    "vmv.v.i v9, 0\n"
    "vmv.v.i v10, 0\n"
    "vmv.v.i v11, 0\n"
    "vsetivli zero, 8, e8, m1, ta, ma\n"
    "1:\n"
    "vle8.v v1, (t0)\n"
    "vl4re8.v v4, (t1)\n"
    "addi t1, t1, 64\n"
    ".word 0xee408457\n"
    ".word 0xee5084d7\n"
    ".word 0xee608557\n"
    ".word 0xee7085d7\n"
    "addi t0, t0, 8\n"
    "addi t3, t3, -1\n"
    "bnez t3, 1b\n"
    "vsetivli zero, 2, e32, m1, ta, ma\n"
    "vse32.v v8, (t2)\n"
    "addi t2, t2, 8\n"
    "vse32.v v9, (t2)\n"
    "addi t2, t2, 8\n"
    "vse32.v v10, (t2)\n"
    "addi t2, t2, 8\n"
    "vse32.v v11, (t2)\n"
    : : [a] "r"(a), [w] "r"(w), [d] "r"(d), [n] "r"(n)
    : "t0", "t1", "t2", "t3", "t4", "memory");
}

static __attribute__((noinline)) void run(int mode,int rows,int k) {
  for(int b=0;b<rows/BLOCK;++b) {
    int32_t *d=out+b*BLOCK;
    switch(mode) {
    case 0: rvvdot(input,dense+b*k*BLOCK,d,k/8); break;
    case 1: rvvout(input,transposed+b*k*BLOCK,d,k); break;
    case 2: denseacc(input,dense+b*k*BLOCK,d,k/8); break;
    case 3: sparse10(input,compact+b*k*5,d,k/8); break;
    default: sparse16(input,aligned+b*k*BLOCK,d,k/8); break;
    }
  }
}
static int check(int mode,int rows,int k) {
  for(int r=0;r<rows;++r) if(out[r]!=ref[r]) {
    printf("FFNGEMV FAIL mode=%s rows=%d k=%d row=%d got=%d expected=%d\n",names[mode],rows,k,r,out[r],ref[r]); return 1;
  }
  return 0;
}
static int bench(int rows,int k) {
  prepare(rows,k);
  uint64_t measured[MODES][MEASURED];
  printf("FFNGEMV SHAPE rows=%d k=%d dense_bytes=%d sparse10_bytes=%d sparse16_bytes=%d guard_bytes=16\n",rows,k,rows*k,rows*k*5/8,rows*k);
  for(int mode=0;mode<MODES;++mode) {
    run(mode,rows,k); if(check(mode,rows,k)) return 1;
    printf("FFNGEMV VERIFY PASS mode=%s rows=%d k=%d\n",names[mode],rows,k);
  }
  for(int round=0;round<WARM+MEASURED;++round) {
    for(int i=0;i<MODES;++i) {
      int mode=(i+round)%MODES;
      uint64_t start=cycles(); run(mode,rows,k); uint64_t end=cycles();
      if(check(mode,rows,k)) return 1;
      if(round>=WARM) measured[mode][round-WARM]=end-start;
      printf("FFNGEMV ROUND rows=%d k=%d mode=%s round=%d %s cycles=%lu\n",rows,k,names[mode],round,round<WARM?"warmup":"measured",(unsigned long)(end-start));
    }
  }
  for(int mode=0;mode<MODES;++mode) {
    uint64_t *x=measured[mode];
    for(int i=0;i<MEASURED;++i) for(int j=i+1;j<MEASURED;++j) if(x[j]<x[i]) { uint64_t t=x[j];x[j]=x[i];x[i]=t; }
    printf("FFNGEMV MEDIAN rows=%d k=%d mode=%s cycles=%lu\n",rows,k,names[mode],(unsigned long)x[MEASURED/2]);
  }
  return 0;
}
int main(void) {
  enable();
  if(bench(256,64) || bench(64,256)) return 1;
  printf("FFNGEMV ALL PASS shapes=2 modes=5 warmup=2 measured=3 reference=scalar-int32\n");
  return 0;
}
