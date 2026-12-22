#include "Vcone.h"
#include <random>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
int main(int argc,char **argv){
  Vcone d;
  std::mt19937_64 rng(20261219);
  int legal=0, tests=0;
  auto run=[&](int m,uint64_t a,uint64_t w,unsigned mask,uint64_t old,int sew=0,int lm=0,int vl=8,int start=0){
    ++tests;
    const int op[]={120,123,121,122};
    d.io_in_bits_ctrl_fuOpType=op[m];
    d.io_in_bits_data_src_0=a;
    d.io_in_bits_data_src_1[0]=w;
    d.io_in_bits_data_src_1[1]=w>>32;
    d.io_in_bits_data_src_1[2]=mask;
    d.io_in_bits_data_src_2=old;
    d.io_in_bits_ctrlPipe_1_vpu_vsew=sew;
    d.io_in_bits_ctrlPipe_1_vpu_vlmul=lm;
    d.io_in_bits_dataPipe_1_src_4=vl;
    d.io_in_bits_ctrlPipe_1_vpu_vstart=start;
    d.clock=0;d.eval();d.clock=1;d.eval();
    bool bad=sew||lm||(m && (vl!=8||start));
    uint32_t z[4]={};
    if(m&1) z[0]=old;
    if(m==3) z[1]=old>>32;
    auto byte=[](uint64_t x,int j){return int8_t(x>>(8*j));};
    if(m<2){
      for(int i=0;i<8;i++)z[0]+=byte(a,i)*byte(w,i);
    }else for(int g=0;g<4;g++){
      int bits=(mask>>(4*g))&15,k=0;
      if(__builtin_popcount(bits)!=2){bad=true;break;}
      for(int i=0;i<4;i++)if(bits>>i&1)
        z[g/2]+=byte(a,4*(g%2)+i)*byte(w,2*g+k++);
    }
    bool fail=bad!=d.io_out_bits_ctrl_exceptionVec_2;
    if(!bad)for(int j=0;j<4;j++)fail|=d.result[j]!=z[j];
    if(fail){printf("FAIL test=%d mode=%d mask=%04x sew=%d lm=%d vl=%d start=%d expected_illegal=%d got=%d\n",tests,m,mask,sew,lm,vl,start,bad,d.io_out_bits_ctrl_exceptionVec_2);exit(1);}
    return !bad;
  };
  for(int m=0;m<4;m++){
    for(int a:{0,1,-1,127,-128})for(int b:{0,1,-1,127,-128})
      for(uint64_t o:{0x800000007fffffffULL,0x7fffffff80000000ULL,0xffffffffffffffffULL})
        run(m,uint8_t(a)*0x0101010101010101ULL,uint8_t(b)*0x0101010101010101ULL,0xc953,o);
    run(m,1,1,0x3333,0,1);run(m,1,1,0x3333,0,0,1);
    if(m){run(m,1,1,0x3333,0,0,0,7);run(m,1,1,0x3333,0,0,0,8,1);}
  }
  int n=atoi(argv[1]);
  if(n>=100000)for(int i=0;i<65536;i++){
    auto a=rng(),w=rng(),old=rng();
    legal+=run(2,a,w,i,old);
    run(3,a,w,i,old);
  }
  if(n>=100000&&legal!=1296)return 2;
  for(int i=0;i<n;i++){
    unsigned mask=0;
    int codes[]={3,5,6,9,10,12};
    for(int j=0;j<4;j++)mask=16*mask+codes[rng()%6];
    auto a=rng(),w=rng(),old=rng();
    run(i%4,a,w,mask,old);
  }
  printf("PASS registered cone seed=20261219 random=%d legal_masks=%d total=%d\n",n,legal,tests);
  if(argc>2)run(0,1,1,0,0,1,0,0,0);
}
