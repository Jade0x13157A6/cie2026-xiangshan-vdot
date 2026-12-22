// Arithmetic boundary only. No opcode decode, CSR, trap or vector write mask.
// KIND 0=fixed, 1=pair, 2=configurable. MODE 0/1/2/3/4/5 = D/S/DA/SA/P/F.
module Reduce4 #(parameter W=19)(
 input [W-1:0] a,b,c,d, output [W-1:0] r);
 wire [W-1:0] s=a^b^c, k=((a&b)|(b&c)|(a&c))<<1;
 wire [W-1:0] u=s^k^d, v=((s&k)|(k&d)|(s&d))<<1;
 assign r=u+v;
endmodule

module ByteCore #(parameter KIND=2)(
 input [2:0] mode, input [127:0] x,w, input [63:0] acc,
 output [63:0] data, output bad);
 wire sparse=(mode==1 || mode==3);
 wire pair=(KIND>=1 && mode==4);
 wire full=(KIND>=2 && mode==5);
 wire [3:0] legal;
 for(genvar g=0;g<4;g=g+1) begin: mask
   wire [3:0] m=w[64+4*g+:4];
   assign legal[g]=(m==3 || m==5 || m==6 || m==9 || m==10 || m==12);
 end
 assign bad=(mode>3+((KIND>=1)?1:0)+((KIND>=2)?1:0)) || (sparse && !(&legal));
 wire [7:0] sel[0:7];
 for(genvar i=0;i<8;i=i+1) begin: fastsel
   localparam B=((i/2)%2)*32;
   wire [3:0] m=w[64+(i/2)*4+:4];
   wire [3:0] en=(i%2==0) ? {1'b0,m[2]&~(|m[1:0]),m[1]&~m[0],m[0]} :
     {m[3],m[2]&(|m[1:0]),m[1]&m[0],1'b0};
   wire [7:0] sx=({8{en[0]}}&x[B+:8])|({8{en[1]}}&x[B+8+:8])|
                 ({8{en[2]}}&x[B+16+:8])|({8{en[3]}}&x[B+24+:8]);
   assign sel[i]=sparse?sx:x[i*8+:8];
 end
 localparam W=19;
 wire signed [W-1:0] p[0:15];
 for(genvar j=0;j<16;j=j+1) begin: mul
   localparam I=j%8;
   wire [7:0] a8=j<8?sel[I]:(full?x[64+I*8+:8]:x[I*8+:8]);
   // Preserve pair baseline's gated weights. Full mode takes independent x[127:64].
   wire [7:0] b8=(j<8 || pair || full)?w[j*8+:8]:8'b0;
   wire signed [15:0] product=$signed(a8)*$signed(b8);
   assign p[j]=product;
 end
 wire signed [W-1:0] q[0:3];
 for(genvar h=0;h<4;h=h+1) begin: groups
   Reduce4 #(W) add(p[4*h],p[4*h+1],p[4*h+2],p[4*h+3],q[h]);
 end
 wire signed [W-1:0] lo=q[0]+q[1], hi=q[2]+q[3];
 wire [31:0] a0=lo, a1=hi, g0=q[0], g1=q[1];
 // Full mode reuses the low accumulator as the final merge. Extend BEFORE adding.
 wire [31:0] plus0=(sparse?g0:a0)+(full?a1:acc[31:0]);
 wire [31:0] plus1=(pair?a1:g1)+acc[63:32];
 wire [31:0] low=(mode==0)?a0:((mode==1)?g0:plus0);
 wire [31:0] high=(mode==1)?g1:((mode==3 || pair)?plus1:32'b0);
 assign data={high,low};
endmodule

module Dot #(parameter KIND=2)(
 input clock,reset,req, input [2:0] mode, input [127:0] x,w,old,
 output ready,output reg valid,error,output [127:0] result);
 wire [63:0] data;wire bad;
 ByteCore #(KIND) core(mode,x,w,old[63:0],data,bad);
 assign ready=!reset;
 reg [63:0] out;
 assign result={64'b0,out};
 always @(posedge clock) begin
   valid<=req && !reset;
   error<=req && !reset && bad;
   out<=bad?64'b0:data;
 end
endmodule
