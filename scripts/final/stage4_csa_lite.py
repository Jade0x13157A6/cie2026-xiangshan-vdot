#!/usr/bin/env python3
"""Generate isolated datapath candidates; no XiangShan source changes."""
import argparse
from pathlib import Path
import subprocess
import shutil
import os
import re

ap=argparse.ArgumentParser()
ap.add_argument('--root',type=Path,default=Path.home()/'work/xiangshan-vdot')
ap.add_argument('--generate-only',action='store_true')
args=ap.parse_args()
root=args.root.resolve()
lib=root/'vdot_ppa_study/pdk/nangate45/NangateOpenCellLibrary_typical.lib'
out=root/'cie2026-jade-vdot/results/stage4/csa-lite'
assert lib.is_file(),f'Missing liberty: {lib}'
out.mkdir(parents=True,exist_ok=True)
# 00 dense, 01 denseacc, 10 sparse, 11 sparseacc. Inputs are low 80 bits of VRFs.
ports='input wire [1:0] mode, input wire [63:0] a, input wire [79:0] w, input wire [63:0] oldvd, output wire [63:0] result, output wire invalid'
common='''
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
'''
def csa(width):
    return f'''function automatic [{width*2-1}:0] csa(input [{width-1}:0] x,y,z);
  reg [{width-1}:0] s,c;
  begin s=x^y^z; c=((x&y)|(x&z)|(y&z))<<1; csa={{s,c}}; end
endfunction
wire [{width-1}:0] q[0:7];
genvar j;
generate for(j=0;j<8;j=j+1) begin: EXT
 assign q[j]={{{{{width-16}{{p[j][15]}}}},p[j]}};
end endgenerate
wire [{width-1}:0] s0,c0,s1,c1,t0,d0,t1,d1;
assign {{s0,c0}}=csa(q[0],q[1],q[2]);
assign {{t0,d0}}=csa(s0,c0,q[3]);
assign {{s1,c1}}=csa(q[4],q[5],q[6]);
assign {{t1,d1}}=csa(s1,c1,q[7]);
'''
a='''wire [18:0] g0=t0+d0, g1=t1+d1;
wire [18:0] dense=g0+g1;
wire [31:0] d={{13{dense[18]}},dense};
wire [31:0] l={{13{g0[18]}},g0}, h={{13{g1[18]}},g1};
wire [31:0] acc0=(mode==2'b01 ? d : l)+oldvd[31:0];
wire [31:0] acc1=h+oldvd[63:32];
wire [31:0] dout=mode[0] ? acc0 : d;
wire [63:0] sout=mode[0] ? {acc1,acc0} : {h,l};
assign result=mode[1] ? sout : {32'b0,dout};
'''
b='''// All compressed operands are 32-bit modulo residues. No narrow-CSA sign extension.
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
'''
for name,width,body in [('csa_current',19,a),('csa_fused',32,b)]:
    (out/f'{name}.sv').write_text(f'module {name}({ports});\n'+common+csa(width)+body+'endmodule\n')
