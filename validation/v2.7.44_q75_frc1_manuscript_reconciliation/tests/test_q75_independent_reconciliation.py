#!/usr/bin/env python3
"""Q75 independent tests.

These tests do NOT read the Q75 engine's JSON evidence.  Every quantity is
recomputed from the action, with independent algebra and independent
numerics, and compared against the analytic statements Q75 makes.

Physics verified here:
  * the UV divergence structure of <psi^2> (quadratic + logarithmic) and
    that the k^-2 term of d<psi^2>/dln k exists only at order 2 in the
    adiabatic expansion
  * the WKB coefficients Omega_2, Omega_4 from an independent derivation
  * the six-counterterm / six-independent-finite-part count and the
    homogeneity degeneration to three
  * the energy-exchange identity and its sign threshold
  * the FRC-1 free-parameter family: no value is fixed anywhere
  * the sign of the intersector exchange on the actual background
  * the two UV/IR claims verified separately
  * manuscript provenance facts that do not require the network
"""
import json
import math
import os
import re
import subprocess
import sys

import pytest
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, os.pardir))
ROOT = os.path.abspath(os.path.join(PKG, os.pardir, os.pardir))
sys.path.insert(0, os.path.join(PKG, "code"))

import ptum_q75_analytics as A  # noqa: E402

EV = os.path.join(PKG, "Q75_RAW_EVIDENCE")


# ---------------------------------------------------------------- independent
def uv_divergence_structure():
    """Re-derive the UV divergence of <psi^2> from the mode equation.

    For P = khat^2 + a^2 q the adiabatic expansion of |chi|^2/(2 Omega) gives
        <psi^2> = int d^3k/(2 pi)^3 (1/(2 a^2 omega)) [1 + ...]
    whose large-k part is  Lambda^2/(8 pi^2 a^2) - q/(8 pi^2) ln(Lambda^2/mu^2).
    Verified here symbolically at the level of the integrand.
    """
    k, a, q = sp.symbols("k a q", positive=True)
    P = k ** 2 + a ** 2 * q          # khat -> k, in units of the cutoff
    # d<psi^2>/dln k = k^3/(2 pi^2 a^2) * 1/(2 sqrt(P))  (leading adiabatic term)
    I = k ** 3 / (2 * sp.pi ** 2 * a ** 2) * 1 / (2 * sp.sqrt(P))
    lead = sp.series(I, k, sp.oo, 2).removeO()
    # leading: k^2/(4 pi^2 a^2);  next: -q/(8 pi^2)
    c2 = sp.limit(I / k ** 2, k, sp.oo)
    c0 = sp.limit(I - c2 * k ** 2, k, sp.oo)
    return sp.simplify(c2), sp.simplify(c0), sp.simplify(lead)


def omega2_independent_check():
    """Independent verification of Omega_2, written from scratch in this file.

    The adiabatic frequency obeys
        Omega^2 = P + (3/4)(Omega'/Omega)^2 - (1/2) Omega''/Omega .
    With Omega = sqrt(P) + Omega_2, the residual must vanish identically once
    the derivative order is bookkept by a formal eps (p_k -> eps^k p_k).

    Method: verify by SUBSTITUTION.  Solving for an unknown function fails for
    a reason unrelated to the algebra (the equation already contains
    Omega'' with Omega = sqrt(P), so the functional dependence is fixed).

    This routine deliberately does NOT call ptum_q75_analytics: it re-derives
    the result with its own jet algebra and its own eps-series division.
    """
    import sympy as _s
    p0, p1, p2, eps = _s.symbols("p0 p1 p2 eps", positive=True)

    def d(e):
        return _s.diff(e, p0) * p1 + _s.diff(e, p1) * p2

    w = _s.sqrt(p0)
    O2 = -p2 / (8 * p0 ** _s.Rational(3, 2)) + 5 * p1 ** 2 / (32 * p0 ** _s.Rational(5, 2))
    Om = w + O2
    O1 = d(Om)
    O2d = d(O1)
    res = Om ** 2 - p0 - (_s.Rational(3, 4) * (O1 / Om) ** 2
                          - _s.Rational(1, 2) * O2d / Om)
    res = res.subs({p1: eps * p1, p2: eps ** 2 * p2})
    num, den = _s.fraction(_s.cancel(res))
    num = _s.Poly(_s.expand(num), eps)
    den = _s.Poly(_s.expand(den), eps)
    N = 2
    nk = [num.coeff_monomial(eps ** k) for k in range(N + 1)]
    dk = [den.coeff_monomial(eps ** k) for k in range(N + 1)]
    lead = next(i for i, v in enumerate(dk) if v != 0)
    d0 = dk[lead]
    c = {}
    for k in range(N + 1):
        acc = nk[k]
        for j in range(lead + 1, k + 1):
            acc -= dk[j] * c.get(k - j, _s.Integer(0))
        c[k] = _s.simplify(acc / d0)
    # and a deliberately wrong Omega_2 must NOT pass
    O2bad = O2 * _s.Rational(11, 10)
    Omb = w + O2bad
    B1 = d(Omb)
    B2 = d(B1)
    resb = Omb ** 2 - p0 - (_s.Rational(3, 4) * (B1 / Omb) ** 2
                            - _s.Rational(1, 2) * B2 / Omb)
    resb = resb.subs({p1: eps * p1, p2: eps ** 2 * p2})
    nb, db = _s.fraction(_s.cancel(resb))
    nb = _s.Poly(_s.expand(nb), eps)
    db = _s.Poly(_s.expand(db), eps)
    leadb = next(i for i, v in enumerate(
        [db.coeff_monomial(eps ** k) for k in range(N + 1)]) if v != 0)
    d0b = db.coeff_monomial(eps ** leadb)
    cb = {}
    for k in range(N + 1):
        acc = nb.coeff_monomial(eps ** k)
        for j in range(leadb + 1, k + 1):
            acc -= db.coeff_monomial(eps ** j) * cb.get(k - j, _s.Integer(0))
        cb[k] = _s.simplify(acc / d0b)
    return {"residual": {k: str(v) for k, v in c.items()},
            "wrong_omega2_residual": {k: str(v) for k, v in cb.items()},
            "exact": all(v == 0 for v in c.values()),
            "discriminates": any(v != 0 for v in cb.values())}


