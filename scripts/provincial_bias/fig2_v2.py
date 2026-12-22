# Figure 3 (relative bias of municipal and provincial exposure vs. the 1km grid, nine provinces, 2030 and 2060).
# Input: data/results/fig2_9do_final.csv  Output: figures/fig2v2_<variant>.png (600 dpi) and .pdf
# Usage: python scripts/provincial_bias/fig2_v2.py gray   (or 'orig' for the colour variant)
import csv, sys, numpy as np, matplotlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]  # repository root
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams['font.family']='sans-serif'
plt.rcParams['font.sans-serif']=['Arial','Liberation Sans','Arimo','DejaVu Sans']
plt.rcParams['axes.unicode_minus']=True
plt.rcParams['pdf.fonttype']=42
variant=sys.argv[1]
rows=list(csv.DictReader(open(ROOT/'data'/'results'/'fig2_9do_final.csv',encoding='utf-8-sig')))
nm={'강원도':'Gangwon-do','제주도':'Jeju-do','경기도':'Gyeonggi-do','경상남도':'Gyeongsangnam-do','경상북도':'Gyeongsangbuk-do','전라남도':'Jeollanam-do','전라북도':'Jeollabuk-do','충청남도':'Chungcheongnam-do','충청북도':'Chungcheongbuk-do'}
for r in rows:
    r['name_en']=nm[r['sido']]
    for k in ['b1_30','b2_30','b3_30','b1_60','b2_60','b3_60']: r[k]=float(r[k])
rows.sort(key=lambda r:r['b2_30'])
C1,C2,C3=('#4682B4','#A9A9A9','#CD5C5C') if variant=='orig' else ('#4D4D4D','#9A9A9A','#D0D0D0')
h=.25; y=np.arange(len(rows))
fig,axes=plt.subplots(1,2,figsize=(20,10),sharey=True,sharex=True)
for ax,p,t in zip(axes,['30','60'],['(a) 2030','(b) 2060']):
    b=[[r[f'b{i}_{p}'] for r in rows] for i in (1,2,3)]
    ax.barh(y-h,b[0],h,color=C1,label='Municipal vs. 1km grid')
    ax.barh(y,b[1],h,color=C2,label='Provincial vs. 1km grid')
    ax.barh(y+h,b[2],h,color=C3,hatch='///',edgecolor='white',linewidth=0,label='Provincial vs. municipal (pp difference)')
    for k,vals in zip([-h,0,h],b):
        for yi,v in zip(y,vals):
            ax.annotate(f'{v:+.1f}'.replace('-','\u2212'),(v,yi+k),xytext=(-5 if v<0 else 5,0),textcoords='offset points',ha='right' if v<0 else 'left',va='center',fontsize=13,color='#333333')
    ax.axvline(0,color='black',linewidth=2.2,zorder=3)
    for pos in range(len(y)-1): ax.axhline(pos+.5,color='black',linestyle='--',dashes=(4,12),linewidth=.8,alpha=.6)
    ax.set_title(t,fontsize=22,loc='left',pad=12); ax.set_xlim(-70,15); ax.set_ylim(len(y)-.5,-.5)
    ax.grid(axis='x',linestyle=':',alpha=.5); ax.tick_params(axis='x',labelsize=16)
    ax.set_xlabel('Relative bias (%)',fontsize=18,labelpad=12)
axes[0].set_yticks(y); axes[0].set_yticklabels([r['name_en'] for r in rows],fontsize=18)
axes[0].legend(loc='lower left',fontsize=14,frameon=True)
plt.tight_layout()
out=ROOT/'figures'; out.mkdir(exist_ok=True)
plt.savefig(out/f'fig2v2_{variant}.png',dpi=600,bbox_inches='tight'); plt.savefig(out/f'fig2v2_{variant}.pdf',bbox_inches='tight')
