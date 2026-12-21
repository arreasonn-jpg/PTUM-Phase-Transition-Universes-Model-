"""Adım-5 large-volume runner — structural tests (no simulation).

Pins the design-2026-12-20 declarations: ladder keys exist in the matrix,
reused rungs carry the Adım-3 labels (protocol continuity), and the gate
thresholds are the SAME frozen constants as Adım-3 (single source).
"""

from __future__ import annotations

from ptum_stage4_largevol_pilot import (
    REUSED_KEYS,
    RES_LADDER,
    RUNGS_LARGE,
    VOL_LADDER,
)
from ptum_stage4_pilot import (
    GATE_A1_MAX_REL,
    GATE_A2_MAX_REL,
    GATE_D1_MAX_REL,
    GATE_X1_MAX_REL,
    run_label,
)


def test_ladders_are_subsets_of_the_matrix() -> None:
    keys = {r["key"] for r in RUNGS_LARGE}
    assert set(RES_LADDER) <= keys
    assert set(VOL_LADDER) <= keys
    assert set(REUSED_KEYS) <= keys


def test_ladder_shapes_match_the_design() -> None:
    # resolution: three rungs, shared coarsest = vol_L16N32 (design §1)
    assert RES_LADDER == ("vol_L16N32", "res_L16N48", "res_L16N64")
    # volume: L12 -> L16 -> L24, endpoint gated L12->L24 (design §2)
    assert VOL_LADDER == ("vol_L12N24", "vol_L16N32", "vol_L24N48")
    by_key = {r["key"]: r for r in RUNGS_LARGE}
    assert by_key["vol_L12N24"]["L"] == 12.0
    assert by_key["vol_L24N48"]["L"] == 24.0
    assert by_key["res_L16N64"]["N"] == 64


def test_reused_rungs_keep_adim3_labels() -> None:
    """Reuse works only if the labels match Adım-3's archives exactly."""
    for seed in (11, 12, 13):
        for key in REUSED_KEYS:
            label = run_label(seed, key)
            assert label.startswith(f"s{seed}_{key}")


def test_gate_thresholds_are_the_frozen_adim3_constants() -> None:
    assert GATE_A1_MAX_REL == 0.15
    assert GATE_A2_MAX_REL == 0.15
    assert GATE_X1_MAX_REL == 0.15
    assert GATE_D1_MAX_REL == 0.10


def test_matrix_excludes_L8_and_keeps_fixed_dx_volume_arm() -> None:
    """User decisions: L=8 never scaling evidence; volume arm at fixed
    physical dx with N and L growing together."""
    assert all(r["L"] >= 12.0 for r in RUNGS_LARGE)
    volume = [r for r in RUNGS_LARGE if r["arm"].startswith("volume")]
    dx_values = {r["L"] / r["N"] for r in volume}
    assert dx_values == {0.5}
    ns = sorted(r["N"] for r in volume)
    assert ns == sorted(set(ns))  # strictly growing N
