"""Render context and activity-independent arithmetic screening from raw measurements."""
import csv,re,sys
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
rows=list(csv.DictReader(open('../../results/stage4/stories260k-context-512/positions.csv')))
x=np.arange(1,len(rows)+1)
fig,(a,b)=plt.subplots(1,2,figsize=(11,4.2),layout='constrained')
for k,label,color in [('cycles','Forward + argmax','#175879'),('gemv','GEMV loops','#be5813')]:
    a.plot(x,[int(r[k])/1000 for r in rows],label=label,color=color,lw=2)
a.set(xlabel='Context length',ylabel='Thousand cycles per position',title='Fixed-input RTL replay · no Difftest',xlim=(0,150),ylim=(0,670))
a.axvline(128,color='#8b9298',ls='--',lw=1)
a.legend(frameon=False,loc='upper left')
for line in Path('logs/dse.log').read_text().splitlines():
    if not re.match(r'^(csa_current|csa_hybrid_shared|isolate|merged)\s+\d',line):continue
    name,area,delay,*_=line.split()
    xy=float(area),float(delay)
    b.scatter(*xy,color='#be5813' if name=='isolate' else '#175879',s=55)
    b.annotate(name.replace('csa_','').replace('_',' ').title(),xy,xytext=(0,9),textcoords='offset points',ha='center')
b.set(xlabel='Mapped area (µm²)',ylabel='Worst delay (ns)',title='Arithmetic only · Nangate45 pre-layout',xlim=(5180,5400),ylim=(2.54,3.32))
for ax in [a,b]:
    ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',alpha=.18)
fig.savefig(sys.argv[1],dpi=150)
