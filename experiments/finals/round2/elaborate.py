"""Compile only the two Scala classes over the cached Mill build, then re-elaborate SimTop."""
from pathlib import Path
import tempfile,subprocess,json,os,shlex,sys
root=Path('../../..').resolve()
xs=root/'xs-env/XiangShan'
d=Path(tempfile.mkdtemp(prefix='r2core.',dir=root))
print(d,flush=True)
os.environ.update(NOOP_HOME=str(d),NEMU_HOME=str(xs.parent/'NEMU'),AM_HOME=str(xs.parent/'nexus-am'),MALLOC_ARENA_MAX='2')
(d/'build/rtl').mkdir(parents=True)
for path in ('src','difftest','scripts','rocket-chip','yunsuan','utility','coupledL2'):
    subprocess.run(['rsync','-a','--exclude=.git','--exclude=out','--exclude=build',str(xs/path),str(d)],check=True)
patch=Path('candidate.patch').resolve()
subprocess.run(['git','apply',str(patch)],cwd=d,check=True)
def data(key):
    return json.loads((xs/'out/xiangshan'/f'{key}.json').read_text())['value']
def cp(key):
    return ':'.join(v.split(':',3)[3] for v in data(key))
java=[str(next(Path('/nix/store').glob('*-openjdk-21.0.12*/bin/java'))),'-XX:ActiveProcessorCount=2','-XX:+UseSerialGC','-Xss16m','-Xmx5500m']
args=next(l for l in (xs/'build/time.log').read_text().splitlines() if 'xiangshan.test.runMain top.SimTop' in l).split('runMain ')[1].rstrip('"').split()
for first,end in [('--repl-seq-mem','--num-cores'),('-O=release','--fpga-platform')]:
    a,b=args.index(first),args.index(end)
    args[a:b]=[' '.join(args[a:b])]
files=[str(Path('src/main/scala/xiangshan/backend/fu/wrapper')/f) for f in ('VIAluFix.scala','CSR.scala')]
for step,opts in [('compile',['-cp',cp('scalaCompilerClasspath'),'scala.tools.nsc.Main','-cp',cp('runClasspath'),*data('allScalacOptions'),*files]),('elaborate',['-cp','.:'+cp('test/runClasspath'),*args])]:
    if step=='elaborate' and '--overlay-only' in sys.argv:
        (d/'elaborate.cmd').write_text(shlex.join(['/usr/bin/time','-v','-o',step+'.time']+java+opts))
        break
    cmd=['/usr/bin/time','-v','-o',step+'.time']+java+opts
    (d/(step+'.cmd')).write_text(shlex.join(cmd))
    print(step,flush=True)
    subprocess.run(cmd,cwd=d,check=True)
