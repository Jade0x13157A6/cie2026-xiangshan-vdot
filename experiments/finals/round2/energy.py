"""Call the original matched activity flow on three archived VIAluFix netlists."""
import sys,tempfile,hashlib,subprocess
from pathlib import Path
src=Path('../../scripts/final/stage4_workload_energy.py')
ws=Path('../../..').resolve()
d=Path(tempfile.mkdtemp(prefix='r2energy.',dir=ws))
print(d,flush=True)
base=d/'cie2026-jade-vdot/results/stage4/final-ppa-matched'
base.mkdir(parents=True)
(base/'gate-pilot').symlink_to(Path('../../results/stage4/final-ppa-matched/gate-pilot').resolve())
for v,sub in [('stage4','ppa.0C3Znm/map'),('fixed','ppa.qc8DsO/fixed'),('isolate','ppa.5q1ClG/isolate')]:
    for s in ['.sta.v','.sta.tcl','.mapped.json']:
        path=ws/sub/(v+s)
        (base/path.name).symlink_to(path)
        print(path,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
    assert str(ws/sub/(v+'.sta.v')) in (base/(v+'.sta.tcl')).read_text()
text=src.read_text().replace("('stage3','stage4')","('stage4','fixed','isolate')")
text=text[:text.index("    for kind in ('dense','sparse'):\n        e3=")]+text[text.index("    text='\\n'.join(lines)"):]
text=text.replace('raw.unlink(missing_ok=True)','assert not raw.exists()').replace('; raw.unlink()','')
(d/'power.py').write_text(text)
subprocess.run([sys.executable,'power.py','--root',str(d),'--cases',sys.argv[1]],cwd=d,check=True)
