module tb;
 reg clock=0,reset=1,req;reg [2:0] mode;
 reg [127:0] x,w,old,expected;
 wire ready,valid,error;wire [127:0] result;
 Dot #(.KIND(`KIND)) dut(clock,reset,req,mode,x,w,old,ready,valid,error,result);
 integer fd,n,ev,er,ok,i=0;
 initial begin
   req=0;mode=0;x=0;w=0;old=0;
   #2 clock=1;#2 clock=0;reset=0;
   fd=$fopen("vectors","r"); if(!fd)$fatal(1,"missing vectors");
   while(!$feof(fd))begin
     n=$fscanf(fd,"%d %d %h %h %h %d %d %d %h\n",req,mode,x,w,old,ok,ev,er,expected);
     if(n!=9)$fatal(1,"malformed vector %0d",i);
     #2;if(ready!==ok[0])$fatal(1,"ready at %0d",i);
     clock=1;#2;
     if(valid!==ev[0] || error!==er[0] || (valid && result!==expected))
        $fatal(1,"cycle=%0d mode=%0d valid/error=%b%b y=%h ref=%h",i,mode,valid,error,result,expected);
     clock=0;i=i+1;
   end
   $display("PASS cycles=%0d",i);
   $finish;
 end
endmodule
