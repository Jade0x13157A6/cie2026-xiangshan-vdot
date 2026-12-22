"""Generate P1 from the literal P0 arithmetic. Keep P0's separately measured source frozen."""
from pathlib import Path
src=Path(__file__).parent
base=(src/'byte_core.sv').read_text()
orig=base.split('module Dot #')[0]
extended=orig[orig.index('module ByteCore'):]
def edit(a,b):
    global extended
    assert extended.count(a)==1
    extended=extended.replace(a,b)
edit('module ByteCore #(parameter KIND=2)','module SharedBanks #(parameter KIND=2)')
edit('output [63:0] data, output bad);','''input wide,second, input [127:0] saved_x, input [63:0] saved_wh,
 output signed [27:0] slice, output [63:0] data, output bad);''')
edit('localparam W=19;', 'localparam W=20;')
edit('wire signed [15:0] product=$signed(a8)*$signed(b8);','''// x = unsigned low + 256 * signed high. For each phase both banks
   // use the same weight byte, unsigned in phase zero, signed in phase one.
   wire [7:0] xl=second?saved_x[16*I+:8]:x[16*I+:8];
   wire [7:0] xh=second?saved_x[16*I+8+:8]:x[16*I+8+:8];
   wire [7:0] wb=second?saved_wh[8*I+:8]:w[16*I+:8];
   wire signed [8:0] ax=wide ? (j<8?{1'b0,xl}:{xh[7],xh}) : {a8[7],a8};
   wire signed [8:0] bw=wide ? {second & wb[7],wb} : {b8[7],b8};
   wire signed [17:0] product=ax*bw;''')
edit('assign data={high,low};', '''assign data={high,low};
 wire signed [27:0] left=hi, right=lo;
 assign slice=(left<<<8)+right;''')
(src/'multi.sv').write_text(orig+extended+(src/'word_top.svh').read_text())
