"""Single-layout ACC deployment check. Measure actual linked linear data and file sizes."""
from pathlib import Path
import tempfile,re,subprocess,sys,hashlib
from forward import source
root=Path(tempfile.mkdtemp(prefix='r2single.',dir=Path('../../..').resolve()))
print(root,flush=True)
(root/'path').write_text(str(root))
for variant in ('dense','mixed'):
    src,ref=source(variant,2,False)
    src,n=re.subn(r'^static const uint8_t t\d+\[\].*\n','',src,flags=re.M)
    assert n==36
    src,n=re.subn(r',(t\d+),(s\d+),',r',0,\2,',src)
    assert n==36
    a=src.index('static __attribute__((noinline)) void rvvout')
    src=src[:a]+src[src.index('static __attribute__((noinline)) void denseacc',a):]
    a=src.index(' if(!mode){\n   for(int j=0;j<m->rp;j+=16)')
    src=src[:a]+' {\n'+src[src.index('   for(int b=0;b<m->rp/8;b++){',a):]
    src=src.replace('static float logits[512], ref_logits','static float logits[512];static volatile float ref_logits')
    src=src.replace('for(int mode=0;mode<2;mode++)','for(int mode=1;mode<2;mode++)')
    src=src.replace('if(!mode)ref_logits[pos][i]=logits[i];','ref_logits[pos][i]=logits[i];')
    src=src.replace('else if(ref_logits[pos][i]!=logits[i]){printf("FAIL %d %d\\n",pos,i);return 1;}','')
    assert 'rvvout(' not in src and 'ref_logits[pos][i]!=' not in src
    (root/(variant+'.c')).write_text(src)
    (root/(variant+'-greedy-opt.bin')).write_bytes(ref)
    # Use the same binary loader and all-logits Host comparison, but label the single mode.
    runner=Path('nemu.py').read_text().replace('both layouts','single layout ACC')
    log=subprocess.check_output([sys.executable,'-B','-c',runner,str(root/'path'),variant],text=True,stderr=subprocess.STDOUT)
    print(log,flush=True)
    d=Path(log.splitlines()[0])
    sizes={}
    nm=subprocess.check_output(['riscv64-unknown-elf-nm','-S',str(d/'model.elf')],text=True)
    (root/(variant+'.nm')).write_text(nm)
    for l in nm.splitlines():
        p=l.split()
        if len(p)==4 and re.fullmatch(r'[tds]\d+|order',p[-1]):sizes[p[-1]]=int(p[1],16)
    assert not any(x.startswith('t') for x in sizes)
    assert len(sizes)==72+(variant=='mixed') and sum(sizes.values())==(275904 if variant=='mixed' else 277376)
    print(variant,'linear bytes',sum(sizes.values()),'flat guest bytes',(d/'model.bin').stat().st_size,flush=True)