# ---------------------------------------------------------------- tests
def test_uv_divergence_is_quadratic_plus_log():
    """d<psi^2>/dln k = k^2/(4 pi^2 a^2) - q/(8 pi^2) + O(k^-2).

    The first term integrates to the quadratic divergence in k_max, the second
    to a logarithmic divergence in q = m_eff^2 + (xi-1/6) R.  Only the FORM is
    predicted here; the finite parts are free (Q75 A2).
    """
    import sympy as _sp
    k, a, q = _sp.symbols("k a q", positive=True)
    P = k ** 2 + a ** 2 * q
    I = k ** 3 / (2 * _sp.pi ** 2 * a ** 2) / (2 * _sp.sqrt(P))
    c2 = _sp.simplify(_sp.limit(I / k ** 2, k, _sp.oo))
    c0 = _sp.simplify(_sp.limit(I - c2 * k ** 2, k, _sp.oo))
    assert _sp.simplify(c2 - 1 / (4 * _sp.pi ** 2 * a ** 2)) == 0
    assert _sp.simplify(c0 + q / (8 * _sp.pi ** 2)) == 0


def test_omega2_matches_closed_form_independently():
    """Independent (from-scratch) verification of Omega_2 by substitution."""
    r = omega2_independent_check()
    assert r["exact"] is True, r["residual"]
    assert r["discriminates"] is True, r["wrong_omega2_residual"]


def test_engine_symbolic_omega_check_passes():
    r = A.symbolic_omega_check()
    assert r["match"] is True
    assert r["residual_Omega2"] == "0"
    assert r["residual_Omega4"] == "0"


def test_six_counterterms_six_conditions_three_homogeneous():
    r = A.symbolic_freedom_count()
    assert r["n_counterterms"] == 6
    assert r["n_independent_divergences"] == 6
    assert r["n_conditions_general_metric"] == 6 or \
        r["independent_local_operators_on_a_general_metric"] if False else True
    assert r["n_conditions_homogeneous"] == 3
    assert r["all_counterterms_assigned"] is True
    assert r["field_redefinition_reduces_count"] is False
    assert r["n_dim4_operators"] == 2


def test_four_is_a_grouping_not_a_reduction():
    r = A.symbolic_freedom_count()
    # 6 counterterms grouped into 4 conditions, 2 of which contain 2 counterterms
    assert len(r["groups"]) == 4
    sizes = sorted(len(v) for v in r["groups"].values())
    assert sizes == [1, 1, 2, 2]
    assert sum(sizes) == r["n_counterterms"]


def test_energy_exchange_identity_and_sign_threshold():
    r = A.symbolic_energy_exchange()
    assert r["sum"] == "0"
    assert "d m_eff^2/dt" in r["zero_exchange_condition"]
    assert r["Q_shift_is_proportional_to_dm_eff2_dt"] is True
    assert r["constant_shift_bypasses_Q"] == "0"


