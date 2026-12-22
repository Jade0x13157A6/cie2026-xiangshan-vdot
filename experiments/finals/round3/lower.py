"""Preserve original ports, instance bindings & Reset types. Use entire new Chisel bodies."""
from compare import read,norm,parent,d
from pathlib import Path
import sys,os,subprocess,re,shlex,shutil,hashlib
xs=parent.resolve().parents[2]
assert d.name.startswith('r3core.') and d.parent==xs.parents[1]
def scoped(lines):
    return [s for s in lines if s.startswith(('  module ','    input ','    output ')) or re.match(r'^ +inst ',s)]
def body(lines):
    bindings=set(scoped(lines))
    return [s for s in lines if s not in bindings]
replacements={}
for group,top,count in [('alu','VIAluFix',2),('csr','CSR',1),('dec','DecodeUnit',6)]:
    post=norm(dict(read(d/('post'+group+'.fir')))[top])
    raw=norm((d/(top+'.parent')).read_text().splitlines(True))
    if group=='alu':
        assert any('accDot0 =' in s for s in raw) and any('accDot0 =' in s for s in post)
        assert any('node isPair =' in s for s in post)
    else:
        pre=norm(dict(read(d/('pre'+group+'.fir')))[top])
        assert body(pre)==body(raw)
    for i in range(count):
        name=top+('_'+str(i) if i else '')
        orig=norm((d/(name+'.parent')).read_text().splitlines(True))
        assert body(orig)==body(raw),name
        def canon(s):
            if 'inst ' in s and ' of ' in s:return re.sub(r'_\d+$','',s.rstrip())
            if s.startswith('  module '):return re.sub(r'_\d+ :',' :',s)
            return s.replace('input reset : Reset','input reset : UInt<1>')
        assert list(map(canon,scoped(orig)))==list(map(canon,scoped(post))),name
        bindings=dict(zip(scoped(post),scoped(orig)))
        replacements[name.encode()]=(''.join(bindings.get(s,s) for s in post)+'\n').encode()
        print(name,len(orig),len(post),flush=True)
os.chdir(d)
fir=Path('build/rtl/SimTop.fir')
if len(sys.argv)==1:
    digest=hashlib.sha256()
    skip=False
    with (xs/'build/rtl/SimTop.fir').open('rb') as f,fir.open('xb') as out:
        for line in f:
            digest.update(line)
            if line.startswith((b'  module ',b'  extmodule ',b'  public module ',b'  intmodule ')):
                key=line.split(b' :')[0].split()[-1]
                skip=key in replacements
                if skip:out.write(replacements.pop(key))
            if not skip:out.write(line)
    assert not replacements
    assert digest.hexdigest()=='f5d99e3f0f1e91098770a69540b7190e3ed80662f9b23753a5e37813382bf128'
    print('baseline SHA256',digest.hexdigest(),flush=True)
    shutil.copytree(xs/'build/generated-src','build/generated-src')
    for f in ('chisel_db.cpp','constantin.cpp','chisel_db.h','constantin.h','constantin.hpp','constantin.txt'):
        if (xs/'build'/f).exists():shutil.copy2(xs/'build'/f,'build')
cmd=['/usr/bin/time','-v','-o','lower.time',str(Path.home()/'.cache/llvm-firtool/1.62.1/bin/firtool'),str(fir),'--split-verilog','-o','build/rtl','--repl-seq-mem','--repl-seq-mem-file=SimTop.sv.conf','-O=release','--disable-annotation-unknown','--lowering-options=explicitBitcast,disallowLocalVariables,disallowPortDeclSharing,locationInfoStyle=none','--ignore-read-enable-mem','--mlir-disable-threading','--strip-debug-info']
print(shlex.join(cmd),flush=True)
subprocess.run(cmd,check=True)
