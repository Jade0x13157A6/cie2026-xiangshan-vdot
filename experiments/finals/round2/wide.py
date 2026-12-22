"""Isolated concepts, no assigned opcode. Python integer oracle, four-way matched STA."""
import random,sys,tempfile,subprocess
from pathlib import Path
sys.path.insert(0,'../../scripts/final')
import stage4_csa_hybrid as flow
d=Path(tempfile.mkdtemp(prefix='r2wide.',dir=Path('../../..').resolve()))
print(d,flush=True)
(d/'vdot_ppa_study').symlink_to(Path('../../../vdot_ppa_study').resolve())
src=Path('../../results/stage4/csa-hybrid/csa_current.sv').read_text()
tops=['csa_current','pair4','pair8','single16']
(d/'csa_current.sv').write_text(src)
# Broadcast four activations to two weight rows in dense mode.
pair=src.replace('csa_current','pair4').replace(': a[8*i +: 8]',': a[8*(i%4) +: 8]')
(d/'pair4.sv').write_text(pair.split('wire [31:0] acc0=')[0]+'''
assign result={h+(mode[0]?oldvd[63:32]:32'b0),l+(mode[0]?oldvd[31:0]:32'b0)};
endmodule
''')
for name in tops[2:]:
    # In sparse mode w holds 16 nonzeros, a holds 8 activations + 8 masks.
    # This avoids a fourth read port, but packing a is a software cost.
    wide=src.split('wire [18:0] s0,')[0].replace('csa_current',name).replace('[63:0]','[127:0]').replace('[79:0]','[127:0]').replace('[3:0] invalid_mask','[7:0] invalid_mask')
    wide=wide.replace('w[64+','a[64+').replace('[0:7]','[0:15]').replace('g<4','g<8').replace('i<8','i<16').replace('j<8','j<16')
    if name=='pair8':wide=wide.replace(': a[8*i +: 8]',': a[8*(i%8) +: 8]')
    wide+='''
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
'''
    if name=='pair8':
        wide+='''
wire [31:0] lo=part[0]+(mode[1]?0:part[1])+inc[0];
wire [31:0] hi=part[2]+part[3]+inc[1];
assign result={mode[1]?{s3,s2,s1}:{64'b0,hi},lo};
'''
    else:
        wide+='''
wire [31:0] lo=part[0]+(mode[1]?0:part[1]+part[2]+part[3])+inc[0];
assign result={mode[1]?{s3,s2,s1}:96'b0,lo};
'''
    (d/(name+'.sv')).write_text(wide+'endmodule\n')
def pack(a,b):
    return sum((x&((1<<b)-1))<<(i*b) for i,x in enumerate(a))
rng=random.Random(20261220)
legal=(3,5,6,9,10,12)
count=int(sys.argv[1])
with (d/'cases').open('w') as f:
    for i in range(count):
        mode=i%4
        a=[rng.randrange(-128,128) for _ in range(16)]
        w=[rng.randrange(-128,128) for _ in range(16)]
        acc=[rng.getrandbits(32) for _ in range(4)]
        if i<8:a=[-128]*16;w=[-128 if i<4 else 127]*16;acc=[0x7fffffff,0x80000000]*2
        masks=[rng.choice(legal) for _ in range(8)]
        if i%12>=8:masks[rng.randrange(8)]=rng.choice([0,1,7,15])
        fields=[mode,pack(a,8),pack(w,8),pack(acc,32),pack(masks,4)]
        for idx,(lanes,k) in enumerate([(8,8),(8,4),(16,8),(16,16)]):
            invalid=mode>=2 and any(m not in legal for m in masks[:lanes//2])
            if mode>=2:
                act=[a[(g%2)*4+j] for g,m in enumerate(masks[:lanes//2]) for j in range(4) if (m>>j)&1]
                k=4
            else:act=(a[:k]*(lanes//k))
            p=[x*y for x,y in zip(act,w)]
            fields.extend([int(invalid),pack([sum(p[t:t+k])+(acc[t//k] if mode&1 else 0) for t in range(0,lanes,k)],32)])
        print(*(format(v,'x') for v in fields),file=f)
(d/'tb.sv').write_text('''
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
 for(n=0;n<COUNT;n=n+1)begin
 if($fscanf(fd,"%h %h %h %h %h %h %h %h %h %h %h %h %h",mode,a,w,oldvd,masks,b0,e0,b1,e1,b2,e2,b3,e3)!=13)$fatal;
 #1;
 if({i0,i1,i2,i3}!=={b0,b1,b2,b3} || (!i0&&r0!==e0[63:0]) || (!i1&&r1!==e1[63:0]) || (!i2&&r2!==e2) || (!i3&&r3!==e3))$fatal(1,"case %d",n);
 end
 $display("CSA HYBRID ALL PASS count=%d seed=20261220 invalid flag only",n);
 $finish;
end
endmodule
'''.replace('COUNT',str(count)))
if count<=256:
    subprocess.run(['iverilog','-g2012','-s','tb','-o','test',*[x+'.sv' for x in tops],'tb.sv'],check=True,cwd=d)
    subprocess.run(['vvp','test'],check=True,cwd=d)
else:flow.run_comparison(d,d,tops,jobs=1)
