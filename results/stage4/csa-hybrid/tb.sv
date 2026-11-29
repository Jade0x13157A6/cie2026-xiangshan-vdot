module tb;
reg [1:0] mode;
reg [63:0] a,oldvd;
reg [79:0] w;
wire [63:0] r0,r1;
wire inv0,inv1;
csa_current u0(mode,a,w,oldvd,r0,inv0);
csa_fused u1(mode,a,w,oldvd,r1,inv1);
wire [63:0] r2,r3;
wire inv2,inv3;
csa_hybrid_shared u2(mode,a,w,oldvd,r2,inv2);
csa_hybrid_split u3(mode,a,w,oldvd,r3,inv3);
integer n,m,i,g,j,idx,aa,bb;
reg [31:0] lo,hi;
reg [3:0] mask;
reg [3:0] masks[0:5];
reg bad;
reg [31:0] rng=32'h7c19a2bf;
function automatic [31:0] step(input [31:0] v);
 reg [31:0] x;
 begin x=v^(v<<13); x=x^(x>>17); step=x^(x<<5); end
endfunction
initial begin
 masks[0]=3; masks[1]=5; masks[2]=6; masks[3]=9; masks[4]=10; masks[5]=12;
 for(n=0;n<4096;n=n+1) begin
  rng=step(rng); a[31:0]=rng; rng=step(rng); a[63:32]=rng;
  rng=step(rng); w[31:0]=rng; rng=step(rng); w[63:32]=rng;
  rng=step(rng); oldvd[31:0]=rng; rng=step(rng); oldvd[63:32]=rng;
  for(g=0;g<4;g=g+1) begin rng=step(rng); w[64+4*g+:4]=masks[rng%6]; end
  if(n%31==0) w[67:64]=0;
  if(n%31==1) w[67:64]=15;
  if(n%31==2) w[67:64]=1;
  if(n%31==3) w[67:64]=7;
  if(n%16==0) begin a={8{8'h80}}; w[63:0]={8{8'h80}}; oldvd=64'h7fffffff7fffffff; end
  if(n%16==1) begin a={8{8'h80}}; w[63:0]={8{8'h7f}}; oldvd=64'h8000000080000000; end
  for(m=0;m<4;m=m+1) begin
   mode=m[1:0]; #1;
   lo=mode[0]?oldvd[31:0]:0; hi=(mode==3)?oldvd[63:32]:0; bad=0;
   if(!mode[1]) begin
    for(i=0;i<8;i=i+1) begin aa=$signed(a[8*i+:8]); bb=$signed(w[8*i+:8]); lo=lo+aa*bb; end
   end else begin
    for(g=0;g<4;g=g+1) begin
     mask=w[64+4*g+:4]; idx=0;
     for(j=0;j<4;j=j+1) if(mask[j]) begin
      if(idx<2) begin
       aa=$signed(a[8*((g%2)*4+j)+:8]); bb=$signed(w[8*(2*g+idx)+:8]);
       if(g<2) lo=lo+aa*bb; else hi=hi+aa*bb;
      end
      idx=idx+1;
     end
     if(idx!=2) bad=1;
    end
   end
   if(inv0!==bad || inv1!==bad || inv2!==bad || inv3!==bad) $fatal(1,"invalid flag n=%0d mode=%0d",n,m);
   if(!bad && (r0!=={hi,lo} || r1!=={hi,lo} || r2!=={hi,lo} || r3!=={hi,lo})) $fatal(1,"mismatch n=%0d mode=%0d expected=%h A=%h B=%h",n,m,{hi,lo},r0,r1);
  end
 end
 $display("CSA HYBRID ALL PASS cases=16384 modes=4 (invalid masks: flag only)"); $finish;
end
endmodule
