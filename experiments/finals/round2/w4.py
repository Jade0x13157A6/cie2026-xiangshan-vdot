"""A8W4 screening only. No independent holdout reuse, no deployment claim."""
import os,sys,json
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
sys.path.insert(0,'.')
import mixed as m
import numpy as np
tr=m.s.reference_traces(m.m,m.enc,m.screen[:1] if m.pilot else m.screen,m.steps)
def w4(key):
    q,s,mask,rows,k=m.dense[key]
    orig=m.s.weight(m.m,key)
    w=np.zeros(q.shape,np.float32)
    w[:rows,:k]=orig
    scale=np.maximum(abs(w).max(1)/7,1.e-12).astype(np.float32)
    data=np.clip(np.rint(w/scale[:,None]),-7,7).astype(np.int8)
    # Pack paired rows, so a single int8 activation vector feeds two nibble dots.
    paired=(data[::2].view('u1')&15)|(data[1::2].view('u1')<<4)
    for i in [0,1]:
        nibble=((paired>>(4*i))&15).astype(np.int8)
        assert np.array_equal((nibble^8)-8,data[i::2])
    return (data,scale,mask,rows,k),paired.size
d=m.s.evaluate(m.m,m.dense,tr)
def summarize(v):return {k:v[k] for k in ('positions','top1','cosine','trace_nll')}
print('dense',summarize(d),flush=True)
for names in [('cls',),('w1','w3'),('w2',),('wq','wk','wv','wo'),m.s.NAMES]:
    cache=m.dense.copy()
    saving=0
    for key in m.dense:
        if key[0] in names:
            cache[key],n=w4(key)
            saving+=n
    v=m.s.evaluate(m.m,cache,tr)
    print(names,saving,summarize(v),'gate',m.ok(v,d),flush=True)
    if m.pilot:break
