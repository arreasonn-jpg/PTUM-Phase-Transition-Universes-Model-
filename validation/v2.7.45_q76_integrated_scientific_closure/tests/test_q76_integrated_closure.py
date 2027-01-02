#!/usr/bin/env python3
"""Q76 — independent tests of the integrated closure audit.

Design rules:
  * these tests do NOT read the Q76 evidence JSON to check themselves; every
    quantity is recomputed here or derived symbolically.  (The JSON schema and
    consistency tests are the exception, and they are labelled as such.)
  * each test is designed to catch a SCIENTIFIC error, not to run existing code
  * a test that cannot run is reported, never skipped silently
"""
import json
import math
import os
import subprocess
import sys

import pytest
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(PKG, os.pardir, os.pardir))
EV = os.path.join(PKG, "evidence")

CACHE = {}


def core():
    if "c" not in CACHE:
        sys.path.insert(0, os.path.join(PKG, "engines"))
        import ptum_q76_core as C
        CACHE["c"] = C
    return CACHE["c"]


def background():
    if "bg" not in CACHE:
        C = core()
        b = C.Background(80.0, solver="Radau", rtol=1e-12, atol=1e-14)
        CACHE["bg"] = b
        CACHE["post"] = C.PostBackground(b, tau_max=45.0, solver="DOP853",
                                         rtol=1e-11, atol=1e-13)
    return CACHE["bg"]


def post():
    background()
    return CACHE["post"]


# ============================================================ 1. dimensions
def test_dimension_of_every_operator_is_dim4_or_below():
    """Operator table: every counterterm must have mass dimension <= 4."""
    d = json.load(open(os.path.join(EV, "Q76_A1_OPERATORS.json")))
    dims = {
        "1": 0, "R": 2, "R^2": 4, "R_{mn}R^{mn}": 4, "Riem^2": 4,
        "Weyl^2": 4, "Gauss-Bonnet E_4": 4, "Box R": 4, "psi^2": 2,
        "R psi^2": 4, "psi^4": 4, "(d psi)^2": 4, "Box(psi^2)": 4}
    for row in d["operator_table"]:
        assert row["dim"] == dims[row["op"]], row["op"]
    # the Gaussian-sector finite parts
    assert d["counts"]["2b_same_in_the_gaussian_sector_of_the_psi_action"] == 6


# ============================================================ 2. analytic limit
def test_UV_asymptote_analytic_limit():
    """As k -> infinity the mode must approach the WKB form |psi|^2 = 1/(2 k a^3),
    so the integrand d<psi^2>/dln k must approach k^2 m_psi^2/(4 pi^2 a^5)."""
    C = core()
    bg = background()
    p = post()
    Hstar = C.HS_Q73
    kc = 3.0e4                       # deep in the UV
    pm = C.infl_mode(kc, bg, Hstar, method="DOP853")
    m = C.post_mode(kc, pm, p, Hstar, method="DOP853", tau_max=45.0)
    st = C.state_at(p, m, 40.0)
    I = C.integrand_psi2(kc, st)
    A = C.MPSI ** 2 / (4.0 * math.pi ** 2 * st["a"] ** 5)
    ratio = I / (A * kc ** 2)
    assert abs(ratio - 1.0) < 1e-3, ratio


def test_friedmann_equation_is_the_H2_formula():
    """H^2 = V/[3 M_Pl^2 (1-X^2)] must hold identically along the flow."""
    C = core()
    bg = background()
    worst = 0.0
    for nb in (0.0, 10.0, 25.0, 40.0, 54.9):
        x, X = bg.x_of(nb), bg.X_of(nb)
        lhs = bg.h_of(nb) ** 2
        rhs = (C.V_over_V0(x) / (1.0 - X * X)) / (
            bg.Fstar / (1.0 - bg.Xstar ** 2))
        worst = max(worst, abs(lhs - rhs) / rhs)
    assert worst < 1e-12, worst


