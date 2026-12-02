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
HY = 0.005
D = "/tmp/fr/s4"
DYW, DYF, DYQ = 0.3970, 0.01334, 0.01338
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
def rd(a, b, ell, lo):
    m = ell >= lo
    num = sum(np.sum((a[k][m] - b[k][m]) ** 2) for k in KEYS)
    den = sum(np.sum(a[k][m] ** 2) for k in KEYS)
    return float(np.sqrt(num / den))
fid = g("fid")
ell = fid["ell"]
dd = {}
for k in PN:
    h = STEP[k]
    dd[k] = comb([(0.5 / h, g(k + "_p")), (-0.5 / h, g(k + "_m"))])
dd["yhe"] = comb([(0.5 / HY, g("yhe_p")), (-0.5 / HY, g("yhe_m"))])
s05, s10 = g("dn_0.05"), g("dn_0.1")
dn = {}
dn["f.05"] = comb([(1 / 0.05, s05), (-1 / 0.05, fid)])
dn["q.05"] = comb([(-3 / 0.1, fid), (4 / 0.1, s05), (-1 / 0.1, s10)])
bf = g("bbn_fid")
b05, b10 = g("bbn_dn_0.05"), g("bbn_dn_0.1")
obb = comb([(0.5 / 0.0003, g("bbn_omega_b_p")),
            (-0.5 / 0.0003, g("bbn_omega_b_m"))])
dnb = {}
dnb["f.05"] = comb([(1 / 0.05, b05), (-1 / 0.05, bf)])
dnb["q.05"] = comb([(-3 / 0.1, bf), (4 / 0.1, b05), (-1 / 0.1, b10)])
def sigma(ob, dnd):
    m = (ell >= 30) & (ell <= 5000)
    e = ell[m]
    cl = {k: fid[k][m] for k in KEYS}
    nt = ff.combined_noise(e, S4)
    ct = ff.total_matrices(e, cl, nt, 2.0 * nt)
    ders = [ob if k == "omega_b" else dd[k] for k in PN] + [dnd]
    dm = [ff.deriv_matrices(e, {k: d[k][m] for k in KEYS}) for d in ders]
    f = ff.fisher_trace(e, ct, dm, 0.4)
    f[3, 3] += 1.0 / 0.007**2
    return float(np.sqrt(np.linalg.inv(f)[-1, -1]))
print("sanity: bbn_fid vs fid rel L2 (all l) %.3g" % rd(bf, fid, ell, 0))
cf = {"f.05": DYF, "q.05": DYQ}
linob = comb([(1.0, dd["omega_b"]), (DYW, dd["yhe"])])
print("%-28s %8s %8s" % ("sigma(dN), S4, dN=0", "f.05", "q.05"))
r = [sigma(dd["omega_b"], dn[v]) for v in ("f.05", "q.05")]
print("%-28s %8.4f %8.4f" % ("Y fixed", r[0], r[1]))
r = [sigma(linob, comb([(1.0, dn[v]), (cf[v], dd["yhe"])]))
     for v in ("f.05", "q.05")]
print("%-28s %8.4f %8.4f" % ("BBN linear link", r[0], r[1]))
r = [sigma(obb, dnb[v]) for v in ("f.05", "q.05")]
print("%-28s %8.4f %8.4f" % ("BBN direct CLASS runs", r[0], r[1]))
for v in ("f.05", "q.05"):
    lk = comb([(1.0, dn[v]), (cf[v], dd["yhe"])])
    print("dN deriv %s linked vs direct: all l %.3g, l>1000 %.3g" % (
        v, rd(lk, dnb[v], ell, 0), rd(lk, dnb[v], ell, 1000)))
print("omega_b deriv linked vs direct: all l %.3g, l>1000 %.3g" % (
    rd(linob, obb, ell, 0), rd(linob, obb, ell, 1000)))
