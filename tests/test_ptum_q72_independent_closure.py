"""Q72 independent-audit tests.

Independence contract: this file never imports the Q71/Q72 engines and never
treats Q71 JSON numbers as expected values. Expectations are recomputed from
first-principles algebra/constants below (MPSI=1e13, LPSI=0.1, MPL=2.435e18,
v=246 GeV, AS=2.1e-9). Q71 numbers appear only in explicitly labelled audit
comparisons with pre-stated bands.
"""
import json
import math
import os

PKG = os.path.join(os.path.dirname(__file__), "..",
                   "validation", "v2.7.41_q72_independent_mode_variance_ew_eft_closure", "evidence")
MPL = 2.435e18
MPSI = 1e13
LPSI = 0.1
VEV = 246.0


def load(name):
    with open(os.path.join(PKG, name)) as f:
        return json.load(f)


def xc(d):
    return d["re"] + 1j * d["im"]


T0 = load("Q72_T0_PROVENANCE.json")
T1 = load("Q72_T1_BACKGROUND.json")
T2S = load("Q72_T2_SYMBOLIC.json")
T2Q = load("Q72_T2_Q0SCAN.json")
T2A = load("Q72_T2_AUDIT.json")
T3D = load("Q72_T3_DOUBLE.json")
T3M = load("Q72_T3_MPMATH.json")
T4 = load("Q72_T4_VARIANCE.json")
T5 = load("Q72_T5_NK.json")
T6 = load("Q72_T6_CHANNELS.json")
T7 = load("Q72_T7_EW_YUKAWA_EFT.json")
T8 = load("Q72_T8_THERMAL.json")
CHECKS = load("Q72_CHECKS.json")


def bench(pat, lam):
    for b in T7["benchmarks"]:
        if b["pattern"] == pat and b["Lambda"] == lam:
            return b
    raise AssertionError(f"{pat}@{lam} missing")


# ---- provenance ----

def test_q72_provenance():
    assert T0["q71_parent"].startswith("91b36fc")
    assert T0["ancestor_Q70_in_HEAD"] is True
    assert T0["PR37"]["state"] == "OPEN" and T0["PR37"]["isDraft"] is True
    assert T0["PR36"]["mergedAt"] is None
    assert T0["CI_341e4bc_conclusions"] == {"skipped": 4, "success": 8}  # skipped != success
    assert T0["Q71_SHA_bad"] == 0 and T0["Q71_SHA_nfiles"] == 16
    assert len(T0["main_tex_sha256"]) == 64


# ---- background / MS ----

def test_q72_background_endpoint():
    assert abs(T1["Nb_end"] - 55.0) < 0.01
    assert abs(T1["h_end"] - 0.18034) < 0.002
    assert abs(T1["x_end_minus_XC"]) < 1e-6


def test_q72_V0_MS_independent():
    # independent R_k MS implementation must land within 5% of Q71 audit value
    assert abs(T1["V0_MS"] / 2.6250e64 - 1.0) < 0.05
    # SR overestimates V0 (MS/SR = 0.9717 from engine): sanity band
    assert 0.9 < T1["V0_ratio_MS_over_SR"] < 1.0


# ---- normalization / convergence ----

def test_q72_symbolic_derivative_form():
    assert T2S["d_dpsi_dNb_minus_form"] in ("0", "0.0")


def test_q72_BD_wronskian_absolute():
    # BD first-principles: W_start/i == 1 exactly (to IC construction accuracy)
    for kc_s, a in T2A.items():
        assert abs(xc(a["W_start_over_i"]) - 1.0) < 1e-6
        assert abs(xc(a["W_end_over_i"]) - 1.0) < 1e-5


def test_q72_q0_convergence():
    for kc_s, v in T2Q.items():
        conv = v["conv_q0_800_vs_200"]
        assert conv is not None and conv < 1e-4  # WKB IC error ~1/q0^2 bound


def test_q72_audit_amplitude_band():
    # labelled audit comparison vs Q71 (band stated a priori: 25%)
    ratio = T2A["0.001"]["abs_dpsi_end_Q72"] / 3.318e-07
    assert 0.75 < ratio < 1.25


# ---- Wronskian: double vs 50-digit ----

def test_q72_double_wronskian_tau40():
    assert T3D["W_drift_tau40_max"] < 1e-5
    assert T3D["W_drift_Nbseg_max"] < 1e-8


def test_q72_mpmath_wronskian_tau80():
    # the decisive audit: 50-digit drift at tau=80 must be at background-accuracy level,
    # NOT at the double-precision cancellation level (~1e3)
    for kc_s in ("0.001", "0.6606934480075964", "50.11872336272722"):
        d80 = T3M[kc_s]["drifts"]["80.0"]
        assert d80 < 1e-6, (kc_s, d80)
    assert T3M["step_halving_kc0.661"]["absdiff_vs_h0.005"] < 1e-9


def test_q72_double_tau80_cancellation_documented():
    # double precision honestly fails at tau=80 for grown modes (audit must not hide this)
    assert T3D["W_drift_tau80_max"] > 1.0


# ---- variance ----

def test_q72_variance_grid_convergence():
    s41 = T4["sqrtvar41_tau80_kc51"]
    s81 = T4["tab81_sqrtvar_tau80_kc51"]
    assert abs(s81 / s41 - 1.0) < 0.01


