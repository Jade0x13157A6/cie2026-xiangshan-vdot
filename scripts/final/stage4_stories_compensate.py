#!/usr/bin/env python3
"""Fixed-2:4 Hessian-aware mask selection and damped least-squares refit.
This is a local reconstruction approach inspired by second-order pruning,
not a reproduction of the sequential SparseGPT algorithm.
"""
import argparse, hashlib, json
from pathlib import Path
import numpy as np
import stage4_stories_prepare as base
import stage4_stories_selective as sel

CAL = sel.CAL_PROMPTS + (
    'A rabbit lived in a garden', 'Lucy found a little red ball',
    'Two friends went to school', 'Ben was afraid of the dark',
    'The little bird wanted to fly', 'Mia helped her mother',
    'A frog jumped into the water', 'Sam had a birthday party',
    'It was raining in the morning',
)
# New prompts: the previous independent set has already been inspected.
TEST = ('A little bear lost his hat', 'Emma saw a butterfly',
        'The puppy was hungry', 'Jack found a big tree',
        'Lily wanted to make a cake', 'A little fish swam in the river',
        'The children heard a strange noise', 'Grandpa gave her a present')
FF = tuple(k for k in sel.KEYS if k[0] in ('w1','w2','w3'))

class Collector(sel.TraceRunner):
    def __init__(self,m,cache,samples):
        super().__init__(m,cache); self.samples=samples
    def mv(self,name,l,x,pos):
        key=(name,l)
        if key in self.samples:
            a,s=base.qact(x)
            self.samples[key].append(a.astype(np.float64)*float(s))
        return super().mv(name,l,x,pos)

def collect(m,cache,traces):
    samples={k:[] for k in FF}
    for prompt,p,ids,refs in traces:
        r=Collector(m,cache,samples)
        for pos in range(len(refs)): r.forward(ids[pos],pos)
    return {k:np.stack(v) for k,v in samples.items()}

