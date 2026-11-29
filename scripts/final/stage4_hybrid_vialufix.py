#!/usr/bin/env python3
"""Temporary Chisel candidate generation; restore source after both generations."""
import argparse, difflib, os, re, shutil, subprocess, time
from pathlib import Path

OLD = '''  private val accDot0 = Mux(isDenseVdotAcc, vdotSum32.asUInt, sparseGroup0)
  private val sparseAcc0 = (accDot0 + oldVd(31, 0))(31, 0)'''
NEW = '''  // Hybrid-width CSA: resolve the signed 19-bit groups before extending.
  // Dense ACC uses both groups; sparse ACC uses the low group only.
  private val accGroup1 = Mux(isSparseVdot, 0.U(32.W), sparseGroup1)
  private val accSum0 = sparseGroup0 ^ accGroup1 ^ oldVd(31, 0)
  private val accCarry0 = ((sparseGroup0 & accGroup1) |
    (sparseGroup0 & oldVd(31, 0)) | (accGroup1 & oldVd(31, 0))) << 1
  private val sparseAcc0 = (accSum0 + accCarry0(31, 0))(31, 0)'''

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot')
    p.add_argument('--generate',action='store_true')
    a=p.parse_args()
    root=a.root.resolve(); xs=root/'xs-env/XiangShan'
    src=xs/'src/main/scala/xiangshan/backend/fu/wrapper/VIAluFix.scala'
    original=src.read_bytes(); s=original.decode(); assert s.count(OLD)==1,'Unexpected RTL; no changes made'
    assert 'private val sparseAcc1 = (sparseGroup1 + oldVd(63, 32))(31, 0)' in s
    candidate=s.replace(OLD,NEW,1)
    print(''.join(difflib.unified_diff(s.splitlines(True),candidate.splitlines(True),fromfile='current',tofile='hybrid_shared')),flush=True)
    if not a.generate:
        print('DRY RUN PASS; no source changed. Use --generate for module generation.'); return
    assert shutil.which('mill'),'Enter existing Nix shell first'
    assert (xs/'src/main/scala/top/VdotCsaMain.scala').is_file()
    out=root/'cie2026-jade-vdot/results/stage4'/('vialufix-hybrid-'+time.strftime('%Y%m%d-%H%M%S'))
    out.mkdir(parents=True,exist_ok=False)
    (out/'VIAluFix.current.scala').write_bytes(original)
    (out/'VIAluFix.hybrid.scala').write_text(candidate)
    (out/'hybrid.patch').write_text(''.join(difflib.unified_diff(s.splitlines(True),candidate.splitlines(True),fromfile='current',tofile='hybrid_shared')))
    build=xs/'build/vdot-csa'; saved=out/'previous-vdot-csa'
    if build.exists(): build.rename(saved)
    env=os.environ.copy()
    env['JAVA_TOOL_OPTIONS']=(env.get('JAVA_TOOL_OPTIONS','')+' -Xmx5g -XX:ActiveProcessorCount=3').strip()
    try:
        for name,code in [('current',original),('hybrid',candidate.encode())]:
            assert not build.exists(),build
            src.write_bytes(code)
            print(f'=== Generating {name} VIAluFix ===',flush=True)
            cmd=['nice','-n','10','timeout','--kill-after=15s','900','/usr/bin/time','-v','-o',str(out/f'{name}.resource.txt'),'mill','-i','xiangshan.runMain','top.VdotCsaMain','--config','KunminghuV2Config']
            log=out/f'{name}.generate.log'
            with log.open('w') as f:
                result=subprocess.run(cmd,cwd=xs,env=env,stdout=f,stderr=subprocess.STDOUT)
            if result.returncode:
                print(log.read_text(errors='replace')[-5000:]); raise RuntimeError(f'Generation failed: {log}')
            assert build.is_dir(), f'Expected generation directory missing: {build}'
            dest=out/name; build.rename(dest)
            files=sorted(f for f in dest.rglob('*') if f.is_file() and f.suffix in ('.v','.sv'))
            assert files and any(re.search(r'\bmodule\s+VIAluFix\s*[(#]',f.read_text(errors='replace')) for f in files), 'VIAluFix module not found'
            print('\n'.join(str(f.relative_to(out)) for f in files),flush=True)
            print(f'{name} GENERATION PASS',flush=True)
    finally:
        src.write_bytes(original)
        if build.exists(): build.rename(out/'incomplete-vdot-csa')
        if saved.exists(): saved.rename(build)
        print('ORIGINAL XIANGSHAN SOURCE RESTORED',flush=True)
        print('Results:',out,flush=True)
    assert src.read_bytes()==original
    print('BOTH VIAluFix GENERATIONS PASS (no whole-core rebuild)')

if __name__=='__main__': main()
