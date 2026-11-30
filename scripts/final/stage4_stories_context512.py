#!/usr/bin/env python3
"""Full 512-position Stories260K context stress, no RTL changes.
Fixed real-text token inputs, sequential forward passes, no preloaded KV cache.
Uses previously Difftest-validated integrated application and independent NumPy reference.
"""
import argparse
import hashlib
import json
import re
import shutil
import struct
import subprocess
import tempfile
from pathlib import Path
import numpy as np
import stage4_stories_prepare as prep
import stage4_stories_e2e as e2e

TEXT = """Once upon a time, a little girl named Lily lived in a small house near the woods. One morning she found a little bird under a tree. The bird could not fly, so Lily took it home and gave it some water. Her mother helped her make a soft bed for the bird. Every day Lily went to see the bird and sang a song. At last the bird grew strong and flew away. Lily was sad, but her mother told her that the bird was happy to be free.
A boy named Tom liked to play with his red ball in the park. One day his ball rolled down a hill and into a bush. He looked and looked but could not find it. A small dog came running and found the ball. Tom thanked the dog and they played together until the sun went down. When he went home he told his father about his new friend.
On a sunny day, Anna and her brother went to visit their grandmother. They helped her pick apples in the garden and made a cake. The cake smelled very good. After lunch they sat by the window and watched the rain. Their grandmother told them a story about a boat that sailed across a big lake. Anna wanted to see the lake one day, and her brother said he would go with her.
Sam had a blue toy car that he loved very much. He took it to school to show his friends. When he saw a little boy crying, Sam shared his toy. They built a road out of blocks and drove the car all around the room. The teacher smiled when she saw them playing together. Sam learned that sharing made his day more fun.
There was a small cat who lived on a farm. The cat liked to sleep in the warm sun and watch the ducks swim in the pond. One evening a little duck got lost. The cat walked beside the duck until it found its mother. The farmer gave the cat a bowl of milk. The cat was glad that all the ducks were safe.
"""

