module fold_hi(input wire [1:0] mode, input wire [63:0] a, input wire [79:0] w, input wire [63:0] oldvd, output wire [63:0] result, output wire invalid,input wire int4);

wire [3:0] invalid_mask;
wire signed [15:0] p [0:7];
wire dual=int4 && !mode[1];
wire signed [11:0] lo[0:7],hi[0:7];
genvar g,i;
generate for (g=0; g<4; g=g+1) begin: MASK
  wire [3:0] m = w[64+4*g +: 4];
  wire [2:0] n = {2'b0,m[0]}+{2'b0,m[1]}+{2'b0,m[2]}+{2'b0,m[3]};
  assign invalid_mask[g] = n != 3'd2;
end
for (i=0; i<8; i=i+1) begin: MUL
  localparam integer BASE=((i/2)%2)*4;
  wire [3:0] m=w[64+4*(i/2) +: 4];
  wire [7:0] a0=a[8*(BASE+0) +: 8];
  wire [7:0] a1=a[8*(BASE+1) +: 8];
  wire [7:0] a2=a[8*(BASE+2) +: 8];
  wire [7:0] a3=a[8*(BASE+3) +: 8];
  wire [7:0] sel;
  if ((i%2)==0) begin
    assign sel=(a0 & {8{m[0]}})|(a1 & {8{m[1]&~m[0]}})|(a2 & {8{m[2]&~(m[0]|m[1])}});
  end else begin
    assign sel=(a1 & {8{m[0]&m[1]}})|(a2 & {8{m[2]&(m[0]|m[1])}})|(a3 & {8{m[3]}});
  end
  wire signed [7:0] x=mode[1] ? sel : a[8*i +: 8];
  wire signed [7:0] y=w[8*i +: 8];

  assign hi[i]=x*$signed(y[7:4]);
  wire signed [11:0] u=x*$signed({1'b0,y[2:0]});
  wire signed [15:0] l={{4{lo[i][11]}},lo[i]};
  wire signed [15:0] h={{4{hi[i][11]}},hi[i]};
  wire signed [15:0] corr=y[3]?{{8{x[7]}},x}:16'sd0;

  wire signed [15:0] base={{4{u[11]}},u};
  assign lo[i]=base-(corr<<<3);
  assign p[i]=base+(corr<<<3)+(h<<<4);
end endgenerate
assign invalid=mode[1] && (|invalid_mask);
function automatic [37:0] csa(input [18:0] x,y,z);
  reg [18:0] s,c;
  begin s=x^y^z; c=((x&y)|(x&z)|(y&z))<<1; csa={s,c}; end
endfunction
wire [18:0] q[0:7];
genvar j;
generate for(j=0;j<8;j=j+1) begin: EXT
 assign q[j]={{3{p[j][15]}},p[j]};
end endgenerate
wire [18:0] s0,c0,s1,c1,t0,d0,t1,d1;
assign {s0,c0}=csa(q[0],q[1],q[2]);
assign {t0,d0}=csa(s0,c0,q[3]);
assign {s1,c1}=csa(q[4],q[5],q[6]);
assign {t1,d1}=csa(s1,c1,q[7]);
wire [18:0] g0=t0+d0, g1=t1+d1;
wire [18:0] dense=g0+g1;
wire [31:0] d={{13{dense[18]}},dense};
wire [31:0] l={{13{g0[18]}},g0}, h={{13{g1[18]}},g1};

wire [31:0] lo_sum=$signed(lo[0])+$signed(lo[1])+$signed(lo[2])+$signed(lo[3])+
                   $signed(lo[4])+$signed(lo[5])+$signed(lo[6])+$signed(lo[7]);
wire [31:0] hi_sum=$signed(hi[0])+$signed(hi[1])+$signed(hi[2])+$signed(hi[3])+
                   $signed(hi[4])+$signed(hi[5])+$signed(hi[6])+$signed(hi[7]);
wire [31:0] low=(dual?lo_sum:(mode[1]?l:d))+(mode[0]?oldvd[31:0]:0);
wire [31:0] high=(dual?hi_sum:h)+(mode[0]?oldvd[63:32]:0);
assign result={dual||mode[1]?high:32'd0,low};
endmodule
