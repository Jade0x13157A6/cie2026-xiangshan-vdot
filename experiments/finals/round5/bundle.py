"""Publish a new, independent LOCAL snapshot. Never changes an earlier snapshot."""
import sys,shutil,hashlib,subprocess,re,time
from pathlib import Path
src=Path(__file__).resolve().parent
def sha(f):
    h=hashlib.sha256()
    with f.open('rb') as stream:
        while b:=stream.read(1024*1024):
            h.update(b)
            time.sleep(.015)
    return h.hexdigest()
def manifest(root,files,filename):
    with (root/filename).open('x') as out:
        for f in sorted(files):
            assert f.is_file() and not f.is_symlink(),f
            print(sha(f)+'  '+str(f.relative_to(root)),file=out)
def main(dst,base,pdk):
    if dst.exists() or src in dst.parents:raise ValueError('new directory outside package required')
    dst.mkdir()
    out=dst/'round5';out.mkdir()
    for x in ['src','reference','artifacts','evidence','data','plots','patches']:
        shutil.copytree(src/x,out/x)
    for x in ('README.md PHYSICAL.md COVERAGE.md dependencies.json public-pair.json public-fixed.json fixed.json pair.json run.sh fetch.sh clean.py audit.py plots.py build.sh images.py replay.py standalone.sh diff.sh check_runs.py map.py energy.py ppa.py pdk.sha pdk.sh physical.sh physical.tcl constraints.tcl post.py view.sh view.tcl legacy.py bundle.py lint_release.py').split():
        shutil.copy2(src/x,out/x)
    runtime=out/'runtime'
    (runtime/'NEMU/build').mkdir(parents=True)
    for a,b in [('r3core.nf7hgw5e/build/emu','pair-emu'),('r2core.h79b0l4i/build/emu','fixed-emu'),('r3ref.al1h9bqm/build/riscv64-nemu-interpreter-so','NEMU/build/riscv64-nemu-interpreter-so'),('r3ref.al1h9bqm/.config','NEMU/.config'),('models/stories260K/stories260K.bin','stories260K.bin'),('models/stories260K/tok512.bin','tok512.bin')]:
        shutil.copy2(base/a,runtime/b)
    libs=runtime/'lib'
    libs.mkdir()
    def read(*cmd):return subprocess.check_output(cmd,text=True)
    elf=runtime/'pair-emu'
    loader=Path(re.search(r'interpreter: (.+?)\]',read('readelf','-l',elf))[1])
    shutil.copy2(loader,libs/loader.name)
    for name,file in re.findall(r'(?m)^\s*(\S+) => (\S+) \(',read(loader,'--list',elf)):
        assert name==Path(name).name and file.startswith('/nix/store/'),file
        shutil.copy2(file,libs/name)
    assert len(list(libs.iterdir()))==11
    for v,folder,names in [('fixed','global.svuQm4W3',['floor','placed','tree']),('pair','low.9rXBW8T8',['floor'])]:
        c=out/'checkpoints'/v
        c.mkdir(parents=True)
        for tag in names:
            shutil.copy2(src/'logs'/folder/v/(tag+'.odb'),c/(tag+'.odb'))
    (out/'pdk').mkdir()
    for line in (src/'pdk.sha').read_text().splitlines():
        expected,name=line.split()
        shutil.copy2(pdk/name,out/'pdk'/name)
    # Frozen distributions include the data and programs, never the active campaign logs.
    files=[f for f in out.rglob('*') if f.is_file()]
    manifest(out,files,'archive.sha256')
    print('Local release',out,len(files),'files',sum(f.stat().st_size for f in files),'bytes')
    print('archive.sha256',sha(out/'archive.sha256'))
if __name__=='__main__':main(*[Path(x).resolve() for x in sys.argv[1:]])
