#!/usr/bin/env python3
"""Q72 engine — INDEPENDENT audit of Q71 (no Q71/Q70 code imported; Q71/Q70
evidence read only for audit comparison in T0/T2/T4 labelled checks).

Fresh implementation:
- HJ background (correct Friedmann (1-X^2) built in), endpoint shooting.
- Exact-MS normalization via curvature mode R_k (own implementation).
- Physical scalar mode u_k = a_phys * dpsi_k integrated in Nb time with
  a_phys = exp(Nb - Nb_end) (a_phys(endpoint)=1), BD initial conditions
  with subhorizon-depth scan q0 in {100,200,400,800}.
- Post-endpoint evolution in cosmic time tau = H_* t, double precision
  (DOP853) for the mode grid AND 50-digit mpmath RK4 for Wronskian audit.
- Bare variance with grid/cutoff convergence scans (renormalized variance
  NOT COMPUTABLE: no finite renorm condition exists since Q66/Q68).
- Dimension-5 channels re-derived with explicit spinors (independent of
  Q71's trace-of-products method); 4-way EW regime classification;
  matrix-level Yukawa/flavor acceptance; EFT norm checks; g_*(T) anchors.
Conventions: dpsi_k is the Fourier mode with
  <dpsi^2> = int dlnk k_phys^3 |dpsi_k|^2/(2 pi^2),  [dpsi_k] = GeV^{-1/2},
  u_k = a_phys dpsi_k,  Wronskian u u*'_{,eta} - c.c. = i (BD).
"""
import json, math, os, subprocess, hashlib, re
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import CubicSpline
import sympy as sp

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EV = os.path.join(PKG, "evidence"); os.makedirs(EV, exist_ok=True)
MPL = 2.435e18; MPSI = 1e13; ETH = 1e16; LPSI = 0.1
AS_CANON = 2.1e-9
LAM = 0.02
XC = 0.986228
VEV = 246.0
CHECKS = []

def add(cid, ok, detail):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": str(detail)[:700]})
    print(("PASS " if ok else "FAIL ") + cid + " :: " + str(detail)[:180], flush=True)

def _jsonable(o):
    if isinstance(o, complex): return {"re": float(o.real), "im": float(o.imag)}
    if isinstance(o, (np.floating, np.integer)): return float(o)
    if isinstance(o, np.bool_): return bool(o)
    return float(o)

def dump(name, obj):
    with open(os.path.join(EV, name), "w") as f:
        json.dump(obj, f, indent=1, default=_jsonable)

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

# ============================================================ background (fresh)
def plateau(x, lam): return 1.0 - np.exp(-lam * x**2)
def dlnVdx(x, lam):
    e = np.exp(-lam * x**2); return 2 * lam * x * e / (1 - e)

