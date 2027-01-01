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


def build(name, lens):
    sfx = "_00_cl_lensed.dat" if lens else "_00_cl.dat"

    def g(rn):
        return spectra("/tmp/fr/%s/%s%s" % (name, rn, sfx))

    fid = g("fid")
    dd = {}
    for k in PN:
        h = STEP[k]
        dd[k] = comb([(0.5 / h, g(k + "_p")), (-0.5 / h, g(k + "_m"))])
    h2 = 2 * STEP["n_s"]
    dd["n_s2"] = comb([(0.5 / h2, g("n_s_p2")), (-0.5 / h2, g("n_s_m2"))])
    s05, s10, s20 = g("dn_0.05"), g("dn_0.1"), g("dn_0.2")
    dn = {}
    dn["f.05"] = comb([(1 / 0.05, s05), (-1 / 0.05, fid)])
    dn["f.10"] = comb([(1 / 0.10, s10), (-1 / 0.10, fid)])
    dn["f.20"] = comb([(1 / 0.20, s20), (-1 / 0.20, fid)])
    dn["q.05"] = comb([(-3 / 0.1, fid), (4 / 0.1, s05), (-1 / 0.1, s10)])
    dn["q.10"] = comb([(-3 / 0.2, fid), (4 / 0.2, s10), (-1 / 0.2, s20)])
    return fid, dd, dn


def sig(B, chans, fsky, lmin, lmax, pn, tp, ns2, var):
    fid, dd, dn = B
    ell = fid["ell"]
    m = (ell >= lmin) & (ell <= lmax)
    e = ell[m]
    cl = {k: fid[k][m] for k in KEYS}
    nt = ff.combined_noise(e, chans)
    ct = ff.total_matrices(e, cl, nt, pn * nt)
    names = ["n_s2" if (ns2 and k == "n_s") else k for k in PN]
    ders = [dd[k] for k in names] + [dn[var]]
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


B_S4 = build("s4", True)
B_HDL = build("hdl", False)
B_H12 = build("hd12", True)
print("ell range s4", B_S4[0]["ell"][[0, -1]], "hdl", B_HDL[0]["ell"][[0, -1]],
      "hd12", B_H12[0]["ell"][[0, -1]])
rows = [
    ("S4 base Pn=2Tn tau0.007", B_S4, S4, .4, 30, 5000, 2.0, .007, False),
    ("S4 Pnoise=Tnoise", B_S4, S4, .4, 30, 5000, 1.0, .007, False),
    ("S4 no tau prior", B_S4, S4, .4, 30, 5000, 2.0, 0, False),
    ("S4 lmax 3000", B_S4, S4, .4, 30, 3000, 2.0, .007, False),
    ("S4 n_s step 0.01", B_S4, S4, .4, 30, 5000, 2.0, .007, True),
    ("HD lensless 20000", B_HDL, HD, .5, 30, 20000, 2.0, .007, False),
    ("HD lensless 12000", B_HDL, HD, .5, 30, 12000, 2.0, .007, False),
    ("HD lensless 5000", B_HDL, HD, .5, 30, 5000, 2.0, .007, False),
    ("HD lensed 12000", B_H12, HD, .5, 30, 12000, 2.0, .007, False),
]
print("%-26s" % "sigma(dN)", " ".join("%7s" % v for v in VARS))
for lab, B, ch, fs, lo, hi, pn, tp, n2 in rows:
    out = [sig(B, ch, fs, lo, hi, pn, tp, n2, v)[0][6] for v in VARS]
    print("%-26s" % lab, " ".join("%7.4f" % x for x in out))
print("paper (author-reported): S4 0.027, HD 0.012")
s, f = sig(B_S4, S4, .4, 30, 5000, 2.0, .007, False, "f.05")
print("S4 base all sigmas", PN + ["dN"])
print(" ".join("%.3g" % x for x in s))
print("S4 unmarginalised dN", 1.0 / np.sqrt(f[6, 6]))
fid, dd, dn = B_S4
print("n_s deriv rel L2 diff step 0.005 vs 0.01: all l %.3g, l>1000 %.3g" % (
    rd(dd["n_s"], dd["n_s2"], fid["ell"], 0), rd(dd["n_s"], dd["n_s2"], fid["ell"], 1000)))
for a, b in (("f.05", "f.20"), ("q.05", "q.10"), ("f.05", "q.05")):
    print("dN deriv %s vs %s: all l %.3g, l>1000 %.3g" % (
        a, b, rd(dn[a], dn[b], fid["ell"], 0), rd(dn[a], dn[b], fid["ell"], 1000)))
