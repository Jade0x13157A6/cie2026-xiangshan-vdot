"""Add optional nested timing to generated validation C. No counters in benchmark image."""
from pathlib import Path
import sys
src=Path(sys.argv[1]).read_text()
labels=[]
def timed(label,first,last=None):
    global src
    assert src.count(first)==1,(label,first)
    if label not in labels:labels.append(label)
    i=src.index(first)
    j=src.index(last,i) if last else i+len(first)
    k=labels.index(label)
    src=src[:i]+f'{{uint64_t begin{k}=tick();\n'+src[i:j]+f'\nprof[{k}]+=tick()-begin{k};}}\n'+src[j:]
timed('quant',' if(!reuse ||',' float s=qscale;')
timed('gemv',' for(int b=0;b<m->rp/8;',' for(int j=0;j<m->rows;')
timed('scale','for(int j=0;j<m->rows;','\n}')
timed('rms','rms(u,x,rmsa+l*64);')
timed('rms','rms(u,x,rmsf+l*64);')
timed('rms','rms(u,x,rmsfinal);')
timed('rope','rope(q,64,pos);rope(k,32,pos);')
timed('cache_write','for(int j=0;j<32;++j){keys','   for(int head')
timed('qk_max','for(int t=0;t<=pos;++t){float a=0;', '     for(int t=0;t<=pos;++t){scores')
timed('exp_sum','for(int t=0;t<=pos;++t){scores','\n#ifdef ORIGINAL')
timed('value_norm','#ifdef ORIGINAL','\n   }')
timed('swiglu','for(int j=0;j<172;++j)h[j]', '   mv(pout')
src=src.replace('x[j]+=pout[j];','x[j]+=pout[j];/*att*/',1)
timed('residual','for(int j=0;j<64;++j)x[j]+=pout[j];/*att*/')
# Mark the second addition without matching the instrumented first.
src=src.replace('/*att*/','').replace('x[j]+=pout[j];\nprof','x[j] += pout[j];\nprof')
timed('residual','for(int j=0;j<64;++j)x[j]+=pout[j];')
src=src.replace('token=argmax(logits);','token=argmax(logits); observed=token;')
print('static volatile int observed;')
timed('argmax','token=argmax(logits); observed=token;')
print(r'''
#ifdef HOST_TEST
#include <time.h>
#include <stdint.h>
static inline uint64_t tick(void){
 struct timespec ts;clock_gettime(CLOCK_MONOTONIC,&ts);
 return (uint64_t)ts.tv_sec*1000000000+ts.tv_nsec;
}
#define LOG(...) fprintf(stderr,__VA_ARGS__)
#else
#include <stdint.h>
static inline uint64_t tick(void){uint64_t c;asm volatile("csrr %0,mcycle":"=r"(c)::"memory");return c;}
#define LOG(...) printf(__VA_ARGS__)
#endif
''')
print('static uint64_t prof[%d];'%len(labels))
print('static const char *names[]={'+','.join('"'+s+'"' for s in labels)+'};')
report=r'''
#ifdef HOST_TEST
     if(pos==15||pos==63||pos==127||pos+1==COUNT){
#else
     if(pos+1==COUNT){
#endif
       for(int j=0;j<sizeof(prof)/sizeof(prof[0]);j++){
         LOG("%d %d %s %lu\n",mode,pos+1,names[j],(unsigned long)prof[j]);prof[j]=0;
       }
     }
'''
print(src.replace('     total+=cycles()-start;', '     total+=cycles()-start;'+report))