tb='''module tb;
reg [1:0] mode;
reg [63:0] a,oldvd;
reg [79:0] w;
wire [63:0] r0,r1;
wire inv0,inv1;
csa_current u0(mode,a,w,oldvd,r0,inv0);
csa_fused u1(mode,a,w,oldvd,r1,inv1);
integer n,m,i,g,j,idx,aa,bb;
reg [31:0] lo,hi;
reg [3:0] mask;
reg [3:0] masks[0:5];
reg bad;
reg [31:0] rng=32'h7c19a2bf;
function automatic [31:0] step(input [31:0] v);
 reg [31:0] x;
 begin x=v^(v<<13); x=x^(x>>17); step=x^(x<<5); end
endfunction
initial begin
 masks[0]=3; masks[1]=5; masks[2]=6; masks[3]=9; masks[4]=10; masks[5]=12;
 for(n=0;n<4096;n=n+1) begin
  rng=step(rng); a[31:0]=rng; rng=step(rng); a[63:32]=rng;
  rng=step(rng); w[31:0]=rng; rng=step(rng); w[63:32]=rng;
  rng=step(rng); oldvd[31:0]=rng; rng=step(rng); oldvd[63:32]=rng;
  for(g=0;g<4;g=g+1) begin rng=step(rng); w[64+4*g+:4]=masks[rng%6]; end
  if(n%31==0) w[67:64]=0;
  if(n%31==1) w[67:64]=15;
  if(n%31==2) w[67:64]=1;
  if(n%31==3) w[67:64]=7;
  if(n%16==0) begin a={8{8'h80}}; w[63:0]={8{8'h80}}; oldvd=64'h7fffffff7fffffff; end
  if(n%16==1) begin a={8{8'h80}}; w[63:0]={8{8'h7f}}; oldvd=64'h8000000080000000; end
  for(m=0;m<4;m=m+1) begin
   mode=m[1:0]; #1;
   lo=mode[0]?oldvd[31:0]:0; hi=(mode==3)?oldvd[63:32]:0; bad=0;
   if(!mode[1]) begin
    for(i=0;i<8;i=i+1) begin aa=$signed(a[8*i+:8]); bb=$signed(w[8*i+:8]); lo=lo+aa*bb; end
   end else begin
    for(g=0;g<4;g=g+1) begin
     mask=w[64+4*g+:4]; idx=0;
     for(j=0;j<4;j=j+1) if(mask[j]) begin
      if(idx<2) begin
       aa=$signed(a[8*((g%2)*4+j)+:8]); bb=$signed(w[8*(2*g+idx)+:8]);
       if(g<2) lo=lo+aa*bb; else hi=hi+aa*bb;
      end
      idx=idx+1;
     end
     if(idx!=2) bad=1;
    end
   end
   if(inv0!==bad || inv1!==bad) $fatal(1,"invalid flag n=%0d mode=%0d",n,m);
   if(!bad && (r0!=={hi,lo} || r1!=={hi,lo})) $fatal(1,"mismatch n=%0d mode=%0d expected=%h A=%h B=%h",n,m,{hi,lo},r0,r1);
  end
 end
 $display("CSA LITE ALL PASS cases=16384 modes=4 (invalid masks: flag only)"); $finish;
end
endmodule
'''
(out/'tb.sv').write_text(tb)
print('Generated isolated RTL:',out,flush=True)
if args.generate_only: raise SystemExit(0)
for tool in ('yosys','verilator','nice','timeout'):
    if not shutil.which(tool): raise SystemExit('Missing '+tool)
def run(name,cmd,limit=900):
    print('=== '+name+' ===',flush=True)
    log=out/(name+'.log')
    with log.open('w') as f:
        rc=subprocess.run(['nice','-n','10','timeout','--kill-after=20s',str(limit),'/usr/bin/time','-v', '-o',str(out/(name+'.resource.txt'))]+cmd,cwd=out,stdout=f,stderr=subprocess.STDOUT).returncode
    if rc:
        print(log.read_text(errors='replace')[-4000:]); raise SystemExit(f'{name} failed ({rc}); see {log}')
    print('PASS:',log,flush=True)
run('verify-build',['verilator','--binary','--timing','-j','2','-Wno-fatal','--top-module','tb','--Mdir','obj_tb','csa_current.sv','csa_fused.sv','tb.sv'])
run('verify',['./obj_tb/Vtb'])
assert 'CSA LITE ALL PASS' in (out/'verify.log').read_text()
sta=os.environ.get('STA_BIN') or shutil.which('sta') or shutil.which('opensta')
if sta and not Path(sta).is_absolute(): sta=shutil.which(sta)
lines=['Standalone combinational datapath; not VIAluFix or whole-core PPA.']
for name in ('csa_current','csa_fused'):
    # Same mapping objective for both candidates, no sequential cells.
    flow=f'read_verilog -sv {name}.sv; synth -top {name} -flatten -noabc; abc -liberty "{lib}"; clean; stat -liberty "{lib}"; write_verilog -noattr {name}.mapped.v'
    run(name+'-map',['yosys','-Q','-p',flow])
    txt=(out/(name+'-map.log')).read_text()
    areas=re.findall(r'Chip area[^:]*:\s*([0-9.]+)',txt)
    lines.append(f'{name}: area={areas[-1] if areas else "see mapping log"} um^2')
    if sta:
        tcl=f'''read_liberty {{{lib}}}
read_verilog {{{out/name}.mapped.v}}
link_design {name}
create_clock -name virtual_clk -period 10
set_input_delay 0 -clock virtual_clk [all_inputs]
set_input_transition 0.05 [all_inputs]
set_output_delay 0 -clock virtual_clk [all_outputs]
set_load 0.005 [all_outputs]
report_checks -path_delay max -group_path_count 5
report_worst_slack -max
exit
'''
        (out/(name+'.tcl')).write_text(tcl)
        run(name+'-sta',[sta,'-exit',name+'.tcl'],300)
    else:
        lines.append('  STA unavailable; no delay/Fmax claim.')
(out/'summary.txt').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