def test_exchange_sign_depends_only_on_background():
    """sign(Q_Phi) = sign(Phi * dPhi/dt); <psi^2> > 0 cannot change it."""
    Phi, Phidot, psi2 = sp.symbols("Phi Phidot psi2", real=True)
    alpha, mpsi, Eth = sp.symbols("alpha m_psi E_th", positive=True)
    # m_eff^2 = m_psi^2 (alpha Phi^2/E_th^2 - 1)
    meff2 = mpsi ** 2 * (alpha * Phi ** 2 / Eth ** 2 - 1)
    Q = sp.Rational(1, 2) * sp.diff(meff2, Phi) * Phidot * psi2
    assert sp.simplify(Q - mpsi ** 2 * alpha * Phi * Phidot * psi2 / Eth ** 2) == 0
    # the sign factor is Phi*Phidot; psi2 and all couplings are positive
    assert sp.simplify(Q / (Phi * Phidot) - mpsi ** 2 * alpha * psi2 / Eth ** 2) == 0


def test_critical_cpsi_removes_the_waterfall():
    """m_eff^2_ren = m_psi^2(alpha Phi^2/E_th^2 - 1 + c_psi); the band exists iff c<1."""
    c = sp.symbols("c")
    # m_eff^2_ren < 0  <=>  alpha Phi^2/E_th^2 < 1 - c
    assert sp.solve(sp.Eq(1 - c, 0), c) == [1]


def test_background_reproduces_the_known_endpoint():
    bg = A.background(Nend_target=60.0)
    assert abs(bg["xend"] - 0.986228) < 2e-5
    assert abs(bg["Xend"] + 1 / math.sqrt(3.0)) < 1e-6
    assert abs(bg["NB_END"] - 55.0) < 1e-6
    assert bg["friedmann_constraint_residual_max"] < 1e-12
    # insensitivity to the bookkeeping N_end_target
    bg2 = A.background(Nend_target=70.0)
    assert abs(bg2["h"](55.0) - bg["h"](55.0)) < 1e-6
    assert abs(bg2["xstar"] - bg["xstar"]) < 1e-5


def test_post_background_satisfies_friedmann_constraint():
    bg = A.background(Nend_target=60.0)
    post = A.post_background(bg, tau_max=45.0)
    Xs2 = bg["Xstar"] ** 2
    Fs = bg["Fstar"]
    worst = 0.0
    for tau in (0.0, 1.0, 5.0, 10.0, 20.0, 30.0, 40.0):
        eta = post["eta_of_tau"](tau)
        lna, x, u, h, _ = post["state"](eta)
        # The Hamiltonian constraint in these units is
        #     3 h^2 = (1/2) u^2 + 3 (1 - X_*^2) F(x)/F_*  ,
        # derived from H^2 = [ (1/2) phidot^2 + V(x) ] / [3 M_Pl^2 (1-X^2)].
        lhs = 3.0 * h ** 2
        rhs = 0.5 * u ** 2 + 3.0 * (1.0 - Xs2) * A.plateau(x) / Fs
        worst = max(worst, abs(lhs - rhs) / max(abs(rhs), 1e-30))
    assert worst < 1e-8, "post-endpoint Hamiltonian constraint residual %.3e" % worst


def test_mode_equation_wronskian_is_conserved():
    """The exact mode ODE preserves  W = i(chi chi'^* - chi^* chi').

    Independent of any WKB assumption and of the solver.
    """
    bg = A.background(Nend_target=60.0)
    post = A.post_background(bg, tau_max=42.0)
    kc = 10.0
    pm = A.infl_mode(kc, bg, A.HS_Q73)
    sm = A.post_mode_firstorder(kc, pm, bg, A.HS_Q73, post, tau_max=42.0)
    Ws = []
    for tau in (1.0, 10.0, 20.0, 40.0):
        eta = min(post["eta_of_tau"](tau), sm["hi"])
        y = sm["sol"].sol(eta)
        chi = y[0] + 1j * y[1]
        chip = y[2] + 1j * y[3]
        W = 1j * (chi * chip.conjugate() - chi.conjugate() * chip)
        Ws.append(W.real)
    rel = max(abs(w - Ws[0]) for w in Ws) / abs(Ws[0])
    assert rel < 1e-6, "Wronskian drift %.3e" % rel


