"""Provincial overlap ratio: population-weighted vs. area-average EHE frequency.

For each province (SIDO) and year (2030, 2060):
  H_popweighted : sum(P_i * H_i) / sum(P_i) over 1km population-grid cells i whose
                  centre falls in the province (= total exposure / total population).
                  Heat-day values are resampled to the 1km population grid by
                  nearest neighbour (same as scripts/decomposition/resample_and_decompose.py).
  H_area_mean   : unweighted mean of the native heat-day raster cells (about
                  1.0957 km2 each) whose centre falls in the province.
  ratio         : H_popweighted / H_area_mean.

Only the nine provinces (do) are reported; the eight metropolitan cities are skipped.
Pure numpy/PIL (no GIS libraries). Needs imagecodecs for the LZW population TIFFs.

Usage: python ratio_pw.py POP2030.tif POP2060.tif HEAT2030.tif HEAT2060.tif SIDO.shp SIDO.dbf OUT.csv
"""
import csv
import struct
import sys

import numpy as np
import tifffile
from PIL import Image, ImageDraw

POP_X0, POP_Y0, POP_CS = 746611.0313, 2067943.9535, 1000.0
HEAT_X0, HEAT_Y0, HEAT_CS = 746403.5065026443, 2068142.6506664562, 1046.7390550674
NODATA = -1e30  # anything below this is nodata (-3.4e38)


def read_polygons(shp_path):
    """Return a list of polygons; each is a list of (ring_xy ndarray, is_hole)."""
    with open(shp_path, 'rb') as f:
        data = f.read()
    shape_type = struct.unpack('<i', data[32:36])[0]
    assert shape_type == 5, f'expected Polygon (5), got {shape_type}'
    pos, out = 100, []
    while pos < len(data):
        _, clen = struct.unpack('>ii', data[pos:pos + 8])
        rec = data[pos + 8:pos + 8 + clen * 2]
        pos += 8 + clen * 2
        st = struct.unpack('<i', rec[:4])[0]
        if st == 0:
            out.append([])
            continue
        nparts, npts = struct.unpack('<ii', rec[36:44])
        parts = np.frombuffer(rec, '<i4', nparts, 44)
        pts = np.frombuffer(rec, '<f8', npts * 2, 44 + 4 * nparts).reshape(-1, 2)
        bounds = list(parts) + [npts]
        rings = []
        for a, b in zip(bounds[:-1], bounds[1:]):
            r = pts[a:b]
            x, y = r[:, 0], r[:, 1]
            area2 = np.sum(x[:-1] * y[1:] - x[1:] * y[:-1])  # <0 clockwise = outer ring
            rings.append((r, area2 > 0))
        out.append(rings)
    return out


def read_dbf_names(dbf_path, field='SIDO_NM'):
    with open(dbf_path, 'rb') as f:
        h = f.read(32)
        n = struct.unpack('<I', h[4:8])[0]
        hl, rl = struct.unpack('<HH', h[8:12])
        fields, off = [], 1
        while True:
            fd = f.read(32)
            if fd[:1] == b'\r':
                break
            fields.append((fd[:11].split(b'\x00')[0].decode(), fd[16], off))
            off += fd[16]
        f.seek(hl)
        names = []
        for _ in range(n):
            rec = f.read(rl)
            for nm, ln, o in fields:
                if nm == field:
                    names.append(rec[o:o + ln].decode('utf-8', 'replace').strip())
        return names


def rasterize(rings, shape, x0, y0, cs, s=5):
    """Boolean mask of cells whose centre lies inside the polygon (outer rings minus holes).

    PIL fills polygon edge pixels too, which would over-count boundary cells, so the polygon is
    drawn at s-times resolution (s odd) and the sub-pixel at each cell centre is sampled."""
    h, w = shape
    img = Image.new('L', (w * s, h * s), 0)
    d = ImageDraw.Draw(img)
    for want_hole, val in ((False, 1), (True, 0)):
        for r, is_hole in rings:
            if is_hole != want_hole:
                continue
            xy = np.column_stack(((r[:, 0] - x0) / cs * s - 0.5, (y0 - r[:, 1]) / cs * s - 0.5))
            d.polygon([tuple(p) for p in xy.tolist()], fill=val)
    a = np.array(img, dtype=bool)
    return a[s // 2::s, s // 2::s]


def main(p30, p60, h30, h60, shp, dbf, out_csv):
    pop = {2030: tifffile.imread(p30).astype('f8'), 2060: tifffile.imread(p60).astype('f8')}
    heat = {2030: tifffile.imread(h30).astype('f8'), 2060: tifffile.imread(h60).astype('f8')}
    H, W = pop[2030].shape
    Hh, Wh = heat[2030].shape

    # nearest-neighbour resample of heat-days onto the population grid
    cc, rr = np.meshgrid(np.arange(W), np.arange(H))
    xc, yc = POP_X0 + (cc + 0.5) * POP_CS, POP_Y0 - (rr + 0.5) * POP_CS
    hc = np.floor((xc - HEAT_X0) / HEAT_CS).astype(int)
    hr = np.floor((HEAT_Y0 - yc) / HEAT_CS).astype(int)
    inside = (hc >= 0) & (hc < Wh) & (hr >= 0) & (hr < Hh)
    hc, hr = np.clip(hc, 0, Wh - 1), np.clip(hr, 0, Hh - 1)
    heat_rs = {y: np.where(inside & (heat[y][hr, hc] > NODATA), heat[y][hr, hc], np.nan) for y in heat}
    final = np.ones((H, W), bool)
    for y in (2030, 2060):
        final &= (pop[y] > NODATA) & np.isfinite(heat_rs[y])

    polys = read_polygons(shp)
    names = read_dbf_names(dbf)
    rows = []
    for nm, rings in zip(names, polys):
        if '특별' in nm and '자치도' not in nm or '광역' in nm:  # skip Seoul/Sejong/metropolitan cities
            continue
        m_pop = rasterize(rings, (H, W), POP_X0, POP_Y0, POP_CS) & final
        m_heat = rasterize(rings, (Hh, Wh), HEAT_X0, HEAT_Y0, HEAT_CS)
        for y in (2030, 2060):
            P, Hv = pop[y][m_pop], heat_rs[y][m_pop]
            hv = heat[y][m_heat & (heat[y] > NODATA)]
            pw, am = (P * Hv).sum() / P.sum(), hv.mean()
            rows.append(dict(year=y, sido=nm, H_popweighted=round(pw, 4),
                             H_area_mean_cells=round(am, 4), ratio_pw_over_area=round(pw / am, 4),
                             n_pop_cells=int(m_pop.sum()), n_heat_cells=int(hv.size)))
            print(rows[-1])
    with open(out_csv, 'w', newline='', encoding='utf-8-sig') as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0]))
        wr.writeheader()
        wr.writerows(rows)


if __name__ == '__main__':
    main(*sys.argv[1:8])
