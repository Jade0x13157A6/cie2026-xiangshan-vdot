"""Generate exact integer reference independently of RTL partitioning."""
from random import Random
import sys,collections
kind,n=map(int,sys.argv[1:3])
rng=Random(20261222)
m32=(1<<32)-1
count=collections.Counter()
def unpack(x,b):
    s=1<<(b-1)
    return [((x>>i)&(2*s-1)^s)-s for i in range(0,128,b)]
def pack(v,b=8):return sum((a&((1<<b)-1))<<(i*b) for i,a in enumerate(v))
def ref(m,x,w,o):
    if m>[3,4,5,7,7][kind]:return 1,0
    a,b=unpack(x,8),unpack(w,8)
    if m>=6:
        t=sum(v*z for v,z in zip(unpack(x,16),unpack(w,16)))
        return 0,(t+(o if m==7 else 0))%2**64
    if m in (1,3):
        v=[]
        for g in range(4):
            pick=[j for j in range(4) if (w>>(64+4*g+j))&1]
            if len(pick)!=2:return 1,0
            v.extend(a[g%2*4+j] for j in pick)
        sums=[sum(p*q for p,q in zip(v[i:i+4],b[i:i+4])) for i in (0,4)]
    elif m==4:sums=[sum(a[j]*b[i+j] for j in range(8)) for i in (0,8)]
    else:sums=[sum(a[i]*b[i] for i in range(16 if m==5 else 8))]
    return 0,pack([s+(o>>(i*32) if m in (2,3,4) else 0) for i,s in enumerate(sums)],32)
masks=(3,5,6,9,10,12)
def emit(m,x,w,o):
    er,y=ref(m,x,w,o)
    count['error' if er else 'mode'+str(m)]+=1
    slow=kind==4 and m>=6
    print(1,m,f'{x:x} {w:x} {o:x}',1,int(not slow),0 if slow else er,f'{y:x}')
    if slow:print(0,0,'0 0 0',0,1,er,f'{y:x}')
for bits,modes in [(8,range(6)),(16,(6,7))]:
    lim=1<<(bits-1)
    for a,b in [(0,0),(-lim,-lim),(-lim,lim-1),(lim-1,lim-1),(-1,1),(1,1)]:
        for old in [0,2**64-1,0x800000007fffffff,0x7fffffffffffffff,0x12345678ffffffff]:
            for m in modes:
                x=pack([a]*(128//bits),bits)
                w=pack([b]*(128//bits),bits)
                if m in (1,3):w=(w&((1<<64)-1))|(0xc953<<64)
                emit(m,x,w,old)
# Distinguish shared vs independent activation, and force carry out of word zero.
for m in (5,4,0,4,5):emit(m,pack([1]*8+[-2]*8),pack([1]*8+[3]*8),0x24681357ffffffff)
for i in range(n):
    m=i%[4,5,6,8,8][kind]
    x,w,o=(rng.getrandbits(128) for _ in range(3))
    if m in (1,3) and i%17:
        w=(w&~(65535<<64))|(pack([rng.choice(masks) for _ in range(4)],4)<<64)
    emit(m,x,w,o)
    if i%97==0:print('0 0 0 0 0 1 0 0 0')
print('seed=20261222 randomized=',n,'requests=',sum(count.values()),dict(count),file=sys.stderr)
