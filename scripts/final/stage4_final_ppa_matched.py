#!/usr/bin/env python3
"""Matched Stage 3 FastSel vs Stage 4 Current ACC mapping and STA; no source changes."""
import argparse, hashlib, json, os, re, shutil, subprocess
from pathlib import Path

TOP='VIAluFix'
NUM=r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?'

def emit(m,libtypes):
    # Scalar structural connectivity from mapped Yosys JSON; no remapping.
    ports=m['ports']; cells=m['cells']; names={}; declarations=[]; aliases=[]
    ident=lambda x: re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',x)
    def sig(b):
        if isinstance(b,int): return names.setdefault(b,f'n_{b}')
        if b in ('0','1'): return "1'b"+b
        raise ValueError(f'Unknown constant {b!r}; inspect mapped netlist rather than silently tie it off')
    for direction in ('input','output'):
        for name,p in ports.items():
            if p['direction']!=direction: continue
            assert ident(name),name
            bits=p['bits']; assert not p.get('upto',0) and not p.get('offset',0),name
            declarations.append(f'  {direction} '+(f'[{len(bits)-1}:0] ' if len(bits)>1 else '')+name+';')
            for i,b in enumerate(bits):
                pin=f'{name}[{i}]' if len(bits)>1 else name
                if direction=='input':
                    assert isinstance(b,int) and b not in names,(name,b)
                    names[b]=pin
                elif isinstance(b,int) and b not in names: names[b]=pin
                else: aliases.append(f'  assign {pin} = {sig(b)};')
    assert len(declarations)==len(ports),'Unexpected port direction'
    # Identify registered VDOT result bits before stripping internal names.
    target_bits=set(); target_names=[]
    for name,net in m['netnames'].items():
        if re.search(r'out(?:Vdot|Sparse)Result',name,re.I):
            target_names.append(name); target_bits.update(b for b in net['bits'] if isinstance(b,int))
    instances=[]; targets=[]
    for i,(oldname,c) in enumerate(cells.items()):
        typ=c['type']; assert typ in libtypes and ident(typ),(oldname,typ)
        assert not c.get('parameters'),(oldname,c.get('parameters'))
        pins=c['connections']; con=[]
        for pin,bits in pins.items():
            assert ident(pin) and len(bits)==1,(oldname,pin,bits)
            con.append(f'.{pin}({sig(bits[0])})')
        instances.append(f'  {typ} u_{i} ('+', '.join(con)+');')
        if 'D' in pins and ('DFF' in typ or 'SDFF' in typ) and any(b in target_bits for q in ('Q','QN') for b in pins.get(q,[])):
            targets.append(f'u_{i}/D')
    wires=[f'  wire {n};' for n in names.values() if re.fullmatch(r'n_\d+',n)]
    return '\n'.join([f'module {TOP}('+', '.join(ports)+');',*declarations,*wires,*instances,*aliases,'endmodule','']),target_names,targets

