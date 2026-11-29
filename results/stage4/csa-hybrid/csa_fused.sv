module csa_fused(input wire [1:0] mode, input wire [63:0] a, input wire [79:0] w, input wire [63:0] oldvd, output wire [63:0] result, output wire invalid);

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
function automatic [63:0] csa(input [31:0] x,y,z);
  reg [31:0] s,c;
  begin s=x^y^z; c=((x&y)|(x&z)|(y&z))<<1; csa={s,c}; end
endfunction
wire [31:0] q[0:7];
genvar j;
generate for(j=0;j<8;j=j+1) begin: EXT
 assign q[j]={{16{p[j][15]}},p[j]};
end endgenerate
wire [31:0] s0,c0,s1,c1,t0,d0,t1,d1;
assign {s0,c0}=csa(q[0],q[1],q[2]);
assign {t0,d0}=csa(s0,c0,q[3]);
assign {s1,c1}=csa(q[4],q[5],q[6]);
assign {t1,d1}=csa(s1,c1,q[7]);
// All compressed operands are 32-bit modulo residues. No narrow-CSA sign extension.
wire [31:0] e0=mode[1] ? 32'b0 : t1;
wire [31:0] e1=mode[1] ? 32'b0 : d1;
wire [31:0] acc0=mode[0] ? oldvd[31:0] : 32'b0;
wire [31:0] acc1=mode[0] ? oldvd[63:32] : 32'b0;
wire [31:0] s2,c2,s3,c3,s4,c4,sh,ch;
assign {s2,c2}=csa(t0,d0,e0);
assign {s3,c3}=csa(e1,acc0,s2);
assign {s4,c4}=csa(c2,s3,c3);
assign {sh,ch}=csa(t1,d1,acc1);
wire [31:0] lo=s4+c4, hi=sh+ch;
assign result={mode[1] ? hi : 32'b0,lo};
endmodule
