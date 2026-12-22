"""Full layer-0 and classifier integer kernels, matched forward and reverse order."""
import io,contextlib,re
from gemv import gen,shapes
modes=['rv4_16','base_8','pre_8','pair_8']
for i,(r,k) in enumerate(shapes):
    buf=io.StringIO()
    with contextlib.redirect_stdout(buf):gen(i,modes,2)
    src=buf.getvalue()
    if not i:
        print(src[:src.index('static const int8_t qa')])
        print('static unsigned long c[8][4][2];static int32_t y[512] __attribute__((aligned(32)));')
        print('struct entry{void (*fn)(const int8_t*,const uint8_t*,int32_t*,int);const uint8_t *w;int b,n;};')
    for line in src.splitlines():
        if line.startswith('static const '):
            print(re.sub(r'\b(qa|ref|w[0-9])\[\]',r'\1_'+str(i)+'[]',line))
    if not i:
        for fn in modes:
            a=src.index('static __attribute__((noinline)) void '+fn+'(')
            print(src[a:src.index('\n}',a)+2])
    init=re.search(r'list\[M\]=(.*);',src)[1]
    print('static const struct entry list%d[]='%i+re.sub(r'\b(w[0-9])\b',r'\1_'+str(i),init)+';')
print('static const struct matrix{const int8_t *qa;const int32_t *ref;const struct entry *list;int r,k;} mats[]={')
for i,(r,k) in enumerate(shapes):print(f'{{qa_{i},ref_{i},list{i},{r},{k}}},')
print(r'''};
int main(void){
 enable();
 for(int i=0;i<8;i++){
   const struct matrix *p=mats+i;
   for(int t=0;t<2;t++)for(int s=0;s<4;s++){
     int m=((t?3-s:s)+i)%4;
     const struct entry e=p->list[m];
     for(int j=0;j<p->r;j++)y[j]=123456789;
     unsigned long start=cycles();
     for(int j=0;j<p->r;j+=e.b)e.fn(p->qa,e.w+j*p->k,y+j,e.n);
     c[i][m][t]=cycles()-start;
     for(int j=0;j<p->r;j++)if(y[j]!=p->ref[j]){printf("FAIL %d %d %d\n",i,m,j);return 1;}
   }
 }
 for(int i=0;i<8;i++)for(int m=0;m<4;m++)printf("%d%d %lu %lu\n",i,m,c[i][m][0],c[i][m][1]);
 return 0;
}''')
