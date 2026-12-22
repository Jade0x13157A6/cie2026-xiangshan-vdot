"""Recompute the evidence cross-checks without a compiler or archived build tree."""
from pathlib import Path
import re,sys,hashlib,gzip,csv,json,statistics,collections
from ppa import save,digest,pkg
e=pkg/'evidence'
def good(p):
    t=p.read_text(errors='replace')
    assert 'HIT GOOD TRAP' in t and 'Difftest enabled' in t,p
    return t
def windows(p):
    return [tuple(map(int,v)) for v in re.findall(r'pos=(\d+) token=(\d+) cycles=(\d+) ins=(\d+)',good(p))]
def audit(out,extra):
    if not __debug__:raise RuntimeError('requires Python assertions')
    out.mkdir(exist_ok=True)
    for case in ('perf2','kv6','kv16'):
        d=pkg/'artifacts'/case
        m=json.loads((d/'manifest.json').read_text())
        assert digest(d/m['elf'])==m['elf_sha']
        assert hashlib.sha256(gzip.decompress((pkg/'src'/(case+'.c.gz')).read_bytes())).hexdigest()==m['source_sha']
        for k,h in m['binaries'].items():assert digest(d/(k+'.bin'))==h
    print('PASS 3 C sources, 3 ELF and 9 RAM images')
    runs=collections.defaultdict(list)
    for f in sorted((e/'perf').glob('*.log')):
        w=windows(f)
        assert [x[:2] for x in w]==[(0,403),(1,407)]
        runs[f.stem.split('-')[-1]].append(tuple(map(sum,zip(*[x[2:] for x in w]))))
    for row in csv.DictReader(open(e/'results.csv')):
        mode=row['mode'];r=runs[mode]
        assert len(r)==int(row['N'])+(mode=='swg')
        assert set(r)=={(int(row['cycles_med']),int(row['ins_med']))}
    assert [p.stem.split('-')[-1] for p in sorted((e/'perf').glob('alternate*'))]==['rv2','zero']*3
    print('PASS 5 modes including 3 alternating rounds and the fixed-core cross-check')
    w=windows(e/'rtl16.log')
    rows=[r for r in csv.DictReader(open(e/'feedback.csv')) if r['length']=='16']
    tok=list(map(int,(pkg/'reference/tokens').read_text().split()))
    assert len(rows)==len(w)==16
    for i,(r,a) in enumerate(zip(rows,w)):
        assert a==(i,tok[i],int(r['cycles']),int(r['minstret']))
        assert int(r['input'])==(tok[i-1] if i else 1) and int(r['output'])==tok[i]
    assert 'PASS all logits, KV, greedy sequence '+str(tok[:16]) in (e/'nemu16.log').read_text()
    print('PASS 16-token RTL and NEMU logs vs Host tokens',tok[:16])
    for n in ('trap','regs','issue','W1','W2'):good(e/('screen.scMMJ605-'+n+'.log'))
    for n in ['attention.py-8','branch.py','regs.py-128','trap.py-corner','trap.py-metadata','trap.py-regular','trap.py-vm']:good(e/'compat'/(n+'.log'))
    assert 'legal instructions 2592 illegal instructions 128480' in (e/'masks65536.log').read_text()
    assert 'PASS directed guest' in (e/'transition-nemu.log').read_text()
    assert digest(pkg/'artifacts/transition.bin') in (e/'transition-nemu.log').read_text()
    assert (e/'rebuild.log').read_text().count('PASS ')==9
    for v in ['fixed','pair']:
        for k in json.loads((pkg/(v+'.json')).read_text()):
            assert f'{v} {k} True' in (e/'source-check.log').read_text()
    # N is a passing standalone-NEMU-only directed case.
    x='N'
    if extra:
        assert 'R5 ALL FIVE PASS' in good(extra)
        x='P'
    # P = supported by named evidence. U = not directly demonstrated here. X = not applicable.
    coverage=[
        ('Signed INT8','PPPPP','regs.py-128 + screen-regs'),
        ('Accumulator wrap','XX'+x*3,'transition including signed boundaries'),
        ('Two independent outputs','XPXPP','branch + regs + screen-regs'),
        ('Zero VL, illegal form','PPPPP','corner (E16) + regular + screen-trap'),
        ('Dense VL=0 legal keep',x+'XXXX','transition'),
        ('SEW, LMUL','PPPPP','regular + screen-trap'),
        ('VL / vstart traps','XPPPP','regular + screen-trap'),
        ('Bad mask vm=0','PPPPP','vm + screen-trap'),
        ('Tail clear, active write','PPPPP','regs + screen-regs whole register'),
        ('Both ta/ma and tu/mu',x*5,'transition mixed chain, compare endpoint'),
        ('Bad 2:4 metadata','XPXPX','metadata'),
        ('All masks, NEMU only','XNXNX','masks65536, earlier 4-op NEMU'),
        ('Register aliases','PPPPP','regs + screen-regs'),
        ('RAW / back to back','PPPPP','branch + screen-issue + regs'),
        ('mcause/mepc/mtval','PPPPP','trap.py + screen-trap'),
        ('CSR and vd on trap','PPPPP','trap.py + screen-trap'),
        ('Branch mode switch','PPPP'+x,'branch + transition'),
        ('Measured mispredict count','UUUUU','no event trace'),
        ('Standard RVV mix','PPPPP','branch + screen + rv2'),
        ('Real GEMV on final DUT','UUPPP','W1/W2 + s24x2, compat workload'),
        ('Full model on final DUT','UUPUP','old/swg + zero'),
        ('16-token feedback + KV','UUUUP','rtl16 + nemu16')]
    save(out,'coverage','scope Dense Sparse DenseACC SparseACC VDOT2ACC evidence',[[n,*v,f] for n,v,f in coverage])
    def dse():
        for l in (e/'wide.log').read_text().splitlines():
            p=l.split()
            if len(p)==7 and '%' not in l and p[0] in ('csa_current','pair4','pair8','single16'):
                q=[s.split() for s in (e/'stream128.log').read_text().splitlines() if s.startswith(p[0]+' ') and 'tasks 128' in s]
                assert [v[1] for v in q]==['1','3']
                yield [p[0],p[1],p[2],q[0][5],q[0][-1],q[1][-1]]
    rows=list(dse())
    assert len(rows)==4,rows
    save(out,'dse','arithmetic area_um2 delay_ns beats_per_128 dense_pJ sparse_pJ',rows)
    print('PASS coverage evidence and independent arithmetic DSE')
if __name__=='__main__':audit(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
