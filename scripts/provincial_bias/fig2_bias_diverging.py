import io
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

# ------------------------------------------------------------------
# 폰트: Arial (없으면 메트릭이 같은 Liberation Sans/Arimo로 자동 대체)
# Colab에서 진짜 Arial이 필요하면:
#   !sudo apt-get install -y ttf-mscorefonts-installer && rm -rf ~/.cache/matplotlib
#   (설치 후 런타임 재시작)
# ------------------------------------------------------------------
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'Liberation Sans', 'Arimo', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['pdf.fonttype'] = 42   # PDF에 텍스트를 편집 가능한 폰트로 삽입
plt.rcParams['ps.fonttype'] = 42

# ------------------------------------------------------------------
# 데이터
# ------------------------------------------------------------------
csv_data = """sido,ehe_sido_2030,ehe_sigungu_2030,ehe_1km_2030,ehe_sido_2060,ehe_sigungu_2060,ehe_1km_2060
Gangwon-do,5224924.27,7775072.07,11490481.58,9085694.46,12215485.77,16541027.92
Gyeonggi-do,148584507.43,167484786.97,184047431.32,199089420.67,214730660.20,229200732.47
Gyeongsangnam-do,30927747.54,30330558.18,29976773.85,54183941.20,58200546.38,55934828.88
Gyeongsangbuk-do,15537571.33,19023486.81,23902192.98,28656061.73,33529051.17,40885998.89
Jeollanam-do,14523657.23,15504831.68,16005799.28,34530321.34,36439217.19,34383126.18
Jeollabuk-do,14795925.54,23410307.25,24614977.69,27477762.36,38184414.22,39274491.10
Jeju-do,1067000.93,1094101.12,1378571.84,4384598.35,4408796.94,5348528.75
Chungcheongnam-do,19254638.11,21546073.32,23202543.53,34998271.47,36491716.47,38144533.25
Chungcheongbuk-do,10866145.20,13806802.80,16688618.69,19159139.92,23400685.30,27280777.10"""
df = pd.read_csv(io.StringIO(csv_data)).set_index('sido')

# ------------------------------------------------------------------
# 세 가지 편향 (분모는 모두 1km 격자 값 → ③ = ② - ① 항상 성립)
#   ① 시군 vs 격자  ② 시도 vs 격자  ③ 시도 vs 시군 (증분)
# ------------------------------------------------------------------
for yr in ['2030', '2060']:
    g = df[f'ehe_1km_{yr}']
    m = df[f'ehe_sigungu_{yr}']
    p = df[f'ehe_sido_{yr}']
    df[f'b1_{yr}'] = (m - g) / g * 100
    df[f'b2_{yr}'] = (p - g) / g * 100
    df[f'b3_{yr}'] = (p - m) / g * 100

# 시도 정렬: 2030년 ② 기준 (가장 과소평가된 시도가 위)
df = df.sort_values('b2_2030')

# 부록 표용 저장
df[[c for c in df.columns if c.startswith('b')]].round(2).to_csv('bias_table.csv')

# ------------------------------------------------------------------
# 그림
# ------------------------------------------------------------------
C1, C2, C3 = '#4682B4', '#A9A9A9', '#CD5C5C'
h = 0.25
y = np.arange(len(df))

fig, axes = plt.subplots(1, 2, figsize=(20, 11), sharey=True, sharex=True)

for ax, yr, title in zip(axes, ['2030', '2060'], ['(a) 2030', '(b) 2060']):
    ax.barh(y - h, df[f'b1_{yr}'], h, color=C1,
            label='Municipal vs. 1-km grid')
    ax.barh(y,     df[f'b2_{yr}'], h, color=C2,
            label='Provincial vs. 1-km grid')
    ax.barh(y + h, df[f'b3_{yr}'], h, color=C3, hatch='///',
            edgecolor='white', linewidth=0,
            label='Provincial vs. municipal')

    # 수치 라벨: 음수는 막대 왼쪽, 양수는 오른쪽
    for k, col in zip([-h, 0, h], ['b1', 'b2', 'b3']):
        for yi, v in zip(y, df[f'{col}_{yr}']):
            ax.annotate(f'{v:+.1f}', (v, yi + k),
                        xytext=(-5 if v < 0 else 5, 0), textcoords='offset points',
                        ha='right' if v < 0 else 'left', va='center',
                        fontsize=13, color='#333333')

    ax.axvline(0, color='black', linewidth=2.2, zorder=3)
    for pos in range(len(y) - 1):
        ax.axhline(pos + 0.5, color='black', linestyle='--',
                   dashes=(4, 12), linewidth=0.8, alpha=0.6)

    ax.set_title(title, fontsize=22, fontweight='bold', loc='left', pad=12)
    ax.set_xlim(-72, 18)
    ax.set_ylim(len(y) - 0.5, -0.5)          # 위에서 아래로
    ax.grid(axis='x', linestyle=':', alpha=0.5)
    ax.tick_params(axis='x', labelsize=16)
    ax.set_xlabel('Relative bias to 1-km grid (%)', fontsize=18, labelpad=12)

axes[0].set_yticks(y)
axes[0].set_yticklabels(df.index, fontsize=18)
axes[0].legend(loc='lower left', fontsize=14, frameon=True)

plt.tight_layout()
plt.savefig('fig2_bias_diverging.png', dpi=600, bbox_inches='tight')
plt.savefig('fig2_bias_diverging.pdf', bbox_inches='tight')
plt.show()
