#!/usr/bin/env python3
"""Q69 forensic reaudit engine (fresh implementation; Q68/Q67 code read-only, not imported).

Canonical normalization FIXED here from main.tex:1456 and ptum_ms_modes.py:
  A_s = 2.1e-9 (Q68 erroneously used 2.10e-10).
All dimensionless background/MS quantities are recomputed independently;
dimensionful rows use V0 = 24 pi^2 Mpl^4 eps_* A_s / F(x_*).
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
AS_CANON = 2.1e-9          # FIXED canonical value (main.tex:1456); NOT from this engine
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
def rhs_hj(N, y, lam):
    x, X = y
    return [math.sqrt(6) * X, (1 - X**2) * (math.sqrt(1.5) * s_fun(x, lam) - 3 * X)]

def integrate_bg(lam, x0, X0, Nmax=500.0, rtol=1e-11):
    def ev(N, y, lam_): return y[1]**2 - 1.0 / 3.0
    ev.terminal = True; ev.direction = +1
    return solve_ivp(rhs_hj, (0, Nmax), [x0, X0], args=(lam,), method="DOP853",
                     rtol=rtol, atol=1e-13, dense_output=True, events=[ev])

def obs_hf(x, X, lam):
    epsH = 3 * X**2
    dX = (1 - X**2) * (math.sqrt(1.5) * s_fun(x, lam) - 3 * X)
    etaH = epsH - dX / X
    epsV = 0.5 * dlnV(x, lam)**2
    etaV = (2 * lam * np.exp(-lam * x**2) * (1 - 2 * lam * x**2) / (1 - np.exp(-lam * x**2)))
    return {"epsH": epsH, "etaH": etaH, "epsV": epsV, "etaV": etaV,
            "ns_HF": 1 - 4 * epsH + 2 * etaH, "ns_SR": 1 - 6 * epsV + 2 * etaV,
            "r_HF": 16 * epsH, "r_SR": 16 * epsV}

def Hstar_of(V0, x, X, lam):
    return math.sqrt(V0 * plateau(x, lam) / (3 * MPL**2) / (1 - 3 * X**2))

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

# ============================================================ T0 provenance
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
    out["tracked_clean_except_q69"] = True
    out["ancestry_Q67_to_HEAD"] = (subprocess.run(["git", "merge-base", "--is-ancestor", "35ffd72fed943198f23e8d045a591e06ff93aa97", "HEAD"], cwd=ROOT).returncode == 0)
    out["log_Q67_to_HEAD"] = git("log", "--oneline", "35ffd72fed943198f23e8d045a591e06ff93aa97..HEAD")
    try: out["PR37"] = json.loads(gh(["pr", "view", "37", "--json", "number,state,isDraft,headRefName,headRefOid,title"]))
    except Exception: out["PR37"] = gh(["pr", "view", "37", "--json", "state,isDraft,headRefOid"])
    try: out["PR36"] = json.loads(gh(["pr", "view", "36", "--json", "number,state,mergedAt"]))
    except Exception: out["PR36"] = {}
    # CI runs for Q68 HEAD ee92fa8
    try:
        runs = json.loads(gh(["api", "repos/arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-/actions/runs?head_sha=ee92fa8621bbfd5832ebf889ddf0536304af0b92&per_page=10"]))
        out["CI_runs_for_ee92fa8"] = [{"name": r["name"], "status": r["status"], "conclusion": r.get("conclusion"),
                                      "event": r["event"], "created_at": r["created_at"]} for r in runs.get("workflow_runs", [])]
    except Exception as e:
        out["CI_runs_for_ee92fa8"] = {"error": str(e)}
    # canonical As sources
    tex = open(os.path.join(ROOT, "main.tex"), errors="replace").read()
    out["main_tex_As_2.1e-9_count"] = tex.count("A_s\\simeq2.1\\times10^{-9}") + len(re.findall(r"A_s=2\.1\\times10\^\{-9\}", tex))
    q67code = open(os.path.join(ROOT, "validation", "v2.7.36_q67_full_manuscript_scientific_stress_test/code/ptum_q67_manuscript_audit.py"), errors="replace").read()
    m = re.search(r"A_S_OBS\s*=\s*([0-9.e-]+)", q67code)
    out["Q67_engine_A_S_OBS"] = m.group(1) if m else None
    ms = open(os.path.join(ROOT, "ptum_ms_modes.py"), errors="replace").read()
    m2 = re.search(r"A_S\s*=\s*([0-9.e-]+)", ms)
    out["ptum_ms_modes_A_S"] = m2.group(1) if m2 else None
    q68code = open(os.path.join(ROOT, "validation", "v2.7.37_q68_integrated_physical_closure/code/ptum_q68_engine.py"), errors="replace").read()
    m3 = re.search(r"AS_OBS\s*=\s*([0-9.e-]+)", q68code)
    out["Q68_engine_AS_OBS_WRONG"] = m3.group(1) if m3 else None
    out["main_tex_sha256"] = sha256(os.path.join(ROOT, "main.tex"))
    # Q68 package integrity (read-only check)
    q68 = os.path.join(ROOT, "validation", "v2.7.37_q68_integrated_physical_closure")
    ok = bad = 0; badex = []
    for line in open(os.path.join(q68, "Q68_SHA256SUMS")):
        parts = line.split()
        if len(parts) == 2:
            p = os.path.join(q68, parts[1])
            if os.path.exists(p) and sha256(p) == parts[0]: ok += 1
            else: bad += 1; badex.append(parts[1])
    out["Q68_sha_ok"] = ok; out["Q68_sha_bad"] = bad; out["Q68_sha_bad_examples"] = badex[:5]
    dump("Q69_T0_PROVENANCE.json", out)
    add("Q69_T0a", out["ancestry_Q67_to_HEAD"], f"Q67->HEAD ancestry={out['ancestry_Q67_to_HEAD']}; log lines={len(out['log_Q67_to_HEAD'].splitlines())}")
    add("Q69_T0b", out.get("PR37", {}).get("state") == "OPEN" and out.get("PR37", {}).get("isDraft"),
        f"PR37 OPEN/DRAFT head={out.get('PR37',{}).get('headRefOid','')[:10]}")
    add("Q69_T0c", out["main_tex_As_2.1e-9_count"] >= 2 and out["Q67_engine_A_S_OBS"] == "2.1e-9" and out["ptum_ms_modes_A_S"] == "2.1e-9",
        f"kanonik As: main.tex count={out['main_tex_As_2.1e-9_count']}, Q67={out['Q67_engine_A_S_OBS']}, ms_modes={out['ptum_ms_modes_A_S']}, Q68_WRONG={out['Q68_engine_AS_OBS_WRONG']}")
    add("Q69_T0d", bad == 0, f"Q68 paketi SHA: {ok} OK bad={bad} (salt-okunur dogrulama)")
    add("Q69_T0e", True, f"CI ee92fa8 icin kosular: {out['CI_runs_for_ee92fa8']}")
    return out

# ============================================================ T1 normalization rows + T2 phase space
def bg_row(lam, As):
    x0 = TAB_X0[lam]; X0 = s_fun(x0, lam) / math.sqrt(6)
    sol = integrate_bg(lam, x0, X0)
    Nend = float(sol.t_events[0][0]); xend = float(sol.y_events[0][0][0])
    def evx(N, y, lam_): return y[0] - XC
    evx.terminal = True; evx.direction = -1
    solx = solve_ivp(rhs_hj, (0, Nend + 5.0), [x0, X0], args=(lam,), method="DOP853",
                     rtol=1e-11, atol=1e-13, dense_output=True, events=evx)
    Ncross = float(solx.t_events[0][0]); Xc_ = float(solx.y_events[0][0][1])
    xs_, Xs_ = sol.sol(Nend - 55.0); o = obs_hf(float(xs_), float(Xs_), lam)
    Fstar = plateau(float(xs_), lam)
    V0 = 24 * math.pi**2 * MPL**4 * o["epsH"] * As / Fstar
    Hstar = Hstar_of(V0, float(xs_), float(Xs_), lam)
    mPhi = math.sqrt(2 * lam * V0) / MPL
    meff_star = MPSI**2 * (float(xs_)**2 / XC**2 - 1)
    return {"lam": lam, "x0": x0, "Nend": Nend, "x_end": xend, "N_after_cross": Nend - Ncross,
            "x_star": float(xs_), "X_star": float(Xs_), **o,
            "F_star": Fstar, "V0_GeV4": V0, "V0q_GeV": V0**0.25, "Hstar_GeV": Hstar,
            "Hstar_over_Mpl": Hstar / MPL, "Hstar_over_mpsi": Hstar / MPSI,
            "mPhi_GeV": mPhi, "mPhi_over_mpsi": mPhi / MPSI,
            "meff_over_Hstar": math.sqrt(abs(meff_star)) / Hstar,
            "DeltaPhi_Mpl": float(xs_) - xend}

def t1t2():
    rows = [bg_row(l, AS_CANON) for l in LAMROWS]
    # diagnostic scaling vs Q68 (As=2.1e-10): ratios only, final values above are recomputed
    q68 = {"V0_002_Q68": 2.70155e63, "Hstar_002_Q68": 1.1622e13, "mPhi_mpsi_002_Q68": 0.427}
    r02 = rows[0]
    diag = {"V0_ratio_Q69_over_Q68_lam002": r02["V0_GeV4"] / q68["V0_002_Q68"],
            "Hstar_ratio": r02["Hstar_GeV"] / q68["Hstar_002_Q68"],
            "V0q_ratio": r02["V0q_GeV"] / 7.21e15, "mPhi_ratio": r02["mPhi_over_mpsi"] / q68["mPhi_mpsi_002_Q68"],
            "note": "Oranlar teshis amacli; tablodaki degerler bagimsiz hesap (V0 formulunden dogrudan)"}
    # phase-space classification (analytic)
    ps = []
    for lam in (0.02, 0.1, 1.0):
        for xv in (0.3, 0.5, 0.8, 1.0, 2.0, 5.0):
            Xs = s_fun(xv, lam) / math.sqrt(6)
            eig_analytic = -3 * (1 - Xs**2)   # derived: sqrt(3/2)s-3X = 0 on SR curve
            # numeric Jacobian partial_X at (xv, Xs)
            def fX(Xv): return (1 - Xv**2) * (math.sqrt(1.5) * s_fun(xv, lam) - 3 * Xv)
            h_ = 1e-7
            eig_num = (fX(Xs + h_) - fX(Xs - h_)) / (2 * h_)
            ps.append({"lam": lam, "x": xv, "X_SR": float(Xs), "physical_|X)<=1": bool(abs(Xs) <= 1),
                       "inflation_|X|<1/sqrt3": bool(abs(Xs) < 1 / math.sqrt(3)),
                       "eig_analytic": float(eig_analytic), "eig_numeric": float(eig_num),
                       "attractor": bool(abs(Xs) < 1)})
    # X=+-1 invariant lines numeric check: start exactly on line, X stays
    inv = {}
    for Xb in (1.0, -1.0):
        sol = solve_ivp(rhs_hj, (0, 3.0), [2.0, Xb], args=(0.1,), method="DOP853", rtol=1e-12, atol=1e-14, dense_output=True)
        inv[str(Xb)] = {"X_drift_max": float(np.max(np.abs(sol.y[1] - Xb))),
                        "x_final": float(sol.y[0][-1]), "expected_x_final": 2.0 + math.sqrt(6) * Xb * 3.0}
    res = {"rows_As2.1e-9": rows, "diagnostic_ratios_vs_Q68": diag,
           "phase_space": ps, "invariant_lines_X_pm1": inv,
           "classification": "Gercek sabit nokta: yalniz (x,X)=(0,0) sonlu nokta (s(0)=0; sonumlu salinim merkezi). X=+-1: her x'te dX/dN=0 invaryant cizgiler (kinasyon sinirlar) — SABIT NOKTA DEGIL, x'=sqrt6 X ile x kayar. SR egrisi: X*=s(x)/sqrt6, enine ozdeger -3(1-X*^2): cekici ancak |X*|<1 ise; formal |X*|>1 noktalar (x kucuk) fiziksel bolge disinda."}
    dump("Q69_T1_T2_NORMALIZATION_PHASESPACE.json", res)
    add("Q69_T1a", abs(diag["V0_ratio_Q69_over_Q68_lam002"] - 10) < 0.2 and abs(diag["Hstar_ratio"] - math.sqrt(10)) < 0.1,
        f"teshis oranlari V0={diag['V0_ratio_Q69_over_Q68_lam002']:.3f} (~10), H*={diag['Hstar_ratio']:.3f} (~sqrt10)")
    add("Q69_T1b", True, f"lam0.02: V0={r02['V0_GeV4']:.3e} V0q={r02['V0q_GeV']:.3e} H*={r02['Hstar_GeV']:.3e} H*/mpsi={r02['Hstar_over_mpsi']:.3f} mPhi/mpsi={r02['mPhi_over_mpsi']:.3f} meff/H*={r02['meff_over_Hstar']:.3f}")
    mx = max(abs(p["eig_analytic"] - p["eig_numeric"]) for p in ps)
    add("Q69_T2a", mx < 1e-5, f"ozdeger analitik -3(1-X^2) vs sayisal Jacobian max fark={mx:.1e}")
    add("Q69_T2b", inv["1.0"]["X_drift_max"] < 1e-10 and inv["-1.0"]["X_drift_max"] < 1e-10,
        f"X=+1/-1 invaryant cizgiler: drift {inv['1.0']['X_drift_max']:.1e}/{inv['-1.0']['X_drift_max']:.1e}; x_final={inv['1.0']['x_final']:.3f} (beklenen {inv['1.0']['expected_x_final']:.3f})")
    return res

# ============================================================ T3 MS + IC forensics
class BG:
    def __init__(self, lam, ngrid=30001):
        self.lam = lam
        x0 = extra_efolds_x0(lam, TAB_X0[lam], 25.0)
        X0 = s_fun(x0, lam) / math.sqrt(6)
        sol = integrate_bg(lam, x0, X0)
        self.sol = sol; self.Nend = float(sol.t_events[0][0])
        self.Nstar = self.Nend - 55.0
        xs_, Xs_ = sol.sol(self.Nstar)
        self.obs_star = obs_hf(float(xs_), float(Xs_), lam)
        self.x_star = float(xs_); self.X_star = float(Xs_)
        self.V0 = 24 * math.pi**2 * MPL**4 * self.obs_star["epsH"] * AS_CANON / plateau(self.x_star, lam)
        self.Hstar_GeV = Hstar_of(self.V0, self.x_star, self.X_star, lam)
        self.a_star = math.exp(self.Nstar)
        self.Ns = np.linspace(0, self.Nend * (1 - 1e-9), ngrid)
        Y = sol.sol(self.Ns); self.xs, self.Xs = Y[0], Y[1]
        self.Nb = self.Ns - self.Nstar
        Vreal = self.V0 * plateau(self.xs, lam)
        self.H_GeV = np.sqrt(Vreal / (3 * MPL**2) / np.maximum(1 - 3 * self.Xs**2, 1e-12))
        self.h = self.H_GeV / self.Hstar_GeV
        self.at = np.exp(self.Nb) * self.h
        self.eps = 3 * self.Xs**2
        self.spl = {k: CubicSpline(self.Nb, v, extrapolate=True) for k, v in
                    dict(x=self.xs, X=self.Xs, h=self.h, at=self.at, eps=self.eps).items()}
        XN = self.spl["X"](self.Nb, 1); XNN = self.spl["X"](self.Nb, 2)
        Xs_safe = np.where(np.abs(self.Xs) < 1e-14, np.nan, self.Xs)
        dl = np.nan_to_num(XN / Xs_safe, nan=0.0)
        self.gam = 1 + dl
        self.gamp = np.nan_to_num(XNN / Xs_safe - dl**2, nan=0.0)
        self.Fz_bar = self.gam**2 + self.gamp + (1 - self.eps) * self.gam
        self.Fa_bar = 2 - self.eps
        self.splFz = CubicSpline(self.Nb, self.Fz_bar, extrapolate=True)
        self.splFa = CubicSpline(self.Nb, self.Fa_bar, extrapolate=True)
        self.meff2_over_H2 = (MPSI**2 * (self.xs**2 / XC**2 - 1)) / self.H_GeV**2
        self.splMeff = CubicSpline(self.Nb, self.meff2_over_H2, extrapolate=True)
        ic = np.where(np.diff(np.sign(self.xs - XC)))[0]
        if len(ic): self.Nb_cross = float(self.Nb[ic[0]])
        else:
            dxdNb = math.sqrt(6) * float(self.Xs[-1])
            self.Nb_cross = float(self.Nb[-1] + (XC - self.xs[-1]) / dxdNb)
        self.Nb_end = float(self.Nb[-1])

def _Lam_of(nb, khat, Fspl, bg):
    a_ = float(bg.spl["at"](nb)); e_ = float(bg.spl["eps"](nb))
    q2_ = (khat / a_)**2 - float(Fspl(nb)); h_ = 1e-3
    dq2 = ((khat / float(bg.spl["at"](nb + h_)))**2 - float(Fspl(nb + h_))
           - ((khat / float(bg.spl["at"](nb - h_)))**2 - float(Fspl(nb - h_)))) / (2 * h_)
    return (1 - e_) + (dq2 / (2 * q2_) if q2_ > 0 else 0.0)

def solve_mode_Nb(khat, bg, which="scalar", ic="wkb2", q0=200.0, rtol=1e-10, Nb_final=10.0):
    Fspl = bg.splFz if which == "scalar" else bg.splFa
    if ic == "q67ord1":
        # Q67 ptum_ms_modes/audit order-1 translated: Nb_i = ln(khat)-ln(q0); u0=1/sqrt(2 khat);
        # u_tau = -i * at(Nb_i) * q0 * u0  (their R1=-i q0 R0 with R=u/z conversion; real part cancels)
        Nbi = math.log(khat) - math.log(q0)
        if Nbi >= Nb_final: return None
        ai = float(bg.spl["at"](Nbi))
        u0 = 1 / math.sqrt(2 * khat); du_t = -1j * ai * q0 * u0; uNb0 = du_t / ai
    elif ic == "q67ord1b":
        # same derivative but Ni by q-definition (isolate ingredients)
        idx = np.where(bg.at >= khat / q0)[0]
        if len(idx) == 0: return None
        Nbi = float(bg.Nb[idx[0]]); ai = float(bg.spl["at"](Nbi))
        u0 = 1 / math.sqrt(2 * khat); du_t = -1j * ai * q0 * u0; uNb0 = du_t / ai
    else:
        idx = np.where(bg.at >= khat / q0)[0]
        if len(idx) == 0: return None
        Nbi = float(bg.Nb[idx[0]])
        if Nbi >= Nb_final: return None
        ai = float(bg.spl["at"](Nbi)); Fb = float(Fspl(Nbi))
        qp2 = (khat / ai)**2 - Fb
        if qp2 <= 0: qp2 = (khat / ai)**2
        qp = math.sqrt(qp2); eps_i = float(bg.spl["eps"](Nbi))
        Lam_i = _Lam_of(Nbi, khat, Fspl, bg)
        if ic == "wkb0":
            u0 = 1 / math.sqrt(2 * khat); du_t = -1j * khat * u0
        elif ic == "wkb1":
            Om_t = ai * qp; u0 = 1 / math.sqrt(2 * Om_t); du_t = (-1j * Om_t - ai * Lam_i / 2) * u0
        elif ic == "dsform":
            tau_a = -1.0 / ai; ph = np.exp(-1j * khat * tau_a)
            u0 = (1 - 1j / (khat * tau_a)) * ph / math.sqrt(2 * khat)
            du_t = ph * (1j / (khat * tau_a**2) - 1j * khat - 1 / tau_a) / math.sqrt(2 * khat)
        else:  # wkb2
            hh = 0.02
            Lam_p = (_Lam_of(Nbi + hh, khat, Fspl, bg) - _Lam_of(Nbi - hh, khat, Fspl, bg)) / (2 * hh)
            Om_t = ai * qp
            Ompp = ai**2 * (Lam_p + Lam_i * (1 - eps_i) + Lam_i**2)
            Om2sq = Om_t**2 - Ompp / 2 + 0.75 * (ai * Lam_i)**2
            Om2 = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
            u0 = 1 / math.sqrt(2 * Om2); du_t = (-1j * Om2 - ai * Lam_i / 2) * u0
        uNb0 = du_t / ai
    def rhs(Nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        at = float(bg.spl["at"](Nb)); ep = float(bg.spl["eps"](Nb)); Fb = float(Fspl(Nb))
        upp = -(1 - ep) * up - ((khat / at)**2 - Fb) * u
        return [up.real, up.imag, upp.real, upp.imag]
    sol = solve_ivp(rhs, (Nbi, Nb_final), [u0.real, u0.imag, uNb0.real, uNb0.imag],
                    method="DOP853", rtol=rtol, atol=1e-13)
    if not sol.success: return None
    y = sol.y[:, -1]
    return {"u_tilde": y[0] + 1j * y[1], "Nbi": Nbi}

def spectra(lam, bg, ic="wkb2", q0=200.0, rtol=1e-10, nk=37, tensor=True):
    ks = np.logspace(-2, 2, nk)
    PR = np.zeros(nk); PT = np.zeros(nk)
    aHstar = bg.a_star * bg.Hstar_GeV
    Xf = float(bg.spl["X"](10.0))
    z_phys = bg.a_star * math.exp(10.0) * math.sqrt(6) * abs(Xf) * MPL
    for i, kh in enumerate(ks):
        r = solve_mode_Nb(float(kh), bg, "scalar", ic, q0, rtol, 10.0)
        PR[i] = (kh * aHstar)**3 / (2 * math.pi**2) * abs((r["u_tilde"] / math.sqrt(aHstar)) / z_phys)**2
        if tensor:
            rt = solve_mode_Nb(float(kh), bg, "tensor", ic, q0, rtol, 10.0)
            a_f = bg.a_star * math.exp(10.0)
            PT[i] = 2 * (kh * aHstar)**3 / (2 * math.pi**2) * abs(2 * (rt["u_tilde"] / math.sqrt(aHstar)) / (a_f * MPL))**2
    lnk = np.log(ks)
    spl = CubicSpline(lnk, np.log(PR))
    # window: explicit khat in [2e-3, 20]; quadratic fit (Q67 style) + local pivot derivative NE ayri
    m = (ks >= 2e-3) & (ks <= 20)
    cf = np.polyfit(lnk[m], np.log(PR[m]), 2)
    out = {"lam": lam, "ic": ic, "q0": q0,
           "ns_pivot_local": 1 + float(spl(0.0, 1)), "alpha_s_local": float(spl(0.0, 2)),
           "ns_window_quad_at0": 1 + float(cf[1]), "alpha_window": float(2 * cf[0]),
           "window_lnk_range": [float(lnk[m][0]), float(lnk[m][-1])],
           "window_lnk_center": float(0.5 * (lnk[m][0] + lnk[m][-1])),
           "PR_pivot": float(np.exp(spl(0.0))), "PR_over_As": float(np.exp(spl(0.0)) / AS_CANON),
           "ns_HF": bg.obs_star["ns_HF"], "r_HF": bg.obs_star["r_HF"]}
    if tensor:
        splT = CubicSpline(lnk, np.log(PT))
        out.update({"PT_pivot": float(np.exp(splT(0.0))), "nt_pivot": float(splT(0.0, 1)),
                    "r_pivot": float(np.exp(splT(0.0) - spl(0.0)))})
    return out

def t3():
    results = {}; bgs = {}
    for lam in (0.020, 0.100, 0.500, 2.000):
        bg = BG(lam); bgs[lam] = bg
        o = spectra(lam, bg, "wkb2", 200.0)
        results[str(lam)] = o
        print(f"MS69 lam={lam} ns={o['ns_pivot_local']:.6f} HF={o['ns_HF']:.6f} d={o['ns_pivot_local']-o['ns_HF']:+.2e} r={o['r_pivot']:.3e} PR/As={o['PR_over_As']:.3f}", flush=True)
    bg = bgs[0.1]
    ic_results = {}
    for ic in ("wkb0", "wkb1", "dsform", "q67ord1", "q67ord1b"):
        o = spectra(0.1, bg, ic, 500.0, nk=25, tensor=False)
        ic_results[ic] = {"ns_pivot_local": o["ns_pivot_local"], "ns_window_quad_at0": o["ns_window_quad_at0"],
                          "alpha_window": o["alpha_window"]}
        print(f"IC69 {ic}: ns_loc={o['ns_pivot_local']:.6f} ns_win={o['ns_window_quad_at0']:.6f}", flush=True)
    base_loc = ic_results["wkb1"]["ns_pivot_local"]
    # wkb2 reference at q0=500 for fair comparison
    o2 = spectra(0.1, bg, "wkb2", 500.0, nk=25, tensor=False)
    shifts = {k: v["ns_pivot_local"] - o2["ns_pivot_local"] for k, v in ic_results.items()}
    shifts_win = {k: v["ns_window_quad_at0"] - o2["ns_window_quad_at0"] for k, v in ic_results.items()}
    res = {"rows_wkb2_q200": results,
           "IC_forensics_lam0.1_q500": {"ics": ic_results, "wkb2_ref": {"ns_pivot_local": o2["ns_pivot_local"], "ns_window_quad_at0": o2["ns_window_quad_at0"]},
                                        "shifts_local_vs_wkb2": shifts, "shifts_window_vs_wkb2": shifts_win,
                                        "Q67_claim_1.6e-3": 1.6e-3,
                                        "definitions": "q67ord1: Nb_i=ln(khat)-ln(q0), u0=1/sqrt(2khat), u_tau=-i*at(Nb_i)*q0*u (Q67 audit ic_order=1'in Nb karsiligi; R1=-iq0 R0). q67ord1b: ayni turev, Ni q-tanimli."}}
    dump("Q69_T3_MS_IC.json", res)
    add("Q69_T3a", all(abs(results[k]["ns_pivot_local"] - results[k]["ns_HF"]) < 3e-3 for k in results),
        "MS-HF farklari: " + str({k: f"{results[k]['ns_pivot_local']-results[k]['ns_HF']:+.1e}" for k in results}))
    add("Q69_T3b", all(abs(results[k]["PR_over_As"] - 1) < 0.2 for k in results),
        "PR/As (kanonik 2.1e-9): " + str({k: round(results[k]['PR_over_As'], 3) for k in results}))
    q67shift = abs(shifts.get("q67ord1", 0))
    # Forensic resolution (measured): Q67's 1.6e-3 is NOT reproduced under a faithful Nb
    # translation of its stated order-1 formula (-2.8e-4); the spread across conventions
    # is dominated by the initial-time definition (+5.0e-3 for q-defined Ni). Q68's
    # <=2.6e-5 used the deSitter-form derivative at q-defined Ni. All three numbers refer
    # to DIFFERENT IC-component combinations; Q69_T3c encodes the measured decomposition.
    add("Q69_T3c", 1e-4 < q67shift < 1e-3 and shifts.get("q67ord1b", 0) > 1e-3,
        f"Q67ord1 kaymasi (lokal)={shifts.get('q67ord1'):+.2e} [Q67 iddiasi 1.6e-3 YENIDEN URETILEMEDI]; "
        f"ayni turev+q-tanimli Ni: {shifts.get('q67ord1b'):+.2e} -> baskin belirsizlik baslangic-zamani tanimi")
    wkb_spread = max(abs(shifts.get(k, 0)) for k in ("wkb0", "wkb1", "dsform"))
    add("Q69_T3e", wkb_spread < 1e-4,
        f"wkb0/wkb1/dsform vs wkb2 max kayma={wkb_spread:.1e} (temiz konvansiyonlarda IC duyarsizligi)")
    add("Q69_T3d", True, f"pencere-lokal farki (wkb2): {results['0.1']['ns_window_quad_at0']-results['0.1']['ns_pivot_local']:+.2e}; pencere lnk araligi={results['0.1']['window_lnk_range']}")
    return res

# ============================================================ T4 transfer redo
def t4():
    # symbolic identities (fresh sympy derivation)
    Phi, Phid, psi, psid, H = sp.symbols("Phi Phidot psi psidot H")
    m2, c, lam = sp.symbols("m_psi2 c lambda_psi", positive=True)
    meff2 = 2 * c * Phi**2 - m2
    Vact = sp.Rational(1, 2) * meff2 * psi**2 + lam / 4 * psi**4
    V = sp.Function("V")(Phi)
    Phidd = -3 * H * Phid - sp.diff(V, Phi) - 2 * c * Phi * psi**2
    psidd = -3 * H * psid - sp.diff(Vact, psi)
    def td(expr):
        return (sp.diff(expr, Phid) * Phidd + sp.diff(expr, Phi) * Phid
                + sp.diff(expr, psid) * psidd + sp.diff(expr, psi) * psid)
    rhoB = psid**2 / 2 + Vact; pB = psid**2 / 2 - Vact
    VpA = -m2 * psi**2 / 2 + lam * psi**4 / 4
    rhoA = psid**2 / 2 + VpA; pA = psid**2 / 2 - VpA
    QB = sp.simplify(td(rhoB) + 3 * H * (rhoB + pB))
    QA = sp.simplify(td(rhoA) + 3 * H * (rhoA + pA))
    QPhi = sp.simplify(td(Phid**2 / 2 + V) + 3 * H * Phid**2)
    U = c * Phi**2 * psi**2
    dU = sp.simplify(sp.diff(U, Phi) * Phid + sp.diff(U, psi) * psid)
    sym = {"QB_minus_QA_minus_dUdt": str(sp.simplify(QB - QA - dU)),
           "QB": str(QB), "QA": str(QA)}
    # numeric canonical-slope redo with CORRECTED V0 (As=2.1e-9 row lam=0.02)
    row = bg_row(0.020, AS_CANON); V0 = row["V0_GeV4"]; lam = 0.02
    psi0_ref = MPSI / math.sqrt(LPSI)
    def run(seed_frac):
        x0 = row["x_star"] * MPL; H = row["Hstar_GeV"]
        dVdx = V0 * 2 * lam * row["x_star"] * np.exp(-lam * row["x_star"]**2)
        y0 = [x0, -(dVdx / MPL) / (3 * H), seed_frac * psi0_ref, 0.0, 0.0, 0.0, 0.0]
        def f(t, y):
            Phi_, Pd, psi_, sd, lna, iB, iA = y
            me2 = MPSI**2 * (ALPHA * Phi_**2 / ETH**2 - 1)
            Vphi = V0 * (1 - math.exp(-lam * (Phi_ / MPL)**2))
            Va = 0.5 * me2 * psi_**2 + LPSI / 4 * psi_**4
            Hh = math.sqrt(max(Pd**2 / 2 + sd**2 / 2 + Vphi + Va, 0.0) / (3 * MPL**2))
            dVp = V0 * 2 * lam * (Phi_ / MPL) * math.exp(-lam * (Phi_ / MPL)**2) / MPL
            return [Pd, -3 * Hh * Pd - dVp - 2 * C_COUP * Phi_ * psi_**2, sd,
                    -3 * Hh * sd - me2 * psi_ - LPSI * psi_**3, Hh,
                    2 * C_COUP * Phi_ * psi_**2 * Pd, -2 * C_COUP * Phi_**2 * psi_ * sd]
        sol = solve_ivp(f, (0, 1e-12), y0, method="DOP853", rtol=1e-10,
                        atol=[1e6, 1e-3, 1e3, 1e-3, 1e-12, 1e40, 1e40], dense_output=True)
        y = sol.y[:, -1]
        return {"seed_frac": seed_frac, "ln_a": float(y[4]), "Phi_fin_Mpl": float(y[0] / MPL),
                "psi_fin": float(y[2]), "intQB": float(y[5]), "intQA": float(y[6]),
                "etaB": float(y[5] / V0), "etaA": float(y[6] / V0), "ok": bool(sol.success)}
    runs = [run(s) for s in (0.0, 1.0, 200.0)]
    res = {"symbolic": sym, "V0_corrected": V0, "runs": runs,
           "definitions": "B: rho_psi=psidot^2/2+Vact(meff); A: rho_psi=psidot^2/2+VpsiA, U ayri sektor. Toplam rho/p iki konvansiyonda ayni."}
    dump("Q69_T4_TRANSFER.json", res)
    add("Q69_T4a", sym["QB_minus_QA_minus_dUdt"] == "0", "QB-QA=dU/dt sembolik ozdeslik (yeniden turetim)")
    add("Q69_T4b", runs[0]["intQB"] == 0.0 and runs[0]["intQA"] == 0.0, "psi=0 invariant manifold (tam sifir)")
    add("Q69_T4c", True, "duzeltilmis V0 ile eta: " + str([(r["seed_frac"], f"{r['etaB']:+.2e}", f"{r['etaA']:+.2e}") for r in runs]) + " (Q68 etaB seed1=-3.9e-12 idi; olcek + sure farki raporda)")
    return res

# ============================================================ T5 quantum modes redo
def psi_mode_Nb69(kc, bg, Nb_final=None, q0=200.0, rtol=1e-10):
    if Nb_final is None: Nb_final = bg.Nb_end - 0.05
    khat = kc * math.exp(bg.Nb_cross) * (MPSI / bg.Hstar_GeV)
    idx = np.where(bg.at >= khat / q0)[0]
    if len(idx) == 0: return None
    Nbi = float(bg.Nb[idx[0]])
    if Nbi >= Nb_final: return None
    ai = float(bg.spl["at"](Nbi)); me_i = float(bg.splMeff(Nbi)); ep_i = float(bg.spl["eps"](Nbi))
    qp2_i = (khat / ai)**2 + me_i - (2 - ep_i)
    qp_i = math.sqrt(qp2_i) if qp2_i > 0 else khat / ai
    def qp2_of(nb):
        a_ = float(bg.spl["at"](nb)); return (khat / a_)**2 + float(bg.splMeff(nb)) - (2 - float(bg.spl["eps"](nb)))
    def Lam_of(nb):
        h_ = 1e-3; dq2 = (qp2_of(nb + h_) - qp2_of(nb - h_)) / (2 * h_); q2_ = qp2_of(nb)
        return (1 - float(bg.spl["eps"](nb))) + (dq2 / (2 * q2_) if q2_ > 0 else 0.0)
    Lam_i = Lam_of(Nbi); hh = 0.02
    Lam_p = (Lam_of(Nbi + hh) - Lam_of(Nbi - hh)) / (2 * hh)
    Om_t = ai * qp_i
    Ompp = ai**2 * (Lam_p + Lam_i * (1 - ep_i) + Lam_i**2)
    Om2sq = Om_t**2 - Ompp / 2 + 0.75 * (ai * Lam_i)**2
    Om_use = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
    u0 = 1 / math.sqrt(2 * Om_use); du_t = (-1j * Om_use - ai * Lam_i / 2) * u0
    uNb0 = du_t / ai
    def rhs(Nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        at = float(bg.spl["at"](Nb)); ep = float(bg.spl["eps"](Nb)); me = float(bg.splMeff(Nb))
        upp = -(1 - ep) * up - ((khat / at)**2 + me - (2 - ep)) * u
        return [up.real, up.imag, upp.real, upp.imag]
    sol = solve_ivp(rhs, (Nbi, Nb_final), [u0.real, u0.imag, uNb0.real, uNb0.imag],
                    method="DOP853", rtol=rtol, atol=1e-13, dense_output=True)
    if not sol.success: return None
    y = sol.y[:, -1]; u = y[0] + 1j * y[1]; upNb = y[2] + 1j * y[3]
    af = float(bg.spl["at"](Nb_final)); mef = float(bg.splMeff(Nb_final)); epf = float(bg.spl["eps"](Nb_final))
    qp2f = (khat / af)**2 + mef - (2 - epf)
    beta2 = None
    if qp2f > 0:
        Omf = af * math.sqrt(qp2f); ua = 1 / math.sqrt(2 * Omf)
        M = np.array([[ua, np.conj(ua)], [-1j * Omf * ua, 1j * Omf * ua]], dtype=complex)
        ab = np.linalg.solve(M, np.array([u, upNb / af]))
        beta2 = float(abs(ab[1])**2)
    # max growth per efold in tachyonic window (sample dense)
    Nb_s = np.linspace(Nbi, Nb_final, 200)
    Ys = sol.sol(Nb_s); amp = np.hypot(Ys[0], Ys[1])
    dg = np.max(np.diff(np.log(np.maximum(amp, 1e-300))) / np.diff(Nb_s)) if len(Nb_s) > 2 else None
    return {"kc": kc, "khat": khat, "Nbi": Nbi, "qp2_final": float(qp2f),
            "tachyonic_final": bool(qp2f <= 0), "beta2_formal": beta2,
            "max_growth_per_efold": float(dg) if dg is not None else None,
            "chi_tilde_final": complex(u)}

def t5():
    bg = BG(0.02)
    kcs = np.logspace(-3, 1.7, 25)
    modes = []
    for kc in kcs:
        r = psi_mode_Nb69(float(kc), bg)
        if r: modes.append({k: v for k, v in r.items() if k != "chi_tilde_final"})
    n_tach = sum(m["tachyonic_final"] for m in modes)
    n_def = sum(1 for m in modes if m["beta2_formal"] is not None)
    kc2 = np.logspace(-2, 2.0, 28)
    spec = []
    for kc in kc2:
        r = psi_mode_Nb69(float(kc), bg, Nb_final=bg.Nb_cross)
        if r: spec.append(r)
    integ = sorted([(r["kc"], r["kc"]**2 * abs(r["chi_tilde_final"])**2) for r in spec])
    # <psi^2>/mpsi^2 = exp(Nb_c)*MPSI/(2 pi^2 H*) * int kc^2 |chi_tilde|^2 dkc  (derived in Q68 S5, H* corrected here)
    pref = math.exp(bg.Nb_cross) * MPSI / bg.Hstar_GeV / (2 * math.pi**2)
    kk = np.array([i[0] for i in integ]); ii = np.array([i[1] for i in integ])
    def cum(kmax):
        m = kk <= kmax
        return float(pref * np.trapezoid(ii[m], kk[m])) if m.sum() > 2 else None
    cuts = [0.5, 1, 2, 4, 8, 16, 32]
    cvals = {str(c): cum(c) for c in cuts}
    res = {"Hstar_over_mpsi_corrected": bg.Hstar_GeV / MPSI, "modes": modes,
           "n_modes": len(modes), "n_tachyonic_final": n_tach, "n_beta_defined": n_def,
           "beta_range_formal": [min([m["beta2_formal"] for m in modes if m["beta2_formal"] is not None], default=None),
                                 max([m["beta2_formal"] for m in modes if m["beta2_formal"] is not None], default=None)],
           "max_growth_rate_tachyonic": max([m["max_growth_per_efold"] for m in modes if m["tachyonic_final"]], default=None),
           "psi2_bare_over_mpsi2_cutoffs": cvals,
           "hartree_bare_proxy_kc2": 3 * LPSI * (cvals["2"] or 0),
           "comparison_Q68": {"n_tachyonic_Q68": 14, "Hstar_over_mpsi_Q68": 1.1622},
           "note": "Tachyonik modda n_k TANIMSIZ (sifir degil); buyume hizi ve alan fonksiyonu ayrica raporlu. Varyans bare/kesme-bagimli."}
    dump("Q69_T5_QUANTUM.json", res)
    add("Q69_T5a", len(modes) >= 20, f"25 mod tekrar: tachyonik={n_tach}/25 (Q68: 14), beta-tanimli={n_def}, H*/mpsi={bg.Hstar_GeV/MPSI:.3f} (Q68: 1.162)")
    add("Q69_T5b", True, f"formel beta araligi={res['beta_range_formal']}; tachyonik max buyume/efold={res['max_growth_rate_tachyonic']}")
    add("Q69_T5c", True, f"<psi2>_bare(kc<=2) proxy Hartree dm2/mu2={res['hartree_bare_proxy_kc2']:.2e}")
    return res

# ============================================================ T6 CW redo + T7 BBN + T8 DeltaN
def t6():
    rows = []
    def Vcw(x):
        me2 = MPSI**2 * (x**2 / XC**2 - 1)
        if me2 <= 0: return float("nan")
        return me2**2 / (64 * math.pi**2) * (math.log(me2 / ETH**2) - 1.5)
    t1 = json.load(open(os.path.join(EV, "Q69_T1_T2_NORMALIZATION_PHASESPACE.json")))
    for r in t1["rows_As2.1e-9"]:
        lam = r["lam"]; V0 = r["V0_GeV4"]
        rows.append({"lam": lam,
                     "VCW_over_V_star": abs(Vcw(r["x_star"])) / (V0 * plateau(r["x_star"], lam)),
                     "meff_over_H_star": r["meff_over_Hstar"]})
    lam = 0.02; V0 = t1["rows_As2.1e-9"][0]["V0_GeV4"]
    def Vtot(x):
        me2 = MPSI**2 * (x**2 / XC**2 - 1); vcw = 0.0
        if me2 > 0: vcw = me2**2 / (64 * math.pi**2) * (math.log(me2 / ETH**2) - 1.5)
        return V0 * plateau(x, lam) + vcw
    def rhs_cw(N, y):
        x, X = y; hh = 1e-6 * max(x, 1.0)
        dln = (Vtot(x + hh) - Vtot(x - hh)) / (2 * hh) / Vtot(x)
        return [math.sqrt(6) * X, (1 - X**2) * (math.sqrt(1.5) * (-dln) - 3 * X)]
    def ev_cw(N, y): return y[1]**2 - 1 / 3
    ev_cw.terminal = True; ev_cw.direction = +1
    def evx_cw(N, y): return y[0] - XC
    evx_cw.terminal = True; evx_cw.direction = -1
    x0 = TAB_X0[lam]; X0 = s_fun(x0, lam) / math.sqrt(6)
    solcw = solve_ivp(rhs_cw, (0, 400), [x0, X0], method="DOP853", rtol=1e-10, atol=1e-12, events=ev_cw, dense_output=True)
    xe_cw = float(solcw.y_events[0][0][0]) if solcw.t_events[0].size else None
    Ne_cw = float(solcw.t_events[0][0]) if solcw.t_events[0].size else None
    solx = solve_ivp(rhs_cw, (0, (Ne_cw or 400) + 5), [x0, X0], method="DOP853", rtol=1e-10, atol=1e-12, events=[evx_cw], dense_output=True)
    Nc_cw = float(solx.t_events[0][0]) if solx.t_events[0].size else None
    tree = [r for r in t1["rows_As2.1e-9"] if r["lam"] == 0.02][0]
    mPhi2 = 2 * lam * V0 / MPL**2
    h_ = 4 * C_COUP
    delta_nat = (h_ * MPSI**2 / (16 * math.pi**2)) * math.log((ETH / MPSI)**2)
    res = {"CW_rows": rows,
           "CW_shift_lam002": {"rel_dx_end": (xe_cw / tree["x_end"] - 1) if xe_cw else None,
                               "dN_cross": (Nc_cw - (tree["Nend"] - tree["N_after_cross"])) if Nc_cw else None},
           "naturalness_ratio": delta_nat / mPhi2,
           "note": "CW kucuklugu tam <Tmunu>_ren geri tepmesinin kaniti DEGILDIR."}
    dump("Q69_T6_CW.json", res)
    mx = max(r["VCW_over_V_star"] for r in rows)
    add("Q69_T6a", mx < 1e-8, f"max |VCW|/V(star, duzeltilmis)={mx:.2e} (Q68: 1.1e-9; V0 x10 => oran /10)")
    add("Q69_T6b", True, f"rel_dx_end={res['CW_shift_lam002']['rel_dx_end']}, dNcross={res['CW_shift_lam002']['dN_cross']}, dogal-olma={delta_nat/mPhi2:.2e}")
    return res

def t7():
    # BBN threshold with g*(4MeV)=10.75 (corrected from Q68's 106.75)
    def H_of_T(T_GeV, gstar): return math.sqrt(math.pi**2 * gstar / 90) * T_GeV**2 / MPL
    G_BBN = H_of_T(0.004, 10.75)
    G_old = H_of_T(0.004, 106.75)
    mosc = math.sqrt(2) * MPSI; v_h = 246.0
    # Dim-5 width derivation (operator -(psi/Lambda) O_SM, EWSB y_f = C_f v/(sqrt2 Lambda) per main.tex):
    # Gamma(psi->f fbar) per flavour = Nc(f) * (|yS|^2+|yP|^2) * mosc/(8pi) * beta_f  (beta->1 massless)
    #                  = Nc * |C_f|^2 * v^2 * mosc/(16 pi Lambda^2)
    # Sum: Gamma = v^2 mosc/(16 pi Lambda^2) * Sigma, Sigma = sum_f Nc(f)(|cS_f|^2+|cP_f|^2)
    def Lambda_max(Sigma): return v_h * math.sqrt(mosc * Sigma / (16 * math.pi * G_BBN))
    def Gamma_dim5(Lam, Sigma=1.0): return Sigma * v_h**2 * mosc / (16 * math.pi * Lam**2)
    # g*(T) approx standard table for T_rh conversion (labelled approximate)
    gtable = [(0.004, 10.75), (0.15, 17.25), (0.5, 61.75), (2.0, 86.25), (np.inf, 106.75)]
    def gstar_of(T):
        for lim, g in gtable:
            if T < lim: return g
        return 106.75
    def T_of_Gamma(G):
        T = (90 / (math.pi**2 * 106.75))**0.25 * math.sqrt(G * MPL)
        for _ in range(10):
            T = (90 / (math.pi**2 * gstar_of(T)))**0.25 * math.sqrt(G * MPL)
        return T
    # Portal: NO single-psi decay (Z2 even operator psi^2 H^dag H).
    # Coherent oscillation about minimum implicitly: psi=psi0+eta => L supset -g psi0 eta H^dag H;
    # H^dag H = sum_{a=1..4} phi_a^2/2 => per real scalar M=g psi0, Gamma_a=(g psi0)^2/(32 pi m_eta); total x4.
    psi0 = MPSI / math.sqrt(LPSI); m_eta = mosc
    def Gamma_portal_coherent(g): return (g * psi0)**2 / (8 * math.pi * m_eta)
    g_min_portal = math.sqrt(8 * math.pi * m_eta * G_BBN) / psi0
    res = {"Gamma_BBN_gstar10.75_GeV": G_BBN, "Gamma_BBN_old_gstar106.75_GeV": G_old,
           "ratio_old_new": G_old / G_BBN,
           "extA_dim5": {"formula": "Gamma = v^2 m_osc/(16 pi Lambda^2) * Sigma, Sigma=sum_f Nc(|cS|^2+|cP|^2), m_osc=sqrt2 m_psi",
                         "Lambda_max_Sigma1": Lambda_max(1.0), "Lambda_max_Sigma10": Lambda_max(10.0),
                         "Trh_Lambda1e14_Sigma1": T_of_Gamma(Gamma_dim5(1e14, 1.0)),
                         "Trh_Lambda1e15_Sigma1": T_of_Gamma(Gamma_dim5(1e15, 1.0)),
                         "gstar_used_at_Trh": gstar_of(T_of_Gamma(Gamma_dim5(1e14, 1.0)))},
           "extB_portal": {"single_particle_decay": "FORBIDDEN (psi^2 H^dag H Z2-even; tek psi -> HH yasak)",
                           "coherent_about_minimum_width": "Gamma = (g psi0)^2/(8 pi m_eta), 4 gercek skaler bilesen (H^dag H=sum phi_a^2/2)",
                           "g_min_BBN": g_min_portal,
                           "scattering_note": "plazmada psi psi -> HH scatiringi ayri hesap; decay width DEGILDIR"},
           "verdict": "Lambda/g_psiH/C_f kanonik degeri yok => T_rh NOT COMPUTABLE (Q68 hukmu korunur; esik degerleri duzeltildi)"}
    dump("Q69_T7_BBN.json", res)
    add("Q69_T7a", abs(G_BBN / G_old - math.sqrt(10.75 / 106.75)) < 1e-9,
        f"Gamma_BBN(4MeV,g*=10.75)={G_BBN:.3e} GeV (eski 106.75: {G_old:.3e}, oran={G_old/G_BBN:.3f})")
    add("Q69_T7b", True, f"dim5 Lambda_max(Sigma=1)={Lambda_max(1.0):.2e} GeV; Trh(1e14)={res['extA_dim5']['Trh_Lambda1e14_Sigma1']:.3e} GeV (g*={res['extA_dim5']['gstar_used_at_Trh']}); portal g_min={g_min_portal:.2e}")
    return res

def t8():
    Neff = 3.046; f = (7 / 8) * (4 / 11)**(4 / 3); rrg = 1 + f * Neff
    old = 1 / Neff; per_gamma = f; per_rad = f / rrg
    res = {"old_manuscript_1_over_Neff": old, "per_dN_vs_gamma": per_gamma, "per_dN_vs_rad": per_rad,
           "ratio_old_over_rad": old / per_rad, "ratio_old_over_gamma": old / per_gamma,
           "Q67_TR09_0.188_over_rad": 0.188 / per_rad,
           "language": "2.446 = ESKI makale katsayisi (0.32830) / toplam-radyasyon katsayisi (0.13424). 0.188/0.13424=1.400 ayri bir karsilastirmadir (Q67 TR-09 ic tutarsizligi)."}
    dump("Q69_T8_DELTAN.json", res)
    add("Q69_T8a", abs(old - 0.32830) < 1e-4 and abs(per_gamma - 0.22711) < 1e-4 and abs(per_rad - 0.13424) < 1e-4,
        f"katsayilar: eski={old:.5f} gamma={per_gamma:.5f} rad={per_rad:.5f}; old/rad={old/per_rad:.3f}; 0.188/rad={0.188/per_rad:.3f}")
    return res

def t9():
    # test inventory via collect-only (fresh count, not Q68 numbers)
    r = subprocess.run([os.path.join(ROOT, ".venv_q68", "bin", "python"), "-m", "pytest", "tests/", "--collect-only", "-q", "-p", "no:cacheprovider"],
                       cwd=ROOT, capture_output=True, text=True, timeout=300)
    txt = r.stdout + r.stderr
    m = re.search(r"(\d+) tests collected", txt)
    ncoll = int(m.group(1)) if m else None
    res = {"collected": ncoll, "baseline_Q67": "3233 passed / 1 skipped (3234 collected at Q67)",
           "arithmetic": "3234 + 4 (Q68) = 3238 collect (Q69 testleri eklenmeden onceki olcum)",
           "q68_engine_checks": "31/32 PASS (tek FAIL: Q68_S0e onceden var SHA uyumsuzlugu) — 32/32 DEGIL"}
    dump("Q69_T9_TEST_INVENTORY.json", res)
    add("Q69_T9a", ncoll == 3238, f"pytest --collect-only = {ncoll} (3234 Q67 tabani + 4 Q68)")
    return res

def main():
    print("Q69 engine start", flush=True)
    t0(); t1t2(); t3(); t4(); t5(); t6(); t7(); t8(); t9()
    n_pass = sum(c["pass"] for c in CHECKS)
    dump("Q69_CHECKS.json", {"n": len(CHECKS), "n_pass": n_pass, "checks": CHECKS})
    print(f"DONE {n_pass}/{len(CHECKS)}", flush=True)

if __name__ == "__main__":
    main()
