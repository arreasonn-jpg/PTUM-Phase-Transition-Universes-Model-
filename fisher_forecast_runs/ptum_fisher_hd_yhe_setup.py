import math
import os
import resource
import subprocess
import time
D = "/tmp/fr/hd12"
WB = 0.02237
H = 0.005
BASE = 0.2454
RUNS = {
    "yhe_p": (WB, 0.0, "%.6f" % (BASE + H)),
    "yhe_m": (WB, 0.0, "%.6f" % (BASE - H)),
    "bbn_fid": (WB, 0.0, "BBN"),
    "bbn_dn_0.05": (WB, 0.05, "BBN"),
    "bbn_dn_0.1": (WB, 0.1, "BBN"),
    "bbn_omega_b_p": (WB + 0.0003, 0.0, "BBN"),
    "bbn_omega_b_m": (WB - 0.0003, 0.0, "BBN"),
}
lim = 3400000 * 1024
def limit():
    resource.setrlimit(resource.RLIMIT_AS, (lim, lim))
for rn, (wb, dn, yhe) in RUNS.items():
    a_s = math.exp(3.044) * 1.0e-10
    lines = [
        "100*theta_s = 1.04110000",
        "omega_b = %.8f" % wb,
        "omega_cdm = 0.12000000",
        "A_s = %.10e" % a_s,
        "n_s = 0.96490000",
        "tau_reio = 0.05440000",
        "N_ur = 3.044",
        "YHe = " + yhe,
        "output = tCl,pCl,lCl",
        "lensing = yes",
        "l_max_scalars = 12000",
        "Delta_N_fluid = %.6f" % dn,
        "root = " + D + "/" + rn + "_",
    ]
    ini = D + "/" + rn + ".ini"
    open(ini, "w").write("\n".join(lines) + "\n")
    out = D + "/" + rn + "_00_cl_lensed.dat"
    if os.path.exists(out):
        print(rn, "skip", flush=True)
        continue
    t0 = time.time()
    lg = open(D + "/" + rn + ".log", "w")
    er = open(D + "/" + rn + ".err", "w")
    r = subprocess.run(["./class", ini], cwd="/tmp/pc", stdout=lg,
                       stderr=er, preexec_fn=limit, timeout=900)
    print(rn, "rc", r.returncode, "file", os.path.exists(out),
          "%.1fs" % (time.time() - t0), flush=True)
