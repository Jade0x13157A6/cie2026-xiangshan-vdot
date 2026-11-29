#!/usr/bin/env python3
"""Isolated exact RVV dynamic quantization A/B test. No RTL changes."""
import argparse
from pathlib import Path

C=r'''#include <klib.h>
#include <stdint.h>
#define N 176
#define CASES 24
static float inputs[CASES][N] __attribute__((aligned(16)));
static int8_t a[N] __attribute__((aligned(16))), b[N] __attribute__((aligned(16)));
static volatile uint32_t sink;
static uint64_t cycles(void){uint64_t x;asm volatile("csrr %0,mcycle":"=r"(x)::"memory");return x;}
static void enable(void){asm volatile("lui t0,0x2\naddiw t0,t0,512\ncsrs mstatus,t0\ncsrwi vcsr,0\ncsrwi vstart,0\ncsrwi frm,0":::"t0","memory");}
static float ab(float x){return x<0?-x:x;}
static int qround(float x){int v=(int)x;float r=x-(float)v;
 if(r>0.5f || (r==0.5f && (v&1)))++v;
 if(r< -0.5f || (r== -0.5f && (v&1)))--v;
 return v>127?127:v< -127?-127:v;
}
static __attribute__((noinline)) float quant_scalar(const float *x,int8_t *out,int k,int kp){
 float mx=0;for(int j=0;j<k;++j)if(ab(x[j])>mx)mx=ab(x[j]);
 float s=mx/127.0f;if(s<1e-12f)s=1e-12f;
 for(int j=0;j<k;++j)out[j]=(int8_t)qround(x[j]/s);
 for(int j=k;j<kp;++j)out[j]=0;return s;
}
/* Same finite-input arithmetic, rounding (RNE), and clamp as scalar.
 * m4 FP32 -> m2 INT16 -> m1 INT8. No overlapping register groups. */
static __attribute__((noinline)) float quant_rvv(const float *x,int8_t *out,int k,int kp){
 float mx=0;
 for(int j=0;j<k;){unsigned long vl;
  asm volatile("vsetvli %[vl],%[n],e32,m4,ta,ma\n"
               "vle32.v v8,(%[x])\n"
               "vfsgnjx.vv v8,v8,v8\n"
               "vfmv.s.f v4,%[mx]\n"
               "vfredmax.vs v4,v8,v4\n"
               "vfmv.f.s %[mx],v4\n"
       :[vl]"=&r"(vl),[mx]"+f"(mx):[n]"r"((unsigned long)(k-j)),[x]"r"(x+j):"memory");
  j+=(int)vl;
 }
 float s=mx/127.0f;if(s<1e-12f)s=1e-12f;
 for(int j=0;j<k;){unsigned long vl;
  asm volatile("vsetvli %[vl],%[n],e32,m4,ta,ma\n"
               "vle32.v v8,(%[x])\n"
               "vfdiv.vf v8,v8,%[s]\n"
               "vfcvt.x.f.v v8,v8\n"
               "vmax.vx v8,v8,%[lo]\n"
               "vmin.vx v8,v8,%[hi]\n"
               "vsetvli zero,%[vl],e16,m2,ta,ma\n"
               "vnsrl.wx v16,v8,zero\n"
               "vsetvli zero,%[vl],e8,m1,ta,ma\n"
               "vnsrl.wx v20,v16,zero\n"
               "vse8.v v20,(%[out])\n"
       :[vl]"=&r"(vl):[n]"r"((unsigned long)(k-j)),[x]"r"(x+j),[s]"f"(s),[out]"r"(out+j),[lo]"r"(-127),[hi]"r"(127):"memory");
  j+=(int)vl;
 }
 for(int j=k;j<kp;++j)out[j]=0;return s;
}
static uint32_t rng=0x9b126e43U;
static uint32_t next(void){rng^=rng<<13;rng^=rng>>17;rng^=rng<<5;return rng;}
static uint32_t bits(float x){union{float f;uint32_t u;}v;v.f=x;return v.u;}
static void prepare(int k){
 for(int c=0;c<CASES;++c)for(int j=0;j<k;++j){
  float x=(float)((int)(next()%65535)-32767)*0.0001f;
  if(c==0)x=0;
  if(c==1)x=1.0e-14f*x;
  if(c==2)x=127.0f;
  if(c==3)x=-127.0f;
  if(c==4 || c==5){x=(float)((j%127)-63)+0.5f;if(c==5)x=-x;if(j==0)x=127.0f;}
  if(c==6)x=(j&1)?-127.0f:127.0f;
  if(c==7)x=(j==k-1)?-10.0f:0.0f;
  inputs[c][j]=x;
 }
}
static int bench(int k,int kp){
 uint64_t totals[2][3]={{0}};prepare(k);
 for(int c=0;c<CASES;++c){float s=quant_scalar(inputs[c],a,k,kp),t=quant_rvv(inputs[c],b,k,kp);
  if(bits(s)!=bits(t)){printf("QUANT SCALE FAIL k=%d case=%d scalar=%08x rvv=%08x\n",k,c,bits(s),bits(t));return 1;}
  for(int j=0;j<kp;++j)if(a[j]!=b[j]){printf("QUANT BYTE FAIL k=%d case=%d j=%d scalar=%d rvv=%d\n",k,c,j,a[j],b[j]);return 1;}
 }
 printf("QUANT EXACT PASS k=%d kp=%d cases=%d\n",k,kp,CASES);
 for(int r=0;r<3;++r)for(int c=8;c<CASES;++c)for(int o=0;o<2;++o){int mode=o^((r+c)&1);uint64_t start=cycles();
  float s=mode?quant_rvv(inputs[c],b,k,kp):quant_scalar(inputs[c],a,k,kp);
  totals[mode][r]+=cycles()-start;sink^=bits(s)^(uint8_t)(mode?b:a)[c%k];
 }
 for(int r=0;r<3;++r)printf("QUANT PERF k=%d round=%d calls=%d scalar=%lu rvv=%lu\n",k,r,CASES-8,(unsigned long)totals[0][r],(unsigned long)totals[1][r]);
 return 0;
}
int main(void){enable();if(bench(64,64)||bench(172,176))return 1;printf("RVV QUANT ALL PASS\n");return 0;}
'''

def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot');a=p.parse_args()
 app=a.root.resolve()/'xs-env/nexus-am/apps/vdot-stories260k-rvvquant'
 if app.exists():raise SystemExit(f'Refusing to overwrite {app}')
 app.mkdir();(app/'main.c').write_text(C)
 (app/'Makefile').write_text('NAME = vdot-stories260k-rvvquant\nSRCS = main.c\nMARCH ?= rv64gcv_zba\nCFLAGS += -fno-tree-vectorize -fno-tree-slp-vectorize -ffp-contract=off -fno-fast-math\ninclude $(AM_HOME)/Makefile.app\n')
 print('APP CREATED:',app)
if __name__=='__main__':main()
