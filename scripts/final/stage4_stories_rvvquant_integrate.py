#!/usr/bin/env python3
"""Integrate the proven RVV quantizer into both full-model kernels, without touching existing apps."""
import argparse, json, re, shutil, subprocess, tempfile
from pathlib import Path


def transform(src, quant_src):
    def sub(old,new):
        nonlocal src
        if src.count(old)!=1: raise ValueError('Unexpected anchor: '+old[:100])
        src=src.replace(old,new,1)
    a=quant_src.index('static __attribute__((noinline)) float quant_rvv(')
    b=quant_src.index('\nstatic uint32_t rng=',a)
    quant=quant_src[a:b].strip()
    quant=quant.replace('for(int j=k;j<kp;++j)out[j]=0;return s;', 'for(int j=k;j<kp;++j){out[j]=0;}\n return s;')
    sub('static int qround(float x)', '#ifdef HOST_TEST\nstatic int qround(float x)')
    sub('static int8_t qa[176]', '#else\n'+quant+'\n#endif\nstatic int8_t qa[176]')
    sub('static unsigned calls;', 'static unsigned calls,quant_calls;\nstatic float qscale;\nstatic int qk,qkp;')
    sub('static void mv(float *out,const Mat *m,const float *x,int mode){\n float mx=0;', 'static void mv_core(float *out,const Mat *m,const float *x,int mode,int reuse){\n if(!reuse || qk!=m->k || qkp!=m->kp){\n#ifdef HOST_TEST\n float mx=0;')
    sub(' for(int j=m->k;j<m->kp;++j)qa[j]=0;\n uint64_t t=cycles();', ''' for(int j=m->k;j<m->kp;++j)qa[j]=0;
 qscale=s;
#else
 qscale=quant_rvv(x,qa,m->k,m->kp);
#endif
 qk=m->k;qkp=m->kp;++quant_calls;
 }
 float s=qscale;
 uint64_t t=cycles();''')
    sub('static float keys[5][STEPS][32], vals[5][STEPS][32];', 'static void mv(float *out,const Mat *m,const float *x,int mode){mv_core(out,m,x,mode,0);}\nstatic float keys[5][STEPS][32], vals[5][STEPS][32];')
    sub('mv(q,m+0,u,mode);mv(k,m+1,u,mode);mv(v,m+2,u,mode);','mv(q,m+0,u,mode);mv_core(k,m+1,u,mode,1);mv_core(v,m+2,u,mode,1);')
    sub('mv(h,m+4,u,mode);mv(g,m+6,u,mode);','mv(h,m+4,u,mode);mv_core(g,m+6,u,mode,1);')
    sub('int main(void){enable();','''int main(void){enable();
#ifndef HOST_TEST
 asm volatile("csrwi frm,0":::"memory");
#endif''')
    sub('ihash=2166136261U;calls=0;gemv_cycles=0;', 'ihash=2166136261U;calls=0;gemv_cycles=0;quant_calls=0;qk=qkp=0;')
    sub('     if(calls!=36 ||', '''     printf("RVVQUANT INTEGRATED mode=%d pos=%d quant_calls=%u hash=%08x\\n",mode,pos,quant_calls,(unsigned)ihash);
#ifndef HOST_TEST
     const uint32_t expected_hash[2]={0xc70b85f3U,0x9a4d8c14U};
     if(ihash!=expected_hash[pos]){printf("PREVIOUS INTEGER HASH FAIL\\n");return 1;}
#endif
     if(quant_calls!=21 || calls!=36 ||''')
    sub('STORIES FULL FORWARD ALL PASS','STORIES RVVQUANT INTEGRATED ALL PASS')
    return src


def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot');a=p.parse_args()
    apps=a.root.resolve()/'xs-env/nexus-am/apps';base=apps/'vdot-stories260k-e2e-2';name='vdot-stories260k-rvvquant-e2e-2';out=apps/name
    if out.exists():raise SystemExit(f'Refusing to overwrite {out}')
    code=transform((base/'main.c').read_text(),(apps/'vdot-stories260k-rvvquant/main.c').read_text())
    assert re.search(r'^#define STEPS 2\s*$',(base/'model_data.h').read_text(),re.M)
    manifest=json.loads((base/'manifest.json').read_text());assert manifest['tokens']==[1,403], 'Expected verified two-token input'
    mf,n=re.subn(r'^NAME\s*=.*$',f'NAME = {name}',(base/'Makefile').read_text(),flags=re.M);assert n==1
    with tempfile.TemporaryDirectory(dir=apps) as td:
        tmp=Path(td);(tmp/'main.c').write_text(code);shutil.copy2(base/'model_data.h',tmp/'model_data.h');(tmp/'Makefile').write_text(mf)
        subprocess.run(['gcc','-DHOST_TEST','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-fno-fast-math',str(tmp/'main.c'),'-lm','-o',str(tmp/'host-ref')],check=True)
        r=subprocess.run([str(tmp/'host-ref')],text=True,stdout=subprocess.PIPE);print(r.stdout,flush=True);r.check_returncode();(tmp/'host-reference.log').write_text(r.stdout)
        manifest.update(mode0='RVVOut + RVV quantization reuse',mode1='DenseACC + RVV quantization reuse',scope='two fixed token positions; integer hash included in timing; host uses scalar quant fallback; target checks previous integer hashes; preliminary integration, not final performance benchmark')
        (tmp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');out.mkdir()
        for f in ('main.c','model_data.h','Makefile','manifest.json','host-reference.log'):shutil.copy2(tmp/f,out/f)
    print('APP CREATED:',out)
if __name__=='__main__':main()
