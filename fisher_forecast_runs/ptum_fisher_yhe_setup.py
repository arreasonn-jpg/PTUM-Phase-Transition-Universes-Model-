import math
import os
import resource
import subprocess
import time
D = "/tmp/fr/s4"
H = 0.005
BASE = 0.2454
for tag, y in (("p", BASE + H), ("m", BASE - H)):
    rn = "yhe_" + tag
    ini = D + "/" + rn + ".ini"
    a_s = math.exp(3.044) * 1.0e-10
    lines = [
        "100*theta_s = 1.04110000",
        "omega_b = 0.02237000",
        "omega_cdm = 0.12000000",
        "A_s = %.10e" % a_s,
        "n_s = 0.96490000",
        "tau_reio = 0.05440000",
        "N_ur = 3.044",
        "YHe = %.6f" % y,
        "output = tCl,pCl,lCl",
        "lensing = yes",
        "l_max_scalars = 5000",
        "Delta_N_fluid = 0.000000",
        "root = " + D + "/" + rn + "_",
    ]
    open(ini, "w").write("\n".join(lines) + "\n")
    suffix = D + "/" + rn + "_00_cl_lensed.dat"
    if os.path.exists(suffix):
        print(rn, "skip", flush=True)
        continue
    t0 = time.time()
    lg = open(D + "/" + rn + ".log", "w")
    er = open(D + "/" + rn + ".err", "w")
    lim = 3400000 * 1024

    def limit():
        resource.setrlimit(resource.RLIMIT_AS, (lim, lim))

    r = subprocess.run(["./class", ini], cwd="/tmp/pc", stdout=lg,
                       stderr=er, preexec_fn=limit, timeout=900)
    print(rn, "rc", r.returncode, "file", os.path.exists(suffix),
          "%.1fs" % (time.time() - t0), flush=True)
