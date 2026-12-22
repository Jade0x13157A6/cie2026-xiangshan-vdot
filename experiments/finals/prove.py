"""Prove the two post-group networks for arbitrary 18-bit signed group sums."""
from pathlib import Path
import tempfile,subprocess,sys
out=Path(tempfile.mkdtemp())
for top in ['merged','isolate']:
    src=(Path(sys.argv[1])/(top+'.sv')).read_text()
    tail=src[src.index('function automatic [31:0] add3'):]
    sv="""module proof(input [1:0] mode,input signed [17:0] a,b,input [63:0] oldvd,output ok);
wire [63:0] result;
wire [31:0] l={{14{a[17]}},a},h={{14{b[17]}},b};
wire [31:0] reflo=(mode[1] ? l : l+h)+(mode[0] ? oldvd[31:0] : 32'b0);
wire [31:0] refhi=mode[1] ? h+(mode[0] ? oldvd[63:32] : 32'b0) : 32'b0;
assign ok=result=={refhi,reflo};
"""+tail
    path=out/(top+'.sv')
    path.write_text(sv)
    subprocess.run(['yosys','-p',f'read_verilog -sv {path}; prep -top proof; sat -verify -prove ok 1 -timeout 30'],check=True)
