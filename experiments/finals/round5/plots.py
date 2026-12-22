"""Portable SVG evidence, generated from verified logs without a graphical desktop."""
from ppa import pkg
from html import escape
import sys,csv
from pathlib import Path
src=pkg/'evidence'
data=Path(sys.argv[1])
dest=Path(sys.argv[2]);dest.mkdir(exist_ok=True)
def rows(n,root=data):return list(csv.DictReader(open(root/(n+'.csv'))))
ink='#15314A';blue='#275DAB';green='#00776D';red='#B14526';pale='#E9F0F6'
def begin(title,tag,height=600):
    global s
    s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{height}" viewBox="0 0 1120 {height}"><rect width="100%" height="100%" fill="white"/><g font-family="DejaVu Sans, sans-serif">']
    text(32,46,title,28,ink,'bold');text(32,79,tag,16,blue)
def text(x,y,t,z=17,c=ink,w='normal',a='start'):
    s.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-size="{z}" fill="{c}" font-weight="{w}">{escape(str(t))}</text>')
def box(x,y,w,h,c=pale,caption='',fg=ink,z=17):
    s.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{c}"/>')
    if caption:text(x+w/2,y+h/2+z*.33,caption,z,fg,'bold','middle')
def line(x,y,a,b,c=blue):
    s.append(f'<path d="M{x},{y} L{a},{b}" stroke="{c}" stroke-width="2" fill="none"/>')
