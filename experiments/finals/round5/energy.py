#!/usr/bin/env python3
"""Gate-level, zero-delay VIAluFix synthetic chained accumulation energy estimate."""
import argparse, json, os, random, re, shutil, subprocess
from pathlib import Path
M32=(1<<32)-1; M128=(1<<128)-1
NUM=r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'
def pack(xs,w): return sum((x&((1<<w)-1))<<(i*w) for i,x in enumerate(xs))
def tasks(kind,n,warm):
    rng=random.Random(20261128)
    lanes=1 if kind=='dense' else 2
    acc=[rng.getrandbits(32) for _ in range(lanes)]
    for _ in range(n+warm):
        a=[rng.randrange(-128,128) for _ in range(8)]
        w=[rng.randrange(-128,128) for _ in range(8)]
        masks=rng.choices([3,5,6,9,10,12],k=4)
        if kind=='dense': d=[sum(x*y for x,y in zip(a,w))]; wp=pack(w,8)
        else:
            g=[sum(a[(i%2)*4+j]*w[2*i+k] for k,j in enumerate(j for j in range(4) if masks[i]>>j&1)) for i in range(4)]
            d=[g[0]+g[1],g[2]+g[3]]; wp=pack(w,8)|(pack(masks,4)<<64)
        old=pack(acc,32); acc=[(x+y)&M32 for x,y in zip(acc,d)]
        yield pack(a,8),wp,old,pack(d,32),pack(acc,32)
def instructions(version,kind,n,warm):
    if kind=='sparse':
        for a,w,old,d,ans in tasks(kind,n,warm):
            yield (122,0,8,a,w,old,ans,2)
        return
    rng=random.Random(20261222)
    acc=[0x7ffffff0,0x80000010]
    for i in range(n+warm):
        a=[rng.randrange(-128,128) for _ in range(8)]
        w=[rng.randrange(-128,128) for _ in range(16)]
        if i%16==4:a=[-128]*8;w=[-128]*8+[127]*8
        prev=acc.copy()
        acc=[(prev[j]+sum(x*y for x,y in zip(a,w[j*8:j*8+8])))&M32 for j in (0,1)]
        if version=='pair':
            yield (124,0,8,pack(a,8),pack(w,8),pack(prev,32),pack(acc,32),2)
        else:
            for j in (0,1):
                yield (123,0,8,pack(a,8),pack(w[8*j:8*j+8],8),prev[j],acc[j],1)
