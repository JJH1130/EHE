# Analysis scripts

Pure-Python / Node scripts developed for the MAUP bias analysis in the EHE
(폭염 노출) exposure-projection paper. No GIS libraries (rasterio, gdal,
geopandas, pysal/esda, pyshp) were available in the environment these were
written in, so TIFF decoding, shapefile I/O, and Local Moran's I are all
implemented from scratch in NumPy/SciPy/struct.

## `decomposition/`
- `lzw_tiff.py` — pure-Python LZW TIFF decoder for the heatdays rasters.
- `resample_and_decompose.py` — resamples population/heatdays rasters to a
  common 1 km grid.
- `decomposition_analysis.py` / `decomposition_analysis_colab.py` —
  shift-share decomposition of the 2030→2060 change in exposure
  (climate / population / interaction effects), at grid, municipal, and
  provincial scales. Source of Table 1 (the −12.5% / −13.9% bias figures).

## `covariance_point_analysis/`
- `read_points.py` — pure-Python ESRI shapefile (Point type) + DBF reader.
- `covariance_analysis.py` — computes per-province Cov(population,
  heatdays) for 2030/2060 from the 500 m point layer.
- `make_scatter.py` — covariance-vs-relative-bias scatter plot (exploratory;
  not used in the final paper).

## `lisa_sensitivity/`
Grid-level Local Moran's I (LISA), implemented via sparse K-NN / distance-
band weight matrices and conditional-permutation significance testing
(global shuffle + sparse matvec — fast, large-n-standard approximation of
esda/GeoDa's conditional permutation).
- `grid_lisa.py` — first-pass implementation (free-sampling permutation
  null; superseded by the sparse approach below).
- `distance_band_lisa.py` — introduces `local_moran_sparse()`, Euclidean
  distance-band weights, and the K-NN vs. distance-band comparison.
- `fine_sensitivity_2030.py` — main sensitivity sweep: K = {4,8,12,16,24}
  and distance bands = {500,1000,1500,2000} m, all at p≤0.001, 2030 only.
  Produces one titled PNG per setting.
- `threshold_sweep.py` — same weight schemes at K:4 / 500 m / 1000 m,
  each at p ≤ {0.05, 0.01, 0.001}.
- `shp_writer.py` — pure-Python ESRI Shapefile (Point) + DBF + PRJ writer.
- `export_shp.py` — recomputes the K:4 and distance-band:1000 m (p≤0.001)
  LISA results and exports them as point shapefiles (CRS: KGD2002) for
  independent verification in ArcGIS Pro.

## `docx_tables/`
Node (`docx` package) scripts generating journal-style three-line tables
as `.docx` files. `build_table_cov.js` is the per-province covariance /
provincial-bias table (exploratory; not used in the final paper). The
others (`build_table.js`–`build_table5.js`) are earlier drafts of the
paper's main results tables.

## `provincial_bias/`
Provincial/municipal relative-bias figures, and the Table S1 builder.
- `aggregate.py` — aggregates the municipal/provincial population and
  heat-day inputs (source of `data/results/*_methodB_2030.csv`).
- `fig2_final.py`, `fig2_final_colab.py`, `fig2_bias_diverging.py` — earlier
  bias figures (diverging / final versions).
- `fig2_v2.py` — grayscale bar chart of relative bias for the nine provinces
  (2030 and 2060) from `data/results/fig2_9do_final.csv`; this is the paper's
  Figure 3. Run with `python fig2_v2.py gray`.
- `build_table_s1.py` — builds Table S1 (mean EHE frequency experienced by the
  average resident vs. the provincial area average, their ratio, and relative
  bias) from `data/results/ratio_pw.csv`.

Note: `data/results/ratio_pw.csv` is the output of the original provincial
overlap-ratio computation (population-weighted mean EHE frequency, ΣP·H/ΣP over
1km cells, divided by the area-average EHE frequency over heat-day raster cells
in each province). The original script was not saved before the working
environment was reset. `ratio_pw.py` is a re-implementation (cell-centre
assignment of the 1km population grid and the native heat-day grid to the SIDO
polygons); its output is `data/results/ratio_pw_recomputed.csv`. It agrees with
the original to within about 1-3% but is not identical (province-boundary cell
assignment differs), and the 2030 ratio ranks of Jeonnam and Gyeonggi/Chungnam
swap, so the original CSV is the one used for Table S1 until the difference is
resolved.

## `figures/` and `tables/`
Final exports: Figure 3 bar chart (`fig2v2_gray`), earlier Figure 2/bias
chart versions, the Figure 1 study-area/workflow drafts
(`study_area_framework_v5`, superseded by the Illustrator version), and
`tables/TableS1.docx`.
