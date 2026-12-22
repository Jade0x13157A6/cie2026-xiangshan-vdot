"""Trap probe. On any failure stop, preserving Difftest comparisons."""
import sys
print(r'''
#include <klib.h>
#include <stdint.h>
static const unsigned long src[2] __attribute__((aligned(16)))={0x807f0304ff020108UL,0xc953};
static unsigned long out[2] __attribute__((aligned(16)));
int main(void){
 unsigned long err;
 asm volatile(
 "li t0,0x600\ncsrs mstatus,t0\ncsrwi vstart,0\ncsrwi vcsr,0\n"
 "la t0,1f\ncsrrw t6,mtvec,t0\nj 2f\n.balign 4\n1:\n"
 "csrr t0,mcause\nli t1,2\nbne t0,t1,9f\n"
 "csrr t0,mepc\nbne t0,t2,9f\ncsrr t1,mtval\nlwu t0,0(t2)\nbne t1,t0,9f\n"
 "csrr t1,vstart\nbne t1,t3,9f\ncsrr t1,vl\nbne t1,t4,9f\ncsrr t1,vtype\nbne t1,t5,9f\n"
 "csrr t1,vcsr\nbnez t1,9f\naddi t2,t2,4\ncsrw mepc,t2\nli t2,0\nmret\n2:\n"
 "vl1re8.v v1,(%1)\nvl1re8.v v2,(%1)\nvl1re8.v v3,(%1)\n"''')
cases=[(0xe6,0,'e16,m1',0)] if sys.argv[1]=='corner' else [
 (op,vl,typ,start) for op in [0xca,0xea,0xee,0xe6]
 for vl,typ,start in ([(8,'e16,m1',0),(8,'e8,mf2',0)]+([] if op==0xe6 else [(7,'e8,m1',0),(8,'e8,m1',1),(0,'e8,m1',0)]))]
if sys.argv[1]=='vm': cases=[(op,8,'e8,m1',0) for op in [0xe4,0xc8,0xe8,0xec]]
if sys.argv[1]=='metadata':
    print('"vsetivli zero,16,e8,m1,ta,ma\\nvmv.v.i v2,0\\n"')
    cases=[(op,8,'e8,m1',0) for op in [0xea,0xee]]
for i,(op,vl,typ,start) in enumerate(cases,1):
    print(f'"li %0,{i}\\nvsetivli zero,{vl},{typ},ta,ma\\ncsrr t4,vl\\ncsrr t5,vtype\\nli t3,{start}\\ncsrw vstart,t3\\nla t2,4f\\n4: .word 0x{op:02x}2081d7\\nbnez t2,9f\\ncsrwi vstart,0\\n"')
print(r'''"li %0,0\n9: csrw mtvec,t6\ncsrwi vstart,0\nvs1r.v v3,(%2)\n"
 : "=&r"(err):"r"(src),"r"(out):"t0","t1","t2","t3","t4","t5","t6","memory");
 if(err||out[0]!=src[0]||out[1]!=src[1]){printf("TRAP FAIL %lu\n",err);return 1;}
 printf("TRAP PASS\n");return 0;}''')
