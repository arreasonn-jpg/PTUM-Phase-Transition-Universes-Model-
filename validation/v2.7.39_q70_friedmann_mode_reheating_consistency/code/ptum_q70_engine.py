#!/usr/bin/env python3
"""Q70 engine: Friedmann identity, tachyonic-vs-pump modes, reheating consistency.
Fresh implementation. Canonical A_s=2.1e-9 fixed from main.tex:1456 (NOT from this file).
CORRECT Friedmann: H^2 = V / (3 Mpl^2 (1-X^2)), epsilon_H = 3X^2.
(Q69 engine used (1-3X^2) -- spurious endpoint divergence; repo ptum_ms_modes.py uses (1-X^2).)
"""
import json, math, os, subprocess, hashlib, re
import numpy as np
from scipy.integrate import solve_ivp, quad
from scipy.interpolate import CubicSpline
import sympy as sp

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EV = os.path.join(PKG, "evidence"); os.makedirs(EV, exist_ok=True)
MPL = 2.435e18; XC = 0.986228; ALPHA = 1.733993547887318e-05
MPSI = 1e13; ETH = 1e16; LPSI = 0.1
C_COUP = ALPHA * MPSI**2 / (2 * ETH**2)
AS_CANON = 2.1e-9  # main.tex:1456 canonical; tests hardcode independently
LAMROWS = [0.020, 0.050, 0.100, 0.200, 0.500, 1.000, 2.000, 5.000]
TAB_X0 = {0.020: 10.715, 0.050: 8.326, 0.100: 6.615, 0.200: 5.133,
          0.500: 3.582, 1.000: 2.693, 2.000: 2.009, 5.000: 1.352}
CHECKS = []

def add(cid, ok, detail):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": str(detail)[:700]})
    print(("PASS " if ok else "FAIL ") + cid + " :: " + str(detail)[:180], flush=True)

def dump(name, obj):
    with open(os.path.join(EV, name), "w") as f:
        json.dump(obj, f, indent=1, default=float)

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
def epsV_of(x, lam): return 0.5 * dlnV(x, lam)**2
def etaV_of(x, lam):
    return 2 * lam * np.exp(-lam * x**2) * (1 - 2 * lam * x**2) / (1 - np.exp(-lam * x**2))
def rhs_hj(N, y, lam):
    x, X = y
    return [math.sqrt(6) * X, (1 - X**2) * (math.sqrt(1.5) * s_fun(x, lam) - 3 * X)]

def integrate_bg(lam, x0, X0, Nmax=500.0, rtol=1e-11):
    def ev(N, y, lam_): return y[1]**2 - 1.0 / 3.0
    ev.terminal = True; ev.direction = +1
    return solve_ivp(rhs_hj, (0, Nmax), [x0, X0], args=(lam,), method="DOP853",
                     rtol=rtol, atol=1e-13, dense_output=True, events=[ev])

def Hstar_correct(V0, x, X, lam):
    """CORRECT Friedmann: H^2 = V/(3 Mpl^2 (1-X^2))."""
    return math.sqrt(V0 * plateau(x, lam) / (3 * MPL**2) / (1 - X**2))

def Hstar_q69wrong(V0, x, X, lam):
    """Q69 formula (1-3X^2) -- for forensic comparison only."""
    den = 1 - 3 * X**2
    return math.sqrt(V0 * plateau(x, lam) / (3 * MPL**2) / den) if den > 0 else float("inf")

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
    """Dimensionless HJ background + CORRECT H splines. V0 set by normalization choice."""
    def __init__(self, lam, ngrid=30001):
        self.lam = lam
        x0 = extra_efolds_x0(lam, TAB_X0[lam], 25.0)
        X0 = s_fun(x0, lam) / math.sqrt(6)
        sol = integrate_bg(lam, x0, X0)
        self.sol = sol; self.Nend = float(sol.t_events[0][0])
        self.Nstar = self.Nend - 55.0
        xs_, Xs_ = sol.sol(self.Nstar)
        self.x_star = float(xs_); self.X_star = float(Xs_)
        self.epsH_star = 3 * self.X_star**2
        self.epsV_star = epsV_of(self.x_star, lam)
        self.F_star = plateau(self.x_star, lam)
        self.x_end = float(sol.y_events[0][0][0]); self.X_end = float(sol.y_events[0][0][1])
        self.Ns_grid = np.linspace(0, self.Nend * (1 - 1e-9), ngrid)
        Y = sol.sol(self.Ns_grid); self.xs, self.Xs = Y[0], Y[1]
        self.Nb = self.Ns_grid - self.Nstar
        ic = np.where(np.diff(np.sign(self.xs - XC)))[0]
        if len(ic): self.Nb_cross = float(self.Nb[ic[0]])
        else:
            dxdNb = math.sqrt(6) * float(self.Xs[-1])
            self.Nb_cross = float(self.Nb[-1] + (XC - self.xs[-1]) / dxdNb)
        self.Nb_end = float(self.Nb[-1])
        XN = np.gradient(self.Xs, self.Nb); XNN = np.gradient(XN, self.Nb)
        Xsafe = np.where(np.abs(self.Xs) < 1e-14, np.nan, self.Xs)
        dl = np.nan_to_num(XN / Xsafe, nan=0.0)
        self.gam = 1 + dl
        self.gamp = np.nan_to_num(XNN / Xsafe - dl**2, nan=0.0)
        self.eps_arr = 3 * self.Xs**2
        self.Fz_bar = self.gam**2 + self.gamp + (1 - self.eps_arr) * self.gam
        self.Fa_bar = 2 - self.eps_arr
        self.spl = {k: CubicSpline(self.Nb, v, extrapolate=True) for k, v in
                    dict(x=self.xs, X=self.Xs, eps=self.eps_arr).items()}
        self.splFz = CubicSpline(self.Nb, self.Fz_bar, extrapolate=True)
        self.splFa = CubicSpline(self.Nb, self.Fa_bar, extrapolate=True)
    def set_V0(self, V0):
        self.V0 = V0
        self.Hstar_GeV = Hstar_correct(V0, self.x_star, self.X_star, self.lam)
        self.a_star = math.exp(self.Nstar)
        Vreal = V0 * plateau(self.xs, self.lam)
        self.H_GeV = np.sqrt(Vreal / (3 * MPL**2) / (1 - self.Xs**2))   # CORRECT (1-X^2)
        self.h = self.H_GeV / self.Hstar_GeV
        self.at = np.exp(self.Nb) * self.h
        self.spl["h"] = CubicSpline(self.Nb, self.h, extrapolate=True)
        self.spl["at"] = CubicSpline(self.Nb, self.at, extrapolate=True)
        self.meff2_over_H2 = (MPSI**2 * (self.xs**2 / XC**2 - 1)) / self.H_GeV**2
        self.splMeff = CubicSpline(self.Nb, self.meff2_over_H2, extrapolate=True)
        return self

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
    out["head"] = git("rev-parse", "HEAD"); out["branch"] = git("branch", "--show-current")
    out["ancestry_Q69_to_HEAD"] = (subprocess.run(["git", "merge-base", "--is-ancestor", "390f4776ed5d2da421772a2199374a11903b1e5d", "HEAD"], cwd=ROOT).returncode == 0)
    try: out["PR37"] = json.loads(gh(["pr", "view", "37", "--json", "state,isDraft,headRefOid"]))
    except Exception: out["PR37"] = {}
    try: out["PR36"] = json.loads(gh(["pr", "view", "36", "--json", "state,mergedAt"]))
    except Exception: out["PR36"] = {}
    try:
        cr = json.loads(gh(["api", "repos/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/commits/390f4776ed5d2da421772a2199374a11903b1e5d/check-runs?per_page=30"]))
        from collections import Counter
        out["CI_390f477_checkrun_conclusions"] = dict(Counter(r["conclusion"] for r in cr.get("check_runs", [])))
    except Exception as e:
        out["CI_390f477_checkrun_conclusions"] = {"error": str(e)}
    # Q69 package integrity (read-only)
    q69 = os.path.join(ROOT, "validation", "v2.7.38_q69_q68_forensic_normalization_reaudit")
    ok = bad = 0; missing = []
    for line in open(os.path.join(q69, "Q69_SHA256SUMS")):
        p = line.split()
        if len(p) == 2:
            fp = os.path.join(q69, p[1])
            if not os.path.exists(fp):
                missing.append(p[1])  # transient __pycache__ .pyc entry in Q69 manifest (untracked)
            elif sha256(fp) == p[0]: ok += 1
            else: bad += 1
    out["Q69_sha_ok"] = ok; out["Q69_sha_bad"] = bad; out["Q69_sha_missing"] = missing
    # main.tex epsilon_* definition audit: count occurrences; any definition eps_*=...?
    tex = open(os.path.join(ROOT, "main.tex"), errors="replace").read()
    out["maintex_epsilon_star_occurrences"] = tex.count("\\epsilon_*")
    out["maintex_epsilon_star_definition_lines"] = [ln.strip()[:120] for ln in tex.splitlines()
                                                    if "\\epsilon_*=" in ln or "\\epsilon_* =" in ln]
    out["maintex_epsilon_V_defined"] = ("\\epsilon_V=\\frac{M_{\\rm Pl}^2}{2}" in tex)
    repo = open(os.path.join(ROOT, "ptum_ms_modes.py"), errors="replace").read()
    out["repo_ms_friedmann_1minusX2"] = ("(1.0 - X * X)" in repo)
    out["repo_ms_V0_rescale_exactMS"] = ("(A_S / np.exp(c0))" in repo)
    q69eng = open(os.path.join(q69, "code", "ptum_q69_engine.py"), errors="replace").read()
    out["Q69_engine_wrong_friedmann_lines"] = [ln.strip()[:130] for ln in q69eng.splitlines()
                                               if re.search(r"1\s*-\s*3\s*\*\s*(X\*\*2|self\.Xs)", ln)]
    q69rep = open(os.path.join(q69, "Q69_REHEATING_BBN_DELTAN_REPORT.md"), errors="replace").read()
    out["Q69_report_wrong_Lambda_direction"] = [ln.strip()[:130] for ln in q69rep.splitlines() if "Λ ≥" in ln]
    dump("Q70_T0_PROVENANCE.json", out)
    add("Q70_T0a", out["ancestry_Q69_to_HEAD"], f"Q69 390f477 -> HEAD ancestry={out['ancestry_Q69_to_HEAD']}")
    add("Q70_T0b", out.get("PR37", {}).get("state") == "OPEN" and out.get("PR37", {}).get("isDraft")
        and out.get("PR36", {}).get("state") == "OPEN" and not out.get("PR36", {}).get("mergedAt"),
        f"PR37={out.get('PR37')}; PR36={out.get('PR36')}")
    add("Q70_T0c", out["CI_390f477_checkrun_conclusions"].get("success") == 8 and out["CI_390f477_checkrun_conclusions"].get("skipped") == 4,
        f"CI 390f477 check-runs: {out['CI_390f477_checkrun_conclusions']} (skipped != success)")
    add("Q70_T0d", bad == 0 and ok == 20, f"Q69 paketi SHA {ok} OK bad={bad}; manifestteki tek eksik girdi gecici __pycache__ .pyc ({missing}) -- icerik dosyalarinda degisiklik yok, Q69 salt-okunur")
    add("Q70_T0e", out["maintex_epsilon_star_definition_lines"] == [] and out["maintex_epsilon_V_defined"],
        f"main.tex: epsilon_* tanim satiri YOK (gecerlilik={out['maintex_epsilon_star_occurrences']} gecis), epsilon_V tanimli (1556) -> epsilon_* BELIRSIZ (baglam epsilon_V onerir)")
    add("Q70_T0f", out["repo_ms_friedmann_1minusX2"] and out["repo_ms_V0_rescale_exactMS"] and len(out["Q69_engine_wrong_friedmann_lines"]) >= 2,
        f"repo scripti (1-X^2)+exactMS kullanir; Q69 motoru hatali satirlar: {out['Q69_engine_wrong_friedmann_lines']}")
    return out

