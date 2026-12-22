from pathlib import Path
import os,shlex,subprocess as sp
d=Path(os.environ['R7'])
os.environ.update(NOOP_HOME=str(d),MALLOC_ARENA_MAX='2')
def run(name,*args):
    cmd=shlex.split((d/(name+'.cmd')).read_text().replace('ActiveProcessorCount=2','ActiveProcessorCount=1').replace('-Xmx3200m','-Xmx2304m'))
    print(name,args,flush=True)
    sp.run(cmd+list(args),cwd=d,check=True)
run('compiler',*(d/'scala.list').read_text().splitlines(),'src/main/scala/xiangshan/backend/decode/DecodeUnit.scala','Units.scala')
print('SCALA PASS',flush=True)
run('run','top.Units','--config','KunminghuV2Config','post')
print('CHIRRTL PASS')
