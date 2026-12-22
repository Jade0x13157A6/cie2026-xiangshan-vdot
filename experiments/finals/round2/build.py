"""Reconstruct the archived simulator command with tracing disabled and one simulation thread."""
from pathlib import Path
import os,subprocess,sys,shlex,re
xs=Path(os.environ['NOOP_HOME']).resolve()
d=Path(sys.argv[1]).resolve()
assert d.parent==xs.parents[1] and d.name.startswith('r2core.')
os.environ.update(NOOP_HOME=str(d),MALLOC_ARENA_MAX='2')
os.chdir(d)
rtl=Path('build/rtl')
assert (rtl/'SimTop.sv').exists() and (rtl/'CSR.sv').exists()
assert 'io_csrio_exception_bits_instr' in (rtl/'CSR.sv').read_text()
def run(step,cmd):
    print(step,shlex.join(cmd),flush=True)
    subprocess.run(['/usr/bin/time','-v','-o',step+'.time',*cmd],check=True)
if len(sys.argv)==2:
    assert not Path('build/emu-compile').exists()
    run('mem',['bash','scripts/gen_sep_mem.sh','./scripts/vlsi_mem_gen','build/rtl/SimTop.sv.conf','build/rtl'])
    for f in rtl.glob('*.sv'):
        s=f.read_text()
        t=s.replace('$fatal','xs_assert_v2(`__FILE__, `__LINE__)').replace('$error(',"$fwrite(32'h80000002, ")
        if s!=t:f.write_text(t)
    line=next(l for l in (xs/'build/time.log').read_text().splitlines() if 'timed: "verilator ' in l)
    line=line.split('timed: "')[1].rstrip('"').replace(str(xs),str(d))
    line=line.replace('-DENABLE_FST -DEMU_THREAD=2','-DEMU_THREAD=1').replace('--trace-fst --threads 2 --threads-dpi all','--threads 1')
    line=line.replace('-CFLAGS $(PGO_CFLAGS) -LDFLAGS $(PGO_LDFLAGS) ','')
    pre,tail=line.split(' -CFLAGS ')
    flags,tail=tail.split(' -LDFLAGS ')
    ld,tail=tail.split(' -o ')
    cmd=pre.split()+['-CFLAGS',flags,'-LDFLAGS',ld,'-o']+tail.split()
    assert '-DBASIC_DIFFTEST_ONLY' in flags and '+define+DIFFTEST' in cmd
    for f in cmd:
        if f.endswith(('.cpp','.v','.sv')): assert Path(f).is_file(),f
    run('verilate',cmd)
run('link',['make','-s','-j2','VM_PARALLEL_BUILDS=1','OPT_SLOW=-O0','OPT_FAST=-O2','-C','build/emu-compile','-f','VSimTop.mk'])
assert Path('build/emu').is_file()
