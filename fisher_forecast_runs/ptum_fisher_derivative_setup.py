import math
import os
import resource
import subprocess
import sys
import time

SETS = {
    "s4": (5000, "yes", "tCl,pCl,lCl"),
    "hd12": (12000, "yes", "tCl,pCl,lCl"),
    "hdl": (20000, "no", "tCl,pCl"),
}
FID = {
    "omega_b": 0.02237,
    "omega_cdm": 0.12,
    "theta": 1.0411,
    "tau": 0.0544,
    "n_s": 0.9649,
    "lnA": 3.044,
    "dn": 0.0,
}
STEP = {
    "omega_b": 0.0003,
    "omega_cdm": 0.002,
    "theta": 0.0005,
    "tau": 0.005,
    "n_s": 0.005,
    "lnA": 0.02,
}


def make_runs():
    out = {"fid": dict(FID)}
    for k, h in STEP.items():
        for sgn, tag in ((1, "p"), (-1, "m")):
            d = dict(FID)
            d[k] = FID[k] + sgn * h
            out[k + "_" + tag] = d
    for sgn, tag in ((1, "p2"), (-1, "m2")):
        d = dict(FID)
        d["n_s"] = FID["n_s"] + sgn * 2 * STEP["n_s"]
        out["n_s_" + tag] = d
    for v in (0.05, 0.1, 0.2):
        d = dict(FID)
        d["dn"] = v
        out["dn_" + str(v)] = d
    return out


def limit():
    lim = 3400000 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (lim, lim))


def main():
    name = sys.argv[1]
    lmax, lens, outp = SETS[name]
    D = "/tmp/fr/" + name
    os.makedirs(D, exist_ok=True)
    runs = make_runs()
    print(name, "runs", len(runs), flush=True)
    for rn, p in runs.items():
        ini = D + "/" + rn + ".ini"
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
            "output = " + outp,
            "lensing = " + lens,
            "l_max_scalars = %d" % lmax,
            "Delta_N_fluid = %.6f" % p["dn"],
            "root = " + D + "/" + rn + "_",
        ]
        open(ini, "w").write("\n".join(lines) + "\n")
        suffix = "_00_cl_lensed.dat" if lens == "yes" else "_00_cl.dat"
        if os.path.exists(D + "/" + rn + suffix):
            print(rn, "skip", flush=True)
            continue
        t0 = time.time()
        with open(D + "/" + rn + ".log", "w") as lg, open(D + "/" + rn + ".err", "w") as er:
            try:
                r = subprocess.run(
                    ["./class", ini], cwd="/tmp/pc", stdout=lg, stderr=er,
                    preexec_fn=limit, timeout=900,
                )
                rc = r.returncode
            except subprocess.TimeoutExpired:
                rc = -999
        ok = os.path.exists(D + "/" + rn + suffix)
        print(rn, "rc", rc, "file", ok, "%.1fs" % (time.time() - t0), flush=True)


main()
