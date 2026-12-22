"""Profile the same tiled head on validated snapshots plus the shared layer KV append."""
from pathlib import Path
import subprocess,sys
n=int(sys.argv[1])
s=subprocess.check_output([sys.executable,'-B','round2/attn.py',str(n)],text=True)
s=s[:s.index('static NI float oldq')]
s=s[:s.index('static float ex(')]+s[s.index('#define N '):]
import re
def array(name):
    return re.search(r'^static float '+name+r'\[N\*32\].*?=\{([^}]+)',s,re.M)[1].split(',')
k,v=array('old'),array('values')
s=re.sub(r'^static float old\[N\*32\].*\n','',s,flags=re.M)
for name,data in [('newk',k),('newv',v)]:
    s+='static float '+name+'[32] __attribute__((aligned(32)))={'+','.join(data[-32:])+'};\n'
print(s)
print(r'''
static NI void append(int p,const float *k,const float *v){
 for(int j=0;j<32;j++){kt[p/8*256+j*8+p%8]=k[j];values[32*p+j]=v[j];}
}
static volatile int len=N;
static volatile uint64_t stats[3][2];
static unsigned long c[3][4];
static inline uint64_t retired(void){uint64_t t;asm volatile("csrr %0,minstret":"=r"(t)::"memory");return t;}
int main(void){
 enable();
 for(int r=0;r<3;r++){
   int n=len;
   for(int j=0;j<32;j++){kt[(N-8)*32+j*8+7]=0;values[(N-1)*32+j]=0;}
   uint64_t u=retired(),a=cycles();
   append(n-1,newk,newv);
   uint64_t b=cycles();
   float mx=qk8(0,0,query,n);
   uint64_t d=cycles();
   float sum=soft(n,mx);
   uint64_t e=cycles();
   value8(y,sum,scores,values,n);
   uint64_t f=cycles();
   stats[r][1]=retired()-u;stats[r][0]=f-a;
   c[r][0]=b-a;c[r][1]=d-b;c[r][2]=e-d;c[r][3]=f-e;
   for(int i=0;i<8;i++)if(y[i]!=ref[i])return 1;
   for(int i=0;i<32;i++)if(kt[(N-8)*32+i*8+7]!=newk[i]||values[(N-1)*32+i]!=newv[i])return 1;
 }
 for(int r=0;r<3;r++)
   printf("n=%d rep=%d kv=%lu qk=%lu soft=%lu value=%lu ins=%lu\n",N,r,c[r][0],c[r][1],c[r][2],c[r][3],stats[r][1]);
 return 0;
}''')
