import math
import os
import resource
import subprocess
import time
FID = {"omega_b": 0.02237, "omega_cdm": 0.12, "theta": 1.0411,
       "tau": 0.0544, "n_s": 0.9649, "lnA": 3.044, "dn": 0.0}
STEP = {"omega_b": 0.0003, "omega_cdm": 0.002, "theta": 0.0005,
        "tau": 0.005, "n_s": 0.005, "lnA": 0.02}
D = "/tmp/fr/hd14"
LMAX = 14000
def make_runs():
    out = {"fid": dict(FID)}
    for k, h in STEP.items():
        for sgn, tag in ((1, "p"), (-1, "m")):
            d = dict(FID)
            d[k] = FID[k] + sgn * h
            out[k + "_" + tag] = d
    for v in (0.05, 0.1, 0.2):
        d = dict(FID)
        d["dn"] = v
        out["dn_" + str(v)] = d
    return out
def limit():
    lim = 3400000 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (lim, lim))
os.makedirs(D, exist_ok=True)
runs = make_runs()
print("runs", len(runs), flush=True)
for rn, p in runs.items():
    a_s = math.exp(p["lnA"]) * 1.0e-10
    lines = [
        "100*theta_s = %.8f" % p["theta"],
        "omega_b = %.8f" % p["omega_b"],
        "omega_cdm = %.8f" % p["omega_cdm"],
        "A_s = %.10e" % a_s,
        "n_s = %.8f" % p["n_s"],
        "tau_reio = %.8f" % p["tau"],
        "N_ur = 3.044",
        "YHe = 0.2454",
        "output = tCl,pCl,lCl",
        "lensing = yes",
        "l_max_scalars = %d" % LMAX,
        "Delta_N_fluid = %.6f" % p["dn"],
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
    try:
        r = subprocess.run(["./class", ini], cwd="/tmp/pc", stdout=lg,
                           stderr=er, preexec_fn=limit, timeout=900)
        rc = r.returncode
    except subprocess.TimeoutExpired:
        rc = -999
    print(rn, "rc", rc, "file", os.path.exists(out),
          "%.1fs" % (time.time() - t0), flush=True)
