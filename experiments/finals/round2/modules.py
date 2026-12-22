"""Emit changed Chisel units in isolation with exactly the compiled overlay."""
from pathlib import Path
import shlex,subprocess,sys,os
d=Path(sys.argv[1]).resolve()
os.environ.update(NOOP_HOME=str(d))
src=(d/'src/main/scala/top/VdotCsaMain.scala').read_text()
a=src.index('    Generator.execute(')
src=src[:a]+'''    def save(name: String, gen: => chisel3.RawModule): Unit = {
      val txt = circt.stage.ChiselStage.emitCHIRRTL(gen)
      java.nio.file.Files.writeString(java.nio.file.Path.of(name+".fir"),txt)
    }
    save("alu",new VIAluFix(FuConfig.VialuCfg)(moduleConfig))
    save("csr",new xiangshan.backend.fu.wrapper.CSR(FuConfig.CsrCfg)(moduleConfig))
  }
}
'''
(d/'Overlay.scala').write_text(src.replace('object VdotCsaMain','object Overlay'))
cc=shlex.split((d/'compile.cmd').read_text())[4:-2]
java=shlex.split((d/'elaborate.cmd').read_text())[4:]
for args in (cc+['Overlay.scala'],java[:java.index('top.SimTop')]+['top.Overlay','--config','KunminghuV2Config']):
    subprocess.run(args,cwd=d,check=True)
