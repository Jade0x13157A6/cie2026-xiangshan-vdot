#!/usr/bin/env python3
"""A/B DenseACC activation reuse, from a verified full-forward application."""
import argparse, json, shutil, subprocess, tempfile, re
from pathlib import Path

def transform(src):
    def sub(old,new):
        nonlocal src
        if src.count(old)!=1: raise ValueError(f'Expected exactly one anchor: {old[:100]}')
        src=src.replace(old,new,1)
    # Target only: remove unused RVV kernel, keep existing denseacc unchanged.
    if 'static __attribute__((noinline)) void rvvout(' in src:
        a=src.index('static __attribute__((noinline)) void rvvout(')
        b=src.index('static __attribute__((noinline)) void denseacc(',a)
        src=src[:a]+src[b:]
    sub('static unsigned calls;', '''static unsigned calls, quant_calls;
static uint64_t quant_cycles, dequant_cycles, hash_cycles, rms_cycles, attn_cycles, act_cycles;
static float qscale;
static int qk, qkp;
#ifndef STORIES_PROFILE
#define STORIES_PROFILE 1
#endif
static inline uint64_t stamp(void){return STORIES_PROFILE ? cycles() : 0;}
static inline void account(uint64_t *dst,uint64_t t){if(STORIES_PROFILE) *dst+=cycles()-t;}''')
    sub('static void mv(float *out,const Mat *m,const float *x,int mode){\n float mx=0;','''static void mv_core(float *out,const Mat *m,const float *x,int reuse){
 if(!reuse || qk!=m->k || qkp!=m->kp){
 uint64_t qt=stamp();
 float mx=0;''')
    sub(' for(int j=m->k;j<m->kp;++j)qa[j]=0;\n uint64_t t=cycles();',''' for(int j=m->k;j<m->kp;++j)qa[j]=0;
 qscale=s; qk=m->k; qkp=m->kp; ++quant_calls;
 account(&quant_cycles,qt);
 }
 float s=qscale;
 uint64_t t=cycles();''')
    sub('const uint8_t *w=(mode?m->d:m->t)+b*m->kp*8;','const uint8_t *w=m->d+b*m->kp*8;')
    sub('int off=mode?((j/8)*64+r*8+j%8):(j*8+r);','int off=(j/8)*64+r*8+j%8;')
    sub('if(mode) denseacc(qa,w,iz+b*8,m->kp/8); else rvvout(qa,w,iz+b*8,m->kp);','denseacc(qa,w,iz+b*8,m->kp/8);')
    sub(' for(int j=0;j<m->rp;++j) ihash=(ihash^(uint32_t)iz[j])*16777619U;\n for(int j=0;j<m->rows;++j)out[j]=((float)iz[j]*m->s[j])*s;\n}', ''' uint64_t ht=stamp();
 for(int j=0;j<m->rp;++j) ihash=(ihash^(uint32_t)iz[j])*16777619U;
 account(&hash_cycles,ht);
 uint64_t dt=stamp();
 for(int j=0;j<m->rows;++j)out[j]=((float)iz[j]*m->s[j])*s;
 account(&dequant_cycles,dt);
}
static void mv(float *out,const Mat *m,const float *x,int mode){(void)mode;mv_core(out,m,x,0);}''')
    sub('static void rms(float *o,const float *a,const float *w){float s=0;', 'static void rms(float *o,const float *a,const float *w){uint64_t rt=stamp();float s=0;')
    sub('o[i]=(a[i]*s)*w[i];}', 'o[i]=(a[i]*s)*w[i];account(&rms_cycles,rt);}')
    sub('mv(q,m+0,u,mode);mv(k,m+1,u,mode);mv(v,m+2,u,mode);','mv(q,m+0,u,mode);mv_core(k,m+1,u,mode);mv_core(v,m+2,u,mode);')
    sub('   rope(q,64,pos);rope(k,32,pos);','   uint64_t at=stamp();rope(q,64,pos);rope(k,32,pos);')
    sub('   mv(pout,m+3,ctx,mode);','   account(&attn_cycles,at);\n   mv(pout,m+3,ctx,mode);')
    sub('mv(h,m+4,u,mode);mv(g,m+6,u,mode);','mv(h,m+4,u,mode);mv_core(g,m+6,u,mode);')
    sub('   for(int j=0;j<172;++j)h[j]=(h[j]/(1.0f+ex(-h[j])))*g[j];','   uint64_t ct=stamp();\n   for(int j=0;j<172;++j)h[j]=(h[j]/(1.0f+ex(-h[j])))*g[j];\n   account(&act_cycles,ct);')
    sub('ihash=2166136261U;calls=0;gemv_cycles=0;', '''ihash=2166136261U;calls=0;gemv_cycles=0;quant_calls=0;qk=qkp=0;
     quant_cycles=dequant_cycles=hash_cycles=rms_cycles=attn_cycles=act_cycles=0;''')
    sub('     if(calls!=36 ||', '''     printf("STORIES PROFILE mode=%d pos=%d enabled=%d quant_calls=%u quant=%lu dequant=%lu hash=%lu rms=%lu attention=%lu swiglu=%lu\\n",mode,pos,STORIES_PROFILE,quant_calls,(unsigned long)quant_cycles,(unsigned long)dequant_cycles,(unsigned long)hash_cycles,(unsigned long)rms_cycles,(unsigned long)attn_cycles,(unsigned long)act_cycles);
     if(quant_calls!=(mode?21U:36U)){printf("QUANT REUSE COUNT FAIL\\n");return 1;}
     if(calls!=36 ||''')
    sub('STORIES FULL FORWARD ALL PASS positions=%d modes=2 matrices_per_position=36','STORIES QUANT REUSE ALL PASS positions=%d modes=2 matrices_per_position=36')
    return src

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot');p.add_argument('--steps',type=int,default=2);p.add_argument('--no-profile',action='store_true');a=p.parse_args()
    apps=a.root.resolve()/'xs-env/nexus-am/apps';base=apps/f'vdot-stories260k-e2e-{a.steps}';name=f'vdot-stories260k-reuse-{a.steps}'+('-plain' if a.no_profile else '');out=apps/name
    if out.exists():raise SystemExit(f'Refusing to overwrite {out}')
    code=transform((base/'main.c').read_text()); mf=(base/'Makefile').read_text(); mf,n=re.subn(r'^NAME\s*=.*$',f'NAME = {name}',mf,flags=re.M);assert n==1
    mf=mf.replace('include $(AM_HOME)/Makefile.app',f'CFLAGS += -DSTORIES_PROFILE={int(not a.no_profile)}\ninclude $(AM_HOME)/Makefile.app')
    with tempfile.TemporaryDirectory(dir=apps) as td:
        tmp=Path(td);(tmp/'main.c').write_text(code);shutil.copy2(base/'model_data.h',tmp/'model_data.h');(tmp/'Makefile').write_text(mf)
        subprocess.run(['gcc','-DHOST_TEST',f'-DSTORIES_PROFILE={int(not a.no_profile)}','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-fno-fast-math',str(tmp/'main.c'),'-lm','-o',str(tmp/'host-ref')],check=True)
        r=subprocess.run([str(tmp/'host-ref')],text=True,stdout=subprocess.PIPE);print(r.stdout,flush=True);r.check_returncode();(tmp/'host-reference.log').write_text(r.stdout)
        manifest=json.loads((base/'manifest.json').read_text());manifest.update(mode0='denseacc original quant per matrix',mode1='denseacc reuse QKV and W1/W3 input quant',profile=not a.no_profile,scope='A/B same dense weights, fixed tokens, validation hash included in measured forward')
        (tmp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');out.mkdir()
        for f in ('main.c','model_data.h','Makefile','manifest.json','host-reference.log'):shutil.copy2(tmp/f,out/f)
    print('APP CREATED:',out)
if __name__=='__main__':main()
