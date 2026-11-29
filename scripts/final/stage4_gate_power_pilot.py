#!/usr/bin/env python3
"""Held-input gate-level arithmetic pilot, NOT a cycle-accurate energy benchmark."""
import argparse, json, os, random, re, shutil, subprocess
from pathlib import Path

MASK32=(1<<32)-1
MASK128=(1<<128)-1

def pack(values,width):
    return sum((v & ((1<<width)-1)) << (i*width) for i,v in enumerate(values))

def vectors(version,n):
    rng=random.Random(20261128)
    for _ in range(n):
        a=[rng.randrange(-128,128) for _ in range(8)]
        w=[rng.randrange(-128,128) for _ in range(8)]
        masks=rng.choices([3,5,6,9,10,12],k=4)
        sparse=[]
        for g in range(4):
            pos=[i for i in range(4) if masks[g]>>i&1]
            sparse.append(sum(a[(g%2)*4+j]*w[2*g+k] for k,j in enumerate(pos)))
        d=sum(x*y for x,y in zip(a,w))
        s=[sparse[0]+sparse[1],sparse[2]+sparse[3]]
        old=[rng.getrandbits(32),rng.getrandbits(32),0,0]
        oldp=pack(old,32); ap=pack(a,8); wp=pack(w,8)
        wsp=wp | (pack(masks,4)<<64)
        yield (120,0,8,ap,wp,0,d&MASK32,MASK32)
        yield (121,0,8,ap,wsp,0,pack(s,32),(1<<64)-1)
        yield (64,2,4,pack(s,32),oldp,0,pack([s[0]+old[0],s[1]+old[1],0,0],32),MASK128)
        if version=='stage4':
            yield (122,0,8,ap,wsp,oldp,pack([s[0]+old[0],s[1]+old[1]],32),(1<<64)-1)
            yield (123,0,8,ap,wp,oldp,(d+old[0])&MASK32,MASK32)

