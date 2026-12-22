"""Classify in block order. Preserve original token numbers with one byte per block."""
import os,sys,json,hashlib,tempfile
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
from pathlib import Path
sys.path.insert(0,'.')
import mixed as m
import numpy as np
key=('cls',0)
def setup():
    samples={key:[]}
    for _,_,ids,refs in m.s.reference_traces(m.m,m.enc,m.c.CAL[:2] if m.pilot else m.c.CAL,m.steps):
        runner=m.c.Collector(m.m,m.dense,samples)
        for pos in range(len(refs)):runner.forward(ids[pos],pos)
    x=np.stack(samples[key])
    sp=m.c.compensate(m.dense[key],x,'hessian-refit',.01)[0]
    target=m.dequant(m.dense[key])@x.T
    err=m.dequant(sp)@x.T-target
    # Prefer low distortion; protect likely tokens using calibration logit mass.
    z=np.exp(target-target.max(0))
    cost=(err**2*(1+512*z/z.sum(0))).mean(1)
    order=np.argsort(cost.reshape(64,8).mean(1),kind='stable')
    return sp,order
def candidate(n,sp,order):
    assert 0<=n<64
    use=order[:n]
    dense=m.dense[key]
    a=[t.copy() for t in dense[:3]]
    idx=(8*use[:,None]+np.arange(8)).ravel()
    for i in range(3):a[i][idx]=sp[i][idx]
    return {**m.dense,key:(*a,*dense[3:])}
def blob(cache,n,order):
    # Pack in compute order, leave scales in token order. No runtime gather of logits.
    q,sc,mask,_,_=cache[key]
    used=order[:n]
    perm=np.r_[used,np.sort(order[n:])].astype('u1')
    idx=(8*perm.astype(int)[:,None]+np.arange(8)).ravel()
    data=q[idx]
    t=m.b.layouts(data[:n*8],mask[idx[:n*8]],True)[2][:n*320] if n else []
    # layouts expects valid masks on every row. Only the prefix is sparse.
    dense=m.b.layouts(data[n*8:],mask[idx[n*8:]],False)[0]
    orig=m.pack(m.dense,0)
    assert orig.endswith(m.dense[key][1].astype('<f4').tobytes())
    z=orig[:-512*68]+bytes(t)+bytes(dense)+sc.astype('<f4').tobytes()+(perm.tobytes() if n else b'')
    assert len(z)==len(orig)-n*192+64*bool(n)
    return z
def evaluate(label,n,sp,order,tr):
    cache=candidate(n,sp,order)
    v=m.s.evaluate(m.m,cache,tr)
    z=blob(cache,n,order)
    print(label,n,'bytes',len(z),hashlib.sha256(z).hexdigest(),json.dumps({k:v[k] for k in ('positions','top1','cosine','trace_nll')}),flush=True)
    return v,z
if __name__=='__main__':
    sp,order=setup()
    if sys.argv[1]=='screen':
        pilot='pilot' in sys.argv
        tr=m.s.reference_traces(m.m,m.enc,m.screen[:1] if pilot else m.screen,m.steps)
        d,_=evaluate('screen',0,sp,order,tr)
        best=0
        for n in ([4] if pilot else [2,4,6,8,10,12,16,20,24,32,40,48]):
            v,z=evaluate('screen',n,sp,order,tr)
            if m.ok(v,d) and v['cosine']>=d['cosine']-.00075:best=n
        if not pilot and best:
            z=blob(candidate(best,sp,order),best,order)
            out=Path(tempfile.mkdtemp(prefix='r2freeze.',dir=Path('../../..').resolve()))
            (out/'model.bin').write_bytes(z)
            (out/'choice.json').write_text(json.dumps(dict(n=best,sha=hashlib.sha256(z).hexdigest(),order=order.tolist())))
            print('frozen',out,best,flush=True)
    else:
        freeze=Path(sys.argv[1])
        cfg=json.loads((freeze/'choice.json').read_text())
        n=cfg['n']
        assert order.tolist()==cfg['order']
        assert blob(candidate(n,sp,order),n,order)==(freeze/'model.bin').read_bytes()
        prompts=tuple(Path(sys.argv[2]).read_text().splitlines())
        assert len(set(m.c.CAL+m.screen+m.test+prompts))==len(m.c.CAL+m.screen+m.test+prompts)
        tr=m.s.reference_traces(m.m,m.enc,prompts,80)
        d,_=evaluate('holdout',0,sp,order,tr)
        v,z=evaluate('holdout',n,sp,order,tr)
        print('quality gate',m.ok(v,d))
