#!/usr/bin/env python3
"""Generate isolated Stories260K dense INT8 full-forward target + native reference."""
import argparse, json, subprocess, tempfile, hashlib
from pathlib import Path
import numpy as np
import stage4_stories_prepare as prep

C=r'''
#ifdef HOST_TEST
#include <stdio.h>
#include <stdint.h>
#include <math.h>
static uint64_t cycles(void){return 0;}
static void enable(void){}
#else
#include <klib.h>
#include <stdint.h>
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
static unsigned calls;
static void mv(float *out,const Mat *m,const float *x,int mode){
 float mx=0; for(int j=0;j<m->k;++j) if(ab(x[j])>mx) mx=ab(x[j]);
 float s=mx/127.0f; if(s<1e-12f)s=1e-12f;
 for(int j=0;j<m->k;++j)qa[j]=(int8_t)qround(x[j]/s);
 for(int j=m->k;j<m->kp;++j)qa[j]=0;
 uint64_t t=cycles();
 for(int b=0;b<m->rp/8;++b){
   const uint8_t *w=(mode?m->d:m->t)+b*m->kp*8;
#ifdef HOST_TEST
   for(int r=0;r<8;++r){int32_t z=0;for(int j=0;j<m->kp;++j){int off=mode?((j/8)*64+r*8+j%8):(j*8+r);z+=(int32_t)qa[j]*(int8_t)w[off];}iz[b*8+r]=z;}
#else
   if(mode) denseacc(qa,w,iz+b*8,m->kp/8); else rvvout(qa,w,iz+b*8,m->kp);
#endif
 }
 gemv_cycles+=cycles()-t; ++calls;
 for(int j=0;j<m->rp;++j) ihash=(ihash^(uint32_t)iz[j])*16777619U;
 for(int j=0;j<m->rows;++j)out[j]=((float)iz[j]*m->s[j])*s;
}
static float keys[5][STEPS][32], vals[5][STEPS][32];
static float logits[512], ref_logits[STEPS][512];
static uint32_t ref_hash[STEPS];
static float x[64],u[64],q[64],k[32],v[32],ctx[64],pout[64],h[172],g[172],scores[STEPS];
static void rms(float *o,const float *a,const float *w){float s=0;for(int i=0;i<64;++i)s+=a[i]*a[i];s=1.0f/sq(s/64.0f+1e-5f);for(int i=0;i<64;++i)o[i]=(a[i]*s)*w[i];}
static void rope(float *a,int n,int pos){for(int i=0;i<n;i+=2){int j=(i%8)/2;float c=rope_c[pos*4+j],s=rope_s[pos*4+j],aa=a[i],bb=a[i+1];a[i]=aa*c-bb*s;a[i+1]=aa*s+bb*c;}}
static void forward(int token,int pos,int mode){
 for(int i=0;i<64;++i)x[i]=emb[token*64+i];
 for(int l=0;l<5;++l){
   const Mat *m=&mats[l*7];
   rms(u,x,rmsa+l*64); mv(q,m+0,u,mode);mv(k,m+1,u,mode);mv(v,m+2,u,mode);
   rope(q,64,pos);rope(k,32,pos);
   for(int j=0;j<32;++j){keys[l][pos][j]=k[j];vals[l][pos][j]=v[j];}
   for(int head=0;head<8;++head){int kh=(head/2)*8;float mx=-1e30f,sum=0;
     for(int t=0;t<=pos;++t){float a=0;for(int j=0;j<8;++j)a+=q[head*8+j]*keys[l][t][kh+j];a*=0.3535533905932738f;scores[t]=a;if(a>mx)mx=a;}
     for(int t=0;t<=pos;++t){scores[t]=ex(scores[t]-mx);sum+=scores[t];}
     for(int j=0;j<8;++j){float a=0;for(int t=0;t<=pos;++t)a+=(scores[t]/sum)*vals[l][t][kh+j];ctx[head*8+j]=a;}
   }
   mv(pout,m+3,ctx,mode);for(int j=0;j<64;++j)x[j]+=pout[j];
   rms(u,x,rmsf+l*64);mv(h,m+4,u,mode);mv(g,m+6,u,mode);
   for(int j=0;j<172;++j)h[j]=(h[j]/(1.0f+ex(-h[j])))*g[j];
   mv(pout,m+5,h,mode);for(int j=0;j<64;++j)x[j]+=pout[j];
 }
 rms(u,x,rmsfinal);mv(logits,&mats[35],u,mode);
}
static int argmax(const float *a){int j=0;for(int i=1;i<512;++i)if(a[i]>a[j])j=i;return j;}
int main(void){enable();
 for(int mode=0;mode<2;++mode){uint64_t sum=0,gsum=0;
   for(int pos=0;pos<STEPS;++pos){
     ihash=2166136261U;calls=0;gemv_cycles=0;uint64_t st=cycles();forward(tokens[pos],pos,mode);uint64_t elapsed=cycles()-st;
     sum+=elapsed;gsum+=gemv_cycles;
     float err=0,dot=0,aa=0,bb=0,maxerr=0;const float *ref=py_logits+pos*512;
     for(int i=0;i<512;++i){float z=logits[i],d=z-ref[i];if(!(z>-1e6f && z<1e6f))return 1;err+=d*d;dot+=z*ref[i];aa+=z*z;bb+=ref[i]*ref[i];if(ab(d)>maxerr)maxerr=ab(d);
       if(!mode)ref_logits[pos][i]=z;else if(z!=ref_logits[pos][i]){printf("E2E MODE MISMATCH pos=%d logit=%d\n",pos,i);return 1;}}
     if(!mode)ref_hash[pos]=ihash;else if(ref_hash[pos]!=ihash){printf("E2E INTEGER HASH MISMATCH pos=%d\n",pos);return 1;}
     float rmse=sq(err/512.0f),cos=dot/(sq(aa)*sq(bb));int pred=argmax(logits),expected=argmax(ref);
     printf("STORIES E2E mode=%d pos=%d token=%d pred=%d py_pred=%d rmse_x1000=%d cosine_x100000=%d maxerr_x1000=%d calls=%u hash=%08x cycles=%lu gemv=%lu\n",mode,pos,tokens[pos],pred,expected,(int)(rmse*1000),(int)(cos*100000),(int)(maxerr*1000),calls,(unsigned)ihash,(unsigned long)elapsed,(unsigned long)gemv_cycles);
     if(calls!=36 || !(rmse<=0.5f && cos>=0.995f) || pred!=expected){printf("E2E PYTHON REFERENCE FAIL\n");return 1;}
   }
   printf("STORIES E2E TOTAL mode=%d positions=%d cycles=%lu gemv=%lu\n",mode,STEPS,(unsigned long)sum,(unsigned long)gsum);
 }
 printf("STORIES FULL FORWARD ALL PASS positions=%d modes=2 matrices_per_position=36\n",STEPS);return 0;
}
'''

