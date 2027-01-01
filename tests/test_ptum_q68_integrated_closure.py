"""Q68 integrated physical closure - regression tests (new in Q68 only).

Imports the Q68 engine (validation/v2.7.37.../code) without running main().
Kept fast: single-row background + MS spectra at lambda=0.1.
"""
import importlib.util, math, os, sys
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ENG = os.path.join(ROOT, "validation", "v2.7.37_q68_integrated_physical_closure",
                   "code", "ptum_q68_engine.py")
spec = importlib.util.spec_from_file_location("ptum_q68_engine", ENG)
e = importlib.util.module_from_spec(spec)
spec.loader.exec_module(e)


def test_threshold_endpoint_coincidence_only_lambda002():
    r02 = e.bg_row(0.020)
    assert r02["ok"] and abs(r02["rel_xend_xc"]) < 3e-3
    assert abs(r02["N_after_cross"]) < 1e-3  # threshold == endpoint (tuned alpha)
    r05 = e.bg_row(5.000)
    assert r05["N_after_cross"] > 1.0  # threshold crossed ~2.35 efolds before end


def test_ms_tilt_and_amplitude_lambda01():
    bg = e.BG(0.1)
    o = e.spectra(0.1, bg, order=2, q0=200.0, nk=25)
    assert abs(o["ns_pivot"] - o["ns_HF"]) < 3e-3
    assert o["r_pivot"] < 0.036
    assert abs(o["PR_pivot"] / e.AS_OBS - 1) < 0.2


def test_deltaN_coefficient():
    f = (7 / 8) * (4 / 11) ** (4 / 3)
    per_rad = f / (1 + f * 3.046)
    assert abs(per_rad - 0.13424) < 1e-4
    assert abs((1 / 3.046) / per_rad - 2.446) < 0.01


def test_cw_ratio_small():
    r = e.bg_row(0.020)
    me2 = e.MPSI**2 * (r["x_star"]**2 / e.XC**2 - 1)
    vcw = me2**2 / (64 * math.pi**2) * (math.log(me2 / e.ETH**2) - 1.5)
    ratio = abs(vcw) / (r["V0_As_GeV4"] * e.plateau(r["x_star"], 0.020))
    assert ratio < 1e-8
