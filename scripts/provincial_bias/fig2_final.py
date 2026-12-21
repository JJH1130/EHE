import csv
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Liberation Sans', 'Arimo', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['ps.fonttype'] = 42

with open('fig2_9do_final.csv', encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))

name_map_en = {
 '강원도':'Gangwon-do','제주도':'Jeju-do','경기도':'Gyeonggi-do','경상남도':'Gyeongsangnam-do',
 '경상북도':'Gyeongsangbuk-do','전라남도':'Jeollanam-do','전라북도':'Jeollabuk-do',
 '충청남도':'Chungcheongnam-do','충청북도':'Chungcheongbuk-do',
}
for r in rows:
    r['name_en'] = name_map_en[r['sido']]
    for k in ['b1_30','b2_30','b3_30','b1_60','b2_60','b3_60']:
        r[k] = float(r[k])

rows.sort(key=lambda r: r['b2_30'])  # 2030 ②(시도 vs 격자) 기준 정렬

C1, C2, C3 = '#4682B4', '#A9A9A9', '#CD5C5C'
h = 0.25
y = np.arange(len(rows))

fig, axes = plt.subplots(1, 2, figsize=(20, 10), sharey=True, sharex=True)

for ax, prefix, title in zip(axes, ['30','60'], ['(a) 2030', '(b) 2060']):
    b1 = [r[f'b1_{prefix}'] for r in rows]
    b2 = [r[f'b2_{prefix}'] for r in rows]
    b3 = [r[f'b3_{prefix}'] for r in rows]

    ax.barh(y - h, b1, h, color=C1, label='Municipal vs. 1km grid')
    ax.barh(y,     b2, h, color=C2, label='Provincial vs. 1km grid')
    ax.barh(y + h, b3, h, color=C3, hatch='///', edgecolor='white', linewidth=0,
            label='Provincial vs. municipal')

    for k, vals in zip([-h, 0, h], [b1, b2, b3]):
        for yi, v in zip(y, vals):
            ax.annotate(f'{v:+.1f}', (v, yi + k),
                        xytext=(-5 if v < 0 else 5, 0), textcoords='offset points',
                        ha='right' if v < 0 else 'left', va='center',
                        fontsize=13, color='#333333')

    ax.axvline(0, color='black', linewidth=2.2, zorder=3)
    for pos in range(len(y) - 1):
        ax.axhline(pos + 0.5, color='black', linestyle='--', dashes=(4, 12), linewidth=0.8, alpha=0.6)

    ax.set_title(title, fontsize=22, loc='left', pad=12)
    ax.set_xlim(-70, 15)
    ax.set_ylim(len(y) - 0.5, -0.5)
    ax.grid(axis='x', linestyle=':', alpha=0.5)
    ax.tick_params(axis='x', labelsize=16)
    ax.set_xlabel('Relative bias to 1km grid (%)', fontsize=18, labelpad=12)

axes[0].set_yticks(y)
axes[0].set_yticklabels([r['name_en'] for r in rows], fontsize=18)
axes[0].legend(loc='lower left', fontsize=14, frameon=True)

plt.tight_layout()
plt.savefig('fig2_final.png', dpi=600, bbox_inches='tight')
plt.savefig('fig2_final.pdf', bbox_inches='tight')
plt.show()
