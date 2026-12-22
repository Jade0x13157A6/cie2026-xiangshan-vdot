"""Split timing of a fixed DenseACC/SparseACC mode further by precision."""
from pathlib import Path
from inputs import host,run as archive
import subprocess,re,os,shutil
src=archive('int4')
sta=os.getenv('STA_BIN') or shutil.which('sta') or '/nix/store/3w50bq2pdjvn3sapk4j221phjhdmbcnd-opensta/bin/sta'
assert (src/'fold_hi-3.tcl').is_file()
for top in ['fold_lo','fold_hi']:
    for precision,mode in [(0,1),(0,3),(1,1)]:
        cmd=(src/f'{top}-{mode}.tcl').read_text().replace('check_setup',f'set_case_analysis {precision} [get_ports int4]\ncheck_setup')
        name=f'{top}-p{precision}-m{mode}'
        with (src/(name+'.tcl')).open('x') as out:out.write(cmd)
        s=subprocess.check_output([sta,'-exit',name+'.tcl'],cwd=src,text=True,stderr=subprocess.STDOUT)
        (src/(name+'.log')).write_text(s)
        assert not re.search('(?i)unconstrained endpoint|no paths found|error:|not found',s)
        delay=10-float(re.search(r'(?im)^\s*worst slack(?:\s+max)?\s+([-+]?\d+(?:\.\d+)?)',s)[1])
        print(name,round(delay,4))
