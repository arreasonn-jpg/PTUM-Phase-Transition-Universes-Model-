import re
import sys
import numpy as np
sys.path.insert(0, ".")
import ptum_fisher_forecast as ff
TCMB = 2.7255e6
PN = ["omega_b", "omega_cdm", "theta", "tau", "n_s", "lnA"]
STEP = {"omega_b": 0.0003, "omega_cdm": 0.002, "theta": 0.0005,
        "tau": 0.005, "n_s": 0.005, "lnA": 0.02}
S4 = [(2.8, 3.0), (2.2, 2.3), (1.0, 1.4), (1.5, 1.0), (4.5, 0.9), (7.5, 0.9)]
KEYS = ("TT", "TE", "EE")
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
def getter(D):
    def g(rn):
        return spectra("%s/%s_00_cl_lensed.dat" % (D, rn))
    return g
def common(g):
    fid = g("fid")
    dd = {}
    for k in PN:
        h = STEP[k]
        dd[k] = comb([(0.5 / h, g(k + "_p")), (-0.5 / h, g(k + "_m"))])
    return fid, dd
def build01():
    g = getter("/tmp/fr_dn01/s4")
    fid, dd = common(g)
    s00, s05 = g("dn_0.0"), g("dn_0.05")
    s15, s20 = g("dn_0.15"), g("dn_0.2")
    dn = {}
    dn["c.05"] = comb([(1 / 0.1, s15), (-1 / 0.1, s05)])
    dn["c.10"] = comb([(1 / 0.2, s20), (-1 / 0.2, s00)])
    dn["f.05"] = comb([(1 / 0.05, s15), (-1 / 0.05, fid)])
    dn["b.05"] = comb([(1 / 0.05, fid), (-1 / 0.05, s05)])
    return fid, dd, dn
def build00():
    g = getter("/tmp/fr/s4")
    fid, dd = common(g)
    s05, s10 = g("dn_0.05"), g("dn_0.1")
    dn = {}
    dn["f.05"] = comb([(1 / 0.05, s05), (-1 / 0.05, fid)])
    dn["q.05"] = comb([(-3 / 0.1, fid), (4 / 0.1, s05), (-1 / 0.1, s10)])
    return fid, dd, dn
def sig(B, chans, fsky, lmin, lmax, pn, tp, var):
    fid, dd, dn = B
    ell = fid["ell"]
    m = (ell >= lmin) & (ell <= lmax)
    e = ell[m]
    cl = {k: fid[k][m] for k in KEYS}
    nt = ff.combined_noise(e, chans)
    ct = ff.total_matrices(e, cl, nt, pn * nt)
    ders = [dd[k] for k in PN] + [dn[var]]
    dm = [ff.deriv_matrices(e, {k: d[k][m] for k in KEYS}) for d in ders]
    f = ff.fisher_trace(e, ct, dm, fsky)
    if tp:
        f[3, 3] += 1.0 / tp**2
    s = np.sqrt(np.diag(np.linalg.inv(f)))
    return s, f
def rd(a, b, ell, lo):
    m = ell >= lo
    num = sum(np.sum((a[k][m] - b[k][m]) ** 2) for k in KEYS)
    den = sum(np.sum(a[k][m] ** 2) for k in KEYS)
    return float(np.sqrt(num / den))
B1 = build01()
B0 = build00()
V1 = ("c.05", "c.10", "f.05", "b.05")
rows = [
    ("S4 base Pn=2Tn tau0.007", 2.0, .007, 5000),
    ("S4 Pnoise=Tnoise", 1.0, .007, 5000),
    ("S4 no tau prior", 2.0, 0, 5000),
    ("S4 lmax 3000", 2.0, .007, 3000),
]
print("fiducial dN=0.1: sigma(dN)")
print("%-26s" % "", " ".join("%7s" % v for v in V1))
for lab, pn, tp, hi in rows:
    out = [sig(B1, S4, .4, 30, hi, pn, tp, v)[0][6] for v in V1]
    print("%-26s" % lab, " ".join("%7.4f" % x for x in out))
print("fiducial dN=0 reference (S4 base): f.05, q.05")
for v in ("f.05", "q.05"):
    print(v, "%.4f" % sig(B0, S4, .4, 30, 5000, 2.0, .007, v)[0][6])
s, f = sig(B1, S4, .4, 30, 5000, 2.0, .007, "c.05")
print("dN=0.1 c.05 all sigmas", PN + ["dN"])
print(" ".join("%.3g" % x for x in s))
print("unmarginalised dN", 1.0 / np.sqrt(f[6, 6]))
fid, dd, dn = B1
ell = fid["ell"]
for a, b in (("f.05", "b.05"), ("c.05", "c.10")):
    print("dN=0.1 deriv %s vs %s: all l %.3g, l>1000 %.3g" % (
        a, b, rd(dn[a], dn[b], ell, 0), rd(dn[a], dn[b], ell, 1000)))
d0 = B0[2]["q.05"]
print("deriv at 0.1 (c.05) vs at 0 (q.05): all l %.3g, l>1000 %.3g" % (
    rd(dn["c.05"], d0, ell, 0), rd(dn["c.05"], d0, ell, 1000)))
