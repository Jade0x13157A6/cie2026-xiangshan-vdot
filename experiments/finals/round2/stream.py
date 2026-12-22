"""Matched mapped-combinational streams. Feedback at each 10 ns boundary, no scheduler model."""
import random,tempfile,sys,subprocess,re,shutil,os
from pathlib import Path
from inputs import host,run as archive
sys.path.insert(0,'../../scripts/final')
from stage4_workload_energy import pack,normalize_vcd,NUM
src=archive('wide')
out=Path(tempfile.mkdtemp(prefix='r2stream.',dir=Path('../../..').resolve()))
print(out,flush=True)
lib=Path('../../results/stage4/final-ppa-matched/gate-pilot/cells.functional.v').resolve()
sta=os.getenv('STA_BIN') or shutil.which('sta') or '/nix/store/3w50bq2pdjvn3sapk4j221phjhdmbcnd-opensta/bin/sta'
N=int(sys.argv[1])
def group(mode,top):
    # Work unit: two dense or four sparse rows, K=16. Equal task inputs across all designs.
    rng=random.Random(20261220)
    sparse=mode==3
    rows=4 if sparse else 2
    acc=[rng.getrandbits(32) for i in range(rows)]
    for task in range(N+2):
        a=[rng.randrange(-128,128) for _ in range(16)]
        w=[[rng.randrange(-128,128) for _ in range(8 if sparse else 16)] for j in range(rows)]
        masks=[[rng.choice([3,5,6,9,10,12]) for _ in range(4)] for j in range(rows)]
        wide=top in ('pair8','single16')
        k=8 if sparse else dict(pair4=4,csa_current=8,pair8=8,single16=16)[top]
        nr=(4 if wide else 2) if sparse else (2 if top in ('pair4','pair8') else 1)
        for t in range(0,16,k):
            for r in range(0,rows,nr):
                x=pack(a[t:t+k],8)
                old=pack(acc[r:r+nr],32)
                ws=[];ms=[]
                for j in range(r,r+nr):
                    if sparse:
                        m=masks[j][t//4:t//4+2]
                        u=[a[t+4*g+b] for g in range(2) for b in range(4) if m[g]>>b&1]
                        v=w[j][t//2:t//2+4]
                        ms+=m
                    else:u=a[t:t+k];v=w[j][t:t+k]
                    ws+=v
                    acc[j]=(acc[j]+sum(p*q for p,q in zip(u,v)))&0xffffffff
                weight=pack(ws,8)
                if wide:x|=pack(ms,4)<<64
                else:weight|=pack(ms,4)<<64
                yield task,r,nr,x,weight,old,pack(acc[r:r+nr],32)
def run(d,name,cmd):
    with (d/(name+'.log')).open('w') as f:
        subprocess.run(cmd,cwd=d,stdout=f,stderr=subprocess.STDOUT,check=True)
    return (d/(name+'.log')).read_text()
for mode in (1,3):
    for top in ['csa_current','pair4','pair8','single16']:
        d=out/(top+str(mode));d.mkdir()
        w=128 if top in ('pair8','single16') else 64
        body=[f'''\u0060timescale 1ns/1ps
module tb;
reg [1:0] mode;
reg [{w-1}:0] a,oldvd;
reg [{127 if w==128 else 79}:0] w;
wire [{w-1}:0] result;
wire invalid;
reg [127:0] bank;
{top} dut(mode,a,w,oldvd,result,invalid);
initial begin
mode={mode}; bank=0;''']
        cycles=0
        for t,r,n,x,y,z,ans in group(mode,top):
            if t==2 and not cycles:body+=['$dumpfile("raw.vcd"); $dumpvars(0,dut);']
            if t>=2:cycles+=1
            if t==0 and r==0 and len(body)==1:
                rng=random.Random(20261220)
                bank=pack([rng.getrandbits(32) for _ in range(4 if mode==3 else 2)],32)
                body+=[f"bank=128'h{bank:x};"]
            body+=[f"#1; a=128'h{x:x}; w=128'h{y:x}; oldvd=bank[{r*32}+:{n*32}];",
                f"#8; if(invalid!==0 || oldvd!==128'h{z:x} || result!==128'h{ans:x}) $fatal(1,\"stream mismatch\");",
                f"bank[{r*32}+:{n*32}]=result; #1;"]
        body+=['$dumpoff; $display("PASS"); $finish; end endmodule']
        (d/'tb.sv').write_text('\n'.join(body))
        run(d,'compile',['iverilog','-g2012','-s','tb','-o','sim',str(lib),str(src/(top+'.sta.v')),'tb.sv'])
        assert 'PASS' in run(d,'sim',['vvp','sim'])
        duration=normalize_vcd(d/'raw.vcd',d/'activity.vcd',cycles*10000)
        tcl=(src/(top+'-all.tcl')).read_text().split('check_setup')[0]
        (d/'power.tcl').write_text(tcl+'read_vcd -scope tb/dut activity.vcd\nreport_activity_annotation\nreport_power -digits 9\nexit\n')
        s=run(d,'power',[sta,'-exit','power.tcl'])
        assert re.search(r'(?im)^\s*unannotated\s+0\s*$',s) and re.search(r'(?im)^\s*vcd\s+[1-9]',s)
        row=re.search(r'(?m)^\s*Total\s+('+NUM+r')\s+('+NUM+r')\s+('+NUM+r')\s+('+NUM+r')',s)
        assert row
        a,b,c,p=map(float,row.groups())
        print(top,mode,'tasks',N,'cycles',cycles,'dynamic_mW',1000*(a+b),'leak_mW',1000*c,'pJ/group',duration*p/N,flush=True)
