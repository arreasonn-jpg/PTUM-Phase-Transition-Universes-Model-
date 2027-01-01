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
HY = 0.005
D = "/tmp/fr/hd12"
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
print("ell range", ell[0], ell[-1])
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
def cov(ob, dnd, yder, yp):
    m = (ell >= 30) & (ell <= 12000)
    e = ell[m]
    cl = {k: fid[k][m] for k in KEYS}
    nt = ff.combined_noise(e, HD)
    ct = ff.total_matrices(e, cl, nt, 2.0 * nt)
    ders = [ob if k == "omega_b" else dd[k] for k in PN]
    if yder is not None:
        ders.append(yder)
    ders.append(dnd)
    dm = [ff.deriv_matrices(e, {k: d[k][m] for k in KEYS}) for d in ders]
    f = ff.fisher_trace(e, ct, dm, 0.5)
    f[3, 3] += 1.0 / 0.007**2
    if yder is not None and yp:
        f[6, 6] += 1.0 / yp**2
    return np.linalg.inv(f)
def sg(*a):
    return float(np.sqrt(cov(*a)[-1, -1]))
V = ("f.05", "q.05")
cf = {"f.05": DYF, "q.05": DYQ}
print("sanity: bbn_fid vs fid rel L2 (all l) %.3g" % rd(bf, fid, ell, 0))
print("HD lensed l<=12000, dN=0: sigma(dN)")
print("%-26s %8s %8s" % ("", "f.05", "q.05"))
r = [sg(dd["omega_b"], dn[v], None, 0) for v in V]
print("%-26s %8.4f %8.4f" % ("Y fixed (check)", r[0], r[1]))
for lab, yp in (("Y free, no prior", 0), ("Y free, prior 0.01", 0.01),
                ("Y free, prior 0.003", 0.003)):
    r = [sg(dd["omega_b"], dn[v], dd["yhe"], yp) for v in V]
    print("%-26s %8.4f %8.4f" % (lab, r[0], r[1]))
linob = comb([(1.0, dd["omega_b"]), (DYW, dd["yhe"])])
lnk = {v: comb([(1.0, dn[v]), (cf[v], dd["yhe"])]) for v in V}
r = [sg(linob, lnk[v], None, 0) for v in V]
print("%-26s %8.4f %8.4f" % ("BBN linear link", r[0], r[1]))
r = [sg(obb, dnb[v], None, 0) for v in V]
print("%-26s %8.4f %8.4f" % ("BBN direct CLASS runs", r[0], r[1]))
for v in V:
    print("dN deriv %s linked vs direct: all l %.3g, l>1000 %.3g" % (
        v, rd(lnk[v], dnb[v], ell, 0), rd(lnk[v], dnb[v], ell, 1000)))
print("omega_b deriv linked vs direct: all l %.3g, l>1000 %.3g" % (
    rd(linob, obb, ell, 0), rd(linob, obb, ell, 1000)))
c = cov(dd["omega_b"], dn["q.05"], dd["yhe"], 0)
print("free Y_He: sigma(YHe) %.4f, corr(YHe,dN) %.3f" % (
    np.sqrt(c[6, 6]), c[6, -1] / np.sqrt(c[6, 6] * c[-1, -1])))
