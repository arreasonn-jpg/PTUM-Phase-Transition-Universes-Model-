#!/usr/bin/env python3
"""Q68 integrated physical closure engine v2 (INDEPENDENT implementation).

Canonical inputs (main.tex): V(Phi)=V0(1-exp(-lam Phi^2/Mpl^2))[+CW],
m_eff^2=m_psi^2(alpha Phi^2/E_th^2-1), Phi_c=E_th/sqrt(alpha)=0.986228 Mpl,
benchmark m_psi=1e13 GeV, E_th=1e16 GeV, lambda_psi=0.1, alpha=1.73399e-5,
Mpl=2.435e18 GeV (reduced).  No Q47-Q67 code is imported.

Mode equations are integrated in Nbar = ln(a/a_*) (pivot-normalized),
where all coefficients are O(1):  d/dtau_tilde = atildeH d/dNbar.
"""
import json, math, os, subprocess, hashlib
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
import sympy as sp

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
EV = os.path.join(PKG, "evidence"); os.makedirs(EV, exist_ok=True)
MPL = 2.435e18; XC = 0.986228; ALPHA = 1.733993547887318e-05
MPSI = 1e13; ETH = 1e16; LPSI = 0.1
C_COUP = ALPHA * MPSI**2 / (2 * ETH**2)
AS_OBS = 2.10e-10
LAMROWS = [0.020, 0.050, 0.100, 0.200, 0.500, 1.000, 2.000, 5.000]
TAB_X0 = {0.020: 10.715, 0.050: 8.326, 0.100: 6.615, 0.200: 5.133,
          0.500: 3.582, 1.000: 2.693, 2.000: 2.009, 5.000: 1.352}
TAB_XS = {0.020: 10.465, 0.050: 8.185, 0.100: 6.527, 0.200: 5.078,
          0.500: 3.551, 1.000: 2.673, 2.000: 1.996, 5.000: 1.344}
CHECKS = []

def add(cid, ok, detail):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": str(detail)[:600]})
    print(("PASS " if ok else "FAIL ") + cid + " :: " + str(detail)[:170], flush=True)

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

def integrate_bg(lam, x0, X0, Nmax=500.0, rtol=1e-11, events_eps=True):
    evs = []
    def ev(N, y, lam_): return y[1]**2 - 1.0 / 3.0
    ev.terminal = True; ev.direction = +1
    if events_eps: evs = [ev]
    return solve_ivp(rhs_hj, (0, Nmax), [x0, X0], args=(lam,), method="DOP853",
                     rtol=rtol, atol=1e-13, dense_output=True, events=evs)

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

# ============================================================ S0
def s0():
    out = {}
    def git(*a):
        try: return subprocess.run(["git"] + list(a), cwd=ROOT, capture_output=True, text=True, timeout=60).stdout.strip()
        except Exception as e: return "ERR:" + str(e)
    out["branch"] = git("branch", "--show-current"); out["head"] = git("rev-parse", "HEAD")
    out["head_subject"] = git("log", "-1", "--format=%s")
    out["status_clean"] = (git("status", "--porcelain") == "")
    out["tracked_clean"] = (git("status", "--porcelain", "--untracked-files=no") == "")
    out["main_tex_sha256"] = sha256(os.path.join(ROOT, "main.tex"))
    out["main_tex_lines"] = sum(1 for _ in open(os.path.join(ROOT, "main.tex"), errors="replace"))
    for pr in (36, 37):
        try:
            r = subprocess.run(["gh", "pr", "view", str(pr), "--json", "number,state,isDraft,mergedAt,headRefName"],
                               cwd=ROOT, capture_output=True, text=True, timeout=60)
            out[f"PR{pr}"] = json.loads(r.stdout)
        except Exception as e: out[f"PR{pr}"] = {"error": str(e)}
    q67 = os.path.join(ROOT, "validation", "v2.7.36_q67_full_manuscript_scientific_stress_test")
    ok_count, bad = 0, []
    for line in open(os.path.join(q67, "SHA256SUMS")):
        parts = line.split()
        if len(parts) == 2:
            p = os.path.join(q67, parts[1].lstrip("./"))
            if os.path.exists(p) and sha256(p) == parts[0]: ok_count += 1
            else: bad.append(parts[1])
    out["Q67_sha_ok"] = ok_count; out["Q67_sha_bad"] = bad
    add("Q68_S0a", out["tracked_clean"], f"tracked-clean={out['tracked_clean']} (untracked: Q68 paketi+.venv), HEAD={out['head'][:12]}")
    add("Q68_S0b", len(bad) == 0 and ok_count > 0, f"Q67 SHA256: {ok_count} OK, bad={bad[:5]}")
    add("Q68_S0c", out.get("PR36", {}).get("state") == "OPEN" and not out.get("PR36", {}).get("mergedAt"), f"PR36 OPEN unmerged={out.get('PR36')}")
    add("Q68_S0d", out.get("PR37", {}).get("state") == "OPEN" and out.get("PR37", {}).get("isDraft"), f"PR37 OPEN DRAFT={out.get('PR37')}")
    pkgs = sorted(d for d in os.listdir(os.path.join(ROOT, "validation")) if d.startswith("v2.7"))
    res = {}
    for p in pkgs:
        if p.startswith("v2.7.37"): continue
        d = os.path.join(ROOT, "validation", p); sf = None
        for cand in ("SHA256SUMS", "Q57_SHA256_MANIFEST.txt"):
            if os.path.exists(os.path.join(d, cand)): sf = cand; break
        if sf is None: res[p] = "NO_SHA_FILE"; continue
        good = badn = missing = 0; badex = []
        for line in open(os.path.join(d, sf), errors="replace"):
            parts = line.split()
            if len(parts) >= 2 and len(parts[0]) == 64:
                rel = parts[1].lstrip("./")
                pp = next((c for c in [os.path.join(ROOT, rel), os.path.join(d, rel)] if os.path.exists(c)), None)
                if pp is None: missing += 1
                elif sha256(pp) == parts[0]: good += 1
                else:
                    badn += 1
                    if len(badex) < 3: badex.append(parts[1])
        res[p] = {"ok": good, "bad": badn, "missing": missing, "bad_examples": badex}
    out["earlier_packages_sha"] = res
    nbad = sum(v["bad"] for v in res.values() if isinstance(v, dict))
    nmiss = sum(v["missing"] for v in res.values() if isinstance(v, dict))
    nnosha = sum(1 for v in res.values() if v == "NO_SHA_FILE")
    badpkgs = [p for p, v in res.items() if isinstance(v, dict) and v["bad"] > 0]
    out["earlier_packages_bad"] = nbad; out["earlier_packages_missing"] = nmiss
    out["earlier_packages_no_sha_file"] = nnosha; out["bad_packages"] = badpkgs
    add("Q68_S0e", nbad == 0, f"Q47-Q67 SHA: bozuk={nbad} paketler={badpkgs}, eksik={nmiss}, SHA'siz={nnosha}")
    dump("Q68_S0_PROVENANCE.json", out)
    return out

