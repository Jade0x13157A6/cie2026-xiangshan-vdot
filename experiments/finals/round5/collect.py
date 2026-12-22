"""One-time capture from unmodified round 4. Not needed for reproduction."""
import shutil,json,gzip,hashlib
from pathlib import Path
src=Path('round4')
dst=Path('round5')
shutil.copytree(src/'reference',dst/'reference')
shutil.copyfile('../../../models/stories260K/model.sha256',dst/'reference/model.sha256')
for case in ['perf2','kv6','kv16']:
    p=src/'logs'/('freeze.ktOOGuGh' if case=='perf2' else 'greedy.K1xWZqtl')/case
    out=dst/'artifacts'/case
    out.mkdir()
    m=json.loads((p/'manifest.json').read_text())
    elf=Path(m['elf'])
    main=elf.parent.parent/'main.c'
    (dst/'src'/(case+'.c.gz')).write_bytes(gzip.compress(main.read_bytes(),1,mtime=0))
    shutil.copyfile(main.parent/'Makefile',dst/'src/Makefile')
    m['elf']='pilot.elf'
    m.pop('cmd')
    m['source_sha']=hashlib.sha256(main.read_bytes()).hexdigest()
    shutil.copyfile(elf,out/'pilot.elf')
    m['binaries']={k:m['binaries'][k] for k in (['old','swg','u16','rv2','zero'] if case=='perf2' else ['zero','rv2'])}
    for k in m['binaries']:shutil.copyfile(p/(k+'.bin'),out/(k+'.bin'))
    (out/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