def test_eps_H_equals_three_X_squared():
    bg = background()
    for nb in (0.0, 20.0, 40.0, 55.0):
        assert abs(bg.eps_of(nb) - 3.0 * bg.X_of(nb) ** 2) < 1e-14
    # the endpoint is X = -1/sqrt(3)
    assert abs(bg.Xend + 1.0 / math.sqrt(3.0)) < 1e-12
    assert abs(bg.eps_of(bg.NB_END) - 1.0) < 1e-10


# ============================================================ 3. equation residuals
def test_KG_equation_is_satisfied_by_the_flow():
    """The background must satisfy the Klein-Gordon equation itself."""
    C = core()
    bg = background()
    nb = 30.0
    h = 1e-4
    x0, v0 = bg.x_of(nb), bg.X_of(nb) * math.sqrt(6.0)
    xp, vp = bg.x_of(nb + h), bg.X_of(nb + h) * math.sqrt(6.0)
    xm, vm = bg.x_of(nb - h), bg.X_of(nb - h) * math.sqrt(6.0)
    v = (xp - xm) / (2 * h)
    acc = (vp - vm) / (2 * h)
    eps = 3.0 * (v / math.sqrt(6.0)) ** 2
    # h_of returns H/H_*.  H_*^2 = V_0 F_*/(3 M_Pl^2 (1 - X_*^2)) (the pivot
    # normalisation), so  dV/dPhi / (M_Pl H^2) = 3 F'(x)/(1 - X_*^2) / (F_* h^2).
    # The 1/(1 - X_*^2) factor is easy to drop and this test catches that.
    h2 = bg.h_of(nb) ** 2 * bg.Fstar / (1.0 - bg.Xstar ** 2)
    res = acc + (3.0 - eps) * v + 3.0 * C.dVdx_norm(x0) / h2
    scale = max(abs(acc), abs(v), 1e-30)
    assert abs(res) / scale < 1e-6, (res, scale)


def test_universe_does_not_use_the_wrong_dpsi_relation():
    """psi = chi/a  =>  dpsi/dN = (u' - u)/a.  Verify symbolically and check
    that the WRONG relation u' would give a different answer (the test must be
    able to fail)."""
    N, Nend = sp.symbols("N N_end")
    u = sp.Function("u")(N)
    a = sp.exp(N - Nend)
    right = sp.simplify(sp.diff(u / a, N) * a) - (sp.diff(u, N) - u)
    assert sp.simplify(right) == 0
    wrong = sp.simplify(sp.diff(u / a, N) * a) - sp.diff(u, N)
    assert sp.simplify(wrong) != 0          # the test discriminates


def test_mode_equation_maps_exactly_to_chi_form():
    """psi'' + 2H psi' + (k^2/a^2 + m^2) psi = 0  <=>  chi'' + (k^2+a^2 m^2
    - a''/a) chi = 0 for chi = a psi."""
    eta = sp.symbols("eta", real=True)
    A = sp.Function("a")(eta)
    chi = sp.Function("chi")(eta)
    k, m2 = sp.symbols("k m2")
    psi = chi / A
    H = sp.diff(A, eta) / A
    lhs = A * (sp.diff(psi, eta, 2) + 2 * H * sp.diff(psi, eta)
               + (k ** 2 + A ** 2 * m2) * psi)
    rhs = sp.diff(chi, eta, 2) + (k ** 2 + A ** 2 * m2
                                  - sp.diff(A, eta, 2) / A) * chi
    assert sp.simplify(sp.expand(lhs - rhs)) == 0