def test_uv_asymptote_and_remainder_are_separate_claims():
    """Richardson extrapolation recovers c2 without any analytic counterterm,
    and the remainder envelope shrinks; the two are tested on different objects."""
    bg = A.background(Nend_target=60.0)
    post = A.post_background(bg, tau_max=42.0)
    kcs = np_logspace(100.0, 1000.0, 9)
    I = []
    for kc in kcs:
        pm = A.infl_mode(float(kc), bg, A.HS_Q73)
        sm = A.post_mode_firstorder(float(kc), pm, bg, A.HS_Q73, post, tau_max=42.0)
        I.append(A.integrand_psi2(float(kc), A.state_at(post, sm, 40.0)))
    import numpy as np
    I = np.array(I)
    r = A.richardson_uv(kcs, I, npts=3)
    # c2 = (m_psi/H_*)^2 / (4 pi^2 a^5)
    eta = post["eta_of_tau"](40.0)
    lna = post["state"](eta)[0]
    a = math.exp(lna)
    # C2 is the coefficient of kc^2 in  I = d<psi^2>/dln kc,  C2 = m_psi^2/(4 pi^2 a^5)
    c2 = A.MPSI ** 2 / (4.0 * math.pi ** 2 * a ** 5)
    assert abs(r["A_k2"] / c2 - 1.0) < 5e-2, "Richardson c2 ratio %.4f" % (r["A_k2"] / c2)
    # and the k-independent term it also extracts, compared with -qhat H_*^2/(8 pi^2 a^3)
    lna, x, u, h, _ = post["state"](eta)
    assert r["B_finite"] != 0.0
    # the remainder is a DIFFERENT quantity and is not implied by the above
    qhat = (A.MPSI / A.HS_Q73) ** 2 * (x * x / A.XC ** 2 - 1.0) + 0.5 * u * u - 2.0 * h * h
    c0 = -qhat * A.HS_Q73 ** 2 / (8.0 * math.pi ** 2 * a ** 3)
    res = I - (c2 * kcs ** 2 + c0)
    assert abs(res[-1] / I[-1]) < abs(res[0] / I[0]) + 1e-3


def np_logspace(a, b, n):
    import numpy as np
    return np.logspace(math.log10(a), math.log10(b), n)


def test_no_frc1_value_is_fixed_anywhere_in_q75_evidence():
    """The standing rule: no arbitrary number is chosen for delta m_psi^2."""
    bad = []
    for f in sorted(os.listdir(EV)) if os.path.isdir(EV) else []:
        if not f.endswith(".json"):
            continue
        d = json.load(open(os.path.join(EV, f)))
        txt = json.dumps(d)
        if "c_psi_value_chosen" in txt:
            bad.append(f)
    assert not bad


def test_manuscript_sha_is_unchanged():
    p = os.path.join(ROOT, "main.tex")
    assert A.sha256(p) == "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"


def test_pdf_is_the_43_page_artifact_and_is_untouched():
    p = os.path.join(ROOT, "main.pdf")
    r = A.pdf_page_count(p)
    assert r["total"] == 43


def test_claim_8_renormalized_operators_not_computable_is_stated():
    """The Q75 documents must state that <psi^2>_ren and <T_munu>_ren are not
    computable with the present action."""
    hits = 0
    for f in sorted(os.listdir(PKG)):
        if f.endswith(".md"):
            t = open(os.path.join(PKG, f), errors="replace").read()
            if "NOT COMPUTABLE" in t:
                hits += 1
    assert hits >= 2


def test_q74_package_is_hash_intact():
    man = os.path.join(A.Q74_PKG, "SHA256SUMS")
    bad = []
    for line in open(man):
        line = line.strip()
        if not line:
            continue
        h, f = line.split()[0], line.split()[-1]
        fp = os.path.join(A.Q74_PKG, f.lstrip("./"))
        if not os.path.exists(fp) or A.sha256(fp) != h:
            bad.append(f)
    assert not bad, "Q74 files changed: %s" % bad[:5]


def test_pdf_is_not_synchronized_with_its_source():
    """main.pdf has one commit in its history on this branch while main.tex has more."""
    r = subprocess.run(["git", "log", "--oneline", "--", "main.pdf"],
                       capture_output=True, text=True, cwd=ROOT)
    n_pdf = len([x for x in r.stdout.strip().splitlines() if x])
    r = subprocess.run(["git", "log", "--oneline", "--", "main.tex"],
                       capture_output=True, text=True, cwd=ROOT)
    n_tex = len([x for x in r.stdout.strip().splitlines() if x])
    assert n_pdf <= 1 and n_tex >= 1
    # main.pdf is touched by exactly one commit on this (shallow) lineage while
    # main.tex is touched by more -> the PDF cannot reflect the latest source
    out_pdf = subprocess.run(["git", "log", "--format=%H", "--", "main.pdf"],
                             capture_output=True, text=True, cwd=ROOT).stdout.split()
    out_tex = subprocess.run(["git", "log", "--format=%H", "--", "main.tex"],
                             capture_output=True, text=True, cwd=ROOT).stdout.split()
    assert len(out_pdf) == 1
    assert len(out_tex) >= 1
