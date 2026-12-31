"""Build data/rm_profile.json: how strongly the Milky Way twists radio light, by direction along its band.

    py tools/rm_profile.py spice-racs.dr2.rm_nn.fits consolidated_catalog_ver1.2.0.tsv data/rm_profile.json

Both inputs are public (CC BY 4.0) and are not kept in this repository:
  1. SPICE-RACS DR2 sky map, skymaps/spice-racs.dr2.rm_nn.fits (25 MB), CSIRO data collection csiro:64891, https://data.csiro.au/collection/csiro:64891
     Thomson et al. 2026, arXiv:2605.16917. Every point of the map carries the rotation measure (RM) of its nearest source, so the separate values can be read back.
  2. RMTable consolidated catalogue v1.2.0 (tsv), https://github.com/CIRADA-Tools/RMTable, doi 10.5281/zenodo.10963566. Van Eck et al. 2023, arXiv:2305.16607.

Method: 90 steps of 4 degrees of galactic longitude centred on 0, 4, ... 356; sources within 5 degrees of the plane; the median of |RM| in rad/m2, its 95 % bootstrap range,
the median RM with its sign, and `dir` (+1 field mostly toward us, -1 away, 0 mixed). A step uses SPICE-RACS ('D') if the survey (south of declination +49) sees over 90 % of it, else RMTable ('T').
Needs numpy only.
"""
import csv, json, sys
import numpy as np

NSIDE, NPIX, BAND = 512, 12 * 512 * 512, 5
# rows: galactic x, y, z axes in equatorial (J2000) coordinates
AXES = np.array([[-0.0548755604162154, -0.8734370902348850, -0.4838350155487132],
                 [0.4941094278755837, -0.4448296299600112, 0.7469822444972189],
                 [-0.8676661490190047, -0.1980763734312015, 0.4559837761750669]])


def pixel_vectors():
    """Unit vectors of the HEALPix pixel centres, ring order."""
    ip, ns, cap = np.arange(NPIX), NSIDE, 2 * NSIDE * (NSIDE - 1)
    z, phi = np.empty(NPIX), np.empty(NPIX)
    a = ip < cap; p = ip[a]
    i = ((1 + np.sqrt(1 + 2 * p.astype(float))) / 2).astype(int)
    i = np.where(2 * i * (i - 1) > p, i - 1, i); i = np.where(2 * (i + 1) * i <= p, i + 1, i)
    z[a] = 1 - i * i / (3 * ns * ns); phi[a] = (p + 1 - 2 * i * (i - 1) - .5) * np.pi / (2 * i)
    b = (ip >= cap) & (ip < NPIX - cap); q = ip[b] - cap; i = q // (4 * ns) + ns
    z[b] = (2 * ns - i) * 2 / (3 * ns); phi[b] = (q % (4 * ns) + 1 - .5 * (1 + (i + ns) % 2)) * np.pi / (2 * ns)
    c = ip >= NPIX - cap  # the south cap mirrors the north cap, read backwards
    z[c] = -z[a][::-1]; phi[c] = 2 * np.pi - phi[a][::-1]
    s = np.sqrt(1 - z * z)
    return np.stack([s * np.cos(phi), s * np.sin(phi), z], 1)


def spice_racs(path):
    with open(path, 'rb') as f:
        f.seek(5760); rm = np.frombuffer(f.read(NPIX * 8), '>f8').astype(float)
    ok = np.isfinite(rm); val, inv, n = np.unique(rm[ok], return_inverse=True, return_counts=True); v = pixel_vectors()[ok]
    m = np.stack([np.bincount(inv, v[:, k]) for k in range(3)], 1) / n[:, None]; size = np.linalg.norm(m, axis=1); m /= size[:, None]
    keep = (m[:, 2] < np.sin(np.radians(49.5))) & (size > .9995)  # inside the survey, and one source per value
    g = m[keep] @ AXES.T
    return np.degrees(np.arctan2(g[:, 1], g[:, 0])) % 360, np.degrees(np.arcsin(g[:, 2])), val[keep]


def rmtable(path):
    with open(path, encoding='utf8') as f:
        rows = [(float(r['l']) % 360, float(r['b']), float(r['rm'])) for r in csv.DictReader(f, delimiter='\t') if r['type'].lower() not in ('pulsar', 'psr')]
    t = np.array(rows); return tuple(t[np.isfinite(t[:, 2])].T)


def coverage(l):
    gl, gb = [np.radians(x.ravel()) for x in np.meshgrid(np.linspace(l - 2, l + 2, 9), np.linspace(-BAND, BAND, 21))]
    g = np.stack([np.cos(gb) * np.cos(gl), np.cos(gb) * np.sin(gl), np.sin(gb)])
    return float(((AXES.T @ g)[2] < np.sin(np.radians(49))).mean())


def main(fits, tsv, out):
    src = {'D': spice_racs(fits), 'T': rmtable(tsv)}; rng = np.random.default_rng(432); rows = []
    for l in range(0, 360, 4):
        s = 'D' if coverage(l) > .9 else 'T'; L, B, R = src[s]; x = R[(np.abs(B) <= BAND) & (np.abs((L - l + 180) % 360 - 180) <= 2)]
        i = rng.integers(0, x.size, (400, x.size)); lo, hi = np.percentile(np.median(np.abs(x[i]), axis=1), [2.5, 97.5]); a, b = np.percentile(np.median(x[i], axis=1), [2.5, 97.5])
        rows.append(dict(l=l, src=s, med=round(float(np.median(np.abs(x))), 1), lo=round(float(lo), 1), hi=round(float(hi), 1), signed=round(float(np.median(x)), 1), dir=1 if a > 0 else -1 if b < 0 else 0))
    with open(out, 'w', newline='\n') as f:
        f.write('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')
    med = np.array([r['med'] for r in rows]); inner = np.array([abs((r['l'] + 180) % 360 - 180) < 90 for r in rows]); outer = np.array([abs((r['l'] + 180) % 360 - 180) > 90 for r in rows])
    print('largest', med.max(), 'at', rows[int(med.argmax())]['l'], ' smallest', med.min(), ' inner over outer', round(med[inner].mean() / med[outer].mean(), 2), ' RMTable steps', [r['l'] for r in rows if r['src'] == 'T'])


if __name__ == '__main__':
    main(*sys.argv[1:4])
