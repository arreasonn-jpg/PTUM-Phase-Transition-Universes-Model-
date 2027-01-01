"""Q71 tests: physical mode variable (a vs aH), absolute normalization,
post-endpoint Wronskian, finite-time n_k classification, bare variance vs
psi_min, Dirac-trace channel cross terms, same-Wilson Gamma2/Gamma3
benchmarks, Yukawa joint acceptance, g_*/thermalization status.

All expectations are recomputed independently inside the tests (constants
from main.tex: A_s=2.1e-9 is engine-internal; here MPSI=1e13, LPSI=0.1,
MPL=2.435e18, v=246 GeV). Evidence JSONs are read, never imported from
the Q70/Q69 engines.
"""
import json
import math
import os

PKG = os.path.join(os.path.dirname(__file__), "..",
                   "validation", "v2.7.40_q71_physical_mode_reheating_channel_reaudit", "evidence")
MPL = 2.435e18
MPSI = 1e13
LPSI = 0.1
VEV = 246.0


def load(name):
    with open(os.path.join(PKG, name)) as f:
        return json.load(f)


def xc(d):
    return d["re"] + 1j * d["im"]


T1 = load("Q71_T1_VARIABLE.json")
T2 = load("Q71_T2_MODES.json")
T5 = load("Q71_T5_CHANNELS.json")
T6 = load("Q71_T6_BENCHMARKS.json")
T7 = load("Q71_T7_THERMAL.json")
CHECKS = load("Q71_CHECKS.json")
MODES = {round(m["kc"], 6): m for m in T2["modes_kc"]}
NB_END = (2.0 / 3.0) * math.log(T2["modes_kc"][0]["NF_factor"])


def bench(pattern, lam):
    for b in T6["benchmarks"]:
        if b["pattern"] == pattern and b["Lambda"] == lam:
            return b
    raise AssertionError(f"benchmark {pattern}@{lam} missing")


# ---------------- S1 variable identity ----------------

def test_q71_t1_symbolic_identity():
    # u/at - dpsi_true/h == 0 symbolically (Q70 variable was aH, not a)
    assert float(T1["identity_u_over_at_minus_dpsi_over_h"]) == 0.0
    assert "(u'-u)" in T1["symbolic_d_true_dNb"] or "(-u(Nb)" in T1["symbolic_d_true_dNb"]
    assert "epsilon" in T1["symbolic_d_q70_dNb_epsSub"]


def test_q71_t1_endpoint_values():
    ep = T1["endpoint"]
    assert abs(ep["h_end"] - 0.18034) < 2e-3
    assert abs(ep["eps_end"] - 1.0) < 1e-4
    assert abs(ep["value_ratio_true_over_q70"] - 1.0 / ep["h_end"]) < 1e-9


# ---------------- normalization / Wronskian ----------------

def test_q71_NF_factor():
    nf = T2["modes_kc"][0]["NF_factor"]
    assert abs(nf / math.exp(1.5 * 55.0) - 1.0) < 1e-5  # Nb_end = 55.0
    assert abs(NB_END - 55.0) < 1e-6