def make_tb(m,version,n):
    ports=m['ports']; inp={k:len(v['bits']) for k,v in ports.items() if v['direction']=='input'}
    outs={k:len(v['bits']) for k,v in ports.items() if v['direction']=='output'}
    required_out=['io_out_bits_res_data','io_out_bits_ctrl_exceptionVec_2','io_out_valid','io_in_ready']
    assert all(k in outs for k in required_out),required_out
    decl=lambda kind,k,w:f'{kind} '+(f'[{w-1}:0] ' if w>1 else '')+k+';'
    lines=['`timescale 1ns/1ps','module tb;',*[decl('reg',k,w) for k,w in inp.items()],*[decl('wire',k,w) for k,w in outs.items()], 'VIAluFix dut (\n'+',\n'.join(f'  .{k}({k})' for k in ports)+'\n);','integer count=0;','initial begin']
    for k in inp: lines.append(f'  {k} = 0;')
    def assign(k,v):
        assert k in inp,k
        return f'  {k} = {inp[k]}\'h{v & ((1<<inp[k])-1):x};'
    lines += ['  reset = 1;', '  io_out_ready = 1;', '  repeat (3) begin #5 clock=1; #5 clock=0; end','  reset = 0;']
    for op,sew,vl,a,w,old,expected,mask in vectors(version,n):
        lines += [assign('io_in_valid',1)]
        for stage in (None,0,1):
            ctrl='io_in_bits_ctrl' if stage is None else f'io_in_bits_ctrlPipe_{stage}'
            data='io_in_bits_data' if stage is None else f'io_in_bits_dataPipe_{stage}'
            if stage is not None: lines.append(assign(f'io_in_bits_validPipe_{stage}',1))
            for field,val in {'fuOpType':op,'vecWen':1,'vpu_vm':1,'vpu_vsew':sew,'vpu_specVsew':sew,'vpu_veew':sew,'vpu_vl':vl,'vpu_lastUop':1,'vpu_vmask':MASK128,'vpu_isDependOldVd':int(op in (122,123))}.items():
                lines.append(assign(f'{ctrl}_{field}',val))
            for i,v in enumerate([a,w,old,MASK128,vl]): lines.append(assign(f'{data}_src_{i}',v))
        # Hold every external control/data bank identical for two edges. This
        # validates arithmetic, not the external pipeline scheduling protocol.
        lines += ['  #5 clock=1; #5 clock=0; #5 clock=1; #1;',f'  if (io_out_valid !== 1\'b1 || io_out_bits_ctrl_exceptionVec_2 !== 1\'b0 || (io_out_bits_res_data & 128\'h{mask:032x}) !== 128\'h{expected:032x}) begin',f'    $display("FAIL op={op} sew={sew} vl={vl} got=%032h expected={expected:032x} valid=%b illegal=%b ready=%b",io_out_bits_res_data,io_out_valid,io_out_bits_ctrl_exceptionVec_2,io_in_ready); $fatal(1); end','  count=count+1; #4 clock=0;']
    lines += [f'  $display("GATE PILOT PASS {version} cases=%0d (held inputs; not pipeline timing)",count);','$finish;','end','endmodule']
    return '\n'.join(lines)+'\n'

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--cases',type=int,default=8); a=p.parse_args(); assert 1<=a.cases<=32
    root=a.root.resolve(); base=root/'cie2026-jade-vdot/results/stage4/final-ppa-matched'; out=base/'gate-pilot'; out.mkdir(exist_ok=True)
    lib=root/'vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib'
    def tool(name):
        x=shutil.which(name) or str(Path.home()/f'tools/oss-cad-suite/bin/{name}'); assert Path(x).is_file(),x; return x
    yosys,iv,vvp=map(tool,['yosys','iverilog','vvp']); assert lib.is_file()
    def run(name,cmd,timeout=300):
        log=out/f'{name}.log'; print('===',name,'===',flush=True)
        with log.open('w') as f:
            r=subprocess.run(['nice','-n','10','timeout','--kill-after=10s',str(timeout),'/usr/bin/time','-v','-o',str(out/f'{name}.resource.txt'),*cmd],cwd=out,stdout=f,stderr=subprocess.STDOUT)
        s=log.read_text(errors='replace')
        if r.returncode or re.search(r'(?im)^\s*error:',s): print(s[-5000:]); raise SystemExit(f'FAILED: {log}')
        return s
    # No -lib: import functional logic, including supported flip-flops.
    models=out/'cells.functional.v'
    run('cell-models',[yosys,'-Q','-p',f'read_liberty -ignore_miss_func -ignore_miss_dir "{lib}"; write_verilog -noattr "{models}"'])
    assert models.is_file() and models.stat().st_size>0
    modeltext=models.read_text(); available=set(re.findall(r'(?m)^\s*module\s+([^\s(]+)',modeltext))
    for v in ('stage3','stage4'):
        m=json.loads((base/f'{v}.mapped.json').read_text())['modules']['VIAluFix']
        required={c['type'] for c in m['cells'].values()}; missing=required-available
        assert not missing,f'Missing functional cell models: {sorted(missing)}'
        # Refuse blackbox-only models for any instantiated cell type.
        for typ in sorted(required):
            block=re.search(r'(?ms)^\s*module\s+'+re.escape(typ)+r'\b.*?^\s*endmodule',modeltext)
            assert block and re.search(r'\b(assign|always|initial|always_ff)\b',block.group()),f'No functional body for {typ}'
        tb=out/f'{v}.tb.sv'; tb.write_text(make_tb(m,v,a.cases)); exe=out/f'{v}.vvp'; net=base/f'{v}.sta.v'; assert net.is_file()
        run(v+'-compile',[iv,'-g2012','-s','tb','-o',str(exe),str(models),str(net),str(tb)],300)
        s=run(v+'-simulate',[vvp,str(exe)],300); print(s, end=''); assert f'GATE PILOT PASS {v}' in s
    print('BOTH GATE PILOTS PASS. No VCD or power claim; confirm external pipeline protocol next.')

if __name__=='__main__': main()
