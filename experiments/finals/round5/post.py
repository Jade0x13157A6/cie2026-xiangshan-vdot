"""Parse snapshots in database units, trace the first setup path, preserve each timing stage."""
from ppa import *
def slacks(t):
    return [float(re.search(rf'{kind} {mode}\s+([-+.0-9]+)',t)[1]) for mode in ('max','min') for kind in ('worst slack','wns','tns')]
def cells(path):
    with open(path) as f:
        dbu,x,y,u,v=map(int,next(f).split())
        lib={}
        for l in f:
            n,m,a,b,w,h=l.split()
            lib[n]=(m,int(a),int(b),int(w),int(h))
    return (dbu,x,y,u,v),lib
def stats(v,st,c,l):
    dbu,x,y,u,t=c
    core=(u-x)*(t-y)/dbu**2
    def size(prefix):
        a=[w*h for m,_,_,w,h in l.values() if m.startswith(prefix)]
        return len(a),sum(a)/dbu**2
    n,A=size('');ff,S=size('DFF');clk,B=size('CLKBUF')
    return [v,st,n,ff,round(A,4),round(A-S,4),round(S,4),round(core,4),round(100*A/core,3),clk,round(B,4)]
def draw(d,stage,output,title):
    c,l=cells(d/(stage+'.cells'));db,x,y,u,v=c
    from html import escape
    path=set();pins=[]
    f=d/(stage+'.max.rpt')
    if f.exists():
        a=f.read_text().split('data arrival time')[0]
        for n in re.findall(r'([A-Za-z0-9_.$-]+)/[A-Za-z0-9_]+\s+\(',a):
            if n in l and n not in path:path.add(n);pins.append(n)
    groups=collections.defaultdict(list);points={}
    for n,(m,i,j,w,h) in l.items():
        if i<x or j<y:continue
        color='#ED4F30' if n in path else '#138A76' if m.startswith('DFF') else '#E4A73D' if m.startswith('CLKBUF') else '#AEC5D5'
        groups[color].append(f'M{i} {v-j-h}h{w}v{h}h-{w}Z')
        points[n]=f'{i+w//2},{v-j-h//2}'
    with output.open('w') as f:
        print('<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1300" viewBox="0 0 1200 1300"><rect width="100%" height="100%" fill="white"/>',file=f)
        print(f'<text x="30" y="44" font-family="sans-serif" font-size="26">{escape(title)}</text><text x="30" y="81" font-family="sans-serif" font-size="19">OpenDB cell footprints   /   green DFF   /   amber CLKBUF   /   red setup path order, not wire geometry</text>',file=f)
        print(f'<svg x="20" y="100" width="1160" height="1160" viewBox="{x} 0 {u-x} {v-y}">',file=f)
        for k,g in groups.items():print(f'<path fill="{k}" d="{"".join(g)}"/>',file=f)
        if pins:print('<polyline fill="none" stroke="#C92B23" stroke-width="1500" points="'+' '.join(points[n] for n in pins)+'"/>',file=f)
        print('</svg></svg>',file=f)
    return pins
def parse(src,out):
    out.mkdir(exist_ok=True)
    physical=[];timing=[];paths=[]
    for v in ['fixed','pair']:
        d=src/v
        log=(d/'openroad.log').read_text()
        assert 'R5 GLOBAL DONE' in log,v
        for st in ['floor','placed','tree','cts','global']:
            physical.append(stats(v,st,*cells(d/(st+'.cells'))))
            if st in ['cts','global']:
                timing.append([v,st,*slacks(log.split('R5 TIME '+st)[1])])
                for mode in ['max','min']:
                    t=(d/f'{st}.{mode}.rpt').read_text().split('data arrival time')[0]
                    paths.append([v,st,mode,*[re.search(k+r':\s+(\S+)',t)[1] for k in ('Startpoint','Endpoint')],'/'.join(re.findall(r'\((\w+_X\d+)\)',t))])
        pins=draw(d,'global',out/('10-'+v+'.svg'),v+' | VIAluFix | global routing')
        print(v,len(pins),'setup path cells')
    save(out,'physical','design stage cells DFF total_um2 comb_um2 seq_um2 core_um2 util_pct CLKBUF CLKBUF_um2',physical)
    save(out,'timing','design stage setup_ns max_wns max_tns hold_ns min_wns min_tns',timing)
    save(out,'paths','design stage mode start end cell_arc_sequence',paths)
if __name__=='__main__':parse(Path(sys.argv[1]),Path(sys.argv[2]))