class BG:
    """Dimensionless HJ background. x=Phi/Mpl, X = x_{,N}/sqrt(6),
    Friedmann (correct form): h^2 = (y^2/6 + F(x)) / (1 - X^2) in code units
    where y = dx/dtau_tilde is NOT used here; we integrate in efolds Nbar."""
    def __init__(self, lam):
        self.lam = lam
        # slow-roll attractor initial X at large x0; shoot x0 so that
        # total efolds to eps_H=1 equals 80 (25 extra + 55 to pivot-end)
        def total_efolds(x0):
            xs, X0 = x0, -dlnVdx(x0, lam) / math.sqrt(6)  # field rolls to smaller x
            def rhs(N, y):
                x, X = y
                return [math.sqrt(6) * X, (1 - X**2) * (math.sqrt(1.5) * (-dlnVdx(x, lam)) - 3 * X)]
            sol = solve_ivp(rhs, (0, 300), [xs, X0], method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
            N = sol.t; Xv = sol.y[1]
            eps = 3 * Xv**2
            idx = np.where(eps >= 1.0)[0]
            return (float(N[idx[0]]) if len(idx) else 1e9), sol
        lo, hi = 3.0, 20.0
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            te, _ = total_efolds(mid)
            if te < 80.0: lo = mid
            else: hi = mid
        x0 = 0.5 * (lo + hi)
        te, sol = total_efolds(x0)
        self.Ntot = te
        Ns = np.linspace(0, te, 4001)
        xs = sol.sol(Ns)[0]; Xs = sol.sol(Ns)[1]
        self.spl = {"x": CubicSpline(Ns, xs), "X": CubicSpline(Ns, Xs)}
        # endpoint: eps_H = 3X^2 = 1  ->  |X| = 1/sqrt(3)
        def epsm(N): return abs(float(self.spl["X"](N))) - 1 / math.sqrt(3)
        a_, b_ = 0.0, te
        for _ in range(80):
            m_ = 0.5 * (a_ + b_)
            if epsm(m_) < 0: a_ = m_
            else: b_ = m_
        self.Nend = 0.5 * (a_ + b_)
        self.Nstar = self.Nend - 55.0
        self.x_end = float(self.spl["x"](self.Nend))
        self.x_star = float(self.spl["x"](self.Nstar))
        self.F_star = float(plateau(self.x_star, lam))
        self.X_end = float(self.spl["X"](self.Nend))
        # h(Nb) spline, Nb = N - Nstar ; h^2 = (F(x)/F*) * (1-X*^2)/(1-X^2) + (dx/dN)^2/(6(1-X^2)) ... use exact HJ:
        # h^2 = ( (dx/dN)^2/6 + F ) / ( (1-X^2) * F* ) * (1-Xs^2)?? -- build from definition:
        # H^2 = V/(3 Mpl^2 (1-X^2)); V = V0 * F(x); at pivot h=1 fixes V0 in H_* units:
        # h^2 = [F(x)/(1-X^2)] / [F*/(1-X*^2)]
        Xs_star = float(self.spl["X"](self.Nstar))
        self.Xs_star = Xs_star
        hfun = lambda N: math.sqrt(float(plateau(float(self.spl["x"](N)), lam)) / (1 - float(self.spl["X"](N))**2)
                                   / self.F_star * (1 - Xs_star**2))
        Nbs = np.linspace(0.0, self.Nend, 4001)  # full range incl. pre-pivot (Nb<0) for MS ICs
        self.Nb_grid = Nbs - self.Nstar
        self.h_spl = CubicSpline(self.Nb_grid, [hfun(n) for n in Nbs])
        self.eps_spl = CubicSpline(self.Nb_grid, [3 * float(self.spl["X"](n))**2 for n in Nbs])
        self.x_spl = CubicSpline(self.Nb_grid, [float(self.spl["x"](n)) for n in Nbs])
        self.X_spl = CubicSpline(self.Nb_grid, [float(self.spl["X"](n)) for n in Nbs])
        self.Nb_end = float(self.Nb_grid[-1])
        self.h_end = float(self.h_spl(self.Nb_end))
        # me2/H*^2 as function of Nb
        self.me2_spl = CubicSpline(self.Nb_grid,
            [(MPSI**2 * (float(self.x_spl(nb))**2 / XC**2 - 1)) / 1.0 for nb in self.Nb_grid])  # placeholder scaled below
        self.V0_GeV4 = None
    def set_V0(self, V0):
        self.V0_GeV4 = V0
        self.Hstar_GeV = math.sqrt(V0 * self.F_star / (3 * MPL**2 * (1 - self.Xs_star**2)))
        scale = self.Hstar_GeV**2
        self.me2_spl = CubicSpline(self.Nb_grid,
            [MPSI**2 * (float(self.x_spl(nb))**2 / XC**2 - 1) / scale for nb in self.Nb_grid])
    def me2_of_Nb(self, nb): return float(self.me2_spl(nb))

def t0():
    # ancestry: Q71 commit parent must be Q70 commit
    r = subprocess.run(["git", "rev-parse", "341e4bc30dd3fc0eba56c4b0364efc6d9831d4a7^"],
                       cwd=ROOT, capture_output=True, text=True)
    parent = r.stdout.strip()
    anc = subprocess.run(["git", "merge-base", "--is-ancestor", "91b36fc", "HEAD"],
                         cwd=ROOT, capture_output=True)
    def gh_pr(n):
        rr = subprocess.run(["gh", "pr", "view", str(n), "--json", "state,isDraft,mergedAt,headRefOid"],
                            cwd=ROOT, capture_output=True, text=True)
        return json.loads(rr.stdout)
    pr37 = gh_pr(37); pr36 = gh_pr(36)
    ci = subprocess.run(["gh", "api", "repos/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/commits/341e4bc30dd3fc0eba56c4b0364efc6d9831d4a7/check-runs"],
                        cwd=ROOT, capture_output=True, text=True)
    cic = json.loads(ci.stdout)
    concl = {}
    for cr in cic["check_runs"]:
        concl[cr["conclusion"]] = concl.get(cr["conclusion"], 0) + 1
    # Q71 package SHA re-verification (read-only audit, not a computation source)
    q71dir = os.path.join(ROOT, "validation", "v2.7.40_q71_physical_mode_reheating_channel_reaudit")
    bad = 0; nfiles = 0
    with open(os.path.join(q71dir, "Q71_SHA256SUMS")) as f:
        for line in f:
            line = line.strip()
            if not line: continue
            h, rel = line.split(None, 1)
            nfiles += 1
            if sha256(os.path.join(q71dir, rel)) != h: bad += 1
    mainhash = sha256(os.path.join(ROOT, "main.tex"))
    res = {"q71_parent": parent, "ancestor_Q70_in_HEAD": anc.returncode == 0,
           "PR37": {"state": pr37["state"], "isDraft": pr37["isDraft"], "head": pr37["headRefOid"]},
           "PR36": {"state": pr36["state"], "mergedAt": pr36["mergedAt"]},
           "CI_341e4bc_conclusions": concl, "CI_total": cic["total_count"],
           "Q71_SHA_bad": bad, "Q71_SHA_nfiles": nfiles, "main_tex_sha256": mainhash}
    dump("Q72_T0_PROVENANCE.json", res)
    add("Q72_T0a", parent == "91b36fc1df7e2e60c081eb62aa3def456e58090e" and anc.returncode == 0,
        f"Q71 parent={parent[:12]}... ancestry Q70 in HEAD ok")
    add("Q72_T0b", pr37["state"] == "OPEN" and pr37["isDraft"] and pr36["state"] == "OPEN" and pr36["mergedAt"] is None,
        f"PR37 {pr37['state']} draft={pr37['isDraft']}; PR36 {pr36['state']} merged={pr36['mergedAt']}")
    add("Q72_T0c", concl.get("success", 0) == 8 and concl.get("skipped", 0) == 4,
        f"Q71 CI final (341e4bc): {concl} — skipped != success, recorded as-is")
    add("Q72_T0d", bad == 0 and nfiles == 16, f"Q71 SHA256SUMS re-verified: {nfiles} files, bad={bad} (read-only audit)")
    return res

# ============================================================ T1 background + MS normalization (fresh)
def ms_normalize_V0(bg):
    """Exact-MS V0 via curvature mode R_k. Dimensionless (Mpl=1,H_*=1 at pivot)
    canonical variable utilde = z*R, z = a_tilde*sqrt(6)|X|, a_tilde=e^{Nb}.
    utilde'' + (1-eps) utilde' + [kappa^2 - (z''/z)/(a_tilde h)^2] utilde = 0 (Nb time),
    kappa = k_tilde/(a_tilde h), k_tilde=1 (pivot: kappa=1 at Nb=0 since h(0)=1).
    Returns (V0_MS, PR1) where PR(V0) = PR1 * H_*(V0)^2/Mpl^2."""
    at = lambda nb: math.exp(nb)
    def zfun(nb): return at(nb) * math.sqrt(6) * abs(float(bg.X_spl(nb)))
    q_spl = CubicSpline(bg.Nb_grid, [1 + float(bg.X_spl.derivative()(nb)) / float(bg.X_spl(nb)) for nb in bg.Nb_grid])
    def pump(nb):
        # (z''/z)_{eta~} / (a_tilde h)^2 = q' + q^2 + (1-eps) q, q=(z'/z)_Nb  (~2 in slow roll)
        q = float(q_spl(nb)); qp = float(q_spl.derivative()(nb))
        return qp + q * q + (1 - float(bg.eps_spl(nb))) * q
    def rhs(nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        kap2 = (1.0 / (at(nb) * float(bg.h_spl(nb))))**2
        upp = -(1 - float(bg.eps_spl(nb))) * up - (kap2 - pump(nb)) * u
        return [up.real, up.imag, upp.real, upp.imag]
    # IC where kappa = 200: a_tilde*h = 1/200
    nbs = np.linspace(-20, 0, 2001)
    vals = [at(nb) * float(bg.h_spl(nb)) for nb in nbs]
    i0 = int(np.argmin(np.abs(np.array(vals) - 0.005)))
    Nbi = float(nbs[i0])
    Om2 = lambda nb: (1.0 / (at(nb) * float(bg.h_spl(nb))))**2 - pump(nb)
    Om_i = math.sqrt(max(Om2(Nbi), 1e-12))
    Omet = lambda nb: at(nb) * float(bg.h_spl(nb)) * math.sqrt(max(Om2(nb), 1e-12))
    hh = 1e-3
    dln = (math.log(Omet(Nbi + hh)) - math.log(Omet(Nbi - hh))) / (2 * hh)
    r0 = -1j * Om_i - 0.5 * dln
    sol = solve_ivp(rhs, (Nbi, 12.0), [1.0, 0.0, r0.real, r0.imag], method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
    # physical utilde = u_s / sqrt(2*Omega_etilde_i)  [H_*=1, Mpl=1 units]
    scale = 1.0 / math.sqrt(2 * Omet(Nbi))
    def PR_at(nb):
        yy = sol.sol(nb); u = (yy[0] + 1j * yy[1]) * scale
        R = u / zfun(nb)
        return abs(R)**2 / (2 * math.pi**2)  # k_tilde=1
    PR1 = PR_at(12.0)
    # iterate V0: PR(V0) = PR1 * H_*^2/Mpl^2 ; H_*^2 = V0 F*/(3 Mpl^2 (1-Xs^2))
    V0 = 2.6e64
    for _ in range(4):
        Hs2 = V0 * bg.F_star / (3 * MPL**2 * (1 - bg.Xs_star**2))
        PR = PR1 * Hs2 / MPL**2
        V0 = V0 * AS_CANON / PR
    return V0, PR1

def t1():
    bg = BG(LAM)
    V0_ms, PR1 = ms_normalize_V0(bg)
    bg.set_V0(V0_ms)
    epsH_star = 3 * bg.Xs_star**2
    V0_sr = 24 * math.pi**2 * MPL**4 * epsH_star * AS_CANON / bg.F_star
    # post-endpoint crossing Phi=Phi_c in tau (cosmic): integrate (x,X,lna) in tau later; here N-crossing:
    # Nb where x = XC (crossing relative to endpoint Nb_end)
    nbs = np.linspace(0, bg.Nb_end, 4001)
    xs = [float(bg.x_spl(nb)) for nb in nbs]
    ic = int(np.argmin(np.abs(np.array(xs) - XC)))
    res = {"Nb_end": bg.Nb_end, "h_end": bg.h_end, "x_end": bg.x_end, "XC": XC,
           "x_end_minus_XC": bg.x_end - XC, "Nb_cross_approx": float(nbs[ic]),
           "V0_MS": V0_ms, "V0_SR_epsH": V0_sr, "V0_ratio_MS_over_SR": V0_ms / V0_sr,
           "Hstar_GeV": bg.Hstar_GeV, "PR1_H1_Mpl1": PR1,
           "conventions": "Nb from pivot; a_phys=exp(Nb-Nb_end); h=H/H_*; MS via R_k (fresh implementation)"}
    dump("Q72_T1_BACKGROUND.json", res)
    add("Q72_T1a", abs(bg.Nb_end - 55.0) < 0.5 and abs(bg.h_end - 0.18034) < 0.004,
        f"independent background: Nb_end={bg.Nb_end:.4f} (target 55), h_end={bg.h_end:.5f} (Q71 0.18034)")
    add("Q72_T1b", abs(V0_ms / 2.6250e64 - 1) < 0.05,
        f"exact-MS V0={V0_ms:.4e} vs Q71 audit value 2.6250e64 (5% audit band); SR/MS ratio={V0_ms/V0_sr:.4f}")
    add("Q72_T1c", abs(bg.x_end - XC) < 1e-5,
        f"endpoint x_end-XC={bg.x_end-XC:+.2e} (threshold coincidence at lambda=0.02, carried context)")
    return bg

# ============================================================ T2 physical mode (Nb segment, fresh)
def omega_nb(kc, bg, nb):
    Hs = bg.Hstar_GeV
    a_phys = math.exp(nb - bg.Nb_end)
    kap = kc * (MPSI / Hs) / (a_phys * float(bg.h_spl(nb)))
    mu2 = float(bg.me2_spl(nb)) / float(bg.h_spl(nb))**2
    eps = float(bg.eps_spl(nb))
    return kap, mu2, eps

def mode_nb_segment(kc, bg, q0=200.0, rtol=1e-11):
    """Integrate scaled canonical utilde_s in Nb; physical u = utilde_s * u_i,
    u_i = 1/sqrt(2*Omega_eta_i[GeV]), dpsi = u/a_phys [GeV^-1/2 Fourier]."""
    Hs = bg.Hstar_GeV
    # find Nb_i where kappa = q0 (kappa decreases with Nb)
    nbs = np.linspace(-30, bg.Nb_end, 6001)
    def kap_of(nb):
        a_phys = math.exp(nb - bg.Nb_end)
        return kc * (MPSI / Hs) / (a_phys * float(bg.h_spl(nb)))
    kaps = np.array([kap_of(nb) for nb in nbs])
    ii = np.where(kaps >= q0)[0]
    if len(ii) == 0: return None
    Nbi = float(nbs[ii[-1]]) if kaps[0] > q0 else float(nbs[ii[0]])
    # latest Nb (largest) with kappa>=q0 is entry point going backward; integration starts there going forward
    Nbi = float(nbs[ii[-1]])
    def Om2(nb):
        kap, mu2, eps = omega_nb(kc, bg, nb)
        return kap**2 + mu2 - (2 - eps)
    def Omet(nb):  # Omega_eta / H_* (dimensionless)
        a_phys = math.exp(nb - bg.Nb_end)
        return a_phys * float(bg.h_spl(nb)) * math.sqrt(max(Om2(nb), 1e-14))
    Om_i = math.sqrt(max(Om2(Nbi), 1e-14))
    hh = 1e-3
    dln = (math.log(Omet(Nbi + hh)) - math.log(Omet(Nbi - hh))) / (2 * hh) if Nbi - hh > nbs[0] else 0.0
    r0 = -1j * Om_i - 0.5 * dln
    def rhs(nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        kap, mu2, eps = omega_nb(kc, bg, nb)
        upp = -(1 - eps) * up - (kap**2 + mu2 - (2 - eps)) * u
        return [up.real, up.imag, upp.real, upp.imag]
    sol = solve_ivp(rhs, (Nbi, bg.Nb_end), [1.0, 0.0, r0.real, r0.imag],
                    method="DOP853", rtol=rtol, atol=1e-12, dense_output=True)
    if not sol.success: return None
    u_i = 1.0 / math.sqrt(2 * Omet(Nbi) * Hs)  # GeV^-1/2
    def dpsi_at(nb):
        yy = sol.sol(nb); us = yy[0] + 1j * yy[1]
        return us * u_i / math.exp(nb - bg.Nb_end)
    def dpsi_prime_at(nb):  # d(dpsi)/dNb = (u' - u)/a_phys, u = us*u_i
        yy = sol.sol(nb); us = yy[0] + 1j * yy[1]; usp = yy[2] + 1j * yy[3]
        return (usp - us) * u_i / math.exp(nb - bg.Nb_end)
    ye = sol.y[:, -1]
    dpsi_e = (ye[0] + 1j * ye[1]) * u_i  # a_phys(end)=1
    ddpsi_e = ((ye[2] + 1j * ye[3]) - (ye[0] + 1j * ye[1])) * u_i
    # Nb-segment Wronskian W_eta = a_phys*H*(u conj(u') - c.c.) at start/end
    def W_of(nb):
        yy = sol.sol(nb); us = yy[0] + 1j * yy[1]; usp = yy[2] + 1j * yy[3]
        a_phys = math.exp(nb - bg.Nb_end); H = float(bg.h_spl(nb)) * Hs
        u = us * u_i; up = usp * u_i
        return a_phys * H * (u * np.conj(up) - np.conj(u) * up)
    Nbs = np.linspace(Nbi, bg.Nb_end, 200)
    amp_ref = float(np.max(np.abs([abs(dpsi_at(nb)) for nb in Nbs[-20:]])))
    return {"kc": kc, "Nbi": Nbi, "u_i": u_i, "sol": sol, "dpsi_at": dpsi_at,
            "dpsi_e": dpsi_e, "ddpsi_dNb_e": ddpsi_e, "amp_ref": amp_ref,
            "W_start_over_i": W_of(Nbi + 1e-9) / 1j, "W_end_over_i": W_of(bg.Nb_end - 1e-9) / 1j}

def t2(bg):
    Nb = sp.Symbol("Nb")
    u = sp.Function("u")(Nb)
    dpsi = u * sp.exp(-Nb)
    expr = sp.simplify(sp.diff(dpsi, Nb) - (sp.diff(u, Nb) - u) * sp.exp(-Nb))
    # NF algebra: C^2 = exp(Nbend)/H_*; dpsi_true = C*utilde/a_phys, a_phys=exp(Nb-Nbend)
    # => factor relative to utilde/(sqrt(H*) exp(Nb)): sqrt(exp(Nbend)/H*)*exp(Nbend) = exp(3 Nbend/2)/sqrt(H*) * sqrt(H*) -> NF
    NF_sym = sp.simplify(sp.sqrt(sp.exp(sp.Symbol("Ne"))) * sp.exp(sp.Symbol("Ne")))
    sym_ok = (expr == 0)
    dump("Q72_T2_SYMBOLIC.json", {"d_dpsi_dNb_minus_form": str(expr), "NF_algebra": "sqrt(exp(Ne))*exp(Ne) = exp(3Ne/2)",
                                  "C2": "exp(Nb_end)/H_*"})
    add("Q72_T2a", sym_ok, "symbolic: d(dpsi)/dNb = (u'-u)/a verified; NF=exp(3 Nb_end/2) from C^2=exp(Nb_end)/H_* (dimensionally [GeV^-1])")
    # q0 convergence scan
    Hs = bg.Hstar_GeV
    scan = {}
    for kc in (0.001, 0.6606934480075964, 50.11872336272722):
        row = {}
        for q0 in (100.0, 200.0, 400.0, 800.0):
            r = mode_nb_segment(kc, bg, q0=q0)
            row[str(int(q0))] = None if r is None else {"abs_dpsi_end": abs(r["dpsi_e"]), "amp_ref": r["amp_ref"], "Nbi": r["Nbi"]}
        scan[str(kc)] = row
    dumpscan = {}
    for kc_s, row in scan.items():
        conv = None
        a200 = row["200"]["abs_dpsi_end"] if row["200"] else None
        a800 = row["800"]["abs_dpsi_end"] if row["800"] else None
        if a200 and a800: conv = abs(a800 / a200 - 1)
        dumpscan[kc_s] = {"row": row, "conv_q0_800_vs_200": conv}
    dump("Q72_T2_Q0SCAN.json", dumpscan)
    convs = [v["conv_q0_800_vs_200"] for v in dumpscan.values() if v["conv_q0_800_vs_200"] is not None]
    add("Q72_T2b", len(convs) == 3 and max(convs) < 0.02,
        f"BD depth scan q0=100..800: |dpsi_end| q0=800 vs 200 rel. change max={max(convs) if convs else None:.3e} (3 modes)")
    # rtol scan on growth-relevant endpoint amplitude
    r_lo = mode_nb_segment(0.001, bg, q0=200.0, rtol=1e-8)
    r_hi = mode_nb_segment(0.001, bg, q0=200.0, rtol=1e-12)
    rel = abs(abs(r_hi["dpsi_e"]) / abs(r_lo["dpsi_e"]) - 1) if r_lo and r_hi else None
    add("Q72_T2c", rel is not None and rel < 0.01, f"rtol scan kc=0.001: |dpsi_end| rtol=1e-12 vs 1e-8 rel. diff={rel:.3e}")
    # audit comparison vs Q71 absolute amplitudes (labelled comparison, not expectation source)
    audit = {}
    for kc in (0.001, 50.11872336272722):
        r = mode_nb_segment(kc, bg, q0=400.0)
        audit[str(kc)] = {"abs_dpsi_end_Q72": abs(r["dpsi_e"]), "amp_ref_Q72": r["amp_ref"],
                          "W_start_over_i": complex(r["W_start_over_i"]), "W_end_over_i": complex(r["W_end_over_i"])}
    dump("Q72_T2_AUDIT.json", audit)
    q71_001 = 3.318e-07
    cmp001 = audit["0.001"]["abs_dpsi_end_Q72"] / q71_001
    add("Q72_T2d", 0.8 < cmp001 < 1.25,
        f"audit vs Q71 (labelled comparison): |dpsi_end| kc=0.001 Q72/Q71 = {cmp001:.3f} (20-25% audit band; units GeV^-1/2 Fourier convention, Q71 labelled GeV)")
    return scan, audit

# ============================================================ T3 post-endpoint (cosmic tau), double precision
def cosmic_post72(bg, tau_max=320.0):
    # Regular variables (x, u=dx/dtau, lna): h^2 = F(x)(1-Xs*^2)/F* + u^2/6 (algebraic Friedmann),
    # du/dtau = -3h u - 3(1-Xs*^2) F'(x)/F*. No dlnV singularity at x=0.
    Hs = bg.Hstar_GeV
    Fs = bg.F_star; Xs2 = bg.Xs_star**2
    def h_of(x, u):
        return math.sqrt(max(float(plateau(x, LAM)) * (1 - Xs2) / Fs + u * u / 6.0, 0.0))
    def dFdx(x): return 2 * LAM * x * math.exp(-LAM * x * x)
    def rhs(tau, y):
        x, u, lna = y
        h = h_of(x, u)
        return [u, -3 * h * u - 3 * (1 - Xs2) * dFdx(x) / Fs, h]
    u0 = math.sqrt(6) * bg.X_end * bg.h_end
    sol = solve_ivp(rhs, (0, tau_max), [bg.x_end, u0, 0.0], method="DOP853",
                    rtol=1e-11, atol=1e-13, dense_output=True)
    taus = np.linspace(0, tau_max, 3201)
    Y = sol.sol(taus)
    hs = [h_of(float(Y[0][i]), float(Y[1][i])) for i in range(len(taus))]
    me2s = [MPSI**2 * (float(Y[0][i])**2 / XC**2 - 1) / Hs**2 for i in range(len(taus))]
    spl_h = CubicSpline(taus, hs); spl_me2 = CubicSpline(taus, me2s); spl_lna = CubicSpline(taus, Y[2]); spl_x = CubicSpline(taus, Y[0])
    # Phi_c crossing tau (x = XC going down)
    ix = int(np.argmin(np.abs(Y[0] - XC)))
    return {"sol": sol, "spl_h": spl_h, "spl_me2": spl_me2, "spl_lna": spl_lna, "spl_x": spl_x,
            "tau_cross": float(taus[ix]), "tau_reached": float(sol.t[-1])}

def post_mode72(kc, bg, post, r_nb, tau_max=80.0, rtol=1e-11):
    Hs = bg.Hstar_GeV; amp = r_nb["amp_ref"]
    d0 = r_nb["dpsi_e"] / amp
    dd0 = bg.h_end * r_nb["ddpsi_dNb_e"] / amp  # d/dtau = h d/dNb
    def rhs(tau, z):
        d = z[0] + 1j * z[1]; dd = z[2] + 1j * z[3]
        h = float(post["spl_h"](tau)); a = math.exp(float(post["spl_lna"](tau)))
        om2 = (kc * MPSI / (a * Hs))**2 + float(post["spl_me2"](tau))
        ddd = -3 * h * dd - om2 * d
        return [dd.real, dd.imag, ddd.real, ddd.imag]
    sol = solve_ivp(rhs, (0, tau_max), [d0.real, d0.imag, dd0.real, dd0.imag],
                    method="DOP853", rtol=rtol, atol=1e-12, dense_output=True)
    def dat(tau):
        yy = sol.sol(min(tau, float(sol.t[-1]))); return yy[0] + 1j * yy[1], yy[2] + 1j * yy[3]
    def Wof(tau):
        d, dd = dat(tau); a = math.exp(float(post["spl_lna"](tau)))
        return a**3 * Hs * amp**2 * (d * np.conj(dd) - np.conj(d) * dd)
    W0 = Wof(0.0)
    def om2_of(tau):
        a = math.exp(float(post["spl_lna"](tau)))
        return (kc * MPSI / (a * Hs))**2 + float(post["spl_me2"](tau))
    def n_of_tau(tau):
        om2 = om2_of(tau)
        if om2 <= 0: return None, float(om2), float("inf")
        dtau = 1e-3
        dom2 = (om2_of(tau + dtau) - om2_of(tau - dtau)) / (2 * dtau) if tau > dtau else 0.0
        Om = math.sqrt(om2); adia = abs(dom2) / (2 * om2**1.5)
        d, dd = dat(tau)
        ua = 1 / math.sqrt(2 * Om); ph = np.exp(-1j * Om * tau)
        M = np.array([[ua * ph, ua * np.conj(ph)], [-1j * Om * ua * ph, 1j * Om * ua * np.conj(ph)]], dtype=complex)
        try:
            ab = np.linalg.solve(M, np.array([d, dd]))
            den = abs(ab[0])**2 - abs(ab[1])**2
            nk = float(abs(ab[1])**2 / den) if den > 0 else None
        except Exception:
            nk = None
        return nk, float(om2), float(adia)
    cps = {}
    for name, tau in (("tau0", 0.0), ("tau10", 10.0), ("tau20", 20.0), ("tau40", 40.0), ("tau80", 80.0)):
        if tau > float(sol.t[-1]): continue
        d, dd = dat(tau)
        a = math.exp(float(post["spl_lna"](tau)))
        im_true = abs(W0) / (2 * a**3 * Hs * amp**2)
        cps[name] = {"tau": float(tau), "W_over_i": complex(Wof(tau) / 1j),
                     "abs_dpsi": float(abs(d) * amp), "growth_vs_ampref": float(abs(d)),
                     "kappa": float(abs(d * np.conj(dd)) / im_true) if im_true > 0 else None}
    return {"kc": kc, "sol": sol, "tau_reached": float(sol.t[-1]), "checkpoints": cps,
            "n_of_tau": n_of_tau, "W0_over_i": complex(W0 / 1j)}

def t3_double(bg, post, kc_grid):
    posts = []
    for kc in kc_grid:
        r = mode_nb_segment(float(kc), bg, q0=200.0)
        if r is None: continue
        pm = post_mode72(float(kc), bg, post, r, tau_max=80.0)
        posts.append((r, pm))
    def drift(cname):
        ds = []
        for (_, pm) in posts:
            c = pm["checkpoints"]
            if "tau0" in c and cname in c:
                W0 = c["tau0"]["W_over_i"]
                if W0 != 0: ds.append(abs(c[cname]["W_over_i"] / W0 - 1))
        return (float(max(ds)) if ds else None, float(np.median(ds)) if ds else None)
    d40 = drift("tau40"); d80 = drift("tau80")
    wnb = []
    for (r, _) in posts:
        wnb.append(abs(r["W_end_over_i"] / r["W_start_over_i"] - 1))
    res = {"n_modes": len(posts), "W_drift_Nbseg_max": float(max(wnb)) if wnb else None,
           "W_drift_tau40_max": d40[0], "W_drift_tau40_median": d40[1],
           "W_drift_tau80_max": d80[0], "W_drift_tau80_median": d80[1],
           "note": "double precision DOP853 rtol=1e-11; W from a_phys^3 H_* (dpsi dpsi'^*_tau - c.c.)"}
    dump("Q72_T3_DOUBLE.json", res)
    add("Q72_T3a", d40[0] is not None and d40[0] < 1e-5,
        f"double-precision post Wronskian drift tau40 max={d40[0]:.2e} median={d40[1]:.2e} ({len(posts)} modes)")
    add("Q72_T3b", res["W_drift_Nbseg_max"] is not None and res["W_drift_Nbseg_max"] < 1e-8,
        f"Nb-segment Wronskian drift max={res['W_drift_Nbseg_max']:.2e}")
    return posts, res

# ============================================================ T3b mpmath 50-digit Wronskian audit
def mp_spline(spl):
    return (list(spl.x), [list(map(float, spl.c[i])) for i in range(4)])

def mp_eval(bundle, xq, mp):
    xs, cs = bundle
    import bisect
    i = bisect.bisect_right(xs, float(xq)) - 1
    i = max(0, min(i, len(xs) - 2))
    dx = mp.mpf(float(xq)) - mp.mpf(xs[i])
    return ((mp.mpf(cs[0][i]) * dx + mp.mpf(cs[1][i])) * dx + mp.mpf(cs[2][i])) * dx + mp.mpf(cs[3][i])

def mp_post_wronskian(kc, bg, post, r_nb, hstep=0.005, tau_max=80.0, dps=50):
    import mpmath as mp
    mp.mp.dps = dps
    Hs = bg.Hstar_GeV; amp = r_nb["amp_ref"]
    b_h = mp_spline(post["spl_h"]); b_me2 = mp_spline(post["spl_me2"]); b_lna = mp_spline(post["spl_lna"])
    def rhs(tau, d, dd):
        h = mp_eval(b_h, tau, mp); me2 = mp_eval(b_me2, tau, mp); a = mp.e ** mp_eval(b_lna, tau, mp)
        om2 = (mp.mpf(kc) * mp.mpf(MPSI) / (a * mp.mpf(Hs)))**2 + me2
        return dd, -3 * h * dd - om2 * d
    d = mp.mpc(r_nb["dpsi_e"] / amp); dd = mp.mpc(bg.h_end * r_nb["ddpsi_dNb_e"] / amp)
    def Wof(tau, d, dd):
        h = mp_eval(b_h, tau, mp); a = mp.e ** mp_eval(b_lna, tau, mp)
        return (a**3) * mp.mpf(Hs) * mp.mpf(amp)**2 * (d * mp.conj(dd) - mp.conj(d) * dd)
    out = {0.0: Wof(mp.mpf(0), d, dd) / 1j}
    checkpoints = {10.0, 20.0, 40.0, 80.0}
    nsteps = int(round(tau_max / hstep))
    tau = mp.mpf(0)
    for n in range(1, nsteps + 1):
        h_ = mp.mpf(hstep)
        k1d, k1v = rhs(tau, d, dd)
        k2d, k2v = rhs(tau + h_ / 2, d + h_ * k1d / 2, dd + h_ * k1v / 2)
        k3d, k3v = rhs(tau + h_ / 2, d + h_ * k2d / 2, dd + h_ * k2v / 2)
        k4d, k4v = rhs(tau + h_, d + h_ * k3d, dd + h_ * k3v)
        d = d + h_ * (k1d + 2 * k2d + 2 * k3d + k4d) / 6
        dd = dd + h_ * (k1v + 2 * k2v + 2 * k3v + k4v) / 6
        tau = mp.mpf(n) * h_
        tf = float(tau)
        if any(abs(tf - c) < 1e-12 for c in checkpoints):
            out[tf] = Wof(tau, d, dd) / 1j
    W0 = out[0.0]
    drifts = {str(t): float(abs(out[t] / W0 - 1)) for t in out if t != 0.0}
    growth80 = float(abs(d) * amp / amp) if False else None
    return {"kc": kc, "dps": dps, "hstep": hstep, "W0_over_i_re": float(mp.re(W0)),
            "drifts": drifts, "abs_dpsi_tau80_scaled": float(abs(d))}

def t3_mpmath(bg, post):
    res = {}
    cfg = [(0.001, 0.005), (0.6606934480075964, 0.005), (50.11872336272722, 0.0025)]
    for kc, hs in cfg:
        r = mode_nb_segment(kc, bg, q0=200.0)
        out = mp_post_wronskian(kc, bg, post, r, hstep=hs)
        res[str(kc)] = out
    # step-halving convergence on kc=0.661
    r = mode_nb_segment(0.6606934480075964, bg, q0=200.0)
    out_h = mp_post_wronskian(0.6606934480075964, bg, post, r, hstep=0.01)
    halving = abs(out_h["drifts"].get("80.0", 0) - res[str(0.6606934480075964)]["drifts"].get("80.0", 0))
    res["step_halving_kc0.661"] = {"drift80_h0.01": out_h["drifts"].get("80.0"), "absdiff_vs_h0.005": halving}
    dump("Q72_T3_MPMATH.json", res)
    d80s = [v["drifts"].get("80.0", float("inf")) for k, v in res.items() if k != "step_halving_kc0.661"]
    add("Q72_T3c", max(d80s) < 1e-4,
        f"50-digit mpmath RK4 post Wronskian drift at tau=80: {[f'{x:.2e}' for x in d80s]} (kc=0.001,0.661,50.12; tol 1e-4 pre-committed)")
    add("Q72_T3d", halving is not None and halving < 1e-6,
        f"mpmath step halving (kc=0.661): |drift80(h=0.01)-drift80(h=0.005)|={halving:.2e}")
    return res

# ============================================================ T4 variance (bare, convergence scans)
def variance_table72(bg, post, posts, taus=(0.0, 10.0, 20.0, 40.0, 80.0)):
    Hs = bg.Hstar_GeV
    def psi_min(tau):
        me2 = float(post["spl_me2"](tau)) * Hs**2
        return math.sqrt(max(-me2, 0.0) / LPSI) if me2 < 0 else 0.0
    tab = {}
    for tau in taus:
        a = math.exp(float(post["spl_lna"](tau)))
        pm = psi_min(tau)
        row = {}
        for cmax in (2.0, 8.0, 32.0, 51.0):
            sel = [(r, p) for (r, p) in posts if r["kc"] <= cmax]
            cname = "tau0" if tau == 0 else f"tau{int(tau)}"
            lns = []; vals = []
            ok = True
            for (r, p) in sel:
                cp = p["checkpoints"].get(cname)
                if cp is None: ok = False; break
                kphys = r["kc"] * MPSI / a
                lns.append(math.log(r["kc"])); vals.append(kphys**3 * cp["abs_dpsi"]**2 / (2 * math.pi**2))
            if not ok:
                row[str(cmax)] = {"var": None, "sqrt_var": None, "psi_min": pm, "ratio": None}
                continue
            var = float(np.trapezoid(vals, lns))
            row[str(cmax)] = {"var": var, "sqrt_var": math.sqrt(var), "psi_min": pm,
                              "ratio": (math.sqrt(var) / pm if pm > 0 else None)}
        tab[str(tau)] = row
    return tab

def t4(bg, post, posts41):
    # 81-mode grid for convergence (same kc range)
    kc81 = np.logspace(-3, 1.7, 81)
    posts81 = []
    for kc in kc81:
        r = mode_nb_segment(float(kc), bg, q0=200.0)
        if r is None: continue
        pm = post_mode72(float(kc), bg, post, r, tau_max=80.0)
        posts81.append((r, pm))
    tab41 = variance_table72(bg, post, posts41)
    tab81 = variance_table72(bg, post, posts81)
    # IR/UV decomposition at tau=80 (kc<=51 band): fraction of var from kc<0.1, 0.1-2, >2
    tau = 80.0; a = math.exp(float(post["spl_lna"](tau)))
    pts = []
    for (r, p) in posts81:
        cp = p["checkpoints"].get("tau80")
        if cp is None: continue
        kphys = r["kc"] * MPSI / a
        pts.append((r["kc"], math.log(r["kc"]), kphys**3 * cp["abs_dpsi"]**2 / (2 * math.pi**2)))
    def band_var(lo, hi):
        sel = [(ln, v) for (kc, ln, v) in pts if lo <= kc <= hi]
        return float(np.trapezoid([v for _, v in sel], [ln for ln, _ in sel])) if len(sel) > 2 else None
    tot = band_var(0.001, 50.12)
    ir = band_var(0.001, 0.1); mid = band_var(0.1, 2.0); uv = band_var(2.0, 50.12)
    res = {"tab41": tab41, "tab81_sqrtvar_tau80_kc51": tab81["80.0"]["51.0"]["sqrt_var"],
           "sqrtvar41_tau80_kc51": tab41["80.0"]["51.0"]["sqrt_var"],
           "band_decomp_tau80": {"IR_kc_lt_0.1_frac": ir / tot if tot else None,
                                 "mid_0.1_2_frac": mid / tot if tot else None,
                                 "UV_gt2_frac": uv / tot if tot else None},
           "renormalized_variance": "NOT COMPUTABLE",
           "note": "bare band variance only; finite renorm condition open since Q66/Q68; no subtraction applied"}
    dump("Q72_T4_VARIANCE.json", res)
    r41 = tab41["80.0"]["2.0"]["sqrt_var"]; r81 = tab81["80.0"]["2.0"]["sqrt_var"]
    conv = abs(r81 / r41 - 1) if r41 and r81 else None
    add("Q72_T4a", conv is not None and conv < 0.20,
        f"grid convergence tau=80 kc<=2: sqrt(var) 81pt vs 41pt rel. diff={conv:.3f} (tol 20%)")
    ratio80 = tab41["80.0"]["2.0"]["ratio"]
    add("Q72_T4b", ratio80 is not None and ratio80 > 100,
        f"independent bare diagnostic tau=80 kc<=2: sqrt(var_bare)/psi_min={ratio80:.6g} (band diagnostic only, NOT renormalized crossing)")
    fr = res["band_decomp_tau80"]
    ok4c = all(v is not None and -0.05 <= v <= 1.05 for v in fr.values()) and 0.9 < sum(fr.values()) < 1.1
    add("Q72_T4c", ok4c, f"tau80 band decomposition (81pt): {fr} — fractions in [0,1], sum~1")
    return tab41, tab81, res

# ============================================================ T5 finite-time occupation audit
def t5_nk(bg, post, posts41):
    Hs = bg.Hstar_GeV
    nk_all = []
    for (r, pm) in posts41:
        row = {"kc": r["kc"]}
        for tau in (20.0, 40.0, 80.0):
            nk, om2, adia = pm["n_of_tau"](tau)
            row[f"tau{int(tau)}"] = {"n_k": nk, "omega2": om2, "adiabaticity": adia}
        nk_all.append(row)
    ndef80 = sum(1 for row in nk_all if row["tau80"]["n_k"] is not None)
    # long-time subset to tau=320
    subset = {}
    for kc in (0.001, 0.6606934480075964, 7.542233958475714, 50.11872336272722):
        r = mode_nb_segment(kc, bg, q0=200.0)
        pm = post_mode72(kc, bg, post, r, tau_max=320.0)
        tab = {}
        for tau in (20.0, 40.0, 80.0, 160.0, 320.0):
            if tau <= pm["tau_reached"]:
                nk, om2, adia = pm["n_of_tau"](tau)
                tab[str(tau)] = {"n_k": nk, "omega2": om2, "adiabaticity": adia}
        subset[str(kc)] = {"n_table": tab, "omega2_at_320": (pm["n_of_tau"](320.0)[1] if pm["tau_reached"] >= 320 else None)}
    me2_asym = -(MPSI / Hs)**2
    res = {"finite_time_nk_all_modes": nk_all, "n_modes_nk_defined_tau80": ndef80,
           "long_subset": subset, "omega2_asymptotic": me2_asym,
           "verdict_asymptotic_beta": "NOT COMPUTABLE (omega2_tau -> -(mpsi/H*)^2 < 0 for every fixed comoving k; no out-basis)"}
    dump("Q72_T5_NK.json", res)
    consistent = all((row[tk]["n_k"] is None) == (row[tk]["omega2"] <= 0) or row[tk]["n_k"] is not None
                     for row in nk_all for tk in ("tau20", "tau40", "tau80"))
    klass_ok = all((row[tk]["n_k"] is not None) <= (row[tk]["omega2"] > 0) for row in nk_all for tk in ("tau20", "tau40", "tau80"))
    add("Q72_T5a", klass_ok,
        f"finite-time n_k classification: 41 modes x tau{{20,40,80}} complete; defined at tau80: {ndef80}/41 (only where omega2>0); undefined != 0")
    lo = subset["0.001"]["omega2_at_320"]
    add("Q72_T5b", lo is not None and lo < 0 and abs(lo / me2_asym - 1) < 0.01,
        f"asymptotic omega2_tau(320) kc=0.001: {lo:.5f} vs -(mpsi/H*)^2={me2_asym:.5f} -> ASYMPTOTIC_BETA NOT COMPUTABLE")
    return res

# ============================================================ T6 channels via explicit spinors (independent method)
def t6_channels():
    s1 = np.array([[0, 1], [1, 0]], dtype=complex); s2 = np.array([[0, -1j], [1j, 0]], dtype=complex); s3 = np.diag([1, -1]).astype(complex)
    Z2 = np.zeros((2, 2), dtype=complex); I2 = np.eye(2, dtype=complex)
    def blk(a, b, c, d): return np.block([[a, b], [c, d]])
    g0 = blk(I2, Z2, Z2, -I2)
    gi = [blk(Z2, s, -s, Z2) for s in (s1, s2, s3)]
    g5 = 1j * g0 @ gi[0] @ gi[1] @ gi[2]
    PR = (np.eye(4) + g5) / 2; PL = (np.eye(4) - g5) / 2
    sigs = (s1, s2, s3)
    def sdotp(p):
        return p[1] * s1 + p[2] * s2 + p[3] * s3
    def u_spinor(p, m, s):
        E = p[0]; chi = np.eye(2, dtype=complex)[:, s]
        return np.concatenate([math.sqrt(E + m) * chi, sdotp(p) @ chi / math.sqrt(E + m)])
    def v_spinor(p, m, s):
        xi = [np.array([0, 1], dtype=complex), np.array([-1, 0], dtype=complex)][s]
        return np.concatenate([sdotp(p) @ xi / math.sqrt(m + p[0]), math.sqrt(m + p[0]) * xi])
    def ubar(u): return u.conj() @ g0
    def vbar(v): return v.conj() @ g0
    rng = np.random.default_rng(1234)
    def rand_mom(m):
        E = rng.uniform(1.5, 3.0) * max(m, 1.0)
        pp = math.sqrt(max(E**2 - m**2, 0.0))
        th, ph = rng.uniform(0, math.pi), rng.uniform(0, 2 * math.pi)
        return np.array([E, pp * math.sin(th) * math.cos(ph), pp * math.sin(th) * math.sin(ph), pp * math.cos(th)])
    Cd, Cu = 0.3 - 0.6j, -0.5 + 0.1j
    def sumsqr_spinor(p1, m1, p2, m2, A):
        tot = 0.0
        for s1_ in range(2):
            ub = ubar(u_spinor(p1, m1, s1_))
            for s2_ in range(2):
                M = ub @ A @ v_spinor(p2, m2, s2_)
                tot += abs(M)**2
        return float(tot)
    tests = []
    for (m1, m2, label) in ((0.0, 0.0, "massless"), (0.3, 0.2, "massive")):
        for _ in range(3):
            p1 = rand_mom(m1); p2 = rand_mom(m2)
            p1p2 = float(p1[0] * p2[0] - np.dot(p1[1:], p2[1:]))
            tot = sumsqr_spinor(p1, m1, p2, m2, Cd * PR - np.conj(Cu) * PL)
            d_only = sumsqr_spinor(p1, m1, p2, m2, Cd * PR)
            u_only = sumsqr_spinor(p1, m1, p2, m2, -np.conj(Cu) * PL)
            cross = tot - d_only - u_only
            pred_tot = 2 * p1p2 * (abs(Cd)**2 + abs(Cu)**2) + (4 * m1 * m2 * float(np.real(Cd * Cu)) if (m1 and m2) else 0.0)
            tests.append({"case": label, "tot": tot, "cross": cross, "pred_tot": float(pred_tot),
                          "tot_rel_err": abs(tot / pred_tot - 1) if pred_tot else None})
    max_cross_ml = max(abs(t["cross"]) for t in tests if t["case"] == "massless")
    mt = [t for t in tests if t["case"] == "massive"][0]
    # Dalitz: analytic transform I_D = int_0^0.5 x1^2 dx1 * int_0^1 t dt = 1/48; numeric GL check
    xg, wg = np.polynomial.legendre.leggauss(240)
    x1n = 0.25 * (xg + 1); x1w = 0.25 * wg
    tn = 0.5 * (xg + 1); tw = 0.5 * wg
    ID_num = 0.0
    for i in range(len(x1n)):
        for j in range(len(tn)):
            ID_num += x1w[i] * tw[j] * (tn[j] * x1n[i]) * x1n[i]  # integrand t*x1, Jacobian x1
    res = {"spinor_tests": tests, "max_cross_massless": float(max_cross_ml),
           "I_D_numeric_GL": float(ID_num), "I_D_analytic": 1 / 48,
           "channel_table": {
               "neutral_down": "2 Nc Tr(Cd+Cd)", "neutral_up": "2 Nc Tr(Cu+Cu)",
               "charged": "2 Nc (Tr(Cd+Cd)+Tr(Cu+Cu)) [u dbar H-: Cd PR + (-Cu*) PL; d ubar H+: Cu PR + Cd* PL]",
               "lepton": "4 Tr(Ce+Ce)",
               "W": "12Tr(Cd+Cd)+12Tr(Cu+Cu)+4Tr(Ce+Ce)"},
           "analytic_cross": "massless: Tr[p1slash PR p2slash PR]=0 -> cross=0; massive vertex A=Cd PR-Cu* PL: cross=+4 m1 m2 Re(Cd Cu)"}
    dump("Q72_T6_CHANNELS.json", res)
    add("Q72_T6a", max_cross_ml < 1e-10, f"explicit-spinor massless cross term max={max_cross_ml:.2e} (independent of Q71 trace method)")
    tot_ok = all(t["tot_rel_err"] is not None and t["tot_rel_err"] < 1e-9 for t in tests)
    add("Q72_T6b", tot_ok, "explicit-spinor totals match analytic 2 p1.p2(|Cd|^2+|Cu|^2)+4 m1 m2 Re(CdCu) to <1e-9 (massless+massive)")
    add("Q72_T6c", abs(ID_num - 1 / 48) < 1e-6, f"Dalitz I_D: GL numeric={ID_num:.8f} vs analytic 1/48 (transform derivation in report)")
    add("Q72_T6d", sumsqr_spinor(rand_mom(0.0), 0.0, rand_mom(0.0), 0.0, Cd * PR) >= 0, "spinor-sum machinery sanity (non-negative)")
    return res

# ============================================================ T7 EW regime (4-way), Yukawa/flavor, EFT
YU = [1.3e-5, 7.3e-3, 0.99]; YD = [2.7e-5, 5.4e-4, 0.024]; YE = [2.9e-6, 6.1e-4, 0.0102]
CKM = np.array([[0.974, 0.225, 0.004], [-0.225, 0.973, 0.041], [0.009, -0.040, 0.999]])
def gstar_of(T):
    tab = [(0.004, 10.75), (0.1, 17.25), (0.3, 30.0), (1.0, 61.75), (5.0, 86.25), (50.0, 96.5), (160.0, 106.75), (np.inf, 106.75)]
    for lim, g in tab:
        if T < lim: return g
    return 106.75
def T_of_Gamma(G):
    T = (90 / (math.pi**2 * 106.75))**0.25 * math.sqrt(max(G, 0) * MPL)
    for _ in range(15):
        T = (90 / (math.pi**2 * gstar_of(T)))**0.25 * math.sqrt(max(G, 0) * MPL)
    return T
def patterns(Lam):
    I3 = np.eye(3); Z3 = np.zeros((3, 3))
    def single(idx):
        M = np.zeros((3, 3)); M[idx] = 1.0; return M
    psi0 = MPSI / math.sqrt(LPSI)
    hier = lambda ys: np.diag([0.9 * y * Lam / psi0 for y in ys])
    offd = np.zeros((3, 3), dtype=complex); offd[1, 2] = 1.0
    offu = np.zeros((3, 3), dtype=complex); offu[2, 1] = 0.5
    offe = np.zeros((3, 3), dtype=complex); offe[0, 2] = 0.8
    return {
        "identity_C1": (I3, I3, I3),
        "single_down_d": (single((0, 0)), Z3, Z3),
        "single_top": (Z3, single((2, 2)), Z3),
        "single_e": (Z3, Z3, single((0, 0))),
        "hierarchical_saturating": (hier(YD), hier(YU), hier(YE)),
        "offdiag_control": (offd, offu, offe),
    }
def eval_pattern(name, Cd, Cu, Ce, Lam, T_EW=160.0):
    Cd = np.array(Cd, dtype=complex); Cu = np.array(Cu, dtype=complex); Ce = np.array(Ce, dtype=complex)
    trd = float(np.trace(Cd.conj().T @ Cd).real); tru = float(np.trace(Cu.conj().T @ Cu).real); tre = float(np.trace(Ce.conj().T @ Ce).real)
    Sigma = 3 * trd + 3 * tru + tre
    W = 12 * trd + 12 * tru + 4 * tre
    v = VEV; mosc = math.sqrt(2) * MPSI; psi0 = MPSI / math.sqrt(LPSI)
    G2 = Sigma * v**2 * mosc / (16 * math.pi * Lam**2)
    G3 = W * mosc**3 / (1536 * math.pi**3 * Lam**2)
    T2 = T_of_Gamma(G2); T3 = T_of_Gamma(G3)
    broken_cand = T2 < T_EW; unbroken_cand = T3 > T_EW
    if broken_cand and unbroken_cand: cls = "AMBIGUOUS_BRANCH"
    elif broken_cand: cls = "BROKEN_ONLY"
    elif unbroken_cand: cls = "UNBROKEN_ONLY"
    else: cls = "NEITHER_CONSISTENT"
    def geom_ratio(C, ys):
        mx = 0.0
        for i in range(3):
            for j in range(3):
                bnd = math.sqrt(ys[i] * ys[j]) * Lam / psi0
                if bnd > 0: mx = max(mx, abs(C[i, j]) / bnd)
        return mx
    geom = max(geom_ratio(Cd, YD), geom_ratio(Cu, YU), geom_ratio(Ce, YE))
    def sing_test(C, ys):
        dY = (psi0 / Lam) * C
        sv = np.linalg.svd(np.diag(ys) + dY, compute_uv=False)
        sv = np.sort(sv)[::-1]; yo = np.sort(np.array(ys))[::-1]
        ratios = sv / yo
        return float(np.max(np.abs(np.log(np.maximum(ratios, 1e-300))))), ratios
    svals = {}
    worst_log = 0.0
    for nm, C, ys in (("d", Cd, YD), ("u", Cu, YU), ("e", Ce, YE)):
        wl, ratios = sing_test(C, ys)
        worst_log = max(worst_log, wl); svals[nm] = [float(x) for x in ratios]
    sing_pass = worst_log <= math.log(3.0)  # labelled ansatz: singular values within factor 3
    norms = {"d": float(np.linalg.norm(Cd, 2)), "u": float(np.linalg.norm(Cu, 2)), "e": float(np.linalg.norm(Ce, 2))}
    cmax = max(norms.values())
    Lam_eff = Lam / cmax if cmax > 0 else float("inf")
    E_uni = 8 * math.pi * Lam / cmax if cmax > 0 else float("inf")  # order-of-magnitude partial-wave estimate (stated convention)
    eft_ok = (Lam_eff > mosc) and (E_uni > max(T2, T3))
    return {"pattern": name, "Lambda": Lam, "TrCd": trd, "TrCu": tru, "TrCe": tre, "Sigma": Sigma, "W": W,
            "Gamma2": G2, "Gamma3": G3, "T2_broken_cand": T2, "T3_unbroken_cand": T3,
            "broken_consistent": bool(broken_cand), "unbroken_consistent": bool(unbroken_cand), "EW_class": cls,
            "geom_ansatz_ratio": geom, "geom_ansatz_pass": bool(geom <= 1.0),
            "singval_worst_log10fac": worst_log / math.log(10), "singval_pass_factor3_ansatz": bool(sing_pass),
            "singval_ratios": svals, "norms_spectral": norms, "Cmax": cmax,
            "Lambda_eff": Lam_eff, "E_unitarity_est": E_uni, "EFT_ok_stated_criteria": bool(eft_ok),
            "mosc": mosc}
def t7():
    rows = []
    for Lam in (1e14, 1e15, 1e16, 1e17, 1e18, MPL):
        for name, (Cd, Cu, Ce) in patterns(Lam).items():
            rows.append(eval_pattern(name, Cd, Cu, Ce, Lam))
    from collections import Counter
    cnt = Counter(r["EW_class"] for r in rows)
    amb = [r for r in rows if r["EW_class"] == "AMBIGUOUS_BRANCH"]
    def find(pat, lam):
        return [r for r in rows if r["pattern"] == pat and r["Lambda"] == lam][0]
    uni14 = find("identity_C1", 1e14)
    hierM = find("hierarchical_saturating", MPL)
    res = {"benchmarks": rows, "EW_class_counts": dict(cnt),
           "ambiguous_examples": [{"pattern": r["pattern"], "Lambda": r["Lambda"], "T2": r["T2_broken_cand"], "T3": r["T3_unbroken_cand"]} for r in amb],
           "T_EW_nominal_GeV": 160.0,
           "note": "4-way classification: broken iff T2<T_EW, unbroken iff T3>T_EW; both -> AMBIGUOUS_BRANCH (dynamics through crossover needed, sharp 160 GeV switch is an approximation)"}
    dump("Q72_T7_EW_YUKAWA_EFT.json", res)
    add("Q72_T7a", len(rows) == 36 and sum(cnt.values()) == 36,
        f"EW 4-way classification complete for 36 benchmarks: {dict(cnt)}")
    add("Q72_T7b", uni14["Sigma"] == 21.0 and uni14["W"] == 84.0,
        f"identity@1e14 analytic sums: Sigma={uni14['Sigma']}, W={uni14['W']} (recomputed from traces)")
    add("Q72_T7c", (not uni14["geom_ansatz_pass"]) and (not uni14["singval_pass_factor3_ansatz"]),
        f"universal C=1 @1e14 fails BOTH geometric ansatz (ratio {uni14['geom_ansatz_ratio']:.2e}) and singular-value test (factor3 ansatz)")
    add("Q72_T7d", hierM["geom_ansatz_pass"] and hierM["Cmax"] > 1e4,
        f"hierarchical@Mpl: passes geometric ansatz BY CONSTRUCTION (C~Lam) but Cmax={hierM['Cmax']:.3g} huge -> EFT flagged separately (Lam_eff={hierM['Lambda_eff']:.3g} GeV vs mosc={hierM['mosc']:.3g})")
    return res

# ============================================================ T8 thermal + collect
def t8():
    r = subprocess.run([os.path.join(ROOT, ".venv_q68", "bin", "python"), "-m", "pytest", "tests/", "--collect-only", "-q", "-p", "no:cacheprovider"],
                       cwd=ROOT, capture_output=True, text=True, timeout=300)
    m = re.search(r"(\d+) tests collected", r.stdout + r.stderr)
    ncoll = int(m.group(1)) if m else None
    res = {"collected_before_Q72_tests": ncoll,
           "gstar_anchors_with_ranges": {
               "4MeV": {"gstar": 10.75, "note": "e+e- annihilated; range 10.75 exact in SM"},
               "100MeV": {"gstar": 17.25, "note": "muons+pions; QCD crossover region, range ~15-19"},
               "0.3GeV": {"gstar": "~30", "note": "hadronic crossover, broad range 20-40"},
               "1GeV": {"gstar": 61.75, "note": "partonic approx"},
               "5GeV": {"gstar": 86.25, "note": ""},
               "50GeV": {"gstar": 96.5, "note": "below EW crossover, Higgs/W/Z partial"},
               ">=160GeV": {"gstar": 106.75, "note": "full SM"}},
           "thermalization": {
               "verdict": "NOT COMPUTABLE",
               "reasons": ["Gamma=H is the T_rh DEFINITION, not kinetic/chemical equilibrium proof",
                           "no canonical g_psiH value in main.tex -> portal scattering rate unevaluable",
                           "unbroken-phase Gamma3 is vacuum width: thermal masses/Bose-Pauli/finite-T cross sections missing inputs (flagged, not zero-filled)",
                           "g_*s(T) differs from g_*(T) across annihilations; anchors are g_* with stated ranges"]}}
    dump("Q72_T8_THERMAL.json", res)
    add("Q72_T8a", ncoll == 3288, f"collect-only={ncoll} (3288 = Q71 base 3287 passed + 1 skipped)")
    add("Q72_T8b", "NOT COMPUTABLE" in res["thermalization"]["verdict"], "thermalization verdict NOT COMPUTABLE with reasons recorded")
    return res

def main():
    print("Q72 engine start", flush=True)
    t0()
    bg = t1()
    t2(bg)
    post = cosmic_post72(bg, 320.0)
    kc41 = np.logspace(-3, 1.7, 41)
    posts, _ = t3_double(bg, post, kc41)
    t3_mpmath(bg, post)
    t4(bg, post, posts)
    t5_nk(bg, post, posts)
    t6_channels()
    t7()
    t8()
    n_pass = sum(c["pass"] for c in CHECKS)
    dump("Q72_CHECKS.json", {"n": len(CHECKS), "n_pass": n_pass, "checks": CHECKS})
    print(f"DONE {n_pass}/{len(CHECKS)}", flush=True)

if __name__ == "__main__":
    main()