def make_tb(m,version,kind,n,warm):
    ports=m['ports']; inp={k:len(v['bits']) for k,v in ports.items() if v['direction']=='input'}; outs={k:len(v['bits']) for k,v in ports.items() if v['direction']=='output'}
    required=['io_out_bits_res_data','io_out_bits_ctrl_exceptionVec_2','io_out_valid','io_in_ready','io_out_bits_ctrl_pdest']
    assert all(k in outs for k in required)
    def decl(t,k,w): return f'{t} '+(f'[{w-1}:0] ' if w>1 else '')+k+';'
    lines=['`timescale 1ns/1ps','module tb;',*[decl('reg',k,w) for k,w in inp.items()],*[decl('wire',k,w) for k,w in outs.items()], 'VIAluFix dut (\n'+',\n'.join(f'  .{k}({k})' for k in ports)+'\n);','integer count=0;', 'initial begin']
    def put(k,v):
        assert k in inp,k
        assert 0<=v<1<<inp[k],(k,v)
        lines.append(f'  {k} = {inp[k]}\'h{v:x};')
    for k in inp: put(k,0)
    lines+=['  reset=1; io_out_ready=1;','  repeat(3) begin #5 clock=1; #5 clock=0; end','  reset=0;']
    def bank(stage,inst,tag):
        op,sew,vl,a,w,old,ans,lanes=inst
        ctrl='io_in_bits_ctrl' if stage is None else f'io_in_bits_ctrlPipe_{stage}'
        data='io_in_bits_data' if stage is None else f'io_in_bits_dataPipe_{stage}'
        if stage is not None: put(f'io_in_bits_validPipe_{stage}',1)
        for field,v in {'fuOpType':op,'pdest':tag,'vecWen':1,'vpu_vm':1,'vpu_vsew':sew,'vpu_specVsew':sew,'vpu_veew':sew,'vpu_vl':vl,'vpu_lastUop':1,'vpu_vmask':M128,'vpu_isDependOldVd':int(op in (122,123,124))}.items(): put(f'{ctrl}_{field}',v)
        for i,v in enumerate([a,w,old,M128,vl]): put(f'{data}_src_{i}',v)
    factor=2 if version!='pair' and kind=='dense' else 1; warmcycles=warm*factor; cycles=n*factor
    for i,ins in enumerate(instructions(version,kind,n,warm)):
        tag=i%256; op,sew,vl,a,w,old,ans,lanes=ins; mask=M128
        if i==warmcycles: lines+=['  $dumpfile("activity.raw.vcd");','  $dumpvars(0,dut);','  $display("MEASUREMENT BEGIN t_ps=%0t",$time);']
        lines+=['  #1;']; put('io_in_valid',1); bank(None,ins,tag); bank(0,ins,tag)
        # Prior stage-1 bank held through input acceptance; update external stage-1 bank after edge.
        lines+=['  #4;','  if (io_in_ready !== 1\'b1) $fatal(1,"input not ready");','  clock=1; #0.001;']
        bank(1,ins,tag)
        lines+=['  #1;',f'  if (io_out_valid !== 1\'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1\'b0 || io_out_bits_ctrl_pdest !== 8\'h{tag:02x} || (io_out_bits_res_data & 128\'h{mask:032x}) !== 128\'h{ans:032x}) begin',f'    $display("FAIL cycle={i} op={op} tag=%h got=%h expected={ans:032x} valid=%b illegal=%b",io_out_bits_ctrl_pdest,io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2); $fatal(1); end']
        if i>=warmcycles: lines+=['  count=count+1;']
        lines+=['  #3.999; clock=0;']
    lines += [f'  if (count != {cycles}) $fatal(1,"wrong cycle count");',f'  $display("MEASUREMENT END t_ps=%0t",$time);',f'  $display("WORKLOAD PASS {version} {kind} operations={n} cycles=%0d",count);', '  $finish;','end','endmodule']
    return '\n'.join(lines)+'\n',cycles