def test_q72_bare_variance_tau80():
    tab = T4["tab41"]
    assert tab["80.0"]["2.0"]["ratio"] > 1e5
    assert 0.05 < tab["20.0"]["2.0"]["ratio"] < 0.5
    assert tab["10.0"]["2.0"]["ratio"] < 0.1
    # cutoff independence of the grown-mode diagnostic at tau=80
    rs = [tab["80.0"][c]["ratio"] for c in ("2.0", "8.0", "32.0", "51.0")]
    assert max(rs) / min(rs) < 1.01


def test_q72_psi_min_analytic():
    expect = MPSI / math.sqrt(LPSI)
    got = T4["tab41"]["80.0"]["2.0"]["psi_min"]
    assert abs(got / expect - 1.0) < 1e-3


def test_q72_band_decomposition():
    fr = T4["band_decomp_tau80"]
    assert fr["mid_0.1_2_frac"] > 0.9
    assert fr["UV_gt2_frac"] < 0.01
    assert fr["IR_kc_lt_0.1_frac"] < 0.05


def test_q72_renormalized_not_computable():
    assert T4["renormalized_variance"] == "NOT COMPUTABLE"


# ---- finite-time occupation ----

def test_q72_nk_classification():
    assert T5["n_modes_nk_defined_tau80"] == 8
    for row in T5["finite_time_nk_all_modes"]:
        for tk in ("tau20", "tau40", "tau80"):
            e = row[tk]
            if e["omega2"] > 0:
                assert e["n_k"] is not None
            else:
                assert e["n_k"] is None  # undefined, never zero


def test_q72_asymptotic_tachyonic():
    Hs = T1["Hstar_GeV"]
    expect = -(MPSI / Hs) ** 2
    got = T5["long_subset"]["0.001"]["omega2_at_320"]
    assert got < 0 and abs(got / expect - 1.0) < 1e-3
    assert "NOT COMPUTABLE" in T5["verdict_asymptotic_beta"]


def test_q72_nk_highk_finite_time_drift():
    sub = T5["long_subset"]["50.11872336272722"]["n_table"]
    ns = [sub[t]["n_k"] for t in ("20.0", "40.0", "80.0", "160.0", "320.0")]
    assert all(n is not None and n > 0 for n in ns)
    assert all(ns[i] > ns[i + 1] for i in range(4))  # finite-time drift, no convergence


# ---- channels (explicit spinors, independent method) ----

def test_q72_massless_cross_zero():
    assert T6["max_cross_massless"] < 1e-12


def test_q72_massive_cross_analytic():
    Cd, Cu = 0.3 - 0.6j, -0.5 + 0.1j
    expect = 4 * 0.3 * 0.2 * (Cd * Cu).real
    mt = [t for t in T6["spinor_tests"] if t["case"] == "massive"][0]
    assert abs(mt["cross"] / expect - 1.0) < 1e-6


def test_q72_totals_analytic():
    for t in T6["spinor_tests"]:
        assert t["tot_rel_err"] < 1e-9


def test_q72_dalitz_analytic():
    assert abs(T6["I_D_numeric_GL"] / (1 / 48) - 1.0) < 1e-6


# ---- same-Wilson widths / EW regime ----

def test_q72_identity_sums():
    b = bench("identity_C1", 1e14)
    assert b["Sigma"] == 21.0 and b["W"] == 84.0


def test_q72_gamma2_recompute():
    b = bench("identity_C1", 1e14)
    mosc = math.sqrt(2) * MPSI
    g2 = 21.0 * VEV**2 * mosc / (16 * math.pi * 1e14**2)
    g3 = 84.0 * mosc**3 / (1536 * math.pi**3 * 1e14**2)
    assert abs(b["Gamma2"] / g2 - 1.0) < 1e-12
    assert abs(b["Gamma3"] / g3 - 1.0) < 1e-12


def test_q72_EW_four_way():
    assert sum(T7["EW_class_counts"].values()) == 36
    assert bench("identity_C1", 1e14)["EW_class"] == "UNBROKEN_ONLY"
    assert bench("identity_C1", 1e16)["EW_class"] == "AMBIGUOUS_BRANCH"
    assert T7["EW_class_counts"].get("AMBIGUOUS_BRANCH", 0) >= 10


# ---- Yukawa / flavor / EFT ----

def test_q72_yukawa_universal_fails_both():
    b = bench("identity_C1", 1e14)
    assert b["geom_ansatz_ratio"] > 1e4
    assert b["singval_pass_factor3_ansatz"] is False


def test_q72_hierarchical_ansatz_labelled():
    b = bench("hierarchical_saturating", 1e14)
    assert abs(b["geom_ansatz_ratio"] - 0.9) < 1e-9  # by construction; not a derived bound
    bt = bench("single_top", 1e14)
    assert bt["singval_pass_factor3_ansatz"] is True


def test_q72_EFT_thin_margin():
    b = bench("hierarchical_saturating", MPL)
    assert abs(b["Lambda_eff"] / (MPL / b["Cmax"]) - 1.0) < 1e-9
    ratio = b["Lambda_eff"] / b["mosc"]
    assert 2.0 < ratio < 3.0  # passes stated criteria with thin margin (documented)


# ---- thermal / bookkeeping ----

def test_q72_thermal_not_computable():
    assert T8["thermalization"]["verdict"] == "NOT COMPUTABLE"
    assert T8["gstar_anchors_with_ranges"][">=160GeV"]["gstar"] == 106.75
    assert T8["gstar_anchors_with_ranges"]["4MeV"]["gstar"] == 10.75


def test_q72_collected_baseline():
    assert T8["collected_before_Q72_tests"] == 3288


def test_q72_checks_complete():
    assert CHECKS["n"] == 30 and CHECKS["n_pass"] == 30
