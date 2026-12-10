"""Needs sympy, which is NOT in requirements-ci.txt; skipped (not failed) when absent."""
import pytest

sp = pytest.importorskip("sympy")

import ptum_hilbert_tensor_check as m  # noqa: E402


def test_gauge_and_higgs_hilbert_tensor_match_variation():
    assert all(r == 0 for r in m.mismatches())


def test_wrong_trace_coefficient_is_detected():
    assert any(r != 0 for r in m.mismatches(sp.Rational(1, 2)))