def main():
    p=argparse.ArgumentParser(); p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot'); p.add_argument('--input',type=Path,required=True)
    p.add_argument('--output',type=Path,help='Fresh directory for a new comparison')
    p.add_argument('--extra',action='append',default=[],metavar='NAME=RTL')
    p.add_argument('--extra-only',action='store_true',help='Run only additional variants')
    a=p.parse_args()
    if a.extra_only and not a.extra:
        p.error('--extra-only requires --extra')
    root=a.root.resolve(); base=a.input.resolve(); out=root/'cie2026-jade-vdot/results/stage4/final-ppa-matched'
    if a.extra and not a.output:
        p.error('--extra requires --output to preserve baseline logs')
    if a.output:
        out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=a.output is None)
    lib=root/'vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib'
    yosys=shutil.which('yosys') or str(Path.home()/'tools/oss-cad-suite/bin/yosys')
    sta=os.getenv('STA_BIN') or shutil.which('sta') or '/nix/store/3w50bq2pdjvn3sapk4j221phjhdmbcnd-opensta/bin/sta'
    assert lib.is_file() and Path(yosys).is_file() and Path(sta).is_file()
    inputs={'stage3':root/'cie2026-jade-vdot/results/vdot-s24/chisel-fastsel-ppa/VIAluFix.fastsel.v', 'stage4':base/'current/VIAluFix.v'}
    if a.extra_only:
        inputs={}
    for arg in a.extra:
        name,sep,path=arg.partition('=')
        if not sep or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', name) or name in inputs:
            p.error(f'invalid or duplicate variant: {arg}')
        inputs[name]=Path(path).resolve()
    for x in inputs.values():
        assert x.is_file(), f'Missing RTL: {x}'
    constr=out/'abc.constr'
    constr.write_text('set_driving_cell BUF_X1\nset_load 5.0\n')
    lm=re.search(r'capacitive_load_unit\s*\(\s*([\d.eE+-]+)\s*,\s*(ff|pf)\s*\)',lib.read_text(),re.I)
    assert lm, 'Cannot identify Liberty capacitance unit'
    load=5.0/(float(lm.group(1))*(1000 if lm.group(2).lower()=='pf' else 1))
    print(f'ABC: 5 fF; STA: {load:g} Liberty units',flush=True)
    assert not any(any(c.isspace() for c in str(x)) or any(c in str(x) for c in '"{};') for x in (lib,out,*inputs.values())), 'Unsupported path characters'
    def run(name,cmd,limit=900):
        log=out/(name+'.log'); print('===',name,'===',flush=True)
        with log.open('w') as f:
            r=subprocess.run(['nice','-n','10','timeout','--kill-after=15s',str(limit),'/usr/bin/time','-v','-o',str(out/(name+'.resource.txt')),*cmd],cwd=out,stdout=f,stderr=subprocess.STDOUT)
        s=log.read_text(errors='replace')
        if r.returncode or re.search(r'(?im)^\s*error\s*:',s):
            print(s[-6000:]); raise SystemExit(f'FAILED: {log}')
        return s
    # Detect plugin availability; no installation or JVM.
    plugin=[]
    for flags in (['-m','slang'],[]):
        r=subprocess.run([yosys,*flags,'-Q','-p','help read_slang'],capture_output=True,text=True)
        if r.returncode==0 and 'No such command' not in r.stdout+r.stderr and 'read_slang' in r.stdout:
            plugin=flags; break
    else: raise SystemExit('Yosys read_slang unavailable; use the previous synthesis environment')
    libtypes=set(re.findall(r'\bcell\s*\(\s*"?([A-Za-z_][A-Za-z0-9_]*)"?\s*\)',lib.read_text(errors='replace')))
    assert libtypes,'Cannot identify Liberty cell types'
    (out/'inputs.txt').write_text(subprocess.check_output([yosys,'-V'],text=True)+subprocess.check_output([sta,'-version'],text=True)+'\n'+''.join(f'{hashlib.sha256(x.read_bytes()).hexdigest()}  {x}\n' for x in (lib,constr,*inputs.values())))
    results={}
    for name,src in inputs.items():
        avail=re.search(r'^MemAvailable:\s+(\d+)',Path('/proc/meminfo').read_text(),re.M)
        if avail and int(avail.group(1))<2*1024*1024: raise SystemExit('Less than 2 GiB available RAM; close other heavy applications and retry')
        ys=out/f'{name}.ys'; mapped=out/f'{name}.mapped.v'; j=out/f'{name}.mapped.json'
        ys.write_text(f'''read_slang --top {TOP} -D SYNTHESIS {src}
hierarchy -check -top {TOP}
synth -top {TOP} -flatten -noabc
dfflibmap -liberty "{lib}"
abc -liberty "{lib}" -constr "{constr}"
clean
stat -liberty "{lib}"
write_verilog -noattr -noexpr "{mapped}"
write_json "{j}"
''')
        s=run(name+'-map',[yosys,*plugin,'-Q','-s',str(ys)])
        areas=re.findall(r'Chip area[^:]*:\s*('+NUM+r')',s); assert areas,'Missing mapped area'
        area=float(areas[-1]); assert area>0
        m=json.loads(j.read_text())['modules'][TOP]; v=out/f'{name}.sta.v'
        netlist,netnames,pins=emit(m,libtypes); v.write_text(netlist)
        (out/f'{name}.vdot-endpoints.txt').write_text('\n'.join(['Matched RTL netnames:',*netnames,'Mapped flop D pins:',*pins])+'\n')
        print(f'{name}: mapped cells={len(m["cells"])} area={area:.3f}; VDOT D pins={len(pins)}',flush=True)
        tcl=out/f'{name}.sta.tcl'
        targeted=('\nputs "=== VDOT RESULT REGISTER PATHS ==="\nreport_checks -to [get_pins {'+' '.join(pins)+'}] -path_delay max -group_path_count 5 -digits 4\n') if pins else ''
        tcl.write_text(f'''read_liberty {{{lib}}}
read_verilog {{{v}}}
link_design {TOP}
create_clock -name core_clk -period 10 [get_ports clock]
set_input_delay 0 -clock core_clk [all_inputs -no_clocks]
set_input_transition 0.05 [all_inputs -no_clocks]
set_output_delay 0 -clock core_clk [all_outputs]
set_load {load:.9g} [all_outputs]
puts "=== DESIGN CHECK ==="
check_setup
puts "=== GLOBAL MAX PATHS ==="
report_checks -path_delay max -group_path_count 5 -digits 4
report_worst_slack -max -digits 4
{targeted}exit
''')
        s=run(name+'-sta',[sta,'-exit',str(tcl)],300)
        if re.search(r'(?i)(unresolved|black box|not found|unconstrained endpoint)',s):
            raise SystemExit(f'Inspect STA warnings before comparing: {name}-sta.log')
        match=re.search(r'(?im)^\s*worst slack(?:\s+max)?\s+('+NUM+r')',s); assert match and 'Startpoint:' in s,'Missing valid global timing path'
        slack=float(match.group(1)); effective=10-slack
        vslack=None
        if pins:
            sub=s.split('=== VDOT RESULT REGISTER PATHS ===',1)[-1]
            vals=re.findall(r'(?m)^\s*('+NUM+r')\s+slack\s*\(',sub)
            if vals: vslack=min(map(float,vals))
        results[name]=(len(m['cells']),area,slack,effective,vslack)
    lines=['VIAluFix; Nangate45 typical; pre-layout mapped cell area and constrained STA.','Global 10-slack includes sequential timing requirements; not pure combinational delay or whole-core Fmax.','VDOT endpoint slack only when mapped result flops are identified; check endpoint list.','Power not measured.','',f'{"Version":12s} {"Cells":>8s} {"Area/um2":>13s} {"WNS/ns":>10s} {"10-WNS/ns":>12s} {"VDOT slack/ns":>16s}']
    for n,(cells,area,slack,effective,vs) in results.items(): lines.append(f'{n:12s} {cells:8d} {area:13.3f} {slack:10.4f} {effective:12.4f} '+(f'{vs:16.4f}' if vs is not None else '             N/A'))
    if not a.extra_only:
        c,h=results['stage3'],results['stage4']; lines+=['', 'Stage 3 FastSel vs Stage 4 Current ACC; identical timing-aware mapping and STA settings.', f'Stage 4 area change: {(h[1]/c[1]-1)*100:+.3f}%',f'Stage 4 global slack change: {h[2]-c[2]:+.4f} ns']
        if c[3]>0: lines.append(f'Stage 4 global 10-WNS change: {(h[3]/c[3]-1)*100:+.3f}%')
        if c[4] is not None and h[4] is not None: lines.append(f'Stage 4 VDOT endpoint slack change: {h[4]-c[4]:+.4f} ns (different instruction sets; inspect endpoints)')
    lines+=['Historical default-mapped area is intentionally not used as the denominator.', 'No power estimate; no whole-core area or frequency claim.']
    summary='\n'.join(lines)+'\n'; (out/'summary.txt').write_text(summary); print(summary); print('VIAluFix MAPPING AND STA PASS')

if __name__=='__main__': main()
