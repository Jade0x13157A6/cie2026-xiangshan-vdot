"""Static loop counts, architected (not physical) accesses, one invocation per mat."""
from pathlib import Path
import csv,sys,re
from kernel import gemv
names=('rv16','old','sw','swg','s24x2','p16','g16','u16','pack16','pipe16')
shapes=('Q','K','V','O','W1','W3','W2','CLS')
def rows():
    raw=Path('round3/logs/supply.log').read_text()
    counts={int(idx):list(map(int,data.split())) for idx,data in re.findall(r"NEMU PASS \['round3/supply.py', '(\d+)'\]\nminstret ([0-9 ]+)",raw)}
    assert len(counts)==8
    for i,(r,k) in enumerate(gemv.shapes):
        assert len(counts[i])==20 and counts[i][:10]==counts[i][:9:-1]
        for j,m in enumerate(names):
            legacy=m in ('old','sw','swg')
            b=8 if legacy else 16
            tile=r*k//(8*b)
            a=tile
            w={'old':8,'sw':4,'swg':1,'s24x2':2,'p16':8}.get(m,1)*tile
            wb=r*k*(2 if m=='s24x2' else 1)
            dots=tile*(16 if m=='s24x2' else 8)
            store=r if legacy else (r//4 if m=='pack16' else r//2)
            slides=4*tile if m in ('sw','swg') else r//4 if m=='pack16' else 0
            chains=8
            used={'old':10,'sw':17,'swg':17,'s24x2':25,'u16':26,'pipe16':26}.get(m,17)
            if m=='rv16':
                # One vector widen-MAC per column per 16 rows, scalar activation.
                a=w=r*k//16
                dots=0
                store=r//16
                chains=1
                used=7
            yield [shapes[i],m,counts[i][j],a,a*(1 if m=='rv16' else 8),w,wb,store,r*4,slides,chains,used,dots,3*dots,dots]
if __name__=='__main__':
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('shape kernel NEMU_minstret act_load act_bytes wt_load wt_bytes out_store out_bytes slide chains vector_names dot dot_operand_reads dot_dest_writes'.split())
    out.writerows(rows())