def compensate(dense,samples,method,damping):
    q,scale,_,rows,k=dense; rp,kp=q.shape
    assert samples.ndim==2 and samples.shape[1]==k
    # Use the deployed dense INT8 weight as the reconstruction target.
    w=q[:rows,:k].astype(np.float64)*scale[:rows,None]
    h=samples.T@samples/len(samples)
    assert np.isfinite(h).all()
    lam=max(float(np.trace(h)/k)*damping,1e-12)
    hd=h+lam*np.eye(k)
    if method=='wanda-refit': factor=np.sqrt(np.maximum(np.diag(h),0))
    elif method=='hessian-refit': factor=1/np.sqrt(np.diag(np.linalg.inv(hd)))
    else: raise ValueError(method)
    scores=(np.abs(w)*factor).reshape(rows,k//4,4)
    idx=np.argsort(-scores,axis=-1,kind='stable')[...,:2]
    keep=np.zeros_like(scores,dtype=bool); np.put_along_axis(keep,idx,True,axis=-1)
    mask=np.zeros((rp,kp//4,4),bool); mask[...,0:2]=True; mask[:rows,:k//4]=keep
    out=np.zeros((rp,kp),np.float64); before=np.zeros_like(w)
    for r in range(rows):
        yes=np.flatnonzero(keep[r].ravel()); no=np.flatnonzero(~keep[r].ravel())
        before[r,yes]=w[r,yes]
        # Minimize calibration output error plus ridge penalty on changes
        # to retained coefficients. Dropped coefficients are exactly zero.
        delta=np.linalg.solve(hd[np.ix_(yes,yes)],h[np.ix_(yes,no)]@w[r,no])
        out[r,yes]=w[r,yes]+delta
    sw=np.maximum(np.max(np.abs(out),axis=1)/127,1e-12).astype(np.float32)
    z=np.clip(np.rint(out/sw[:,None]),-127,127).astype(np.int8)
    assert np.all(mask.sum(axis=-1)==2) and not np.any(z[~mask.reshape(rp,kp)])
    assert not np.any(z[rows:]) and not np.any(z[:,k:])
    assert np.isfinite(sw).all()
    target=w@samples.T; denom=max(float(np.sum(target**2)),1e-30)
    reconstructed=z[:rows,:k].astype(np.float64)*sw[:rows,None]
    metrics={'samples':len(samples),'ridge':lam,
             'mask_only_nmse':float(np.sum((before@samples.T-target)**2)/denom),
             'refit_float_nmse':float(np.sum((out[:rows,:k]@samples.T-target)**2)/denom),
             'refit_int8_nmse':float(np.sum((reconstructed@samples.T-target)**2)/denom)}
    return (z,sw,mask,rows,k),metrics

def qualifies(v,d):
    return (v['top1']>=d['top1']-.10 and v['cosine']>=d['cosine']-.015
            and v['trace_nll']<=d['trace_nll']+.25)

def run(m,enc,dec,out,steps,damping):
    out.mkdir(parents=True,exist_ok=False)
    cal=sel.reference_traces(m,enc,CAL,steps)
    dense={k:base.quant(sel.weight(m,k),False) for k in sel.KEYS}
    dc=sel.evaluate(m,dense,cal)
    print('DENSE CAL',json.dumps(dc),flush=True)
    samples=collect(m,dense,cal)
    options={}; reconstruction={}; records=[]; seen={}
    best={'method':'dense','keys':[],'cal':dc,'storage':sel.storage(dense,[]),'pass':True}
    def cache(method,keys): return {**dense,**{k:options[method][k] for k in keys}} if keys else dense
    def rank(r): return (r['storage']['saved_bytes'],r['cal']['top1'],-r['cal']['trace_nll'],r['cal']['cosine'])
    def candidate(method,keys,label):
        nonlocal best
        keys=sorted(keys); sig=(method,tuple(keys))
        if sig in seen:return seen[sig]
        v=sel.evaluate(m,cache(method,keys),cal); r={'method':method,'name':label,'keys':keys,'cal':v,'storage':sel.storage(dense,keys),'pass':qualifies(v,dc)}
        records.append(r); seen[sig]=r
        print(f"{method:14} {label:22} matrices={len(keys):2} top1={v['top1']:.4f} cos={v['cosine']:.5f} NLL={v['trace_nll']:.4f} {'PASS' if r['pass'] else 'REJECT'}",flush=True)
        if r['pass'] and rank(r)>rank(best):best=r
        return r
    for method in ('wanda-refit','hessian-refit'):
        options[method]={}; reconstruction[method]={}
        for k in FF:
            options[method][k],stats=compensate(dense[k],samples[k],method,damping)
            reconstruction[method][f'{k[0]}_{k[1]}']=stats
            print(method,k,json.dumps(stats),flush=True)
        # Fixed candidate plans plus a ranked greedy search; no test leakage.
        candidate(method,FF,'all_ffn')
        for n in ('w1','w2','w3'):candidate(method,[k for k in FF if k[0]==n],n)
        for label,layers in [('first_two',(0,1)),('last_two',(3,4))]:candidate(method,[k for k in FF if k[1] in layers],label)
        singles=[candidate(method,[k],f'single_{k[0]}_L{k[1]}') for k in FF]
        feasible=[r for r in records if r['method']==method and r['pass']]
        chosen=set(max(feasible,key=rank)['keys']) if feasible else set()
        ordered=sorted(singles,key=lambda r:(r['cal']['trace_nll'],-r['cal']['top1'],-r['cal']['cosine']))
        for r in ordered:
            k=r['keys'][0]
            if k not in chosen and candidate(method,chosen|{k},f'add_{k[0]}_L{k[1]}')['pass']:chosen.add(k)
    # Selection is frozen before the fresh independent traces are evaluated.
    selected=cache(best['method'],best['keys']); test=sel.reference_traces(m,enc,TEST,steps)
    dt=sel.evaluate(m,dense,test); st=sel.evaluate(m,selected,test); ok=bool(best['keys']) and qualifies(st,dt)
    deploy=selected if ok else dense
    report={'scope':'FP32-generated continuation traces, not corpus PPL; calibration includes prompt positions for reconstruction, excludes them from quality scoring','damping':damping,'steps':steps,'cal_prompts':CAL,'test_prompts':TEST,'dense_cal':dc,'dense_test':dt,'selected':best,'selected_test':st,'independent_screen_pass':ok,'deployment':'mixed' if ok else 'dense','reconstruction':reconstruction,'candidates':records,'dense_text':[sel.greedy(m,dense,enc,dec,p,steps) for p in TEST],'selected_text':[sel.greedy(m,selected,enc,dec,p,steps) for p in TEST]}
    (out/'quality.json').write_text(json.dumps(report,indent=2)+'\n')
    summary={'method':best['method'],'sparse_keys':best['keys'],'storage':best['storage'],'dense_cal':{k:v for k,v in dc.items() if k!='per_prompt'},'selected_cal':{k:v for k,v in best['cal'].items() if k!='per_prompt'},'dense_test':{k:v for k,v in dt.items() if k!='per_prompt'},'selected_test':{k:v for k,v in st.items() if k!='per_prompt'},'independent_screen_pass':ok,'deployment':'mixed' if ok else 'dense','deployment_sparse_keys':best['keys'] if ok else []}
    (out/'selection.json').write_text(json.dumps(summary,indent=2)+'\n')
    def save(name,c): np.savez_compressed(out/name,**{f'{n}_{l}_{field}':a for (n,l),v in c.items() for field,a in zip(('q','scale','mask'),v[:3])})
    save('candidate-weights.npz',selected); save('deployment-weights.npz',deploy)
    print('FINAL:',json.dumps(summary,indent=2),flush=True)
    print('COMPENSATION SEARCH COMPLETE; deploy:',summary['deployment'],flush=True)
    return summary

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot');p.add_argument('--steps',type=int,default=48);p.add_argument('--damping',type=float,default=.01);a=p.parse_args()
    assert 24<=a.steps<=128 and 0<a.damping<=1
    d=a.root/'models/stories260K'; model=d/'stories260K.bin'; tok=d/'tok512.bin'
    print('MODEL SHA256:',hashlib.sha256(model.read_bytes()).hexdigest());print('TOKENIZER SHA256:',hashlib.sha256(tok.read_bytes()).hexdigest())
    m=base.load_model(model); enc,dec=base.tokenizer(tok)
    run(m,enc,dec,d/f'stage4-compensated-{a.steps}',a.steps,a.damping)
if __name__=='__main__':main()