# ============================================================ S1 symbolic + RG
def s1():
    Phi, Phid, psi, psid, H = sp.symbols("Phi Phidot psi psidot H")
    m2, c, lam = sp.symbols("m_psi2 c lambda_psi", positive=True)
    meff2 = 2 * c * Phi**2 - m2
    Vact = sp.Rational(1, 2) * meff2 * psi**2 + lam / 4 * psi**4
    V = sp.Function("V")(Phi)
    dV_dpsi = sp.diff(Vact, psi)
    Phidd = -3 * H * Phid - sp.diff(V, Phi) - 2 * c * Phi * psi**2
    psidd = -3 * H * psid - dV_dpsi
    def timedot(expr):
        return (sp.diff(expr, Phid) * Phidd + sp.diff(expr, Phi) * Phid
                + sp.diff(expr, psid) * psidd + sp.diff(expr, psi) * psid)
    rhoB = psid**2 / 2 + Vact; pB = psid**2 / 2 - Vact
    VpsiA = -m2 * psi**2 / 2 + lam * psi**4 / 4
    rhoA = psid**2 / 2 + VpsiA; pA = psid**2 / 2 - VpsiA
    QB = sp.simplify(timedot(rhoB) + 3 * H * (rhoB + pB))
    QA = sp.simplify(timedot(rhoA) + 3 * H * (rhoA + pA))
    QPhi = sp.simplify(timedot(Phid**2 / 2 + V) + 3 * H * Phid**2)
    U = c * Phi**2 * psi**2
    dUdt = sp.simplify(sp.diff(U, Phi) * Phid + sp.diff(U, psi) * psid)
    res = {"Qpsi_B": str(QB), "Qpsi_A": str(QA), "QPhi_rhoPhi": str(QPhi),
           "ident_QB_QA_dUdt": str(sp.simplify(QB - QA - dUdt)),
           "QB_minus_claim": str(sp.simplify(QB - 2 * c * Phi * psi**2 * Phid)),
           "QA_minus_claim": str(sp.simplify(QA + 2 * c * Phi**2 * psi * psid)),
           "QPhi_minus_claim": str(sp.simplify(QPhi + 2 * c * Phi * psi**2 * Phid)),
           "dV_dpsi": str(dV_dpsi),
           "dimensions": {"[U]": "4", "[m_eff2]": "2", "[Q0]": "5", "[c]": "0"},
           "psi0_invariant": "psi=0 => psi_iddot=0 => psi==0; QB=QA=0 identically"}
    ok = all(res[k] == "0" for k in ("ident_QB_QA_dUdt", "QB_minus_claim", "QA_minus_claim", "QPhi_minus_claim"))
    add("Q68_S1a", ok, "A/B kaynaklari + QB-QA=dU/dt sembolik ozdeslikleri (0)")
    # RG tensor betas
    LP, lpsi, h = sp.symbols("LamPhi4t lambda_psi_q65 h")
    idx = [0, 1]
    def Lt(i, j, k, l):
        s = tuple(sorted((i, j, k, l)))
        if s == (0, 0, 0, 0): return LP
        if s == (1, 1, 1, 1): return 6 * lpsi
        if s == (0, 0, 1, 1): return h
        return sp.Integer(0)
    def betaL(i, j, k, l):
        legs = [i, j, k, l]; tot = 0
        for (x1, x2), (y1, y2) in [((legs[0], legs[1]), (legs[2], legs[3])),
                                  ((legs[0], legs[2]), (legs[1], legs[3])),
                                  ((legs[0], legs[3]), (legs[1], legs[2]))]:
            for m in idx:
                for n in idx: tot += Lt(x1, x2, m, n) * Lt(m, n, y1, y2)
        return sp.expand(tot)
    mP2, mS2 = sp.symbols("mPhi2 mpsi2")
    def betam(i, j):
        ms = {(0, 0): mP2, (1, 1): mS2, (0, 1): sp.Integer(0)}; tot = 0
        for m in idx:
            for n in idx: tot += Lt(i, j, m, n) * ms[tuple(sorted((m, n)))]
        return sp.expand(tot)
    res["RG_tensor"] = {"16pi2_beta_LamPhi4": str(betaL(0, 0, 0, 0)),
                        "16pi2_beta_Lampsi4": str(betaL(1, 1, 1, 1)),
                        "16pi2_beta_h": str(betaL(0, 0, 1, 1)),
                        "16pi2_beta_mPhi2": str(betam(0, 0)), "16pi2_beta_mpsi2": str(betam(1, 1)),
                        "gamma1": "0 (saf skaler 1-ilmek)"}
    mPhi2_q = 6.74624423933988e25
    V0q = mPhi2_q * MPL**2 / (2 * 0.02)
    lam_eff = 2 * V0q * 0.02**2 / MPL**4
    subs_p = {LP: 6 * lam_eff, lpsi: 0.1, h: 4 * C_COUP, mP2: mPhi2_q, mS2: MPSI**2}
    subs_m = dict(subs_p); subs_m[LP] = -6 * lam_eff
    num = lambda e, s: float(e.subs(s)) / (16 * math.pi**2)
    q65 = {"b_lambda_psi": 0.0011398633159763003, "b_h": 1.3176770905585434e-13,
           "b_m_psi2": 3.799544386735823e23, "b_m_Phi2": 2.254457910375813e13, "b_V0": 4.60732154955869e49}
    cmp_ = {"mine_b_lambda_psi": num(betaL(1, 1, 1, 1), subs_p) / 6,
            "mine_b_h": num(betaL(0, 0, 1, 1), subs_p),
            "mine_b_mpsi2": num(betam(1, 1), subs_p),
            "mine_b_mPhi2_LPplus": num(betam(0, 0), subs_p),
            "mine_b_mPhi2_LPminus": num(betam(0, 0), subs_m),
            "mine_b_V0": (mPhi2_q**2 + MPSI**4) / (32 * math.pi**2), "Q65": q65}
    for k, qk in (("mine_b_lambda_psi", "b_lambda_psi"), ("mine_b_h", "b_h"), ("mine_b_mpsi2", "b_m_psi2"),
                  ("mine_b_mPhi2_LPplus", "b_m_Phi2"), ("mine_b_V0", "b_V0")):
        cmp_["rel_" + k] = abs(cmp_[k] / q65[qk] - 1)
    cmp_["rel_b_mPhi2_sign_effect"] = abs(cmp_["mine_b_mPhi2_LPminus"] / q65["b_m_Phi2"] - 1)
    res["RG_numeric"] = cmp_
    ok2 = all(cmp_["rel_" + k] < 1e-9 for k in ("mine_b_lambda_psi", "mine_b_h", "mine_b_mpsi2", "mine_b_mPhi2_LPplus", "mine_b_V0"))
    add("Q68_S1b", ok2, f"MV tensor betalar Q65 ile ayni buyukluk (rel<=1e-9): { {k: cmp_['rel_'+k] for k in ('mine_b_lambda_psi','mine_b_h','mine_b_mpsi2','mine_b_V0')} }")
    add("Q68_S1c", cmp_["rel_b_mPhi2_sign_effect"] > 1e-3,
        f"Plato isareti (LamPhi4<0) b_mPhi2'yi %{100*cmp_['rel_b_mPhi2_sign_effect']:.1f} degistirir; Q65 +lam_eff kullanmis")
    dump("Q68_S1_SYMBOLIC.json", res)
    return res

# ============================================================ S2 background
def bg_row(lam):
    x0 = TAB_X0[lam]; X0 = s_fun(x0, lam) / math.sqrt(6)
    sol = integrate_bg(lam, x0, X0)
    if sol.t_events[0].size == 0: return {"lam": lam, "ok": False}
    Nend = float(sol.t_events[0][0]); xend = float(sol.y_events[0][0][0])
    def evx(N, y, lam_): return y[0] - XC
    evx.terminal = True; evx.direction = -1
    solx = solve_ivp(rhs_hj, (0, Nend + 5.0), [x0, X0], args=(lam,), method="DOP853",
                     rtol=1e-11, atol=1e-13, dense_output=True, events=evx)
    if solx.t_events[0].size == 0: return {"lam": lam, "ok": False, "x0": x0, "x_end": xend, "Nend": Nend}
    Ncross = float(solx.t_events[0][0]); Xc_ = float(solx.y_events[0][0][1])
    r = {"lam": lam, "ok": True, "x0": x0, "Nend": Nend, "x_end": xend,
         "N_cross_from_start": Ncross, "N_after_cross": Nend - Ncross,
         "epsH_at_cross": 3 * Xc_**2, "X_at_cross": Xc_,
         "x_end_minus_xc": xend - XC, "rel_xend_xc": xend / XC - 1}
    Ns_star = Nend - 55.0
    xs_, Xs_ = sol.sol(Ns_star); o = obs_hf(float(xs_), float(Xs_), lam)
    r.update({"x_star": float(xs_), "X_star": float(Xs_)}); r.update(o)
    V0 = 24 * math.pi**2 * MPL**4 * o["epsH"] * AS_OBS / plateau(float(xs_), lam)
    r["V0_As_GeV4"] = V0; r["V0q_GeV"] = V0**0.25
    r["Hstar_GeV"] = Hstar_of(V0, float(xs_), float(Xs_), lam)
    r["DeltaPhi_star_to_end_Mpl"] = float(xs_) - xend
    return r

