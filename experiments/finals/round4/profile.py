"""Attribute retirement intervals using validated first-slot PCs and fused packet lengths."""
from pathlib import Path
import collections,csv,re,sys,subprocess
r=Path('round4')
base=r/'logs'
elf=Path('../../../core-pilot.xVbMSo/build/pilot-riscv64-xs.elf')
sym=subprocess.check_output(['riscv64-unknown-elf-nm','-S',str(elf)],text=True)
functions={}
for a,n,t,name in re.findall(r'^(\w+) (\w+) ([tT]) (\S+)$',sym,re.M):
    for pc in range(int(a,16),int(a,16)+int(n,16),2):functions[pc]=name.split('.')[0]
START,END=0x80000ee0,0x8000116a
def profile(path,partial=False):
    mode=path.name
    pc=[int(z,16) for z in (base/(mode+'.pc')).read_text().splitlines()]
    pos=-1
    groups={}
    raw=(path/'packets.tsv').read_text()
    for line in raw[:raw.rfind('\n')].splitlines():
        c,j,addr,_,n,skip,_=line.split()
        group=groups.setdefault(int(c),[int(addr,16),0,[]])
        if int(skip):group[2].append(group[1])
        group[1]+=int(n)
    # First mcycle is the final skip at the end of the packet preceding 0x80000ee4.
    ticks=[];counts=[];prev=None;check=0
    for cycle,(addr,n,skips) in groups.items():
        if prev is None:
            if addr==pc[1]:
                ticks=[startclock];counts=[1];prev=startclock
            else:
                startclock=cycle;continue
        i=len(ticks)
        assert addr==pc[i],(cycle,i,hex(addr),hex(pc[i]),pc[i-3:i+3])
        check+=1
        ticks.extend([cycle]*n)
        counts.extend([n]*n)
        prev=cycle
        if len(ticks)>=len(pc):break
    print(mode,'verified boundaries',check,'steps',len(ticks),len(pc))
    if not partial:assert len(ticks)>=len(pc)
    return pc,ticks
mat=['Q','K','V','O','W1','W3','W2']*5+['classifier']
names=list(dict.fromkeys(mat))+['QK','softmax','value','KV_read','KV_append','quant','dequant','RMSNorm','RoPE','SwiGLU','residual','argmax','dispatch','other']
def labels(pc,mode):
    j=-1
    for p in pc:
        op=functions[p]
        if p==0x80000c10:j+=1
        if op==mode:label=mat[j]
        elif p in (0x8000083c,0x80000998,0x8000105e):label='KV_read'
        elif 0x80000fc4<=p<0x80000ffa:label='KV_append'
        elif 0x80001050<=p<0x8000106e:label='value'
        else:label={'qk8':'QK','soft':'softmax','value8':'value','quant_rvv':'quant','rms':'RMSNorm','rope':'RoPE','swiglu':'SwiGLU','mv_core':'dispatch','main':'other'}.get(op,op)
        assert label in names
        yield label
def summarize(path,partial=False):
    mode=path.name
    pc,ticks=profile(path,partial)
    body=(path/'run').read_text()
    stats=re.findall(r'pos=(\d+) token=(\d+) cycles=(\d+) ins=(\d+)',body)
    if not partial:assert len(stats)==2 and 'HIT GOOD TRAP' in body
    opcounts=collections.Counter()
    cvs=collections.Counter()
    total=0
    for pos in [0,1]:
        a=pc.index(START,pos);b=pc.index(END,a)
        if a>=len(ticks)-1:break
        end=min(b,len(ticks)-1)
        z=list(labels(pc[a:end],mode))
        cnt=collections.Counter(z)
        cy=collections.Counter()
        # Charge cycles elapsed before a retiring group to that group, divided over its instructions.
        k=a+1
        while k<end:
            j=k+1
            while j<end and ticks[j]==ticks[k]:j+=1
            delta=ticks[k]-ticks[k-1]
            for label in z[k-a:j-a]:cy[label]+=delta/(j-k)
            k=j
        cy[z[-1]]+=ticks[end]-ticks[end-1]
        nt=ticks[end]-ticks[a]
        assert abs(sum(cy.values())-nt)<.001 and sum(cnt.values())==end-a
        print('pos',pos,'steps',sum(cnt.values()),'retirement span',nt,'window',stats[pos] if pos<len(stats) else '-')
        if end==b:
            assert pc[a:b].count(0x80000c10)==36
            if not partial:
                assert int(stats[pos][1])==[403,407][pos]
                assert abs(int(stats[pos][2])-nt)<1000
        total+=nt;opcounts.update(cnt);cvs.update(cy)
        yield mode,pos,nt,cnt,cy
    yield mode,'sum',total,opcounts,cvs
if __name__=='__main__':
    root=Path(sys.argv[1])
    preview=len(sys.argv)==3 and sys.argv[2]=='preview'
    rows=[]
    for mode in ('u16','rv16'):
        path=root/mode
        if preview and not (path/'packets.tsv').exists():continue
        for m,p,nt,counts,cy in summarize(path,preview):
            for name in names:
                if p=='sum' and counts[name]:print(name,counts[name],round(cy[name]),round(100*cy[name]/nt,2))
                rows.append([m,p,name,counts[name],round(cy[name],3),round(100*cy[name]/nt,4),nt])
    if not preview:
        with (root/'profile.csv').open('x') as f:
            w=csv.writer(f);w.writerow('kernel position part instructions allocated_cycles percent retirement_span'.split());w.writerows(rows)
