"""One common full Transformer code image for the ablation and deployment pilot."""
import os,sys,struct,re
from pathlib import Path
import ops,maxima,fusion
from fusion import K
import fair,supply
modes=('old','swg','u16','rv16','fu16','adapt','rvf','fu4')
def layout(m):
    return 'old' if m in ('old','swg') else 'rv16' if m in ('rv16','rvf') else 'u16'
def replace(s,a,b,new):
    i=s.index(a);j=s.index(b,i)
    return s[:i]+new+s[j:]
def make(mode,steps,options,check=False):
    flags=set(options.split(','))
    assert flags<={'rg2','rg4','sw4','sw2','pair','peak','align','base','nopair2'}
    src=fair.image(layout(mode),steps)
    src=replace(src,'static __attribute__((noinline)) void sw(', 'static __attribute__((noinline)) void rv16(',supply.extra('swg'))
    src=replace(src,'static __attribute__((noinline,noclone)) void p4' if 'void p4(' in src else 'static __attribute__((noinline,noclone)) void p16','static __attribute__((noinline,noclone)) void u16','')
    code=''.join(fusion.fused(m) for m in ['fu16','fu4','fu64','rvf'])
    code+='''
typedef void (*fn_t)(const int8_t*,const uint8_t*,int32_t*,int);
typedef void (*ff_t)(const int8_t*,const uint8_t*,float*,int,const float*,float,int);
typedef struct { fn_t fn; ff_t k64,k176; int rows,shift; } Op;
static const Op table[] __attribute__((aligned(64)))={
{old,0,0,8,3},{swg,0,0,8,3},{u16,0,0,16,3},{rv16,0,0,16,0},
{0,fu16,fu16,16,3},{0,fu64,fu16,16,3},{0,rvf,rvf,16,0},{0,fu4,fu4,16,3}
};
static volatile unsigned selector=0x5ab20000u+'''+str(modes.index(mode))+'''u;
'''
    src=replace(src,'static __attribute__((noinline,noclone)) void pack16','static Op selected;',code)
    src=replace(src,' const Op op=selected;','\n}', '''
 const Op op=selected;
 int n=m->kp>>op.shift;
 if(op.fn){
   for(int j=0;j<m->rp;j+=op.rows)op.fn(qa,m->d+j*m->kp,iz+j,n);
   dequant(out,iz,m->s,s,m->rows);
 }else{
   ff_t fn=m->kp==64?op.k64:op.k176;
   for(int j=0;j<m->rows;j+=16)fn(qa,m->d+j*m->kp,out+j,n,m->s+j,s,m->rows-j);
 }
''')
    if 'align' in flags:
        src,n=re.subn(r'(static const uint8_t d\d+\[\] __attribute__\(\(aligned\()16',r'\g<1>128',src)
        assert n==36
    for m in ['rg2','rg4']:
        if m in flags:
            src=src.replace(ops.rope,ops.rotate('rope',int(m[-1])))
            assert 'partner' in src
    if 'sw2' in flags:src=src.replace(ops.sw,ops.sw2.replace('void sw2','void swiglu'))
    if 'sw4' in flags:src=src.replace(ops.sw,ops.wide(ops.exp)+ops.sw4.replace('void sw4','void swiglu'))
    if 'peak' in flags:
        assert 'sw4' in flags
        src=maxima.split_quant(src)
        src=replace(src,'static NI void swiglu','static NI void rms',maxima.producer())
        src=src.replace(maxima.rms,maxima.rmax+'''
static NI void prepare(float *buf,int k,int kp,float mx){
 qscale=scale_bytes(buf,qa,k,kp,mx);qk=k;qkp=kp;
}
''')
        src=re.sub(r'rms\(u,x,([^;]+)\);',r'prepare(u,64,64,rms_max(u,x,\1));',src)
        src=src.replace('   swiglu();','   prepare(h,172,176,sw_max());')
        for call in ['q,m+0,u','h,m+4,u','pout,m+5,h','logits,&mats[35],u']:
            assert 'mv('+call+',mode);' in src
            src=src.replace('mv('+call+',mode);','mv_core('+call+',mode,1);')
        assert src.count('prepare(u,64')==3
    if 'pair' in flags:
        src=src.replace('static void forward(',Path('round4/pair.h').read_text()+'\nstatic void forward(')
        cond='pos>1' if 'nopair2' in flags else 'pos>0'
        src=src.replace('   for(int head=0;head<8;++head)', '''   if('''+cond+'''){
      for(int p=0;p<4;p++)pair_heads(l,p*8,q+p*16,ctx+p*16,pos+1);
   }else for(int head=0;head<8;++head)''')
        src=src.replace('static NI float qk8','static NI __attribute__((unused)) float qk8').replace('static NI float soft','static NI __attribute__((unused)) float soft').replace('static NI void value8','static NI __attribute__((unused)) void value8')
        assert 'pair_heads(l,p*8' in src
    if check:
        d=Path(Path('round4/logs/oracle.log').read_text().splitlines()[0])
        b=(d/'kv').read_bytes()[:steps*5*768]
        kv=[v for record in struct.iter_unpack('<192f',b) for v in record[128:]]
        src=src.replace('int main(void){','static const float kv_ref[]={'+','.join(v.hex()+'f' for v in kv)+'};\nint main(void){')
        at='     if(token!=gold[pos])return 1;'
        assert at in src
        src=src.replace(at,at+'''
     for(int l=0;l<5;l++)for(int j=0;j<32;j++){
       int i=(pos*5+l)*64+j;
       if(keys[l][pos/8][j][pos%8]!=kv_ref[i]||vals[l][pos][j]!=kv_ref[i+32])return 2;
     }
''')
    return src
if __name__=='__main__':print(make(sys.argv[1],int(sys.argv[2]),sys.argv[3],'kv' in sys.argv[4:]))