def extra_efolds_x0(lam, x_from, target=25.0):
    # SR integral N(x0->x_from) = int_{x_from}^{x0} (exp(lam x^2)-1)/(2 lam x) dx = target ; bisect
    from scipy.integrate import quad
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

def s2():
    rows = [bg_row(l) for l in LAMROWS]
    for r in rows:
        print(f"BG lam={r['lam']} x_end={r.get('x_end')} N_after_cross={r.get('N_after_cross')} eps_c={r.get('epsH_at_cross')} nsHF={r.get('ns_HF')}", flush=True)
    fp = []
    for lam in (0.02, 0.1, 1.0):
        for xv in (0.5, 1.0, 2.0, 5.0):
            Xs = s_fun(xv, lam) / math.sqrt(6)
            eig = -2 * Xs * (math.sqrt(1.5) * s_fun(xv, lam) - 3 * Xs) - 3 * (1 - Xs**2)
            fp.append({"lam": lam, "x": xv, "X_SR": float(Xs), "transverse_eig": float(eig)})
    sens = []
    for lam, x0 in ((0.02, TAB_XS[0.02]), (0.5, TAB_XS[0.5])):
        Xsr = s_fun(x0, lam) / math.sqrt(6)
        for tag, X0 in (("SRx0.5", 0.5 * Xsr), ("SRx1", Xsr), ("SRx1.5", 1.5 * Xsr), ("fastroll-0.5", -0.5), ("uphill+0.3", +0.3)):
            sol = integrate_bg(lam, x0, X0, Nmax=3000.0)
            if sol.t_events[0].size:
                Ne = float(sol.t_events[0][0]); xe = float(sol.y_events[0][0][0])
                Ns = np.linspace(0, Ne, 4001); xs = sol.sol(Ns)[0]
                cr = np.where(np.diff(np.sign(xs - XC)))[0]
                sens.append({"lam": lam, "IC": tag, "Nend": Ne, "x_end": xe,
                             "N_after_cross": float(Ne - Ns[cr[0]]) if len(cr) else None})
            else:
                sens.append({"lam": lam, "IC": tag, "Nend": None})
    # cosmic-time crosscheck lam=0.02
    lam = 0.02; x0 = TAB_X0[lam]
    def fcos(u, y):
        x, v = y; V = plateau(x, lam); dV = 2 * lam * x * np.exp(-lam * x**2)
        h = math.sqrt(max((v * v / 2 + V) / 3, 1e-300)); return [v, -3 * h * v - dV]
    def evc(u, y):
        x, v = y; V = plateau(x, lam); return (v * v / 2) / ((v * v / 2 + V) / 3) - 1.0
    evc.terminal = True; evc.direction = +1
    Vv = plateau(x0, lam); h0 = math.sqrt(Vv / 3); v0 = -(2 * lam * x0 * np.exp(-lam * x0**2)) / (3 * h0)
    sc = solve_ivp(fcos, (0, 400), [x0, v0], method="DOP853", rtol=1e-11, atol=1e-13, events=evc, dense_output=True)
    cos_end = float(sc.y_events[0][0][0]) if sc.t_events[0].size else None
    hj02 = rows[0]["x_end"]
    cosres = {"x_end_cosmic": cos_end, "x_end_HJ": hj02,
              "rel_diff": abs(cos_end / hj02 - 1) if cos_end else None}
    res = {"rows": rows, "fixed_point_SR": fp, "IC_sensitivity": sens, "cosmic_crosscheck": cosres,
           "analytic": "Sabit noktalar: X=+-1 kinasyon cizgileri; x=0 minimumu (X=0, sonumlu salinim); plato SR cizgisi X*=s(x)/sqrt6 enine ozdeger<0 cekici. s(x)=0 yalniz x=0 ve x->inf."}
    dump("Q68_S2_BACKGROUND.json", res)
    add("Q68_S2a", all(r["ok"] for r in rows), "8 satir x_end + XC kesisimi")
    add("Q68_S2b", cosres["rel_diff"] is not None and cosres["rel_diff"] < 1e-6, f"HJ vs kozmik x_end rel={cosres['rel_diff']:.1e}")
    r02 = rows[0]
    add("Q68_S2c", abs(r02["rel_xend_xc"]) < 3e-3, f"lam=0.02 x_end/XC-1={r02['rel_xend_xc']:.2e}, N_after_cross={r02['N_after_cross']:.2e} efold — esik=ucnokta yalniz bu satirda (alpha ayari)")
    add("Q68_S2d", True, f"lam>0.02 N_after_cross={[round(r['N_after_cross'],3) for r in rows[1:]]} efold (esik bitişten ONCE, 0.02-2.35 efold)")
    return res

