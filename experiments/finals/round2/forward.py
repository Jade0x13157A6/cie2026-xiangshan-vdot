"""A/B image for true two-step feedback. All fast modes use the same common math."""
from pathlib import Path
from inputs import host,run as archive
import re,sys,struct
from integrate import integrate
from gemv import kernel
r2=Path('round2/logs')
def source(variant,count,feedback=True):
    mixed=variant=='mixed'
    base=archive('deploy3') if mixed else host()
    src=(base/('host.c' if mixed else '0.c')).read_text()
    ref=(base/('cls-greedy-opt.bin' if mixed else '0-greedy-opt.bin')).read_bytes()[:count*2048]
    assert len(ref)==count*2048
    src=integrate(src,count,'all')
    i=src.index('static __attribute__((noinline)) void rvvout')
    src=src[:i]+kernel('rvvout',16,'rv4')+kernel('denseacc',8,'pair')+src[src.index('static __attribute__((noinline)) void sparse10'):]
    # Repack the validation transpose offline. Place the classifier in token order for RVV.
    dims=[64,64,64,64,64,176,64]*5+[64]
    if mixed:
        perm=list(map(int,re.search(r'order\[64\]=\{([^}]+)',src)[1].split(',')))
    def transpose(m):
        j=int(m[2]);k=dims[j]
        z=bytes(map(int,m[3].split(',')))
        blocks=[z[i:i+8*k] for i in range(0,len(z),8*k)]
        if mixed and j==35:blocks=[blocks[perm.index(i)] for i in range(64)]
        out=bytearray()
        for b in range(0,len(blocks),2):
            for col in range(k):
                for block in blocks[b:b+2]:out.extend(block[col*8:col*8+8])
        assert len(out)==len(z)
        return m[1]+','.join(map(str,out))
    src,n=re.subn(r'(static const uint8_t t(\d+)\[\] __attribute__\(\(aligned\(16\)\)\)=\{)([0-9,]+)',transpose,src)
    assert n==36
    start=src.index(' for(int b=0;b<m->rp/8;')
    end=src.index(' for(int j=0;j<m->rows;',start)
    row='(m==mats+35?order[b]:b)*8' if mixed else 'b*8'
    src=src[:start]+'''
 if(!mode){
   for(int j=0;j<m->rp;j+=16)rvvout(qa,m->t+j*m->kp,iz+j,m->kp);
 }else{
   for(int b=0;b<m->rp/8;b++){
     int row='''+row+''';
     int sp=b<m->sparse;
     const uint8_t *w=m->d+m->kp*(sp?5*b:8*b-3*m->sparse);
     if(sp)sparse10(qa,w,iz+row,m->kp/8);
     else denseacc(qa,w,iz+row,m->kp/8);
   }
 }
'''+src[end:]
    if not feedback:return src,ref
    refvals=struct.unpack('<%df'%(count*512),ref)
    preds=[max(range(512),key=lambda j:refvals[i*512+j]) for i in range(count)]
    assert preds[0]==403
    src=src.replace('static float logits[512], ref_logits[STEPS][512];','static float logits[512];')
    src=src[:src.index('int main(void){')]
    src+='static const float expected[]={' + ','.join(v.hex()+'f' for v in refvals)+'};\n'
    src+='static const int gold[]={' + ','.join(map(str,preds))+'};\n'
    src+='''static unsigned long c[2][COUNT],ins[2][COUNT];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 asm volatile("csrwi frm,0":::"memory");
 for(int mode=0;mode<2;mode++){
   int token=1;
   for(int pos=0;pos<COUNT;pos++){
     qk=qkp=0;
     uint64_t u=retired(),a=cycles();
     forward(token,pos,mode);
     token=argmax(logits);
     c[mode][pos]=cycles()-a;
     ins[mode][pos]=retired()-u;
     if(token!=gold[pos])return 1;
     for(int j=0;j<512;j++)if(logits[j]!=expected[512*pos+j])return 1;
   }
 }
 for(int mode=0;mode<2;mode++)for(int pos=0;pos<COUNT;pos++)
   printf("mode=%d pos=%d token=%d cycles=%lu ins=%lu\\n",mode,pos,gold[pos],c[mode][pos],ins[mode][pos]);
 return 0;
}
'''
    return src,ref
if __name__=='__main__':
    assert sys.argv[1] in ('dense','mixed')
    print(source(sys.argv[1],int(sys.argv[2]))[0])
