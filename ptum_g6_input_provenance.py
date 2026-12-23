#!/usr/bin/env python3
"""Gate 6 input provenance walk (v1.0).

Classifies every load-bearing Gate 6 input as DERIVED / CALIBRATED / EXTERNAL /
MISSING with source file + line + sha256.  Read-only over sources; no scientific
code is modified.  Raw gaps (k_min sweep, raw run logs, regeneration binding)
are recorded explicitly, never hidden.

Output: validation/G6_INPUT_PROVENANCE_v1.0.json
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "ptum.g6_input_provenance/v1"

SOURCES = [
    "ptum_resonance_relic.py",
    "ptum_floquet.py",
    "ptum_gate6_preheating_3d.py",
    "ptum_adiabatic_band_audit.py",
    "ptum_adiabatic_stress.py",
    "tests/test_ptum_resonance_relic.py",
    "tests/test_ptum_gate6_preheating_3d.py",
    "PTUM_10_OF_10_ACCEPTANCE.md",
]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_line(path: str, needle: str) -> int | None:
    for i, line in enumerate(Path(path).read_text(encoding="utf-8",
                                                   errors="replace").splitlines(), 1):
        if needle in line:
            return i
    return None


def entry(*, quantity: str, classification: str, value_or_choice: str,
          source: str, line_needle: str, derivation: str,
          shared_dependencies: list[str], missing: str | None = None) -> dict:
    line = find_line(source, line_needle)
    return {
        "quantity": quantity,
        "classification": classification,  # DERIVED | CALIBRATED | EXTERNAL | MISSING
        "value_or_choice": value_or_choice,
        "source_file": source,
        "source_line": line,
        "source_sha256": sha256_file(source) if Path(source).exists() else None,
        "derivation": derivation,
        "shared_dependencies": shared_dependencies,
        "missing": missing,
    }


def build() -> dict:
    # --- acceptance-quoted facts (line numbers resolved at runtime) ---
    acc = "PTUM_10_OF_10_ACCEPTANCE.md"
    acc_g6 = find_line(acc, "6. Resonance and relic abundance")

    inputs = [
        entry(
            quantity="g_dm (dimensionless DM门户 coupling)",
            classification="EXTERNAL",
            value_or_choice="caller kwarg of run_backreacting_resonance (tests use 0.0, 0.2, 4.0)",
            source="ptum_resonance_relic.py", line_needle="g_dm: float",
            derivation="NOT derived from the PTUM fundamental action anywhere in the repo; "
                       "acceptance states 'g_dm and m_chi are declared parameters, not derived "
                       "from the fundamental action'.",
            shared_dependencies=["caller-selected", "floquet q = -g_dm phi_amp^2/2"],
        ),
        entry(
            quantity="m_chi (DM mass / omega_res)",
            classification="EXTERNAL",
            value_or_choice="caller kwarg m_chi_over_omega (tests use 0.0, 0.1, 0.5)",
            source="ptum_resonance_relic.py", line_needle="m_chi_over_omega: float",
            derivation="Declared parameter; no derivation from the action; no calibration "
                       "record in-repo.",
            shared_dependencies=["caller-selected"],
        ),
        entry(
            quantity="N_k (momentum-grid size)",
            classification="EXTERNAL",
            value_or_choice="len(k_over_omega); tests/convergence use 16, 24, 32, 64",
            source="ptum_resonance_relic.py", line_needle="k_over_omega: Iterable[float]",
            derivation="Numerical-resolution choice by the caller. Convergence vs N_k IS "
                       "test-pinned (resonance_grid_convergence, finest-pair diff < 1e-3).",
            shared_dependencies=["k window [k_min,k_max]", "trapz weights"],
        ),
        entry(
            quantity="k_min (IR edge of the backreacting resonance grid)",
            classification="EXTERNAL",
            value_or_choice="caller grid start; tests fix k_min/omega = 0.05",
            source="tests/test_ptum_resonance_relic.py", line_needle="np.linspace(0.05, 2.0",
            derivation="Fixed choice; NO IR sweep of the backreacting resonance grid is "
                       "recorded (acceptance G6 row). The free squeezed-state oracle compares "
                       "IR/UV band extensions, but only for the free-field control, not the "
                       "backreacting grid.",
            shared_dependencies=["k window", "n_chi = sum w_k k^2 n_k over the window"],
            missing="k_min sweep of the BACKREACTING grid (this phase adds one; see "
                    "G6_INDEPENDENT_VALIDATION_v1.0.json)",
        ),
        entry(
            quantity="k_max (UV edge / cutoff)",
            classification="EXTERNAL",
            value_or_choice="caller grid end; tests fix k_max/omega = 2.0",
            source="tests/test_ptum_resonance_relic.py", line_needle="np.linspace(0.05, 2.0",
            derivation="Fixed choice. UV k_max sweep is audit-recorded but NOT test-pinned "
                       "(acceptance G6 row); policy uv_cutoff_continuum_claimed=False.",
            shared_dependencies=["k window", "trapz weights"],
            missing="test-pinned k_max sweep (this phase adds one; see "
                    "G6_INDEPENDENT_VALIDATION_v1.0.json)",
        ),
        entry(
            quantity="chi initial state (vacuum/adiabatic choice)",
            classification="DERIVED",
            value_or_choice="_initial_adiabatic_chi(k, a=1, H0, m_eff^2, dm_eff^2/dt)",
            source="ptum_resonance_relic.py", line_needle="def _initial_adiabatic_chi",
            derivation="First-order adiabatic mode initialization from the documented "
                       "formula (given k, H0, m_eff^2 and its time derivative); deterministic, "
                       "no RNG seed in this path.",
            shared_dependencies=["m_eff^2 = m_chi^2 + 2 g_dm Phi_res^2",
                                 "H0 from rho_phi0 with reduced Planck scale"],
        ),
        entry(
            quantity="Phi_res initial conditions (phi0, phidot0)",
            classification="EXTERNAL",
            value_or_choice="caller kwargs phi_amp_over_omega, phi_dot0_over_omega2 (default 0)",
            source="ptum_resonance_relic.py", line_needle="phi_dot0_over_omega2: float = 0.0",
            derivation="Chosen initial condensate amplitude; not computed from a preceding "
                       "inflationary stage inside this module.",
            shared_dependencies=["caller-selected"],
        ),
        entry(
            quantity="Wronskian diagnostic",
            classification="DERIVED",
            value_or_choice="max_wronskian_error (in-run, x x*' - x' x per mode, line ~196)",
            source="ptum_resonance_relic.py", line_needle="wronskian = x * np.conjugate(x_dot)",
            derivation="Computed inside the producer ODE RHS from the integrated modes; "
                       "SAME_IMPL diagnostic (not an external reference).",
            shared_dependencies=["producer ODE states", "solve_ivp trajectory"],
        ),
        entry(
            quantity="Hartree mean-field backreaction + energy transfer",
            classification="DERIVED",
            value_or_choice="include_backreaction flag; coupled Phi_res RHS; policy "
                            "hartree_mean_field_only=True, rescattering_included=False",
            source="ptum_resonance_relic.py", line_needle="include_backreaction: bool = True",
            derivation="Implementation choice: mean-field Hartree coupling of chi variances "
                       "into the Phi_res equation; no quantum nonlinear scattering beyond "
                       "Hartree (acceptance).",
            shared_dependencies=["chi_variance_ren feeds back on m_eff^2",
                                 "energy exchange between rho_phi and rho_chi_ren"],
        ),
        entry(
            quantity="n_chi (comoving number density) and momentum integral",
            classification="DERIVED",
            value_or_choice="phase_pref = coupling_mode_norm/(2 pi^2); "
                            "n_chi = phase_pref * sum_k w_k k^2 n_k (line ~260)",
            source="ptum_resonance_relic.py", line_needle="phase_pref = float(coupling_mode_norm)",
            derivation="Trapezoidal momentum sum over the finite band with the canonical "
                       "phase-space factor (coupling_mode_norm=1.0 is exact canonical QFT; "
                       "any other value is an EXTERNAL rescaling).",
            shared_dependencies=["_trapz_weights(k)", "finite band [k_min,k_max]",
                                 "occupation n_k from adiabatic-subtracted modes"],
        ),
        entry(
            quantity="coupling_mode_norm (phase-space factor scale)",
            classification="EXTERNAL",
            value_or_choice="default 1.0 (= exact canonical QFT); tests use 0.1 in places",
            source="ptum_resonance_relic.py", line_needle="coupling_mode_norm: float = 1.0",
            derivation="Explicit rescaling knob; not derived. Any run with !=1.0 changes the "
                       "normalization of n_chi and rho_chi by construction.",
            shared_dependencies=["phase_pref"],
        ),
        entry(
            quantity="relic bookkeeping Omega_chi h^2",
            classification="DERIVED",
            value_or_choice="compute_relic_abundance_budget: a^3 n_chi -> Omega_chi h^2 via "
                            "entropy budget; dilution_factor_after_end <= 1 enforced",
            source="ptum_resonance_relic.py", line_needle="Conditional entropy-budget conversion",
            derivation="Bookkeeping formula (policy: parameterized_bookkeeping_only=True, "
                       "ptum_relic_abundance_claimed=False) driven by EXTERNAL inputs: "
                       "m_chi_gev, temperature_reh_gev, dilution_factor_after_end, plus "
                       "observational constants RHO_CRIT_OVER_H2_TODAY_GEV4=8.098e-47 and "
                       "OMEGA_CDM_H2_REFERENCE=0.120 (EXTERNAL).",
            shared_dependencies=["entropy_density_at_t_reh (standard s(T) formula)",
                                 "observational rho_crit/h^2", "EXTERNAL T_reh and dilution"],
        ),
        entry(
            quantity="thermalization / entropy dilution after resonance",
            classification="EXTERNAL",
            value_or_choice="dilution_factor_after_end (caller, must be <= 1)",
            source="ptum_resonance_relic.py", line_needle="dilution_factor_after_end",
            derivation="ASSUMED input: thermalization_derived=False in policy; no "
                       "thermalization calculation exists in-repo.",
            shared_dependencies=["relic budget"],
            missing="thermalization/entropy-dilution derivation (recorded open, not faked)",
        ),
        entry(
            quantity="raw run logs / regeneration parameters for G6 audit numbers",
            classification="MISSING",
            value_or_choice="none bound in-repo",
            source="PTUM_10_OF_10_ACCEPTANCE.md", line_needle="not connected to raw run logs",
            derivation="Acceptance itself records: audit numbers are SHA-bound to module "
                       "bytes but NOT connected to raw run logs or regeneration parameters.",
            shared_dependencies=[],
            missing="G6 raw logs + regeneration binding (this phase writes raw outputs for "
                    "its own runs under validation/g6_g8_chain/, but does not retro-bind "
                    "the 2026-12-10 audit numbers)",
        ),
        entry(
            quantity="k_max UV sweep (test-pinned)",
            classification="MISSING",
            value_or_choice="audit-recorded only",
            source="PTUM_10_OF_10_ACCEPTANCE.md", line_needle="sweep is audit-recorded but not test-pinned",
            derivation="Not test-pinned at task start.",
            shared_dependencies=["k window"],
            missing="test pinning (addressed this phase for the baseline config)",
        ),
        entry(
            quantity="k_min IR sweep of backreacting grid",
            classification="MISSING",
            value_or_choice="none recorded",
            source="PTUM_10_OF_10_ACCEPTANCE.md", line_needle="sweep of the backreacting resonance grid is recorded",
            derivation="Not recorded at task start.",
            shared_dependencies=["k window"],
            missing="IR sweep (addressed this phase for the baseline config)",
        ),
        entry(
            quantity="Gate6 -> Gate8 output connection",
            classification="MISSING",
            value_or_choice="none: ptum_thermal_history/ptum_reheating import no G6 module",
            source="ptum_thermal_history.py", line_needle="from ptum_reheating import",
            derivation="Static import walk (also recorded in G6_G8_TRANSFER_AUDIT_v1.0.json).",
            shared_dependencies=[],
            missing="automated transfer of any G6 quantity into Gate 8 initial conditions",
        ),
    ]

    # constants block (observational / standard, EXTERNAL)
    constants = {
        "RHO_CRIT_OVER_H2_TODAY_GEV4": {
            "value": 8.098e-47,
            "classification": "EXTERNAL",
            "source": "ptum_resonance_relic.py",
            "line": find_line("ptum_resonance_relic.py", "RHO_CRIT_OVER_H2_TODAY_GEV4"),
            "note": "modern cosmology observational input",
        },
        "OMEGA_CDM_H2_REFERENCE": {
            "value": 0.120,
            "classification": "EXTERNAL",
            "source": "ptum_resonance_relic.py",
            "line": find_line("ptum_resonance_relic.py", "OMEGA_CDM_H2_REFERENCE"),
            "note": "observational reference only (code comment)",
        },
    }

    counts = {}
    for it in inputs:
        counts[it["classification"]] = counts.get(it["classification"], 0) + 1

    return {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "gate": 6,
        "sources": {s: sha256_file(s) for s in SOURCES if Path(s).exists()},
        "acceptance_g6_line": acc_g6,
        "inputs": inputs,
        "constants": constants,
        "classification_counts": counts,
        "raw_gap_statement": (
            "k_min: no IR sweep existed for the backreacting grid; k_max sweep not "
            "test-pinned; no raw run logs/regeneration binding for the 2026-12-10 audit "
            "numbers; thermalization dilution is an assumed external factor. All recorded "
            "as MISSING/EXTERNAL above — none hidden, none invented."
        ),
        "boundaries": {
            "gate5": "NOT MET (unchanged)",
            "stage5": "CLOSED (unchanged)",
            "pr36": "OPEN, no merge",
            "gate6_status_at_start": "NOT MET (acceptance row 6)",
        },
    }


def main() -> int:
    out = Path("validation/G6_INPUT_PROVENANCE_v1.0.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    result = build()
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "wrote": str(out),
        "sha256": sha256_file(str(out)),
        "counts": result["classification_counts"],
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
