"""Generate matching pre/post FIR modules for verified incremental elaboration."""
from pathlib import Path
import shlex,subprocess as sp,sys,os
d=Path(Path('round3/logs/overlay.log').read_text().splitlines()[0])
os.environ['NOOP_HOME']=str(d)
src=(d/'src/main/scala/top/VdotCsaMain.scala').read_text()
a=src.index('    Generator.execute(')
src=src[:a]+'''    def save(name: String, gen: => chisel3.RawModule): Unit = {
      val txt = circt.stage.ChiselStage.emitCHIRRTL(gen)
      java.nio.file.Files.writeString(java.nio.file.Path.of(args.last+name+".fir"),txt)
    }
    save("alu",new VIAluFix(FuConfig.VialuCfg)(moduleConfig))
    save("csr",new xiangshan.backend.fu.wrapper.CSR(FuConfig.CsrCfg)(moduleConfig))
    save("dec",new xiangshan.backend.decode.DecodeUnit()(moduleConfig))
  }
}
'''
(d/'Units.scala').write_text(src.replace('object VdotCsaMain','object Units').replace('args ++ Array','args.init ++ Array'))
cc=shlex.split((d/'compiler.cmd').read_text())
run=shlex.split((d/'run.cmd').read_text())
sp.run(cc+['Units.scala'],cwd=d,check=True)
for version in ('post','pre'):
    cmd=run.copy()
    if version=='pre':
        cp=cmd.index('-cp')+1
        assert cmd[cp].startswith('.:')
        cmd[cp]=cmd[cp][2:]+':.'
    sp.run(cmd+['top.Units','--config','KunminghuV2Config',version],check=True,cwd=d)
