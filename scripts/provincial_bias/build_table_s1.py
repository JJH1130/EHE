# Builds Table S1 (docx) from data/results/ratio_pw.csv, reusing the Table 1 formatting
# of Tables_EHE.docx. Expects an unzipped copy of that reference docx in ./x/ and
# writes the result into ./build/ (zip it to get the .docx). Adjust the paths below.
import csv,re,shutil,os
rows=list(csv.DictReader(open('/mnt/user-data/uploads/e6f33756-ratio_pw.csv',encoding='utf-8-sig')))
en={'강':'Gangwon-do','전북':'Jeollabuk-do'}
def name(k):
    for pre,n in [('강원','Gangwon-do'),('전라북','Jeollabuk-do'),('전북','Jeollabuk-do'),('경상북','Gyeongsangbuk-do'),('경북','Gyeongsangbuk-do'),('충청북','Chungcheongbuk-do'),('충북','Chungcheongbuk-do'),('제주','Jeju-do'),('경기','Gyeonggi-do'),('전라남','Jeollanam-do'),('전남','Jeollanam-do'),('충청남','Chungcheongnam-do'),('충남','Chungcheongnam-do'),('경상남','Gyeongsangnam-do'),('경남','Gyeongsangnam-do')]:
        if k.startswith(pre): return n
    raise KeyError(k)
D={}
for r in rows:
    D.setdefault(name(r['sido']),{})[r['year']]=r
assert len(D)==9
order=sorted(D,key=lambda p:float(D[p]['2030']['provincial_bias_pct']))
def m(x,dec):
    s=f"{abs(x):.{dec}f}"
    return ('\u2212'+s) if x<0 and float(s)!=0 else s
def vals(p,y):
    r=D[p][y]
    return [f"{float(r['H_popweighted']):.2f}",f"{float(r['H_area_mean_cells']):.2f}",f"{float(r['ratio_pw_over_area (overlap)']):.2f}",m(float(r['provincial_bias_pct']),1)]
table=[(p,vals(p,'2030')+vals(p,'2060')) for p in order]
for t in table: print(t)
# ties check
for y in ('2030','2060'):
    rs=[round(float(D[p][y]['ratio_pw_over_area (overlap)']),2) for p in order]; print(y,rs)

W=[1960]+[925]*8
SZ=20
def tcpr(w,span=1,vm=None,top=None,bottom=None,valign=True):
    b=lambda n,v: f'<w:{n} w:color="000000" w:space="0" w:sz="{v}" w:val="single"/>' if v else f'<w:{n} w:color="000000" w:space="0" w:sz="0" w:val="nil"/>'
    s=f'<w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>'
    if span>1: s+=f'<w:gridSpan w:val="{span}"/>'
    if vm: s+=f'<w:vMerge w:val="{vm}"/>' if vm!='restart' else '<w:vMerge w:val="restart"/>'
    s+='<w:tcBorders>'+b('top',top)+b('left',0)+b('bottom',bottom)+b('right',0)+'</w:tcBorders>'
    s+='<w:tcMar><w:top w:w="60" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:bottom w:w="60" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tcMar>'
    if valign: s+='<w:vAlign w:val="center"/>'
    return s+'</w:tcPr>'
def para(text,jc,ital=False):
    rpr=f'<w:rPr><w:sz w:val="{SZ}"/><w:szCs w:val="{SZ}"/></w:rPr>'
    run=f'<w:r>{rpr}<w:t xml:space="preserve">{text}</w:t></w:r>' if text else ''
    return f'<w:p><w:pPr><w:spacing w:line="240" w:lineRule="auto"/><w:jc w:val="{jc}"/>{rpr}</w:pPr>{run}</w:p>'
def tc(w,text,jc,**k): return f'<w:tc>{tcpr(w,**k)}{para(text,jc)}</w:tc>'
trpr='<w:trPr><w:cantSplit w:val="1"/></w:trPr>'
rows_xml=''
# header 1
rows_xml+='<w:tr>'+trpr+tc(W[0],'','center',vm='restart',top=8)+tc(sum(W[1:5]),'2030','center',span=4,top=8,bottom=4)+tc(sum(W[5:9]),'2060','center',span=4,top=8,bottom=4)+'</w:tr>'
heads=['Average resident','Area average','Ratio','Relative bias (%)']*2
rows_xml+='<w:tr>'+trpr+tc(W[0],'Province','left',vm='continue',bottom=4)+''.join(tc(W[i+1],h,'center',bottom=4) for i,h in enumerate(heads))+'</w:tr>'
for n,(p,v) in enumerate(table):
    last=n==len(table)-1
    bt=8 if last else 0
    rows_xml+='<w:tr>'+trpr+tc(W[0],p,'left',bottom=bt)+''.join(tc(W[i+1],x,'right',bottom=bt) for i,x in enumerate(v))+'</w:tr>'
grid=''.join(f'<w:gridCol w:w="{w}"/>' for w in W)
tbl=f'<w:tbl><w:tblPr><w:tblStyle w:val="Table1"/><w:tblW w:w="{sum(W)}" w:type="dxa"/><w:jc w:val="left"/><w:tblLayout w:type="fixed"/><w:tblLook w:val="0000"/></w:tblPr><w:tblGrid>{grid}</w:tblGrid>{rows_xml}</w:tbl>'
cap='Table S1. Mean annual EHE frequency (days per year) experienced by the average resident and the provincial area average, their ratio, and relative bias of provincial exposure, for the nine provinces in 2030 and 2060.'
note=('Note: The average resident’s EHE frequency is the population-weighted mean of EHE frequency across the 1km grid cells within each province (ΣP\u1d62H\u1d62/ΣP\u1d62, where P\u1d62 and H\u1d62 are the population and EHE frequency of cell i); the area average is the unweighted mean across all 1km cells with EHE data in the province. '
 'Ratio = average resident ÷ area average. Relative bias is that of provincial exposure relative to the summed 1km grid exposure within each province. '
 'Provinces are sorted by relative bias in 2030. Spearman’s ρ between the ratio and the magnitude of relative bias is 1.00 in 2030 and 0.98 in 2060.')
d=open('x/word/document.xml',encoding='utf8').read()
head=d[:d.find('<w:body>')+8]
body=(f'<w:p><w:pPr><w:spacing w:after="120" w:lineRule="auto"/></w:pPr><w:r><w:t xml:space="preserve">{cap}</w:t></w:r></w:p>'
 +tbl+f'<w:p><w:pPr><w:spacing w:before="100" w:lineRule="auto"/></w:pPr><w:r><w:t xml:space="preserve">{note}</w:t></w:r></w:p>'
 +'<w:sectPr><w:pgSz w:h="16838" w:w="11906" w:orient="portrait"/><w:pgMar w:bottom="1440" w:top="1701" w:left="1440" w:right="1440" w:header="851" w:footer="992" w:gutter="0"/><w:pgNumType w:start="1"/></w:sectPr></w:body></w:document>')
shutil.rmtree('build',ignore_errors=True); shutil.copytree('x','build')
open('build/word/document.xml','w',encoding='utf8').write(head+body)