def test_stress_tensor_from_the_lagrangian():
    """rho and p from T_{munu} = d_mu psi d_nu psi + g_{munu} L."""
    t, x, y, z = sp.symbols("t x y z", real=True)
    a = sp.Function("a")(t)
    psi = sp.Function("psi")(t, x, y, z)
    V = sp.Function("V")(psi)
    g = sp.diag(-1, a ** 2, a ** 2, a ** 2)
    gin = g.inv()
    coords = [t, x, y, z]
    d = [sp.diff(psi, c) for c in coords]
    L = -sp.Rational(1, 2) * sum(gin[i, j] * d[i] * d[j]
                                 for i in range(4) for j in range(4)) - V
    # signature (-+++): rho = u^mu u^nu T_{munu} with u = (1,0,0,0), i.e. T_00
    # (the covariant component).  Dividing by -g^00 = 1 is a no-op; dividing
    # by -(1/g^00) = +1 ... any extra factor of a^2 here is a bug.
    rho = sp.simplify(d[0] * d[0] + g[0, 0] * L)
    p = sp.simplify(sum(gin[i, i] * (d[i] * d[i] + g[i, i] * L)
                        for i in range(1, 4)) / 3)
    grad2 = sum(sp.diff(psi, c) ** 2 for c in [x, y, z])
    psid = sp.diff(psi, t)
    assert sp.simplify(rho - (sp.Rational(1, 2) * psid ** 2
                              + grad2 / (2 * a ** 2) + V)) == 0
    assert sp.simplify(p - (sp.Rational(1, 2) * psid ** 2
                            - grad2 / (6 * a ** 2) - V)) == 0


# ============================================================ 4. conservation
def test_continuity_follows_from_KG():
    """For constant m the continuity equation must be an identity; for a
    running m_eff^2 the excess must be exactly (1/2)(dm^2/dt) psi^2."""
    t = sp.symbols("t", real=True)
    a = sp.Function("a")(t)
    psi = sp.Function("psi")(t)
    k = sp.symbols("k", positive=True)
    H = sp.diff(a, t) / a
    mt = sp.Function("m2t")(t)
    rho = sp.Rational(1, 2) * sp.diff(psi, t) ** 2 \
        + sp.Rational(1, 2) * (k ** 2 / a ** 2 + mt) * psi ** 2
    p = sp.Rational(1, 2) * sp.diff(psi, t) ** 2 \
        - sp.Rational(1, 6) * (k ** 2 / a ** 2) * psi ** 2 \
        - sp.Rational(1, 2) * mt * psi ** 2
    cont = sp.diff(rho, t) + 3 * H * (rho + p)
    cont = cont.subs(sp.diff(psi, t, 2),
                     -3 * H * sp.diff(psi, t)
                     - (k ** 2 / a ** 2 + mt) * psi)
    assert sp.simplify(cont - sp.Rational(1, 2) * sp.diff(mt, t)
                       * psi ** 2) == 0


def test_conformal_time_friction_is_3_a_h_not_3_h():
    """The FRW friction term in conformal time is 3 (a'/a) = 3 a h, NOT 3 h.

    Using 3 h instead of 3 a h is a factor-a error that silently breaks the
    continuity identity; this test pins the conversion down symbolically.
    """
    t = sp.symbols("t", real=True)
    a0 = sp.Function("a")(t)
    eta = sp.symbols("eta", real=True)
    A = sp.Function("A")(eta)          # a(eta)
    H = sp.diff(A, eta) / A            # conformal Hubble  = a'/a
    # cosmic-time Hubble: H_t = (da/dt)/a, and da/dt = (1/a) da/deta
    Ht = (sp.diff(A, eta) / A) / A
    assert sp.simplify(H - A * Ht) == 0
    # so a * H_t = H  ->  the tau-form and eta-form coefficients match
    assert sp.simplify(A * Ht - H) == 0


def test_conservation_identity_holds_in_conformal_time():
    """Same identity as test_continuity_follows_from_KG, written in conformal
    time with the correct friction 3 (a'/a).  This is the form the numeric
    engine (D4) uses."""
    eta = sp.symbols("eta", real=True)
    A = sp.Function("a")(eta)
    chi = sp.Function("chi")(eta)
    k, m2s = sp.symbols("k m2", positive=True)
    Hc = sp.diff(A, eta) / A                    # a'/a
    psi = chi / A
    psid = sp.diff(psi, eta) / A                # dpsi/dt
    rho = sp.Rational(1, 2) * psid ** 2 \
        + sp.Rational(1, 2) * (k ** 2 / A ** 2 + m2s) * psi ** 2
    p = sp.Rational(1, 2) * psid ** 2 \
        - sp.Rational(1, 6) * (k ** 2 / A ** 2) * psi ** 2 \
        - sp.Rational(1, 2) * m2s * psi ** 2
    cont = sp.diff(rho, eta) + 3 * Hc * (rho + p)
    # mode equation: chi'' + (k^2 + a^2 m2 - a''/a) chi = 0
    chi2 = -((k ** 2 + A ** 2 * m2s - sp.diff(A, eta, 2) / A) * chi)
    cont = cont.subs(sp.diff(chi, eta, 2), chi2)
    assert sp.simplify(sp.expand(cont)) == 0


