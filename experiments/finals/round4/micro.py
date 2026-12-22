from runner import *
def guest(root,script,*args):
    build=root/('build-'+script+'-'+('-'.join(args) or 'base'))
    cmd=['bash','core.sh','round4/'+script+'.py',*args]
    env=dict(os.environ,BUILD_ONLY='1',PYTHONDONTWRITEBYTECODE='1')
    with build.open('xb') as f:
        print('BUILD_ONLY=1',shlex.join(cmd),file=sys.stderr)
        sp.run(cmd,stdout=f,stderr=sp.STDOUT,check=True,env=env)
    d=Path(next(l for l in build.read_text().splitlines() if l.startswith(str(ws/'core-pilot.'))))
    return d/'build/pilot-riscv64-xs.bin'
if __name__=='__main__':
    root=Path(sys.argv[-1])
    for spec in sys.argv[1:-1]:
        s,*a=spec.split(',')
        run(root,s+''.join(a),guest(root,s,*a),limit=300000)
