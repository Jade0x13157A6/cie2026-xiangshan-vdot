
#ifdef HOST_TEST
#include <stdio.h>
#include <stdint.h>
#include <math.h>
static uint64_t cycles(void){return 0;}
static void enable(void){}
#else
#include <klib.h>
#include <stdint.h>
static uint64_t cycles(void) { uint64_t x; asm volatile("csrr %0, mcycle":"=r"(x)::"memory"); return x; }
static void enable(void) { asm volatile("lui t0, 0x2\naddiw t0,t0,512\ncsrs mstatus,t0\ncsrwi vcsr,0\ncsrwi vstart,0\n":::"t0","memory"); }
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

#endif
#include "model_data.h"
static float ab(float x){return x<0?-x:x;}
static float sq(float x){
#ifdef HOST_TEST
 return sqrtf(x);
#else
 float y; asm volatile("fsqrt.s %0,%1":"=f"(y):"f"(x)); return y;
#endif
}
/* Range reduction and degree-6 Taylor on [-ln2/2,ln2/2]. Same implementation in both modes. */
static float ex(float x){
 if(x < -80.0f) x=-80.0f;
 if(x > 80.0f) x=80.0f;
 float t=x*1.4426950408889634f;
 int n=(int)(t+(t>=0?0.5f:-0.5f));
 float r=x-(float)n*0.6931471805599453f;
 float p=1.0f+r*(1.0f+r*(0.5f+r*(0.1666666667f+r*(0.0416666667f+r*(0.0083333333f+r*0.0013888889f)))));
 union {uint32_t u; float f;} v; v.u=(uint32_t)(n+127)<<23; return v.f*p;
}
static int qround(float x){int v=(int)x; float r=x-(float)v;
 if(r>0.5f || (r==0.5f && (v&1))) ++v;
 if(r< -0.5f || (r== -0.5f && (v&1))) --v;
 return v>127?127:v< -127?-127:v;
}
static int8_t qa[176] __attribute__((aligned(16)));
static int32_t iz[512] __attribute__((aligned(16)));
static uint64_t gemv_cycles;
static uint32_t ihash;
static unsigned calls, quant_calls;
static uint64_t quant_cycles, dequant_cycles, hash_cycles, rms_cycles, attn_cycles, act_cycles;
static float qscale;
static int qk, qkp;
#ifndef STORIES_PROFILE
#define STORIES_PROFILE 1
#endif
static inline uint64_t stamp(void){return STORIES_PROFILE ? cycles() : 0;}
static inline void account(uint64_t *dst,uint64_t t){if(STORIES_PROFILE) *dst+=cycles()-t;}
static void mv_core(float *out,const Mat *m,const float *x,int reuse){
 if(!reuse || qk!=m->k || qkp!=m->kp){
 uint64_t qt=stamp();
 float mx=0; for(int j=0;j<m->k;++j) if(ab(x[j])>mx) mx=ab(x[j]);
 float s=mx/127.0f; if(s<1e-12f)s=1e-12f;
 for(int j=0;j<m->k;++j)qa[j]=(int8_t)qround(x[j]/s);
 for(int j=m->k;j<m->kp;++j)qa[j]=0;
 qscale=s; qk=m->k; qkp=m->kp; ++quant_calls;
 account(&quant_cycles,qt);
 }
 float s=qscale;
 uint64_t t=cycles();
 for(int b=0;b<m->rp/8;++b){
   const uint8_t *w=m->d+b*m->kp*8;
#ifdef HOST_TEST
   for(int r=0;r<8;++r){int32_t z=0;for(int j=0;j<m->kp;++j){int off=(j/8)*64+r*8+j%8;z+=(int32_t)qa[j]*(int8_t)w[off];}iz[b*8+r]=z;}
#else
   denseacc(qa,w,iz+b*8,m->kp/8);
#endif
 }
 gemv_cycles+=cycles()-t; ++calls;
 uint64_t ht=stamp();
 for(int j=0;j<m->rp;++j) ihash=(ihash^(uint32_t)iz[j])*16777619U;
 account(&hash_cycles,ht);
 uint64_t dt=stamp();
 for(int j=0;j<m->rows;++j)out[j]=((float)iz[j]*m->s[j])*s;
 account(&dequant_cycles,dt);
}
static void mv(float *out,const Mat *m,const float *x,int mode){(void)mode;mv_core(out,m,x,0);}
static float keys[5][STEPS][32], vals[5][STEPS][32];
static float logits[512], ref_logits[STEPS][512];
static uint32_t ref_hash[STEPS];
static float x[64],u[64],q[64],k[32],v[32],ctx[64],pout[64],h[172],g[172],scores[STEPS];
static void rms(float *o,const float *a,const float *w){uint64_t rt=stamp();float s=0;for(int i=0;i<64;++i)s+=a[i]*a[i];s=1.0f/sq(s/64.0f+1e-5f);for(int i=0;i<64;++i)o[i]=(a[i]*s)*w[i];account(&rms_cycles,rt);}
static void rope(float *a,int n,int pos){for(int i=0;i<n;i+=2){int j=(i%8)/2;float c=rope_c[pos*4+j],s=rope_s[pos*4+j],aa=a[i],bb=a[i+1];a[i]=aa*c-bb*s;a[i+1]=aa*s+bb*c;}}
static void forward(int token,int pos,int mode){
 for(int i=0;i<64;++i)x[i]=emb[token*64+i];
 for(int l=0;l<5;++l){
   const Mat *m=&mats[l*7];
   rms(u,x,rmsa+l*64); mv(q,m+0,u,mode);mv_core(k,m+1,u,mode);mv_core(v,m+2,u,mode);
   uint64_t at=stamp();rope(q,64,pos);rope(k,32,pos);
   for(int j=0;j<32;++j){keys[l][pos][j]=k[j];vals[l][pos][j]=v[j];}
   for(int head=0;head<8;++head){int kh=(head/2)*8;float mx=-1e30f,sum=0;
     for(int t=0;t<=pos;++t){float a=0;for(int j=0;j<8;++j)a+=q[head*8+j]*keys[l][t][kh+j];a*=0.3535533905932738f;scores[t]=a;if(a>mx)mx=a;}
     for(int t=0;t<=pos;++t){scores[t]=ex(scores[t]-mx);sum+=scores[t];}
     for(int j=0;j<8;++j){float a=0;for(int t=0;t<=pos;++t)a+=(scores[t]/sum)*vals[l][t][kh+j];ctx[head*8+j]=a;}
   }
   account(&attn_cycles,at);
   mv(pout,m+3,ctx,mode);for(int j=0;j<64;++j)x[j]+=pout[j];
   rms(u,x,rmsf+l*64);mv(h,m+4,u,mode);mv_core(g,m+6,u,mode);
   uint64_t ct=stamp();
   for(int j=0;j<172;++j)h[j]=(h[j]/(1.0f+ex(-h[j])))*g[j];
   account(&act_cycles,ct);
   mv(pout,m+5,h,mode);for(int j=0;j<64;++j)x[j]+=pout[j];
 }
 rms(u,x,rmsfinal);mv(logits,&mats[35],u,mode);
}
static int argmax(const float *a){int j=0;for(int i=1;i<512;++i)if(a[i]>a[j])j=i;return j;}
int main(void){enable();
 for(int mode=0;mode<2;++mode){uint64_t sum=0,gsum=0;
   for(int pos=0;pos<STEPS;++pos){
     ihash=2166136261U;calls=0;gemv_cycles=0;quant_calls=0;qk=qkp=0;
     quant_cycles=dequant_cycles=hash_cycles=rms_cycles=attn_cycles=act_cycles=0;uint64_t st=cycles();forward(tokens[pos],pos,mode);uint64_t elapsed=cycles()-st;
     sum+=elapsed;gsum+=gemv_cycles;
     float err=0,dot=0,aa=0,bb=0,maxerr=0;const float *ref=py_logits+pos*512;
     for(int i=0;i<512;++i){float z=logits[i],d=z-ref[i];if(!(z>-1e6f && z<1e6f))return 1;err+=d*d;dot+=z*ref[i];aa+=z*z;bb+=ref[i]*ref[i];if(ab(d)>maxerr)maxerr=ab(d);
       if(!mode)ref_logits[pos][i]=z;else if(z!=ref_logits[pos][i]){printf("E2E MODE MISMATCH pos=%d logit=%d\n",pos,i);return 1;}}
     if(!mode)ref_hash[pos]=ihash;else if(ref_hash[pos]!=ihash){printf("E2E INTEGER HASH MISMATCH pos=%d\n",pos);return 1;}
     float rmse=sq(err/512.0f),cos=dot/(sq(aa)*sq(bb));int pred=argmax(logits),expected=argmax(ref);
     printf("STORIES E2E mode=%d pos=%d token=%d pred=%d py_pred=%d rmse_x1000=%d cosine_x100000=%d maxerr_x1000=%d calls=%u hash=%08x cycles=%lu gemv=%lu\n",mode,pos,tokens[pos],pred,expected,(int)(rmse*1000),(int)(cos*100000),(int)(maxerr*1000),calls,(unsigned)ihash,(unsigned long)elapsed,(unsigned long)gemv_cycles);
     printf("STORIES PROFILE mode=%d pos=%d enabled=%d quant_calls=%u quant=%lu dequant=%lu hash=%lu rms=%lu attention=%lu swiglu=%lu\n",mode,pos,STORIES_PROFILE,quant_calls,(unsigned long)quant_cycles,(unsigned long)dequant_cycles,(unsigned long)hash_cycles,(unsigned long)rms_cycles,(unsigned long)attn_cycles,(unsigned long)act_cycles);
     if(quant_calls!=(mode?21U:36U)){printf("QUANT REUSE COUNT FAIL\n");return 1;}
     if(calls!=36 || !(rmse<=0.5f && cos>=0.995f) || pred!=expected){printf("E2E PYTHON REFERENCE FAIL\n");return 1;}
   }
   printf("STORIES E2E TOTAL mode=%d positions=%d cycles=%lu gemv=%lu\n",mode,STEPS,(unsigned long)sum,(unsigned long)gsum);
 }
 printf("STORIES QUANT REUSE ALL PASS positions=%d modes=2 matrices_per_position=36\n",STEPS);return 0;
}
