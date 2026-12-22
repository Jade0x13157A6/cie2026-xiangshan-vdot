"""Generate pair-only directed probes using the existing trap and timing harness."""
from pathlib import Path
import sys
probe=sys.argv[1]
if probe=='trap':
    src=Path('trap.py').read_text()
    src=src[:src.index('cases=')]+'''cases=[(0xce,vl,typ,start) for vl,typ,start in
 [(8,'e16,m1',0),(8,'e8,mf2',0),(8,'e8,m2',0),(7,'e8,m1',0),(16,'e8,m1',0),(0,'e8,m1',0),(8,'e8,m1',1)]]+[(0xcc,8,'e8,m1',0)]
'''+src[src.index('for i,(op,vl,typ,start)'):]
    exec(src)
elif probe=='issue':
    src=Path('issue.py').read_text()
    exec(src.replace('0xc953','0x0101010101010101UL').replace('0xee','0xce').replace('4+(4<<32)','8+(8<<32)'))
else:
    assert probe=='regs'
    src=Path('regs.py').read_text()
    src=src.replace('n=int(sys.argv[1])','n=128').replace('0x807f0304ff020108','0x7ffffffefffffffe').replace('0xc953','0x80ff037f01fe0001UL')
    src=src.replace('d=i%32','d=(i//4+i%4)%32').replace('([0xe6,0xca,0xea,0xee][m]<<24)','(0xce<<24)').replace('32 if i%32==31 and m%2','64 if i%32==31')
    exec(src[:src.index('    sel=')]+'''    hi=bytes.fromhex('0100fe017f03ff80')
    w=a+[v if v<128 else v-256 for v in hi]
    val=0
    for lane in (0,1):
        dot=sum(a[j]*w[j+8*lane] for j in range(8))
        val|=((dot*times+(x>>(32*lane)))&0xffffffff)<<(32*lane)
'''+src[src.index('    expected.append'):])
