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

module SharedBanks #(parameter KIND=2)(
 input [2:0] mode, input [127:0] x,w, input [63:0] acc,
 input wide,second, input [127:0] saved_x, input [63:0] saved_wh,
 output signed [27:0] slice, output [63:0] data, output bad);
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
 localparam W=20;
 wire signed [W-1:0] p[0:15];
 for(genvar j=0;j<16;j=j+1) begin: mul
   localparam I=j%8;
   wire [7:0] a8=j<8?sel[I]:(full?x[64+I*8+:8]:x[I*8+:8]);
   // Preserve pair baseline's gated weights. Full mode takes independent x[127:64].
   wire [7:0] b8=(j<8 || pair || full)?w[j*8+:8]:8'b0;
   // x = unsigned low + 256 * signed high. For each phase both banks
   // use the same weight byte, unsigned in phase zero, signed in phase one.
   wire [7:0] xl=second?saved_x[16*I+:8]:x[16*I+:8];
   wire [7:0] xh=second?saved_x[16*I+8+:8]:x[16*I+8+:8];
   wire [7:0] wb=second?saved_wh[8*I+:8]:w[16*I+:8];
   wire signed [8:0] ax=wide ? (j<8?{1'b0,xl}:{xh[7],xh}) : {a8[7],a8};
   wire signed [8:0] bw=wide ? {second & wb[7],wb} : {b8[7],b8};
   wire signed [17:0] product=ax*bw;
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
 wire signed [27:0] left=hi, right=lo;
 assign slice=(left<<<8)+right;
endmodule

// KIND 3 = independent signed word multipliers, KIND 4 = folded shared banks.
// Both implement 0..5 plus 6 (dot8 INT16) and 7 (dot8 INT16 + old[63:0]).
module Dot #(parameter KIND=4)(
 input clock,reset,req, input [2:0] mode, input [127:0] x,w,old,
 output ready,output reg valid,error,output [127:0] result);
 wire word=(mode>=6);
 wire [63:0] data;
 wire bad;
 reg [63:0] out;
 assign result={64'b0,out};
 if(KIND==3)begin: separate
   ByteCore #(2) core(mode,x,w,old[63:0],data,bad);
   wire signed [34:0] p[0:7];
   for(genvar j=0;j<8;j=j+1)begin: wordmul
     wire signed [15:0] wx=word?x[16*j+:16]:16'b0;
     wire signed [15:0] ww=word?w[16*j+:16]:16'b0;
     wire signed [31:0] prod=wx*ww;
     assign p[j]=prod;
   end
   wire signed [34:0] sum0,sum1;
   Reduce4 #(35) a(p[0],p[1],p[2],p[3],sum0);
   Reduce4 #(35) b(p[4],p[5],p[6],p[7],sum1);
   wire signed [34:0] total=sum0+sum1;
   wire signed [63:0] z=total;
   assign ready=!reset;
   always @(posedge clock)begin
     valid<=!reset && req;
     error<=!reset && req && !word && bad;
     out<=word?(z+((mode==7)?old[63:0]:64'b0)):(bad?64'b0:data);
   end
 end else begin: folded
   reg busy;
   reg [127:0] saved_x;
   reg [63:0] wh,bias;
   reg signed [27:0] part;
   wire signed [27:0] slice;
   wire signed [63:0] upper=slice,lower=part;
   wire [63:0] wh_input;
   for(genvar j=0;j<8;j=j+1)assign wh_input[8*j+:8]=w[16*j+8+:8];
   SharedBanks core(mode,x,w,old[63:0],word||busy,busy,saved_x,wh,slice,data,bad);
   assign ready=!reset && !busy;
   always @(posedge clock)begin
     busy<=ready && req && word;
     valid<=!reset && (busy || (req && !word));
     error<=ready && req && !word && bad;
     if(ready && req && word)begin
       saved_x<=x;
       wh<=wh_input;
       part<=slice;
       bias<=(mode==7)?old[63:0]:64'b0;
     end
     out<=busy?((upper<<<8)+lower+bias):(bad?64'b0:data);
   end
 end
endmodule
