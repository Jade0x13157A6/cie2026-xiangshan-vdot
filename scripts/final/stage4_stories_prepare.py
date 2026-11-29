#!/usr/bin/env python3
"""Legacy llama2.c checkpoint host reference and real FFN GEMV app generator."""
import argparse, hashlib, json, math, struct, re
from pathlib import Path
import numpy as np

MASK32 = (1<<32)-1

def load_model(path):
    b=path.read_bytes()
    dim,hid,nl,nh,nkv,vocab,seq=struct.unpack_from('<7i',b)
    assert (dim,hid,nl,nh,nkv,vocab,seq)==(64,172,5,8,4,512,512), 'Unexpected Stories260K header'
    f=np.frombuffer(b,dtype='<f4',offset=28); pos=0; kv=dim*nkv//nh; hs=dim//nh
    def take(shape):
        nonlocal pos
        n=math.prod(shape); r=f[pos:pos+n].reshape(shape); pos+=n; return r
    m={'emb':take((vocab,dim)), 'rmsa':take((nl,dim)), 'wq':take((nl,dim,dim)), 'wk':take((nl,kv,dim)), 'wv':take((nl,kv,dim)), 'wo':take((nl,dim,dim)), 'rmsf':take((nl,dim)), 'w1':take((nl,hid,dim)), 'w2':take((nl,dim,hid)), 'w3':take((nl,hid,dim)), 'rmsfinal':take((dim,))}
    take((seq,hs//2)); take((seq,hs//2)) # legacy RoPE arrays, llama2.c computes RoPE on the fly
    assert pos==len(f), (pos,len(f)); m['cls']=m['emb']; return m

def tokenizer(path):
    b=path.read_bytes(); maxlen=struct.unpack_from('<i',b)[0]; p=4; tokens=[]; scores=[]
    for _ in range(512):
        score,n=struct.unpack_from('<fi',b,p); p+=8; assert 0<=n<=maxlen
        tokens.append(b[p:p+n]); scores.append(score); p+=n
    assert p==len(b)
    lookup={t:i for i,t in enumerate(tokens)}
    def encode(s):
        ids=[1]
        if s: ids.append(lookup[b' '])
        for ch in s:
            raw=ch.encode('utf-8'); ids.extend([lookup[raw]] if raw in lookup else [x+3 for x in raw])
        while True:
            best=None
            for j in range(len(ids)-1):
                i=lookup.get(tokens[ids[j]]+tokens[ids[j+1]])
                if i is not None and (best is None or scores[i]>best[0]): best=(scores[i],j,i)
            if best is None: break
            _,j,i=best; ids[j:j+2]=[i]
        return ids
    def decode(ids):
        out=b''; prev=1
        for t in ids:
            if t==1: prev=t; continue
            if t==2: break
            piece=tokens[t]
            if prev==1 and piece.startswith(b' '): piece=piece[1:]
            if re.fullmatch(rb'<0x[0-9A-Fa-f]{2}>',piece): piece=bytes([int(piece[3:5],16)])
            out+=piece; prev=t
        return out.decode('utf-8','replace')
    return encode,decode

def qact(x):
    scale=np.float32(max(float(np.max(np.abs(x)))/127,1e-12)); q=np.clip(np.rint(x/scale),-127,127).astype(np.int8); return q,scale

def quant(w,sparse):
    rows,k=w.shape; rp=(rows+7)//8*8; kp=(k+7)//8*8
    pad=np.zeros((rp,kp),np.float32); pad[:rows,:k]=w
    groups=pad.reshape(rp,kp//4,4)
    # Stable tie breaking. Explicit masks, even when a retained weight quantizes to zero.
    idx=np.argsort(-np.abs(groups),axis=-1,kind='stable')[...,:2]
    mask=np.zeros(groups.shape,bool); np.put_along_axis(mask,idx,True,axis=-1)
    if sparse: pad=np.where(mask.reshape(rp,kp),pad,0).astype(np.float32)
    scales=np.maximum(np.max(np.abs(pad),axis=1)/np.float32(127),np.float32(1e-12))
    q=np.clip(np.rint(pad/scales[:,None]),-127,127).astype(np.int8)
    return q,scales,mask,rows,k

def rms(x,w): return x/np.sqrt(np.mean(x*x,dtype=np.float32)+np.float32(1e-5))*w

def rotate(x,pos):
    # x: heads x head_size, adjacent even/odd pairs
    f=np.float32(pos)*np.power(np.float32(10000),-np.arange(0,x.shape[-1],2,dtype=np.float32)/x.shape[-1]); c=np.cos(f); s=np.sin(f)
    y=x.copy(); y[...,0::2]=x[...,0::2]*c-x[...,1::2]*s; y[...,1::2]=x[...,0::2]*s+x[...,1::2]*c; return y

class Runner:
    def __init__(self,m,mode):
        self.m=m; self.mode=mode; self.cache={}; self.capture={}; self.kv=np.zeros((2,5,512,4,8),np.float32)
        if mode!='fp32':
            for name in ('wq','wk','wv','wo','w1','w2','w3','cls'):
                for l,w in enumerate(m[name] if name!='cls' else [m[name]]): self.cache[name,l]=quant(w,mode=='sparse')
    def mv(self,name,l,x,pos):
        if self.mode=='fp32': return (self.m[name] if name=='cls' else self.m[name][l])@x
        q,sw,mask,rows,k=self.cache[name,l]; a,sa=qact(x); ap=np.zeros(q.shape[1],np.int8); ap[:k]=a
        z=q.astype(np.int32)@ap.astype(np.int32)
        if pos==0 and l==0 and name in ('w1','w2','w3'): self.capture[name]=(ap.copy(),q,mask,z,rows,k)
        return (z[:rows].astype(np.float32)*sw[:rows]*sa).astype(np.float32)
    def forward(self,t,pos):
        m=self.m; x=m['emb'][t].copy()
        for l in range(5):
            u=rms(x,m['rmsa'][l]); q=rotate(self.mv('wq',l,u,pos).reshape(8,8),pos); k=rotate(self.mv('wk',l,u,pos).reshape(4,8),pos); v=self.mv('wv',l,u,pos).reshape(4,8)
            self.kv[0,l,pos]=k; self.kv[1,l,pos]=v
            keys=np.repeat(self.kv[0,l,:pos+1],2,axis=1); vals=np.repeat(self.kv[1,l,:pos+1],2,axis=1)
            scores=np.einsum('hd,thd->ht',q,keys)/np.float32(math.sqrt(8)); att=np.exp(scores-scores.max(axis=1,keepdims=True)); att/=att.sum(axis=1,keepdims=True)
            ctx=np.einsum('ht,thd->hd',att,vals).reshape(64); x=x+self.mv('wo',l,ctx,pos)
            u=rms(x,m['rmsf'][l]); h=self.mv('w1',l,u,pos); h=(h/(1+np.exp(-np.clip(h,-80,80))))*self.mv('w3',l,u,pos); x=x+self.mv('w2',l,h,pos)
        return self.mv('cls',0,rms(x,m['rmsfinal']),pos)

def evaluate(m,encode,decode,prompt,steps,out):
    promptids=encode(prompt); assert len(promptids)<steps<=512
    runners={k:Runner(m,k) for k in ('fp32','dense','sparse')}; ids=[promptids[0]]; metrics={k:[] for k in ('dense','sparse')}; nll={k:[] for k in runners}
    for pos in range(steps):
        logits={k:r.forward(ids[-1],pos) for k,r in runners.items()}; assert all(np.isfinite(x).all() for x in logits.values()); ref=logits['fp32']; nxt=promptids[pos+1] if pos+1<len(promptids) else int(np.argmax(ref))
        for k,z in logits.items():
            v=z.astype(np.float64); mx=v.max(); nll[k].append(float(mx+np.log(np.exp(v-mx).sum())-v[nxt]))
            if k!='fp32': metrics[k].append((int(np.argmax(z)==np.argmax(ref)),float(np.mean((z-ref)**2)),float(np.dot(z,ref)/(np.linalg.norm(z)*np.linalg.norm(ref)+1e-20))))
        ids.append(nxt)
        if nxt==2: break
    report={'prompt':prompt,'fp32_token_ids':ids,'fp32_text':decode(ids),'teacher_forced_positions':len(ids)-1,'comparison':'single FP32-generated trace, not held-out perplexity'}
    for k,a in metrics.items():
        a=np.array(a); report[k]={'top1_agreement':float(a[:,0].mean()),'logit_rmse':float(np.sqrt(a[:,1].mean())),'mean_logit_cosine':float(a[:,2].mean()),'trace_nll':float(np.mean(nll[k]))}
    report['fp32_trace_nll']=float(np.mean(nll['fp32']))
    for k in ('dense','sparse'):
        # preserve first-position activations before independent rollout
        r=runners[k]; generated=[promptids[0]]; r.kv.fill(0)
        for pos in range(steps):
            z=r.forward(generated[-1],pos); nxt=promptids[pos+1] if pos+1<len(promptids) else int(np.argmax(z)); generated.append(nxt)
            if nxt==2: break
        report[k]['greedy_token_ids']=generated; report[k]['greedy_text']=decode(generated)
    (out/'quality.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n'); print(json.dumps(report,indent=2,ensure_ascii=False))
    return runners

def layouts(q,mask,sparse):
    rows,k=q.shape; d=[]; tr=[]; c=[]; al=[]
    for b in range(0,rows,8):
        tr.extend(q[b:b+8].T.ravel().view(np.uint8).tolist())
        for t in range(0,k,8):
            d.extend(q[b:b+8,t:t+8].ravel().view(np.uint8).tolist())
            if sparse:
                for pair in range(4):
                    rec=[0]*16
                    for g in range(4):
                        r=b+pair*2+g//2; j=t+(g%2)*4; sel=np.flatnonzero(mask[r,j//4]); assert len(sel)==2
                        for n,u in enumerate(sel): rec[2*g+n]=int(q[r,j+u])&255
                        rec[8+g//2]|=sum(1<<int(u) for u in sel)<<(4*(g%2))
                    c.extend(rec[:10]); al.extend(rec)
    return d,tr,c+[0]*16,al

def generate_app(root,out,runners):
    apps=root/'xs-env/nexus-am/apps'; src=(apps/'vdot-ffn-gemv-stage4/main.c').read_text(); app=apps/'vdot-stories260k-ffn'
    if app.exists(): raise SystemExit(f'Refusing to overwrite {app}')
    start=src.index('static __attribute__((noinline)) void rvvdot('); end=src.index('static __attribute__((noinline)) void run(',start); kernels=src[start:end]
    helpers='\n'.join(next(l for l in src.splitlines() if l.startswith(prefix)) for prefix in ('static uint64_t cycles(', 'static void enable('))
    arrays=[]; entries=[]
    def arr(name,typ,data):
        a=list(data); arrays.append(f'static const {typ} {name}[{len(a)}] __attribute__((aligned(16)))={{\n'+',\n'.join(','.join(str(int(x)) for x in a[i:i+32]) for i in range(0,len(a),32))+'\n};\n'); return name
    for mode in ('dense','sparse'):
        for name in ('w1','w3','w2'):
            a,q,mask,z,r,k=runners[mode].capture[name]; rp,kp=q.shape; d,tr,c,al=layouts(q,mask,mode=='sparse'); prefix=mode+'_'+name
            assert np.array_equal(q.astype(np.int32)@a.astype(np.int32),z)
            aa=arr(prefix+'_a','int8_t',a); zz=arr(prefix+'_ref','int32_t',z); dd=arr(prefix+'_d','uint8_t',d); tt=arr(prefix+'_t','uint8_t',tr)
            cc=arr(prefix+'_c','uint8_t',c) if mode=='sparse' else '0'; ll=arr(prefix+'_l','uint8_t',al) if mode=='sparse' else '0'
            entries.append(f'{{"{prefix}",{r},{k},{rp},{kp},{aa},{zz},{dd},{tt},{cc},{ll}}}')
    main=r'''
#include <klib.h>
#include <stdint.h>
'''+helpers+'\n'+kernels+'\n'+''.join(arrays)+r'''
typedef struct { const char *name; int rows,k,rp,kp; const int8_t *a; const int32_t *ref; const uint8_t *dense,*trans,*compact,*aligned; } Case;
static const Case cases[]={'''+',\n'.join(entries)+r'''};
static int32_t result[176] __attribute__((aligned(16)));
static const char *names[]={"rvvdot","rvvout","denseacc","sparse10","sparse16"};
static void run(const Case *c,int mode){
  for(int b=0;b<c->rp/8;++b){int32_t *d=result+b*8;
    switch(mode){
    case 0: rvvdot(c->a,c->dense+b*c->kp*8,d,c->kp/8); break;
    case 1: rvvout(c->a,c->trans+b*c->kp*8,d,c->kp); break;
    case 2: denseacc(c->a,c->dense+b*c->kp*8,d,c->kp/8); break;
    case 3: sparse10(c->a,c->compact+b*c->kp*5,d,c->kp/8); break;
    case 4: sparse16(c->a,c->aligned+b*c->kp*8,d,c->kp/8); break;
    }
  }
}
int main(void){
  enable(); int tests=0;
  for(unsigned i=0;i<sizeof(cases)/sizeof(cases[0]);++i){const Case *c=&cases[i];
    for(int m=0;m<(c->compact?5:3);++m){
      uint64_t st=cycles(); run(c,m); uint64_t en=cycles();
      for(int j=0;j<c->rp;++j) if(result[j]!=c->ref[j]){printf("STORIES FAIL case=%s mode=%s row=%d got=%d expected=%d\n",c->name,names[m],j,result[j],c->ref[j]);return 1;}
      printf("STORIES GEMV PASS case=%s mode=%s rows=%d k=%d padded=%dx%d cycles=%lu\n",c->name,names[m],c->rows,c->k,c->rp,c->kp,(unsigned long)(en-st));++tests;
    }
  }
  printf("STORIES REAL FFN ALL PASS cases=6 checks=%d\n",tests);return 0;
}
'''
    app.mkdir(); (app/'main.c').write_text(main); (app/'Makefile').write_text('NAME = vdot-stories260k-ffn\nSRCS = main.c\nMARCH ?= rv64gcv_zba\nCFLAGS += -fno-tree-vectorize -fno-tree-slp-vectorize\ninclude $(AM_HOME)/Makefile.app\n'); print('APP CREATED:',app)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--steps',type=int,default=32); p.add_argument('--prompt',default='Once upon a time'); p.add_argument('--create-app',action='store_true'); a=p.parse_args(); root=a.root.resolve(); base=root/'models/stories260K'; out=base/'stage4-int8'; out.mkdir(exist_ok=True)
    model=base/'stories260K.bin'; tok=base/'tok512.bin'; print('MODEL SHA256:',hashlib.sha256(model.read_bytes()).hexdigest()); print('TOKENIZER SHA256:',hashlib.sha256(tok.read_bytes()).hexdigest()); m=load_model(model); enc,dec=tokenizer(tok); print('PROMPT IDS:',enc(a.prompt)); runners=evaluate(m,enc,dec,a.prompt,a.steps,out)
    if a.create_app: generate_app(root,out,runners)
    print('HOST REFERENCE PASS; compare FP32 text against native llama2.c before target run')
if __name__=='__main__': main()
