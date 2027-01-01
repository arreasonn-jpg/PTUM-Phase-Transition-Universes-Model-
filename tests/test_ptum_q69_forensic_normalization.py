"""Q69 forensic reaudit tests.

Expected values are INDEPENDENT of the Q69 engine: the canonical scalar
amplitude A_s = 2.1e-9 is taken from main.tex (line ~1456), NOT from any
engine constant.  Analytic quantities (BBN threshold, DeltaN coefficients,
phase-space eigenvalue) are recomputed inline from first principles.
"""
import json
import math
import os
import re

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
Q69 = os.path.join(ROOT, "validation", "v2.7.38_q69_q68_forensic_normalization_reaudit", "evidence")
Q68 = os.path.join(ROOT, "validation", "v2.7.37_q68_integrated_physical_closure", "evidence")
MPL = 2.435e18
AS_CANON = 2.1e-9  # main.tex:1456 (canonical); Q68 engine wrongly used 2.10e-10


def load(name, base=Q69):
    with open(os.path.join(base, name)) as f:
        return json.load(f)


def test_canonical_As_in_maintex():
    tex = open(os.path.join(ROOT, "main.tex"), errors="replace").read()
    n = tex.count("A_s\\simeq2.1\\times10^{-9}") + len(re.findall(r"A_s=2\.1\\times10\^\{-9\}", tex))
    assert n >= 2, "canonical A_s=2.1e-9 must appear in main.tex (not changed by Q69)"


def test_T1_normalization_rows_independent_formula():
    d = load("Q69_T1_T2_NORMALIZATION_PHASESPACE.json")
    rows = {r["lam"]: r for r in d["rows_As2.1e-9"]}
    assert len(rows) == 8
    for lam, r in rows.items():
        # independent recomputation of V0 from evidence x_star/X_star and canonical A_s
        xs, Xs = r["x_star"], r["X_star"]
        F = 1.0 - math.exp(-lam * xs**2)
        epsH = 3 * Xs**2
        V0_ind = 24 * math.pi**2 * MPL**4 * epsH * AS_CANON / F
        assert abs(V0_ind / r["V0_GeV4"] - 1) < 5e-3, (lam, V0_ind, r["V0_GeV4"])
        # hierarchy consequences of the corrected scale
        mphi_mpsi = math.sqrt(2 * lam * r["V0_GeV4"]) / MPL / 1e13
        assert abs(mphi_mpsi / r["mPhi_over_mpsi"] - 1) < 1e-6
    r02 = rows[0.02]
    assert abs(r02["V0_GeV4"] / 2.7016e64 - 1) < 0.01
    assert abs(r02["Hstar_over_mpsi"] - 3.675) < 0.05
    assert abs(r02["mPhi_over_mpsi"] - 1.350) < 0.02   # m_Phi > m_psi for lam=0.02 (corrected)
    assert abs(r02["meff_over_Hstar"] - 2.874) < 0.05
    assert rows[0.1]["mPhi_over_mpsi"] > 1.0 > rows[0.2]["mPhi_over_mpsi"]


def test_MS_dimensionless_and_PR_over_As():
    d = load("Q69_T3_MS_IC.json")
    for k, o in d["rows_wkb2_q200"].items():
        assert abs(o["PR_over_As"] - 1.03) < 0.06, (k, o["PR_over_As"])  # vs canonical 2.1e-9
        assert 3e-4 < abs(o["ns_pivot_local"] - o["ns_HF"]) < 8e-4
    o = d["rows_wkb2_q200"]["0.1"]
    assert abs(o["ns_pivot_local"] - 0.957034) < 2e-4
    assert abs(o["ns_window_quad_at0"] - o["ns_pivot_local"]) < 1e-4  # distinct but close here


