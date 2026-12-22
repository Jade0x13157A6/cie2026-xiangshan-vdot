module pair8(input wire [1:0] mode, input wire [127:0] a, input wire [127:0] w, input wire [127:0] oldvd, output wire [127:0] result, output wire invalid);

wire [7:0] invalid_mask;
wire signed [15:0] p [0:15];
genvar g,i;
generate for (g=0; g<8; g=g+1) begin: MASK
  wire [3:0] m = a[64+4*g +: 4];
  wire [2:0] n = {2'b0,m[0]}+{2'b0,m[1]}+{2'b0,m[2]}+{2'b0,m[3]};
  assign invalid_mask[g] = n != 3'd2;
end
for (i=0; i<16; i=i+1) begin: MUL
  localparam integer BASE=((i/2)%2)*4;
  wire [3:0] m=a[64+4*(i/2) +: 4];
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
  wire signed [7:0] x=mode[1] ? sel : a[8*(i%8) +: 8];
  wire signed [7:0] y=w[8*i +: 8];
  assign p[i]=x*y;
end endgenerate
assign invalid=mode[1] && (|invalid_mask);
function automatic [37:0] csa(input [18:0] x,y,z);
  reg [18:0] s,c;
  begin s=x^y^z; c=((x&y)|(x&z)|(y&z))<<1; csa={s,c}; end
endfunction
wire [18:0] q[0:15];
genvar j;
generate for(j=0;j<16;j=j+1) begin: EXT
 assign q[j]={{3{p[j][15]}},p[j]};
end endgenerate

wire signed [31:0] part[0:3];
genvar r;
generate for(r=0;r<4;r=r+1)begin: GROUP
  wire [18:0] s,c,t,b;
  assign {s,c}=csa(q[4*r],q[4*r+1],q[4*r+2]);
  assign {t,b}=csa(s,c,q[4*r+3]);
  wire [18:0] x=t+b;
  assign part[r]={{13{x[18]}},x};
end endgenerate
wire [31:0] inc[0:3];
generate for(r=0;r<4;r=r+1)begin: ACC
  assign inc[r]=mode[0]?oldvd[32*r+:32]:0;
end endgenerate
wire [31:0] s1=part[1]+inc[1],s2=part[2]+inc[2],s3=part[3]+inc[3];

wire [31:0] lo=part[0]+(mode[1]?0:part[1])+inc[0];
wire [31:0] hi=part[2]+part[3]+inc[1];
assign result={mode[1]?{s3,s2,s1}:{64'b0,hi},lo};
endmodule
