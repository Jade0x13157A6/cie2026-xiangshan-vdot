"""Offline cross-checks using the archived text, ELF and RAM images. No emu required."""
from pathlib import Path
import csv,hashlib,collections,json,re,statistics,sys,struct
if not __debug__:raise SystemExit('Run without -O')
r=Path(__file__).resolve().parent
logs=r/'logs'
def read(p):return list(csv.DictReader(p.open()))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def windows(p):
    text=(p/'run').read_text()
    assert (p/'PASS').is_file() and (p/'exit').read_text().strip()=='0'
    assert all(t in text for t in ('Difftest enabled','HIT GOOD TRAP','Seed=0 '))
    assert ' -s 0 ' in (p/'command').read_text() and ' --diff ' in (p/'command').read_text()
    return [list(map(int,t)) for t in re.findall(r'mode=(\d+) pos=(\d+) token=(\d+) cycles=(\d+) ins=(\d+)',text)]
def manifest(d):
    m=json.loads((d/'manifest.json').read_text())
    assert sha(d/'pilot-riscv64-xs.elf')==m['elf_sha']
    for k,h in m['binaries'].items():assert sha(d/(k+'.bin'))==h
    return m
def profile():
    d=logs/'profile.oxDRM8zM'
    rows=read(d/'profile.csv')
    assert len(rows)==132
    for mode,c,i in [('u16',222257,125009),('rv16',553235,251381)]:
        raw=windows(d/mode)
        assert [x[2] for x in raw]==[403,407]
        assert sum(t[3] for t in raw)==c and sum(t[4] for t in raw)==i
        parts=[x for x in rows if x['kernel']==mode and x['position']=='sum']
        assert len({x['part'] for x in parts})==22
        assert abs(sum(float(x['allocated_cycles']) for x in parts)-(c-120))<.01
        assert sum(int(x['instructions']) for x in parts)==i-41
        for part in parts:
            pair=[x for x in rows if x['kernel']==mode and x['part']==part['part'] and x['position']!='sum']
            for f in ('allocated_cycles','instructions'):
                assert abs(float(part[f])-sum(float(x[f]) for x in pair))<.002
    print('PASS 2 observer replays, 22 exclusive categories')
def measured():
    m=manifest(logs/'freeze.ktOOGuGh/perf2')
    rows=read(logs/'windows.csv')
    results=read(logs/'results.csv')
    assert len(rows)==10 and len(results)==5
    assert [x['mode'] for x in rows if x['phase']=='alternate']==['rv2','zero']*3
    for x in rows:
        mode=x['mode']
        p=logs.joinpath(*Path(x['path']).parts[-2:])
        raw=windows(p)
        assert [t[:3] for t in raw]==[[list(m['binaries']).index(mode),i,k] for i,k in enumerate([403,407])]
        assert (p/'images.sha256').read_text().splitlines()[-1].split()[0]==m['binaries'][mode]
        assert [sum(t[i] for t in raw) for i in [3,4]]==[int(x[k]) for k in ('cycles','minstret')]
    base=next(int(x['cycles_med']) for x in results if x['mode']=='rv2')
    for s in results:
        mode=s['mode']
        tests=[x for x in rows if x['mode']==mode and (mode not in ('rv2','zero') or x['phase']=='alternate')]
        assert len(tests)==int(s['N'])==(3 if mode in ('rv2','zero') else 1)
        for k,z in [('cycles','cycles'),('minstret','ins')]:
            values=[int(t[k]) for t in tests]
            assert [int(s[z+'_'+f]) for f in ['min','med','max']]==[min(values),statistics.median(values),max(values)]
        assert round(base/int(s['cycles_med']),6)==float(s['speedup'])
    print('PASS 14 frozen images, 10 matched performance boots, 3 alternating pairs')
def generation():
    g=logs/'greedy.K1xWZqtl'
    tok=list(map(int,(r/'reference/tokens').read_text().split()))
    raw=(r/'reference/logits').read_bytes()
    assert len(tok)==128 and tok==[max(range(512),key=v.__getitem__) for v in struct.iter_unpack('<512f',raw)]
    assert (r/'reference/kv').stat().st_size==128*5*768
    for n in (6,16):
        meta=manifest(g/f'kv{n}')
        assert meta['steps']==n and meta['check_kv']
        p=g/f'steps{n}'
        for k in ('rv2','zero'):
            lines=(p/(k+'.audit')).read_text().splitlines()
            assert meta['binaries'][k] in lines[0]
            assert lines[-1]=='PASS all logits, KV, greedy sequence '+str(tok[:n])
        z=windows(p/'01-zero')
        assert [v[2] for v in z]==tok[:n]
        csvrows=[x for x in read(logs/'feedback.csv') if int(x['length'])==n]
        assert [list(map(int,[x[k] for k in ('position','output','cycles','minstret')])) for x in csvrows]==[v[1:] for v in z]
        assert [int(x['input']) for x in csvrows]==[1]+tok[:n-1]
    print('PASS Host 128 tokens, independent AM NEMU 6 and 16 steps in both modes, dual-8 XiangShan Difftest 6 and 16')
def fallback():
    d=logs/'eight.jLWcikro/01-swg'
    assert 'r2core.h79b0l4i' in (d/'command').read_text()
    h=(d/'images.sha256').read_text().splitlines()[-1]
    assert h.startswith(sha(logs/'freeze.ktOOGuGh/perf2/swg.bin'))
    z=windows(d)
    assert [t[2] for t in z]==[403,407]
    print('PASS eight-multiplier swg fallback',sum(t[3] for t in z),sum(t[4] for t in z))
if __name__=='__main__':
    for action in sys.argv[1:] or ['profile','measured','generation','fallback']:
        globals()[action]()
