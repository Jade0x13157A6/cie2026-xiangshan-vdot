#!/usr/bin/env python3
"""Create an isolated, deterministic FFN-shaped INT8 GEMV benchmark. Dry-run default."""
import argparse
from pathlib import Path
import re

p = argparse.ArgumentParser()
p.add_argument('--root', type=Path, default=Path.home()/'work/xiangshan-vdot')
p.add_argument('--apply', action='store_true')
a = p.parse_args()
root = a.root.resolve()
apps = root/'xs-env/nexus-am/apps'
app = apps/'vdot-ffn-gemv-stage4'
if app.exists(): raise SystemExit(f'Refusing to overwrite {app}')
enc = (apps/'vdot-acc-smoke/encoding.txt').read_text()
m = re.search(r'^funct6=([01]{6})$', enc, re.M)
if not m: raise SystemExit('Dense ACC encoding not found')
dense_f = int(m[1], 2)
inst = (root/'xs-env/XiangShan/rocket-chip/src/main/scala/rocket/Instructions.scala').read_text()
for name, f in [('VDOT_ACC_VV', dense_f), ('VDOT_S24_ACC_VV', 0b111011)]:
    pattern = f'{f:06b}1'+'?'*10+'000'+'?'*5+'1010111'
    if not re.search(r'\bdef\s+'+name+r'\s*=\s*BitPat\("b'+re.escape(pattern)+r'"\)',inst):
        raise SystemExit(f'Unexpected local {name} encoding')

def word(f, vd, vs2, vs1=1):
    return f'.word 0x{(f<<26)|(1<<25)|(vs2<<20)|(vs1<<15)|(vd<<7)|0x57:08x}'

def asm(lines, args, clobbers):
    return '  asm volatile(\n'+''.join('    "'+x+'\\n"\n' for x in lines)+'    : : '+args+'\n    : '+', '.join('"'+r+'"' for r in clobbers+['memory'])+');\n'

def kernel(name, kind):
    sparse = kind.startswith('sparse')
    trans = kind == 'rvvout'
    nr = 4 if sparse else 8
    lanes = 2 if sparse else 1
    wstride = 16 if kind=='sparse_aligned' else 10 if sparse else 8
    lines=['mv t0, %[a]', 'mv t1, %[w]', 'mv t2, %[d]', 'mv t3, %[n]']
    if trans:
        lines += ['vsetivli zero, 8, e32, m2, ta, ma','vmv.v.i v8, 0','vsetivli zero, 8, e16, m1, ta, ma','1:', 'lb t4, (t0)', 'vle8.v v4, (t1)', 'vsext.vf2 v6, v4', 'vwmacc.vx v8, t4, v6','addi t0, t0, 1','addi t1, t1, 8','addi t3, t3, -1','bnez t3, 1b','vsetivli zero, 8, e32, m2, ta, ma','vse32.v v8, (t2)']
    else:
        lines += [f'vsetivli zero, {lanes}, e32, m1, ta, ma']+[f'vmv.v.i v{8+i}, 0' for i in range(nr)]
        if kind != 'rvvdot': lines += ['vsetivli zero, 8, e8, m1, ta, ma']
        lines += ['1:']
        if kind == 'rvvdot': lines += ['vsetivli zero, 8, e8, m1, ta, ma']
        lines += ['vle8.v v1, (t0)']
        if kind == 'sparse_aligned':
            lines += ['vl4re8.v v4, (t1)','addi t1, t1, 64']+[word(0b111011,8+i,4+i) for i in range(4)]
        elif kind == 'sparse_compact':
            for i in range(4): lines += ['vl1re8.v v4, (t1)',f'addi t1, t1, {wstride}',word(0b111011,8+i,4)]
        elif kind == 'dense':
            for i in range(8): lines += ['vle8.v v4, (t1)','addi t1, t1, 8',word(dense_f,8+i,4)]
        else:
            # Eight independent widened products, then eight widening reductions
            # directly into the previous scalar accumulator (no separate vadd).
            for i in range(8): lines += ['vle8.v v4, (t1)','addi t1, t1, 8',f'vwmul.vv v{16+2*i}, v1, v4']
            lines += ['vsetivli zero, 8, e16, m1, ta, ma']
            lines += [f'vwredsum.vs v{8+i}, v{16+2*i}, v{8+i}' for i in range(8)]
        lines += ['addi t0, t0, 8','addi t3, t3, -1','bnez t3, 1b',f'vsetivli zero, {lanes}, e32, m1, ta, ma']
        for i in range(nr):
            lines += [f'vse32.v v{8+i}, (t2)']
            if i+1<nr: lines += [f'addi t2, t2, {lanes*4}']
    args='[a] "r"(a), [w] "r"(w), [d] "r"(d), [n] "r"(n)'
    return f'static __attribute__((noinline)) void {name}(const int8_t *a, const uint8_t *w, int32_t *d, int n) {{\n'+asm(lines,args,['t0','t1','t2','t3','t4'])+'}\n'

c = r'''#include <klib.h>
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
'''
for name,kind in [('rvvdot','rvvdot'),('rvvout','rvvout'),('denseacc','dense'),('sparse10','sparse_compact'),('sparse16','sparse_aligned')]:
    c += kernel(name,kind)
c += r'''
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
'''
make='''NAME = vdot-ffn-gemv-stage4
SRCS = main.c
MARCH ?= rv64gcv_zba
CFLAGS += -fno-tree-vectorize -fno-tree-slp-vectorize
include $(AM_HOME)/Makefile.app
'''
print(f'Dense ACC funct6={dense_f:06b}; sparse ACC funct6=111011')
print('Shapes: rows=256 k=64; rows=64 k=256; five kernels, same logical 2:4 weights')
for name in ('main.c','Makefile'): print('CREATE:',app/name)
if not a.apply: print('DRY RUN PASS: no files changed'); raise SystemExit(0)
app.mkdir(parents=True,exist_ok=False)
(app/'main.c').write_text(c)
(app/'Makefile').write_text(make)
print('APPLY PASS:',app)
