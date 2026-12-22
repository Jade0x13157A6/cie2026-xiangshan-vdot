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
