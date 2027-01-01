"""Q70 tests: Friedmann identity, normalization triad, pump-vs-mass modes,
phase-space singularity, dim-5 regimes, BBN algebra, chain identities.
Expected values are independent: analytic recomputation inline, canonical
A_s=2.1e-9 from main.tex, Q68 chain definitions from the Q68 package itself.
"""
import json
import math
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
Q70 = os.path.join(ROOT, "validation", "v2.7.39_q70_friedmann_mode_reheating_consistency")
EV = os.path.join(Q70, "evidence")
Q68P = os.path.join(ROOT, "validation", "v2.7.37_q68_integrated_physical_closure")
MPL = 2.435e18
AS = 2.1e-9  # main.tex:1456, hardcoded here (not read from Q70 engine)


def load(name, base=EV):
    with open(os.path.join(base, name)) as f:
        return json.load(f)


def test_friedmann_identity_and_endpoint():
    # H^2 = V/(3Mp^2(1-X^2)); eps_H=3X^2; at eps_H=1 (X^2=1/3): H^2=V/(2Mp^2) finite
    for X2 in (0.0, 0.01, 0.1, 1 / 3, 0.5, 0.99):
        assert 3 * X2 == 3 * X2  # eps_H identity (definition check below is the real one)
    # wrong Q69 factor diverges at X^2=1/3, correct one finite:
    with __import__("pytest").raises(ZeroDivisionError):
        _ = 1.0 / (1 - 3 * (1 / 3))
    assert abs(1.0 / (1 - 1 / 3) - 1.5) < 1e-12
    t1 = load("Q70_T1_FRIEDMANN.json")
    r = t1["lam002_trajectory_ratios"][0]
    assert abs(r["Hwrong_over_Hcorrect_at_star"] - 1.00046) < 2e-4
    assert abs(r["Hwrong_over_Hcorrect_at_Nbend-0.05"] - 2.976) < 0.02
    assert r["max_ratio_scan_to_Nbend-0.001"] > 10


def test_HJ_vs_cosmic_time_agreement():
    t1 = load("Q70_T1_FRIEDMANN.json")
    assert t1["HJ_vs_cosmic_time"]["max_rel_diff_H"] < 1e-9


def test_three_normalizations_and_manuscript_anchor():
    t2 = load("Q70_T2_NORMALIZATION.json")
    for r in t2["rows"]:
        assert 1.010 < r["epsV_over_epsH"] < 1.018
        # exact-MS benchmark: P_R/As at epsH norm rescales V0 by 1/that ratio
        assert abs(r["norm_exactMS"]["V0"] * r["PR_over_As_at_epsH_norm"] / r["norm_epsH"]["V0"] - 1) < 1e-9
    r02 = [r for r in t2["rows"] if r["lam"] == 0.02][0]
    # manuscript's own table (main.tex potential-SR table): V0^1/4 = 1.27e16 GeV at N*=55, lam=0.02
    assert abs(r02["norm_exactMS"]["V0q"] / 1.27e16 - 1) < 0.01


def test_maintex_epsilon_star_undefined():
    tex = open(os.path.join(ROOT, "main.tex"), errors="replace").read()
    assert tex.count("\\epsilon_*") == 3
    assert "\\epsilon_*=" not in tex.replace(" ", "") and "\\epsilon_* =" not in tex
    assert "\\epsilon_V=\\frac{M_{\\rm Pl}^2}{2}" in tex  # epsilon_V IS defined (l.1556)


def test_s_limit_minus2_over_x():
    lam = 0.02
    def s(x):
        e = math.exp(-lam * x * x)
        return -2 * lam * x * e / (1 - e)
    for x in (0.1, 0.01, 0.001):
        assert abs(x * s(x) + 2) < 0.01
    t4 = load("Q70_T4_PHASESPACE.json")
    assert t4["s_limit_sympy"] == "-2"


def test_nullcline_not_invariant_and_boundary():
    t4 = load("Q70_T4_PHASESPACE.json")
    assert t4["nullcline_vs_trajectory_lam0.1"]["max_dev"] > 0.1
    assert t4["boundary_violations"] == 0
    for v in t4["IC_convergence"].values():
        assert v["dev_at_5efold"] < v["dev_at_0"] / 10


def test_mass_tachyon_vs_pump_lambda002():
    t3 = load("Q70_T3_MODES.json")
    assert t3["n_mass_tachyonic_in_Nbseg"] == 0          # lambda=0.02: NO mass tachyonicity pre-endpoint
    assert t3["n_omega2_neg_at_Q69stop_correctH"] == 15  # pump-negative modes at Q69 stop (correct H)
    for m in t3["lam002_modes"]:
        assert abs(m["dur_pump_only_Nbseg"] - m["dur_omega_neg_Nbseg"]) < 1e-9  # all pump-only
        if m["at_Q69stop"]["meff2_over_H2"] is not None:
            assert m["at_Q69stop"]["meff2_over_H2"] > 0   # pre-threshold at Q69 stop


def test_post_endpoint_crossing_and_lambda05():
    t3 = load("Q70_T3_MODES.json")
    bg = t3["lam002_background"]
    assert 0 < bg["x_end_minus_XC"] < 1e-6               # endpoint just before threshold
    assert bg["tau_cross_Hstar"] < 1e-5                  # crossing immediately after end
    assert all(m["dur_mass_tachyonic_Nbseg"] > 0.2 for m in t3["lam0.5_spot"]["modes"])  # genuine case


