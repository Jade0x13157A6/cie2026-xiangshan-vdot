"""Static checks on entry points and release completeness only. No experiment replay."""
from pathlib import Path
import json,re,sys,subprocess,csv,xml.etree.ElementTree as ET
root=Path(sys.argv[1]).resolve()
for f in root.glob('*.sh'):
    subprocess.run(['bash','-n',f],check=True)
for f in [*root.glob('*.py'),*root.glob('src/*.py')]:
    compile(f.read_text(),str(f),'exec')
for f in root.glob('*.md'):
    for path in re.findall(r'\]\(([^)]+)\)',f.read_text()):
        if '://' not in path:assert (root/path).exists(),(f,path)
for f in root.glob('plots/*.svg'):ET.parse(f)
rows=list(csv.reader((root/'data/coverage.csv').open()))
assert len(rows)==23 and all(len(r)==7 and set(r[1:6])<=set('PXNU') for r in rows[1:])
assert len(json.loads((root/'dependencies.json').read_text())['hardware'])==12
if (root/'archive.sha256').exists():
    for path in ['runtime/fixed-emu','runtime/pair-emu','runtime/NEMU/build/riscv64-nemu-interpreter-so','runtime/NEMU/.config','runtime/stories260K.bin','runtime/tok512.bin','reference/constantin.txt']:
        assert (root/path).is_file(),path
    names={l.split('  ',1)[1] for l in (root/'archive.sha256').read_text().splitlines()}
    assert names=={str(f.relative_to(root)) for f in root.rglob('*') if f.is_file() and f!=root/'archive.sha256'}
print('PASS entry syntax, documentation links, SVG, dependency list, matrix schema, file inventory')
