"""One map per KIND. Clocked arithmetic boundary. No path exceptions."""
import json,re,sys,subprocess as sp,os,hashlib,shlex,csv,collections
from pathlib import Path
from emit import emit
src=Path(__file__).resolve().parent
lib=Path(os.environ['LIB']).resolve()
sta=os.getenv('STA_BIN','sta')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(lib)=='8d540a4d4cf6d09d27c87ad067857a9c0c2eeb023ab7a56e058cd3113db4e9b1'
libtypes=set(re.findall(r'\bcell\s*\(\s*"?(\w+)"?\s*\)',lib.read_text()))
def run(cmd,log):
    print(shlex.join(cmd),log,flush=True)
    with open(log,'x') as f:sp.run(cmd,stdout=f,stderr=sp.STDOUT,check=True)
    t=Path(log).read_text()
    assert not re.search(r'(?im)^\s*error\s*:',t)
    return t
def one(k):
    root=Path(os.environ['RUN'])/('map'+str(k))
    root.mkdir();os.chdir(root)
    rtl=src/'rtl'/('multi.sv' if k>=3 else 'byte_core.sv')
    print('KIND',k,'rtl',digest(rtl),'lib',digest(lib),'sdc',digest(src/'constraints.tcl'),flush=True)
    Path('abc.constr').write_text('set_driving_cell BUF_X1\nset_load 5.0\n')
    Path('map.ys').write_text(f'''read_slang --top Dot -G KIND={k} -D SYNTHESIS {rtl}
hierarchy -check -top Dot
flatten
opt
stat -width
synth -top Dot -flatten -noabc
dfflibmap -liberty "{lib}"
abc -liberty "{lib}" -constr "abc.constr"
clean
stat -liberty "{lib}"
write_json mapped.json
''')
    s=run(['yosys','-m','slang','-Q','-s','map.ys'],'map.log')
    area=float(re.findall(r'Chip area for module .*?:\s*([.0-9]+)',s)[-1])
    m=json.loads(Path('mapped.json').read_text())['modules']['Dot']
    cells=collections.Counter(c['type'] for c in m['cells'].values())
    Path('cells.json').write_text(json.dumps(cells,sort_keys=True,indent=2))
    Path('net.v').write_text(emit(m,libtypes)[0])
    Path('sta.tcl').write_text('read_liberty {'+str(lib)+'}\nread_verilog net.v\nlink_design Dot\n'+(src/'constraints.tcl').read_text()+'''
check_setup
report_checks -path_delay max -group_path_count 3 -digits 5
report_worst_slack -max -digits 5
report_tns -max -digits 5
exit
''')
    t=run([sta,'-exit','sta.tcl'],'sta.log')
    slack=float(re.search('worst slack max ([-.0-9]+)',t)[1])
    arrival=float(re.search(r'([.0-9]+)\s+data arrival time',t)[1])
    ff=sum(n for c,n in cells.items() if c.startswith('DFF'))
    r=dict(kind=k,cells=sum(cells.values()),ff=ff,area_um2=area,arrival_ns=arrival,setup_ns=slack,required_ns=round(10-slack,5),start=re.search(r'Startpoint: (\S+)',t)[1],end=re.search(r'Endpoint: (\S+)',t)[1])
    print(r,flush=True)
    Path('summary.json').write_text(json.dumps(r,indent=2))
if __name__=='__main__':
    for k in map(int,sys.argv[1:]):one(k)