MAIN = r'''
#ifndef HOST_TEST
#include "host_expected.h"
#endif
static uint64_t segments[5], segment_gemv[5];
static const int limits[5]={16,64,128,256,512};
int main(void){
 enable();
#ifndef HOST_TEST
 asm volatile("csrwi frm,0":::"memory");
#endif
 unsigned python_top1=0, hash_matches=0, host_top1=0;
 uint64_t total=0,gsum=0;float worst_rmse=0.0f,min_cos=1.0f;
 int seg=0;
 printf("STORIES CONTEXT START positions=%d mode=DenseACC input=fixed_text kv=sequential\n",STEPS);
 for(int pos=0;pos<STEPS;++pos){
   ihash=2166136261U;calls=0;quant_calls=0;qk=qkp=0;gemv_cycles=0;
   uint64_t start=cycles();forward(tokens[pos],pos,1);int pred=argmax(logits);uint64_t elapsed=cycles()-start;
   total+=elapsed;gsum+=gemv_cycles;segments[seg]+=elapsed;segment_gemv[seg]+=gemv_cycles;
   const float *ref=py_logits+pos*512;float err=0,dot=0,aa=0,bb=0,maxerr=0;
   for(int i=0;i<512;++i){
     float z=logits[i],d=z-ref[i];
     if(!(z>-1e6f && z<1e6f)){printf("CONTEXT NONFINITE FAIL pos=%d logit=%d\n",pos,i);return 1;}
     err+=d*d;dot+=z*ref[i];aa+=z*z;bb+=ref[i]*ref[i];if(ab(d)>maxerr)maxerr=ab(d);
   }
   float rmse=sq(err/512.0f),cos=dot/(sq(aa)*sq(bb));int py_pred=argmax(ref);
   if(rmse>worst_rmse)worst_rmse=rmse;
   if(cos<min_cos)min_cos=cos;
   if(pred==py_pred)++python_top1;
   if(calls!=36 || quant_calls!=21 || !(rmse<=0.5f && cos>=0.995f)){
     printf("CONTEXT NUMERIC FAIL pos=%d calls=%u quant_calls=%u rmse_x1000=%d cosine_x100000=%d\n",pos,calls,quant_calls,(int)(rmse*1000),(int)(cos*100000));return 1;
   }
#ifdef HOST_TEST
   ++hash_matches;++host_top1;
#else
   if(ihash==host_hash[pos])++hash_matches;
   else printf("CONTEXT HASH MISMATCH pos=%d got=%08x expected=%08x\n",pos,(unsigned)ihash,(unsigned)host_hash[pos]);
   if(pred==host_pred[pos])++host_top1;
   else printf("CONTEXT HOST TOP1 MISMATCH pos=%d got=%d expected=%d\n",pos,pred,host_pred[pos]);
#endif
   printf("CONTEXT POSITION PASS pos=%d context=%d input=%d pred=%d py_pred=%d hash=%08x cycles=%lu gemv=%lu rmse_x1000=%d cosine_x100000=%d\n",pos,pos+1,tokens[pos],pred,py_pred,(unsigned)ihash,(unsigned long)elapsed,(unsigned long)gemv_cycles,(int)(rmse*1000),(int)(cos*100000));
   if(pos+1==limits[seg] || pos+1==STEPS){
     int first=seg?limits[seg-1]:0;int n=pos+1-first;
     printf("CONTEXT CHECKPOINT length=%d positions=%d segment_cycles=%lu mean_cycles=%lu segment_gemv=%lu cumulative_cycles=%lu python_top1=%u host_hash_matches=%u host_top1=%u\n",pos+1,n,(unsigned long)segments[seg],(unsigned long)(segments[seg]/(unsigned)n),(unsigned long)segment_gemv[seg],(unsigned long)total,python_top1,hash_matches,host_top1);
     ++seg;
   }
 }
 printf("CONTEXT TOTAL positions=%d cycles=%lu gemv=%lu python_top1=%u/%d host_hash_matches=%u/%d host_top1=%u/%d worst_rmse_x1000=%d min_cosine_x100000=%d\n",STEPS,(unsigned long)total,(unsigned long)gsum,python_top1,STEPS,hash_matches,STEPS,host_top1,STEPS,(int)(worst_rmse*1000),(int)(min_cos*100000));
 if(hash_matches!=STEPS || host_top1!=STEPS){printf("CONTEXT EXACT HOST REFERENCE FAIL\n");return 1;}
 printf("STORIES CONTEXT ALL PASS positions=%d matrices_per_position=36 quant_calls_per_position=21\n",STEPS);
 return 0;
}
'''

def transform(src):
    anchor='int main(void){enable();'
    if src.count(anchor)!=1: raise ValueError('Unexpected integrated main anchor')
    src=src[:src.index(anchor)]
    for old,new in [('static float logits[512], ref_logits[STEPS][512];','static float logits[512];'),('static uint32_t ref_hash[STEPS];','')]:
        if src.count(old)!=1: raise ValueError('Missing expected source: '+old)
        src=src.replace(old,new,1)
    for expected in ('keys[5][STEPS][32]', 'vals[5][STEPS][32]', 'scores[STEPS]', 'quant_rvv(', 'qk=qkp'):
        # qk=qkp is reset in the replacement main, not in helper code.
        if expected!='qk=qkp' and expected not in src: raise ValueError('Missing source feature: '+expected)
    return src+MAIN

