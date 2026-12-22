
.globl _start
_start:
  li sp,0x80117000
  li t0,0x6600
  csrs mstatus,t0
  li t0,2147483946
  jalr ra,t0,0
1: j 1b
