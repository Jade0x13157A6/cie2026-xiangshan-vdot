#!/usr/bin/env python3
"""Repeated fair benchmark from the already Difftest-verified RVV quantized E2E app."""
import argparse, hashlib, json, re, shutil, subprocess, tempfile
from pathlib import Path

MAIN = r'''
#define ROUNDS 3
static uint64_t results[2][ROUNDS];
int main(void){
 enable();
#ifndef HOST_TEST
 asm volatile("csrwi frm,0":::"memory");
#endif
 printf("RVVQUANT FINAL START positions=%d modes=2 rounds=%d\n",STEPS,ROUNDS);
 for(int round=0;round<ROUNDS;++round){
  for(int order=0;order<2;++order){
   int mode=order^(round&1);uint64_t sum=0;
   /* Rebuild the cache from position zero for each mode. */
   for(int pos=0;pos<STEPS;++pos){
    qk=qkp=0;
    uint64_t start=cycles();
    forward(tokens[pos],pos,mode);int pred=argmax(logits);
    uint64_t elapsed=cycles()-start;
    sum+=elapsed;
    const float *ref=py_logits+pos*512;float err=0,dot=0,aa=0,bb=0;
    for(int i=0;i<512;++i){
     float z=logits[i],d=z-ref[i];
     if(!(z>-1e6f && z<1e6f)){printf("RVVQUANT FINAL NONFINITE FAIL pos=%d logit=%d\n",pos,i);return 1;}
     err+=d*d;dot+=z*ref[i];aa+=z*z;bb+=ref[i]*ref[i];
     if(round==0 && order==0)ref_logits[pos][i]=z;
     else if(z!=ref_logits[pos][i]){printf("RVVQUANT FINAL LOGIT MISMATCH round=%d mode=%d pos=%d logit=%d\n",round,mode,pos,i);return 1;}
    }
    float rmse=sq(err/512.0f),cos=dot/(sq(aa)*sq(bb));int expected=argmax(ref);
    if(!(rmse<=0.5f && cos>=0.995f) || pred!=expected){printf("RVVQUANT FINAL REFERENCE FAIL round=%d mode=%d pos=%d pred=%d expected=%d\n",round,mode,pos,pred,expected);return 1;}
    printf("RVVQUANT FINAL TOKEN round=%d mode=%d pos=%d token=%d pred=%d py_pred=%d cycles=%lu\n",round,mode,pos,tokens[pos],pred,expected,(unsigned long)elapsed);
   }
   results[mode][round]=sum;
   printf("RVVQUANT FINAL TOTAL round=%d mode=%d positions=%d cycles=%lu\n",round,mode,STEPS,(unsigned long)sum);
  }
 }
 for(int mode=0;mode<2;++mode){
  uint64_t a[ROUNDS];for(int r=0;r<ROUNDS;++r)a[r]=results[mode][r];
  for(int i=0;i<ROUNDS;++i)for(int j=i+1;j<ROUNDS;++j)if(a[j]<a[i]){uint64_t t=a[i];a[i]=a[j];a[j]=t;}
  printf("RVVQUANT FINAL STATS mode=%d rounds=%d min=%lu median=%lu max=%lu\n",mode,ROUNDS,(unsigned long)a[0],(unsigned long)a[1],(unsigned long)a[2]);
 }
 printf("STORIES RVVQUANT FINAL ALL PASS positions=%d modes=2 rounds=%d\n",STEPS,ROUNDS);return 0;
}
'''

def transform(src):
    if src.count('int main(void){enable();') != 1 or 'qscale=quant_rvv(x,qa,m->k,m->kp);' not in src:
        raise ValueError('Not the expected RVVQUANT integrated source')
    src=src[:src.index('int main(void){enable();')]
    def sub(old,new=''):
        nonlocal src
        if src.count(old)!=1: raise ValueError('Unexpected source anchor: '+old)
        src=src.replace(old,new,1)
    sub('static uint64_t gemv_cycles;\nstatic uint32_t ihash;\nstatic unsigned calls,quant_calls;\n')
    sub('qk=m->k;qkp=m->kp;++quant_calls;', 'qk=m->k;qkp=m->kp;')
    sub(' uint64_t t=cycles();\n')
    sub(' gemv_cycles+=cycles()-t; ++calls;\n for(int j=0;j<m->rp;++j) ihash=(ihash^(uint32_t)iz[j])*16777619U;\n')
    sub('static uint32_t ref_hash[STEPS];\n')
    # ab is used only by the scalar host quantizer after removing max-error reporting.
    sub('static float ab(float x){return x<0?-x:x;}','''#ifdef HOST_TEST
static float ab(float x){return x<0?-x:x;}
#endif''')
    return src+MAIN

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot');a=p.parse_args()
    apps=a.root.resolve()/'xs-env/nexus-am/apps';base=apps/'vdot-stories260k-rvvquant-e2e-2';name='vdot-stories260k-rvvquant-final-2-r3';out=apps/name
    if out.exists():raise SystemExit(f'Refusing to overwrite {out}')
    code=transform((base/'main.c').read_text());header=base/'model_data.h'
    if not re.search(r'^#define STEPS 2\s*$',header.read_text(),re.M):raise ValueError('Expected 2 positions')
    manifest=json.loads((base/'manifest.json').read_text())
    if manifest['tokens']!=[1,403]:raise ValueError('Expected verified input [1,403]')
    mf,n=re.subn(r'^NAME\s*=.*$',f'NAME = {name}',(base/'Makefile').read_text(),flags=re.M);assert n==1
    with tempfile.TemporaryDirectory(dir=apps) as td:
        tmp=Path(td);(tmp/'main.c').write_text(code);shutil.copy2(header,tmp/'model_data.h');(tmp/'Makefile').write_text(mf)
        subprocess.run(['gcc','-DHOST_TEST','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-fno-fast-math',str(tmp/'main.c'),'-lm','-o',str(tmp/'host-ref')],check=True)
        r=subprocess.run([str(tmp/'host-ref')],text=True,stdout=subprocess.PIPE);print(r.stdout,flush=True);r.check_returncode();(tmp/'host-reference.log').write_text(r.stdout)
        manifest.update(rounds=3,execution_order=[[0,1],[1,0],[0,1]],warmup_rounds=0,source_app=base.name,source_main_sha256=hashlib.sha256((base/'main.c').read_bytes()).hexdigest(),model_data_sha256=hashlib.sha256(header.read_bytes()).hexdigest(),mode0='RVVOut + RVV quantization reuse',mode1='DenseACC + RVV quantization reuse',scope='fixed two positions; forward + argmax timed; hash, per-GEMV cycle reads and call counters removed; full logits cross-mode/round equality and NumPy reference check outside timing; native host scalar fallback; no warmup; cache not explicitly flushed')
        (tmp/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');out.mkdir()
        for f in ('main.c','model_data.h','Makefile','manifest.json','host-reference.log'):shutil.copy2(tmp/f,out/f)
    print('APP CREATED:',out)
if __name__=='__main__':main()
