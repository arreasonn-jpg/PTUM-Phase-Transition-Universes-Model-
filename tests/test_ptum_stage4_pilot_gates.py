"""Unit tests for the Stage-4 pilot gate functions (design §5, pure logic).

These pin the *gate arithmetic* declared in ``ptum_stage4_pilot`` before any
pilot value existed: G-A1 (finest-two-rung step + monotone decrease), G-A2
(endpoint volume change), G-D1 (worst-case dual-area band and its G-A1
coupling), G-T1 (window vs seed spread flag) and G-S1 (sample stats with the
n = 3 t-interval). No simulation is involved; failures here would mean the
acceptance arithmetic itself drifted.
"""

from __future__ import annotations

import math

import numpy as np

from ptum_stage4_pilot import (
    GATE_A1_MAX_REL,
    GATE_A2_MAX_REL,
    GATE_D1_MAX_REL,
    T95_DF2,
    apply_phase_validity_rules,
    dual_band,
    finest_two_rung_gate,
    run_label,
    sample_stats,
    volume_gate,
    window_unstable_flag,
)


def test_g_a1_pass_requires_finest_step_and_monotone_decrease() -> None:
    result = finest_two_rung_gate([1.0, 1.05, 1.08])
    assert result["evaluable"] is True
    assert math.isclose(result["step_coarse"], 0.05, rel_tol=1e-12)
    assert math.isclose(result["step_finest"], 0.03 / 1.05, rel_tol=1e-12)
    assert result["steps_decrease_toward_fine"] is True
    assert result["pass"] is True
    assert result["reason"] is None


def test_g_a1_fails_when_finest_step_exceeds_threshold() -> None:
    result = finest_two_rung_gate([1.0, 1.02, 1.40])
    assert result["evaluable"] is True
    assert result["step_finest"] > GATE_A1_MAX_REL
    assert result["pass"] is False
    assert result["reason"] == "finest_step_above_15pct"


def test_g_a1_fails_when_steps_do_not_decrease_toward_fine() -> None:
    # finest step (8.9 %) is inside the band but the ladder gets WORSE
    # toward fine (coarse step 1 %) — design §5 requires both.
    result = finest_two_rung_gate([1.0, 1.01, 1.10])
    assert result["evaluable"] is True
    assert result["step_finest"] <= GATE_A1_MAX_REL
    assert result["steps_decrease_toward_fine"] is False
    assert result["pass"] is False
    assert result["reason"] == "steps_not_decreasing_toward_fine"


def test_g_a1_not_evaluable_when_any_rung_missing() -> None:
    for values in ([None, 1.0, 1.1], [1.0, None, 1.1], [1.0, 1.1, None]):
        result = finest_two_rung_gate(list(values))
        assert result["evaluable"] is False
        assert result["pass"] is False
        assert result["reason"] == "not_evaluable_missing_rung"


def test_g_a2_gates_only_the_endpoint_but_reports_the_intermediate() -> None:
    ok = volume_gate(2.0, 2.2, value_l12=2.1)
    assert ok["evaluable"] is True
    assert math.isclose(ok["rel_L8_L16"], 0.1, rel_tol=1e-12)
    assert math.isclose(ok["rel_L8_L12"], 0.05, rel_tol=1e-12)
    assert math.isclose(ok["rel_L12_L16"], (2.2 - 2.1) / 2.1, rel_tol=1e-12)
    assert ok["pass"] is True

    bad = volume_gate(2.0, 2.5, value_l12=2.1)
    assert bad["pass"] is False
    assert bad["reason"] == "endpoint_above_15pct"
    assert GATE_A2_MAX_REL == 0.15

    missing = volume_gate(None, 2.5)
    assert missing["evaluable"] is False
    assert missing["reason"] == "not_evaluable_missing_endpoint"


def test_g_d1_band_is_worst_case_and_blocks_above_threshold() -> None:
    ok = dual_band([0.05, 0.09, None])
    assert ok["band"] == 0.09
    assert ok["n"] == 2
    assert ok["pass"] is True

    bad = dual_band([0.05, GATE_D1_MAX_REL + 0.01])
    assert bad["pass"] is False
    assert bad["reason"] == "band_above_10pct"

    empty = dual_band([None, None])
    assert empty["band"] is None
    assert empty["pass"] is False
    assert empty["reason"] == "not_evaluable_no_valid_run_window"


