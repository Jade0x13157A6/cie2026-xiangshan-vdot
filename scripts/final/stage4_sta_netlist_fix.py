#!/usr/bin/env python3
"""Re-export already-mapped cells as scalar-pin structural Verilog for OpenSTA."""
import json, os, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path.home() / 'work/xiangshan-vdot'
OUT = ROOT / 'cie2026-jade-vdot/results/stage4/csa-lite'
LIB = ROOT / 'vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib'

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

def run(cmd, log, resource=None):
    print('===',log.name,'===',flush=True)
    prefix=['nice','-n','10','timeout','--kill-after=10s','300']
    if resource: prefix+=['/usr/bin/time','-v','-o',str(resource)]
    with log.open('w') as f:
        proc=subprocess.run(prefix+cmd,cwd=OUT,stdout=f,stderr=subprocess.STDOUT)
    s=log.read_text(errors='replace')
    if proc.returncode or re.search(r'(?im)^\s*error\s*:',s):
        print(s[-6000:]); raise SystemExit(f'FAILED: {log}')
    return s

def main():
    yosys=shutil.which('yosys') or str(Path.home()/'tools/oss-cad-suite/bin/yosys')
    sta=os.environ.get('STA_BIN') or shutil.which('sta') or '/nix/store/3w50bq2pdjvn3sapk4j221phjhdmbcnd-opensta/bin/sta'
    assert LIB.is_file() and OUT.is_dir()
    summary=[]
    for top in ('csa_current','csa_fused'):
        old=OUT/f'{top}.mapped.v'; assert old.is_file()
        if top=='csa_current':
            lines=old.read_text().splitlines()
            print('Original netlist around line 4660:')
            for i in range(4655,min(4664,len(lines))): print(f'{i+1}: {lines[i]}')
        j=OUT/f'{top}.sta.json'; v=OUT/f'{top}.sta.v'
        # Read existing cell instances, without synth, ABC, opt or remapping.
        flow=f'read_liberty -lib "{LIB}"; read_verilog "{old}"; hierarchy -check -top {top}; write_json "{j}"'
        run([yosys,'-Q','-p',flow],OUT/f'{top}-sta-export.log')
        modules=json.loads(j.read_text())['modules']
        m=modules[top]
        v.write_text(emit(m,top,set(modules)-{top}))
        print(f'Preserved {len(m["cells"])} mapped cell instances: {v.name}',flush=True)
        tcl=OUT/f'{top}.sta-fixed.tcl'
        tcl.write_text(f'''read_liberty {{{LIB}}}
read_verilog {{{v}}}
link_design {top}
create_clock -name virtual_clk -period 10
set_input_delay 0 -clock virtual_clk [all_inputs]
set_input_transition 0.05 [all_inputs]
set_output_delay 0 -clock virtual_clk [all_outputs]
set_load 0.005 [all_outputs]
check_setup
report_checks -path_delay max -group_path_count 5 -digits 4
report_worst_slack -max -digits 4
exit
''')
        s=run([sta,'-exit',str(tcl)],OUT/f'{top}-sta-fixed.log',OUT/f'{top}-sta-fixed.resource.txt')
        if re.search(r'(?i)(unresolved|black box|not found|unconstrained endpoint|no paths found)',s):
            print(s[-6000:]); raise SystemExit('STA link/constraint warnings: inspect before interpreting')
        slacks=re.findall(r'(?im)^\s*worst slack(?:\s+max)?\s+([-+]?\d+(?:\.\d+)?)',s)
        assert slacks, f'Missing worst slack in {top}'
        slack=float(slacks[-1]); delay=10-slack
        assert delay>0, f'Invalid delay {delay}'
        print(f'{top}: worst slack={slack:.4f} ns; constrained max delay={delay:.4f} ns')
        summary.append((top,slack,delay))
    lines=['Standalone combinational datapath; pre-layout Nangate45 STA.']
    for top,slack,delay in summary: lines.append(f'{top}: worst slack={slack:.4f} ns, max delay={delay:.4f} ns')
    lines.append(f'Delay reduction: {(1-summary[1][2]/summary[0][2])*100:.2f}%')
    text='\n'.join(lines)+'\n'; (OUT/'timing-summary.txt').write_text(text); print(text)

if __name__=='__main__': main()
