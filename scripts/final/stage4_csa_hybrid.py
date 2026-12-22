#!/usr/bin/env python3
"""Isolated hybrid CSA candidates, using the existing verified csa-lite RTL/TB."""
import argparse, json, os, re, shutil, subprocess
from pathlib import Path

def emit(module, top, libtypes):
    ports = module['ports']
    cells = module['cells']
    assert all(re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*', p) for p in ports)
    canonical, aliases, declarations = {}, [], []
    def signal(bit):
        if isinstance(bit, int):
            return canonical.setdefault(bit, f'n_{bit}')
        if bit in ('0','1'):
            return "1'b" + bit
        raise ValueError(f'Unexpected constant {bit!r}')
    for direction in ('input','output'):
        for name, p in ports.items():
            if p['direction'] != direction: continue
            bits=p['bits']; assert not p.get('upto',0) and not p.get('offset',0)
            declarations.append(f'  {direction} ' + (f'[{len(bits)-1}:0] ' if len(bits)>1 else '') + name + ';')
            for i, b in enumerate(bits):
                pin=f'{name}[{i}]' if len(bits)>1 else name
                if direction=='input':
                    assert isinstance(b,int) and b not in canonical
                    canonical[b]=pin
                elif isinstance(b,int) and b not in canonical:
                    canonical[b]=pin
                else:
                    aliases.append(f'  assign {pin} = {signal(b)};')
    assert len(declarations)==len(ports)
    instances=[]
    for i, c in enumerate(cells.values()):
        typ=c['type']
        assert typ in libtypes and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',typ), typ
        assert not c.get('parameters'), (typ,c.get('parameters'))
        connections=[]
        for pin,bits in c['connections'].items():
            assert len(bits)==1 and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',pin), (typ,pin,bits)
            connections.append(f'.{pin}({signal(bits[0])})')
        instances.append(f'  {typ} u_{i} ('+', '.join(connections)+');')
    wires=[f'  wire {n};' for n in canonical.values() if re.fullmatch(r'n_\d+',n)]
    return '\n'.join([f'module {top}('+', '.join(ports)+');',*declarations,*wires,*instances,*aliases,'endmodule',''])


def generate(src, out):
    a=(src/'csa_current.sv').read_text()
    b=(src/'csa_fused.sv').read_text()
    tb=(src/'tb.sv').read_text()
    anchor="wire [31:0] acc0=(mode==2'b01 ? d : l)+oldvd[31:0];"
    assert a.count(anchor)==1, 'Unexpected current RTL'
    # g0/g1 are already resolved signed 19-bit group sums. Extending these
    # is exact; extending unresolved narrow carry/save terms is NOT safe.
    f='''function automatic [31:0] add3(input [31:0] x,y,z);
  reg [31:0] s,c;
  begin s=x^y^z; c=((x&y)|(x&z)|(y&z))<<1; add3=s+c; end
endfunction
'''
    shared=f+"wire [31:0] acc0=add3(l,mode[1] ? 32'b0 : h,oldvd[31:0]);"
    separate=f+"wire [31:0] dense_acc=add3(l,h,oldvd[31:0]);\nwire [31:0] acc0=l+oldvd[31:0];"
    x=a.replace(anchor,shared).replace('module csa_current(', 'module csa_hybrid_shared(',1)
    y=a.replace(anchor,separate).replace('module csa_current(', 'module csa_hybrid_split(',1)
    assert y.count('wire [31:0] dout=mode[0] ? acc0 : d;')==1
    y=y.replace('wire [31:0] dout=mode[0] ? acc0 : d;', 'wire [31:0] dout=mode[0] ? dense_acc : d;')
    for name,s in [('csa_current',a),('csa_fused',b),('csa_hybrid_shared',x),('csa_hybrid_split',y)]:
        (out/f'{name}.sv').write_text(s)
    inst='csa_fused u1(mode,a,w,oldvd,r1,inv1);'
    assert tb.count(inst)==1
    tb=tb.replace(inst,inst+'\nwire [63:0] r2,r3;\nwire inv2,inv3;\ncsa_hybrid_shared u2(mode,a,w,oldvd,r2,inv2);\ncsa_hybrid_split u3(mode,a,w,oldvd,r3,inv3);')
    anchor='if(inv0!==bad || inv1!==bad)'
    assert tb.count(anchor)==1
    tb=tb.replace(anchor,'if(inv0!==bad || inv1!==bad || inv2!==bad || inv3!==bad)')
    anchor='if(!bad && (r0!=={hi,lo} || r1!=={hi,lo}))'
    assert tb.count(anchor)==1
    tb=tb.replace(anchor,'if(!bad && (r0!=={hi,lo} || r1!=={hi,lo} || r2!=={hi,lo} || r3!=={hi,lo}))')
    tb=tb.replace('CSA LITE ALL PASS','CSA HYBRID ALL PASS')
    (out/'tb.sv').write_text(tb)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--generate-only',action='store_true'); args=p.parse_args()
    root=args.root.resolve(); src=root/'cie2026-jade-vdot/results/stage4/csa-lite'; out=src.parent/'csa-hybrid'; out.mkdir(parents=True,exist_ok=True)
    generate(src,out)
    print('Generated:',out,flush=True)
    if args.generate_only: return
    tops=['csa_current','csa_fused','csa_hybrid_shared','csa_hybrid_split']
    run_comparison(root,out,tops)

def run_comparison(root,out,tops,jobs=2):
    """Reuse the same mapping and mode STA for a generated four-way testbench."""
    assert len(tops)==4 and tops[0]=='csa_current'

    lib=root/'vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib'; assert lib.is_file()
    yosys=shutil.which('yosys') or str(Path.home()/'tools/oss-cad-suite/bin/yosys')
    sta=os.environ.get('STA_BIN') or shutil.which('sta') or '/nix/store/3w50bq2pdjvn3sapk4j221phjhdmbcnd-opensta/bin/sta'
    assert Path(sta).is_file(),sta
    def run(name,cmd,limit=300):
        log=out/(name+'.log'); print('===',name,'===',flush=True)
        with log.open('w') as f:
            proc=subprocess.run(['nice','-n','10','timeout','--kill-after=10s',str(limit),'/usr/bin/time','-v','-o',str(out/(name+'.resource.txt'))]+cmd,cwd=out,stdout=f,stderr=subprocess.STDOUT)
        s=log.read_text(errors='replace')
        if proc.returncode or re.search(r'(?im)^\s*error\s*:',s):
            print(s[-4000:]); raise SystemExit(f'FAILED: {log}')
        return s
    run('verify-build',['verilator','--binary','--timing','-j',str(jobs),'-Wno-fatal','--top-module','tb','--Mdir','obj_tb',*[t+'.sv' for t in tops],'tb.sv'])
    s=run('verify',['./obj_tb/Vtb']); assert 'CSA HYBRID ALL PASS' in s; print(s,flush=True)
    results={}
    for top in tops:
        flow=f'read_verilog -sv {top}.sv; synth -top {top} -flatten -noabc; abc -liberty "{lib}"; clean; stat -liberty "{lib}"; write_verilog -noattr {top}.mapped.v'
        s=run(top+'-map',[yosys,'-Q','-p',flow]); area=float(re.findall(r'Chip area[^:]*:\s*([0-9.]+)',s)[-1])
        flow=f'read_liberty -lib "{lib}"; read_verilog {top}.mapped.v; hierarchy -check -top {top}; write_json {top}.sta.json'
        run(top+'-export',[yosys,'-Q','-p',flow]); modules=json.loads((out/(top+'.sta.json')).read_text())['modules']; v=out/(top+'.sta.v'); v.write_text(emit(modules[top],top,set(modules)-{top}))
        delays=[]
        for mode in [None,0,1,2,3]:
            label='all' if mode is None else str(mode)
            tcl=out/f'{top}-{label}.tcl'
            case='' if mode is None else f'set_case_analysis {mode//2} [get_ports {{mode[1]}}]\nset_case_analysis {mode%2} [get_ports {{mode[0]}}]\n'
            tcl.write_text(f"""read_liberty {{{lib}}}
read_verilog {{{v}}}
link_design {top}
create_clock -name virtual_clk -period 10
set_input_delay 0 -clock virtual_clk [all_inputs]
set_input_transition 0.05 [all_inputs]
set_output_delay 0 -clock virtual_clk [all_outputs]
set_load 0.005 [all_outputs]
{case}check_setup
report_checks -path_delay max -group_path_count 3 -digits 4
report_worst_slack -max -digits 4
exit
""")
            s=run(f'{top}-{label}-sta',[sta,'-exit',str(tcl)])
            assert not re.search(r'(?i)(unresolved|black box|not found|unconstrained endpoint|no paths found)',s), (top,label)
            m=re.search(r'(?im)^\s*worst slack(?:\s+max)?\s+([-+]?\d+(?:\.\d+)?)',s); assert m and 'Startpoint:' in s,(top,label)
            delay=10-float(m.group(1)); assert delay>0; delays.append(delay)
        results[top]=[area,*delays]
    lines=['Standalone pre-layout Nangate45; no whole-core Fmax/power claim.', 'Mode order: all, dense, denseacc, sparse, sparseacc.',f"{'Architecture':22s} {'Area/um2':>12s} {'All/ns':>9s} {'D/ns':>9s} {'DA/ns':>9s} {'S/ns':>9s} {'SA/ns':>9s}"]
    for top,vals in results.items(): lines.append(f'{top:22s} {vals[0]:12.3f} '+ ' '.join(f'{v:9.4f}' for v in vals[1:]))
    base=results['csa_current']; lines.append('Relative to current (%; negative means reduced):')
    for top,vals in results.items(): lines.append(f'{top:22s} '+ ' '.join(f'{100*(v/b-1):+9.2f}%' for v,b in zip(vals,base)))
    s='\n'.join(lines)+'\n'; (out/'summary.txt').write_text(s); print(s)

if __name__=='__main__': main()