def test_q71_absolute_BD_Wronskian():
    devs = []
    for m in T2["modes_kc"]:
        w = xc(m["checkpoints"]["post_start"]["W_over_i"])
        devs.append(abs(w - 1.0))
    devs.sort()
    median = devs[len(devs) // 2]
    assert median < 0.02  # BD normalization restored (absolute, not ratio-only)


def test_q71_true_vs_q70style_endpoint():
    m = MODES[0.001]
    val_ratio = abs(xc(m["dpsi_true_end"]) / xc(m["dpsi_q70style_end"]))
    assert abs(val_ratio - m["h_end"]) / m["h_end"] < 0.01  # Q70 value = true/h_e
    der_ratio = abs(xc(m["ddpsi_true_end"]) / xc(m["ddpsi_q70style_end"]))
    assert abs(der_ratio - 0.2329) < 0.005  # Q70 derivative conversion wrong at eps=1


def test_q71_growth_and_absolute_amplitude():
    m = MODES[0.001]
    g80 = m["checkpoints"]["tau80"]["growth_vs_ampref"]
    assert 1e7 < g80 < 1e8
    # absolute amplitude = growth x amp_ref_phys (GeV), NF applied
    assert abs(m["abs_dpsi_tau80_GeV"] / (g80 * m["amp_ref_phys_GeV"]) - 1.0) < 1e-9
    assert 1e-7 < m["amp_ref_phys_GeV"] < 1e-5  # GeV after NF correction


def test_q71_wronskian_drifts():
    assert T2["W_Nbseg_drift_max"] < 1e-8
    assert T2["W_post_drift_tau40_max"] < 1e-5
    # tau80: cancellation regime must be diagnosed, not hidden
    assert T2["kappa80_max"] > 1e15
    assert T2["W_post_drift_tau80_max"] > 1.0  # honestly large for grown modes


# ---------------- bare variance vs psi_min ----------------

def test_q71_bare_variance_vs_psimin():
    psi_min_expected = MPSI / math.sqrt(LPSI)  # sqrt(mpsi^2/lambda_psi)
    tab = T2["variance_table"]
    assert abs(tab["tau80"]["2.0"]["psi_min_GeV"] / psi_min_expected - 1.0) < 1e-3
    r80 = tab["tau80"]["2.0"]["ratio_sqrtvar_over_psimin"]
    assert r80 > 100.0  # bare, cutoff kc<=2: exceeds psi_min by >1e5 (diagnostic)
    # cutoff independence at tau80 (grown IR modes dominate within band)
    ratios = [tab["tau80"][c]["ratio_sqrtvar_over_psimin"] for c in ("2.0", "8.0", "32.0", "51.0")]
    assert max(ratios) / min(ratios) < 1.01
    # at tau10 still below psi_min for kc<=2 cut
    assert tab["tau10"]["2.0"]["ratio_sqrtvar_over_psimin"] < 0.1


# ---------------- finite-time n_k ----------------

def test_q71_finite_time_nk_classification():
    assert T2["n_modes_nk_defined_tau80"] == 8
    for row in T2["finite_time_nk_all_modes"]:
        for tk in ("tau20", "tau40", "tau80"):
            e = row[tk]
            if e["omega2"] > 0:
                assert e["n_k"] is not None, (row["kc"], tk)
            else:
                assert e["n_k"] is None, (row["kc"], tk)  # undefined, never zero-filled


def test_q71_nk_highk_adiabatic_lowk_undefined():
    rows = {round(r["kc"], 4): r for r in T2["finite_time_nk_all_modes"]}
    hi = rows[50.1187]
    assert hi["tau80"]["n_k"] is not None and hi["tau80"]["adiabaticity"] < 0.01
    lo = rows[0.001]
    assert lo["tau80"]["n_k"] is None and lo["tau80"]["omega2"] < 0
    mid = rows[7.5422]
    assert mid["tau80"]["adiabaticity"] > 1.0  # non-adiabatic near omega2 crossing


def test_q71_nk_finite_time_drift_not_asymptotic():
    sub = T2["long_time_subset"]["50.11872336272722"]
    ns = [sub["n_table"][t]["n_k_finite_time"] for t in ("20.0", "40.0", "80.0", "160.0", "320.0")]
    assert all(n is not None and n > 0 for n in ns)
    assert all(ns[i] > ns[i + 1] for i in range(4))  # still drifting at tau=320
    assert ns[0] / ns[-1] > 3.0


def test_q71_asymptotic_omega2_tachyonic():
    m = MODES[0.001]
    # mpsi/H* from khat/kc = exp(Nb_end)*(mpsi/H*)
    ratio = (m["khat"] / m["kc"]) * math.exp(-NB_END)
    me2_asym = -(ratio ** 2)
    om320 = T2["long_time_subset"]["0.001"]["omega2_at_320"]
    assert om320 < 0
    assert abs(om320 / me2_asym - 1.0) < 0.01


# ---------------- channels / traces ----------------

def test_q71_massless_cross_term_zero():
    assert T5["max_cross_massless"] < 1e-12
    for t in T5["trace_tests"]:
        if t["case"] == "massless":
            assert abs(t["cross"]) < 1e-12


def test_q71_massive_cross_term_prediction():
    Cd, Cu = 0.7 + 0.2j, 0.4 - 0.5j
    m1, m2 = 0.3, 0.2
    pred = 4 * m1 * m2 * (Cd * Cu).real  # trace result for A = Cd PR - Cu* PL
    assert abs(pred - 0.0912) < 1e-12
    mt = [t for t in T5["trace_tests"] if t["case"] == "massive"][0]
    assert abs(mt["cross"] / pred - 1.0) < 0.01
    assert abs(mt["pred_cross_massive"] / pred - 1.0) < 1e-9


def test_q71_dalitz_integral():
    assert abs(T5["I_D_numeric"] - 1.0 / 48.0) < 2e-3


# ---------------- same-Wilson benchmarks ----------------

def test_q71_identity_sums():
    b = bench("identity_C1", 1e14)
    # Tr(I_3)=3 each: Sigma = 3*3+3*3+3 = 21 ; W = 12*3+12*3+4*3 = 84
    assert b["Sigma"] == 21.0 and b["W"] == 84.0


def test_q71_single_down_sigma():
    b = bench("single_down_d", 1e14)
    # Nc=3 must apply in two-body too: Sigma = 3*|Cd|^2 = 3 (Q70 used 1: error)
    assert b["Sigma"] == 3.0 and b["W"] == 12.0


def test_q71_lambda_max_bbn():
    mosc = math.sqrt(2) * MPSI
    gbbn = math.sqrt(math.pi ** 2 * 10.75 / 90.0) * 0.004 ** 2 / MPL
    lam_max = VEV * math.sqrt(mosc / (16 * math.pi * gbbn))  # Sigma=1
    assert abs(T6["Lambda_max_Sigma1"] / lam_max - 1.0) < 1e-3
    assert abs(lam_max - 4.885e19) / 4.885e19 < 2e-3


def test_q71_yukawa_joint_acceptance():
    uni = bench("identity_C1", 1e14)
    assert not uni["yukawa_pass_no_cancellation"]
    assert uni["yukawa_max_ratio"] > 1e4  # universal C=1 excluded (no-cancellation)
    sd = bench("single_down_d", 1e14)
    assert not sd["yukawa_pass_no_cancellation"]
    st = bench("single_up_t", 1e14)
    assert st["yukawa_pass_no_cancellation"] and st["yukawa_max_ratio"] < 1.0
    hb = bench("hierarchical_saturating", 1e14)
    assert hb["yukawa_pass_no_cancellation"]
    assert abs(hb["yukawa_max_ratio"] - 0.9) < 1e-6  # saturating by construction


def test_q71_regime_self_consistency():
    assert bench("identity_C1", 1e14)["regime"] == "unbroken(3-body)"
    assert bench("identity_C1", 1e16)["regime"] == "broken(2-body)"
    assert bench("hierarchical_saturating", 1e14)["regime"] == "unbroken(3-body)"


def test_q71_gamma_formulas_same_wilson():
    # Gamma2/Gamma3 from same Sigma/W in JSON: recompute ratio Gamma3/Gamma2
    b = bench("identity_C1", 1e14)
    mosc = math.sqrt(2) * MPSI
    g2 = b["Sigma"] * VEV ** 2 * mosc / (16 * math.pi * 1e14 ** 2)
    g3 = b["W"] * mosc ** 3 / (1536 * math.pi ** 3 * 1e14 ** 2)
    assert abs(b["Gamma2"] / g2 - 1.0) < 1e-12
    assert abs(b["Gamma3"] / g3 - 1.0) < 1e-12


# ---------------- thermal / regression guards ----------------

def test_q71_thermal_not_computable():
    assert "NOT COMPUTABLE" in T7["thermalization"]["verdict"]
    assert T7["gstar_anchors"]["4MeV"] == 10.75
    assert T7["gstar_anchors"][">=160GeV"] == 106.75


def test_q71_collected_baseline():
    assert T7["collected_before_Q71_tests"] == 3264


def test_q71_engine_checks_complete():
    assert CHECKS["n"] == 24 and CHECKS["n_pass"] == 24
    ids = {c["id"] for c in CHECKS["checks"]}
    for need in ("Q71_T1a", "Q71_T2a", "Q71_T2c2", "Q71_T5a", "Q71_T5b", "Q71_T6b", "Q71_T7a"):
        assert need in ids
