"""Joint W1/W3 channel selection. Permute W2 columns offline, no runtime gather."""
import sys,json,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,'../../scripts/final')
import stage4_stories_compensate as c
b,s=c.base,c.sel
p=Path('../../../models/stories260K')
m=b.load_model(p/'stories260K.bin')
enc,dec=b.tokenizer(p/'tok512.bin')
pilot='pilot' in sys.argv
steps=32 if pilot else 64
screen=('Dan saw a yellow bus','A duck went to the lake','The baby was tired','She liked her new shoes','The sky was dark','A mouse ran away')
test=('One morning a dog woke up','Alice was very happy','It was a sunny day','A boy had a blue toy','My cat is very small','The little horse ran fast','A girl went outside','Tom heard a loud bang','There was a green frog','Mother made some soup')
assert len(set(c.CAL+screen+test))==len(c.CAL+screen+test)
print('numpy',np.__version__,'steps',steps,'pilot',pilot,flush=True)
dense={k:b.quant(s.weight(m,k),False) for k in s.KEYS}
samples=c.collect(m,dense,s.reference_traces(m,enc,c.CAL[:2] if pilot else c.CAL,steps))
sparse={}
order=[]
def dequant(t):
    q,sc,_,r,k=t
    return q[:r,:k].astype(float)*sc[:r,None]
for l in range(5):
    u,v=('w1',l),('w3',l)
    X=samples[u].T
    assert np.array_equal(X,samples[v].T)
    for k in [u,v]:
        sparse[k]=c.compensate(dense[k],samples[k],'hessian-refit',.01)[0]
    def gate(cache):
        h=dequant(cache[u])@X
        return h/(1+np.exp(-np.clip(h,-80,80)))*(dequant(cache[v])@X)
    error=(gate(sparse)-gate(dense))**2
    cost=error.mean(1)*(dequant(dense['w2',l])**2).sum(0)
    order.append(np.argsort(cost,kind='stable'))
def candidate(n):
    cache=dense.copy()
    for l,rank in enumerate(order):
        if layer is not None and layer!=l:continue
        perm=np.r_[rank[:n],np.sort(rank[n:]),np.arange(172,176)]
        for k in [('w1',l),('w3',l)]:
            a=[arr[perm].copy() for arr in dense[k][:3]]
            for j in range(3):a[j][:n]=sparse[k][j][perm[:n]]
            cache[k]=(*a,*dense[k][3:])
        w=dense['w2',l]
        cache['w2',l]=(w[0][:,perm].copy(),*w[1:])
    return cache
def pack(cache,n):
    # One layout per linear layer. Sparse pairs: 8 bytes of weights and 2 of masks.
    blobs=[]
    for name,l in s.KEYS:
        q,sc,mask,_,_=cache[name,l]
        r=n if (layer is None or layer==l) and name in ('w1','w3') else 0
        if r:
            bits=mask[:r].reshape(r//2,2,-1,8).transpose(0,2,1,3).reshape(-1,16)
            data=q[:r].reshape(r//2,2,-1,8).transpose(0,2,1,3).reshape(-1,16)
            rows=np.c_[data[bits].reshape(-1,8).view('u1'),np.packbits(bits,axis=1,bitorder='little')]
            restored=np.zeros_like(data)
            restored[np.unpackbits(rows[:,8:],axis=1,bitorder='little').astype(bool)]=rows[:,:8].copy().view('i1').ravel()
            assert np.array_equal(restored,data)
            blobs.append(rows.tobytes())
        blobs.extend([q[r:].reshape(-1,8,q.shape[1]//8,8).transpose(0,2,1,3).tobytes(),sc.astype('<f4').tobytes()])
    return b''.join(blobs)
def measure(tag,n,tr):
    cache=candidate(n)
    v=s.evaluate(m,cache,tr)
    blob=pack(cache,n)
    print(tag,n,len(blob),hashlib.sha256(blob).hexdigest(),json.dumps(v),flush=True)
    return v
layer=None
def ok(v,d):
    return v['top1']>=d['top1']-.01 and v['cosine']>=d['cosine']-.001 and v['trace_nll']<=d['trace_nll']+.02
if __name__=="__main__":
    tr=s.reference_traces(m,enc,screen[:1] if pilot else screen,steps)
    d=measure('screen',0,tr)
    best=0
    for n in ([8] if pilot else [8,16,24,32,48,64]):
        if ok(measure('screen',n,tr),d):best=n
    if pilot:sys.exit()
    print('frozen',best,flush=True)
    tr=s.reference_traces(m,enc,test,steps)
    dt=measure('test',0,tr)
    if best:
        mt=measure('test',best,tr)
        print('quality gate',ok(mt,dt))
    for n in sorted({0,best}):
        for prompt in test[:2]:
            print('greedy',n,json.dumps(s.greedy(m,candidate(n),enc,dec,prompt,128)))