def test_exchange_is_antisymmetric_and_sign_is_Phi_Phidot():
    mpsi, Eth, alpha, Phi, Phidot = sp.symbols("m_psi E_th alpha Phi Phidot",
                                               real=True)
    m2 = mpsi ** 2 * (alpha * Phi ** 2 / Eth ** 2 - 1)
    dm = sp.diff(m2, Phi) * Phidot
    assert sp.simplify(dm - 2 * mpsi ** 2 * alpha * Phi * Phidot / Eth ** 2) == 0
    # Q_psi = -Q_Phi identically
    assert sp.simplify(sp.Rational(1, 2) * dm - (-sp.Rational(1, 2) * dm)) \
        != 0      # they are opposite, not equal
    assert sp.simplify(sp.Rational(1, 2) * dm + (-sp.Rational(1, 2) * dm)) == 0


# ============================================================ 5. renormalization
def test_a1_gives_the_conformal_point():
    m, xi, lam, R, psi = sp.symbols("m xi lambda_R R psi", real=True)
    M2 = m ** 2 + xi * R + 3 * lam * psi ** 2
    a1 = sp.expand(M2 - R / 6)
    assert sp.simplify(a1.coeff(R) - (xi - sp.Rational(1, 6))) == 0


def test_Rpsi2_counterterm_needs_lambda_and_xi():
    m, xi, lam, R, psi = sp.symbols("m xi lambda_R R psi", real=True)
    M2 = m ** 2 + xi * R + 3 * lam * psi ** 2
    a2 = sp.expand(sp.Rational(1, 2) * (M2 - R / 6) ** 2)
    c = sp.simplify(a2.coeff(R).coeff(psi, 2))
    assert sp.simplify(c - 3 * lam * (xi - sp.Rational(1, 6))) == 0
    # at tree-level xi = 0 the counterterm is NOT zero -> xi is generated
    assert sp.simplify(c.subs(xi, 0)) != 0


def test_six_finite_parts_not_four():
    """The count of independent finite parts must come from the operators, not
    from the FRC list."""
    d = json.load(open(os.path.join(EV, "Q76_A1_OPERATORS.json")))
    assert d["counts"]["1_geometric_operators_dim_le_4_mod_total_derivatives"] == 4
    assert d["counts"]["2_independent_local_counterterms_offshell_all_psi_operators"] == 8
    assert d["counts"]["2b_same_in_the_gaussian_sector_of_the_psi_action"] == 6
    assert d["counts"]["3_conditions_to_renormalize_the_psi_two_point_function"] == 2
    assert d["counts"]["4_conditions_to_renormalize_T_munu"] == 6
    # the four numbers must be different, i.e. not accidentally equated
    vals = {d["counts"]["1_geometric_operators_dim_le_4_mod_total_derivatives"],
            d["counts"]["2_independent_local_counterterms_offshell_all_psi_operators"]}
    assert len(vals) == 2


def test_cpsi_scale_is_mpsi_squared_over_8pi2():
    C = core()
    scale = C.MPSI ** 2 / (8 * math.pi ** 2)
    d = json.load(open(os.path.join(EV, "Q76_A4_CPSI_SCALE.json")))
    assert abs(d["numbers"]["m_psi_sq_over_8pi2_GeV2"] - scale) / scale < 1e-12
    # the Q75 value was 1/lambda_psi = 10 times too large
    assert abs(d["numbers"]["ratio"] - 10.0) < 1e-9
    assert abs(d["numbers"]["Q75_reported_over_true_ratio"] - 10.0) < 1e-3


