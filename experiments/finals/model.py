"""Build two-layout validation image. mode 0 RVV Out, mode 1 DenseACC + SparseACC."""
from pathlib import Path
import numpy as np
import sys,contextlib
with contextlib.redirect_stdout(sys.stderr):
    import mixed as mix
mix.layer=0
n=int(sys.argv[1])
assert n in (0,16,64)
count=int(sys.argv[2])
assert 0<count<=512
cache=mix.candidate(n)
apps=Path('../../software/final/apps')
base=apps/'vdot-stories260k-rvvquant-final-2-r3'
src=(base/'main.c').read_text().split('#define ROUNDS')[0]
header=(apps/'vdot-stories260k-context-512/model_data.h').read_text().split('static const float py_logits')[0]
header=header.replace("static const int tokens","#ifdef FIXED\nstatic const int tokens")+"\n#endif\n"
header=header.replace('const float *s;', 'const float *s;int sparse;')
def arr(name,kind,vals):
    fmt=lambda x:float(x).hex()+'f' if kind=='float' else str(int(x))
    return f'static const {kind} {name}[] __attribute__((aligned(16)))={{'+','.join(map(fmt,vals))+'};\n'
entries=[]
for i,key in enumerate([(name,l) for l in range(5) for name in mix.s.NAMES[:-1]]+[('cls',0)]):
    q,sc,mask,rows,k=cache[key]
    r=n if i in (4,6) else 0
    rp,kp=q.shape
    _,trans,_,_=mix.b.layouts(q,mask,False)
    dense=mix.b.layouts(q[r:],mask[r:],False)[0]
    # The final vl1re8 reads six bytes beyond a 10-byte record, inside the dense suffix.
    compact=mix.b.layouts(q[:r],mask[:r],True)[2][:-16] if r else []
    assert len(compact)==r*kp*5//8 and len(dense)>=6
    header+=arr(f'd{i}','uint8_t',compact+dense)+arr(f't{i}','uint8_t',trans)+arr(f's{i}','float',sc)
    entries.append(f'{{{rows},{k},{rp},{kp},d{i},t{i},s{i},{r//8}}}')
header+='static const Mat mats[36]={'+','.join(entries)+'};\n'
src=src.replace('#include "model_data.h"',header)
kern=(apps/'vdot-stories260k-ffn/main.c').read_text()
a=kern.index('static __attribute__((noinline)) void sparse10')
src=src.replace('#endif\n'+header,kern[a:kern.index('static __attribute__((noinline)) void sparse16',a)]+'#endif\n'+header)
start=src.index('   const uint8_t *w=(mode')
end=src.index('\n }\n for(int j=0;j<m->rows',start)
src=src[:start]+r'''
   int sp=mode && b<m->sparse;
   const uint8_t *w=!mode?m->t+b*m->kp*8:
      m->d+m->kp*(sp?5*b:8*b-3*m->sparse);
#ifdef HOST_TEST
   for(int r=0;r<8;r++){
     int32_t z=0;
     for(int j=0;j<m->kp;++j){
       int8_t weight;
       if(sp){
         const uint8_t *rec=w+40*(j/8)+10*(r/2);
         int mask=rec[8+r%2],bit=1<<(j%8);
         weight=(mask&bit)?(int8_t)rec[4*(r%2)+__builtin_popcount(mask&(bit-1))]:0;
       }else weight=(int8_t)w[mode?((j/8)*64+r*8+j%8):(j*8+r)];
       z+=(int32_t)qa[j]*weight;
     }
     iz[b*8+r]=z;
   }
#else
   if(sp)sparse10(qa,w,iz+b*8,m->kp/8);
   else if(mode)denseacc(qa,w,iz+b*8,m->kp/8);
   else rvvout(qa,w,iz+b*8,m->kp);
#endif'''+src[end:]
# Preserve scalar ordering of every FP accumulation, with a separate reference build.
old=next(x for x in src.splitlines() if 'scores[t]/sum' in x)
new=r'''
#ifdef ORIGINAL
'''+old+r'''
#elif defined(HOST_TEST)
     float *y=ctx+head*8;
     for(int j=0;j<8;j++)y[j]=0;
     for(int t=0;t<=pos;t++){
       float prob=scores[t]/sum;
       for(int j=0;j<8;j++)y[j]+=prob*vals[l][t][kh+j];
     }
#else
     value8(ctx+head*8,sum,scores,&vals[l][0][kh],pos+1);
#endif'''
src=src.replace(old,new)
vec=Path('attention.py').read_text().split('static NI void vec(float *y,float sum){')[1].split('static unsigned long c')[0]
vec=vec.replace('const float *p=s,*q=v[0];long n=N;','')
src=src.replace('static void forward(','''#ifndef HOST_TEST
static void value8(float *y,float sum,const float *p,const float *q,long n){'''+vec+'''#endif
static void forward(''')
print(src)
print('#define COUNT',count)
print(r'''
int main(void){
 enable();
#ifndef HOST_TEST
 asm volatile("csrwi frm,0":::"memory");
#endif
 for(int mode=0;mode<2;mode++){
   int token=1;
   uint64_t total=0;
   for(int pos=0;pos<COUNT;pos++){
#ifdef FIXED
     token=tokens[pos];
#endif
     qk=qkp=0;
     uint64_t start=cycles();
     forward(token,pos,mode);
     token=argmax(logits);
     total+=cycles()-start;
     for(int i=0;i<512;i++){
       if(!(logits[i]>-1e6f && logits[i]<1e6f))return 1;
       if(!mode)ref_logits[pos][i]=logits[i];
       else if(ref_logits[pos][i]!=logits[i]){printf("FAIL %d %d\n",pos,i);return 1;}
     }
#ifdef HOST_TEST
     if(!mode)fwrite(logits,sizeof(float),512,stdout);
#endif
   }
#ifndef HOST_TEST
   printf("mode=%d cycles=%lu pred=%d\n",mode,(unsigned long)total,token);
#else
   (void)total;
#endif
 }
 return 0;
}''')
