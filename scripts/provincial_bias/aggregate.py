import openpyxl
import re

wb = openpyxl.load_workbook('총인구_2022-2060_to정재헌_re.xlsx', data_only=True)
ws = wb['Sheet1']
n = ws.max_row

rows = []
for r in range(2, n+1):
    code = ws.cell(row=r, column=1).value
    b2030 = ws.cell(row=r, column=5).value   # E = B2030
    b2060 = ws.cell(row=r, column=10).value  # J = B2060
    name = ws.cell(row=r, column=12).value   # L
    rows.append({'code': code, 'name': name, 'b2030': b2030, 'b2060': b2060})

print(f"총 {len(rows)}개 원자료 행")
total_check_2030 = sum(r['b2030'] for r in rows)
total_check_2060 = sum(r['b2060'] for r in rows)
print(f"전국 합계 2030: {total_check_2030:,.0f} / 2060: {total_check_2060:,.0f}")

# ---------------------------------------------------------------
# 162개 시군 목록 (사용자 제공)
# ---------------------------------------------------------------
list_162_raw = """서울특별시 종로구
부산광역시 중구
대구광역시 군위군
인천광역시 중구
광주광역시 광산구
대전광역시 동구
울산광역시 중구
세종특별시 세종시
경기도 수원시 장안구
경기도 성남시 수정구
경기도 의정부시
경기도 안양시 만안구
경기도 부천시
경기도 광명시
경기도 평택시
경기도 동두천시
경기도 안산시 상록구
경기도 고양시 덕양구
경기도 과천시
경기도 구리시
경기도 남양주시
경기도 오산시
경기도 시흥시
경기도 군포시
경기도 의왕시
경기도 하남시
경기도 용인시 처인구
경기도 파주시
경기도 이천시
경기도 안성시
경기도 김포시
경기도 화성시
경기도 광주시
경기도 양주시
경기도 포천시
경기도 여주시
경기도 연천군
경기도 가평군
경기도 양평군
강원도 춘천시
강원도 원주시
강원도 강릉시
강원도 동해시
강원도 태백시
강원도 속초시
강원도 삼척시
강원도 홍천군
강원도 횡성군
강원도 영월군
강원도 평창군
강원도 정선군
강원도 철원군
강원도 화천군
강원도 양구군
강원도 인제군
강원도 고성군
강원도 양양군
충청북도 충주시
충청북도 제천시
충청북도 청주시 상당구
충청북도 보은군
충청북도 옥천군
충청북도 영동군
충청북도 진천군
충청북도 괴산군
충청북도 음성군
충청북도 단양군
충청북도 증평군
충청남도 천안시 동남구
충청남도 공주시
충청남도 보령시
충청남도 아산시
충청남도 서산시
충청남도 논산시
충청남도 계룡시
충청남도 당진시
충청남도 금산군
충청남도 부여군
충청남도 서천군
충청남도 청양군
충청남도 홍성군
충청남도 예산군
충청남도 태안군
전라북도 전주시 덕진구
전라북도 군산시
전라북도 익산시
전라북도 정읍시
전라북도 남원시
전라북도 김제시
전라북도 완주군
전라북도 진안군
전라북도 무주군
전라북도 장수군
전라북도 임실군
전라북도 순창군
전라북도 고창군
전라북도 부안군
전라남도 목포시
전라남도 여수시
전라남도 순천시
전라남도 나주시
전라남도 광양시
전라남도 담양군
전라남도 곡성군
전라남도 구례군
전라남도 고흥군
전라남도 보성군
전라남도 화순군
전라남도 장흥군
전라남도 강진군
전라남도 해남군
전라남도 영암군
전라남도 무안군
전라남도 함평군
전라남도 영광군
전라남도 장성군
전라남도 완도군
전라남도 진도군
전라남도 신안군
경상북도 포항시 남구
경상북도 경주시
경상북도 김천시
경상북도 안동시
경상북도 구미시
경상북도 영주시
경상북도 영천시
경상북도 상주시
경상북도 문경시
경상북도 경산시
경상북도 의성군
경상북도 청송군
경상북도 영양군
경상북도 영덕군
경상북도 청도군
경상북도 고령군
경상북도 성주군
경상북도 칠곡군
경상북도 예천군
경상북도 봉화군
경상북도 울진군
경상북도 울릉군
경상남도 진주시
경상남도 통영시
경상남도 사천시
경상남도 김해시
경상남도 밀양시
경상남도 거제시
경상남도 양산시
경상남도 창원시 마산합포구
경상남도 의령군
경상남도 함안군
경상남도 창녕군
경상남도 고성군
경상남도 남해군
경상남도 하동군
경상남도 산청군
경상남도 함양군
경상남도 거창군
경상남도 합천군
제주도 제주시
제주도 서귀포시"""

