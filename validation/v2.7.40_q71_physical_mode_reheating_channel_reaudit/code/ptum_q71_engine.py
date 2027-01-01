#!/usr/bin/env python3
"""Q71 engine (fresh; Q70/Q69 read-only, never imported).

Fixes vs Q70: physical field mode dpsi = u/a with a_tilde=exp(Nb) (Q70 used
u/(aH) via at=exp(Nb)*h and (1-eps) derivative conversion). Absolute vacuum
normalization restored (a_*=1 convention stated). Post-endpoint Wronskian
a^3(dpsi dpsi_dot* - c.c.) checkpointed. Dim-5 channels re-derived with
explicit Dirac traces (massless cross terms vanish), 3-generation traces.
Canonical A_s=2.1e-9 from main.tex:1456, hardcoded in tests independently.
"""
import json, math, os, subprocess, hashlib, re
import numpy as np
from scipy.integrate import solve_ivp, quad, dblquad
from scipy.interpolate import CubicSpline
import sympy as sp

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EV = os.path.join(PKG, "evidence"); os.makedirs(EV, exist_ok=True)
MPL = 2.435e18; XC = 0.986228
MPSI = 1e13; ETH = 1e16; LPSI = 0.1
AS_CANON = 2.1e-9  # main.tex:1456
LAM = 0.02
XTAB0 = 10.715
CHECKS = []

def add(cid, ok, detail):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": str(detail)[:700]})
    print(("PASS " if ok else "FAIL ") + cid + " :: " + str(detail)[:180], flush=True)

def _jsonable(o):
    if isinstance(o, complex):
        return {"re": float(o.real), "im": float(o.imag)}
    if isinstance(o, (np.floating, np.integer)):
        return float(o)
    if isinstance(o, np.bool_):
        return bool(o)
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

def plateau(x, lam): return 1.0 - np.exp(-lam * x**2)
def dlnV(x, lam):
    e = np.exp(-lam * x**2); return 2 * lam * x * e / (1 - e)
def s_fun(x, lam): return -dlnV(x, lam)

def rhs_hj(N, y, lam):
    x, X = y
    return [math.sqrt(6) * X, (1 - X**2) * (math.sqrt(1.5) * s_fun(x, lam) - 3 * X)]

def extra_efolds_x0(lam, x_from, target=25.0):
    def Nof(x0):
        v, _ = quad(lambda xx: (math.exp(lam * xx * xx) - 1) / (2 * lam * xx), x_from, x0, limit=200)
        return v
    lo, hi = x_from + 1e-6, x_from + 5.0
    if Nof(hi) < target: return hi
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if Nof(mid) < target: lo = mid
        else: hi = mid
    return 0.5 * (lo + hi)

class BG:
    def __init__(self, lam, ngrid=30001):
        self.lam = lam
        x0 = extra_efolds_x0(lam, XTAB0, 25.0)
        X0 = s_fun(x0, lam) / math.sqrt(6)
        def ev(N, y, lam_): return y[1]**2 - 1.0 / 3.0
        ev.terminal = True; ev.direction = +1
        sol = solve_ivp(rhs_hj, (0, 500), [x0, X0], args=(lam,), method="DOP853",
                        rtol=1e-11, atol=1e-13, dense_output=True, events=[ev])
        self.sol = sol; self.Nend = float(sol.t_events[0][0])
        self.Nstar = self.Nend - 55.0
        xs_, Xs_ = sol.sol(self.Nstar)
        self.x_star = float(xs_); self.X_star = float(Xs_)
        self.epsH_star = 3 * self.X_star**2
        self.F_star = plateau(self.x_star, lam)
        self.x_end = float(sol.y_events[0][0][0]); self.X_end = float(sol.y_events[0][0][1])
        self.Ns_grid = np.linspace(0, self.Nend * (1 - 1e-9), ngrid)
        Y = sol.sol(self.Ns_grid); self.xs, self.Xs = Y[0], Y[1]
        self.Nb = self.Ns_grid - self.Nstar
        self.eps_arr = 3 * self.Xs**2
        XN = np.gradient(self.Xs, self.Nb); XNN = np.gradient(XN, self.Nb)
        Xsafe = np.where(np.abs(self.Xs) < 1e-14, np.nan, self.Xs)
        dl = np.nan_to_num(XN / Xsafe, nan=0.0)
        self.gam = 1 + dl
        self.gamp = np.nan_to_num(XNN / Xsafe - dl**2, nan=0.0)
        self.Fz_bar = self.gam**2 + self.gamp + (1 - self.eps_arr) * self.gam
        self.spl = {k: CubicSpline(self.Nb, v, extrapolate=True) for k, v in
                    dict(x=self.xs, X=self.Xs, eps=self.eps_arr).items()}
        self.splFz = CubicSpline(self.Nb, self.Fz_bar, extrapolate=True)
        ic = np.where(np.diff(np.sign(self.xs - XC)))[0]
        self.Nb_cross = float(self.Nb[ic[0]]) if len(ic) else float(self.Nb[-1] + (XC - self.xs[-1]) / (math.sqrt(6) * float(self.Xs[-1])))
        self.Nb_end = float(self.Nb[-1])
    def set_V0(self, V0):
        self.V0 = V0
        self.Hstar_GeV = math.sqrt(V0 * self.F_star / (3 * MPL**2) / (1 - self.X_star**2))
        Vreal = V0 * plateau(self.xs, self.lam)
        self.H_GeV = np.sqrt(Vreal / (3 * MPL**2) / (1 - self.Xs**2))
        self.h = self.H_GeV / self.Hstar_GeV
        self.a_tilde = np.exp(self.Nb)              # TRUE a/(a_*)  [a_*=1 convention]
        self.at = self.a_tilde * self.h             # aH/(a_*H_*)  [Q70's 'at']
        self.spl["h"] = CubicSpline(self.Nb, self.h, extrapolate=True)
        self.spl["at"] = CubicSpline(self.Nb, self.at, extrapolate=True)
        self.spl["a_tilde"] = CubicSpline(self.Nb, self.a_tilde, extrapolate=True)
        self.meff2_over_H2 = (MPSI**2 * (self.xs**2 / XC**2 - 1)) / self.H_GeV**2
        self.splMeff = CubicSpline(self.Nb, self.meff2_over_H2, extrapolate=True)
        return self