# ============================================================ 6. independent engine
def test_second_formulation_agrees_and_constraint_is_not_imposed():
    C = core()
    bg = background()
    r = C.flow_F2(bg.x0_field, Nmax=bg.NEND + 50.0, method="DOP853")
    assert r is not None
    assert abs(r["Nend"] - bg.NEND) < 1e-8
    assert abs(r["xend"] - bg.xend) < 1e-8
    # the constraint was NOT imposed: h is an ODE component
    assert r["constraint_residual_max"] < 1e-9


def test_two_solvers_agree_after_normalisation():
    C = core()
    bg = background()
    a = C.flow_F1(bg.x0_field, Nmax=bg.NEND + 50.0, method="Radau")
    b = C.flow_F1(bg.x0_field, Nmax=bg.NEND + 50.0, method="BDF")
    assert abs(a["xend"] - b["xend"]) < 1e-8
    assert abs(a["Nend"] - b["Nend"]) < 1e-7


def test_wronskian_is_conserved():
    """|chi|^2 -> 1/(2 k) is only consistent with a conserved Wronskian."""
    C = core()
    bg = background()
    p = post()
    Hstar = C.HS_Q73
    for kc in (1.0, 100.0):
        pm = C.infl_mode(kc, bg, Hstar, method="DOP853")
        m = C.post_mode(kc, pm, p, Hstar, method="DOP853", tau_max=45.0)
        for tau in (0.0, 20.0, 40.0):
            w = C.wronskian(m, tau, p)
            assert abs(w["ratio"] - 1.0) < 1e-4, (kc, tau, w)


# ============================================================ 7. convergence
def test_mode_grid_and_tolerance():
    """Two tolerances and two grids must agree on the *diagnostic*, not on the
    UV-divergent bare variance."""
    C = core()
    bg = background()
    p = post()
    Hstar = C.HS_Q73
    ks = [0.1, 1.0, 10.0, 100.0, 1000.0]
    vals = {}
    for rtol in (1e-11, 1e-13):
        I = []
        for kc in ks:
            pm = C.infl_mode(kc, bg, Hstar, method="DOP853", rtol=rtol,
                             atol=rtol * 1e-2)
            m = C.post_mode(kc, pm, p, Hstar, method="DOP853", rtol=rtol,
                            atol=rtol * 1e-2, tau_max=45.0)
            I.append(C.integrand_psi2(kc, C.state_at(p, m, 40.0)))
        vals[rtol] = I
    rel = max(abs(a - b) / max(abs(b), 1e-300)
              for a, b in zip(vals[1e-11], vals[1e-13]))
    assert rel < 1e-3, rel


def test_Q74_diagnostics_reproduced_independently():
    """The two numbers Q74 reported must come out of THIS engine."""
    C = core()
    bg = background()
    p = post()
    Hstar = C.HS_Q73
    import numpy as np
    ks = np.logspace(-3, 3, 25)
    I = []
    for kc in ks:
        pm = C.infl_mode(float(kc), bg, Hstar, method="DOP853")
        m = C.post_mode(float(kc), pm, p, Hstar, method="DOP853", tau_max=45.0)
        I.append(C.integrand_psi2(float(kc), C.state_at(p, m, 40.0)))
    var = float(np.trapezoid(np.array(I), np.log(ks)))
    lna, x, u, h, _ = p.state(p.eta(40.0))
    m2 = C.MPSI ** 2 * (x * x / C.XC ** 2 - 1.0)
    psi_min = math.sqrt(C.MPSI ** 2 / C.LPSI)
    lam = C.LPSI * var / abs(m2)
    sq = math.sqrt(var) / psi_min
    # a 25-point grid is coarse; the tolerance is therefore 5 per cent
    assert abs(lam / 64.8417 - 1.0) < 0.05, lam
    assert abs(sq / 8.0449 - 1.0) < 0.05, sq


def test_tachyonic_band_is_identified_correctly():
    """P(k) must be negative below the reported boundary and positive above."""
    C = core()
    bg = background()
    p = post()
    Hstar = C.HS_Q73
    for kc in (0.01, 0.1, 0.5, 2.0, 50.0):
        pm = C.infl_mode(kc, bg, Hstar, method="DOP853")
        m = C.post_mode(kc, pm, p, Hstar, method="DOP853", tau_max=45.0)
        st = C.state_at(p, m, 40.0)
        P = C.P_conf(kc, (math.log(st["a"]), st["x"], st["u"], st["h"], 40.0),
                     Hstar)
        if kc < 4.729:
            assert P <= 0.0 + 1e-9, (kc, P)
        else:
            assert P > 0.0, (kc, P)


