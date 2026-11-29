#include <klib.h>
#include <stdint.h>

/* Two output channels: dot0=11; dot1=162. */
static const int8_t a[16] __attribute__((aligned(16))) =
  {1,-2,3,-4,5,-6,7,-8};
static const uint8_t w[16] __attribute__((aligned(16))) =
  {2,3,(uint8_t)-4,5,6,(uint8_t)-7,8,(uint8_t)-9,0x53,0xc9};
static const uint32_t init[4] __attribute__((aligned(16))) =
  {0xfffffff8U,0x7fffffa0U,0xaaaaaaaaU,0x55555555U};
static uint32_t out[4] __attribute__((aligned(16)));
static uint32_t plain[4] __attribute__((aligned(16)));

/* vd=v8, vs1=v1, vs2=v2. Ordinary Sparse VDOT writes v9. */
#define TEST_BODY(POLICY) \
  "vsetivli zero, 8, e8, m1, " POLICY "\n" \
  "vl1re8.v v1, (%[a])\n" \
  "vl1re8.v v2, (%[w])\n" \
  "vl1re8.v v8, (%[init])\n" \
  ".word 0xee208457\n" \
  ".word 0xee208457\n" \
  "vs1r.v v8, (%[out])\n" \
  ".word 0xea2084d7\n" \
  "vs1r.v v9, (%[plain])\n"
#define OPERANDS : [a] "r"(a), [w] "r"(w), [init] "r"(init), \
                   [out] "r"(out), [plain] "r"(plain) : "memory"

static int check(const char *name) {
  const uint32_t expected[4] = {14U,0x800000e4U,0,0};
  const uint32_t dot[4] = {11U,162U,0,0};
  for (int i = 0; i < 4; ++i) {
    if (out[i] != expected[i] || plain[i] != dot[i]) {
      printf("S24ACC FAIL %s lane=%d got=%x expected=%x plain=%x expected_plain=%x\n",
             name,i,out[i],expected[i],plain[i],dot[i]);
      return 1;
    }
  }
  printf("S24ACC PASS %s dependent chain, wrap, independent lanes, original sparse\n",name);
  return 0;
}
int main(void) {
  asm volatile("lui t0, 0x2\n" "addiw t0, t0, 512\n" "csrs mstatus, t0\n"
               "csrwi vcsr, 0\n" "csrwi vstart, 0\n" ::: "t0", "memory");
  asm volatile(TEST_BODY("tu, mu") : OPERANDS);
  if (check("tu,mu")) return 1;
  asm volatile(TEST_BODY("ta, ma") : OPERANDS);
  if (check("ta,ma")) return 1;
  printf("S24ACC SMOKE ALL PASS\n");
  return 0;
}
