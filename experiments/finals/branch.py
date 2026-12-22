"""Directed control flow, distinct sources, alternating dependences and standard RVV."""
print(r'''
#include <klib.h>
#include <stdint.h>
static const int8_t a[16] __attribute__((aligned(16)))={1,-2,3,-4,5,-6,7,-8};
static const uint8_t w[16] __attribute__((aligned(16)))={2,3,-4,5,6,-7,8,-9,0x53,0xc9};
static uint32_t y[4] __attribute__((aligned(16)));
int main(void){
 asm volatile("li t0,0x600\ncsrs mstatus,t0\ncsrwi vstart,0\nvsetivli zero,8,e8,m1,ta,ma\n"
 "vl1re8.v v1,(%0)\nvl1re8.v v2,(%1)\nli t0,127\nli t1,7\n"
 "1: slli t2,t1,3\nxor t1,t2,t1\nsrli t2,t1,5\nxor t1,t2,t1\nandi t2,t1,1\n"
 "beqz t2,2f\n.word 0xe62081d7\n.word 0xca2081d7\nj 3f\n"
 "2: .word 0xea2081d7\n.word 0xee2081d7\n"
 "3: vadd.vv v5,v1,v1\n.word 0xea2081d7\n.word 0xca2081d7\n.word 0xee2081d7\n"
 "addi t0,t0,-1\nbnez t0,1b\nj 4f\n.word 0xffffffff\n4: vs1r.v v3,(%2)\n"
 ::"r"(a),"r"(w),"r"(y):"t0","t1","t2","memory");
 int dot=0;
 for(int i=0;i<8;i++)dot+=a[i]*(int8_t)w[i];
 if(y[0]!=22+dot||y[1]!=162||y[2]||y[3])return 1;
 printf("BRANCH PASS\n");
 return 0;
}''')
