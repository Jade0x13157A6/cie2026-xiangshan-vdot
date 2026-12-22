"""Generate one auditable performance figure from archived full windows and probes."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import csv,re,statistics
root=Path(__file__).parent
logs=root/'logs'
raw=logs/'raw'
plt.rcParams.update({'font.family':['DejaVu Sans','Noto Sans CJK JP'],'font.size':10,'axes.unicode_minus':False})
blue,teal,steel,ink,muted='#31577c','#067a72','#829bb1','#172f47','#51667c'
rows={(r['core'],r['kernel']):r for r in csv.DictReader((logs/'full.csv').open())}
fig=plt.figure(figsize=(12,6.6),facecolor='white')
fig.text(.04,.93,'山海核    /    Stories260K 端到端与算子实测',fontsize=18,weight='bold',color=ink)
fig.text(.04,.868,'昆明湖 V2  ·  INT8  ·  每个镜像冷启动，连续两步自主反馈  ·  包含 Argmax，逐步核对 512 项 logits',color=muted)
def axis(pos,title):
    ax=fig.add_axes(pos)
    ax.set_title(title,loc='left',pad=14,color=ink,weight='bold',fontsize=12)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.tick_params(length=0,pad=7,colors=muted)
    return ax
a=axis([.165,.20,.447,.55],'完整模型两步合计周期')
keys=[('pair','rv16'),('fixed','old'),('fixed','sw'),('fixed','swg'),('pair','pipe16'),('pair','u16')]
v=[int(rows[k]['cycles']) for k in keys]
a.barh(range(6),v,color=[blue,steel,steel,steel,teal,teal],height=.62)
a.set_yticks(range(6),['RVV 16 行','修复版历史内核','八乘滑移拆对','八乘分组加载','双八双缓冲','双八直接展开'])
a.set_xlim(0,680000);a.set_xticks([0,200000,400000,600000],['0','20 万','40 万','60 万'])
a.grid(axis='x',color='#dce4ec')
a.invert_yaxis()
for j,z in enumerate(v):a.text(z+8000,j,f'{z:,}',va='center',color=ink)
b=axis([.72,.20,.246,.55],'128 位置单头 Softmax 周期')
data=[[] for _ in range(3)]
for j,t in re.findall(r'^soft \d+ (\d+) (\d+) \d+$',next(raw.glob('screen.*-soft128.log')).read_text(),re.M):data[int(j)].append(int(t))
assert all(len(z)==3 for z in data)
med=list(map(statistics.median,data))
b.bar(range(3),med,width=.58,color=[blue,steel,teal])
b.set_xticks(range(3),['m2','m4','m2 × 2'])
b.set_ylim(0,2650);b.grid(axis='y',color='#dce4ec')
for j,z in enumerate(med):b.text(j,z+65,str(z),ha='center',color=ink)
fig.text(.04,.075,'左图为统一调用约定下的整核 Difftest。右图为独立快照三次轮换的中位数，未计入左图。',color=muted)
fig.savefig(root/'performance.png',dpi=150)
