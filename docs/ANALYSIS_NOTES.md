# EHE MAUP paper: analysis notes (read this first)

Paper: scale effects (MAUP) in projected extreme heat event (EHE) exposure in South Korea,
comparing the 1km grid cell, municipal (161) and provincial (17) levels for 2030 and 2060.
Authors: Jaeheon Jung, Oh Seok Kim, Stefan Leyk. Last updated 2026-12-23.

## Definitions
- Exposure E = population P x annual EHE frequency H (person-days). Grid exposure uses cellwise P x H
  on the 1km grid (`2030EHE_v2.tif`, `2060EHE_v2.tif`; 106,544 valid cells; national total 641.94 M in 2030).
- Municipal/provincial exposure = unit population x a representative EHE frequency, where the
  representative value = zonal SUM of the heat-day raster / polygon AREA (Kim et al. 2022). The heat-day
  raster cells are 1.0957 km2, so this value is ~9% (factor ~1.10) below the true cell mean.
  Decision: keep the method; the paper only hedges ("primarily reflects ... compounded by area-based
  averaging") and says in Limitations that the definition and a population-weighted alternative were
  not tested. Do not quote the 9% in the paper.
- Relative bias (%) = (E_admin - E_grid) / E_grid x 100. pp difference = provincial bias - municipal bias.
- Province-level numbers use the 17 SIDO polygons for the grid reference: grid exposure per province
  = Zonal SUM of the exposure raster over the SIDO polygon (`data/arcgis_zonal/`). The municipal bias
  uses the same denominator (municipal exposures summed within the province).
- National figures (Table 1) use the raster total (641.94 M), not the sum of SIDO zonal sums (641.1 M).
- Decomposition (Jones et al. 2015): dE = P2030 dH + H2030 dP + dP dH.
- LISA: Anselin Local Moran's I on ln(E/A + 1) with exposure density E/A (person-days per km2);
  grid KNN k=4, municipal Queen contiguity, row-standardized, 999 permutations, p <= 0.001;
  provincial level excluded (n=17). Grid 2030: HH 4,409, LL 6,816, HL 4, LH 5; 2060: HL 14, LH 15.

## Overlap ratio (Discussion, Table S1)
- Ratio = EHE frequency of the average resident (grid exposure / population, i.e. population-weighted
  mean) divided by the area-average frequency (zonal MEAN of the heat-day raster).
- Because provincial exposure = P x representative value, bias + 1 = representative / (average resident),
  so the ratio's ranking follows the bias ranking almost by construction (Spearman 1.0/0.98 is not
  independent evidence). Present the ratio only as an explanation (population concentrates where EHE
  frequency is higher), do not present rank agreement or Spearman as a finding.
- Final values (17 SIDO zonal tables, 2030 / 2060): ratio ranges 1.02-2.23 / 1.09-1.76; Gangwon highest.
  Table S1 = `tables/TableS1.docx`, source `data/results/ratio_pw.csv`.

## Final numbers that depend on the 17-zone computation
- Most affected province: Gangwon, provincial bias -58.7% (2030); municipal -38.6%.
- Jeonbuk has the largest provincial-municipal gap: 32.1 pp (2030), 24.8 pp (2060);
  Jeju smallest: 1.4 pp, 0.2 pp. Gyeongnam 2030 gap is +3.6 pp (provincial less biased).
- Earlier numbers (e.g. 58.9% for Gangwon, Gyeonggi -29.4%) came from a grid-exposure denominator of
  unknown origin and were replaced; they differ by up to ~2 pp for Gyeonggi, Jeju, Jeonnam.
- Table 1 (national): bias municipal/provincial 2030 -20.9/-26.4, 2060 -18.3/-22.5; decomposition
  total change -12.5/-13.9, climate -16.5/-19.2, population -23.0/-28.6, interaction -18.2/-20.6.

## Terminology conventions (manuscript)
- "level" for units: "1km grid cell level", "municipal level", "provincial level". "scale" only as a
  concept word (scale effects, scale-dependent, spatial scale, multi-scale framework).
- "the 1km grid" when the whole grid system is the subject; "reference" for the 1km grid used as the
  comparison base; "baseline (2025)" only for the base year.
- "EHE frequency" (not "hotter"); "higher/lower EHE frequency"; "metropolitan cities" (matches Fig. 1);
  "Seoul metropolitan area" is a region (Seoul, Incheon, Gyeonggi) and must be defined in the Introduction.
- 17 "provincial-level units" = 9 provinces + 8 metropolitan cities; 161 municipalities (autonomous
  districts merged into parent cities).
- Real minus sign "−" (not hyphen); "n = 17" with spaces; "1km" without space.

## Data (not in repo; large)
`2030/2060_pop_1km.tif`, `heatdays_2030/2060_v2.tif`, `2030/2060EHE_v2.tif`, 17-SIDO and 161-municipal
shapefiles, 500 m point layer. Raster grid: population 1000 m (origin 746611.03, 2067943.95),
heat-days 1046.74 m (origin 746403.51, 2068142.65).

## Pitfalls
- My own pure-Python cell-to-province assignment never reproduced ArcGIS zonal sums exactly
  (0.3-3% off for coastal/island provinces). Use the ArcGIS zonal tables as the reference.
- Municipal polygons in the user's shapefile are labelled by one member name (Seoul = "종로구").
- Heat-day raster nodata is -3.4e38; the Focal heat-day file uses different nodata values.
