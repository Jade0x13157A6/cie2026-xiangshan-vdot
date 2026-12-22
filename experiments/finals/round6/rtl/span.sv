// Standalone full-width dot only. BITS in {128,256,512}, PAR in {0,1}.
// One outstanding job. Inputs latched once. No tail or architectural VL port.
module Span #(parameter BITS=128,PAR=0)(
 input clock,reset,req,word,input [BITS-1:0] x,w,
 output ready,output reg valid,output reg [63:0] result);
 localparam N=BITS/128;
 localparam T=PAR?N:1;
 reg active,waiting,wide;
 reg [BITS-1:0] ax,bw;
 reg [63:0] total;
 reg [1:0] pos;
 wire [T-1:0] can,v,err;
 wire [63:0] sums[0:T];
 assign sums[0]=total;
 assign ready=!reset && !active;
 wire issue=active && !waiting && (&can);
 for(genvar t=0;t<T;t=t+1)begin: tile
    wire [127:0] y;
    wire [127:0] xv=ax[t*128+:128],wv=bw[t*128+:128];
    Dot #(4) d(clock,reset,issue,wide?3'd6:3'd5,xv,wv,128'd0,can[t],v[t],err[t],y);
    assign sums[t+1]=sums[t]+(wide?y[63:0]:{{32{y[31]}},y[31:0]});
 end
 always @(posedge clock)begin
   valid<=0;
   if(reset)begin active<=0;waiting<=0;pos<=0;end
   else if(ready && req)begin
     active<=1;waiting<=0;pos<=0;total<=0;wide<=word;ax<=x;bw<=w;
   end else if(issue)waiting<=1;
   else if(waiting && (&v))begin
     waiting<=0;
     if(PAR || pos==N-1)begin
       result<=sums[T];valid<=1;active<=0;
     end else begin
       total<=sums[T];pos<=pos+1;ax<=ax>>128;bw<=bw>>128;
     end
   end
 end
endmodule