def test_IC_forensic_decomposition():
    d = load("Q69_T3_MS_IC.json")["IC_forensics_lam0.1_q500"]
    s = d["shifts_local_vs_wkb2"]
    assert 1e-4 < abs(s["q67ord1"]) < 1e-3            # measured -2.78e-4 (Q67 claimed 1.6e-3)
    assert s["q67ord1b"] > 1e-3                        # initial-time definition dominates (+4.95e-3)
    for k in ("wkb0", "wkb1", "dsform"):
        assert abs(s[k]) < 1e-4                        # clean conventions agree


def test_phase_space_classification():
    d = load("Q69_T1_T2_NORMALIZATION_PHASESPACE.json")
    pts = {(p["lam"], p["x"]): p for p in d["phase_space"] if p["lam"] == 0.1}
    p = pts[(0.1, 0.5)]
    assert abs(p["X_SR"] - (-1.6127)) < 2e-3
    assert p["physical_|X)<=1"] is False               # formal point outside physical region
    assert p["eig_analytic"] > 0                        # repulsive, but unphysical anyway
    assert abs(p["eig_analytic"] - p["eig_numeric"]) < 1e-6
    assert pts[(0.1, 2.0)]["attractor"] is True and pts[(0.1, 2.0)]["inflation_|X|<1/sqrt3"] is True
    inv = d["invariant_lines_X_pm1"]
    assert inv["1.0"]["X_drift_max"] < 1e-10 and inv["-1.0"]["X_drift_max"] < 1e-10


def test_tachyonic_modes_not_zero():
    d = load("Q69_T5_QUANTUM.json")
    assert d["n_modes"] == 25
    assert d["n_tachyonic_final"] == 17                 # corrected scale (Q68 wrong scale: 14)
    assert d["n_beta_defined"] == 8
    for m in d["modes"]:
        if m["tachyonic_final"]:
            assert m["beta2_formal"] is None            # UNDEFINED, never written as 0
    assert d["max_growth_rate_tachyonic"] > 0.1


def test_BBN_threshold_gstar_corrected():
    # independent: Gamma = sqrt(pi^2 g*/90) T^2 / Mpl at T=4 MeV
    def H(T, g):
        return math.sqrt(math.pi**2 * g / 90) * T**2 / MPL
    g_new = H(0.004, 10.75)
    assert abs(g_new / 7.134e-24 - 1) < 0.01
    assert abs(H(0.004, 106.75) / g_new - math.sqrt(106.75 / 10.75)) < 1e-9
    d = load("Q69_T7_BBN.json")
    assert abs(d["Gamma_BBN_gstar10.75_GeV"] / g_new - 1) < 1e-6
    assert d["extA_dim5"]["Lambda_max_Sigma1"] > MPL     # dim-5 BBN bound above M_Pl for Sigma=1


def test_DeltaN_coefficients_independent():
    Neff = 3.046
    f = (7 / 8) * (4 / 11) ** (4 / 3)
    old, per_g, per_r = 1 / Neff, f, f / (1 + f * Neff)
    assert abs(old - 0.32830) < 1e-4 and abs(per_g - 0.22711) < 1e-4 and abs(per_r - 0.13424) < 1e-4
    assert abs(old / per_r - 2.446) < 0.002               # old vs total-radiation coefficient
    assert abs(0.188 / per_r - 1.400) < 0.002             # Q67 TR-09 separate comparison
    d = load("Q69_T8_DELTAN.json")
    assert abs(d["ratio_old_over_rad"] - old / per_r) < 1e-9


def test_CW_corrected_smallness():
    d = load("Q69_T6_CW.json")
    assert max(r["VCW_over_V_star"] for r in d["CW_rows"]) < 1e-9
    assert d["naturalness_ratio"] < 1e-10


def test_engine_checks_and_q68_31_of_32():
    q69 = load("Q69_CHECKS.json")
    assert q69["n"] == 26 and q69["n_pass"] == 26
    q68 = load("Q68_CHECKS.json", base=Q68)
    assert q68["n"] == 32 and q68["n_pass"] == 31         # Q68 stays 31/32 (S0e inherited SHA issue)