def done(n):(dest/(n+'.svg')).write_text('\n'.join(s+['</g></svg>']))
if '--coverage' not in sys.argv:
    begin('01    Five vector operations','OPIVV  •  vm = 1  •  SEW 8  •  LMUL 1  •  signed INT8 operands  •  128-bit vd',530)
    for j,row in enumerate([['Instruction','Match','Products','old vd','Result'],['VDOT','E6000057','8','—','1 × INT32'],['VDOT.S24','EA000057','2 × 4','—','2 × INT32'],['VDOTACC','CA000057','8','word 0','1 × INT32'],['VDOT.S24.ACC','EE000057','2 × 4','words 0,1','2 × INT32'],['VDOT2ACC','CE000057','2 × 8','words 0,1','2 × INT32']]):
        for i,(x,w,t) in enumerate(zip([32,277,488,672,870],[240,206,179,193,215],row)):
            box(x,112+j*51,w,46,ink if not j else green if j==5 else pale,t,'white' if j in (0,5) else ink)
    text(32,461,'Mask FE00707F.  VDOT keeps vd for vstart ≥ vl.  Other forms require VL 8 and vstart 0.')
    text(32,493,'Active results clear unused upper bits.  S24 consumes four 2-of-4 masks in vs2[79:64].')
    done('01-isa')
    begin('02    VDOT2ACC.VV  /  two independent reductions','One instruction  •  three vector reads  •  one destination  •  no carry between words',512)
    box(30,182,155,100,blue,'vs1[63:0]','white')
    for i,c in enumerate([blue,green]):
        y=130+i*195
        line(185,232,240,y+55,c);line(395,y+55,447,y+55,c);line(590,y+55,654,y+55,c);line(800,y+55,898,232,c)
        box(227,y-19,178,38,pale,['vs2[63:0]','vs2[127:64]'][i])
        box(227,y+27,178,56,c,'8 × INT8 MUL','white')
        box(436,y+27,161,56,pale,'CSA → sum')
        box(642,y-19,172,38,pale,f'old vd[{i}]')
        box(642,y+27,172,56,c,'ADD mod 2³²','white')
    box(889,166,200,132,ink,'0⁶⁴ | hi | lo','white')
    text(34,458,'Low bank shared with dense and sparse.  Upper weights gated.  High adder shared with SparseACC.')
    done('02-datapath')
    begin('03    Packed matrix tile  /  K step of eight','zero  •  16 rows per group  •  128 contiguous weight bytes  •  two rows per register',539)
    for j in range(8):
        x=34+j*132
        for i in range(2):box(x,127+i*57,123,51,[blue,green][i],f'row {2*j+i}   ×8','white',16)
        text(x+61,268,f'v{16+j}',16,ink,'bold','middle')
        line(x+61,292,x+61,320)
    box(34,320,1047,53,pale,'One activation vector   •   a[k ... k+7]   •   shared across all 16 rows')
    text(34,421,'Offset within stripe = 128 × floor(k / 8) + 8 × row + k mod 8')
    text(34,460,'Rows round up to 16.  K rounds up to 16.  Zero padding and dynamic result VL preserve the 172 tail.')
    done('03-layout')
    begin('04    Resident activation schedule  /  K = 64','Excerpt from shanhai_dot2_zero   •   program order, not measured issue slots',550)
    for i,(l,r) in enumerate([('v0 – v7','8 activation chunks loaded once before the row loop'),('v8 – v15','Clear 8 accumulators with one e32, m8 vector move'),('v16 – v23','Load 128 B  →  update v8, v12, v9, v13, v10, v14, v11, v15'),('v24 – v31','Load next stripe  →  same interleaving with next shared activation'),('v8 – v11','4 × slideup by two words  →  packed group of 16 results'),('e32, m4','Set actual row VL  →  convert, scale per row, scale by input, store')]):
        box(32,110+i*61,184,55,green if i in (0,4) else blue,l,'white')
        box(222,110+i*61,860,55,pale,r)
    text(34,515,'W2 uses a different K path.  Count in a 16-step guest window at position 0: 16,448 dual dot instructions.')
    done('04-schedule')
    begin('07    Arithmetic design space  /  independent blocks','Nangate45  •  combinational only  •  area and delay minimized  •  labels show beats per 128 dense tasks',615)
    D=rows('dse')
    for x in [5000,7000,9000,11000]:
        a=130+(x-4500)*.13
        line(a,130,a,495,pale);text(a,524,x,16,ink,'normal','middle')
    for t in [2,2.5,3,3.5]:
        y=490-(t-2)*213
        line(115,y,1030,y,pale);text(63,y+6,t)
    text(32,121,'ns');text(855,552,'Cell area (µm²)')
    for r in D:
        x=130+(float(r['area_um2'])-4500)*.13;y=490-(float(r['delay_ns'])-2)*213
        label=r['arithmetic'];front=all(q==r or float(q['area_um2'])>float(r['area_um2']) or float(q['delay_ns'])>float(r['delay_ns']) for q in D)
        box(x-8,y-8,16,16,green if front else blue)
        text(x+16 if x<600 else x-16,y+5,label+'  /  '+r['beats_per_128'],17,ink,'bold','start' if x<600 else 'end')
    text(32,588,'Green marks the area–delay Pareto set only.  Pair8 halves input beats.  Neither axis measures CPU speed.')
    done('07-dse')
    begin('08    System throughput and module cost','Two greedy steps at a common clock  •  fixed eight-multiply core vs dual-eight core  •  RVV omitted from area ratio',521)
    A={r['design']:float(r['total_um2']) for r in rows('mapped')}
    C={r['mode']:int(r['cycles_med']) for r in rows('results',src)}
    ratio=A['pair']/A['fixed'];through=C['swg']/C['zero']
    for i,(name,z) in enumerate([('VIAluFix area',ratio),('Forward throughput',through),('Throughput / module area',through/ratio)]):
        y=137+110*i
        text(34,y+19,name,18,ink,'bold')
        for j,f in enumerate((1,z)):
            box(344,y+31*j,415*f,26,[blue,green][j]);text(358+415*f,y+31*j+19,f'{f:.3f}×',16)
    text(34,480,'Blue = fixed + swg.  Green = pair + zero.  Proxy includes software changes and excludes the rest of the core.')
    done('08-area')
    begin('09    Equal work  /  mapped VIAluFix energy','128 tasks  •  zero-delay gate VCD  •  Nangate45  •  100 MHz  •  total pJ per task including leakage',547)
    for i,r in enumerate(rows('power')):
        y=117+54*i+(i//3)*21
        text(34,y+24,r['task']+'   /   '+r['design'],17,ink,'bold')
        v=float(r['pJ_per_task'])
        box(232,y,6.45*v,34,dict(fixed=blue,compat='#687B94',pair=green)[r['design']])
        text(244+6.45*v,y+23,f"{v:.2f} pJ",16)
    text(34,498,'Dense updates two rows.  Compat uses legacy opcodes on dual-eight hardware.  Sparse uses one S24.ACC.')
    done('09-energy')
def coverage():
    begin('11    Evidence by instruction','P   passed in cited scope      N   standalone NEMU only      U   unverified here      —   not applicable',998)
    for i,n in enumerate(['Dense','Sparse','DenseACC','SparseACC','VDOT2ACC']):text(416+i*146,126,n,16,ink,'bold','middle')
    for j,r in enumerate(rows('coverage')):
        y=140+j*37
        text(32,y+21,r['scope'],16)
        for i,v in enumerate(list(r.values())[1:6]):box(347+i*146,y,138,31,{'P':green,'U':red,'X':pale,'N':blue}[v],v if v!='X' else '—',ink if v=='X' else 'white',15)
    done('11-coverage')
coverage()
if '--coverage' in sys.argv:sys.exit(0)
begin('12    Greedy feedback  /  final dual-eight core','BOS 1  •  mode 9  •  full Difftest  •  16 consecutive positions  •  validation binary with cache checks',575)
R=[r for r in rows('feedback',src) if r['length']=='16']
for i,r in enumerate(R):
    x=32+i*66;h=int(r['cycles'])/430
    box(x,361-h,56,h,green if i>=8 else blue)
    text(x+28,386,i,15,ink,'normal','middle');box(x,404,56,37,pale,r['output'])
text(32,116,'Bar height = cycles per position.  Labels below = position and output token ID.')
text(32,489,(src/'decode.log').read_text().splitlines()[1],20,ink,'bold')
text(32,531,'Independent NEMU compared all logits and active K/V prefixes with Host.  These are not timing benchmark windows.')
done('12-feedback')