def make_ids(enc,steps):
    # Repeating coherent story paragraphs supplies enough deterministic, non-EOS input.
    text=TEXT
    ids=enc(text)
    while len(ids)<steps:
        text+='\n'+TEXT
        ids=enc(text)
    ids=[int(t) for t in ids[:steps]]
    if len(ids)!=steps or any(not 0<=t<512 or t==2 for t in ids):
        raise ValueError('Invalid fixed input sequence')
    return ids,text

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot')
    p.add_argument('--positions',type=int,default=512,choices=(16,64,128,256,512))
    a=p.parse_args(); root=a.root.resolve(); apps=root/'xs-env/nexus-am/apps'
    base=apps/'vdot-stories260k-rvvquant-e2e-2'
    model=root/'models/stories260K/stories260K.bin'; tok=model.with_name('tok512.bin')
    name=f'vdot-stories260k-context-{a.positions}';out=apps/name
    if out.exists():raise SystemExit(f'Refusing to overwrite {out}')
    if not (base/'main.c').is_file():raise SystemExit(f'Missing integrated source: {base}')
    m=prep.load_model(model); enc,dec=prep.tokenizer(tok);ids,text=make_ids(enc,a.positions)
    assert struct.unpack_from('<7i',model.read_bytes())[6]>=a.positions
    code=transform((base/'main.c').read_text());mf,n=re.subn(r'^NAME\s*=.*$',f'NAME = {name}',(base/'Makefile').read_text(),flags=re.M)
    if n!=1:raise ValueError('Unexpected Makefile NAME')
    print(f'Preparing {len(ids)} sequential NumPy reference positions...',flush=True)
    with tempfile.TemporaryDirectory(dir=apps) as td:
        tmp=Path(td); preds=e2e.make_data(m,ids,tmp/'model_data.h')
        (tmp/'main.c').write_text(code);(tmp/'Makefile').write_text(mf)
        print('Compiling and executing native scalar reference...',flush=True)
        subprocess.run(['gcc','-DHOST_TEST','-O2','-Wall','-Wextra','-Werror','-ffp-contract=off','-fno-fast-math',str(tmp/'main.c'),'-lm','-o',str(tmp/'host-ref')],check=True)
        r=subprocess.run([str(tmp/'host-ref')],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        (tmp/'host-reference.log').write_text(r.stdout)
        for line in r.stdout.splitlines():
            if 'CHECKPOINT' in line or 'TOTAL' in line or 'ALL PASS' in line or 'FAIL' in line: print(line,flush=True)
        r.check_returncode()
        matches=re.findall(r'^CONTEXT POSITION PASS pos=(\d+) context=\d+ input=\d+ pred=(\d+) py_pred=(\d+) hash=([0-9a-fA-F]{8}) ',r.stdout,re.M)
        if len(matches)!=a.positions or [int(x[0]) for x in matches]!=list(range(a.positions)) or [int(x[2]) for x in matches]!=preds or f'STORIES CONTEXT ALL PASS positions={a.positions} ' not in r.stdout:
            raise RuntimeError('Incomplete native reference')
        host_preds=[int(x[1]) for x in matches];hashes=[int(x[3],16) for x in matches]
        (tmp/'host_expected.h').write_text('/* Native C reference, host scalar quantizer. */\nstatic const uint32_t host_hash[STEPS]={\n'+','.join(f'0x{x:08x}U' for x in hashes)+'\n};\nstatic const int host_pred[STEPS]={\n'+','.join(map(str,host_preds))+'\n};\n')
        (tmp/'fixed-input.txt').write_text(text)
        (tmp/'manifest.json').write_text(json.dumps(dict(model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(),tokenizer_sha256=hashlib.sha256(tok.read_bytes()).hexdigest(),base_source_sha256=hashlib.sha256((base/'main.c').read_bytes()).hexdigest(),positions=a.positions,context_capacity=512,inputs=ids,python_predictions=preds,host_predictions=host_preds,host_python_top1_agreement=sum(x==y for x,y in zip(host_preds,preds)),mode='DenseACC + RVV dynamic quantization reuse',scope='fixed text token inputs; every position computed sequentially on target, no prefilled KV cache; not autonomous generation; reference checks outside forward timing, integer hash inside timing; per-position logit RMSE<=0.5 and cosine>=0.995; exact host integer hash and prediction required for final PASS; Python top1 separately reported',kv_cache_bytes=2*5*a.positions*32*4),indent=2)+'\n')
        out.mkdir()
        for fn in ('main.c','model_data.h','Makefile','host_expected.h','manifest.json','host-reference.log','fixed-input.txt'):shutil.copy2(tmp/fn,out/fn)
    print('APP CREATED:',out,flush=True)
if __name__=='__main__':main()
