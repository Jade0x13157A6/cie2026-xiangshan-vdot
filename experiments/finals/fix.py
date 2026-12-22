"""Compile a local overlay against Mill's existing build, without changing its outputs."""
import sys
from pathlib import Path
import tempfile,subprocess,json,difflib,shutil
xs=Path('../../../xs-env/XiangShan').resolve()
base=Path('src/main/scala/xiangshan/backend/fu/wrapper')
out=Path(tempfile.mkdtemp(prefix='fix.',dir=xs.parents[1]))
print(out,flush=True)
files=[]
patch=''
for name,old,new in [
 ('VIAluFix.scala','((mgu.io.out.illegal || vdotIllegal) && !outVstartGeVl)',
  '(mgu.io.out.illegal && !outVstartGeVl) || vdotIllegal'),
 ('CSR.scala','  csrMod.io.trapInst := trapInstMod.io.currentTrapInst','''  csrMod.io.trapInst := trapInstMod.io.currentTrapInst
  // Metadata and VL faults arise after decode. Use only the faulting ROB entry,
  // even when a younger decode fault is buffered in TrapInstMod.
  private val faultWord = csrIn.exception.bits.instr
  private val isDotFault = {
    import freechips.rocketchip.rocket.Instructions._
    (VDOT_VV === faultWord) || (VDOT_ACC_VV === faultWord) ||
      (VDOT_S24_VV === faultWord) || (VDOT_S24_ACC_VV === faultWord)
  }
  when (csrIn.exception.valid && !csrIn.exception.bits.isInterrupt &&
        csrIn.exception.bits.exceptionVec(EX_II) && isDotFault) {
    csrMod.io.trapInst.valid := true.B
    csrMod.io.trapInst.bits := faultWord
  }''')]:
    src=(xs/base/name).read_text()
    assert src.count(old)==1
    dst=src.replace(old,new)
    if len(sys.argv)>1 and name=='VIAluFix.scala':
        if sys.argv[1]=='isolate':
            dst=dst[:dst.index('  // ACC uses')]+Path('isolate.scala.inc').read_text()+dst[dst.index('  private val outIsVdot'):]
        elif sys.argv[1]=='dense':
            dst=subprocess.check_output(['git','show','0255614d4:'+str(base/name)],cwd=xs,text=True)
        elif sys.argv[1]=='original':
            dst=subprocess.check_output(['git','show','16ae9ddcd:'+str(base/name)],cwd=xs,text=True)
        else:
            raise ValueError(sys.argv[1])
    patch+=''.join(difflib.unified_diff(src.splitlines(True),dst.splitlines(True),'a/'+str(base/name),'b/'+str(base/name)))
    (out/name).write_text(dst)
    files.append(name)
(out/'candidate.patch').write_text(patch)
def data(key):
    return json.loads((xs/'out/xiangshan'/f'{key}.json').read_text())['value']
def cp(key):
    return ':'.join(v.split(':',3)[3] for v in data(key))
java=[str(next(Path('/nix/store').glob('*-openjdk-21.0.12*/bin/java'))),'-XX:ActiveProcessorCount=2','-Xmx2500m']
run='.:'+cp('runClasspath')
for args in [['-version'],['-cp',cp('scalaCompilerClasspath'),'scala.tools.nsc.Main','-cp',run,*data('allScalacOptions'),*files],['-cp',run,'top.VdotCsaMain','--config','KunminghuV2Config']]:
    subprocess.run(java+args,cwd=out,check=True)
