"""Provincial bias, overlap ratio and Table S1 inputs from ArcGIS zonal statistics.

Inputs (all in data/):
  arcgis_zonal/zonal_pop_heatdays_exposure_to_sido.xls
      Zonal Statistics as Table on the 17 SIDO polygons for the 1km grid exposure
      (2030EHE_v2, 2060EHE_v2: SUM), population (2030/2060_pop_1km: SUM) and EHE
      frequency (heatdays_2030/2060_v2: MEAN, SUM, AREA).
  arcgis_zonal/Method_a_zonal_provincial.xlsx
      Provincial-level exposure (population x representative EHE frequency).
  161_municipals_EHE/161개 시군 2030,2060 EHE.dbf
      Municipal-level exposure (EHE30, EHE60); summed within each province here.

Definitions (per province, per year):
  grid exposure          = SUM of the 1km exposure raster over the province polygon
  H_popweighted          = grid exposure / population SUM    (EHE frequency of the average resident)
  H_area_mean_cells      = MEAN of the heat-day raster       (unweighted area average)
  H_representative       = heat-day SUM / polygon area (km2) (value used for provincial/municipal exposure)
  provincial_bias_pct    = (provincial exposure / grid exposure - 1) * 100
  municipal bias         = (sum of municipal exposures / grid exposure - 1) * 100

Writes data/results/ratio_pw.csv (input of build_table_s1.py) and
data/results/fig2_9do_final.csv (input of fig2_v2.py).
Requires xlrd (for .xls) and openpyxl.
"""
import csv
import sys
from pathlib import Path

import openpyxl
import xlrd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts' / 'covariance_point_analysis'))
from read_points import read_dbf  # noqa: E402

D = ROOT / 'data'
PROV_ORDER = ['경기도', '강원도', '충청북도', '충청남도', '전라북도', '전라남도', '경상북도', '경상남도', '제주도']


def key(name):
    """Short province key that works for both '강원특별자치도' and '강원도'."""
    return name[:2] + (name[2] if len(name) > 2 and name[2] in '북남' else '')


def read_zonal():
    book = xlrd.open_workbook(D / 'arcgis_zonal' / 'zonal_pop_heatdays_exposure_to_sido.xls')
    out = {}
    for sh in book.sheets():
        head = sh.row_values(0)
        for r in range(1, sh.nrows):
            v = dict(zip(head, sh.row_values(r)))
            out.setdefault(sh.name.replace('zn_', ''), {})[key(v['SIDO_NM'])] = v
            out.setdefault('names', {})[key(v['SIDO_NM'])] = v['SIDO_NM']
    return out


def main():
    z = read_zonal()
    ws = openpyxl.load_workbook(D / 'arcgis_zonal' / 'Method_a_zonal_provincial.xlsx', data_only=True).active
    prov = {key(r[3]): {'30': r[9], '60': r[10]} for r in ws.iter_rows(min_row=2, values_only=True) if r[3]}
    fields, recs = read_dbf(str(D / '161_municipals_EHE' / '161개 시군 2030,2060 EHE.dbf'))
    sido_field = [f[0] for f in fields][3]
    muni = {}
    for x in recs:
        m = muni.setdefault(key(x[sido_field]), {'30': 0.0, '60': 0.0})
        m['30'] += x['EHE30']
        m['60'] += x['EHE60']

    ratio_rows, fig_rows = [], {k: {} for k in map(key, PROV_ORDER)}
    for y in ('30', '60'):
        for name in PROV_ORDER:
            k = key(name)
            e = z['ehe20' + y][k]['SUM']
            p = z['pop20' + y][k]['SUM']
            h = z['heat20' + y][k]
            pw, mean, rep = e / p, h['MEAN'], h['SUM'] / (h['AREA'] / 1e6)
            bm, bp = (muni[k][y] / e - 1) * 100, (prov[k][y] / e - 1) * 100
            ratio_rows.append([f'20{y}', z['names'][k], round(pw, 4), round(mean, 4), round(rep, 4),
                               round(pw / mean, 4), round(mean / rep, 4), round(pw / rep, 4), round(bp, 3)])
            fig_rows[k].update({f'b1_{y}': bm, f'b2_{y}': bp, f'b3_{y}': bp - bm})

    with open(D / 'results' / 'ratio_pw.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['year', 'sido', 'H_popweighted', 'H_area_mean_cells', 'H_representative',
                    'ratio_pw_over_area (overlap)', 'ratio_area_over_rep (definition)',
                    'ratio_pw_over_rep', 'provincial_bias_pct'])
        w.writerows(ratio_rows)
    with open(D / 'results' / 'fig2_9do_final.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        cols = ['b1_30', 'b2_30', 'b3_30', 'b1_60', 'b2_60', 'b3_60']
        w.writerow(['sido'] + cols)
        for name in PROV_ORDER:
            w.writerow([name] + [round(fig_rows[key(name)][c], 3) for c in cols])


if __name__ == '__main__':
    main()
