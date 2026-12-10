import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import ptum_covariant_connection_check as cc  # noqa: E402
import ptum_table3_asymptotic_check as t3  # noqa: E402


def test_clifford_algebra():
    assert cc.clifford_residual() < 1e-14


def test_spin_connection_sign_minus_quarter():
    r = cc.run_spin_connection()
    assert r["scale_min"] > 0.1
    assert r["asym_max"] < 1e-10
    assert r["minus_max"] < 1e-9
    assert r["plus_min"] > 0.1
    assert r["herm_max"] < 1e-12


def test_su2_structure_constants_are_levi_civita():
    eps = np.zeros((3, 3, 3))
    eps[0, 1, 2] = eps[1, 2, 0] = eps[2, 0, 1] = 1.0
    eps[0, 2, 1] = eps[2, 1, 0] = eps[1, 0, 2] = -1.0
    f = cc.structure_constants(cc.su2_generators())
    assert np.abs(f - eps).max() < 1e-12


def test_su3_standard_structure_constants():
    f = cc.structure_constants(cc.gell_mann_generators())
    assert abs(f[0, 1, 2] - 1.0) < 1e-12
    assert abs(f[0, 3, 6] - 0.5) < 1e-12
    assert abs(f[3, 4, 7] - np.sqrt(3.0) / 2.0) < 1e-12


def test_field_strength_sign_and_negative_control():
    for t in (cc.su2_generators(), cc.gell_mann_generators()):
        f = cc.structure_constants(t)
        assert cc.field_strength_residual(t, f, 0.65, 1.0) < 1e-12
        assert cc.field_strength_residual(t, f, 0.65, -1.0) > 1e-3


def test_table3_close_to_but_not_exactly_the_formula():
    rows = t3.compare()
    assert max(abs(d) for *_, d in rows) < 0.03
    assert max(abs(d) for *_, d in rows) > 0.005
    assert 13.9 < t3.all_nu_phase_deg() < 14.2
