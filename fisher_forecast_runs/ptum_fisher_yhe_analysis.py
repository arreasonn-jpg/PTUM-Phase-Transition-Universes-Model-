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
def cov(var, yp):
    ell = fid["ell"]
    m = (ell >= 30) & (ell <= 5000)
    e = ell[m]
    cl = {k: fid[k][m] for k in KEYS}
    nt = ff.combined_noise(e, S4)
    ct = ff.total_matrices(e, cl, nt, 2.0 * nt)
    names = PN + (["yhe"] if yp is not None else [])
    ders = [dd[k] for k in names] + [dn[var]]
    dm = [ff.deriv_matrices(e, {k: d[k][m] for k in KEYS}) for d in ders]
    f = ff.fisher_trace(e, ct, dm, 0.4)
    f[3, 3] += 1.0 / 0.007**2
    if yp:
        f[6, 6] += 1.0 / yp**2
    return np.linalg.inv(f)
print("S4 base, fiducial dN=0: sigma(dN)")
print("%-24s %8s %8s" % ("", "f.05", "q.05"))
for lab, yp in (("Y_He fixed (check)", None), ("Y_He free, no prior", 0),
                ("Y_He prior 0.01", 0.01), ("Y_He prior 0.003", 0.003)):
    out = [np.sqrt(cov(v, yp)[-1, -1]) for v in ("f.05", "q.05")]
    print("%-24s %8.4f %8.4f" % (lab, out[0], out[1]))
c = cov("q.05", 0)
print("free Y_He: sigma(YHe) %.4f, corr(YHe,dN) %.3f" % (
    np.sqrt(c[6, 6]), c[6, -1] / np.sqrt(c[6, 6] * c[-1, -1])))
