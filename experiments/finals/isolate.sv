module isolate(input wire [1:0] mode, input wire [63:0] a, input wire [79:0] w, input wire [63:0] oldvd, output wire [63:0] result, output wire invalid);

wire [3:0] invalid_mask;
wire signed [15:0] p [0:7];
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
  assign p[i]=x*y;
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
function automatic [31:0] add3(input [31:0] x,y,z);
  reg [31:0] s,c;
  begin s=x^y^z; c=((x&y)|(x&z)|(y&z))<<1; add3=s+c; end
endfunction

// One low carry-propagate result for all modes. Gate both accumulator operands.
wire [31:0] low=add3(l,mode[1] ? 32'b0 : h,mode[0] ? oldvd[31:0] : 32'b0);
wire [31:0] high=(mode[1] ? h : 32'b0)+((mode==3) ? oldvd[63:32] : 32'b0);
assign result={mode[1] ? high : 32'b0,low};
endmodule