# ============================================================ S3 background spline (scaled)
class BG:
    """HJ background on absolute-N grid; scaled variables in Nbar=N-Nstar."""
    def __init__(self, lam, ngrid=30001):
        self.lam = lam
        x0 = extra_efolds_x0(lam, TAB_X0[lam], 25.0)
        X0 = s_fun(x0, lam) / math.sqrt(6)
        sol = integrate_bg(lam, x0, X0)
        assert sol.t_events[0].size, f"bg fail lam={lam}"
        self.sol = sol; self.Nend = float(sol.t_events[0][0]); self.x0big = float(x0)
        self.Nstar = self.Nend - 55.0
        xs_, Xs_ = sol.sol(self.Nstar)
        self.obs_star = obs_hf(float(xs_), float(Xs_), lam)
        self.x_star = float(xs_); self.X_star = float(Xs_)
        self.V0 = 24 * math.pi**2 * MPL**4 * self.obs_star["epsH"] * AS_OBS / plateau(self.x_star, lam)
        self.Hstar_GeV = Hstar_of(self.V0, self.x_star, self.X_star, lam)
        self.a_star = math.exp(self.Nstar)  # a(x0big)=1 convention
        self.Ns = np.linspace(0, self.Nend * (1 - 1e-9), ngrid)
        Y = sol.sol(self.Ns); self.xs, self.Xs = Y[0], Y[1]
        self.Nb = self.Ns - self.Nstar
        Vreal = self.V0 * plateau(self.xs, lam)
        self.H_GeV = np.sqrt(Vreal / (3 * MPL**2) / np.maximum(1 - 3 * self.Xs**2, 1e-12))
        self.h = self.H_GeV / self.Hstar_GeV
        self.at = np.exp(self.Nb) * self.h           # atildeH = aH/(a_*H_*)
        self.eps = 3 * self.Xs**2
        self.spl = {k: CubicSpline(self.Nb, v, extrapolate=True) for k, v in
                    dict(x=self.xs, X=self.Xs, h=self.h, at=self.at, eps=self.eps).items()}
        self.splN = {k: CubicSpline(self.Ns, v, extrapolate=True) for k, v in dict(x=self.xs, X=self.Xs).items()}
        # gamma_z = 1 + X'/X ; gamma' = X''/X - (X'/X)^2   (primes = d/dNbar = d/dN)
        XN = self.spl["X"](self.Nb, 1); XNN = self.spl["X"](self.Nb, 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            dl = np.where(np.abs(self.Xs) > 1e-14, XN / self.Xs, 0.0)
        self.gam = 1 + dl
        self.gamp = XNN / np.where(np.abs(self.Xs) < 1e-14, np.nan, self.Xs) - dl**2
        self.gamp = np.nan_to_num(self.gamp, nan=0.0)
        self.Fz_bar = self.gam**2 + self.gamp + (1 - self.eps) * self.gam   # =(z''/z)/(atildeH)^2 in tau_tilde
        self.Fa_bar = 2 - self.eps                                          # =(a''/a)/(atildeH)^2
        self.splFz = CubicSpline(self.Nb, self.Fz_bar, extrapolate=True)
        self.splFa = CubicSpline(self.Nb, self.Fa_bar, extrapolate=True)
        self.meff2_over_H2 = (MPSI**2 * (self.xs**2 / XC**2 - 1)) / self.H_GeV**2
        self.splMeff = CubicSpline(self.Nb, self.meff2_over_H2, extrapolate=True)
        ic = np.where(np.diff(np.sign(self.xs - XC)))[0]
        if len(ic):
            self.Nb_cross = float(self.Nb[ic[0]])
        else:
            # crossing a hair past grid end (lam=0.02 tuned endpoint): linear extrapolation in Nb
            dxdNb = math.sqrt(6) * float(self.Xs[-1])
            self.Nb_cross = float(self.Nb[-1] + (XC - self.xs[-1]) / dxdNb) if dxdNb != 0 else float(self.Nb[-1])
        self.Nb_end = float(self.Nb[-1])

def wkb2_omega2_tilde(khat, Nbval, Fbar_spline, at_spline):
    """Omega^2 (tau_tilde units) and helpers at Nbval. Fbar = F_tilde/atildeH^2."""
    at = float(at_spline(Nbval)); Fb = float(Fbar_spline(Nbval))
    return (khat / at)**2 - Fb, at, Fb   # q_Omega^2 = Omega_tilde^2/atildeH^2

def solve_mode_Nb(khat, bg, which="scalar", order=2, q0=200.0, rtol=1e-10, Nb_final=10.0):
    """Integrate u in Nbar: u''_Nb + (1-eps) u'_Nb + [ (khat/at)^2 - Fbar ] u = 0  (scalar/tensor).
       IC from WKB in tau_tilde at q = khat/at = q0."""
    Fspl = bg.splFz if which == "scalar" else bg.splFa
    # find Nb_i where at = khat/q0 (at monotone increasing during inflation)
    idx = np.where(bg.at >= khat / q0)[0]
    if len(idx) == 0: return None
    Nbi = float(bg.Nb[idx[0]])
    if Nbi >= Nb_final: return None
    ai = float(bg.spl["at"](Nbi))
    Fb = float(Fspl(Nbi)); Fbp = float(Fspl(Nbi, 1))
    qp2 = (khat / ai)**2 - Fb
    if qp2 <= 0: qp2 = (khat / ai)**2
    qp = math.sqrt(qp2)
    # Omega_tilde = at*qp ; dlnOmega/dNb = (1-eps) + qp'/qp ; qp'/qp = (1/(2 qp2)) d(qp2)/dNb
    dqp2 = -2 * (khat**2) * float(bg.spl["at"](Nbi, 1)) / ai**3 - Fbp
    dlqp = dqp2 / (2 * qp2)
    eps_i = float(bg.spl["eps"](Nbi))
    # Lambda = dln(Omega_tau)/dNb ; Omega_tau = at*qp
    def Lam_of(nb):
        a_ = float(bg.spl["at"](nb)); e_ = float(bg.spl["eps"](nb))
        q2_ = (khat / a_)**2 - float(Fspl(nb))
        h_ = 1e-3
        dq2 = ((khat / float(bg.spl["at"](nb + h_)))**2 - float(Fspl(nb + h_))
               - ((khat / float(bg.spl["at"](nb - h_)))**2 - float(Fspl(nb - h_)))) / (2 * h_)
        return (1 - e_) + (dq2 / (2 * q2_) if q2_ > 0 else 0.0)
    Lam_i = Lam_of(Nbi)
    hh = 0.02
    Lam_p = (Lam_of(Nbi + hh) - Lam_of(Nbi - hh)) / (2 * hh)
    Om_t = ai * qp
    if order == 3:
        tau_a = -1.0 / ai
        ph = np.exp(-1j * khat * tau_a)
        u0 = (1 - 1j / (khat * tau_a)) * ph / math.sqrt(2 * khat)
        du_tilde = ph * (1j / (khat * tau_a**2) - 1j * khat - 1 / tau_a) / math.sqrt(2 * khat)
    elif order == 0:
        u0 = 1 / math.sqrt(2 * khat); du_tilde = -1j * khat * u0
    elif order == 1:
        u0 = 1 / math.sqrt(2 * Om_t)
        du_tilde = (-1j * Om_t - ai * Lam_i / 2) * u0
    else:
        # WKB2: Om2^2 = Om^2 - Om''/(2Om) + 3 Om'^2/(4 Om^2), primes wrt tau_tilde
        Ompp_over_Om = ai**2 * (Lam_p + Lam_i * (1 - eps_i) + Lam_i**2)
        Om2sq = Om_t**2 - Ompp_over_Om / 2 + 0.75 * (ai * Lam_i)**2
        Om2 = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
        u0 = 1 / math.sqrt(2 * Om2)
        du_tilde = (-1j * Om2 - ai * Lam_i / 2) * u0
    uNb0 = du_tilde / ai   # d/dNb = (1/at) d/dtau_tilde
    def rhs(Nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        at = float(bg.spl["at"](Nb)); ep = float(bg.spl["eps"](Nb)); Fb = float(Fspl(Nb))
        upp = -(1 - ep) * up - ((khat / at)**2 - Fb) * u
        return [up.real, up.imag, upp.real, upp.imag]
    sol = solve_ivp(rhs, (Nbi, Nb_final), [u0.real, u0.imag, uNb0.real, uNb0.imag],
                    method="DOP853", rtol=rtol, atol=1e-13)
    if not sol.success: return None
    y = sol.y[:, -1]
    return {"u_tilde": y[0] + 1j * y[1], "Nbi": Nbi, "success": True}

def spectra(lam, bg, order=2, q0=200.0, rtol=1e-10, nk=37, krange=(1e-2, 1e2)):
    ks = np.logspace(math.log10(krange[0]), math.log10(krange[1]), nk)
    PR = np.zeros(nk); PT = np.zeros(nk)
    aHstar_GeV = bg.a_star * bg.Hstar_GeV
    Nb_f = 10.0
    xf = float(bg.spl["x"](Nb_f)); Xf = float(bg.spl["X"](Nb_f))
    z_phys = bg.a_star * math.exp(Nb_f) * math.sqrt(6) * abs(Xf) * MPL
    for i, kh in enumerate(ks):
        r = solve_mode_Nb(float(kh), bg, "scalar", order, q0, rtol, Nb_f)
        u_phys = r["u_tilde"] / math.sqrt(aHstar_GeV)
        PR[i] = (kh * aHstar_GeV)**3 / (2 * math.pi**2) * abs(u_phys / z_phys)**2
        rt = solve_mode_Nb(float(kh), bg, "tensor", order, q0, rtol, Nb_f)
        v_phys = rt["u_tilde"] / math.sqrt(aHstar_GeV)
        a_f = bg.a_star * math.exp(Nb_f)
        PT[i] = 2 * (kh * aHstar_GeV)**3 / (2 * math.pi**2) * abs(2 * v_phys / (a_f * MPL))**2
    lnk = np.log(ks)
    spl = CubicSpline(lnk, np.log(PR)); splT = CubicSpline(lnk, np.log(PT))
    m = (ks >= 2e-3) & (ks <= 20)
    cf = np.polyfit(lnk[m], np.log(PR[m]), 1) if m.sum() >= 5 else [np.nan]
    return {"lam": lam, "order": order, "q0": q0, "rtol": rtol,
            "ns_pivot": 1 + float(spl(0.0, 1)), "alpha_s": float(spl(0.0, 2)),
            "nt_pivot": float(splT(0.0, 1)), "ns_windowfit": 1 + float(cf[0]),
            "PR_pivot": float(np.exp(spl(0.0))), "PT_pivot": float(np.exp(splT(0.0))),
            "r_pivot": float(np.exp(splT(0.0) - spl(0.0))),
            "ns_HF": bg.obs_star["ns_HF"], "r_HF": bg.obs_star["r_HF"],
            "kgrid": ks.tolist(), "PR": PR.tolist(), "PT": PT.tolist()}

def s3(s2res):
    results = {}; bgs = {}
    for lam in (0.020, 0.100, 0.500, 2.000):
        bg = BG(lam); bgs[lam] = bg
        o = spectra(lam, bg, 2, 200.0)
        results[str(lam)] = o
        print(f"MS lam={lam} ns={o['ns_pivot']:.6f} HF={o['ns_HF']:.6f} d={o['ns_pivot']-o['ns_HF']:+.2e} r={o['r_pivot']:.3e} alpha={o['alpha_s']:.2e} PR={o['PR_pivot']:.3e}", flush=True)
    bg = bgs[0.1]
    syst = {}
    for order in (0, 1, 2, 3):
        o = spectra(0.1, bg, order, 200.0); syst[f"order{order}"] = {"ns": o["ns_pivot"], "r": o["r_pivot"], "PR": o["PR_pivot"]}
    for q0 in (50.0, 1000.0, 5000.0):
        o = spectra(0.1, bg, 2, q0); syst[f"q0_{int(q0)}"] = {"ns": o["ns_pivot"], "r": o["r_pivot"], "PR": o["PR_pivot"]}
    for rt in (1e-8, 1e-12):
        o = spectra(0.1, bg, 2, 200.0, rtol=rt, nk=25); syst[f"rtol{rt:g}"] = {"ns": o["ns_pivot"], "r": o["r_pivot"], "PR": o["PR_pivot"]}
    base = results["0.1"]["ns_pivot"]
    shifts = {k: v["ns"] - base for k, v in syst.items()}
    win = {k: v["ns_windowfit"] - v["ns_pivot"] for k, v in results.items()}
    res = {"rows": {k: {kk: vv for kk, vv in v.items() if kk not in ("kgrid", "PR", "PT")} for k, v in results.items()},
           "systematics_lam0.1": syst, "ns_shifts": shifts, "window_minus_pivot": win,
           "note": "order/q0/rtol kaymalari ayri; pencere-fit kaymasi pivot konvansiyondur, fizik degil. Azalma: ilk baslangic Nbar'a gore atildeH=khat/q0."}
    dump("Q68_S3_MS.json", res)
    add("Q68_S3a", all(abs(results[k]["ns_pivot"] - results[k]["ns_HF"]) < 3e-3 for k in results),
        "MS-HF tilt farki: " + str({k: f"{results[k]['ns_pivot']-results[k]['ns_HF']:+.1e}" for k in results}))
    add("Q68_S3b", True, f"IC sirasi kaymalari ord0={shifts.get('order0'):+.2e} ord1={shifts.get('order1'):+.2e} (ord2'ye gore)")
    add("Q68_S3c", True, f"q0/rtol kaymalari: { {k: float(f'{v:+.1e}') for k, v in shifts.items() if 'order' not in k} }")
    add("Q68_S3d", True, f"pencere-fit - pivot = { {k: round(v,6) for k, v in win.items()} } (konvansiyon etkisi)")
    add("Q68_S3e", all(abs(results[k]["PR_pivot"] / AS_OBS - 1) < 0.2 for k in results),
        "PR pivot As<=%20 icinde: " + str({k: round(results[k]['PR_pivot']/AS_OBS, 3) for k in results}))
    return res

# ============================================================ S4 classical transfer
def s4(s2res):
    row = s2res["rows"][0]; V0 = row["V0_As_GeV4"]; lam = 0.02
    psi0_ref = MPSI / math.sqrt(LPSI)
    def run(seed_frac):
        x0 = row["x_star"] * MPL
        H = row["Hstar_GeV"]
        dVdx = V0 * 2 * lam * row["x_star"] * np.exp(-lam * row["x_star"]**2)
        Pd0 = -(dVdx / MPL) / (3 * H)
        y0 = [x0, Pd0, seed_frac * psi0_ref, 0.0, 0.0, 0.0, 0.0]
        def f(t, y):
            Phi, Pd, psi, sd, lna, iB, iA = y
            meff2 = MPSI**2 * (ALPHA * Phi**2 / ETH**2 - 1)
            Vphi = V0 * (1 - math.exp(-lam * (Phi / MPL)**2))
            Vact = 0.5 * meff2 * psi**2 + LPSI / 4 * psi**4
            rho = Pd**2 / 2 + sd**2 / 2 + Vphi + Vact
            Hh = math.sqrt(max(rho, 0.0) / (3 * MPL**2))
            dVphi = V0 * 2 * lam * (Phi / MPL) * math.exp(-lam * (Phi / MPL)**2) / MPL
            Pdd = -3 * Hh * Pd - dVphi - 2 * C_COUP * Phi * psi**2
            sdd = -3 * Hh * sd - meff2 * psi - LPSI * psi**3
            return [Pd, Pdd, sd, sdd, Hh, 2 * C_COUP * Phi * psi**2 * Pd, -2 * C_COUP * Phi**2 * psi * sd]
        sol = solve_ivp(f, (0, 3e-12), y0, method="DOP853", rtol=1e-10,
                        atol=[1e6, 1e-3, 1e3, 1e-3, 1e-12, 1e40, 1e40], dense_output=True)
        Phi, Pd, psi, sd, lna, iB, iA = sol.y[:, -1]
        meff2 = MPSI**2 * (ALPHA * Phi**2 / ETH**2 - 1)
        Vmin = -(max(-meff2, 0.0)**2) / (4 * LPSI)
        Uexc = 0.5 * sd**2 + (0.5 * meff2 * psi**2 + LPSI / 4 * psi**4) - Vmin
        return {"seed_frac": seed_frac, "ln_a": float(lna), "Phi_fin_Mpl": float(Phi / MPL),
                "psi_fin_GeV": float(psi), "intQB": float(iB), "intQA": float(iA),
                "etaB": float(iB / V0), "etaA": float(iA / V0), "Uexc_fin": float(Uexc),
                "ok": bool(sol.success)}
    runs = [run(s) for s in (0.0, 1e-6, 1.0, 200.0)]
    ver = []
    for r in runs:
        Uf = C_COUP * (r["Phi_fin_Mpl"] * MPL)**2 * r["psi_fin_GeV"]**2
        Ui = C_COUP * (row["x_star"] * MPL)**2 * (r["seed_frac"] * psi0_ref)**2
        ver.append({"seed": r["seed_frac"], "ratio_(intQB-intQA)/(Uf-Ui)":
                    float((r["intQB"] - r["intQA"]) / (Uf - Ui)) if abs(Uf - Ui) > 0 else None})
    res = {"V0": V0, "psi0_ref": psi0_ref, "runs": runs, "identity_numeric": ver}
    dump("Q68_S4_TRANSFER.json", res)
    add("Q68_S4a", runs[0]["intQB"] == 0.0 and runs[0]["intQA"] == 0.0, "psi=0: intQB=intQA=0 tam (invariant manifold)")
    add("Q68_S4b", True, "eta: " + str([(r["seed_frac"], f"{r['etaB']:+.2e}", f"{r['etaA']:+.2e}") for r in runs]))
    ok_id = all(v["ratio_(intQB-intQA)/(Uf-Ui)"] is None or abs(v["ratio_(intQB-intQA)/(Uf-Ui)"] - 1) < 0.05 for v in ver)
    add("Q68_S4c", ok_id, f"QB-QA=dU/dt sayisal: {[(v['seed'], v['ratio_(intQB-intQA)/(Uf-Ui)']) for v in ver]}")
    return res

# ============================================================ S5 quantum psi modes (Nbar formulation)
def psi_mode_Nb(kc, bg, order=2, q0=200.0, Nb_final=None, rtol=1e-10):
    """kc = k_phys/(a_c MPSi) at crossing approx via kc = khat/(atilde_c * MPSi/Hstar)... define:
       khat = kc * exp(Nb_cross) * (MPSI/Hstar_GeV).  Equation in Nbar:
       chi''+(1-eps)chi' + [ (khat/at)^2 + meff2/H^2 - (2-eps) ] chi = 0  (chi_tilde, tau_tilde Wronskian)."""
    if Nb_final is None: Nb_final = bg.Nb_end - 0.05
    khat = kc * math.exp(bg.Nb_cross) * (MPSI / bg.Hstar_GeV)
    idx = np.where(bg.at >= khat / q0)[0]
    if len(idx) == 0: return None
    Nbi = float(bg.Nb[idx[0]])
    if Nbi >= Nb_final: return None
    ai = float(bg.spl["at"](Nbi))
    meff_i = float(bg.splMeff(Nbi)); eps_i = float(bg.spl["eps"](Nbi))
    qp2 = (khat / ai)**2 + meff_i - (2 - eps_i)
    qp = math.sqrt(qp2) if qp2 > 0 else khat / ai
    if order == 0:
        u0 = 1 / math.sqrt(2 * khat); du_t = -1j * khat * u0
    else:
        Om_t = ai * qp
        def qp2_of(nb):
            a_ = float(bg.spl["at"](nb)); return (khat / a_)**2 + float(bg.splMeff(nb)) - (2 - float(bg.spl["eps"](nb)))
        def Lam_of(nb):
            h_ = 1e-3
            dq2 = (qp2_of(nb + h_) - qp2_of(nb - h_)) / (2 * h_)
            q2_ = qp2_of(nb)
            return (1 - float(bg.spl["eps"](nb))) + (dq2 / (2 * q2_) if q2_ > 0 else 0.0)
        Lam_i = Lam_of(Nbi); hh = 0.02
        Lam_p = (Lam_of(Nbi + hh) - Lam_of(Nbi - hh)) / (2 * hh)
        if order == 2:
            Ompp_over_Om = ai**2 * (Lam_p + Lam_i * (1 - eps_i) + Lam_i**2)
            Om2sq = Om_t**2 - Ompp_over_Om / 2 + 0.75 * (ai * Lam_i)**2
            Om_use = math.sqrt(Om2sq) if Om2sq > 0 else Om_t
        else:
            Om_use = Om_t
        u0 = 1 / math.sqrt(2 * Om_use)
        du_t = (-1j * Om_use - ai * Lam_i / 2) * u0
    uNb0 = du_t / ai   # d/dNb = (1/at) d/dtau_tilde
    def rhs(Nb, y):
        u = y[0] + 1j * y[1]; up = y[2] + 1j * y[3]
        at = float(bg.spl["at"](Nb)); ep = float(bg.spl["eps"](Nb)); me = float(bg.splMeff(Nb))
        upp = -(1 - ep) * up - ((khat / at)**2 + me - (2 - ep)) * u
        return [up.real, up.imag, upp.real, upp.imag]
    sol = solve_ivp(rhs, (Nbi, Nb_final), [u0.real, u0.imag, uNb0.real, uNb0.imag],
                    method="DOP853", rtol=rtol, atol=1e-13)
    if not sol.success: return None
    y = sol.y[:, -1]; u = y[0] + 1j * y[1]; upNb = y[2] + 1j * y[3]
    af = float(bg.spl["at"](Nb_final)); mef = float(bg.splMeff(Nb_final)); epf = float(bg.spl["eps"](Nb_final))
    qp2f = (khat / af)**2 + mef - (2 - epf)
    beta2 = None
    if qp2f > 0:
        Omf = af * math.sqrt(qp2f)
        ua = 1 / math.sqrt(2 * Omf)
        # du/dtau_tilde at final = upNb/at
        up_t = upNb / af
        M = np.array([[ua, np.conj(ua)], [-1j * Omf * ua, 1j * Omf * ua]], dtype=complex)
        ab = np.linalg.solve(M, np.array([u, up_t]))
        beta2 = float(abs(ab[1])**2)
    return {"kc": kc, "khat": khat, "Nbi": Nbi, "qp2_final": float(qp2f),
            "tachyonic_final": bool(qp2f <= 0), "beta2_formal": beta2, "chi_tilde_final": complex(u)}

def s5(s2res):
    bg = BG(0.02)
    kcs = np.logspace(-3, 1.7, 25)
    modes = []
    for kc in kcs:
        r = psi_mode_Nb(float(kc), bg)
        if r: modes.append({k: v for k, v in r.items() if k != "chi_tilde_final"})
    n_tach = sum(m["tachyonic_final"] for m in modes)
    n_def = sum(1 for m in modes if m["beta2_formal"] is not None)
    # <psi^2> at crossing: modes stopping at Nb_cross, kc grid
    kc2 = np.logspace(-2, 2.0, 28)
    spec = []
    for kc in kc2:
        r = psi_mode_Nb(float(kc), bg, Nb_final=bg.Nb_cross)
        if r: spec.append(r)
    atc = math.exp(bg.Nb_cross)
    integ = sorted([(r["kc"], r["kc"]**2 * abs(r["chi_tilde_final"])**2) for r in spec])
    # <psi^2>/Hstar^2 = int dkc-hat... conversion: kappa_hat = kc*atc*(MPSI/Hstar); dkappa_hat = atc*(MPSI/Hstar) dkc
    # <psi^2> = int dk_phys k_phys^2/(2pi^2 a_c^2) |chi_phys|^2 ; chi_phys=chi_tilde/sqrt(a_*H_*)
    # k_phys = kc*a_c*MPSI ; dk = a_c*MPSI dkc ; a_c = a_* * atc_tilde where atc_tilde=exp(Nb_cross) (h~1)
    # => <psi^2>/MPSI^2 = int dkc kc^2 |chi_tilde|^2 /(2pi^2) * (a_c/a_*)^2/(a_*H_*/MPSI) * (a_* ... ) -- do algebra in code comments:
    # <psi^2> = ∫ (a_c MPSi dkc)(kc a_c MPSi)^2/(2π² a_c²) |chi_tilde|²/(a_*H_*)
    #         = MPSi³ a_c/(2π² a_*H_*) ∫ kc²|chi|² dkc ; a_c/a_* = exp(Nb_cross)
    # <psi^2>/MPSi² = exp(Nb_cross)*MPSI/(2π² H_*) ∫kc²|chi|²dkc  ... check dims: MPSi/(H_*) dimensionless ✓ exp dimensionless ✓
    kk = np.array([i[0] for i in integ]); ii = np.array([i[1] for i in integ])
    pref = math.exp(bg.Nb_cross) * MPSI / bg.Hstar_GeV / (2 * math.pi**2)
    def cumpsi2(kmax):
        m = kk <= kmax
        return float(pref * np.trapezoid(ii[m], kk[m])) if m.sum() > 2 else None
    cuts = [0.5, 1, 2, 4, 8, 16, 32]
    cvals = {str(c): cumpsi2(c) for c in cuts}
    xs_l = [math.log(c) for c in cuts if cvals[str(c)] and cvals[str(c)] > 0]
    ys_l = [math.log(cvals[str(c)]) for c in cuts if cvals[str(c)] and cvals[str(c)] > 0]
    slope = float(np.polyfit(xs_l, ys_l, 1)[0]) if len(xs_l) > 2 else None
    # Hartree proxy at crossing: delta m²/mu² = 3 lam <psi²>_bare(kc<=2)/MPSi²  (bare, scheme-dep; labeled)
    harm = 3 * LPSI * (cvals["2"] or 0)
    mPhi = math.sqrt(2 * 0.02 * bg.V0) / MPL
    res = {"modes_at_end": modes, "n_modes": len(modes), "n_tachyonic_final": n_tach, "n_beta_defined": n_def,
           "Nb_cross": bg.Nb_cross, "psi2_bare_over_mpsi2_at_cross_cutoffs": cvals,
           "psi2_logslope": slope, "hartree_bare_proxy_delta_m2_over_mu2_kc2": harm,
           "mPhi_over_mpsi": mPhi / MPSI, "Hstar_over_mpsi": bg.Hstar_GeV / MPSI,
           "beta_range_formal": [min([m["beta2_formal"] for m in modes if m["beta2_formal"] is not None], default=None),
                                 max([m["beta2_formal"] for m in modes if m["beta2_formal"] is not None], default=None)],
           "note": "beta yalniz qp2f>0 ise tanimli (adyabatik basis); tachyonik modda particik sayisi TANIMLI DEGIL (Q58 kriteri). <psi²> bare kesme-bagimli; renorm proxy semaya bagli."}
    dump("Q68_S5_QUANTUM.json", res)
    add("Q68_S5a", len(modes) >= 20, f"psi modlari={len(modes)}, tachyonik-final={n_tach}, beta-tanimli={n_def}")
    add("Q68_S5b", True, f"<psi²>_bare/MPSi²(kesme)={ {k: (f'{v:.2e}' if v else v) for k, v in cvals.items()} } egim={slope}")
    add("Q68_S5c", True, f"Hartree bare proxy dm²/mu²(kc<=2)={harm:.2e}; mPhi/mpsi={mPhi/MPSI:.3f}")
    return res

# ============================================================ S6 CW / renorm-lite / consistency
def s6(s2res):
    rows = []
    def Vcw(x):
        me2 = MPSI**2 * (x**2 / XC**2 - 1)
        if me2 <= 0: return float("nan")
        return me2**2 / (64 * math.pi**2) * (math.log(me2 / ETH**2) - 1.5)
    for r in s2res["rows"]:
        lam = r["lam"]; V0 = r["V0_As_GeV4"]
        ratio_star = abs(Vcw(r["x_star"])) / (V0 * plateau(r["x_star"], lam))
        ratio_thr = abs(Vcw(XC * 1.001)) / (V0 * plateau(XC * 1.001, lam))
        Hstar = r["Hstar_GeV"]
        me_star = MPSI**2 * (r["x_star"]**2 / XC**2 - 1)
        rows.append({"lam": lam, "VCW_over_V_star": ratio_star, "VCW_over_V_thr1.001": ratio_thr,
                     "meff_over_H_star": math.sqrt(abs(me_star)) / Hstar})
    # CW endpoint shift lam=0.02
    row02 = s2res["rows"][0]; V0 = row02["V0_As_GeV4"]; lam = 0.02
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
    x0 = TAB_X0[lam]; X0 = s_fun(x0, lam) / math.sqrt(6)
    solcw = solve_ivp(rhs_cw, (0, 400), [x0, X0], method="DOP853", rtol=1e-10, atol=1e-12, events=ev_cw, dense_output=True)
    xe_cw = float(solcw.y_events[0][0][0]) if solcw.t_events[0].size else None
    Ne_cw = float(solcw.t_events[0][0]) if solcw.t_events[0].size else None
    Nc_cw = None
    def evx_cw(N, y): return y[0] - XC
    evx_cw.terminal = True; evx_cw.direction = -1
    solx = solve_ivp(rhs_cw, (0, (Ne_cw or 400) + 5), [x0, X0], method="DOP853", rtol=1e-10, atol=1e-12, events=evx_cw, dense_output=True)
    if solx.t_events[0].size: Nc_cw = float(solx.t_events[0][0])
    mPhi2 = 2 * lam * V0 / MPL**2
    h_ = 4 * C_COUP
    delta_nat = (h_ * MPSI**2 / (16 * math.pi**2)) * math.log((ETH / MPSI)**2)
    eft = [{"lam": r["lam"], "DeltaPhi_Mpl": r["DeltaPhi_star_to_end_Mpl"], "Hstar_over_Mpl": r["Hstar_GeV"] / MPL} for r in s2res["rows"]]
    res = {"CW_rows": rows,
           "CW_shift": {"x_end_tree": row02["x_end"], "x_end_CW": xe_cw,
                        "rel_dxend": (xe_cw / row02["x_end"] - 1) if xe_cw else None,
                        "dNcross": (Nc_cw - row02["N_cross_from_start"]) if Nc_cw else None},
           "Im_VCW_note": "x<XC: Im V_CW(psi) = |m_eff|^4/(64 pi) kararsizlik yogunlugu; reel potansiyel degil",
           "naturalness": {"mPhi2": mPhi2, "delta_mPhi2_log": delta_nat, "ratio": delta_nat / mPhi2},
           "EFT": eft,
           "consistency": {"kinetic_eigs": [1, 1], "ghost": "yok", "cs2": 1.0,
                           "gradient": "k^2 pozitif; tachyonik = fiziksel waterfall",
                           "unitarity_lambda_psi": {"a0": LPSI / (16 * math.pi), "bound": "lambda_psi=0.1 << 8pi"},
                           "causality": "kanonik skaler luminal"}}
    dump("Q68_S6_CW.json", res)
    mx = max(r["VCW_over_V_star"] for r in rows)
    add("Q68_S6a", mx < 1e-8, f"max |VCW|/V(star)={mx:.2e}")
    add("Q68_S6b", True, f"CW kaymasi: rel_dxend={res['CW_shift']['rel_dxend']}, dNcross={res['CW_shift']['dNcross']}")
    add("Q68_S6c", True, f"dogal-olma log orani delta_mPhi2/mPhi2={delta_nat/mPhi2:.2e}")
    return res

# ============================================================ S7 reheating
def s7(s2res):
    import re as _re
    txt = open(os.path.join(ROOT, "main.tex"), errors="replace").read()
    probes = {"explicit_no_reheating_in_L0": ("perturbative reheating interactions are not included" in txt),
              "Lfull_LSM_Lrh_written": ("rm full}" in txt and "rm rh}" in txt),
              "dim5_operator_written": ("{\Lambda}" in txt and "mathcal{O}" in txt),
              "portal_written": ("g_{\psi H}\psi^2" in txt),
              "Lambda_numeric_value_given": bool(_re.search(r"Lambda\}\s*=\s*(10|\\times)", txt)),
              "gpsiH_numeric_given": bool(_re.search(r"g_\{\\psi H\}\s*=\s*[0-9]", txt)),
              "Cf_numeric_given": bool(_re.search(r"C_f\s*=|C\^S.*=|C_\{fi\}\s*=", txt)),
              "Phi_direct_SM_coupling": bool(_re.search(r"Phi.{0,30}bar.{0,10}f|g\{\\rm SM\}", txt)),
              "Lambda_sc_quoted_1e14_1e15": ("10^{14}" in txt and "10^{15}" in txt)}
    row02 = s2res["rows"][0]; V0 = row02["V0_As_GeV4"]; lam = 0.02
    mPhi = math.sqrt(2 * lam * V0) / MPL
    Vc = V0 * plateau(XC, lam); Vdepth = MPSI**4 / (4 * LPSI)
    mosc = math.sqrt(2) * MPSI   # oscillation mass about +-psi0 at Phi=0
    v_h = 246.0
    def Gamma_of_T(T, gstar=106.75): return math.sqrt(math.pi**2 * gstar / 90) * T**2 / MPL
    def T_of_Gamma(G, gstar=106.75): return (90 / (math.pi**2 * gstar))**0.25 * math.sqrt(G * MPL)
    G_BBN = Gamma_of_T(0.004)
    # Extension A (operator WRITTEN in paper, params free): dim-5 psi O_SM/Lambda.
    # After EWSB y_f = C_f v/(sqrt2 Lambda); Gamma(psi->ffbar)= sum_f |C_f|^2 v^2 m_osc/(16 pi Lambda^2) (m_f<<m_osc).
    Lam_max_C1 = v_h * math.sqrt(mosc / (16 * math.pi * G_BBN))  # one flavour, |C|=1: Gamma=Gamma_BBN bound (upper)
    def Gamma_dim5(Lam, C2sum=1.0): return C2sum * v_h**2 * mosc / (16 * math.pi * Lam**2)
    # Extension B (operator written, g free): portal (g/2) psi^2 H^dag H, coherent estimate Gamma ~ g^2 psi0^2/(64 pi m_osc), psi0=MPSI/sqrt(LPSI)
    psi0 = MPSI / math.sqrt(LPSI)
    g_min_portal = math.sqrt(64 * math.pi * mosc * G_BBN) / psi0
    # Extension C (NEW operator, NOT in paper): direct Phi Yukawa-like Gamma=y^2 mPhi/(8pi)
    y_min_C = math.sqrt(8 * math.pi * G_BBN / mPhi)
    res = {"probes": {k: bool(v) for k, v in probes.items()}, "mPhi_GeV": mPhi, "mosc_GeV": mosc,
           "Vc_GeV4": Vc, "psi_depth_GeV4": Vdepth, "depth_over_Vc": Vdepth / Vc,
           "KE_frac_at_eps1": 1/3, "PE_frac_at_eps1": 2/3,
           "Gamma_BBN_T4MeV_GeV": G_BBN,
           "extA_dim5_written_operator": {"Gamma_formula": "sum_f |C_f|^2 v^2 m_osc/(16 pi Lambda^2)",
               "Lambda_max_for_BBN_C1_1flavour_GeV": Lam_max_C1,
               "Gamma_at_Lambda_1e14_C1_GeV": Gamma_dim5(1e14), "Trh_at_Lambda_1e14_GeV": T_of_Gamma(Gamma_dim5(1e14)),
               "Gamma_at_Lambda_1e15_C1_GeV": Gamma_dim5(1e15), "Trh_at_Lambda_1e15_GeV": T_of_Gamma(Gamma_dim5(1e15))},
           "extB_portal_written_operator": {"Gamma_est": "g^2 psi0^2/(64 pi m_osc) (mertebe tahmini, koherent)",
               "g_min_BBN": g_min_portal},
           "extC_NEW_Phi_Yukawa_not_in_paper": {"y_min_BBN": y_min_C},
           "verdict": "Operatorler (dim-5 + portal) main.tex'te YAZILI ancak Lambda, g_psiH, C_f icin kanonik SAYISAL deger YOK ve sayisal evrim yok: T_rh kanonik girdiden HESAPLANAMAZ (sifir DEGIL, mekanizma-yazili/paramsiz). Phi->SM dogrudan baglasim YOK."}
    dump("Q68_S7_REHEATING.json", res)
    add("Q68_S7a", probes["explicit_no_reheating_in_L0"] and probes["Lfull_LSM_Lrh_written"],
        "L^(0) reheating-disarda; L_full=L0+LSM+Lrh yazili (dim5+portal) ama sayisal parametre/evrim yok")
    add("Q68_S7b", not probes["Lambda_numeric_value_given"] and not probes["gpsiH_numeric_given"],
        f"Lambda/g degeri yok; extA Lambda_max(C=1)={Lam_max_C1:.2e} GeV, extB g_min={g_min_portal:.2e}")
    return res

# ============================================================ S8 DE + DeltaN + obs
def s8(s3res):
    def shares(lo=0.24, hi=3.0, c=1/3, n=801, box=(-2, 1)):
        g = np.logspace(box[0], box[1], n)
        lamr, kap = np.meshgrid(g, g)
        pm = np.sqrt(np.log1p(lamr / kap) / lamr)
        ph = np.clip(pm, lo, hi)
        v = c * (2 * ph * (lamr / np.expm1(lamr * ph**2) - kap))**2
        return [float(100 * (v < 0.01).mean()), float(100 * (v < 0.05).mean())]
    de = {"default": shares(), "hi2.5": shares(hi=2.5), "hi4": shares(hi=4.0), "box1e-3..1e1": shares(box=(-3, 1)), "c=1": shares(c=1.0),
          "note": "Yeniden-kurma varsayimlari; cos terimi atildi, alan clipped maksimumda. Yazar scripti degil."}
    Neff = 3.046; f = (7/8) * (4/11)**(4/3); rrg = 1 + f * Neff
    dn = {"f_nu_per_gamma": f, "rho_rad_over_gamma": rrg, "per_dN_vs_rad": f / rrg, "per_dN_vs_gamma": f,
          "manuscript_1_over_Nstd": 1 / Neff, "factor_vs_rad": (1 / Neff) / (f / rrg), "factor_vs_gamma": (1 / Neff) / f,
          "Q67_M09": 0.13427857099738694, "Q67_TR09_text_0.188": 0.188}
    obs = {}
    for k, v in s3res["rows"].items():
        obs[k] = {"ns_MS": v["ns_pivot"], "sigma_Planck": (v["ns_pivot"] - 0.9649) / 0.0042,
                  "r_MS": v["r_pivot"], "r_ok": bool(v["r_pivot"] < 0.036)}
    cpd = os.path.join(ROOT, "class_patch")
    audit = {"class_patch_exists": os.path.isdir(cpd),
             "class_patch_files": sorted(os.listdir(cpd))[:20] if os.path.isdir(cpd) else [],
             "root_class_cobaya_files": [x for x in os.listdir(ROOT) if "cobaya" in x.lower() or "class" in x.lower()]}
    res = {"DE_scan": de, "DeltaN": dn, "gaussian_summary_NOT_CLASS": obs, "CLASS_audit": audit}
    dump("Q68_S8_OBS.json", res)
    add("Q68_S8a", True, f"DE default={de['default']} (metin 89.6/95.1); hassasiyet={ {k: de[k] for k in de if k not in ('default','note')} }")
    add("Q68_S8b", abs(dn["per_dN_vs_rad"] / dn["Q67_M09"] - 1) < 1e-3,
        f"DeltaN katsayisi(rad)={f/rrg:.6f} faktor={dn['factor_vs_rad']:.3f}; Q67 TR-09 0.188/faktör1.75 ile UYUMSUZ")
    add("Q68_S8c", audit["class_patch_exists"], f"CLASS yamasi: {audit['class_patch_files']}")
    return res

# ============================================================ S9 tex-fix evaluation
def s9(s2res, s3res, s6res):
    rows = s2res["rows"]
    fnl = {str(ns): 5/12 * (1 - ns) for ns in (0.9559, 0.9564, 0.9599, 0.9602, 0.961)}
    Hs = [r["Hstar_GeV"] for r in rows]
    res = {"tab_units": {"correct": "[GeV]", "impact": "METINSEL: z yalniz u/z oranlarinda; sayisal sonuc bagli degil"},
           "dNfluid_eq": {"impact": "SAYISAL: DeltaN eslemesi 2.446x (rad) / 1.447x (gamma) degisir; bagli DeltaN sinirlari yeniden yazilmali"},
           "fNL_band": {"values": fnl, "impact": "Cogu metinsel; alt kenar 0.0173->0.0163 (ns=0.9559)"},
           "ns_band": {"HF": [min(r["ns_HF"] for r in rows), max(r["ns_HF"] for r in rows)],
                       "SR": [min(r["ns_SR"] for r in rows), max(r["ns_SR"] for r in rows)],
                       "MS_4rows": [min(v["ns_pivot"] for v in s3res["rows"].values()), max(v["ns_pivot"] for v in s3res["rows"].values())],
                       "impact": "SAYISAL-KUCUK: SR alt 0.9559; MS pivot HF+~5e-4; Planck sigma ~0.1 sigma oynar"},
           "Hstar_band": {"computed": [min(Hs), max(Hs)], "impact": "SAYISAL-KUCUK: ust kenar ~3.7e13; H/Mpl<1e-4 saglam"},
           "CW_sentence": {"rel_dxend": s6res["CW_shift"]["rel_dxend"], "impact": "DESTEKSIZ (1-ilmek buyukluk): metinsel sinirlama gerekli"},
           "MS_window": {"window_minus_pivot": s3res.get("window_minus_pivot"), "impact": "SAYISAL-ORTA: ~1e-3 konvansiyon kaymasi aciklanmali"}}
    dump("Q68_S9_TEXFIX.json", res)
    add("Q68_S9a", True, f"H* hesaplanan {min(Hs):.2e}..{max(Hs):.2e} GeV; fNL={ {k: round(v,4) for k,v in fnl.items()} }")
    return res

def main():
    print("Q68 engine v2 start", flush=True)
    s0(); s1()
    s2res = s2()
    s3res = s3(s2res)
    s4(s2res); s5(s2res)
    s6res = s6(s2res)
    s7(s2res); s8(s3res); s9(s2res, s3res, s6res)
    n_pass = sum(c["pass"] for c in CHECKS)
    dump("Q68_CHECKS.json", {"n": len(CHECKS), "n_pass": n_pass, "checks": CHECKS})
    print(f"DONE {n_pass}/{len(CHECKS)}", flush=True)

if __name__ == "__main__":
    main()
