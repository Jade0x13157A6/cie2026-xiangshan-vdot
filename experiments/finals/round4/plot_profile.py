"""Show per-operator attribution with absolute scale independent of bar width."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import csv,sys
root=Path(sys.argv[1])
rows=list(csv.DictReader((root/'profile.csv').open()))
names=list(dict.fromkeys(r['part'] for r in rows))
display=['Q 投影','K 投影','V 投影','输出投影','FFN W1','FFN W3','FFN W2','分类投影','QK','Softmax','Value','KV 读取','KV 追加','量化','反量化','RMSNorm','RoPE','SwiGLU','残差','Argmax','矩阵调度','其余']
assert len(names)==len(display)
plt.rcParams.update({'font.family':['DejaVu Sans','Noto Sans CJK JP'],'font.size':10,'axes.unicode_minus':False})
fig,axs=plt.subplots(1,2,figsize=(12,8),sharey=True)
fig.subplots_adjust(left=.126,right=.965,bottom=.132,top=.81,wspace=.10)
fig.text(.04,.93,'山海核    /    双八与标准 RVV 的短上下文瓶颈',fontsize=18,weight='bold',color='#17354c')
fig.text(.04,.878,'Stories260K    ·    两步自回归    ·    第三轮原始镜像    ·    行内标注为分摊周期和提交跨度占比',color='#526778',fontsize=12)
for ax,k,c,title in zip(axs,('rv16','u16'),('#366490','#00756a'),('标准 RVV','双八 u16')):
    items=[r for r in rows if r['kernel']==k and r['position']=='sum']
    assert [r['part'] for r in items]==names
    span=int(items[0]['retirement_span'])
    ax.set_title(f'{title}    /    {span:,} 周期提交跨度',color=c,weight='bold',loc='left')
    for i,r in enumerate(items):
        v=float(r['percent'])
        ax.barh(i,v,color=c,height=.68,alpha=.94 if i<8 else .74)
        ax.text(v+.32,i,f"{float(r['allocated_cycles']):,.0f}   {v:.2f}%",va='center',color='#1c344b',fontsize=9)
    ax.set_yticks(range(len(names)),display)
    ax.set_xlim(0,27)
    ax.set_ylim(len(names)-.45,-.65)
    ax.set_xticks(range(0,26,5),[f'{i}%' for i in range(0,26,5)])
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#deeaee')
    ax.tick_params(length=0,pad=6)
    for s in ax.spines.values():s.set_visible(False)
fig.text(.04,.04,'每个提交组按动态指令均分前一组至本组的间隔。该归因受乱序重叠影响，不能解释为算子独占时延或内存停顿。',color='#526778')
out=root/'profile.png'
assert not out.exists()
fig.savefig(out,dpi=160)