def normalize_vcd(src,dst,expected_ps):
    first=last=None; scopes=[]; unit=''; header=True; timescale=False; seen_dut=False
    with src.open() as f,dst.open('w') as o:
        for line in f:
            if header:
                if '$timescale' in line: timescale=True
                if timescale: unit+=line
                if timescale and '$end' in line: timescale=False
                if '$scope module dut ' in line: seen_dut=True
                if '$enddefinitions' in line: header=False
            if re.fullmatch(r'#\d+\s*',line):
                t=int(line.strip()[1:]); first=t if first is None else first; last=t
                o.write(f'#{t-first}\n')
            else: o.write(line)
    assert seen_dut and re.search(r'\b1\s*ps\b',unit), (seen_dut,unit)
    assert first is not None and last-first==expected_ps,(first,last,expected_ps)
    return last-first

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,required=True); p.add_argument('--cases',type=int,default=128); p.add_argument('--warmup',type=int,default=4); a=p.parse_args(); assert 1<=a.cases<=128 and 1<=a.warmup<=16
    base=a.root.resolve(); out=base/f'workload-energy-{a.cases}'; out.mkdir(exist_ok=False)
    models=Path(__file__).resolve().parent/'artifacts/net/cells.functional.v'; assert models.is_file(),models
    def tool(n):
        path=shutil.which(n); assert Path(path).is_file(),path; return path
    iv,vvp=map(tool,['iverilog','vvp']); sta=os.getenv('STA_BIN') or shutil.which('sta'); assert Path(sta).is_file()
    def run(d,name,cmd,limit=300):
        log=d/f'{name}.log'; print(f'=== {d.name} {name} ===',flush=True)
        with log.open('w') as f: r=subprocess.run(['nice','-n','10','timeout','--kill-after=10s',str(limit),'/usr/bin/time','-v','-o',str(d/f'{name}.resource.txt'),*cmd],cwd=d,stdout=f,stderr=subprocess.STDOUT)
        s=log.read_text(errors='replace');
        if r.returncode or re.search(r'(?im)^\s*(?:error|fatal)\s*:',s): print(s[-6000:]); raise SystemExit(f'FAILED: {log}')
        return s
    results={}; lines=['Synthetic chained dot accumulation; complete VIAluFix mapped gate-level, zero-delay, 100 MHz. No core energy/CTS/parasitics/glitch claim.','Energy = average power x measured active window / dot accumulation tasks.']
    for kind in ('dense','sparse'):
        for version in ('fixed','compat','pair'):
            d=out/f'{kind}-{version}'; d.mkdir(exist_ok=True)
            assert shutil.disk_usage(d).free>5*1024**3,'Need >5 GiB free for VCD'
            name='pair' if version=='compat' else version
            m=json.loads((base/f'{name}.mapped.json').read_text())['modules']['VIAluFix']; net=base/f'{name}.sta.v'
            tb,cycles=make_tb(m,version,kind,a.cases,a.warmup); (d/'tb.sv').write_text(tb)
            run(d,'compile',[iv,'-g2012','-s','tb','-o','sim.vvp',str(models),str(net),'tb.sv'])
            raw=d/'activity.raw.vcd'; assert not raw.exists()
            s=run(d,'simulate',[vvp,'sim.vvp'],600); print(s,end=''); assert f'WORKLOAD PASS {version} {kind} operations={a.cases} cycles={cycles}' in s
            duration=normalize_vcd(raw,d/'activity.vcd',cycles*10000)
            tcl=(base/f'{name}.sta.tcl').read_text().split('puts "=== DESIGN CHECK ==="')[0]
            assert 'create_clock -name core_clk -period 10' in tcl and 'set_load 5 ' in tcl
            tcl+='\nread_vcd -scope tb/dut activity.vcd\nreport_activity_annotation\nreport_power -digits 9\nexit\n'; (d/'power.tcl').write_text(tcl)
            s=run(d,'power',[sta,'-exit','power.tcl'],300); print(s,end='')
            # OpenSTA reports activity origin counts, e.g. vcd N, unannotated N.
            v=re.search(r'(?im)^\s*vcd\s+(\d+)\s*$',s); u=re.search(r'(?im)^\s*unannotated\s+(\d+)\s*$',s)
            row=re.search(r'(?m)^\s*Total\s+('+NUM+r')\s+('+NUM+r')\s+('+NUM+r')\s+('+NUM+r')',s)
            assert row,'No power total found'
            if not v or not u: raise SystemExit(f'Inspect activity counts before energy comparison: {d}/power.log')
            annotated,unannotated=int(v[1]),int(u[1]); coverage=annotated/(annotated+unannotated) if annotated+unannotated else 0
            assert coverage>=0.90,(d,coverage,'VCD coverage below 90%; inspect annotation')
            assert not re.search(r'(?i)(no signals|scope .*not found|no activity)',s),s[-2000:]
            internal,switch,leak,total=map(float,row.groups()); assert total>0
            # W * ps / operations = pJ per task.
            ep=total*duration/a.cases
            results[kind,version]=(cycles,coverage,internal,switch,leak,total,ep)
            lines.append(f'{kind:6} {version}: cycles={cycles} VCD coverage={coverage:.2%} internal={internal*1000:.6f} mW switching={switch*1000:.6f} mW leakage={leak*1000:.6f} mW total={total*1000:.6f} mW energy={ep:.6f} pJ/task')
            (out/'partial-summary.txt').write_text('\n'.join(lines)+'\n')
    text='\n'.join(lines)+'\n'; (out/'summary.txt').write_text(text); print(text); print('WORKLOAD ENERGY PASS')
if __name__=='__main__': main()