def test_g_t1_window_unstable_flag_is_twice_the_seed_spread() -> None:
    assert window_unstable_flag(0.30, 0.10) is True
    assert window_unstable_flag(0.20, 0.10) is False  # strictly greater
    assert window_unstable_flag(None, 0.10) is None
    assert window_unstable_flag(0.30, None) is None


def test_g_s1_sample_stats_use_sample_std_and_t_interval() -> None:
    stats = sample_stats([1.0, 2.0, 3.0])
    assert stats["n"] == 3
    assert stats["mean"] == 2.0
    assert math.isclose(stats["sample_std"], 1.0, rel_tol=1e-12)  # ddof=1
    expected_half = T95_DF2 * 1.0 / math.sqrt(3)
    assert math.isclose(stats["ci95_half"], expected_half, rel_tol=1e-12)

    single = sample_stats([5.0])
    assert single["n"] == 1
    assert single["sample_std"] is None
    assert single["ci95_half"] is None

    none = sample_stats([])
    assert none["n"] == 0
    assert none["mean"] is None


def test_run_label_format_is_stable_for_records_and_archives() -> None:
    assert run_label(11, "res_N48") == "s11_res_N48"
    assert run_label(13, "vol_L12N24") == "s13_vol_L12N24"


def _window(frame_indices: list[int]) -> dict:
    return {
        "validity": "valid",
        "validity_reason": None,
        "xi_geom_validity": "valid",
        "frame_indices": frame_indices,
        "C_wall_mean": 4.2,
        "C_wall_std": 0.1,
        "xi_geom_mean": 0.02,
        "xi_geom_std": 0.001,
        "area_coarea_mean": 0.1,
        "area_link_mean": 0.3,
        "dual_area_rel_diff": 2.0,
        "k_peak_mean": 1.0,
        "xi_spec_mean": 6.28,
        "box_locked_spectral_frac": 1.0,
        "box_locked_curvature_frac": 0.0,
    }


def _record(label: str, tau_form: float) -> dict:
    return {
        "label": label,
        "summary": {
            "quench": {"tau_c": 5.758},
            "formation": {"formation_tau": tau_form},
        },
    }


def test_phase_rule_nulls_tau_form_windows_on_formation_misfire() -> None:
    tau = np.arange(0.0, 20.0 + 1e-9, 0.25)
    # frame indices covering the whole grid (tau_form misfire -> W_form and
    # W_coarse would otherwise read pre-formation frames as network data)
    everything = list(range(tau.size))
    measurements = {
        "s11_x": {
            "series": {"tau": tau.tolist()},
            "windows": {
                "Formation": _window(everything),
                "Early coarsening": _window(everything),
                "Late coarsening": _window(everything),
                "Final": _window(everything),
            },
        }
    }
    apply_phase_validity_rules(measurements, [_record("s11_x", tau_form=0.25)])

    windows = measurements["s11_x"]["windows"]
    for name in ("Early coarsening", "Late coarsening"):
        assert windows[name]["validity"] == "null"
        assert windows[name]["validity_reason"] == "formation_rule_misfire"
        # aggregates cleared — no gate may read a number from a null window
        assert windows[name]["C_wall_mean"] is None
        assert windows[name]["xi_geom_mean"] is None
        assert windows[name]["dual_area_rel_diff"] is None
        # diagnostics preserved
        assert windows[name]["box_locked_spectral_frac"] == 1.0
    # tau_c-derived windows untouched by the misfire rule
    assert windows["Formation"]["validity"] == "valid"
    assert windows["Formation"]["C_wall_mean"] == 4.2
    assert windows["Final"]["validity"] == "valid"


def test_phase_rule_nulls_windows_that_end_before_the_quench() -> None:
    tau = np.arange(0.0, 20.0 + 1e-9, 0.25)
    pre_quench = [i for i in range(tau.size) if tau[i] < 5.758]
    measurements = {
        "s11_y": {
            "series": {"tau": tau.tolist()},
            "windows": {
                "Formation": _window(pre_quench),
                "Early coarsening": _window(list(range(tau.size))),
                "Late coarsening": _window([]),
                "Final": _window(list(range(tau.size))),
            },
        }
    }
    # healthy tau_form (no misfire) but a window ending before tau_c
    apply_phase_validity_rules(measurements, [_record("s11_y", tau_form=12.5)])

    windows = measurements["s11_y"]["windows"]
    assert windows["Formation"]["validity"] == "null"
    assert windows["Formation"]["validity_reason"] == "window_precedes_quench"
    assert windows["Formation"]["C_wall_mean"] is None
    assert windows["Early coarsening"]["validity"] == "valid"
    assert windows["Final"]["validity"] == "valid"
