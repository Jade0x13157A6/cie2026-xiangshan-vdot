"""One panel per measurement scope, using only the verified CSV windows."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import csv,statistics
root=Path(__file__).parent
logs=root/'logs'
def data(name):
    with (logs/(name+'.csv')).open() as f:return list(csv.DictReader(f))
plt.rcParams.update({'font.family':['DejaVu Sans','Noto Sans CJK JP'],'font.size':10,'axes.unicode_minus':False})
blue,green,dim,ink='#2e608d','#007a6d','#62798b','#183750'
fig=plt.figure(figsize=(12,7),facecolor='white')
fig.text(.045,.92,'山海核    /    完整前向与 Attention 快照',fontsize=18,weight='bold',color=ink)
fig.text(.045,.865,'Stories260K    ·    INT8 与 FP32    ·    昆明湖 V2 整核 Difftest    ·    同一公共代码与冷启动条件',fontsize=11,color=dim)
a=fig.add_axes([.16,.22,.355,.49]);b=fig.add_axes([.635,.22,.32,.49])
m={r['mode']:r for r in data('results')}
names=['rv2','old','swg','u16','zero']
labels=['强 RVV','历史 DenseACC','优化 DenseACC','原 u16 内核','常驻激活双八']
for i,k in enumerate(names):
    v=int(m[k]['cycles_med'])
    col=blue if i==0 else green if i==4 else '#8ca6b9'
    a.barh(i,v/1000,height=.52,color=col)
    a.text(v/1000+5,i,f'{v:,}',va='center',color=ink)
a.set_yticks(range(5),labels)
a.set_ylim(4.5,-.5)
a.set_xlim(0,464)
a.set_xlabel('两步累计周期（千）')
a.set_title('完整前向与 Argmax',color=ink,weight='bold',loc='left',pad=19)
a.grid(axis='x',color='#e5edf1')
lens=[2,8,16,32,64,128]
for k,col,t in [('base',blue,'分头计算'),('pair',green,'共享 KV')]:
    rows=data('heads')
    y=[statistics.median([int(r['cycles']) for r in rows if r['test']=='heads'+str(n) and r['mode']==k]) for n in lens]
    b.plot(range(len(lens)),y,marker='o',label=t,lw=2.4,color=col)
b.set_xticks(range(len(lens)),lens)
b.set_ylabel('两个查询头的周期')
b.set_xlabel('快照上下文长度')
b.set_title('独立 Attention 快照',color=ink,weight='bold',loc='left',pad=19)
b.legend(frameon=False,loc='upper left')
b.grid(axis='y',color='#e5edf1')
for ax in (a,b):
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=6)
    for s in ax.spines.values():s.set_visible(False)
fig.text(.045,.085,'左图为相同公共优化下的五档结果。强 RVV 和常驻激活双八各取交替三轮中位，三个对照各测一次。',color=dim)
fig.text(.045,.046,'右图只测第一层前两个头，采用 ABBA 中位。最终软件在长度 2–8 使用另一种八头并行方法，长度 9 起使用共享 KV。',color=dim)
output=root/'performance.png'
assert not output.exists()
fig.savefig(output,dpi=165)
