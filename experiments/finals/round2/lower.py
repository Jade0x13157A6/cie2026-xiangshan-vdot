"""Incrementally elaborate a complete SimTop FIRRTL; splice only Chisel-generated statements."""
from pathlib import Path
import sys,os,subprocess,re,shlex,shutil,hashlib
d=Path(sys.argv[1]).resolve()
xs=Path('../../../xs-env/XiangShan').resolve()
os.chdir(d)
assert d.name.startswith('r2core.') and d.parent==xs.parents[1]
def select(name,begin,end):
    src=Path(name+'.fir').read_text()
    assert src.count(begin)==1
    i=src.index(begin)
    return src[i:src.index(end,i)]
alu=select('alu','    node _io_out_bits_ctrl_exceptionVec_2_T =','    connect io.out.bits.ctrl.exceptionVec[2],')
assert len(alu.splitlines())==5
csr=select('csr','    node _isDotFault_T =','    connect csrMod.io.fetchMalTval,')
csr=re.sub(r'\b_T\b|\b_T_(?=\d)',lambda m:'r2fault'+m[0],csr)
assert 'connect csrMod.io.trapInst.bits, io.csrio.exception.bits.instr' in csr
fir=Path('build/rtl/SimTop.fir')
if len(sys.argv)==2:
    a=b=0
    digest=hashlib.sha256()
    with (xs/'build/rtl/SimTop.fir').open('rb') as f,fir.open('xb') as out:
        for line in f:
            digest.update(line)
            if line.startswith(b'    node _io_out_bits_ctrl_exceptionVec_2_T = or(mgu.io.out.illegal, vdotIllegal)'):
                for j in range(1,5):
                    item=next(f)
                    digest.update(item)
                    assert item.startswith(f'    node _io_out_bits_ctrl_exceptionVec_2_T_{j} ='.encode())
                out.write(alu.encode())
                a+=1
                continue
            out.write(line)
            if line.startswith(b'    connect csrMod.io.trapInst.valid, trapInstMod.io.currentTrapInst.valid'):
                out.write(csr.encode())
                b+=1
    assert (a,b)==(2,1)
    assert digest.hexdigest()=='f5d99e3f0f1e91098770a69540b7190e3ed80662f9b23753a5e37813382bf128', 'unverified parent SimTop.fir'
    print('baseline SHA256',digest.hexdigest(),'ALU blocks',a,'CSR',b,flush=True)
    shutil.copytree(xs/'build/generated-src','build/generated-src')
    for f in ('chisel_db.cpp','constantin.cpp','chisel_db.h','constantin.h','constantin.hpp','constantin.txt'):
        if (xs/'build'/f).exists():shutil.copy2(xs/'build'/f,'build')
cmd=['/usr/bin/time','-v','-o','lower.time',str(Path.home()/'.cache/llvm-firtool/1.62.1/bin/firtool'),str(fir),'--split-verilog','-o','build/rtl','--repl-seq-mem','--repl-seq-mem-file=SimTop.sv.conf','-O=release','--disable-annotation-unknown','--lowering-options=explicitBitcast,disallowLocalVariables,disallowPortDeclSharing,locationInfoStyle=none','--ignore-read-enable-mem','--mlir-disable-threading','--strip-debug-info']
print(shlex.join(cmd),flush=True)
subprocess.run(cmd,check=True)
