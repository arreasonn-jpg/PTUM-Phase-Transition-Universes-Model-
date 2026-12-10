import re
import sys
import numpy as np
from scipy.interpolate import RectBivariateSpline
sys.path.insert(0, ".")
import ptum_fisher_forecast as ff
TCMB = 2.7255e6
PN = ["omega_b", "omega_cdm", "theta", "tau", "n_s", "lnA"]
STEP = {"omega_b": 0.0003, "omega_cdm": 0.002, "theta": 0.0005,
        "tau": 0.005, "n_s": 0.005, "lnA": 0.02}
S4 = [(2.8, 3.0), (2.2, 2.3), (1.0, 1.4), (1.5, 1.0), (4.5, 0.9), (7.5, 0.9)]
KEYS = ("TT", "TE", "EE")
HY = 0.005
D = "/tmp/fr/s4"
BBN = "/tmp/pc/external/bbn/sBBN_2017.dat"
def load(path):
    names = None
    for line in open(path):
        if line.startswith("#") and "1:l" in line:
            names = re.findall(r"\d+:(\S+)", line)
    a = np.loadtxt(path)
    if names is None:
        print("HEADER_FALLBACK", path)
        names = ["l", "TT", "EE", "TE", "BB"]
    assert np.isfinite(a).all(), path
    return {n: a[:, i] for i, n in enumerate(names) if i < a.shape[1]}
def spectra(path):
    d = load(path)
    ell = d["l"]
    f = 2.0 * np.pi / (ell * (ell + 1.0)) * TCMB**2
    return {"ell": ell, "TT": d["TT"] * f, "TE": d["TE"] * f,
            "EE": d["EE"] * f}
def comb(terms):
    return {k: sum(c * s[k] for c, s in terms) for k in KEYS}
def g(rn):
    return spectra("%s/%s_00_cl_lensed.dat" % (D, rn))
fid = g("fid")
dd = {}
for k in PN:
    h = STEP[k]
    dd[k] = comb([(0.5 / h, g(k + "_p")), (-0.5 / h, g(k + "_m"))])
dd["yhe"] = comb([(0.5 / HY, g("yhe_p")), (-0.5 / HY, g("yhe_m"))])
s05, s10 = g("dn_0.05"), g("dn_0.1")
dn = {}
dn["f.05"] = comb([(1 / 0.05, s05), (-1 / 0.05, fid)])
dn["q.05"] = comb([(-3 / 0.1, fid), (4 / 0.1, s05), (-1 / 0.1, s10)])
rows = []
hdr = None
for line in open(BBN):
    s = line.strip()
    if not s or s[0] in "#%":
        continue
    v = s.split()
    if hdr is None:
        hdr = (int(v[0]), int(v[1]))
        continue
    rows.append([float(x) for x in v[:3]])
a = np.array(rows)
nb, nd = hdr
print("table header", hdr, "rows", len(a))
if len(a) != nb * nd:
    sys.exit("ABORT: row count != nb*nd")
ob = a[:, 0].reshape(nd, nb)
dg = a[:, 1].reshape(nd, nb)
yy = a[:, 2].reshape(nd, nb)
if not np.allclose(ob, ob[0][None, :]):
    sys.exit("ABORT: omega_b not fastest/regular")
if not np.allclose(dg, dg[:, :1]):
    sys.exit("ABORT: deltaN not constant per block")
x = ob[0]
y = dg[:, 0]
if not (np.all(np.diff(x) > 0) and np.all(np.diff(y) > 0)):
    sys.exit("ABORT: grid not increasing")
print("omega_b grid %.5f %.5f, deltaN grid %.3f %.3f" % (
    x[0], x[-1], y[0], y[-1]))
w0 = 0.02237
t0 = 3.044 - 3.046
if not (x[0] < w0 < x[-1] and y[0] < t0 and t0 + 0.2 < y[-1]):
    sys.exit("ABORT: point outside table")
sp = RectBivariateSpline(x, y, yy.T, kx=3, ky=3, s=0)
def Y(t):
    return float(sp(w0, t)[0, 0])
print("table Y(dN=0) %.5f, Y(dN=0.1) %.5f" % (Y(t0), Y(t0 + 0.1)))
print("CLASS log:  0.2454 and 0.2467")
dYw = float(sp(w0, t0, dx=1)[0, 0])
dYq = float(sp(w0, t0, dy=1)[0, 0])
dYf = (Y(t0 + 0.05) - Y(t0)) / 0.05
print("dY/domega_b %.4f, dY/ddN: spline %.5f, secant0.05 %.5f" % (
    dYw, dYq, dYf))
def sigma(var, ca, cb):
    ell = fid["ell"]
    m = (ell >= 30) & (ell <= 5000)
    e = ell[m]
    cl = {k: fid[k][m] for k in KEYS}
    nt = ff.combined_noise(e, S4)
    ct = ff.total_matrices(e, cl, nt, 2.0 * nt)
    ders = []
    for k in PN:
        d = dd[k]
        if k == "omega_b":
            d = comb([(1.0, dd[k]), (ca, dd["yhe"])])
        ders.append(d)
    ders.append(comb([(1.0, dn[var]), (cb, dd["yhe"])]))
    dm = [ff.deriv_matrices(e, {k: d[k][m] for k in KEYS}) for d in ders]
    f = ff.fisher_trace(e, ct, dm, 0.4)
    f[3, 3] += 1.0 / 0.007**2
    return float(np.sqrt(np.linalg.inv(f)[-1, -1]))
print("S4 base, fiducial dN=0: sigma(dN)")
print("%-34s %8s %8s" % ("", "f.05", "q.05"))
cases = [
    ("Y fixed (check)", 0.0, 0.0, 0.0),
    ("BBN link omega_b only", dYw, 0.0, 0.0),
    ("BBN link dN only", 0.0, dYf, dYq),
    ("BBN link both", dYw, dYf, dYq),
]
for lab, ca, cf, cq in cases:
    r1 = sigma("f.05", ca, cf)
    r2 = sigma("q.05", ca, cq)
    print("%-34s %8.4f %8.4f" % (lab, r1, r2))
