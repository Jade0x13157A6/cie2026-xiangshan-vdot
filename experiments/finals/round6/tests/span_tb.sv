module span_tb;
 localparam B=`BITS;
 reg clock=0,reset=1,req=0,word=0;
 reg [B-1:0] a=0,b=0;
 reg [63:0] expected;
 wire valid,ready;wire [63:0] y;
 Span #(B,`PAR) dut(clock,reset,req,word,a,b,ready,valid,y);
 integer f,k,n=0,waited;
 task tick;begin #2 clock=1;#2 clock=0;#1;end endtask
 initial begin
    tick;reset=0;#1;
    f=$fopen("span.vec","r");if(!f)$fatal;
    while(!$feof(f))begin
      k=$fscanf(f,"%d %h %h %h\n",word,a,b,expected);
      if(k!=4 || ready!==1'b1)$fatal;
      req=1;tick;req=0;a=0;b=0;waited=0;
      while(valid!==1'b1 && waited<16)begin tick;waited=waited+1;end
      if(valid!==1'b1 || y!==expected || waited!=(`PAR?1:B/128)*(word?3:2))
         $fatal(1,"n=%0d cycles=%0d y=%h ref=%h",n,waited,y,expected);
      n=n+1;
    end
    $display("PASS width=%0d PAR=%0d n=%0d",B,`PAR,n);$finish;
 end
endmodule
