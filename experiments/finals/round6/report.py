"""Tabulate existing synthesis and timing logs, never launch a new design."""
import sys,re,csv,json
from pathlib import Path
d0,d1,mode,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
table=[];perf=[]
for k,label in enumerate(['fixed8','pair8','cfg8','separate','folded']):
    d=(d0 if k<=2 else d1)/f'map{k}'
    p=['','']
    area=None
    if (d/'summary.json').exists():
        r=json.loads((d/'summary.json').read_text())
        assert k==r['kind']
        area=r['area_um2']
        mul=re.findall(r'(?m)^\s*(\d+)\s+\$mul_(\d+)\s*$',(d/'map.log').read_text())
        assert sum(int(x) for x,b in mul)==[8,16,16,24,16][k],mul
        if k and (mode/f'pair{k}.log').exists():
            t=(mode/f'pair{k}.log').read_text()
            p=[re.search(r'([.0-9]+)\s+data arrival time',t)[1],re.search(r'([-.0-9]+)\s+slack \(',t)[1]]
        table.append([label,*r.values(),*p,'+'.join(n+'x'+b for n,b in mul),'mapped'])
    else:
        table.append([label,k,*(['']*11),'interrupted' if (d/'map.log').exists() else 'not_run'])
    for op in range([4,5,6,8,8][k]):
        ii=2 if k==4 and op>=6 else 1
        pairs=[8,8,8,8,16,16,8,8][op]
        lanes=[1,2,1,2,2,1,1,1][op]
        perf.append([label,op,ii,1/ii,pairs/ii,lanes/ii,100/ii,round(100*pairs/ii/area,6) if area else '',round(100/ii/area,6) if area else ''])
for name,head,rows in [('ppa','design kind cells ff area_um2 arrival_ns setup_ns period_minus_slack_ns start end pair_data_ns pair_slack_ns mul_count_x_result_bits status',table),('rate','design mode II requests_per_cycle products_per_cycle outputs_per_cycle Mreq_s_at_100MHz Mproducts_s_um2 Mreq_s_um2',perf)]:
    with (out/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(head.split());writer.writerows(rows)
for a,b in [(1,2),(2,3),(2,4),(3,4)]:
    va,vb=table[a],table[b]
    if not va[4] or not vb[4]:continue
    print(va[0],'->',vb[0],*(f'{h}={100*(float(vb[i])/float(va[i])-1):+.2f}%' for i,h in [(4,'area'),(5,'arrival'),(10,'pair data')] if va[i] and vb[i]))
