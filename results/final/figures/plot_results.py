"""Recreate monochrome figures from the supplied archived results; no new measurements."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path(__file__).parent
plt.rcParams.update({'font.family':'serif','font.serif':['DejaVu Serif'],'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,'hatch.linewidth':.65,'pdf.fonttype':42})
def save(fig,name):
 fig.tight_layout(pad=.5)
 for fmt in ['pdf','png']: fig.savefig(root/f'{name}.{fmt}',dpi=300,bbox_inches='tight',pad_inches=.12)
 plt.close(fig)
# Round 4, final five-way same-condition two-step forward+Argmax.
labels=['Strong RVV','Historical DenseACC','Optimized DenseACC','Dual-eight u16','Dual-eight zero']; vals=[375182,269957,249221,169295,166330]
fig,ax=plt.subplots(figsize=(6.3,2.85)); y=np.arange(5); bars=ax.barh(y,np.array(vals)/1000,height=.52,edgecolor='black',color=['white','white','white','white','0.25'],linewidth=.8)
for i,(v,b) in enumerate(zip(vals,bars)):
 if i<4:b.set_hatch(['///','','..','xx'][i])
 ax.text(v/1000+5,i,f'{v:,}',va='center',fontsize=9)
ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlabel('Cycles (thousands)');ax.set_xlim(0,440);ax.grid(axis='x',color='.87',linewidth=.6);ax.set_axisbelow(True);save(fig,'final_performance')
# Round 5 archived metric 2-step ratio, includes software changes, not whole-core area.
fig,ax=plt.subplots(figsize=(6.25,2.7)); names=['VIAluFix area','Forward throughput','Throughput / module area']; z=np.arange(3); a=np.ones(3); b=[1.087,1.498,1.379]
ax.barh(z-.16,a,.27,label='Eight + swg',color='white',edgecolor='black',hatch='///',linewidth=.8); ax.barh(z+.16,b,.27,label='Dual-eight + zero',color='.3',edgecolor='black',linewidth=.8)
for i in range(3):
 ax.text(a[i]+.025,i-.16,'1.000',va='center',fontsize=9);ax.text(b[i]+.025,i+.16,f'{b[i]:.3f}',va='center',fontsize=9)
ax.set_yticks(z,names);ax.invert_yaxis();ax.set_xlim(0,1.75);ax.set_xlabel('Normalized metric');ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,1.01),fontsize=8,ncol=2);ax.grid(axis='x',color='.87',linewidth=.6);ax.set_axisbelow(True);save(fig,'area_throughput')
# Round 5 archived VIAluFix activity-driven equal-work energy.
fig,ax=plt.subplots(figsize=(6.0,2.9)); labels=['Dense / eight','Dense / legacy on dual','Dense / dual','Sparse / eight','Sparse / legacy on dual','Sparse / dual']; vals=[100.98,104.05,79.05,57.62,59.38,59.38]; y=np.arange(6)
for i,v in enumerate(vals):
 ax.barh(i,v,.52,edgecolor='black',color='.3' if i in (2,5) else 'white',hatch='///' if i in (0,3) else '',linewidth=.8);ax.text(v+2,i,f'{v:.2f}',va='center',fontsize=9)
ax.set_yticks(y,labels);ax.invert_yaxis();ax.set_xlim(0,125);ax.set_xlabel('Estimated energy (pJ/task)');ax.grid(axis='x',color='.87',linewidth=.6);ax.set_axisbelow(True);save(fig,'gate_energy')
# Independent arithmetic DSE, earlier round 2 reported area/delay/beat pairs.
fig,ax=plt.subplots(figsize=(6,3)); points=[('Eight / 512',5347,3.193,'o'),('Dual-four / 512',5169,2.133,'s'),('Dual-eight / 256',10699,2.776,'^'),('Single-16 / 256',10567,3.405,'D')]
for label,x,y,m in points:
 ax.scatter(x,y,marker=m,s=42,facecolor='white',edgecolor='black',zorder=3)
 ax.annotate(label,(x,y),xytext=(7,-2),textcoords='offset points',fontsize=9,va='center')
ax.set_xlabel(r'Cell area ($\mu$m$^2$)');ax.set_ylabel('Maximum delay (ns)');ax.set_xlim(4700,12800);ax.set_ylim(1.95,3.65);ax.grid(color='.88',linewidth=.6);save(fig,'arithmetic_dse')