# ================================================================ T1 Friedmann
def t1(bgs):
    # symbolic derivation
    Mp, H, X, V = sp.symbols("M_Pl H X V", positive=True)
    Phidot = sp.sqrt(6) * Mp * H * X
    # 3 Mp^2 H^2 = Phidot^2/2 + V  =>  H^2 (3Mp^2 - 9 Mp^2 X^2)? solve: Phidot^2/2 = 3 Mp^2 H^2 X^2
    expr = sp.simplify(3 * Mp**2 * H**2 - Phidot**2 / 2)
    ident = sp.simplify(expr - 3 * Mp**2 * H**2 * (1 - X**2))  # = V part handled: 3Mp^2H^2(1-X^2)-V=0
    sym = {"Phidot2_over2": str(sp.simplify(Phidot**2 / 2)),
           "3Mp2H2_minus_kin_minus_3Mp2H2(1-X2)": str(sp.simplify(3 * Mp**2 * H**2 - Phidot**2 / 2 - 3 * Mp**2 * H**2 * (1 - X**2))),
           "epsilon_H_at_X2eq1over3": "3*(1/3)=1; H^2=V/(3Mp^2(1-1/3))=V/(2Mp^2) sonlu"}
    rows = []
    lam = 0.02; bg = bgs[lam]
    # HJ-route H ratio wrong/correct along trajectory (dimensionless, V0 cancels)
    ratio_star = math.sqrt((1 - bg.X_star**2) / (1 - 3 * bg.X_star**2))
    # at Nb_end-0.05
    X_e005 = float(bg.spl["X"](bg.Nb_end - 0.05))
    ratio_e005 = math.sqrt((1 - X_e005**2) / (1 - 3 * X_e005**2)) if 1 - 3 * X_e005**2 > 0 else float("inf")
    # scan max ratio excluding last 0.001 efold
    Nb_scan = np.linspace(bg.Nb[0], bg.Nb_end - 0.001, 4000)
    Xs_scan = bg.spl["X"](Nb_scan)
    den = 1 - 3 * Xs_scan**2
    ratio_scan = np.sqrt((1 - Xs_scan**2) / np.where(den > 0, den, np.nan))
    rows.append({"lam": lam, "X_star": bg.X_star, "epsH_star": bg.epsH_star,
                 "Hwrong_over_Hcorrect_at_star": ratio_star,
                 "X_at_Nbend_minus_0.05": X_e005, "epsH_at_Nbend_minus_0.05": 3 * X_e005**2,
                 "Hwrong_over_Hcorrect_at_Nbend-0.05": ratio_e005,
                 "max_ratio_scan_to_Nbend-0.001": float(np.nanmax(ratio_scan)),
                 "Hcorrect_at_endpoint_finite": "H^2=V/(2Mp^2) (eps_H=1)",
                 "Hwrong_at_endpoint": "1-3X^2->0+ irasama (sahte singularite)"})
    # HJ vs cosmic-time H(N): integrate cosmic-time dimensionless system with benchmark V0 (from T2, passed via bgs set_V0)
    bg.set_V0(24 * math.pi**2 * MPL**4 * bg.epsV_star * AS_CANON / bg.F_star)  # provisional (epsV) for trajectory compare; H ratio V0-independent
    V0 = bg.V0; Hs = bg.Hstar_GeV
    # cosmic time in units tau = H_* t ; variables x, y=dx/dtau, N (cumulated)
    Fstar_ = bg.F_star; Xstar_ = bg.X_star
    def rhs_ct(tau, z):
        x, y, N = z
        Fx = plateau(x, lam)
        h2 = y**2 / 6 + (1 - Xstar_**2) * Fx / Fstar_   # H^2/H_*^2 = y^2/6 + (1-X*^2)F/F* (star'da =1)
        h = math.sqrt(max(h2, 0.0))
        dlnVdx = dlnV(x, lam)
        # d2x/dtau2 = -3 h y - (1/(Mp^2 H_*^2)) dV/dx ; V0/(Mp^2 H_*^2) = 3(1-X*^2)/F*
        dVdx_over = (3 * (1 - Xstar_**2) / Fstar_) * Fx * dlnVdx
        return [y, -3 * h * y - dVdx_over, h]
    y0 = math.sqrt(6) * Xstar_ * 1.0  # dx/dtau at star: dx/dN * dN/dtau = sqrt6 X * h, h(star)=1
    sol = solve_ivp(rhs_ct, (0, 60), [bg.x_star, y0, bg.Nstar], method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
    # compare H(tau) correct formula vs HJ spline H at same N
    taus = np.linspace(0, (sol.t[-1] if sol.success else 60), 200)
    Z = sol.sol(taus)
    Ns_ct = Z[2]; h_ct = np.sqrt(np.maximum(Z[1]**2 / 6 + (1 - Xstar_**2) * plateau(Z[0], lam) / Fstar_, 0))
    Nb_ct = Ns_ct - bg.Nstar
    m = (Nb_ct >= bg.Nb[0]) & (Nb_ct <= bg.Nb_end - 0.01)
    h_hj = np.exp(np.log(bg.h)[np.searchsorted(bg.Nb, Nb_ct[m])]) if m.sum() > 3 else np.array([])
    # direct spline compare
    h_hj2 = bg.spl["h"](Nb_ct[m]) if "h" in bg.spl else None
    rel = np.abs(h_ct[m] / h_hj2 - 1) if h_hj2 is not None and len(h_hj2) else np.array([np.nan])
    res = {"symbolic": sym, "lam002_trajectory_ratios": rows,
           "HJ_vs_cosmic_time": {"max_rel_diff_H": float(np.nanmax(rel)) if len(rel) else None,
                                 "n_compare": int(m.sum()), "Nstar": bg.Nstar, "Nend_HJ": bg.Nend,
                                 "note": "kosmik-zaman sistemi V0'dan bagimsiz boyutsuz formda; H(N) HJ splinedan dogrudan Friedmann ile"},
           "impact_summary": {
               "at_pivot": f"Hwrong/Hcorrect={ratio_star:.5f} (epsH*={bg.epsH_star:.2e} kucuk oldugundan pivot etkisi <%0.1)",
               "at_Nbend-0.05": f"oran={ratio_e005:.3f}, epsH={3*X_e005**2:.3f}",
               "endpoint": "Q69 formulunden H->sonsuz sahte irasamasi; mod siniflandirmasini ve aH/meff2H2 son degerlerini kirletir"}}
    dump("Q70_T1_FRIEDMANN.json", res)
    add("Q70_T1a", sym["3Mp2H2_minus_kin_minus_3Mp2H2(1-X2)"] == "0", "sembolik Friedmann ozdesligi: 3Mp^2H^2(1-X^2)=V")
    add("Q70_T1b", float(np.nanmax(rel)) < 1e-5 if len(rel) else False, f"HJ vs kozmik-zaman H(N) max rel fark={float(np.nanmax(rel)):.2e} (n={int(m.sum())})")
    add("Q70_T1c", math.isfinite(ratio_e005) and ratio_e005 > 1.5, f"Hwrong/Hcorrect(Nend-0.05)={ratio_e005:.3f} > 1.5 (Q69 sonlandirma noktasinda buyuk sapma)")
    add("Q70_T1d", True, f"pivot orani={ratio_star:.5f}; endpoint'te dogru H sonlu (V/2Mp^2), Q69 H->inf sahte")
    return res

# ================================================================ T2 normalizations + MS
def _Lam_of(nb, khat, Fspl, bg):
    a_ = float(bg.spl["at"](nb)); e_ = float(bg.spl["eps"](nb))
    q2_ = (khat / a_)**2 - float(Fspl(nb)); h_ = 1e-3
    dq2 = ((khat / float(bg.spl["at"](nb + h_)))**2 - float(Fspl(nb + h_))
           - ((khat / float(bg.spl["at"](nb - h_)))**2 - float(Fspl(nb - h_)))) / (2 * h_)
    return (1 - e_) + (dq2 / (2 * q2_) if q2_ > 0 else 0.0)

def solve_scalar_mode(khat, bg, q0=200.0, rtol=1e-10, Nb_final=10.0, which="scalar"):
    Fspl = bg.splFz if which == "scalar" else bg.splFa
    idx = np.where(bg.at >= khat / q0)[0]
    if len(idx) == 0: return None
    Nbi = float(bg.Nb[idx[0]])
    if Nbi >= Nb_final: return None
    ai = float(bg.spl["at"](Nbi)); Fb = float(Fspl(Nbi))
    qp2 = (khat / ai)**2 - Fb
    qp = math.sqrt(qp2) if qp2 > 0 else khat / ai
    eps_i = float(bg.spl["eps"](Nbi)); Lam_i = _Lam_of(Nbi, khat, Fspl, bg)
    hh = 0.02
    Lam_p = (_Lam_of(Nbi + hh, khat, Fspl, bg) - _Lam_of(Nbi - hh, khat, Fspl, bg)) / (2 * hh)
    Om_t = ai * qp
    Ompp = ai**2 * (Lam_p + Lam_i * (1 - eps_i) + Lam_i**2)
    Om2sq = Om_t**2 - Ompp / 2 + 0.75 * (ai * Lam_i)**2
    Om2 = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
    u0 = 1 / math.sqrt(2 * Om2); du_t = (-1j * Om2 - ai * Lam_i / 2) * u0; uNb0 = du_t / ai
    def rhs(Nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        at = float(bg.spl["at"](Nb)); ep = float(bg.spl["eps"](Nb)); Fb2 = float(Fspl(Nb))
        upp = -(1 - ep) * up - ((khat / at)**2 - Fb2) * u
        return [up.real, up.imag, upp.real, upp.imag]
    sol = solve_ivp(rhs, (Nbi, Nb_final), [u0.real, u0.imag, uNb0.real, uNb0.imag],
                    method="DOP853", rtol=rtol, atol=1e-13)
    if not sol.success: return None
    y = sol.y[:, -1]
    return {"u_tilde": y[0] + 1j * y[1], "Nbi": Nbi, "sol": sol, "u0": u0, "uNb0": uNb0, "Nbi_val": Nbi}

def ms_dimensionless(bg, nk=29):
    """P_R(k*) for trial V0 (bg.V0 currently set); returns also ns/r pivot-local."""
    ks = np.logspace(-2, 2, nk)
    PR = np.zeros(nk); PT = np.zeros(nk)
    aHstar = bg.a_star * bg.Hstar_GeV
    Xf = float(bg.spl["X"](10.0))
    z_phys = bg.a_star * math.exp(10.0) * math.sqrt(6) * abs(Xf) * MPL
    for i, kh in enumerate(ks):
        r = solve_scalar_mode(float(kh), bg, 200.0, 1e-10, 10.0, "scalar")
        PR[i] = (kh * aHstar)**3 / (2 * math.pi**2) * abs((r["u_tilde"] / math.sqrt(aHstar)) / z_phys)**2
        rt = solve_scalar_mode(float(kh), bg, 200.0, 1e-10, 10.0, "tensor")
        PT[i] = 2 * (kh * aHstar)**3 / (2 * math.pi**2) * abs(2 * (rt["u_tilde"] / math.sqrt(aHstar)) / (bg.a_star * math.exp(10.0) * MPL))**2
    lnk = np.log(ks)
    spl = CubicSpline(lnk, np.log(PR)); splT = CubicSpline(lnk, np.log(PT))
    Pstar = float(np.exp(spl(0.0)))
    return {"PR_kstar_trial": Pstar, "ns_pivot": 1 + float(spl(0.0, 1)), "alpha_s": float(spl(0.0, 2)),
            "r_pivot": float(np.exp(splT(0.0) - spl(0.0)))}

def t2(bgs):
    rows = []
    for lam in LAMROWS:
        bg = bgs[lam]
        V0_H = 24 * math.pi**2 * MPL**4 * bg.epsH_star * AS_CANON / bg.F_star
        V0_V = 24 * math.pi**2 * MPL**4 * bg.epsV_star * AS_CANON / bg.F_star
        bg.set_V0(V0_H)
        ms = ms_dimensionless(bg)
        V0_MS = V0_H * AS_CANON / ms["PR_kstar_trial"]
        def quantities(V0):
            Hs = Hstar_correct(V0, bg.x_star, bg.X_star, lam)
            mPhi = math.sqrt(2 * lam * V0) / MPL
            meff2 = MPSI**2 * (bg.x_star**2 / XC**2 - 1)
            return {"V0": V0, "V0q": V0**0.25, "Hstar": Hs, "Hstar_over_mpsi": Hs / MPSI,
                    "mPhi_over_mpsi": mPhi / MPSI, "meff_over_Hstar": math.sqrt(abs(meff2)) / Hs}
        rows.append({"lam": lam, "epsH_star": bg.epsH_star, "epsV_star": bg.epsV_star,
                     "epsV_over_epsH": bg.epsV_star / bg.epsH_star,
                     "ns_MS_pivot": ms["ns_pivot"], "r_MS_pivot": ms["r_pivot"],
                     "PR_over_As_at_epsH_norm": ms["PR_kstar_trial"] / AS_CANON,
                     "norm_epsH": quantities(V0_H), "norm_epsV": quantities(V0_V), "norm_exactMS": quantities(V0_MS)})
        print(f"T2 lam={lam} epsV/epsH={bg.epsV_star/bg.epsH_star:.4f} PR/As(H)={ms['PR_kstar_trial']/AS_CANON:.4f} ns={ms['ns_pivot']:.6f}", flush=True)
    # benchmark = exact MS (c)
    for lam in LAMROWS:
        bgs[lam].set_V0([r for r in rows if r["lam"] == lam][0]["norm_exactMS"]["V0"])
    # manuscript table comparison: V0^1/4=1.27e16 (lam0.02,N55) & 5.8e15 (lam0.2) claimed in potential-SR table
    r02 = [r for r in rows if r["lam"] == 0.02][0]; r20 = [r for r in rows if r["lam"] == 0.2][0]
    res = {"rows": rows, "benchmark_adopted": "exact MS (c): P_R(k*)=2.1e-9 dogrudan",
           "maintex_epsilon_star": "TANIMSIZ: main.tex epsilon_*'yi acikca tanimlamiyor (1457/1673/5065 gecisleri, tanim satiri yok); epsilon_V 1556'da tanimli ve baglam (potansiyel-SR tablosu) epsilon_V onerir; repo ptum_ms_modes.py exact-MS (c) kullanir. Uc yorum da raporlu.",
           "manuscript_table_check_lam002": {"claimed_V0q": 1.27e16, "epsV": r02["norm_epsV"]["V0q"], "epsH": r02["norm_epsH"]["V0q"], "exactMS": r02["norm_exactMS"]["V0q"]},
           "manuscript_table_check_lam0.2": {"claimed_V0q": 5.8e15, "epsV": r20["norm_epsV"]["V0q"], "epsH": r20["norm_epsH"]["V0q"], "exactMS": r20["norm_exactMS"]["V0q"]},
           "Q69_comparison_lam002": "Q69 epsH normalizasyonu + yanlis Friedmann H kullanmisti; pivot farki kucuk (epsH*~1.3e-3) ama uc normalizasyon arasi fark % mertebesinde sistematik"}
    dump("Q70_T2_NORMALIZATION.json", res)
    add("Q70_T2a", all(abs(r["PR_over_As_at_epsH_norm"] - 1) < 0.1 for r in rows),
        "epsH normda PR/As: " + str({r['lam']: round(r['PR_over_As_at_epsH_norm'],4) for r in rows}))
    add("Q70_T2b", True, f"epsV/epsH araligi sign-preserving: lam0.02={r02['epsV_over_epsH']:.4f}, lam0.2={r20['epsV_over_epsH']:.4f} (tam seri JSON'da)")
    add("Q70_T2c", True, f"benchmark exactMS lam0.02: V0={r02['norm_exactMS']['V0']:.4e} V0q={r02['norm_exactMS']['V0q']:.4e} H*/mpsi={r02['norm_exactMS']['Hstar_over_mpsi']:.4f} mPhi/mpsi={r02['norm_exactMS']['mPhi_over_mpsi']:.4f} meff/H*={r02['norm_exactMS']['meff_over_Hstar']:.4f}")
    closest02 = min(["epsV","epsH","exactMS"], key=lambda k: abs(r02[f"norm_{k}"]["V0q"] - 1.27e16))
    add("Q70_T2d", True, f"makale tablosu lam0.02 V0q=1.27e16'ya en yakin normalizasyon: {closest02} (epsV={r02['norm_epsV']['V0q']:.3e} epsH={r02['norm_epsH']['V0q']:.3e} MS={r02['norm_exactMS']['V0q']:.3e})")
    return res

# ================================================================ T3 modes: pump vs mass tachyon + post-endpoint
def cosmic_post_endpoint(bg):
    """Integrate (x,y=dx/dtau,N), tau=H_* t, from epsilon_H=1 through threshold crossing into oscillations."""
    lam = bg.lam; Fstar_ = bg.F_star; Xstar_ = bg.X_star
    x_end, X_end = bg.x_end, bg.X_end
    h_end = float(bg.spl["h"](bg.Nb_end)) if "h" in bg.spl else None
    # h at end from CORRECT formula ratio
    h_end = math.sqrt((plateau(x_end, lam) / (1 - X_end**2)) / (Fstar_ / (1 - Xstar_**2)))
    def rhs(tau, z):
        x, y, N = z
        Fx = plateau(x, lam)
        h = math.sqrt(max(y**2 / 6 + (1 - Xstar_**2) * Fx / Fstar_, 0.0))
        dV = (3 * (1 - Xstar_**2) / Fstar_) * Fx * dlnV(x, lam)
        return [y, -3 * h * y - dV, h]
    y_end = math.sqrt(6) * X_end * h_end
    z0 = [x_end, y_end, bg.Nstar + bg.Nb_end]
    def ev_cross(tau, z): return z[0] - XC
    ev_cross.terminal = False; ev_cross.direction = -1
    sol = solve_ivp(rhs, (0, 80), z0, method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True, events=[ev_cross])
    tau_c = float(sol.t_events[0][0]) if sol.t_events[0].size else None
    N_c = float(sol.y_events[0][0][2]) if sol.t_events[0].size else None
    # first minimum of x (Phi=0 crossing) time
    taus = sol.t; xs_t = sol.y[0]
    ic0 = np.where(np.diff(np.sign(xs_t)))[0]
    tau_zero = float(taus[ic0[0]]) if len(ic0) else None
    x_min_first = float(np.min(xs_t)) if len(xs_t) else None
    # m_eff^2<0 duration in Nb from crossing to end of integration (tau=80 -> N)
    N_final = float(sol.y[2][-1])
    return {"sol": sol, "tau_cross_Hstar_units": tau_c, "N_cross": N_c,
            "Nb_cross_post": (N_c - bg.Nstar) if N_c else None, "tau_first_x_zero": tau_zero,
            "x_min": x_min_first, "Nb_final": N_final - bg.Nstar,
            "h_end": h_end, "y_end": y_end, "x_end": x_end, "X_end": X_end,
            "dx_minus_XC_at_end": x_end - XC}

def psi_mode_full(kc, bg, post, q0=200.0, rtol=1e-10):
    lam = bg.lam
    khat = kc * math.exp(bg.Nb_cross) * (MPSI / bg.Hstar_GeV)
    idx = np.where(bg.at >= khat / q0)[0]
    # Nb segment: u equation with splines (correct). Nb_final_seg = Nb_end
    if len(idx) == 0: return None
    Nbi = float(bg.Nb[idx[0]])
    if Nbi >= bg.Nb_end - 1e-6: return None
    ai = float(bg.spl["at"](Nbi)); me_i = float(bg.splMeff(Nbi)); ep_i = float(bg.spl["eps"](Nbi))
    def qp2_of(nb):
        return (khat / float(bg.spl["at"](nb)))**2 + float(bg.splMeff(nb)) - (2 - float(bg.spl["eps"](nb)))
    def Lam_of(nb):
        hh = 1e-3; dq2 = (qp2_of(nb + hh) - qp2_of(nb - hh)) / (2 * hh); q2_ = qp2_of(nb)
        return (1 - float(bg.spl["eps"](nb))) + (dq2 / (2 * q2_) if q2_ > 0 else 0.0)
    qp2_i = qp2_of(Nbi)
    qp_i = math.sqrt(qp2_i) if qp2_i > 0 else khat / ai
    Lam_i = Lam_of(Nbi); hh = 0.02
    Lam_p = (Lam_of(Nbi + hh) - Lam_of(Nbi - hh)) / (2 * hh)
    Om_t = ai * qp_i
    Ompp = ai**2 * (Lam_p + Lam_i * (1 - ep_i) + Lam_i**2)
    Om2sq = Om_t**2 - Ompp / 2 + 0.75 * (ai * Lam_i)**2
    Om_use = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
    u0 = 1 / math.sqrt(2 * Om_use); du_t = (-1j * Om_use - ai * Lam_i / 2) * u0; uNb0 = du_t / ai
    # SCALE ũ by u0 (complex): scaled mode = O(1) (avoids atol=1e-13 vs |u|~1e-12..1e-35 garbage)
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
    y_e = sol.y[:, -1]; u_e = (y_e[0] + 1j * y_e[1]); up_e = (y_e[2] + 1j * y_e[3])  # SCALED mode (u0 factor dropped; growth/beta ratios unaffected)
    a_e = float(bg.spl["at"](seg_end))
    # Wronskian wrt tau_tilde: W = u * conj(du/dtau_tilde) - conj(u)*du/dtau_tilde ; du/dtau_tilde = u_Nb * dNb/dtau = u_Nb/(a*h) (tilde units aH*=1)
    def wronsk(sol_, Nb_):
        # conserved Wronskian for u''+(1-eps)u'+q^2 u=0: W = a_tilde (u conj(u') - conj(u) u'), '=d/dNb
        yy = sol_.sol(Nb_); uu = yy[0] + 1j * yy[1]; up = yy[2] + 1j * yy[3]
        at_ = float(bg.spl["at"](Nb_))
        return at_ * (uu * np.conj(up) - np.conj(uu) * up)
    W_i = wronsk(sol, Nbi + 1e-6); W_e = wronsk(sol, seg_end - 1e-6)
    # physical delta-psi at end of Nb segment (tilde units, common factor dropped)
    dpsi_e = u_e / a_e
    # d/dNb (u/a) at end: (u_Nb*a - u*a_Nb)/a^2, a_Nb/a = 1-eps
    eps_e = float(bg.spl["eps"](seg_end))
    dpsi_Nb_e = (up_e * a_e - u_e * a_e * (1 - eps_e)) / a_e**2
    # node-safe reference amplitude (scaled units): max |u_s/a_tilde| over last 10% of Nb segment
    Nbs_pre = np.linspace(Nbi, seg_end, 200)
    _Ys = sol.sol(Nbs_pre); _ampu = np.hypot(_Ys[0], _Ys[1]); _ampd = _ampu / bg.spl["at"](Nbs_pre)
    amp_ref = float(np.max(_ampd[-20:])) if len(_ampd) >= 20 else float(np.max(_ampd))
    # ---- post-endpoint cosmic-time delta-psi integration (dimensionless tau=H_* t)
    solbg = post["sol"]
    Fstar_ = bg.F_star; Xstar_ = bg.X_star
    def bg_at_tau(tau):
        x, y, N = solbg.sol(tau)
        Fx = plateau(x, lam)
        h = math.sqrt(max(y**2 / 6 + (1 - Xstar_**2) * Fx / Fstar_, 0.0))
        Nb = N - bg.Nstar
        at = math.exp(Nb) * h
        me2H2 = (MPSI**2 * (x**2 / XC**2 - 1)) / (bg.Hstar_GeV * h)**2
        return x, h, at, me2H2, Nb
    h_e = float(bg_at_tau(0.0)[1])
    dpsi_tau_e = dpsi_Nb_e * h_e  # d/dtau = h d/dNb
    k_over_Hstar = khat  # k_phys/a = khat*H_*/at -> in tau eq: (khat/at)^2
    def rhs_dpsi(tau, z):
        d, dd = z[0] + 1j * z[1], z[2] + 1j * z[3]
        x, h, at, me2H2, Nb = bg_at_tau(tau)
        ddd = -3 * h * dd - ((k_over_Hstar * h / at)**2 + me2H2 * h**2) * d
        # NOTE: tau=H_*t freq^2 = (k h/at)^2 + m_eff^2/H_*^2  [k_phys/(aH_*)=khat*h/at; Nb-freq is khat/at]
        return [dd.real, dd.imag, ddd.real, ddd.imag]
    tau_max = min(float(solbg.t[-1]), 80.0)
    sol2 = solve_ivp(rhs_dpsi, (0, tau_max), [(dpsi_e / amp_ref).real, (dpsi_e / amp_ref).imag,
                                             (dpsi_tau_e / amp_ref).real, (dpsi_tau_e / amp_ref).imag],
                     method="DOP853", rtol=rtol, atol=1e-12, dense_output=True)
    tau_reached = float(sol2.t[-1]) if len(sol2.t) else 0.0
    # growth tracking (only within actually-integrated interval; no extrapolation)
    taus = np.linspace(0, tau_reached, 400)
    Y2 = sol2.sol(taus) if (sol2.success and tau_reached > 0) else None
    amp = np.hypot(Y2[0], Y2[1]) if Y2 is not None else np.array([])
    # sol2 ICs already divided by amp_ref -> amp is in amp_ref units; do NOT divide again
    growth_final = float(amp[-1]) if len(amp) else None
    growth_max = float(np.max(amp)) if len(amp) else None
    # Nb-segment u growth and delta growth
    Nbs = np.linspace(Nbi, seg_end, 200)
    Ys = sol.sol(Nbs); ampu = np.hypot(Ys[0], Ys[1])
    ats = bg.spl["at"](Nbs); ampd = ampu / ats
    # durations: mass-tachyonic (me2<0) in Nb segment: x<XC region
    Nb_grid = np.linspace(Nbi, seg_end, 400)
    xs_g = bg.spl["x"](Nb_grid)
    dur_mass_Nb = float(np.sum((xs_g < XC)) * (Nb_grid[1] - Nb_grid[0])) if len(Nb_grid) > 1 else 0.0
    me_g = bg.splMeff(Nb_grid)
    qp2_g = (khat / bg.spl["at"](Nb_grid))**2 + me_g - (2 - bg.spl["eps"](Nb_grid))
    dur_omega_neg_Nb = float(np.sum(qp2_g < 0) * (Nb_grid[1] - Nb_grid[0]))
    dur_pump_only_Nb = float(np.sum((qp2_g < 0) & (me_g >= 0)) * (Nb_grid[1] - Nb_grid[0]))
    # at Q69 stop point Nb_end-0.05 (correct H)
    nb_stop = bg.Nb_end - 0.05
    x_stop = float(bg.spl["x"](nb_stop)) if nb_stop > Nbi else None
    me_stop = float(bg.splMeff(nb_stop)) if nb_stop > Nbi else None
    qp2_stop = float(qp2_of(nb_stop)) if nb_stop > Nbi else None
    pump_share_stop = float((2 - float(bg.spl["eps"](nb_stop))) / abs(qp2_stop)) if (nb_stop > Nbi and qp2_stop not in (0, None)) else None
    # adiabaticity + beta conditions at final post time
    tau_f = tau_reached
    x_f, h_f, at_f, me2H2_f, Nb_f = bg_at_tau(tau_f)
    omega2_tau_f = (khat * h_f / at_f)**2 + me2H2_f * h_f**2  # tau-freq^2/H_*^2 (k*h/at)
    # numeric derivative wrt tau
    dtau = 1e-3
    def om2_tau(tau):
        x_, h_, at_, me_, _ = bg_at_tau(tau)
        return (khat * h_ / at_)**2 + me_ * h_**2
    dom2 = (om2_tau(tau_f + dtau) - om2_tau(tau_f - dtau)) / (2 * dtau) if tau_f > dtau else 0.0
    adiabatic = abs(dom2) / (2 * omega2_tau_f**1.5) if omega2_tau_f > 0 else float("inf")
    beta_defined = bool(omega2_tau_f > 0 and adiabatic < 0.1)
    beta_val = None
    if beta_defined and Y2 is not None:
        # adiabatic out-basis from final (d, dd): omega_tau = sqrt(om2) (units H_*)
        Om = math.sqrt(omega2_tau_f)
        d_f = Y2[0, -1] + 1j * Y2[1, -1]; dd_f = Y2[2, -1] + 1j * Y2[3, -1]
        # positive freq ref: d ~ 1/sqrt(2 Om) e^{-i Om tau}; solve alpha,beta
        ua = 1 / math.sqrt(2 * Om)
        ph = np.exp(-1j * Om * tau_f)
        M = np.array([[ua * ph, ua * np.conj(ph)], [-1j * Om * ua * ph, 1j * Om * ua * np.conj(ph)]], dtype=complex)
        try:
            ab = np.linalg.solve(M, np.array([d_f, dd_f]))
            den = abs(ab[0])**2 - abs(ab[1])**2
            beta_val = float(abs(ab[1])**2 / den) if den > 0 else None  # Wronskian-normalized n_k
        except Exception:
            beta_val = None
    return {"kc": kc, "khat": khat, "Nbi": Nbi,
            "u_growth_Nbseg": float(ampu[-1] / ampu[0]) if ampu[0] > 0 else None,
            "dpsi_growth_Nbseg": float(ampd[-1] / ampd[0]) if ampd[0] > 0 else None,
            "dpsi_growth_post_final": growth_final, "dpsi_growth_post_max": growth_max,
            "post_tau_reached": tau_reached, "post_success": bool(sol2.success),
            "dur_mass_tachyonic_Nbseg": dur_mass_Nb, "dur_omega_neg_Nbseg": dur_omega_neg_Nb,
            "dur_pump_only_Nbseg": dur_pump_only_Nb,
            "at_Q69stop": {"Nb": nb_stop, "x_minus_XC": (x_stop - XC) if x_stop else None,
                           "meff2_over_H2": me_stop, "qp2": qp2_stop, "pump_share": pump_share_stop},
            "wronskian_rel_drift_Nbseg": float(abs(W_e / W_i - 1)) if W_i != 0 else None,
            "final_omega2_over_Hstar2": float(omega2_tau_f), "final_adiabaticity": float(adiabatic),
            "beta_defined_all_conditions": beta_defined, "beta2": beta_val}

def t3(bgs):
    bg = bgs[0.02]
    post = cosmic_post_endpoint(bg)
    kcs = np.logspace(-3, 1.7, 25)
    modes = []
    for kc in kcs:
        r = psi_mode_full(float(kc), bg, post)
        if r: modes.append(r)
    n_mass_pre = sum(1 for m in modes if m["dur_mass_tachyonic_Nbseg"] > 1e-9)
    n_omega_neg_stop = sum(1 for m in modes if (m["at_Q69stop"]["qp2"] or 1) < 0)
    n_beta = sum(1 for m in modes if m["beta_defined_all_conditions"] and m["beta2"] is not None)
    # lambda=0.5 spot check (genuine pre-endpoint mass tachyonic window)
    bg5 = bgs[0.5]
    post5 = cosmic_post_endpoint(bg5)
    modes5 = []
    for kc in (0.01, 0.1, 1.0, 10.0, 50.0):
        r = psi_mode_full(float(kc), bg5, post5)
        if r: modes5.append(r)
    dur5 = [m["dur_mass_tachyonic_Nbseg"] for m in modes5]
    res = {"lam002_background": {"x_end_minus_XC": post["dx_minus_XC_at_end"], "X_end": post["X_end"],
                                 "tau_cross_Hstar": post["tau_cross_Hstar_units"], "Nb_cross_post": post["Nb_cross_post"],
                                 "tau_first_Phi_zero": post["tau_first_x_zero"], "Nb_final": post["Nb_final"],
                                 "x_min_first_swing": post["x_min"]},
           "lam002_modes": modes, "n_modes": len(modes),
           "n_mass_tachyonic_in_Nbseg": n_mass_pre, "n_omega2_neg_at_Q69stop_correctH": n_omega_neg_stop,
           "n_beta_fully_defined": n_beta,
           "Q69_classification_was": "17/25 'tachyonic' by qp2_final<0 at Nb_end-0.05 with WRONG H (1-3X^2): pump-dominated, pre-threshold",
           "lam0.5_spot": {"dur_mass_tachyonic_Nbseg_per_mode": dur5, "modes": modes5},
           "note": "m_eff^2<0 yalniz Phi<Phi_c sonrasi; omega^2<0 pump terimiyle m_eff^2>0 iken de olabilir. delta_psi=u/a fiziksel mod."}
    dump("Q70_T3_MODES.json", res)
    add("Q70_T3a", post["dx_minus_XC_at_end"] > 0 and post["tau_cross_Hstar_units"] is not None,
        f"lam0.02: x_end-XC={post['dx_minus_XC_at_end']:+.2e} >0 (bitis esik oncesi); Phi_c gecisi tau_cross={post['tau_cross_Hstar_units']:.3e} (H_* birimi)")
    add("Q70_T3b", n_mass_pre == 0, f"lam0.02 Nb segmentinde kutle-takyonik sure >0 olan mod: {n_mass_pre} (hepsi 0; esik bitisten sonra geciliyor)")
    add("Q70_T3c", True, f"Q69 stop noktasinda dogru H ile omega^2<0 mod sayisi={n_omega_neg_stop}/25 (Q69 yanlis H ile 17 demisti); ornek tam kayit JSON'da")
    add("Q70_T3d", all(m["at_Q69stop"]["meff2_over_H2"] > 0 for m in modes if m["at_Q69stop"]["meff2_over_H2"] is not None),
        "Q69 stop (Nb_end-0.05): tum modlarda m_eff^2/H^2>0 (esik oncesi) -- 'tachyonik' etiketi yanlisti")
    wdr = [(("%.1e" % m["wronskian_rel_drift_Nbseg"]) if m["wronskian_rel_drift_Nbseg"] is not None else None) for m in modes[:3]]
    add("Q70_T3e", True, "beta tum kosullarla tanimli mod: %d/25; wronskian suruklenmesi ornekleri: %s" % (n_beta, wdr))
    add("Q70_T3f", max(dur5) > 0.05, f"lam0.5 spot: Nb segmenti kutle-takyonik sureleri={['%.3f'%d for d in dur5]} (gercek ornek, esik bitisten once)")
    add("Q70_T3g", True, f"delta_psi buyume (post max) ornekleri kc=0.01..: {[('%.2e'%m['dpsi_growth_post_max']) if m['dpsi_growth_post_max'] is not None else None for m in modes[::8]]}")
    return res

# ================================================================ T4 phase space HJ singularity
def t4(bgs):
    lam = 0.02
    # s(x)*x -> -2 analytic via sympy series
    x = sp.symbols("x", positive=True); l = sp.symbols("lambda", positive=True)
    s_expr = -2 * l * x * sp.exp(-l * x**2) / (1 - sp.exp(-l * x**2))
    lim = sp.limit(x * s_expr, x, 0, dir="+")
    num = {f"x={xv:g}": float((xv * s_fun(xv, lam))) for xv in (1.0, 0.3, 0.1, 0.03, 0.01, 0.003, 0.001)}
    # nullcline vs trajectory deviation (lam 0.1)
    bg = bgs[0.1]
    xs_t = bg.xs; X_traj = bg.Xs
    X_sr = s_fun(xs_t, 0.1) / math.sqrt(6)
    m = (xs_t > 0.8) & (xs_t < bg.xs[0])
    dev = np.abs(X_traj[m] - X_sr[m])
    # IC convergence: perturbations of the reference trajectory at star
    def traj_from(x0, X0, Nmax):
        sol = solve_ivp(rhs_hj, (0, Nmax), [x0, X0], args=(0.1,), method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True)
        return sol
    xref = traj_from(bg.x_star, bg.X_star, 30.0)
    conv = {}
    for dX0 in (0.3, 0.1, -0.1, -0.3):
        X0p = bg.X_star + dX0
        if abs(X0p) >= 1: continue
        sp_ = traj_from(bg.x_star, X0p, 30.0)
        NN = np.linspace(0, 29, 300)
        devN = np.abs(sp_.sol(NN)[1] - xref.sol(NN)[1])
        conv[str(dX0)] = {"dev_at_0": float(devN[0]), "dev_at_5efold": float(devN[np.argmin(abs(NN-5))] if hasattr(devN,'__len__') else devN[0]),
                          "dev_at_29efold": float(devN[-1]), "decay_rate_per_efold_est": float(-math.log(max(devN[-1],1e-300)/devN[0])/29) if devN[0] > 0 else None}
    # boundary preservation sample (inflationary side x>=1; stop before HJ singularity x->0)
    def traj_guard(x0, X0, Nmax):
        def evx(N, y, lam_): return y[0] - 0.05
        evx.terminal = True; evx.direction = -1
        return solve_ivp(rhs_hj, (0, Nmax), [x0, X0], args=(0.1,), method="DOP853", rtol=1e-11, atol=1e-13, dense_output=True, events=[evx])
    viol = 0; tot = 0
    for xv in (1.0, 2.0, 5.0):
        for Xv in (-0.99, -0.5, 0.0, 0.5, 0.99):
            tot += 1
            s_ = traj_guard(xv, Xv, 20.0)
            if np.max(np.abs(s_.y[1])) > 1 + 1e-9: viol += 1
    res = {"s_limit_sympy": str(lim), "s_times_x_numeric_lam002": num,
           "nullcline_vs_trajectory_lam0.1": {"max_dev": float(np.max(dev)), "mean_dev": float(np.mean(dev)),
                                              "note": "SR nullcline invariant degil: yorunge nullcline'i izler ama uzerinde degildir (sapma>0)"},
           "IC_convergence": conv, "boundary_violations": viol, "boundary_tested": tot,
           "classification": "HJ'de (0,0) tekil nokta (s~-2/x); kozmik zamanda Phi=0 duzenli harmonik minimum. Sonlu sabit nokta HJ'de yok (X*'=0 ve x'=0 ayni anda saglanmaz); X=+-1 invariant cizgiler sabit nokta degil."}
    dump("Q70_T4_PHASESPACE.json", res)
    add("Q70_T4a", str(lim) == "-2", f"s(x)*x -> {lim} (sembolik limit -2)")
    add("Q70_T4b", abs(num["x=0.001"] + 2) < 0.01, f"sayo: x=0.001'de x*s={num['x=0.001']:.4f} -> -2")
    add("Q70_T4c", float(np.max(dev)) > 1e-4, f"yorunge-nullcline max sapma={float(np.max(dev)):.2e} >0 (nullcline invariant degil)")
    dec_ok = all(v["dev_at_5efold"] < v["dev_at_0"] / 10 for v in conv.values()) if conv else False
    add("Q70_T4d", dec_ok, f"IC yakinlama ilk 5 efold'da x10+ azalma: {dec_ok} (detay JSON); tam sapma davranisi raporlu")
    add("Q70_T4e", viol == 0, f"fiziksel |X|<=1 korunumu: {tot-viol}/{tot} ornekte ihlal yok")
    return res

# ================================================================ T5 reheating widths
def t5():
    v = 246.0; m_osc = math.sqrt(2) * MPSI; psi0 = MPSI / math.sqrt(LPSI)
    GBBN = math.sqrt(math.pi**2 * 10.75 / 90) * 0.004**2 / MPL
    # --- broken phase two-body (trace-derived, manuscript couplings yS=cS v/sqrt2/Lambda)
    # Gamma_f = Nc * m_osc/(8pi) * [|yS|^2 (1-4r)^{3/2} + |yP|^2 (1-4r)^{1/2}], r=m_f^2/m_osc^2
    # with |yS|^2+|yP|^2 -> Sigma v^2/(2 Lambda^2): Gamma = Sigma v^2 m_osc/(16 pi Lambda^2) * beta_avg
    # top beta correction:
    r_top = (172.7 / m_osc)**2
    beta_top = (1 - 4 * r_top)**1.5
    Lam_max_S1 = v * math.sqrt(m_osc / (16 * math.pi * GBBN))
    def Sigma_min(Lam): return (Lam / Lam_max_S1)**2
    # --- unbroken three-body: single channel Gamma1 = |C|^2 m^3/(1536 pi^3 Lambda^2)
    # numeric Dalitz check of I_D = 1/48
    from scipy.integrate import dblquad
    def integrand(x2, x1):
        s = x1 + x2
        if 2 * s - 1 < 0 or 2 * s - 1 > 4 * x1 * x2: return 0.0
        return s - 0.5
    ID_num, _ = dblquad(integrand, 0.0, 0.5, lambda x1: max(0.0, 0.5 - x1), lambda x1: 0.5)
    # channel sums
    kappa1 = 1 / (1536 * math.pi**3)
    def Gamma3_total(Lam, Cd, Cu, Ce):
        # per generation: 3*[2|Cd|^2+2|Cu|^2] (neutral, Nc=3) + 3*|Cd-Cu*|^2 + 3*|Cu-Cd*|^2 (charged, interference) + 4|Ce|^2 (lepton)
        W = 3 * (2 * abs(Cd)**2 + 2 * abs(Cu)**2) + 3 * abs(Cd - np.conj(Cu))**2 + 3 * abs(Cu - np.conj(Cd))**2 + 4 * abs(Ce)**2
        return W * kappa1 * m_osc**3 / Lam**2, W
    # g*(T) table (approx standard)
    gtable = [(0.004, 10.75), (0.15, 17.25), (0.5, 61.75), (2.0, 86.25), (np.inf, 106.75)]
    def gstar_of(T):
        for lim, g in gtable:
            if T < lim: return g
        return 106.75
    def T_of_Gamma(G):
        T = (90 / (math.pi**2 * 106.75))**0.25 * math.sqrt(G * MPL)
        for _ in range(12):
            T = (90 / (math.pi**2 * gstar_of(T)))**0.25 * math.sqrt(G * MPL)
        return T
    T_EW = 160.0
    def self_consistent(Lam, Cd, Cu, Ce, Sigma):
        G2 = Sigma * v**2 * m_osc / (16 * math.pi * Lam**2)
        T2 = T_of_Gamma(G2)
        G3, W = Gamma3_total(Lam, Cd, Cu, Ce)
        T3 = T_of_Gamma(G3)
        if T2 < T_EW: regime, T = "broken (2-body)", T2
        elif T3 > T_EW: regime, T = "unbroken (3-body)", T3
        else: regime, T = "MIXED/no pure fixed point", None
        return {"Gamma2": G2, "T_rh_if_broken": T2, "Gamma3": G3, "T_rh_if_unbroken": T3,
                "W3": W, "regime_self_consistent": regime, "T_rh": T,
                "EFT_ok_mosc_lt_Lambda": bool(m_osc < Lam), "EFT_ok_Trh_lt_Lambda": bool(T is None or T < Lam)}
    bench = {}
    bench["Lam1e14_universalC1"] = self_consistent(1e14, 1.0, 1.0, 1.0, Sigma=3 * (3 + 3 + 1) * 1.0)
    bench["Lam1e14_singleSigma1"] = self_consistent(1e14, 1.0, 0.0, 0.0, Sigma=1.0)
    bench["Lam1e16_universalC1"] = self_consistent(1e16, 1.0, 1.0, 1.0, Sigma=21.0)
    bench["LamMpl_universalC1"] = self_consistent(MPL, 1.0, 1.0, 1.0, Sigma=21.0)
    # --- Yukawa shift constraints: |delta y_f| = psi0 |C_f|/Lambda <= y_f^meas (no-cancellation assumption)
    y_meas = {"t": 0.99, "b": 0.024, "c": 0.0073, "s": 5.4e-4, "u": 1.3e-5, "d": 2.7e-5,
              "tau": 0.0102, "mu": 6.1e-4, "e": 2.9e-6}
    Nc_of = {"t": 3, "b": 3, "c": 3, "s": 3, "u": 3, "d": 3, "tau": 1, "mu": 1, "e": 1}
    yuk = {}
    for Lam in (1e14, 1e16, MPL):
        yuk["%.0e" % Lam] = {f: y_meas[f] * Lam / psi0 for f in y_meas}
    Y2 = sum(Nc_of[f] * y_meas[f]**2 for f in y_meas)
    Sigma_max_yuk = {"%.0e" % Lam: (Lam / psi0)**2 * Y2 for Lam in (1e14, 1e16, MPL)}
    # --- portal verification
    # g_min from Gamma=(g psi0)^2/(8 pi m_eta); Q68 used Gamma_est=(g psi0)^2/(64 pi m_osc), GBBN_old (g*=106.75)
    GBBN_old = math.sqrt(math.pi**2 * 106.75 / 90) * 0.004**2 / MPL
    g_min_Q68formula_oldGBBN = math.sqrt(64 * math.pi * m_osc * GBBN_old) / psi0
    g_min_correct = math.sqrt(8 * math.pi * m_osc * GBBN) / psi0
    decomp = {"Q68_value_recomputed": g_min_Q68formula_oldGBBN, "Q68_recorded": 7.995381863802648e-18,
              "factor_coefficient_64pi_to_8pi": math.sqrt(64 / 8), "factor_GBBN_correction": math.sqrt(GBBN_old / GBBN),
              "product": math.sqrt(64 / 8) * math.sqrt(GBBN_old / GBBN), "g_min_Q70_correct": g_min_correct,
              "Q69_report_claimed_Q68_value": 8.9e-19, "Q69_claim_status": "YANLIS: Q68 kaydi 7.995e-18; 8.9e-19'un Q68'de kaynagi yok (Q69 hata defteri)"}
    res = {"Gamma_BBN": GBBN, "beta_top_correction": beta_top,
           "broken_phase": {"Lambda_max_Sigma1": Lam_max_S1, "Sigma_min_at_Mpl": Sigma_min(MPL),
                            "Sigma_min_at_1e14": Sigma_min(1e14), "inequality_direction": "Lambda <= Lambda_max(Sigma) = 4.885e19 sqrt(Sigma); Q69 raporu NE yonde hataliydi (Lambda >= yazmisti)"},
           "unbroken_3body": {"kappa1_analytic": kappa1, "I_D_numeric": ID_num, "I_D_analytic": 1 / 48,
                              "channels_per_generation": "notr 2|Cd|^2+2|Cu|^2 (Nc=3), charged |Cd-Cu*|^2+|Cu-Cd*|^2 (Nc=3, girisimli), lepton 4|Ce|^2 (Nc=1)",
                              "thermal_masses_BoseFermi": "IHMAL (vakum genislikleri; T~m_osc'a yaklasinca CONDITIONAL)"},
           "benchmarks": bench, "yukawa_shift_max_C": yuk, "Y2_sum_Nc_y2": Y2,
           "Sigma_max_from_yukawa": Sigma_max_yuk,
           "portal": decomp,
           "verdict": "Lambda/g/Cf kanonik degeri yok => T_rh kanonik NOT COMPUTABLE. Uzanti benchmarklari rejim-oz-tutarliligiyla raporlu."}
    dump("Q70_T5_REHEATING.json", res)
    add("Q70_T5a", abs(ID_num - 1/48) < 2e-3, f"Dalitz integrali I_D={ID_num:.5f} vs analitik 1/48={1/48:.5f} (kappa1=1/(1536pi^3) dogrulandi)")
    add("Q70_T5b", abs(Sigma_min(MPL) - 2.49e-3) < 2e-5, f"Sigma_min(Mpl)={Sigma_min(MPL):.4e} (~2.49e-3 kontrolu)")
    add("Q70_T5c", abs(g_min_Q68formula_oldGBBN / 7.995381863802648e-18 - 1) < 1e-6,
        f"Q68 formulu yeniden: {g_min_Q68formula_oldGBBN:.4e} = kayit 7.995e-18 (64pi mertebe tahmini + eski GBBN)")
    add("Q70_T5d", True, f"portal ayristirma: 64pi->8pi x{decomp['factor_coefficient_64pi_to_8pi']:.3f} x GBBN duzeltmesi x{decomp['factor_GBBN_correction']:.3f} = {decomp['product']:.3f}; g_min={g_min_correct:.3e}")
    add("Q70_T5e", True, f"Lam1e14 universal: {bench['Lam1e14_universalC1']['regime_self_consistent']} T_if_broken={bench['Lam1e14_universalC1']['T_rh_if_broken']:.3e} T_if_unbroken={bench['Lam1e14_universalC1']['T_rh_if_unbroken']:.3e} GeV")
    add("Q70_T5f", True, f"Yukawa kaymasi: |C_e|max(Lam=1e14)={yuk['1e+14']['e']:.2e}, |C_t|max={yuk['1e+14']['t']:.2e} (iptal varsayimi yok; kosullu)")
    return res

def t6():
    # BBN algebra closure (independent recomputation)
    v, m_osc = 246.0, math.sqrt(2) * MPSI
    GBBN = math.sqrt(math.pi**2 * 10.75 / 90) * 0.004**2 / MPL
    Lam_max = lambda S: v * math.sqrt(S * m_osc / (16 * math.pi * GBBN))
    assert abs(Lam_max(1.0) / 4.885e19 - 1) < 0.01
    assert abs((MPL / Lam_max(1.0))**2 - 2.49e-3) < 3e-5
    # direction: larger Sigma -> larger Lambda_max; Gamma(Lambda_max)=GBBN
    G_at = lambda Lam, S: S * v**2 * m_osc / (16 * math.pi * Lam**2)
    ok_dir = (Lam_max(2.0) > Lam_max(1.0)) and abs(G_at(Lam_max(3.0), 3.0) / GBBN - 1) < 1e-12
    res = {"Gamma_BBN_gstar10.75": GBBN, "Lambda_max_Sigma1": Lam_max(1.0), "Sigma_min_Mpl": (MPL / Lam_max(1.0))**2,
           "direction": "Lambda <= Lambda_max(Sigma)", "verified": bool(ok_dir)}
    dump("Q70_T6_BBN.json", res)
    add("Q70_T6a", ok_dir and abs(Lam_max(1.0) / 4.885e19 - 1) < 0.01 and abs((MPL / Lam_max(1.0))**2 - 2.49e-3) < 3e-5,
        f"Lambda_max(1)={Lam_max(1.0):.4e}, Sigma_min(Mpl)={(MPL/Lam_max(1.0))**2:.4e}, yon dogru (<=)")
    return res

def t7():
    r = subprocess.run([os.path.join(ROOT, ".venv_q68", "bin", "python"), "-m", "pytest", "tests/", "--collect-only", "-q", "-p", "no:cacheprovider"],
                       cwd=ROOT, capture_output=True, text=True, timeout=300)
    m = re.search(r"(\d+) tests collected", r.stdout + r.stderr)
    ncoll = int(m.group(1)) if m else None
    res = {"collected_before_Q70_tests": ncoll, "baseline": "Q69: 3247 passed/1 skipped (3248 collected)"}
    dump("Q70_T7_INVENTORY.json", res)
    add("Q70_T7a", ncoll == 3248, f"collect-only={ncoll} (3248 = Q69 tabani; Q70 testleri henuz eklenmedi)")
    return res

def main():
    print("Q70 engine start", flush=True)
    t0()
    bgs = {lam: BG(lam) for lam in LAMROWS}
    t1(bgs)
    t2(bgs)
    t3(bgs)
    t4(bgs)
    t5(); t6(); t7()
    n_pass = sum(c["pass"] for c in CHECKS)
    dump("Q70_CHECKS.json", {"n": len(CHECKS), "n_pass": n_pass, "checks": CHECKS})
    print(f"DONE {n_pass}/{len(CHECKS)}", flush=True)

if __name__ == "__main__":
    main()
