"""Reconstruct tracked upstream sources by commit. No use of local working-tree changes."""
import argparse,subprocess as sp,hashlib,os,re,json,shlex
from pathlib import Path
pkg=Path(__file__).resolve().parent
patch=pkg/'patches'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
roots={'xs-env':'.','xiangshan':'XiangShan','rocket-chip':'XiangShan/rocket-chip','yunsuan':'XiangShan/yunsuan','nemu':'NEMU','nexus-am':'nexus-am'}
local_pins={name:(patch/'base'/(name+'-base.txt')).read_text().strip() for name in roots}
deps={'NEMU/resource/softfloat/repo':'a0c6494cdc11865811dec815d5c0049fba9d82a8','NEMU/resource/nanopb':'e49c19c5ca9e933f3acbcb9b80dfd1d448630b79'}
def git(repo,*args):
    return sp.check_output(['git','-C',repo,*args],text=True).strip()
def materialize(src,dst,rev):
    print('git archive',src,rev,flush=True)
    dst.mkdir(parents=True,exist_ok=True)
    assert not list(dst.iterdir()),dst
    with sp.Popen(['git','-C',src,'archive',rev],stdout=sp.PIPE) as archive:
        sp.run(['tar','-x','-C',dst],stdin=archive.stdout,check=True)
        assert archive.wait()==0
def prepare(src,dst,variant,hardware=False,local=False):
    versions=local_pins if local else json.loads((patch/"upstream/pins.json").read_text())
    if not __debug__:raise RuntimeError('Python assertions must be enabled')
    lock=json.loads((pkg/'dependencies.json').read_text())
    assert versions==lock['local_base' if local else 'public']
    assert deps==lock['reference']
    if dst.exists():raise FileExistsError(dst)
    if any((p/'.git').exists() for p in dst.parents):raise ValueError('output must be outside an existing Git tree')
    sp.run(['sha256sum','-c','SHA256SUMS'],cwd=patch/'base',check=True)
    for name,p in roots.items():
        revision=versions[name]
        if name!='xs-env':
            parent=Path(p).parent
            ref=git(src/parent,'ls-tree',versions[next(x for x,q in roots.items() if q==str(parent))],Path(p).name)
            assert ref.split()[2]==revision,(p,ref)
        materialize(src/p,dst/p,revision)
    for file in ('flake.lock','flake.nix'):assert sha(dst/file)==lock[file]
    for path,revision in deps.items():materialize(src/path,dst/path,revision)
    if hardware:
        pins={}
        for name,paths in [('xs-env',['DRAMsim3']),('xiangshan',['difftest','huancun','fudian','utility','coupledL2','openLLC','src/main/resources/aia']),('rocket-chip',['hardfloat','cde'])]:
            root=roots[name]
            for p in paths:
                ref=git(src/root,'ls-tree',versions[name],p).split()
                assert ref[1]=='commit',ref
                sub=Path(root)/p
                pins[str(sub)]=ref[2]
                materialize(src/sub,dst/sub,ref[2])
        for parent,rel in [('XiangShan/openLLC','openNCB'),('DRAMsim3','ext/SuperLU_MT_3.1')]:
            rev=git(src/parent,'ls-tree',pins[parent],rel).split()[2]
            pins[parent+'/'+rel]=rev
            materialize(src/parent/rel,dst/parent/rel,rev)
        assert pins==lock['hardware']
        (dst/'hardware.json').write_text(json.dumps(pins,indent=2))
    touched=set()
    def apply(name,f):
        p=dst/roots[name]
        print('git apply',name,f,flush=True)
        for arg in (['--check'],[]):
            sp.run(['git','apply','--no-index',*arg,str(f)],cwd=p,check=True)
        for file in re.findall(r'^\+\+\+ b/([^\t\n]+)',f.read_text(),re.M):
            touched.add((p/file).relative_to(dst))
    if not local:
        for name in list(roots)[1:]:apply(name,patch/'upstream'/(name+'.patch'))
    for name in list(roots)[1:]:apply(name,patch/'base'/(name+'.patch'))
    apply('xiangshan',patch/'precision.patch')
    if variant=='pair':
        for name,f in [('rocket-chip','rocket-chip'),('yunsuan','yunsuan'),('xiangshan','xs'),('nemu','pair-nemu')]:
            apply(name,patch/'dual'/(f+'.patch'))
    if hardware:
        # The hardware Makefile records git log and git diff in generated RTL.
        # Populate only the new repository with the exact base commit and index.
        tree=dst/'XiangShan'
        git(tree,'init','--quiet')
        git(tree,'fetch','--no-tags','--depth=1',str(src/'XiangShan'),versions['xiangshan'])
        git(tree,'update-ref','--no-deref','HEAD',versions['xiangshan'])
        git(tree,'read-tree',versions['xiangshan'])
    manifest={str(p):sha(dst/p) for p in sorted(touched)}
    baseline=json.loads((pkg/(variant+'.json')).read_text())
    assert all(manifest[k]==h for k,h in baseline.items())
    file=pkg/(('' if local else 'public-')+variant+'.json')
    print(json.dumps(manifest,indent=2))
    assert manifest==json.loads(file.read_text()),file
    (dst/'patched.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('PASS',variant,len(manifest),'source files',dst,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('source',type=Path,help='existing xs-env git checkout with pinned submodules')
    a.add_argument('output',type=Path,help='new directory outside any existing Git repository')
    a.add_argument('variant',choices=['fixed','pair'],default='pair',nargs='?')
    a.add_argument('--hardware',action='store_true',help='materialize build submodules by gitlink')
    a.add_argument('--local',action='store_true',help='start from the project VDOT commits instead of public ancestors')
    args=a.parse_args()
    prepare(args.source.resolve(),args.output.resolve(),args.variant,args.hardware,args.local)
