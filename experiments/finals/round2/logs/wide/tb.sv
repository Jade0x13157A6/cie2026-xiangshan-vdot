
module tb;
logic [127:0] a,w,oldvd,e0,e1,e2,e3;
logic [31:0] masks;
logic [1:0] mode;
logic b0,b1,b2,b3;
wire [63:0] r0,r1;
wire [127:0] r2,r3;
wire i0,i1,i2,i3;
wire [127:0] ax=mode[1]?{32'd0,masks,a[63:0]}:a;
csa_current u0(mode,a[63:0],{masks[15:0],w[63:0]},oldvd[63:0],r0,i0);
pair4 u1(mode,a[63:0],{masks[15:0],w[63:0]},oldvd[63:0],r1,i1);
pair8 u2(mode,ax,w,oldvd,r2,i2);
single16 u3(mode,ax,w,oldvd,r3,i3);
integer fd,n;
initial begin
 fd=$fopen("cases","r");
 for(n=0;n<16384;n=n+1)begin
 if($fscanf(fd,"%h %h %h %h %h %h %h %h %h %h %h %h %h",mode,a,w,oldvd,masks,b0,e0,b1,e1,b2,e2,b3,e3)!=13)$fatal;
 #1;
 if({i0,i1,i2,i3}!=={b0,b1,b2,b3} || (!i0&&r0!==e0[63:0]) || (!i1&&r1!==e1[63:0]) || (!i2&&r2!==e2) || (!i3&&r3!==e3))$fatal(1,"case %d",n);
 end
 $display("CSA HYBRID ALL PASS count=%d seed=20261220 invalid flag only",n);
 $finish;
end
endmodule