list_162 = [l.strip() for l in list_162_raw.strip().split('\n')]
print(f"\n제공된 목록 개수: {len(list_162)}")

metro_set = {'서울특별시','부산광역시','대구광역시','인천광역시','광주광역시','대전광역시','울산광역시','세종특별시'}
multi_gu_cities = {
    ('경기도','수원시'), ('경기도','성남시'), ('경기도','안양시'), ('경기도','안산시'),
    ('경기도','고양시'), ('경기도','용인시'),
    ('충청북도','청주시'), ('충청남도','천안시'), ('전라북도','전주시'),
    ('경상북도','포항시'), ('경상남도','창원시'),
}

def match_rows(label):
    tokens = label.split()
    t0 = tokens[0]
    if t0 == '제주도':
        # 데이터에는 '제주특별자치도'로 표기됨 -> 2번째 토큰(시명)으로 매칭
        target = tokens[1]
        return [r for r in rows if r['name'].split()[0] == '제주특별자치도' and r['name'].split()[1] == target]
    if t0 in metro_set:
        return [r for r in rows if r['name'].split()[0] == t0]
    if len(tokens) >= 2 and (t0, tokens[1]) in multi_gu_cities:
        return [r for r in rows if r['name'].startswith(f"{t0} {tokens[1]}")]
    # 그 외: 정확히 일치하는 단일 행
    return [r for r in rows if r['name'] == label]

results = []
used_row_ids = set()
for label in list_162:
    matched = match_rows(label)
    if len(matched) == 0:
        print(f"[경고] 매칭 실패: {label}")
        continue
    for m in matched:
        used_row_ids.add(id(m))
    pop2030 = sum(m['b2030'] for m in matched)
    pop2060 = sum(m['b2060'] for m in matched)
    results.append({'sigungu': label, 'n_subunits': len(matched), 'pop2030': pop2030, 'pop2060': pop2060})

print(f"\n162개 목록 중 매칭 성공: {len(results)}개")
print(f"원자료 250개 행 중 사용된 행 수: {len(used_row_ids)} (전체 {len(rows)})")

unused = [r for r in rows if id(r) not in used_row_ids]
if unused:
    print(f"\n[경고] 매칭 안 된 원자료 행 {len(unused)}개:")
    for u in unused:
        print("  ", u['name'])

# 검산: 162개 합이 전체 합과 같은가
sum162_2030 = sum(x['pop2030'] for x in results)
sum162_2060 = sum(x['pop2060'] for x in results)
print(f"\n[검산] 162개 합 2030: {sum162_2030:,.0f}  (전체 {total_check_2030:,.0f}, 차이 {sum162_2030-total_check_2030:,.0f})")
print(f"[검산] 162개 합 2060: {sum162_2060:,.0f}  (전체 {total_check_2060:,.0f}, 차이 {sum162_2060-total_check_2060:,.0f})")

import csv
with open('/mnt/user-data/outputs/population_162_sigungu_2030_2060.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['sigungu_162', 'n_subunits', 'pop2030', 'pop2060'])
    for x in results:
        w.writerow([x['sigungu'], x['n_subunits'], round(x['pop2030']), round(x['pop2060'])])

# ---------------------------------------------------------------
# 시도(17개) 단위 집계
# ---------------------------------------------------------------
from collections import defaultdict
prov = defaultdict(lambda: [0,0])
for r in rows:
    p = r['name'].split()[0]
    prov[p][0] += r['b2030']
    prov[p][1] += r['b2060']

print(f"\n시도 개수: {len(prov)}")
with open('/mnt/user-data/outputs/population_sido_2030_2060.csv', 'w', newline='', encoding='utf-8-sig') as f:
    w = csv.writer(f)
    w.writerow(['sido', 'pop2030', 'pop2060'])
    for p, (v30, v60) in sorted(prov.items()):
        w.writerow([p, round(v30), round(v60)])
        print(f"  {p:10} 2030: {v30:>12,.0f}   2060: {v60:>12,.0f}")
