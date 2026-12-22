import sys,random
N=int(sys.argv[1])
r=random.Random(20261222+N)
for i in range(40):
    b=16 if i%2 else 8
    m=1<<(b-1)
    def vec(t):
        v=[]
        for j in range(N//b):
            v.append([0,-m,(m-1 if t else -m),m-1][i//2] if i<8 else r.randrange(-m,m))
        return v
    x,w=vec(False),vec(True)
    def fmt(a):return hex(sum((v%(2*m))<<(j*b) for j,v in enumerate(a)))[2:]
    print(i%2,fmt(x),fmt(w),hex(sum(p*q for p,q in zip(x,w))%2**64)[2:])
