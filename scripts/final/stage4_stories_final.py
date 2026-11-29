#!/usr/bin/env python3
"""Fair dense Stories260K benchmark: same quant reuse, both hardware modes."""
import argparse,json,subprocess,tempfile,shutil,re,hashlib
from pathlib import Path
import numpy as np
import stage4_stories_e2e as e2e
import stage4_stories_prepare as prep

def transform(src, rounds, promptlen, verify):
    def sub(old,new):
        nonlocal src
        if src.count(old)!=1: raise ValueError('Unexpected anchor: '+old[:100])
        src=src.replace(old,new,1)
    sub('static uint64_t gemv_cycles;\nstatic uint32_t ihash;\nstatic unsigned calls;', 'static float qscale;\nstatic int qk, qkp;\n'+('static uint32_t ihash;\nstatic unsigned calls;' if verify else ''))
    sub('static void mv(float *out,const Mat *m,const float *x,int mode){\n float mx=0;', 'static void mv_core(float *out,const Mat *m,const float *x,int mode,int reuse){\n if(!reuse || qk!=m->k || qkp!=m->kp){\n float mx=0;')
    sub(' for(int j=m->k;j<m->kp;++j)qa[j]=0;\n uint64_t t=cycles();', ' for(int j=m->k;j<m->kp;++j)qa[j]=0;\n qscale=s; qk=m->k; qkp=m->kp;\n }\n float s=qscale;')
    sub(' gemv_cycles+=cycles()-t; ++calls;\n for(int j=0;j<m->rp;++j) ihash=(ihash^(uint32_t)iz[j])*16777619U;', ' ++calls;\n for(int j=0;j<m->rp;++j) ihash=(ihash^(uint32_t)iz[j])*16777619U;' if verify else '')
    sub('static float keys[5][STEPS][32], vals[5][STEPS][32];', 'static void mv(float *out,const Mat *m,const float *x,int mode){mv_core(out,m,x,mode,0);}\nstatic float keys[5][STEPS][32], vals[5][STEPS][32];')
    sub('mv(q,m+0,u,mode);mv(k,m+1,u,mode);mv(v,m+2,u,mode);','mv(q,m+0,u,mode);mv_core(k,m+1,u,mode,1);mv_core(v,m+2,u,mode,1);')
    sub('mv(h,m+4,u,mode);mv(g,m+6,u,mode);','mv(h,m+4,u,mode);mv_core(g,m+6,u,mode,1);')
    if not verify: sub('static uint32_t ref_hash[STEPS];','')
    src=src[:src.index('int main(void){enable();')]
    src+=f'\n#define ROUNDS {rounds}\n#define PROMPTLEN {promptlen}\n'
    src+=r'''int main(void){enable();
 uint64_t results[2][ROUNDS];
 for(int round=0;round<ROUNDS;++round){
  for(int order=0;order<2;++order){int mode=order^(round&1);uint64_t sum=0;int pred=-1;
   for(int pos=0;pos<STEPS;++pos){
    int token=pos<PROMPTLEN?tokens[pos]:pred;
    if(token!=tokens[pos]){printf("TOKEN INPUT FAIL pos=%d\n",pos);return 1;}
    qk=qkp=0;
'''
    if verify: src+='    ihash=2166136261U;calls=0;\n'
    src+=r'''    uint64_t st=cycles();forward(token,pos,mode);pred=argmax(logits);uint64_t elapsed=cycles()-st;
    sum+=elapsed;
    const float *ref=py_logits+pos*512;float err=0,dot=0,aa=0,bb=0;
    for(int i=0;i<512;++i){float z=logits[i],d=z-ref[i];if(!(z>-1e6f && z<1e6f))return 1;
      err+=d*d;dot+=z*ref[i];aa+=z*z;bb+=ref[i]*ref[i];
      if(round==0 && order==0)ref_logits[pos][i]=z;
      else if(z!=ref_logits[pos][i]){printf("FINAL MODE MISMATCH round=%d mode=%d pos=%d logit=%d\n",round,mode,pos,i);return 1;}}
    float rmse=sq(err/512.0f),cos=dot/(sq(aa)*sq(bb));int expected=argmax(ref);
    if(!(rmse<=0.5f && cos>=0.995f) || pred!=expected){printf("FINAL PYTHON REFERENCE FAIL pos=%d pred=%d expected=%d\n",pos,pred,expected);return 1;}
'''
    if verify: src+=r'''    if(round==0 && order==0)ref_hash[pos]=ihash;else if(ref_hash[pos]!=ihash){printf("FINAL INTEGER HASH FAIL\n");return 1;}
    if(calls!=36){printf("FINAL CALL COUNT FAIL\n");return 1;}
    printf("FINAL HASH pos=%d mode=%d hash=%08x calls=%u\n",pos,mode,(unsigned)ihash,calls);
'''
    src+=r'''    printf("FINAL TOKEN round=%d mode=%d pos=%d token=%d pred=%d cycles=%lu\n",round,mode,pos,token,pred,(unsigned long)elapsed);
   }
   results[mode][round]=sum;
   printf("FINAL TOTAL round=%d mode=%d positions=%d cycles=%lu\n",round,mode,STEPS,(unsigned long)sum);
  }
 }
 for(int mode=0;mode<2;++mode){uint64_t sum=0;for(int r=0;r<ROUNDS;++r)sum+=results[mode][r];printf("FINAL MEAN mode=%d rounds=%d positions=%d cycles=%lu\n",mode,ROUNDS,STEPS,(unsigned long)(sum/ROUNDS));}
 printf("STORIES FINAL ALL PASS positions=%d modes=2 rounds=%d\n",STEPS,ROUNDS);return 0;
}
'''
    return src

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot');p.add_argument('--steps',type=int,default=6);p.add_argument('--rounds',type=int,default=2);p.add_argument('--verify',action='store_true');a=p.parse_args();assert 1<=a.steps<=16 and 1<=a.rounds<=8
    root=a.root.resolve();apps=root/'xs-env/nexus-am/apps';base=apps/'vdot-stories260k-e2e-2';model=root/'models/stories260K/stories260K.bin';tok=model.with_name('tok512.bin');m=prep.load_model(model);enc,dec=prep.tokenizer(tok);ids=enc('Once upon a time');promptlen=len(ids);r=prep.Runner(m,'dense')
    for pos in range(a.steps):
        z=r.forward(ids[pos],pos)
        if pos+1==len(ids):ids.append(int(np.argmax(z)))
    ids=ids[:a.steps];name=f'vdot-stories260k-final-{a.steps}-r{a.rounds}'+('-verify' if a.verify else '');out=apps/name
    if out.exists():raise SystemExit(f'Refusing to overwrite {out}')
    code=transform((base/'main.c').read_text(),a.rounds,promptlen,a.verify)
    mf,n=re.subn(r'^NAME\s*=.*$',f'NAME = {name}',(base/'Makefile').read_text(),flags=re.M);assert n==1
    with tempfile.TemporaryDirectory(dir=apps) as td:
        tmp=Path(td);pred=e2e.make_data(m,ids,tmp/'model_data.h');(tmp/'main.c').write_text(code);(tmp/'Makefile').write_text(mf)
        subprocess.run(['gcc','-DHOST_TEST','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-fno-fast-math',str(tmp/'main.c'),'-lm','-o',str(tmp/'host-ref')],check=True)
        rr=subprocess.run([str(tmp/'host-ref')],text=True,stdout=subprocess.PIPE);print(rr.stdout,flush=True);rr.check_returncode();(tmp/'host-reference.log').write_text(rr.stdout)
        (tmp/'manifest.json').write_text(json.dumps(dict(model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),tokens=ids,predictions=pred,prompt_length=promptlen,rounds=a.rounds,verify=a.verify,mode0='RVVOut + quant reuse',mode1='DenseACC + quant reuse',scope='forward + argmax; checks and printing outside measured region; hash only in verify build; alternating order; prompt then greedy decode; tokenizer excluded'),indent=2)+'\n')
        out.mkdir()
        for fn in ('main.c','model_data.h','Makefile','host-reference.log','manifest.json'):shutil.copy2(tmp/fn,out/fn)
    print('APP CREATED:',out)
if __name__=='__main__':main()
