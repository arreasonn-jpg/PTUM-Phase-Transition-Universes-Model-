import json, os, sys, time
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq
from ptum_inflation_background import (background_rhs, compute_observables,
    find_initial_field, integrate_background, potential_fraction)

M_PL = 2.435e18   # GeV, reduced Planck mass (main.tex l.4598)
A_S = 2.1e-9      # ASSUMPTION: amplitude that fixes V0
NT = float(os.environ.get("NT", 80))
NSTAR = float(os.environ.get("NSTAR", 55))
KPIV = float(os.environ.get("KPIV", 0.05))   # ASSUMPTION, Mpc^-1
Q0 = float(os.environ.get("Q0", 500))
RTOL = float(os.environ.get("RTOL", 1e-10))
NK = int(os.environ.get("NK", 200))

def run(lam):
    t0 = time.time()
    xi, _ = find_initial_field(lam, n_target=NT)
    bg = integrate_background(xi, lam, dense_output=True, rtol=1e-11, atol=1e-13)
    n_end = float(bg.t_events[0][0]); Ns = n_end - NSTAR
    def bgq(N):
        x, X = bg.sol(N)
        XN = background_rhs(N, np.array([x, X]), lam)[1]
        H = np.sqrt(potential_fraction(float(x), lam) / (3.0 * (1.0 - X * X)))
        return [3.0 * X * X, 2.0 * XN / X, np.log(H)]
    kap = np.logspace(np.log10(float(os.environ.get("KMIN", 1e-4)) / KPIV), np.log10(float(os.environ.get("KMAX", 1.0)) / KPIV), NK)
    Nf = Ns + 12.0
    Nlo = Ns + np.log(kap[0] / Q0) - 1.0
    assert Nlo > 0.0, "background too short: increase NT"
    grid = np.linspace(Nlo, Nf, 20001)
    cs = CubicSpline(grid, np.array([bgq(N) for N in grid]))
    Hs = np.exp(cs(Ns)[2])
    lnP, frozen = [], 0.0
    for kp in kap:
        Ni = brentq(lambda N: kp * Hs * np.exp(Ns - N - cs(N)[2]) - Q0, Nlo, Nf)
        e1, e2, lH = cs(Ni); H = np.exp(lH)
        cc = 2.0 - e1 + 1.5 * e2
        Wk = Q0 * np.sqrt(1.0 - cc / Q0**2)
        a = np.exp(Ni - Ns); z = a * np.sqrt(2.0 * e1); k = kp * Hs
        u0 = 1.0 / (z * np.sqrt(2.0 * Wk * a * H))
        def rhs(N, y):
            f1, f2, lh = cs(N)
            q2 = (kp * Hs * np.exp(Ns - N - lh)) ** 2
            d = 3.0 - f1 + f2
            return [y[2], y[3], -d * y[2] - q2 * y[0], -d * y[3] - q2 * y[1]]
        s = solve_ivp(rhs, (Ni, Nf), [u0, 0.0, -(1 + e2 / 2) * u0, -Wk * u0],
                      method="DOP853", rtol=RTOL, atol=1e-13 * u0)
        assert s.success
        u, w, p, r = s.y[:, -1]
        lnP.append(np.log(k**3 / (2 * np.pi**2) * (u * u + w * w)))
        frozen = max(frozen, np.hypot(p, r) / np.hypot(u, w))
    lk, lnP = np.log(kap), np.array(lnP)
    c2, c1, c0 = np.polyfit(lk, lnP, 2)
    res = float(np.max(np.abs(lnP - np.polyval([c2, c1, c0], lk))))
    ns_hf = compute_observables(lam, n_target=NT, n_star=NSTAR)["n_s_hubble_flow_1st_order"]
    return dict(lam=lam, ns_fit=1 + c1, ns_hf=ns_hf, diff=1 + c1 - ns_hf, alpha=2 * c2,
                resid_max=res, V0_quarter_GeV=(A_S / np.exp(c0)) ** 0.25 * M_PL,
                frozen_max=float(frozen), settings=dict(NT=NT, NSTAR=NSTAR, KPIV=KPIV, Q0=Q0, RTOL=RTOL, NK=NK, KMIN=os.environ.get("KMIN", "1e-4"), KMAX=os.environ.get("KMAX", "1.0")), n_end=n_end, seconds=time.time() - t0)

if __name__ == "__main__":
    out = []
    for lam in [float(a) for a in sys.argv[1:]]:
        r = run(lam); out.append(r); print(json.dumps(r), flush=True)
    json.dump(out, open(os.environ.get("OUT", "ms_results.json"), "w"), indent=2)