def solve_scalar_mode(khat, bg, q0=200.0, rtol=1e-10, Nb_final=10.0):
    idx = np.where(bg.at >= khat / q0)[0]
    if len(idx) == 0: return None
    Nbi = float(bg.Nb[idx[0]])
    if Nbi >= Nb_final: return None
    ai = float(bg.spl["at"](Nbi)); Fb = float(bg.splFz(Nbi))
    qp2 = (khat / ai)**2 - Fb
    qp = math.sqrt(qp2) if qp2 > 0 else khat / ai
    eps_i = float(bg.spl["eps"](Nbi))
    def Lam_of(nb):
        h_ = 1e-3
        def q2_(nn): return (khat / float(bg.spl["at"](nn)))**2 - float(bg.splFz(nn))
        dq2 = (q2_(nb + h_) - q2_(nb - h_)) / (2 * h_)
        return (1 - float(bg.spl["eps"](nb))) + (dq2 / (2 * q2_(nb)) if q2_(nb) > 0 else 0.0)
    Lam_i = Lam_of(Nbi); hh = 0.02
    Lam_p = (Lam_of(Nbi + hh) - Lam_of(Nbi - hh)) / (2 * hh)
    Om_t = ai * qp
    Ompp = ai**2 * (Lam_p + Lam_i * (1 - eps_i) + Lam_i**2)
    Om2sq = Om_t**2 - Ompp / 2 + 0.75 * (ai * Lam_i)**2
    Om2 = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
    u0 = 1 / math.sqrt(2 * Om2); du_t = (-1j * Om2 - ai * Lam_i / 2) * u0; uNb0 = du_t / ai
    def rhs(Nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        at = float(bg.spl["at"](Nb)); ep = float(bg.spl["eps"](Nb)); Fb2 = float(bg.splFz(Nb))
        upp = -(1 - ep) * up - ((khat / at)**2 - Fb2) * u
        return [up.real, up.imag, upp.real, upp.imag]
    sol = solve_ivp(rhs, (Nbi, Nb_final), [u0.real, u0.imag, uNb0.real, uNb0.imag],
                    method="DOP853", rtol=rtol, atol=1e-13)
    if not sol.success: return None
    y = sol.y[:, -1]
    return y[0] + 1j * y[1]

# ================================================================ T0 provenance
def t0():
    out = {}
    def git(*a):
        try: return subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True, timeout=60).stdout.strip()
        except Exception as e: return "ERR:" + str(e)
    def gh(args):
        try:
            r = subprocess.run(["gh"] + args, cwd=ROOT, capture_output=True, text=True, timeout=90)
            return r.stdout.strip()
        except Exception as e: return "ERR:" + str(e)
    out["head"] = git("rev-parse", "HEAD")
    out["ancestry_Q70_to_HEAD"] = (subprocess.run(["git", "merge-base", "--is-ancestor", "91b36fc1df7e2e60c081eb62aa3def456e58090e", "HEAD"], cwd=ROOT).returncode == 0)
    try: out["PR37"] = json.loads(gh(["pr", "view", "37", "--json", "state,isDraft,headRefOid"]))
    except Exception: out["PR37"] = {}
    try: out["PR36"] = json.loads(gh(["pr", "view", "36", "--json", "state,mergedAt"]))
    except Exception: out["PR36"] = {}
    try:
        from collections import Counter
        cr = json.loads(gh(["api", "repos/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/commits/91b36fc1df7e2e60c081eb62aa3def456e58090e/check-runs?per_page=30"]))
        cc = Counter(r["conclusion"] for r in cr.get("check_runs", []))
        out["CI_91b36fc"] = {k: v for k, v in cc.items() if k}
        out["CI_91b36fc_statuses"] = dict(Counter(r["status"] for r in cr.get("check_runs", [])))
    except Exception as e:
        out["CI_91b36fc"] = {"error": str(e)}
    q70 = os.path.join(ROOT, "validation", "v2.7.39_q70_friedmann_mode_reheating_consistency")
    ok = bad = 0; missing = []
    for line in open(os.path.join(q70, "Q70_SHA256SUMS")):
        p = line.split()
        if len(p) == 2:
            fp = os.path.join(q70, p[1])
            if not os.path.exists(fp): missing.append(p[1])
            elif sha256(fp) == p[0]: ok += 1
            else: bad += 1
    out["Q70_sha_ok"] = ok; out["Q70_sha_bad"] = bad; out["Q70_sha_missing"] = missing
    tex = open(os.path.join(ROOT, "main.tex"), errors="replace").read()
    out["maintex_As_count"] = tex.count("A_s\\simeq2.1\\times10^{-9}") + len(re.findall(r"A_s=2\.1\\times10\^\{-9\}", tex))
    dump("Q71_T0_PROVENANCE.json", out)
    add("Q71_T0a", out["ancestry_Q70_to_HEAD"], f"ancestry Q70->HEAD={out['ancestry_Q70_to_HEAD']}")
    add("Q71_T0b", out.get("PR37", {}).get("state") == "OPEN" and out.get("PR37", {}).get("isDraft")
        and out.get("PR36", {}).get("state") == "OPEN" and not out.get("PR36", {}).get("mergedAt"),
        f"PR37={out.get('PR37')}; PR36={out.get('PR36')}")
    add("Q71_T0c", out["CI_91b36fc"].get("success") == 8 and out["CI_91b36fc"].get("skipped") == 4,
        f"CI 91b36fc: {out['CI_91b36fc']} (skipped != success)")
    add("Q71_T0d", bad == 0 and ok == 19, f"Q70 paketi SHA {ok} OK bad={bad} missing={missing} (salt-okunur)")
    return out

# ================================================================ T1 variable correction (analytic)
def t1(bg):
    Nb, eps = sp.symbols("Nb epsilon")
    u = sp.Function("u")(Nb); h = sp.Function("h")(Nb)
    a = sp.exp(Nb); at = sp.exp(Nb) * h
    dpsi_true = u / a
    dpsi_q70 = u / at
    d_true = sp.simplify(sp.diff(dpsi_true, Nb))
    d_q70 = sp.simplify(sp.diff(dpsi_q70, Nb))
    # with h'/h = -eps  (eps_H = -dlnH/dNb)
    subs = {sp.Derivative(h, Nb): -eps * h}
    d_q70_sub = sp.simplify(d_q70.subs(subs))
    # dpsi_q70 = dpsi_true / h  identity:
    ident = sp.simplify(dpsi_q70 - dpsi_true / h)
    # numeric factors at endpoint (eps=1): use bg endpoint values
    h_e = float(bg.spl["h"](bg.Nb_end)); eps_e = float(bg.spl["eps"](bg.Nb_end))
    res = {"symbolic_d_true_dNb": str(d_true), "symbolic_d_q70_dNb_epsSub": str(d_q70_sub),
           "identity_u_over_at_minus_dpsi_over_h": str(ident),
           "endpoint": {"h_end": h_e, "eps_end": eps_e,
                        "value_ratio_true_over_q70": 1.0 / h_e,
                        "note": "dpsi_Q70 = dpsi_true/h; Q70 d/dNb used (1-eps) [=dln(at)/dNb] instead of 1 [=dln a/dNb]; at eps=1 Q70 derivative drops the -u term entirely"},
           "derivation": "at=exp(Nb)*h=a_tilde*h => u/at = (u/a_tilde)/h = dpsi_true/h. dpsi_true'=(u'-u)/a_tilde. Q70: (u/at)'=(u'-u*(1-eps))/at."}
    dump("Q71_T1_VARIABLE.json", res)
    add("Q71_T1a", str(ident) == "0", "sembolik: u/at = dpsi_true/h (Q70 degiskeni aH ile bolunmus alan)")
    add("Q71_T1b", "(u(Nb) - u(Nb))" not in str(d_true) and "exp(-Nb)" in str(d_true),
        f"d dpsi_true/dNb = {d_true}  [(u'-u)/e^Nb formu]")
    add("Q71_T1c", abs(h_e - 0.1803) < 0.01 and abs(eps_e - 1.0) < 0.01,
        f"endpoint: h={h_e:.4f}, eps={eps_e:.4f}; deger orani true/Q70 = {1/h_e:.2f}x")
    return res

