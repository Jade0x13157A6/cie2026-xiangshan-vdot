module tb;
logic [1:0] mode; logic [63:0] a,oldvd,expected;logic [79:0] w;logic int4;
wire [63:0] r0,r1,r2,r3; wire i0,i1,i2,i3;
csa_current u0(mode,a,w,oldvd,r0,i0);
fold_lo u1(mode,a,w,oldvd,r1,i1,int4);
fold_hi u2(mode,a,w,oldvd,r2,i2,int4);
parallel4 u3(mode,a,w,oldvd,r3,i3,int4);
integer fd,n;
initial begin
 fd=$fopen("cases","r");
 for(n=0;n<16384;n=n+1)begin
 if($fscanf(fd,"%h %h %h %h %h",mode,a,w,oldvd,expected)!=5)$fatal;
 int4=0; #1;
 if({i1,i2,i3}!=={3{i0}} || (!i0 && (r0!==r1||r0!==r2||r0!==r3)))$fatal(1,"int8 %d",n);
 if(!mode[1])begin
 int4=1; #1;
 if({i1,i2,i3}!==0||r1!==expected||r2!==expected||r3!==expected)$fatal(1,"int4 %d",n);
 end
 end
 $display("CSA HYBRID ALL PASS count=%d A8W4=%d",n,n/2);$finish;
end endmodule
