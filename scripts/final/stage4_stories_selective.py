#!/usr/bin/env python3
"""Host-only selective 2:4 pruning exploration, using the existing Stories260K reference.
Calibration and independent prompt probes are FP32-generated traces, not held-out corpus PPL.
"""
import argparse, json, math, sys
from pathlib import Path
import numpy as np
import stage4_stories_prepare as base

CAL_PROMPTS = ('Once upon a time', 'A little girl had a dog', 'One day, a boy went to the park')
TEST_PROMPTS = ('There was a small cat', 'Tom wanted to play', 'The sun was shining')
NAMES = ('wq','wk','wv','wo','w1','w2','w3','cls')
KEYS = [(n,l) for n in NAMES for l in range(1 if n=='cls' else 5)]

def weight(m,key):
    n,l=key
    return m[n] if n=='cls' else m[n][l]

def sparse_quant(w, rms=None):
    rows,k=w.shape; rp=(rows+7)//8*8; kp=(k+7)//8*8
    pad=np.zeros((rp,kp),np.float32); pad[:rows,:k]=w
    importance=np.abs(pad)
    if rms is not None:
        assert rms.shape==(k,)
        a=np.zeros(kp,np.float32); a[:k]=rms
        importance*=a[None,:]
    groups=importance.reshape(rp,kp//4,4)
    idx=np.argsort(-groups,axis=-1,kind='stable')[...,:2]
    mask=np.zeros(groups.shape,bool); np.put_along_axis(mask,idx,True,axis=-1)
    pad=np.where(mask.reshape(rp,kp),pad,0).astype(np.float32)
    scales=np.maximum(np.max(np.abs(pad),axis=1)/np.float32(127),np.float32(1e-12))
    q=np.clip(np.rint(pad/scales[:,None]),-127,127).astype(np.int8)
    return q,scales,mask,rows,k

class TraceRunner(base.Runner):
    def __init__(self,m,cache=None,stats=None):
        super().__init__(m,'fp32' if cache is None else 'dense') if cache is None else self.init_cached(m,cache)
        self.stats=stats
    def init_cached(self,m,cache):
        self.m=m; self.mode='dense'; self.cache=cache; self.capture={}; self.kv=np.zeros((2,5,512,4,8),np.float32)
    def mv(self,name,l,x,pos):
        if self.stats is not None:
            key=(name,l); v=x.astype(np.float64)**2
            if key not in self.stats: self.stats[key]=[np.zeros_like(v),0]
            self.stats[key][0]+=v; self.stats[key][1]+=1
        return super().mv(name,l,x,pos)

def reference_traces(m,enc,prompts,steps):
    traces=[]
    for prompt in prompts:
        p=enc(prompt); assert len(p)<steps, (prompt,p,steps)
        r=TraceRunner(m); ids=[p[0]]; logits=[]
        for pos in range(steps):
            z=r.forward(ids[-1],pos); assert np.isfinite(z).all(); logits.append(z.copy())
            ids.append(p[pos+1] if pos+1<len(p) else int(np.argmax(z)))
            if ids[-1]==2: break
        traces.append((prompt,p,ids,np.array(logits)))
    return traces

def nll(z,t):
    a=z.astype(np.float64); mx=a.max(); return float(mx+np.log(np.exp(a-mx).sum())-a[t])

def evaluate(m,cache,traces,stats=None):
    all_rows=[]; per=[]
    for prompt,p,ids,refs in traces:
        r=TraceRunner(m,cache,stats); rows=[]
        for pos,ref in enumerate(refs):
            z=r.forward(ids[pos],pos); assert np.isfinite(z).all()
            if pos+1<len(p): continue # no forced prompt tokens in quality score
            a=z.astype(np.float64); b=ref.astype(np.float64)
            rows.append([int(np.argmax(a)==np.argmax(b)),np.mean((a-b)**2),np.dot(a,b)/max(np.linalg.norm(a)*np.linalg.norm(b),1e-20),nll(a,ids[pos+1]),nll(b,ids[pos+1])])
        assert rows, prompt
        per.append({'prompt':prompt,'positions':len(rows),'top1':float(np.mean(np.array(rows)[:,0]))})
        all_rows.extend(rows)
    a=np.array(all_rows)
    return {'positions':len(a),'top1':float(a[:,0].mean()),'rmse':float(np.sqrt(a[:,1].mean())), 'cosine':float(a[:,2].mean()), 'trace_nll':float(a[:,3].mean()),'fp32_trace_nll':float(a[:,4].mean()),'nll_delta':float((a[:,3]-a[:,4]).mean()),'per_prompt':per}

def greedy(m,cache,enc,dec,prompt,steps):
    p=enc(prompt); r=TraceRunner(m,cache); ids=[p[0]]
    for pos in range(steps):
        z=r.forward(ids[-1],pos); ids.append(p[pos+1] if pos+1<len(p) else int(np.argmax(z)))
        if ids[-1]==2: break
    return {'prompt':prompt,'ids':ids,'text':dec(ids)}

def storage(dense,keys):
    # Compare one deployed packed INT8 weight copy per linear matrix, not embeddings or scales.
    total=sum(x[0].size for x in dense.values()); saved=sum(dense[k][0].size*3//8 for k in keys)
    return {'dense_padded_linear_weight_bytes':total,'compact_linear_weight_bytes':total-saved,'saved_bytes':saved,'saved_percent':100*saved/total,'sparse_matrices':len(keys)}

def run(m,enc,dec,out,steps):
    out.mkdir(parents=True,exist_ok=True)
    cal=reference_traces(m,enc,CAL_PROMPTS,steps); test=reference_traces(m,enc,TEST_PROMPTS,steps)
    dense={k:base.quant(weight(m,k),False) for k in KEYS}; stats={}
    dcal=evaluate(m,dense,cal,stats); dtest=evaluate(m,dense,test)
    assert set(stats)==set(KEYS)
    options={method:{k:sparse_quant(weight(m,k),None if method=='magnitude' else np.sqrt(stats[k][0]/stats[k][1]).astype(np.float32)) for k in KEYS} for method in ('magnitude','wanda')}
    # Screening thresholds relative to dense INT8 quality on calibration traces, not guarantees.
    threshold={'top1_min':max(0,dcal['top1']-.10),'cosine_min':dcal['cosine']-.015,'nll_delta_max':dcal['nll_delta']+.25}
    def qualifies(v): return v['top1']>=threshold['top1_min'] and v['cosine']>=threshold['cosine_min'] and v['nll_delta']<=threshold['nll_delta_max']
    print('DENSE CAL:',json.dumps(dcal),flush=True); print('CAL SCREEN:',threshold,flush=True)
    # Keep attention and tied classifier dense in all candidate deployments.
    ff=[k for k in KEYS if k[0] in ('w1','w2','w3')]
    plans={'ffn_all':ff,**{n:[k for k in ff if k[0]==n] for n in ('w1','w2','w3')},'ffn_last_two':[k for k in ff if k[1]>=3], 'ffn_first_two':[k for k in ff if k[1]<2]}
    records=[]; seen={}; best={'method':'dense','keys':[],'cal':dcal,'storage':storage(dense,[]),'pass':True}
    def cache_for(method,keys): return {**dense,**{k:options[method][k] for k in keys}} if keys else dense
    def candidate(method,keys,label):
        nonlocal best
        keys=sorted(keys); sig=(method,tuple(keys))
        if sig in seen: return seen[sig]
        v=evaluate(m,cache_for(method,keys),cal); st=storage(dense,keys)
        rec={'name':label,'method':method,'keys':keys,'cal':v,'storage':st,'pass':qualifies(v)}; records.append(rec); seen[sig]=rec
        print(f"{method:9} {label:25} top1={v['top1']:.3f} cos={v['cosine']:.4f} dNLL={v['nll_delta']:.3f} save={st['saved_percent']:.2f}% {'PASS' if rec['pass'] else 'REJECT'}",flush=True)
        if rec['pass'] and (st['saved_bytes'],v['top1'],-v['nll_delta'])>(best['storage']['saved_bytes'],best['cal']['top1'],-best['cal']['nll_delta']): best=rec
        return rec
    for method in options:
        for label,keys in plans.items(): candidate(method,keys,label)
    # Greedily add FFN matrices in descending size, starting from the best feasible plan for each method.
    for method in options:
        feasible=[r for r in records if r['method']==method and r['pass']]
        seed=max(feasible,key=lambda r:(r['storage']['saved_bytes'],r['cal']['top1'],-r['cal']['nll_delta'])) if feasible else {'keys':[]}
        chosen=set(seed['keys'])
        for k in sorted(ff,key=lambda k:(-dense[k][0].size,k)):
            if k in chosen: continue
            r=candidate(method,chosen|{k},f'add_{k[0]}_L{k[1]}')
            if r['pass']: chosen.add(k)
    selected=cache_for(best['method'],best['keys']); finaltest=evaluate(m,selected,test)
    # Never use the independent prompts to choose a different pruning mask here.
    testpass=finaltest['top1']>=max(0,dtest['top1']-.10) and finaltest['cosine']>=dtest['cosine']-.015 and finaltest['nll_delta']<=dtest['nll_delta']+.25
    report={'scope':'FP32-generated prompt traces; not corpus perplexity; padding included, scales/embeddings/guards excluded from storage estimate; tied classifier counted as a linear weight copy','steps':steps,'cal_prompts':CAL_PROMPTS,'independent_prompts':TEST_PROMPTS,'threshold':threshold,'dense_cal':dcal,'dense_test':dtest,'selected':best,'selected_test':finaltest,'independent_screen_pass':bool(testpass),'dense_text':[greedy(m,dense,enc,dec,p,steps) for p in TEST_PROMPTS],'selected_text':[greedy(m,selected,enc,dec,p,steps) for p in TEST_PROMPTS],'candidates':records}
    (out/'selective-quality.json').write_text(json.dumps(report,indent=2)+'\n')
    # Export all per-matrix mask decisions, even for a failed independent screen (explicit status).
    (out/'selection.json').write_text(json.dumps({'method':best['method'],'sparse_keys':best['keys'],'independent_screen_pass':bool(testpass),'steps':steps},indent=2)+'\n')
    np.savez_compressed(out/'selected-weights.npz',**{f'{n}_{l}_{field}':a for (n,l),v in selected.items() for field,a in zip(('q','scale','mask'),v[:3])})
    print('SELECTED:',json.dumps({k:v for k,v in report.items() if k!='candidates'},indent=2),flush=True)
    print('SELECTIVE HOST SCREEN COMPLETE; sparse deployment candidate:',bool(best['keys']) and testpass,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--steps',type=int,default=32); a=p.parse_args(); assert 16<=a.steps<=128
    modeldir=a.root/'models/stories260K'; m=base.load_model(modeldir/'stories260K.bin'); enc,dec=base.tokenizer(modeldir/'tok512.bin'); run(m,enc,dec,modeldir/'stage4-selective',a.steps)
