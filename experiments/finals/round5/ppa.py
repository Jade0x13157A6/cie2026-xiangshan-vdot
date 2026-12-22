"""Reconcile mapped cell areas from all seven matched runs with the actual Liberty file."""
from pathlib import Path
import hashlib,gzip,sys,re,csv,collections
pkg=Path(__file__).resolve().parent
designs='original dense_csa sparse stage3 stage4 fixed pair'.split()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(out,name,head,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(head.split());writer.writerows(rows)
def group(name):
    for k in ['DFF','MUX','XOR','XNOR','INV','CLKBUF','BUF','AOI','OAI','NAND','NOR','OR','AND']:
        if name.startswith(k):return k
    return 'other'
def report(lib,out):
    out.mkdir(exist_ok=True)
    libhash=digest(lib)
    assert libhash in (pkg/'pdk.sha').read_text()
    areas={n:float(a) for n,a in re.findall(r'(?ms)^\s*cell\s*\((\w+)\)\s*\{.*?^\s*area\s*:\s*([\d.]+)',lib.read_text())}
    stats=[];hist={};cfg=set()
    for name in designs:
        d=pkg/'evidence/map'/name
        def read(f):
            p=d/f
            return p.read_text() if p.exists() else gzip.open(str(p)+'.gz','rt').read()
        inp=read('inputs.txt')
        assert libhash in inp and digest(pkg/'artifacts/rtl'/(name+'.v')) in inp,name
        script=read(name+'.ys')
        tcl=read(name+'.sta.tcl')
        assert (pkg/'constraints.tcl').read_text().strip() in tcl
        cfg.add((tuple(inp.splitlines()[:2]),inp.splitlines()[4].split()[0],re.sub(r'/[^"\s]+','PATH',script).split('write_verilog')[0].strip()))
        log=read(name+'-map.log')
        sta=read(name+'-sta.log')
        n=int(re.findall(r'(?m)^\s*(\d+)\s+[\d.E+]+\s+cells\s*$',log)[-1])
        area=float(re.findall(r"Chip area for module .*?:\s*([.\d]+)",log)[-1])
        cells={cell:int(count) for count,cell in re.findall(r'(?m)^\s*(\d+)\s+[\d.E+]+\s+(\w+_X\d+)\s*$',log.split(' cells\n')[-1])}
        assert sum(cells.values())==n,(name,n,sum(cells.values()))
        assert abs(sum(areas[k]*v for k,v in cells.items())-area)<.001
        hist[name]=cells
        ff=sum(v for k,v in cells.items() if k.startswith('DFF'))
        seq=sum(areas[k]*v for k,v in cells.items() if k.startswith('DFF'))
        slack=float(re.search('worst slack max ([-.0-9]+)',sta)[1])
        dot=re.findall(r'([-.0-9]+)\s+slack \(',sta.partition('VDOT RESULT REGISTER PATHS')[2])
        stats.append([name,n,ff,area,round(seq,3),round(area-seq,3),slack,round(10-slack,4),min(map(float,dot)) if dot else ''])
    assert len(cfg)==1,cfg
    print('Matched tool and script signatures',cfg)
    save(out,'mapped','design cells dff total_um2 seq_um2 comb_um2 setup_ns period_minus_slack_ns dot_slack_ns',stats)
    keys=sorted(set.union(*(set(v) for v in hist.values())))
    save(out,'hist','cell um2 '+' '.join(designs),[[k,areas[k],*[hist[v].get(k,0) for v in designs]] for k in keys])
    delta=collections.defaultdict(float)
    for k in keys:delta[group(k)]+=areas[k]*(hist['pair'].get(k,0)-hist['fixed'].get(k,0))
    save(out,'delta','group delta_um2',[[k,round(v,3)] for k,v in sorted(delta.items(),key=lambda x:-x[1])])
    power=(pkg/'evidence/power128.log').read_text()
    for v in ('fixed','pair'):assert digest(pkg/'artifacts/net'/(v+'.sta.v')) in power
    rows=[]
    for line in power.splitlines():
        if 'pJ/task' not in line:continue
        task,variant=line.split()[:2]
        cycles,coverage,internal,switching,leak,total,energy=map(float,re.findall(r'=([.0-9]+)',line))
        assert coverage==100 and abs(total*10*cycles/128-energy)<.0001
        rows.append([task,variant.strip(':'),int(cycles),internal,switching,round(internal+switching,6),leak,total,energy])
    assert len(rows)==6
    save(out,'power','task design cycles internal_mW switching_mW dynamic_mW leakage_mW average_mW pJ_per_task',rows)
if __name__=='__main__':report(Path(sys.argv[1]),Path(sys.argv[2]))
