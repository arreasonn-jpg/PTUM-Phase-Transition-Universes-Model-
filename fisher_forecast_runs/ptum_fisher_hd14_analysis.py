import re
import sys
import numpy as np
sys.path.insert(0, ".")
import ptum_fisher_forecast as ff
TCMB = 2.7255e6
PN = ["omega_b", "omega_cdm", "theta", "tau", "n_s", "lnA"]
STEP = {"omega_b": 0.0003, "omega_cdm": 0.002, "theta": 0.0005,
        "tau": 0.005, "n_s": 0.005, "lnA": 0.02}
HD = [(0.5, 0.35)]
KEYS = ("TT", "TE", "EE")
VARS = ("f.05", "f.10", "f.20", "q.05", "q.10")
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
def build(name):
    def g(rn):
        return spectra("/tmp/fr/%s/%s_00_cl_lensed.dat" % (name, rn))
    fid = g("fid")
    dd = {}
    for k in PN:
        h = STEP[k]
        dd[k] = comb([(0.5 / h, g(k + "_p")), (-0.5 / h, g(k + "_m"))])
    s05, s10, s20 = g("dn_0.05"), g("dn_0.1"), g("dn_0.2")
    dn = {}
    dn["f.05"] = comb([(1 / 0.05, s05), (-1 / 0.05, fid)])
    dn["f.10"] = comb([(1 / 0.10, s10), (-1 / 0.10, fid)])
    dn["f.20"] = comb([(1 / 0.20, s20), (-1 / 0.20, fid)])
    dn["q.05"] = comb([(-3 / 0.1, fid), (4 / 0.1, s05), (-1 / 0.1, s10)])
    dn["q.10"] = comb([(-3 / 0.2, fid), (4 / 0.2, s10), (-1 / 0.2, s20)])
    return fid, dd, dn
def sig(B, lmax, var):
    fid, dd, dn = B
    ell = fid["ell"]
    m = (ell >= 30) & (ell <= lmax)
    e = ell[m]
    cl = {k: fid[k][m] for k in KEYS}
    nt = ff.combined_noise(e, HD)
    ct = ff.total_matrices(e, cl, nt, 2.0 * nt)
    ders = [dd[k] for k in PN] + [dn[var]]
    dm = [ff.deriv_matrices(e, {k: d[k][m] for k in KEYS}) for d in ders]
    f = ff.fisher_trace(e, ct, dm, 0.5)
    f[3, 3] += 1.0 / 0.007**2
    return float(np.sqrt(np.linalg.inv(f)[-1, -1]))
def rdiff(a, b, n):
    num = sum(np.sum((a[k][:n] - b[k][:n]) ** 2) for k in KEYS)
    den = sum(np.sum(a[k][:n] ** 2) for k in KEYS)
    return float(np.sqrt(num / den))
B12 = build("hd12")
B14 = build("hd14")
n12 = len(B12[0]["ell"])
print("ell range hd12", B12[0]["ell"][[0, -1]], "hd14", B14[0]["ell"][[0, -1]])
if not np.array_equal(B12[0]["ell"], B14[0]["ell"][:n12]):
    sys.exit("ABORT: ell grids differ")
print("HD single channel, Y_He fixed, dN=0: sigma(dN)")
print("%-28s" % "", " ".join("%7s" % v for v in VARS))
for lab, B, lm in (("hd12 set, lmax 12000", B12, 12000),
                   ("hd14 set, lmax 12000", B14, 12000),
                   ("hd14 set, lmax 14000", B14, 14000)):
    out = [sig(B, lm, v) for v in VARS]
    print("%-28s" % lab, " ".join("%7.4f" % x for x in out))
print("fid hd14 vs hd12, l<=12000: rel L2 %.3g" % rdiff(B14[0], B12[0], n12))
print("dN q.05 hd14 vs hd12, l<=12000: rel L2 %.3g" % rdiff(
    B14[2]["q.05"], B12[2]["q.05"], n12))