def make_data(m,ids,out):
    r=prep.Runner(m,'dense'); z=[r.forward(t,pos) for pos,t in enumerate(ids)]
    with out.open('w') as f:
        def arr(name,typ,values):
            vals=np.asarray(values).ravel(); f.write(f'static const {typ} {name}[{len(vals)}] __attribute__((aligned(16)))={{\n')
            fmt=(lambda v:float(np.float32(v)).hex()+'f') if typ=='float' else (lambda v:str(int(v)))
            for i in range(0,len(vals),24):f.write(','.join(fmt(x) for x in vals[i:i+24])+',\n')
            f.write('};\n')
        f.write(f'#define STEPS {len(ids)}\ntypedef struct {{int rows,k,rp,kp;const uint8_t *d,*t;const float *s;}} Mat;\n')
        for name in ('emb','rmsa','rmsf','rmsfinal'):arr(name,'float',m[name])
        freq=np.arange(len(ids),dtype=np.float32)[:,None]*np.power(np.float32(10000),-np.arange(0,8,2,dtype=np.float32)/8)[None,:]
        arr('rope_c','float',np.cos(freq));arr('rope_s','float',np.sin(freq));arr('tokens','int',ids);arr('py_logits','float',z)
        keys=[(n,l) for l in range(5) for n in ('wq','wk','wv','wo','w1','w2','w3')]+[('cls',0)]
        entries=[]
        for i,key in enumerate(keys):
            q,s,mask,rows,k=r.cache[key]; rp,kp=q.shape; d,t,_,_=prep.layouts(q,mask,False)
            # Independently check both layouts decode to identical matrix.
            dd=np.array(d,dtype=np.uint8).view(np.int8).reshape(rp//8,kp//8,8,8).transpose(0,2,1,3).reshape(rp,kp)
            tt=np.array(t,dtype=np.uint8).view(np.int8).reshape(rp//8,kp,8).transpose(0,2,1).reshape(rp,kp)
            assert np.array_equal(dd,q) and np.array_equal(tt,q)
            arr(f'd{i}','uint8_t',d);arr(f't{i}','uint8_t',t);arr(f's{i}','float',s);entries.append(f'{{{rows},{k},{rp},{kp},d{i},t{i},s{i}}}')
        f.write('static const Mat mats[36]={\n'+',\n'.join(entries)+'\n};\n')
    return [int(np.argmax(x)) for x in z]

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot');p.add_argument('--steps',type=int,default=2);a=p.parse_args();root=a.root.resolve();assert 1<=a.steps<=16
    base=root/'models/stories260K';model=base/'stories260K.bin';tok=base/'tok512.bin';m=prep.load_model(model);enc,_=prep.tokenizer(tok);ids=enc('Once upon a time');r=prep.Runner(m,'dense')
    for pos in range(a.steps):
        z=r.forward(ids[pos],pos)
        if pos+1==len(ids):ids.append(int(np.argmax(z)))
    ids=ids[:a.steps]; apps=root/'xs-env/nexus-am/apps';name=f'vdot-stories260k-e2e-{a.steps}';app=apps/name
    if app.exists():raise SystemExit(f'Refusing to overwrite {app}')
    src=(apps/'vdot-ffn-gemv-stage4/main.c').read_text();helpers='\n'.join(next(l for l in src.splitlines() if l.startswith(prefix)) for prefix in ('static uint64_t cycles(', 'static void enable(')); start=src.index('static __attribute__((noinline)) void rvvout(');end=src.index('static __attribute__((noinline)) void sparse10(',start)
    # Insert only the proven two kernels and cycle/enable helpers after target headers.
    code=C.replace('#include <klib.h>\n#include <stdint.h>\n#endif','#include <klib.h>\n#include <stdint.h>\n'+helpers+'\n'+src[start:end]+'\n#endif',1)
    with tempfile.TemporaryDirectory(dir=apps) as td:
        tmp=Path(td);pred=make_data(m,ids,tmp/'model_data.h');(tmp/'main.c').write_text(code)
        (tmp/'Makefile').write_text(f'NAME = {name}\nSRCS = main.c\nMARCH ?= rv64gcv_zba\nCFLAGS += -fno-tree-vectorize -fno-tree-slp-vectorize -ffp-contract=off -fno-fast-math\ninclude $(AM_HOME)/Makefile.app\n')
        subprocess.run(['gcc','-DHOST_TEST','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-fno-fast-math',str(tmp/'main.c'),'-lm','-o',str(tmp/'host-ref')],check=True)
        result=subprocess.run([str(tmp/'host-ref')],text=True,stdout=subprocess.PIPE);print(result.stdout,flush=True);result.check_returncode();(tmp/'host-reference.log').write_text(result.stdout)
        (tmp/'manifest.json').write_text(json.dumps({'model_sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'tokens':ids,'python_predictions':pred,'mode0':'rvvout','mode1':'denseacc','scope':'fixed token full forward including all 36 projections; tokenizer and sampling excluded'},indent=2)+'\n')
        app.mkdir();
        for fn in ('main.c','model_data.h','Makefile','host-reference.log','manifest.json'):(app/fn).write_bytes((tmp/fn).read_bytes())
    print('APP CREATED:',app)
if __name__=='__main__':main()