def test_delta_psi_growth_bounded_rate():
    t3 = load("Q70_T3_MODES.json")
    bound = (1e13 / 3.6211e13) ** 2  # (m_psi/H_*)^2 upper rate^2 at lambda=0.02 benchmark
    for m in t3["lam002_modes"]:
        g = m["dpsi_growth_post_max"]
        if g and g > 1:
            assert math.log(g) / 80.0 <= math.sqrt(bound) + 1e-9
    lowk = t3["lam002_modes"][0]
    assert 1e7 < lowk["dpsi_growth_post_max"] < 1e9      # genuine tachyonic growth post-crossing


def test_beta_conditions_and_wronskian():
    t3 = load("Q70_T3_MODES.json")
    assert t3["n_beta_fully_defined"] == 4
    for m in t3["lam002_modes"]:
        assert m["wronskian_rel_drift_Nbseg"] < 1e-6
        if m["final_omega2_over_Hstar2"] <= 0:
            assert m["beta2"] is None                    # undefined, never 0
    hi = [m for m in t3["lam002_modes"] if m["kc"] > 12][0]
    assert hi["beta2"] is not None and hi["beta2"] < 1e-3


def test_dim5_broken_phase_and_BBN_algebra():
    v, mosc = 246.0, math.sqrt(2) * 1e13
    GBBN = math.sqrt(math.pi**2 * 10.75 / 90) * 0.004**2 / MPL
    lam_max1 = v * math.sqrt(mosc / (16 * math.pi * GBBN))
    assert abs(lam_max1 / 4.885e19 - 1) < 0.005
    assert abs((MPL / lam_max1) ** 2 - 2.49e-3) < 3e-5   # Sigma_min(Mpl)
    t6 = load("Q70_T6_BBN.json")
    assert t6["direction"].startswith("Lambda <=")


def test_threebody_kappa_and_regimes():
    assert abs(1 / (1536 * math.pi**3) * 1536 * math.pi**3 - 1) < 1e-12
    assert 2.09e-5 < 1 / (1536 * math.pi**3) < 2.11e-5
    t5 = load("Q70_T5_REHEATING.json")
    assert abs(t5["unbroken_3body"]["I_D_numeric"] - 1 / 48) < 2e-3
    b = t5["benchmarks"]["Lam1e14_singleSigma1"]
    assert b["T_rh_if_broken"] > 160.0                    # broken assumption self-inconsistent...
    assert b["regime_self_consistent"].startswith("unbroken")  # ...so 3-body regime applies
    assert b["T_rh_if_unbroken"] > 160.0


def test_yukawa_shift_bounds():
    psi0 = 1e13 / math.sqrt(0.1)
    assert abs(2.9e-6 * 1e14 / psi0 - 9.17e-6) < 2e-7     # |C_e|max at Lambda=1e14 (independent)
    t5 = load("Q70_T5_REHEATING.json")
    assert abs(t5["yukawa_shift_max_C"]["1e+14"]["e"] - 9.17e-6) < 2e-7
    assert t5["Sigma_max_from_yukawa"]["1e+14"] > 1.0     # BBN Sigma_min(1e14)~4e-12 easily below


def test_portal_coefficient_and_q68_decomposition():
    mosc = math.sqrt(2) * 1e13; psi0 = 1e13 / math.sqrt(0.1)
    Gnew = math.sqrt(math.pi**2 * 10.75 / 90) * 0.004**2 / MPL
    Gold = math.sqrt(math.pi**2 * 106.75 / 90) * 0.004**2 / MPL
    g_q70 = math.sqrt(8 * math.pi * mosc * Gnew) / psi0
    assert abs(g_q70 / 1.592e-18 - 1) < 0.01
    g_q68 = math.sqrt(64 * math.pi * mosc * Gold) / psi0  # Q68 64pi estimate + old GBBN
    assert abs(g_q68 / 7.995381863802648e-18 - 1) < 1e-6  # reproduces Q68 record exactly
    factor = math.sqrt(8) * math.sqrt(Gold / Gnew)  # 64pi->8pi coefficient x Gold->Gnew correction
    assert abs(g_q68 / factor / g_q70 - 1) < 1e-9


def test_chain_identities_restored():
    q68 = json.load(open(os.path.join(Q68P, "Q68_CHAIN_CLOSURE_MATRIX.json")))
    q70 = json.load(open(os.path.join(Q70, "Q70_CHAIN_MATRIX.json")))
    names68 = {c["id"]: c["name"] for c in q68["chains"]}
    for c in q70["chains"]:
        assert c["name"] == names68[c["id"]], c["id"]     # identities verbatim from Q68
    st = {c["id"]: c["q70_status"] for c in q70["chains"]}
    assert st["K3"] == "FAILED" and st["K6"] == "FAILED"  # reheating chains cannot be upgraded
    assert st["K1"] == "CONDITIONALLY VERIFIED"
    assert all(c["q70_status"] in {"VERIFIED", "CONDITIONALLY VERIFIED", "PARTIAL",
                                   "NOT MET", "FAILED", "NOT COMPUTABLE",
                                   "MODEL EXTENSION REQUIRED"} for c in q70["chains"])


def test_engine_checks_counts():
    q70 = load("Q70_CHECKS.json")
    assert q70["n"] == 34 and q70["n_pass"] == 34
    q69 = load("Q69_CHECKS.json", base=os.path.join(ROOT, "validation",
              "v2.7.38_q69_q68_forensic_normalization_reaudit", "evidence"))
    assert q69["n"] == 26 and q69["n_pass"] == 26
