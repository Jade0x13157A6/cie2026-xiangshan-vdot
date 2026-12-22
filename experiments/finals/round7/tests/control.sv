// Standalone instruction + control model around frozen R6. Not generated XiangShan.
module Test;
  reg [31:0] insn;
  reg [127:0] x,w;
  reg [63:0] old;
  reg [7:0] vl,start;
  reg [2:0] lmul;
  reg [1:0] sew;
  reg [2:0] mode;
  always @* case(insn & 32'hfe00707f)
    32'he6000057:mode=0;
    32'hea000057:mode=1;
    32'hca000057:mode=2;
    32'hee000057:mode=3;
    32'hce000057:mode=4;
    32'hd2000057:mode=5;
    default:mode=7;
  endcase
  wire [63:0] result;
  wire bad;
  ByteCore #(.KIND(2)) dut(mode,x,w,old,result,bad);
  wire illegal=bad || sew!=0 || lmul!=0 ||
               (mode!=0 && (start!=0 || vl!=(mode==5?16:8)));
  integer f,i,aliasreg,err,n;
  reg [31:0] gold;
  initial begin
    f=$fopen("vectors","r");
    old=64'hf1234567ffffffff;
    for(i=0;i<40;i=i+1) begin
      n=$fscanf(f,"%h %h %h %h %d %d %d %d %d %d %h",x[127:64],x[63:0],w[127:64],w[63:0],aliasreg,sew,lmul,vl,start,err,gold);
      insn=32'hd2208057|(aliasreg<<7); #1;
      if(n!=11 || illegal!==err[0] || (!err && result!=={32'b0,gold})) $fatal(1,"case %d n=%d x=%h w=%h illegal=%b res=%h gold=%h mode=%d",i,n,x,w,illegal,result,gold,mode);
    end
    start=0;vl=16;insn=32'hd02081d7;#1;if(illegal!==1'b1)$fatal;
    x={{8{8'd2}},{8{8'd1}}};w=x;old=64'h00000000ffffffff;
    vl=8;insn=32'he62081d7;#1;if(illegal!==0 || result!==8)$fatal;
    vl=16;insn=32'hd22081d7;#1;if(illegal!==0 || result!==40)$fatal;
    vl=8;insn=32'hce2081d7;#1;if(illegal!==0 || result!==64'h1000000007)$fatal;
    insn=32'hca2081d7;#1;if(illegal!==0 || result!==7)$fatal;
    w[79:64]=16'h3333;
    insn=32'hea2081d7;#1;if(illegal!==0 || result!==64'h400000004)$fatal;
    insn=32'hee2081d7;#1;if(illegal!==0 || result!==64'h400000003)$fatal;
    $display("PASS standalone control + R6 ByteCore: 40 shared, vm=0, 6 mode transitions");
    $finish;
  end
endmodule
