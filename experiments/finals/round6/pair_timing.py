"""Extra timing query on existing netlists only. Pair path under known mode, qualified by ready."""
from pathlib import Path
import os,json,re,sys,subprocess
root=Path(os.environ['RUN'])
sta=os.environ['STA_BIN']
for i in [1,2,3,4]:
    d=(Path(sys.argv[1 if i<=2 else 2])/('map'+str(i))).resolve()
    m=json.loads((d/'mapped.json').read_text())['modules']['Dot']
    bits=set(m['ports']['result']['bits'][:64])
    regs=[(j,c['connections']) for j,c in enumerate(m['cells'].values()) if c['type'].startswith('DFF')]
    targets=[f'u_{j}/D' for j,c in regs if c['Q'][0] in bits]
    assert len(targets)==64
    t=(d/'sta.tcl').read_text().split('check_setup')[0].replace('read_verilog net.v',f'read_verilog {{{d}/net.v}}')
    t+='set_case_analysis 1 [get_ports req]\nset_case_analysis 0 [get_ports reset]\n'
    for b in range(3):t+='set_case_analysis %d [get_ports {mode[%d]}]\n'%(int(b==2),b)
    if i==4:
        names=[(n,v['bits'][0]) for n,v in m['netnames'].items() if n.endswith('busy')]
        print('busy net',names,flush=True)
        assert len(names)==1
        j,= [j for j,c in regs if c['Q'][0]==names[0][1]]
        t+=f'set_case_analysis 0 [get_pins u_{j}/Q]\n'
    t+='report_checks -from [get_ports {x[*] w[*] old[*]}] -to [get_pins {'+' '.join(targets)+'}] -path_delay max -digits 5\nexit\n'
    f=root/f'pair{i}.tcl'
    f.write_text(t)
    with (root/f'pair{i}.log').open('x') as out:subprocess.run([sta,'-exit',f],stdout=out,stderr=subprocess.STDOUT,check=True)
    s=(root/f'pair{i}.log').read_text()
    assert 'Warning:' not in s and 'Error:' not in s
    print(i,re.search(r'([.0-9]+)\s+data arrival time',s)[1],re.search(r'([-.0-9]+)\s+slack \(',s)[1],flush=True)
