"""Regenerate the second round charts from archived raw logs."""
import re,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path(__file__).parent
logs=root/'logs'
def read(name):return (logs/name).read_text()
fig,axes=plt.subplots(2,2,figsize=(12,7.4),layout='constrained')
blue,teal,orange,slate='#234f79','#098278','#c06022','#536679'
a,b,c,d=axes.ravel()
for ax in axes.ravel():
    ax.spines[['top','right','left']].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#d9e2e8',lw=.7)
    ax.tick_params(length=0,pad=6)
def title(ax,t):ax.set_title(t,loc='left',size=12,pad=14,weight='bold',color='#183950')
title(a,'A   Two feedback steps  /  forward + argmax')
x=np.arange(3)
for mode,color,name in [(0,blue,'RVV'),(1,teal,'ACC')]:
    sums=[]
    for f in ('dense','mixed','epi'):
        z=read('feedback-'+f+'.raw')
        assert 'HIT GOOD TRAP' in z
        vals=list(map(int,re.findall(f'mode={mode} pos=\\d+ token=\\d+ cycles=(\\d+)',z)))
        assert len(vals)==2
        sums.append(sum(vals)/1000)
    a.bar_label(a.bar(x+(mode-.5)*.37,sums,.35,color=color,label=name),fmt='%.1f',padding=3,fontsize=9)
a.set(xticks=x,xticklabels=['Dense','Mixed head','Dense + RVV dequant'],ylabel='Thousand cycles',ylim=(0,730))
a.legend(loc='upper right',ncol=2,frameon=False)
title(b,'B   One real attention head  /  second pass')
vals=[]
for n in [8,128]:
    z=read(f'attn{n}.raw')
    assert 'HIT GOOD TRAP' in z
    vals.extend([list(map(int,t)) for t in re.findall(r'(?m)^1[01] (\d+) (\d+) (\d+)$',z)])
v=np.array(vals);assert v.shape==(4,3)
for i,(label,color) in enumerate(zip(['QK','Exp + sum','Value'],[blue,teal,orange])):
    b.bar(np.arange(4),v[:,i],.62,bottom=v[:,:i].sum(1),label=label,color=color)
for i,total in enumerate(v.sum(1)):b.text(i,total+180,str(total),ha='center',size=9)
b.set(xticks=range(4),xticklabels=['8 scalar','8 RVV','128 scalar','128 RVV'],ylabel='Cycles, prepacked K',ylim=(0,11300))
b.legend(loc='upper right',ncol=3,frameon=False)
title(c,'C   Classifier sparsity  /  screening only')
vs=[]
for l in read('screen.log').splitlines():
    if not l.startswith('screen '):continue
    val=json.loads(l[l.index('{'):])
    vs.append((int(l.split()[1]),int(l.split()[3]),val['cosine'],val['top1']))
vs=np.array(vs);ix=np.flatnonzero(vs[:,0]==8)[0]
c.plot(vs[0,1]-vs[:,1],vs[:,2],color=blue,marker='o',ms=4)
c.axhline(vs[0,2]-.001,ls='--',color=slate,lw=1)
c.scatter(1472,vs[ix,2],s=65,color=orange,zorder=5)
c.annotate('Frozen 64 rows',xy=(1472,vs[ix,2]),xytext=(24,4),textcoords='offset points',color=orange)
c.set(xlabel='Linear bytes saved including block index',ylabel='Logit cosine',ylim=(.9963,1.0002))
c.ticklabel_format(useOffset=False)
title(d,'D   Mapped arithmetic  /  no core or VRF')
for key,name,shape in [('csa_current','Current','o'),('pair4','2 × 4','o'),('pair8','2 × 8','s'),('single16','1 × 16','s')]:
    fields=next(l for l in read('wide.log').splitlines() if l.startswith(key+' ')).split()
    area,delay=map(float,fields[1:3])
    d.scatter(area,delay,color=teal if shape=='o' else blue,marker=shape,s=70)
    d.annotate(name,(area,delay),xytext=(9,1),textcoords='offset points',va='center',size=10)
d.set(xlim=(4500,12300),ylim=(1.95,3.65),xlabel='Nangate45 cell area (µm²)',ylabel='Max delay (ns)')
fig.savefig(root/'measurements.png',dpi=150)