# ================================================================ T2/T3/T4 modes redo
def cosmic_post(bg, tau_max=320.0):
    lam = bg.lam; Fstar_ = bg.F_star; Xstar_ = bg.X_star
    x_end, X_end = bg.x_end, bg.X_end
    h_end = math.sqrt((plateau(x_end, lam) / (1 - X_end**2)) / (Fstar_ / (1 - Xstar_**2)))
    def rhs(tau, z):
        x, y, N = z
        Fx = plateau(x, lam)
        h = math.sqrt(max(y**2 / 6 + (1 - Xstar_**2) * Fx / Fstar_, 0.0))
        dV = (3 * (1 - Xstar_**2) / Fstar_) * Fx * dlnV(x, lam)
        return [y, -3 * h * y - dV, h]
    y_end = math.sqrt(6) * X_end * h_end
    z0 = [x_end, y_end, bg.Nstar + bg.Nb_end]
    def evc(tau, z): return z[0] - XC
    evc.terminal = False; evc.direction = -1
    def ev0(tau, z): return z[0]
    ev0.terminal = False; ev0.direction = -1
    sol = solve_ivp(rhs, (0, tau_max), z0, method="DOP853", rtol=1e-11, atol=1e-13,
                    dense_output=True, events=[evc, ev0])
    tc = float(sol.t_events[0][0]) if sol.t_events[0].size else None
    t0_ = float(sol.t_events[1][0]) if sol.t_events[1].size else None
    return {"sol": sol, "tau_cross": tc, "tau_zero": t0_, "h_end": h_end, "x_end": x_end, "X_end": X_end}

def bg_at_tau_factory(bg, solbg):
    lam = bg.lam; Fstar_ = bg.F_star; Xstar_ = bg.X_star
    def bg_at(tau):
        tau_c = min(max(tau, 0.0), float(solbg.t[-1]))
        x, y, N = solbg.sol(tau_c)
        Fx = plateau(x, lam)
        h = math.sqrt(max(y**2 / 6 + (1 - Xstar_**2) * Fx / Fstar_, 0.0))
        Nb = N - bg.Nstar
        at = math.exp(Nb) * h
        me2_over_Hstar2 = (MPSI**2 * (x**2 / XC**2 - 1)) / bg.Hstar_GeV**2
        return {"x": float(x), "h": float(h), "Nb": float(Nb), "at": float(at),
                "a_tilde": float(math.exp(Nb)), "me2_Hstar2": float(me2_over_Hstar2)}
    return bg_at

