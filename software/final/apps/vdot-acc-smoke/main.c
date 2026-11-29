#include <klib.h>
#include <stdint.h>
static int8_t a[16] __attribute__((aligned(16)));
static int8_t b[16] __attribute__((aligned(16)));
static uint32_t seed[4] __attribute__((aligned(16)));
static uint32_t out[4] __attribute__((aligned(16)));
static uint32_t plain[4] __attribute__((aligned(16)));
static uint32_t rng=0x31415926U;
static uint32_t next(void) { rng^=rng<<13; rng^=rng>>17; rng^=rng<<5; return rng; }
#define LOAD(POLICY) \
  "vsetivli zero, 8, e8, m1, " POLICY "\n" \
  "vl1re8.v v1, (%[a])\n" "vl1re8.v v2, (%[b])\n"
#define CHAIN(POLICY) LOAD(POLICY) \
  "vl1re8.v v8, (%[seed])\n" \
  ".word 0xca208457\n" ".word 0xca208457\n" \
  "vs1r.v v8, (%[out])\n" ".word 0xe62084d7\n" \
  "vs1r.v v9, (%[plain])\n"
#define ARGS : : [a] "r"(a), [b] "r"(b), [seed] "r"(seed), [out] "r"(out), [plain] "r"(plain) : "memory"
static int check(uint32_t exp) {
  return out[0]!=exp || out[1] || out[2] || out[3];
}
static uint32_t lo32(const int8_t *p) {
  uint32_t v=0; for(int i=0;i<4;++i) v|=(uint32_t)(uint8_t)p[i]<<(8*i); return v;
}
int main(void) {
  asm volatile("lui t0, 0x2\n" "addiw t0,t0,512\n" "csrs mstatus,t0\n" "csrwi vcsr,0\n" "csrwi vstart,0\n" ::: "t0", "memory");
  for(int n=0;n<64;++n) {
    for(int i=0;i<16;++i) { a[i]=(int8_t)(uint8_t)next(); b[i]=(int8_t)(uint8_t)next(); }
    if(n<2) for(int i=0;i<8;++i) { a[i]=-128; b[i]=n?127:-128; }
    seed[0]=n==0?0xfffffff0U:n==1?0x80000010U:next();
    seed[1]=next(); seed[2]=next(); seed[3]=next();
    int32_t dot=0; for(int i=0;i<8;++i) dot+=(int32_t)a[i]*b[i];
    uint32_t exp=seed[0]+2U*(uint32_t)dot;
    asm volatile(CHAIN("tu, mu") ARGS);
    if(check(exp) || plain[0]!=(uint32_t)dot || plain[1] || plain[2] || plain[3]) { printf("DENSEACC FAIL tu case=%d\n",n); return 1; }
    asm volatile(CHAIN("ta, ma") ARGS);
    if(check(exp) || plain[0]!=(uint32_t)dot || plain[1] || plain[2] || plain[3]) { printf("DENSEACC FAIL ta case=%d\n",n); return 1; }
    asm volatile(LOAD("ta, ma") ".word 0xca2080d7\n" "vs1r.v v1, (%[out])\n" ARGS);
    if(check(lo32(a)+(uint32_t)dot)) { printf("DENSEACC FAIL overlap vs1 case=%d\n",n); return 1; }
    asm volatile(LOAD("ta, ma") ".word 0xca208157\n" "vs1r.v v2, (%[out])\n" ARGS);
    if(check(lo32(b)+(uint32_t)dot)) { printf("DENSEACC FAIL overlap vs2 case=%d\n",n); return 1; }
  }
  printf("DENSEACC ALL PASS cases=64 policies=2 overlap=2 chain=yes wrap=yes original_dense=yes\n");
  return 0;
}