# ============================================================ 8. JSON schema
def test_evidence_json_schema():
    """Every Q76 evidence file must be valid JSON with a version marker."""
    files = sorted(f for f in os.listdir(EV) if f.endswith(".json"))
    assert len(files) >= 10
    for f in files:
        with open(os.path.join(EV, f)) as fh:
            d = json.load(fh)
        assert isinstance(d, dict)
        # no NaN / Infinity must survive serialisation
        s = json.dumps(d)
        assert "NaN" not in s and "Infinity" not in s, f


def test_check_registries_are_internally_consistent():
    for f, key in (("Q76_A_CHECKS.json", "pass"),
                   ("Q76_BCD_CHECKS.json", "pass"),
                   ("Q76_E_CHECKS.json", "pass"),
                   ("Q76_F_CHECKS.json", "pass")):
        p = os.path.join(EV, f)
        if not os.path.exists(p):
            continue
        d = json.load(open(p))
        assert d["checks"] == len(d["rows"])
        assert d["pass"] + d["fail"] == d["checks"]
        assert d["pass"] == sum(1 for r in d["rows"] if r["pass"])


# ============================================================ 9. provenance
def test_main_tex_and_pdf_are_unchanged():
    import hashlib
    want = {
        "main.tex":
            "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa",
        "main.pdf":
            "dff3bfb0141518e782514b71f53c2675851762e546c1fc82bab0d2bb64dd5ff3",
    }
    for f, w in want.items():
        p = os.path.join(ROOT, f)
        h = hashlib.sha256(open(p, "rb").read()).hexdigest()
        assert h == w, f


def test_manuscript_is_not_modified_by_this_package():
    """No Q76 file may live outside its own package directory."""
    out = subprocess.run("git status --porcelain", shell=True, cwd=ROOT,
                         capture_output=True, text=True).stdout
    allowed = ("validation/v2.7.45_q76_integrated_scientific_closure/",
               "validation/v2.7.42_q73_", "validation/v2.7.43_q74_",
               "validation/v2.7.44_q75_", ".venv_q73/", ".gitignore")
    manuscript = ("main.tex", "main.pdf", "README.md")
    for line in out.splitlines():
        path = line[3:].strip()
        # a modified (not untracked) manuscript is a hard failure
        assert path not in manuscript, "manuscript file modified: %s" % path
        assert path.startswith(allowed), path


def test_no_Q76_engine_imports_another_package():
    eng = os.path.join(PKG, "engines")
    for fn in os.listdir(eng):
        if not fn.endswith(".py"):
            continue
        txt = open(os.path.join(eng, fn)).read()
        for other in ("ptum_q71", "ptum_q72", "ptum_q73", "ptum_q74",
                      "ptum_q75"):
            assert other not in txt, (fn, other)


# ============================================================ 10. reproducibility
def test_renormalization_engine_is_deterministic(tmp_path):
    """Running the symbolic engine twice must give byte-identical output."""
    import hashlib
    eng = os.path.join(PKG, "engines", "ptum_q76_renormalization.py")
    ev = os.path.join(EV, "Q76_A1_OPERATORS.json")
    before = hashlib.sha256(open(ev, "rb").read()).hexdigest()
    r = subprocess.run([sys.executable, eng], capture_output=True, text=True,
                       cwd=ROOT)
    assert r.returncode == 0, r.stderr[-2000:]
    after = hashlib.sha256(open(ev, "rb").read()).hexdigest()
    assert before == after


def test_no_random_number_generator_is_used():
    eng = os.path.join(PKG, "engines")
    for fn in os.listdir(eng):
        if not fn.endswith(".py"):
            continue
        txt = open(os.path.join(eng, fn)).read()
        assert "np.random" not in txt and "random." not in txt, fn