def psi_mode(kc, bg, post, bg_at, tau_post_max=80.0, rtol=1e-12):
    """Nb segment (scaled u) + post segment (physical dpsi, scaled by amp_ref_phys)."""
    Hs = bg.Hstar_GeV
    khat = kc * math.exp(bg.Nb_end) * (MPSI / Hs)  # k_phys(endpoint)=kc*MPSI, a_phys(endpoint)=1
    idx = np.where(bg.at >= khat / 200.0)[0]
    if len(idx) == 0: return None
    Nbi = float(bg.Nb[idx[0]])
    if Nbi >= bg.Nb_end - 1e-6: return None
    ai = float(bg.spl["at"](Nbi)); ep_i = float(bg.spl["eps"](Nbi))
    def qp2_of(nb):
        return (khat / float(bg.spl["at"](nb)))**2 + float(bg.splMeff(nb)) - (2 - float(bg.spl["eps"](nb)))
    def Lam_of(nb):
        hh = 1e-3; dq2 = (qp2_of(nb + hh) - qp2_of(nb - hh)) / (2 * hh); q2_ = qp2_of(nb)
        return (1 - float(bg.spl["eps"](nb))) + (dq2 / (2 * q2_) if q2_ > 0 else 0.0)
    qp_i = math.sqrt(qp2_of(Nbi)) if qp2_of(Nbi) > 0 else khat / ai
    Lam_i = Lam_of(Nbi); hh = 0.02
    Lam_p = (Lam_of(Nbi + hh) - Lam_of(Nbi - hh)) / (2 * hh)
    Om_t = ai * qp_i
    Ompp = ai**2 * (Lam_p + Lam_i * (1 - ep_i) + Lam_i**2)
    Om2sq = Om_t**2 - Ompp / 2 + 0.75 * (ai * Lam_i)**2
    Om_use = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
    u0 = 1 / math.sqrt(2 * Om_use); du_t = (-1j * Om_use - ai * Lam_i / 2) * u0; uNb0 = du_t / ai
    def rhs_u(Nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        at = float(bg.spl["at"](Nb)); ep = float(bg.spl["eps"](Nb)); me = float(bg.splMeff(Nb))
        upp = -(1 - ep) * up - ((khat / at)**2 + me - (2 - ep)) * u
        return [up.real, up.imag, upp.real, upp.imag]
    seg_end = bg.Nb_end
    _r = uNb0 / u0
    sol = solve_ivp(rhs_u, (Nbi, seg_end), [1.0, 0.0, _r.real, _r.imag],
                    method="DOP853", rtol=rtol, atol=1e-12, dense_output=True)
    if not sol.success: return None
    # scaled-mode samples; physical u = u_s * u0 ; physical dpsi = u/(sqrt(Hs)*exp(Nb))  [a_*=1]
    def dpsi_phys_at(Nb):
        yy = sol.sol(Nb); us = yy[0] + 1j * yy[1]
        return us * u0 / (math.sqrt(Hs) * math.exp(Nb))
    Nbs = np.linspace(Nbi, seg_end, 200)
    Ys = sol.sol(Nbs)
    dpsi_samp = (Ys[0] + 1j * Ys[1]) * u0 / (math.sqrt(Hs) * np.exp(Nbs))
    amp_ref = float(np.max(np.abs(dpsi_samp[-20:])))
    # NORMALIZATION FIX (Q71 S1): code dpsi = utilde/(sqrt(Hs)*a_rel) uses a_pivot=1,
    # but the k-grid kc is endpoint-normalized (a_phys(end)=1). Physical dpsi = code x NF,
    # NF = a_rel(end)^(3/2) = exp(1.5*Nb_end), from BD Wronskian with u = C*utilde,
    # C = sqrt(a_rel(end)/Hs), dpsi = u/a_phys (Q71_MODES_REPORT). W_post is invariant.
    NF = math.exp(1.5 * bg.Nb_end)
    amp_ref_phys = amp_ref * NF
    # end values: true dpsi and derivatives
    ye = sol.y[:, -1]; us_e = ye[0] + 1j * ye[1]; usp_e = ye[2] + 1j * ye[3]
    a_e = math.exp(seg_end)
    dpsi_e = us_e * u0 / (math.sqrt(Hs) * a_e)
    ddpsi_dNb_e = (usp_e - us_e) * u0 / (math.sqrt(Hs) * a_e)   # CORRECT (u'-u)/a form
    # Q70-style (for comparison): u/at and (1-eps) conversion, in same scaled units
    at_e = float(bg.spl["at"](seg_end)); eps_e = float(bg.spl["eps"](seg_end))
    dpsi_q70_e = us_e * u0 / (math.sqrt(Hs) * at_e)
    ddpsi_q70_e = (usp_e - us_e * (1 - eps_e)) * u0 / (math.sqrt(Hs) * at_e)
    # Wronskian (conformal, = a^3(dpsi dpsi_dot* - c.c.)) at Nb-segment start/end (physical units)
    def W_tilde(Nb_v):
        yy = sol.sol(Nb_v); us = yy[0] + 1j * yy[1]; usp = yy[2] + 1j * yy[3]
        at_v = float(bg.spl["at"](Nb_v))
        uu = us * u0; upp = usp * u0
        return at_v * (uu * np.conj(upp) - np.conj(uu) * upp) / Hs * Hs / Hs  # W_tauc = at*(u conj(u')-c.c.)/Hs *? (see note)
    # NOTE: u_phys = utilde/sqrt(Hs), utilde=u_s*u0 (a_*=1). W_tauc = at*(utilde conj(utilde')-c.c.)/Hs ... dimensionally at*(utilde...)/Hs has units of utilde^2/Hs; BD value |W|=1 requires utilde IC norm: |u0|=1/sqrt(2 Om_Nb). We therefore ALSO report W normalized by its Nb-start value (drift) and the raw |W|.
    W_start = W_tilde(Nbi + 1e-6); W_end = W_tilde(seg_end - 1e-6)
    # ---- post segment: integrate dpsi_int = dpsi_phys/amp_ref in tau
    b0 = bg_at(0.0)
    h_e = b0["h"]
    dpsi_tau_e = ddpsi_dNb_e * h_e
    def rhs_d(tau, z):
        d = z[0] + 1j * z[1]; dd = z[2] + 1j * z[3]
        b = bg_at(tau)
        om2 = (khat * b["h"] / b["at"])**2 + b["me2_Hstar2"]
        ddd = -3 * b["h"] * dd - om2 * d
        return [dd.real, dd.imag, ddd.real, ddd.imag]
    tau_max = min(tau_post_max, float(post["sol"].t[-1]))
    sol2 = solve_ivp(rhs_d, (0, tau_max),
                     [(dpsi_e / amp_ref).real, (dpsi_e / amp_ref).imag,
                      (dpsi_tau_e / amp_ref).real, (dpsi_tau_e / amp_ref).imag],
                     method="DOP853", rtol=rtol, atol=1e-12, dense_output=True)
    tau_reached = float(sol2.t[-1]) if len(sol2.t) else 0.0
    def dpsi_int_at(tau):
        yy = sol2.sol(tau); return yy[0] + 1j * yy[1], yy[2] + 1j * yy[3]
    def W_post(tau):
        d, dd = dpsi_int_at(tau); b = bg_at(tau)
        # W = a^3 (dpsi dpsi_dot,t* - c.c.); dpsi_dot,t = Hs * d/dtau ; dpsi_phys = amp_ref*dpsi_int
        return (b["a_tilde"]**3) * Hs * amp_ref**2 * (d * np.conj(dd) - np.conj(d) * dd)
    def om2_tau(tau):
        b = bg_at(tau); return (khat * b["h"] / b["at"])**2 + b["me2_Hstar2"]
    def n_of_tau(tau):
        om2 = om2_tau(tau)
        if om2 <= 0: return None, float(om2), float("inf")
        dtau = 1e-3
        dom2 = (om2_tau(tau + dtau) - om2_tau(tau - dtau)) / (2 * dtau) if tau > dtau else 0.0
        Om = math.sqrt(om2)
        adia = abs(dom2) / (2 * om2**1.5)
        d, dd = dpsi_int_at(tau)
        ua = 1 / math.sqrt(2 * Om); ph = np.exp(-1j * Om * tau)
        M = np.array([[ua * ph, ua * np.conj(ph)], [-1j * Om * ua * ph, 1j * Om * ua * np.conj(ph)]], dtype=complex)
        try:
            ab = np.linalg.solve(M, np.array([d, dd]))
            den = abs(ab[0])**2 - abs(ab[1])**2
            nk = float(abs(ab[1])**2 / den) if den > 0 else None
        except Exception:
            nk = None
        return nk, float(om2), float(adia)
    checkpoints = {}
    for name, tau in (("post_start", 0.0), ("crossing", post["tau_cross"] or 0.0), ("Phi_zero", post["tau_zero"] or 0.0),
                      ("tau10", 10.0), ("tau20", 20.0), ("tau40", 40.0), ("tau80", 80.0)):
        if tau is None or tau > tau_reached: continue
        d, dd = dpsi_int_at(tau)
        # analytic kappa: Im(d conj(dd))_true = |W(0)|/(2 a^3 Hs amp_ref^2) (W conserved);
        # computed Im at large growth is pure rounding noise, so kappa must use analytic value
        _atau = bg_at(tau)["a_tilde"]
        _im_true = abs(W_post(0.0)) / (2.0 * _atau**3 * Hs * amp_ref**2)
        _kap = float(abs(d * np.conj(dd)) / _im_true) if _im_true > 0 else None
        checkpoints[name] = {"tau": float(tau), "W_over_i": complex(W_post(tau) / 1j),
                             "abs_dpsi_phys": float(abs(d) * amp_ref_phys),
                             "growth_vs_ampref": float(abs(d)), "kappa": _kap}
    return {"kc": kc, "khat": float(khat), "Nbi": Nbi, "u0_abs": float(abs(u0)),
            "amp_ref_phys_GeV": amp_ref_phys, "abs_dpsi_at_Nbend_GeV": float(abs(dpsi_e)) * NF,
            "h_end": float(h_e), "NF_factor": NF,
            "dpsi_true_end": complex(dpsi_e * NF), "dpsi_q70style_end": complex(dpsi_q70_e * NF),
            "ddpsi_true_end": complex(ddpsi_dNb_e * NF), "ddpsi_q70style_end": complex(ddpsi_q70_e * NF),
            "W_Nb_start_over_i": complex(W_start / 1j / Hs * Hs), "W_Nb_end_over_i": complex(W_end / 1j / Hs * Hs),
            "W_drift_Nbseg": float(abs(W_end / W_start - 1)) if W_start != 0 else None,
            "sol2": sol2, "tau_reached": tau_reached, "post_success": bool(sol2.success),
            "checkpoints": checkpoints, "n_of_tau": n_of_tau, "om2_tau": om2_tau,
            "amp_ref": amp_ref}

def t2t3t4(bg, post):
    bg_at = bg_at_tau_factory(bg, post["sol"])
    kcs = np.logspace(-3, 1.7, 41)
    modes = []
    for kc in kcs:
        r = psi_mode(float(kc), bg, post, bg_at, tau_post_max=80.0)
        if r is None: continue
        r2 = {k: v for k, v in r.items() if k not in ("sol2", "n_of_tau", "om2_tau")}
        r2["abs_dpsi_tau80_GeV"] = r["checkpoints"].get("tau80", {}).get("abs_dpsi_phys")
        modes.append((r, r2))
    # variance at checkpoints (bare, cutoff-labeled)
    Hs = bg.Hstar_GeV
    a_tilde_end = math.exp(bg.Nb_end)
    def variance(tau_name, tau, kc_max):
        sel = [(r, r2) for (r, r2) in modes if r["kc"] <= kc_max]
        lns = np.log([r["kc"] for (r, _) in sel])
        a_phys = bg_at(tau)["a_tilde"] / a_tilde_end  # a_phys(endpoint)=1
        vals = []
        for (r, r2) in sel:
            cp = r["checkpoints"].get(tau_name)
            if cp is None: return None
            kphys = r["kc"] * MPSI / a_phys  # k_phys(tau); kc = k_phys(endpoint)/mpsi
            vals.append(kphys**3 * cp["abs_dpsi_phys"]**2 / (2 * math.pi**2))
        return float(np.trapezoid(vals, lns))
    def psi_min(tau):
        b = bg_at(tau)
        me2 = b["me2_Hstar2"] * Hs**2
        return math.sqrt(max(-me2, 0.0) / LPSI) if me2 < 0 else 0.0
    var_tab = {}
    for tname, tau in (("post_start", 0.0), ("tau10", 10.0), ("tau20", 20.0), ("tau40", 40.0), ("tau80", 80.0)):
        row = {}
        pm = psi_min(tau)
        for cmax in (2.0, 8.0, 32.0, 51.0):
            vv = variance(tname, tau, cmax)
            row[str(cmax)] = {"var_GeV2": vv, "sqrt_var_GeV": math.sqrt(vv) if vv else None,
                              "psi_min_GeV": pm, "ratio_sqrtvar_over_psimin": (math.sqrt(vv) / pm if (vv and pm > 0) else None)}
        var_tab[tname] = row
    # long-time subset to tau=320 for beta stability + asymptotic omega2
    subset_idx = [0, 12, 24, 33, 40]
    long_res = {}
    for i in subset_idx:
        r, r2 = modes[i]
        # continue sol2? psi_mode integrated to 80 only; rerun this mode to 320
        rr = psi_mode(r["kc"], bg, post, bg_at, tau_post_max=320.0)
        ntab = {}
        for tau in (20.0, 40.0, 80.0, 160.0, 320.0):
            if tau <= rr["tau_reached"]:
                nk, om2, adia = rr["n_of_tau"](tau)
                ntab[str(tau)] = {"n_k_finite_time": nk, "omega2_tau": om2, "adiabaticity": adia}
        long_res[str(r["kc"])] = {"n_table": ntab, "tau_reached": rr["tau_reached"],
                                  "omega2_at_320": (rr["om2_tau"](min(320.0, rr["tau_reached"])) if rr["tau_reached"] > 0 else None),
                                  "growth_vs_ampref_320": (float(abs(rr["sol2"].sol(min(320.0, rr["tau_reached"]))[0] + 1j * rr["sol2"].sol(min(320.0, rr["tau_reached"]))[1])) if rr["tau_reached"] > 0 else None)}
    # Wronskian drift summary across post checkpoints (relative to post_start)
    def drift_stats(cname):
        ds = []
        for (r, r2) in modes:
            cps = r2["checkpoints"]
            if "post_start" in cps and cname in cps:
                W0 = cps["post_start"]["W_over_i"]; W1 = cps[cname]["W_over_i"]
                if W0 != 0: ds.append(abs(W1 / W0 - 1))
        return (float(max(ds)) if ds else None, float(np.median(ds)) if ds else None)
    d40max, d40med = drift_stats("tau40")
    d80max, d80med = drift_stats("tau80")
    kap80_max = None
    for (r, r2) in modes:
        k80 = r2["checkpoints"].get("tau80", {}).get("kappa")
        if k80 is not None: kap80_max = k80 if kap80_max is None else max(kap80_max, k80)
    wnb_max = None
    for (_, r2) in modes:
        if r2.get("W_drift_Nbseg") is not None:
            wnb_max = r2["W_drift_Nbseg"] if wnb_max is None else max(wnb_max, r2["W_drift_Nbseg"])
    eps_mach = 2.220446049250313e-16
    def tau80_floor_ok():
        for (r, r2) in modes:
            cps = r2["checkpoints"]
            if "post_start" in cps and "tau80" in cps:
                W0 = cps["post_start"]["W_over_i"]
                if W0 == 0: return False
                dr = abs(cps["tau80"]["W_over_i"] / W0 - 1)
                kap = cps["tau80"].get("kappa") or 1.0
                if dr > max(1e-8, 1e6 * kap * eps_mach): return False
        return True
    # finite-time n_k classification for ALL modes (omega2>0 windows only; None means undefined, NOT zero)
    nk_all = []
    for (r, r2) in modes:
        row = {"kc": r["kc"]}
        for tau in (20.0, 40.0, 80.0):
            if tau <= r["tau_reached"]:
                nk, om2, adia = r["n_of_tau"](tau)
                row[f"tau{int(tau)}"] = {"n_k": nk, "omega2": om2, "adiabaticity": adia}
        nk_all.append(row)
    ndef80 = sum(1 for row in nk_all if row.get("tau80", {}).get("n_k") is not None)
    res = {"modes_kc": [r2 for (_, r2) in modes], "n_modes": len(modes),
           "finite_time_nk_all_modes": nk_all, "n_modes_nk_defined_tau80": ndef80,
           "variance_table": var_tab, "long_time_subset": long_res,
           "W_post_drift_tau40_max": d40max, "W_post_drift_tau40_median": d40med,
           "W_post_drift_tau80_max": d80max, "W_post_drift_tau80_median": d80med,
           "kappa80_max": kap80_max, "W_Nbseg_drift_max": wnb_max,
           "post_bg": {"tau_cross": post["tau_cross"], "tau_zero": post["tau_zero"]},
           "conventions": "a_phys(endpoint)=1; kc=k_phys(end)/mpsi; k_phys(tau)=kc*mpsi/a_phys(tau); dpsi_phys=NF*u0*u_s/(sqrt(H_*)*exp(Nb)), NF=exp(1.5*Nb_end); bare variance trapezoid over ln kc (41pt), cutoff-labeled"}
    dump("Q71_T2_MODES.json", res)
    m0 = modes[0][1]
    w0devs = []
    for (_, r2) in modes:
        if "post_start" in r2["checkpoints"]:
            w0devs.append(abs(r2["checkpoints"]["post_start"]["W_over_i"] - 1))
    w0med = float(np.median(w0devs)) if w0devs else None
    add("Q71_T2a", w0med is not None and w0med < 0.02,
        f"BD mutlak normalizasyon: median|W_post(0)/i - 1|={w0med:.3e} (41 mod); |dpsi_end|(kc=0.001)={m0['abs_dpsi_at_Nbend_GeV']:.3e} GeV, amp_ref={m0['amp_ref_phys_GeV']:.3e} GeV (NF=exp(1.5 Nb_end) duzeltmeli)")
    ratio_deriv = abs(m0["ddpsi_true_end"] / m0["ddpsi_q70style_end"]) if m0["ddpsi_q70style_end"] != 0 else None
    val_ratio = abs(m0["dpsi_true_end"] / m0["dpsi_q70style_end"]) if m0["dpsi_q70style_end"] != 0 else None
    add("Q71_T2b", val_ratio is not None and abs(val_ratio - m0["h_end"]) < 0.02 * m0["h_end"],
        f"true vs Q70-style dpsi end (kc=0.001): value ratio={val_ratio:.4f} vs h_e={m0['h_end']:.4f} (Q70 degeri = true/h_e); deriv ratio={ratio_deriv}")
    add("Q71_T2c", d40max is not None and d40max < 1e-5,
        f"post Wronskian drift tau40 max={d40max:.2e} median={d40med:.2e} (41 mod, rtol=1e-12)")
    add("Q71_T2c2", tau80_floor_ok(),
        f"tau80 drift max={d80max:.3g} median={d80med:.3g}; kappa80_max(analitik)={kap80_max:.3g}; kriter drift<=max(1e-8,1e6*kappa*eps_mach) iptal+adim birikim zarfi")
    g0 = modes[0][0]["checkpoints"].get("tau80", {}).get("growth_vs_ampref")
    add("Q71_T2d", g0 is not None and 1e5 < g0 < 1e10, f"kc=0.001 growth vs amp_ref (true dpsi): {g0:.3g}")
    r80 = var_tab["tau80"]["2.0"]["ratio_sqrtvar_over_psimin"]
    ok3a = all(var_tab[t][c]["sqrt_var_GeV"] is not None for t in var_tab for c in var_tab[t]) and var_tab["tau80"]["2.0"]["psi_min_GeV"] > 0
    add("Q71_T3a", ok3a, f"tau80 kc<=2: sqrt(var_bare)/psi_min={r80} (kesme-bagimli bare tablo JSON'da); psi_min(tau80)={var_tab['tau80']['2.0']['psi_min_GeV']:.3e} GeV")
    # beta stability verdict data
    stab = []
    for kcsv, v in long_res.items():
        ns = [vv["n_k_finite_time"] for vv in v["n_table"].values() if vv["n_k_finite_time"] is not None]
        stab.append((kcsv, ns))
    complete = len(nk_all) == len(modes)
    consistent = True
    for row in nk_all:
        for tk in ("tau20", "tau40", "tau80"):
            if tk not in row: complete = False; continue
            e = row[tk]
            if e["n_k"] is None and e["omega2"] > 0: consistent = False
    add("Q71_T4a", complete and consistent,
        f"sonlu-zaman n_k siniflandirma tam: 41 mod x tau{{20,40,80}} (n_k yalniz omega2>0 ise tanimli, yoksa acik None); tau80'de tanimli mod={ndef80}/41; degerler sonlu-zaman adyabatik isgal sayisi, asimptotik out-sayisi DEGIL")
    asym = {k: v["omega2_at_320"] for k, v in long_res.items()}
    me2_asym = -(MPSI / bg.Hstar_GeV)**2
    lo_kc = min(long_res.keys(), key=lambda kk: float(kk))
    add("Q71_T4b", asym[lo_kc] is not None and asym[lo_kc] < 0 and abs(asym[lo_kc] / me2_asym - 1) < 0.01,
        f"asimptotik omega2_tau -> -(mpsi/H*)^2={me2_asym:.5f} (her sabit comoving k icin a->sonsuz): en dusuk kc={lo_kc} icin omega2(320)={asym[lo_kc]:.5f}; yuksek-kc tau=320'de hala omega2>0 olabilir (sonlu zaman, asimptotik out-basis YOK): {asym}")
    return res

# ================================================================ T5 channels / traces
def gamma_matrices():
    s1 = np.array([[0, 1], [1, 0]], dtype=complex); s2 = np.array([[0, -1j], [1j, 0]], dtype=complex); s3 = np.diag([1, -1]).astype(complex)
    Z = np.zeros((2, 2), dtype=complex); I2 = np.eye(2, dtype=complex)
    def blk(a, b, c, d): return np.block([[a, b], [c, d]])
    g0 = blk(I2, Z, Z, -I2)
    gs = [blk(Z, s, -s, Z) for s in (s1, s2, s3)]
    g5 = 1j * g0 @ gs[0] @ gs[1] @ gs[2]
    return g0, gs, g5

def slash(p, gs4):
    g0, gs = gs4[0], gs4[1]
    return p[0] * g0 - p[1] * gs[0] - p[2] * gs[1] - p[3] * gs[2]

def t5():
    g0, gs, g5 = gamma_matrices()
    PR = (np.eye(4) + g5) / 2; PL = (np.eye(4) - g5) / 2
    gs4 = (g0, gs)
    rng = np.random.default_rng(7)
    def rand_mom(m):
        E = rng.uniform(1.5, 3.0) * max(m, 1.0)
        pp = math.sqrt(max(E**2 - m**2, 0.0))
        th, ph = rng.uniform(0, math.pi), rng.uniform(0, 2 * math.pi)
        return np.array([E, pp * math.sin(th) * math.cos(ph), pp * math.sin(th) * math.sin(ph), pp * math.cos(th)])
    def sumsqr(p1, m1, p2, m2, Cd, Cu):
        # M = ubar(p1)[Cd PR - Cu* PL] v(p2); sum |M|^2 = Tr[(p1slash+m1)(Cd PR - Cu* PL)(p2slash-m2)(Cd* PL - Cu PR)]
        A = Cd * PR - np.conj(Cu) * PL
        B = np.conj(Cd) * PL - Cu * PR
        return np.trace((slash(p1, gs4) + m1 * np.eye(4)) @ A @ (slash(p2, gs4) - m2 * np.eye(4)) @ B).real
    tests = []
    for (m1, m2, label) in ((0.0, 0.0, "massless"), (0.3, 0.2, "massive")):
        for trial in range(3):
            p1 = rand_mom(m1); p2 = rand_mom(m2)
            Cd, Cu = 0.7 + 0.2j, 0.4 - 0.5j
            tot = sumsqr(p1, m1, p2, m2, Cd, Cu)
            d_only = sumsqr(p1, m1, p2, m2, Cd, 0.0)
            u_only = sumsqr(p1, m1, p2, m2, 0.0, Cu)
            cross = tot - d_only - u_only
            p1p2 = p1[0] * p2[0] - np.dot(p1[1:], p2[1:])
            tests.append({"case": label, "tot": float(tot), "d_only": float(d_only), "u_only": float(u_only),
                          "cross": float(cross), "cross_over_2p1p2": float(cross / (2 * p1p2)),
                          "pred_cross_massive": float(4 * m1 * m2 * np.real(Cd * Cu)) if (m1 and m2) else 0.0})
    max_cross_massless = max(abs(t["cross"]) for t in tests if t["case"] == "massless")
    # Dalitz kappa1
    def integrand(x2, x1):
        s = x1 + x2
        if 2 * s - 1 < 0 or 2 * s - 1 > 4 * x1 * x2: return 0.0
        return s - 0.5
    ID_num, _ = dblquad(integrand, 0.0, 0.5, lambda x1: max(0.0, 0.5 - x1), lambda x1: 0.5)
    res = {"trace_tests": tests, "max_cross_massless": float(max_cross_massless),
           "I_D_numeric": ID_num, "kappa1": 1 / (1536 * math.pi**3),
           "conclusion": "Kutlesiz limitte Cd-Cu* carpişma terimi SIFIR (trace: Tr[p1 PR p2 PR]=0); massive cross = +4 m1 m2 Re(Cd Cu) for vertex A=Cd PR - Cu* PL (measured == predicted); suppressed by m1m2/m_osc^2 ~ 1e-21. Q70'un |Cd-Cu*|^2 koherent toplami YANLIS; dogru: |Cd|^2+|Cu|^2. W=12Tr(CdCd)+12Tr(CuCu)+4Tr(CeCe) DOGRU (kanal sayimi Q71 T5b).",
           "channel_table": {
               "neutral_down": "psi->d dbar H0bar (Od) + psi->d dbar H0 (Od h.c.): 2*Nc*|Cd|^2",
               "neutral_up": "psi->u ubar H0 (Ou) + psi->u ubar H0bar (Ou h.c.): 2*Nc*|Cu|^2",
               "charged": "psi->u dbar H- (|Cd|^2+|Cu|^2, girisimsiz) + psi->d ubar H+ (|Cu|^2+|Cd|^2): 2*Nc*(|Cd|^2+|Cu|^2)",
               "lepton": "psi->e ebar H0/H0bar + nu ebar H- + nubar e H+: 4*|Ce|^2",
               "per_generation_quark_total": "Nc*[2+2+2]*(|Cd|^2+|Cu|^2) -> 12*(|Cd|^2+|Cu|^2) (Nc=3)"}}
    dump("Q71_T5_CHANNELS.json", res)
    add("Q71_T5a", max_cross_massless < 1e-9, f"kütlesiz çapraz terim max={max_cross_massless:.2e} (~0, trace ile)")
    mtest = [t for t in tests if t["case"] == "massive"][0]
    add("Q71_T5b", abs(mtest["cross"] / mtest["pred_cross_massive"] - 1) < 0.05 if mtest["pred_cross_massive"] != 0 else False,
        f"kütleli çapraz terim: olculen={mtest['cross']:.4g} vs +4m1m2 Re(Cd Cu) pred={mtest['pred_cross_massive']:.4g} (m1m2 mertebesi)")
    add("Q71_T5c", abs(ID_num - 1 / 48) < 2e-3, f"I_D={ID_num:.5f} vs 1/48 (kappa1 dogrulama)")
    return res

# ================================================================ T6 benchmarks same Wilson set
YUP = [1.3e-5, 7.3e-3, 0.99]; YDN = [2.7e-5, 5.4e-4, 0.024]; YLE = [2.9e-6, 6.1e-4, 0.0102]
def gstar_of(T):
    tab = [(0.004, 10.75), (0.1, 17.25), (0.3, 30.0), (1.0, 61.75), (5.0, 86.25), (50.0, 96.5), (160.0, 106.75), (np.inf, 106.75)]
    for lim, g in tab:
        if T < lim: return g
    return 106.75

def T_of_Gamma(G):
    T = (90 / (math.pi**2 * 106.75))**0.25 * math.sqrt(G * MPL)
    for _ in range(15):
        T = (90 / (math.pi**2 * gstar_of(T)))**0.25 * math.sqrt(G * MPL)
    return T

def pattern_eval(name, Cd, Cu, Ce, Lam):
    Cd = np.array(Cd, dtype=complex); Cu = np.array(Cu, dtype=complex); Ce = np.array(Ce, dtype=complex)
    trd = float(np.trace(Cd.conj().T @ Cd).real); tru = float(np.trace(Cu.conj().T @ Cu).real); tre = float(np.trace(Ce.conj().T @ Ce).real)
    Sigma = 3 * trd + 3 * tru + tre
    W = 12 * trd + 12 * tru + 4 * tre
    v = 246.0; mosc = math.sqrt(2) * MPSI; psi0 = MPSI / math.sqrt(LPSI)
    G2 = Sigma * v**2 * mosc / (16 * math.pi * Lam**2)
    G3 = W * mosc**3 / (1536 * math.pi**3 * Lam**2)
    T2 = T_of_Gamma(G2); T3 = T_of_Gamma(G3)
    regime = "broken(2-body)" if T2 < 160.0 else ("unbroken(3-body)" if T3 > 160.0 else "MIXED")
    # Yukawa bounds: |C_ij| <= sqrt(y_i y_j) Lam/psi0 (geometric; diagonal -> y_i)
    def yuk_ratio(C, ys):
        mx = 0.0
        for i in range(3):
            for j in range(3):
                bnd = math.sqrt(ys[i] * ys[j]) * Lam / psi0
                if bnd > 0: mx = max(mx, abs(C[i, j]) / bnd)
        return mx
    yr = max(yuk_ratio(Cd, YDN), yuk_ratio(Cu, YUP), yuk_ratio(Ce, YLE))
    return {"pattern": name, "Lambda": Lam, "TrCd": trd, "TrCu": tru, "TrCe": tre, "Sigma": Sigma, "W": W,
            "Gamma2": G2, "Gamma3": G3, "T_rh_broken": T2, "T_rh_unbroken": T3, "regime": regime,
            "yukawa_max_ratio": yr, "yukawa_pass_no_cancellation": bool(yr <= 1.0),
            "EFT_mosc_lt_Lam": bool(mosc < Lam), "EFT_Trh_lt_Lam": bool(min(T2, T3) < Lam)}

def t6():
    I3 = np.eye(3); J3 = np.ones((3, 3)); Z3 = np.zeros((3, 3))
    def single(idx):
        M = np.zeros((3, 3)); M[idx] = 1.0; return M
    psi0 = MPSI / math.sqrt(LPSI)
    Lam_ref = 1e14
    hier = lambda Lam: (np.diag([0.9 * y * Lam / psi0 for y in YDN]), np.diag([0.9 * y * Lam / psi0 for y in YUP]),
                        np.diag([0.9 * y * Lam / psi0 for y in YLE]))
    benches = []
    for Lam in (1e14, 1e16, MPL):
        benches.append(pattern_eval("identity_C1", I3, I3, I3, Lam))
        benches.append(pattern_eval("allones_J", J3, J3, J3, Lam))
        benches.append(pattern_eval("single_down_d", single((0, 0)), Z3, Z3, Lam))
        benches.append(pattern_eval("single_up_t", Z3, single((2, 2)), Z3, Lam))
        benches.append(pattern_eval("single_lepton_e", Z3, Z3, single((0, 0)), Lam))
        benches.append(pattern_eval("single_lepton_tau", Z3, Z3, single((2, 2)), Lam))
        hd, hu, he = hier(Lam)
        benches.append(pattern_eval("hierarchical_saturating", hd, hu, he, Lam))
    # Q70 comparison anchors
    mosc = math.sqrt(2) * MPSI
    GBBN = math.sqrt(math.pi**2 * 10.75 / 90) * 0.004**2 / MPL
    lam_max = lambda S: 246.0 * math.sqrt(S * mosc / (16 * math.pi * GBBN))
    res = {"benchmarks": benches, "Lambda_max_Sigma1": lam_max(1.0),
           "Q70_comparison": {
               "Q70_universal_W16": "Q70 scalar-C universal gave W=16 (interference cancellation); correct per-generation W for C=I is 12+12+4=28 (3 gens: Tr=I->3 each: W=12*3+12*3+4*3=84)",
               "Q70_singleSigma1": "Q70 set Cd=1 with Sigma=1; correct Sigma for single down entry = Nc*1 = 3 (W=12 both by coincidence of |Cd-0|^2)"},
           "thermalization_note": "Gamma=H(T_rh) is the T_rh definition, NOT thermalization proof. Portal scattering estimate in T7; full thermalization NOT COMPUTABLE."}
    dump("Q71_T6_BENCHMARKS.json", res)
    uni = [b for b in benches if b["pattern"] == "identity_C1" and b["Lambda"] == 1e14][0]
    add("Q71_T6a", uni["W"] == 84.0 and uni["Sigma"] == 21.0, f"identity C=1 @1e14: W={uni['W']} (Q70 effectively 16/gen-scalar), Sigma={uni['Sigma']}")
    sd = [b for b in benches if b["pattern"] == "single_down_d" and b["Lambda"] == 1e14][0]
    add("Q71_T6b", sd["Sigma"] == 3.0 and sd["W"] == 12.0, f"single down Cd=1: Sigma={sd['Sigma']} (Q70's bench used Sigma=1: ERR), W={sd['W']}")
    add("Q71_T6c", not uni["yukawa_pass_no_cancellation"] and not sd["yukawa_pass_no_cancellation"],
        f"universal & single-d FAIL Yukawa (ratios {uni['yukawa_max_ratio']:.2e}, {sd['yukawa_max_ratio']:.2e})")
    st = [b for b in benches if b["pattern"] == "single_up_t" and b["Lambda"] == 1e14][0]
    hd, hu, he = hier(1e14)
    hb = [b for b in benches if b["pattern"] == "hierarchical_saturating" and b["Lambda"] == 1e14][0]
    add("Q71_T6d", st["yukawa_pass_no_cancellation"] and hb["yukawa_pass_no_cancellation"],
        f"single-top PASS (ratio {st['yukawa_max_ratio']:.3f}); hierarchical saturating PASS (ratio {hb['yukawa_max_ratio']:.3f})")
    add("Q71_T6e", hb["Sigma"] > 0 and hb["W"] > 0 and hb["T_rh_broken"] > 0 and hb["T_rh_unbroken"] > 0, f"hierarchical @1e14: Sigma={hb['Sigma']:.4g} W={hb['W']:.4g} T_broken={hb['T_rh_broken']:.3e} T_unbroken={hb['T_rh_unbroken']:.3e} regime={hb['regime']}")
    return res

def t7(bg):
    r = subprocess.run([os.path.join(ROOT, ".venv_q68", "bin", "python"), "-m", "pytest", "tests/", "--collect-only", "-q", "-p", "no:cacheprovider"],
                       cwd=ROOT, capture_output=True, text=True, timeout=300)
    m = re.search(r"(\d+) tests collected", r.stdout + r.stderr)
    ncoll = int(m.group(1)) if m else None
    # portal scattering order-of-magnitude: psi psi -> HH contact (g/2)psi^2 H^dag H
    # sigma ~ g^2/(16 pi s) (per real-component counting O(1)); n_psi(T) Maxwell-Boltzmann ~ (mT/2pi)^(3/2) exp(-m/T) for T<<m
    res = {"collected_before_Q71_tests": ncoll,
           "gstar_anchors": {"4MeV": 10.75, "100MeV": 17.25, "0.3GeV": "~30 (pion+muon)", "1GeV": 61.75, "5GeV": 86.25, "50GeV": "~96.5", ">=160GeV": 106.75},
           "thermalization": {
               "Gamma_eq_H_is_definition": "T_rh from Gamma=H is reheating-temperature definition, NOT kinetic/chemical equilibrium proof",
               "portal_scatter_estimate": "Gamma_scat ~ n_psi * g^2/(16 pi m_psi^2) * <s>... parametric only; Boltzmann-suppressed for T<<m_psi; without canonical g_psiH value NOT COMPUTABLE",
               "verdict": "NOT COMPUTABLE (full thermalization); BBN Gamma>=Gamma_BBN algebra verified separately"}}
    dump("Q71_T7_THERMAL.json", res)
    add("Q71_T7a", ncoll == 3264, f"collect-only={ncoll} (3264 = Q70 tabani 3263+1skip)")
    return res

def main():
    print("Q71 engine start", flush=True)
    t0()
    bg = BG(LAM)
    # exact-MS normalization for lam=0.02 (self-contained benchmark)
    V0_H = 24 * math.pi**2 * MPL**4 * bg.epsH_star * AS_CANON / bg.F_star
    bg.set_V0(V0_H)
    # scalar MS at pivot (trial)
    Hs = bg.Hstar_GeV; aHstar = math.exp(bg.Nstar) * Hs
    Xf = float(bg.spl["X"](10.0))
    z_phys = math.exp(bg.Nstar) * math.exp(10.0) * math.sqrt(6) * abs(Xf) * MPL
    u_piv = solve_scalar_mode(1.0, bg)
    PR_trial = (1.0 * aHstar)**3 / (2 * math.pi**2) * abs((u_piv / math.sqrt(aHstar)) / z_phys)**2
    V0_MS = V0_H * AS_CANON / PR_trial
    bg.set_V0(V0_MS)
    print(f"V0_MS benchmark: {V0_MS:.5e} (PR/As at epsH norm={PR_trial/AS_CANON:.4f})", flush=True)
    t1(bg)
    post = cosmic_post(bg, tau_max=320.0)
    t2t3t4(bg, post)
    t5(); t6(); t7(bg)
    n_pass = sum(c["pass"] for c in CHECKS)
    dump("Q71_CHECKS.json", {"n": len(CHECKS), "n_pass": n_pass, "checks": CHECKS})
    print(f"DONE {n_pass}/{len(CHECKS)}", flush=True)

if __name__ == "__main__":
    main()
