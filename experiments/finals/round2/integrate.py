"""Generate a full two-layout image for round 2 from a validated round 1 image."""
import sys,re
from pathlib import Path
here=Path(__file__).parent
def integrate(src,count,version):
    src=re.sub('#define COUNT [0-9]+','#define COUNT '+str(count),src)
    src=src.replace('static const int tokens','static const int __attribute__((unused)) tokens')
    if version=='original':return '#define ORIGINAL\n'+src
    if version=='value':return src
    assert version=='all'
    def replace(a,b,t):
        nonlocal src
        i=src.index(a)
        src=src[:i]+t+src[src.index(b,i):]
    replace('static float ex(', '#ifdef HOST_TEST\nstatic int qround','')
    replace('static void rms(', '#ifndef HOST_TEST\nstatic void value8', (here/'common.h').read_text())
    replace('static int argmax(', '#define COUNT','')
    src=src.replace('keys[5][STEPS][32]','keys[5][STEPS/8][32][8]').replace('keys[l][pos][j]','keys[l][pos/8][j][pos%8]')
    replace('float mx=-1e30f,sum=0;', '   }\n   mv(pout,m+3', '''
     if(!pos){
       for(int j=0;j<8;j++)ctx[head*8+j]=vals[l][0][kh+j];
       continue;
     }
     float mx=qk8(l,kh,q+head*8,pos+1);
     float sum=soft(pos+1,mx);
     value8(ctx+head*8,sum,scores,&vals[l][0][kh],pos+1);
''')
    replace('for(int j=0;j<172;++j)h[j]=','mv(pout,m+5','swiglu();\n   ')
    src=src.replace('for(int j=0;j<64;++j)x[j]+=pout[j];','residual();')
    return src.replace('static void value8','static NI void value8')
if __name__=='__main__':
    print(integrate(Path(sys.argv[1]).read_text(),int(sys.argv[2]),sys.argv[3]))
