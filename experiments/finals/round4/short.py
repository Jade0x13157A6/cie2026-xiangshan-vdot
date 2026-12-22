"""All eight heads of the first layer, exact short-prefix reference."""
import heads,contextlib,io
from ops import *
lens=[2,4,6,8]
z=(Path(Path('round4/logs/oracle.log').read_text().splitlines()[0])/'kv').read_bytes()
data=[struct.unpack_from('<192f',z,5*t*768) for t in range(8)]
buf=io.StringIO()
with contextlib.redirect_stdout(buf):heads.generate(lens)
s=buf.getvalue()
print(s[:s.index('static float queries')].replace('y[16]','y[64]'))
print(arr('queries',[x for n in lens for x in data[n-1][:64]]),arr('ref',[x for n in lens for x in data[n-1][64:128]]))
print(s[s.index('static float inputs'):s.index('static NI float qk8')])
print(Path('round4/pair.h').read_text(),Path('round4/across.h').read_text())
print(s[s.index('static volatile uint64_t stats'):s.index('     if(m)pair_heads')].replace('queries+j*16','queries+j*64'))
print('''     if(m)across(0,q,y,n);
     else for(int h=0;h<4;h++)pair_heads(0,h*8,q+h*16,y+h*16,n);
''')
print(s[s.index('     stats[id]'):].replace('i<16','i<64').replace('ref[j*16','ref[j*64'))
