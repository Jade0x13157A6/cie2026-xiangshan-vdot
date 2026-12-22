"""A8W4 folded multiplier study. No ISA change or inference-accuracy claim."""
from pathlib import Path
import tempfile,subprocess,sys,random
sys.path.insert(0,'../../scripts/final')
import stage4_csa_hybrid as flow
from stage4_workload_energy import pack
d=Path(tempfile.mkdtemp(prefix='r2precision.',dir=Path('../../..').resolve()))
print(d,flush=True)
(d/'vdot_ppa_study').symlink_to(Path('../../../vdot_ppa_study').resolve())
src=Path('../../results/stage4/csa-hybrid/csa_current.sv').read_text()
tops=['csa_current','fold_lo','fold_hi','parallel4']
(d/'csa_current.sv').write_text(src)
for top in tops[1:]:
    text=src.replace('csa_current',top).replace('output wire invalid);','output wire invalid,input wire int4);')
    text=text.replace('genvar g,i;', '''wire dual=int4 && !mode[1];
wire signed [11:0] lo[0:7],hi[0:7];
genvar g,i;''')
    # Signed high nibble is shared. In byte mode lo needs a +16*x correction for bit3=1.
    body='''
  assign hi[i]=x*$signed(y[7:4]);
  assign lo[i]=x*$signed(y[3:0]);
  wire signed [15:0] l={{4{lo[i][11]}},lo[i]};
  wire signed [15:0] h={{4{hi[i][11]}},hi[i]};
  wire signed [15:0] corr=y[3]?{{8{x[7]}},x}:16'sd0;
'''
    if top=='fold_lo':body+='  assign p[i]=l+((h+corr)<<<4);'
    elif top=='fold_hi':
        body=body.replace("assign lo[i]=x*$signed(y[3:0]);","wire signed [11:0] u=x*$signed({1'b0,y[2:0]});")
        body+='''
  wire signed [15:0] base={{4{u[11]}},u};
  assign lo[i]=base-(corr<<<3);
  assign p[i]=base+(corr<<<3)+(h<<<4);'''
    else:body+='  assign p[i]=x*y;'
    text=text.replace('  assign p[i]=x*y;',body)
    text=text.split('wire [31:0] acc0=')[0]+'''
wire [31:0] lo_sum=$signed(lo[0])+$signed(lo[1])+$signed(lo[2])+$signed(lo[3])+
                   $signed(lo[4])+$signed(lo[5])+$signed(lo[6])+$signed(lo[7]);
wire [31:0] hi_sum=$signed(hi[0])+$signed(hi[1])+$signed(hi[2])+$signed(hi[3])+
                   $signed(hi[4])+$signed(hi[5])+$signed(hi[6])+$signed(hi[7]);
wire [31:0] low=(dual?lo_sum:(mode[1]?l:d))+(mode[0]?oldvd[31:0]:0);
wire [31:0] high=(dual?hi_sum:h)+(mode[0]?oldvd[63:32]:0);
assign result={dual||mode[1]?high:32'd0,low};
endmodule
'''
    (d/(top+'.sv')).write_text(text)
count=int(sys.argv[1])
rng=random.Random(20261221)
with (d/'cases').open('w') as f:
    for i in range(count):
        a=[rng.randrange(-128,128) for _ in range(8)]
        w=[rng.randrange(-128,128) for _ in range(8)]
        if i<256:a=[-128]*8;w=[i-128]*8
        m=[rng.choice([3,5,6,9,10,12]) for _ in range(4)]
        if i%19==0:m[0]=0
        mode=(i//2)%4
        old=[rng.getrandbits(32) for _ in range(2)]
        def nibble(v):return (v+8)%16-8
        dot=[sum(x*nibble(y>>s) for x,y in zip(a,w))+(old[j] if mode&1 else 0) for j,s in enumerate((0,4))]
        print(*(format(v,'x') for v in [mode,pack(a,8),pack(w,8)|(pack(m,4)<<64),pack(old,32),pack(dot,32)]),file=f)
(d/'tb.sv').write_text('''module tb;
logic [1:0] mode; logic [63:0] a,oldvd,expected;logic [79:0] w;logic int4;
wire [63:0] r0,r1,r2,r3; wire i0,i1,i2,i3;
csa_current u0(mode,a,w,oldvd,r0,i0);
fold_lo u1(mode,a,w,oldvd,r1,i1,int4);
fold_hi u2(mode,a,w,oldvd,r2,i2,int4);
parallel4 u3(mode,a,w,oldvd,r3,i3,int4);
integer fd,n;
initial begin
 fd=$fopen("cases","r");
 for(n=0;n<COUNT;n=n+1)begin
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
'''.replace('COUNT',str(count)))
if count<=256:
    subprocess.run(['iverilog','-g2012','-s','tb','-o','test',*[x+'.sv' for x in tops],'tb.sv'],check=True,cwd=d)
    subprocess.run(['vvp','test'],check=True,cwd=d)
else:flow.run_comparison(d,d,tops,jobs=1)
