"""Isolated source tree. Apply round 2 first, then emit the new incremental patches."""
from pathlib import Path
import tempfile,subprocess as sp,sys,os,re,difflib,shlex,json
ws=Path('../../..').resolve()
xs=ws/'xs-env/XiangShan'
d=Path(tempfile.mkdtemp(dir=ws,prefix='r3core.'))
print(d,flush=True)
os.environ.update(NOOP_HOME=str(d),MALLOC_ARENA_MAX='2')
(d/'build/rtl').mkdir(parents=True)
for path in ('src','difftest','scripts','rocket-chip','yunsuan','utility','coupledL2'):
    sp.run(['rsync','-a','--exclude=.git','--exclude=out','--exclude=build',str(xs/path),str(d)],check=True)
sp.run(['git','apply',str(Path('candidate.patch').resolve())],cwd=d,check=True)
files=[]
patches={}
def update(path,*changes):
    p=d/path
    old=s=p.read_text()
    for a,b in changes:
        assert s.count(a)==1,(a,s.count(a))
        s=s.replace(a,b)
    p.write_text(s)
    root='xs' if path.startswith('src/') else path.split('/')[0]
    name=path if root=='xs' else path.split('/',1)[1]
    patches.setdefault(root,[]).extend(difflib.unified_diff(old.splitlines(True),s.splitlines(True),'a/'+name,'b/'+name))
    files.append(path)
rocket='rocket-chip/src/main/scala/rocket/Instructions.scala'
b='src/main/scala/xiangshan/backend/'
y='yunsuan/src/main/scala/yunsuan/'
update(rocket,('  def VDOT_ACC_VV =','  def VDOT2_ACC_VV = BitPat("b1100111??????????000?????1010111")\n  def VDOT_ACC_VV ='))
patterns=re.findall(r'^\s*def\s+(\w+)\s*=\s*BitPat\("b([01?]{32})"\)',(d/rocket).read_text(),re.M)
p=dict(patterns)['VDOT2_ACC_VV']
hits=[n for n,bits in patterns if all(i==j or '?' in (i,j) for i,j in zip(p,bits))]
print(len(patterns),'patterns',hits,flush=True)
assert hits==['VDOT2_ACC_VV']
update(y+'encoding/Opcode/VialuOpcode.scala',('  def vdotacc =','  def vdot2acc = 60.U(width.W)\n  def vdotacc ='))
update(y+'package.scala',('    def vdotacc_vv =','    def vdot2acc_vv = LiteralCat(FMT.VVV, SINT, VialuOpcode.vdot2acc)\n    def vdotacc_vv ='))
update(b+'decode/VecDecoder.scala',('    VDOT_ACC_VV ->','    VDOT2_ACC_VV -> OPIVV(FuType.vialuF, VialuFixType.vdot2acc_vv, T, F, F),\n    VDOT_ACC_VV ->'))
update(b+'decode/DecodeUnit.scala',('(VDOT_ACC_VV === inst.ALL)','(VDOT_ACC_VV === inst.ALL) || (VDOT2_ACC_VV === inst.ALL)'))
update(b+'fu/wrapper/CSR.scala',('(VDOT_ACC_VV === faultWord)','(VDOT_ACC_VV === faultWord) || (VDOT2_ACC_VV === faultWord)'))
update(b+'fu/wrapper/VIAluFix.scala',
 ('private val isDenseVdotAcc = fuOpType === VialuFixType.vdotacc_vv',
 '''private val isPair = fuOpType === VialuFixType.vdot2acc_vv
  private val isDenseVdotAcc = (fuOpType === VialuFixType.vdotacc_vv) || isPair'''),
 ('  private val vdotResult = Cat(0.U((dataWidth - 32).W),\n    Mux(isDenseVdotAcc, sparseAcc0, vdotSum32.asUInt))\n  private val sparseAcc1 = (sparseGroup1 + oldVd(63, 32))(31, 0)',
 '''  // Share the original eight multipliers with lane 0. Gate the second bank
  // outside pair mode. No cross-lane carry and no additional RF ports.
  private val upperWeights = Mux(isPair, vs2(127, 64), 0.U(64.W))
  private val upperOperands = Seq.tabulate(8) { i =>
    val a = vs1(8*i+7, 8*i).asSInt
    val b = upperWeights(8*i+7, 8*i).asSInt
    val v = (a*b).asUInt
    Cat(Fill(vdotWidth - 16, v(15)), v)
  }
  private val upperSum = reduce4(upperOperands.take(4)) + reduce4(upperOperands.drop(4))
  private val pairHi = Cat(Fill(32-vdotWidth, upperSum(vdotWidth-1)), upperSum)
  private val sparseAcc1 = (Mux(isPair, pairHi, sparseGroup1) + oldVd(63, 32))(31, 0)
  private val vdotResult = Cat(0.U((dataWidth - 64).W), Mux(isPair,sparseAcc1,0.U(32.W)),
    Mux(isDenseVdotAcc, sparseAcc0, vdotSum32.asUInt))'''))
for name,lines in patches.items():(d/(name+'.patch')).write_text(''.join(lines))
def data(key):return json.loads((xs/'out/xiangshan'/f'{key}.json').read_text())['value']
def cp(key):return ':'.join(v.split(':',3)[3] for v in data(key))
java=[str(next(Path('/nix/store').glob('*-openjdk-21.0.12*/bin/java'))),'-XX:ActiveProcessorCount=2','-XX:+UseSerialGC','-Xss16m','-Xmx3200m']
run='.:'+cp('runClasspath')
compiler=java+['-cp',cp('scalaCompilerClasspath'),'scala.tools.nsc.Main','-cp',run,*data('allScalacOptions')]
(d/'compiler.cmd').write_text(shlex.join(compiler))
(d/'run.cmd').write_text(shlex.join(java+['-cp','.: '+cp('test/runClasspath')]).replace('.: ','.:'))
for args in (compiler+files,java+['-cp',run,'top.VdotCsaMain','--config','KunminghuV2Config']):
    sp.run(args,cwd=d,check=True)
