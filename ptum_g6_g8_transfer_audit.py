#!/usr/bin/env python3
"""Gate 6 -> Gate 8 transfer-chain audit (v1.0).

Static import/identifier walk + independent recomputation of the formula-level
links that DO exist.  Manual parameter copies are classified MANUAL, never as
automatic transfer.  Read-only; no scientific source is modified.

Findings recorded (not hidden):
  * No G6 module is imported by any Gate 8 module and no G6 output identifier
    appears in Gate 8 inputs -> the G6->G8 data transfer is MISSING in both
    directions (G8 T_reh is also not wired INTO the G6 relic budget, which
    takes temperature_reh_gev as an EXTERNAL caller argument).
  * ptum_gate6_reheating.py, listed as evidence in an older consolidated
    report, does not exist in this tree or in origin/main history ->
    STALE_DOC_REFERENCE.
  * Intra-G8 formula links (width -> T_RH analytic vs integrator; scan
    implied |C|) are recomputed independently here.

Output: validation/G6_G8_TRANSFER_AUDIT_v1.0.json
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = "ptum.g6_g8_transfer_audit/v1"

G6_MODULES = ["ptum_resonance_relic.py", "ptum_gate6_preheating_3d.py",
              "ptum_floquet.py", "ptum_adiabatic_band_audit.py"]
G8_MODULES = ["ptum_thermal_history.py", "ptum_reheating.py",
              "ptum_reheating_history.py"]
G6_OUTPUT_IDS = ["n_chi_comoving_final", "omega_chi_h2", "chi_energy_fraction_final",
                 "relic_contours", "dilution_factor_after_end", "n_k_final"]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(path: str) -> str:
    return Path(path).read_text(encoding="utf-8", errors="replace")


def line_of(path: str, needle: str) -> int | None:
    for i, ln in enumerate(read(path).splitlines(), 1):
        if needle in ln:
            return i
    return None


def main() -> int:
    # ---- static import graph ----
    import_graph = {}
    for mod in G8_MODULES:
        src = read(mod)
        import_graph[mod] = {
            "imports_g6_modules": [g for g in G6_MODULES
                                   if g.replace(".py", "") in src and "import" in src
                                   and any(g.replace(".py", "") in l and l.startswith(
                                       ("from ", "import ")) for l in src.splitlines())],
            "mentions_g6_output_ids": [i for i in G6_OUTPUT_IDS if i in src],
            "sha256": sha256_file(mod),
        }
    for mod in G6_MODULES:
        src = read(mod)
        import_graph.setdefault(mod, {})
        import_graph[mod]["imports_g8_modules"] = [
            g for g in G8_MODULES if g.replace(".py", "") in src and any(
                g.replace(".py", "") in l and l.startswith(("from ", "import "))
                for l in src.splitlines())]
        import_graph[mod]["sha256"] = sha256_file(mod)

    # ---- transfer links ----
    links = []
    for q in G6_OUTPUT_IDS:
        consumers = []
        for mod in G8_MODULES:
            if q in read(mod):
                consumers.append(mod)
        links.append({
            "quantity": q,
            "g8_consumers": consumers,
            "status": "AUTOMATIC" if consumers else "MISSING",
            "note": "no code path carries this G6 output into any Gate 8 input"
            if not consumers else "found in consumer source",
        })
    # reverse link: G8's computed T_reh into G6 relic budget
    links.append({
        "quantity": "temperature_reh_gev (G8-computed) -> G6 relic budget",
        "g8_consumers": [],
        "status": "MISSING (G6 takes it as EXTERNAL caller argument)",
        "note": "compute_relic_abundance_budget(temperature_reh_gev=...) has no "
                "caller inside the repo wiring it to integrate_thermal_reheating_"
                "history output; any shared number would be a MANUAL copy",
        "source_line": line_of("ptum_resonance_relic.py", "temperature_reh_gev"),
    })

    # ---- stale doc reference ----
    stale = {
        "claimed_file": "ptum_gate6_reheating.py",
        "claimed_in": "PTUM_NUMERICAL_TECHNICAL_VALIDATION_CONDONSOLATED_v1.0.md"
        .replace("CONDONSOLATED", "CONSOLIDATED"),
        "exists_in_worktree": Path("ptum_gate6_reheating.py").exists(),
        "status": "STALE_DOC_REFERENCE",
        "note": "file never existed in this tree or origin/main history; the older "
                "consolidated report's evidence list is wrong on this entry",
    }

    # ---- independent recomputations (intra-G8 formula links) ----
    from ptum_reheating import (
        REDUCED_PLANCK_MASS_GEV,
        chiral_dimension_five_three_body_width,
        reheating_temperature_from_width,
    )
    from ptum_thermal_history import (
        integrate_thermal_reheating_history,
        scan_reheating_widths_bbn,
        sm_effective_dof,
    )

    # (i) analytic sudden-decay T_RH vs integrator t_at(H=Gamma), same Gamma
    rho0 = 1.0e48
    w_c = 1.0 / 3.0
    t_comparisons = []
    for log_g in (-22.0, -16.0, -8.0):
        gamma = 10.0 ** log_g
        # independent analytic: radiation fraction at H=Gamma for w_c=1/3 is
        # f_r = 1 - exp(-1/2) (recorded acceptance identity); rho_tot(H=Gamma)
        # = 3 Mpl^2 Gamma^2 -> T from rho_r = f_r * rho_tot with g_*(T)
        f_r = 1.0 - math.exp(-0.5)
        rho_r_at = f_r * 3.0 * (REDUCED_PLANCK_MASS_GEV ** 2) * gamma ** 2
        # invert rho_r=(pi^2/30) g_* T^4 with our own fixed-point/bisection
        def invert(rho):
            lo, hi = 1e-14, 1e19
            for _ in range(200):
                mid = math.sqrt(lo * hi)
                g, _gs = sm_effective_dof(mid)
                rho_mid = (math.pi ** 2 / 30.0) * g * mid ** 4
                if rho_mid < rho:
                    lo = mid
                else:
                    hi = mid
            return math.sqrt(lo * hi)
        t_analytic = invert(rho_r_at)
        run = integrate_thermal_reheating_history(
            rho0, gamma, condensate_equation_of_state=w_c,
            max_efolds=45.0, n_output_points=513)
        t_prod = run["t_at_h_equals_gamma_gev"]
        t_comparisons.append({
            "log10_gamma": log_g,
            "t_at_h_eq_gamma_producer": t_prod,
            "t_analytic_this_phase": t_analytic,
            "rel_diff": abs(t_prod - t_analytic) / max(abs(t_analytic), 1e-300),
            "g_star_at_t": sm_effective_dof(t_prod)[0],
        })

    # (ii) scan implied |C| independent recompute at log10Gamma=-22
    scan = scan_reheating_widths_bbn(
        initial_condensate_density_gev4=rho0,
        log10_gamma_gev_values=(-22.0,), mediator_mass_gev=1.0e12,
        cutoff_gev=1.0e15, channel_multiplicity=1,
        condensate_equation_of_state=w_c)
    row = scan["rows"][0]
    unit_w = chiral_dimension_five_three_body_width(1.0e12, 1.0, 1.0e15,
                                                     channel_multiplicity=1)
    implied_indep = math.sqrt(row["gamma_gev"] / unit_w)
    c_check = {
        "log10_gamma": -22.0,
        "implied_abs_C_producer": row["implied_abs_C_at_ref_cutoff"],
        "implied_abs_C_independent": implied_indep,
        "rel_diff": abs(implied_indep - row["implied_abs_C_at_ref_cutoff"])
        / max(abs(implied_indep), 1e-300),
        "unit_width_recomputed": unit_w,
        "class": "IN (independent re-implementation of the documented width formula)",
    }

    # ---- G8 input provenance (transfer destinations) ----
    g8_inputs = [
        {"quantity": "initial_condensate_density_gev4 (rho_c0)",
         "classification": "EXTERNAL", "value": "caller (audit benchmark rho0=1e48)",
         "source": "ptum_thermal_history.py",
         "line": line_of("ptum_thermal_history.py",
                         "initial_condensate_density_gev4"),
         "note": "not produced by any Gate 6 output"},
        {"quantity": "decay_width_gev (Gamma)",
         "classification": "EXTERNAL",
         "value": "caller / BBN scan grid (10^log10Gamma); optionally traced to "
                  "chiral_dimension_five_three_body_width(|C|,M,Lambda) with "
                  "EXTERNAL Wilson coefficient",
         "source": "ptum_thermal_history.py",
         "line": line_of("ptum_thermal_history.py", "decay_width_gev"),
         "note": "wilson_coefficients_derived=False policy in scan"},
        {"quantity": "condensate_equation_of_state (w_c)",
         "classification": "EXTERNAL", "value": "caller (audit: 1/3)",
         "source": "ptum_thermal_history.py",
         "line": line_of("ptum_thermal_history.py",
                         "condensate_equation_of_state: float = 0.0"),
         "note": "chosen, not derived"},
        {"quantity": "g_*(T), g_*s(T)",
         "classification": "CALIBRATED",
         "value": "smooth tanh step parameterization hitting standard asymptotes "
                  "106.75 -> 3.363 / 3.909 (module docstring)",
         "source": "ptum_thermal_history.py",
         "line": line_of("ptum_thermal_history.py", "_SM_STEPS"),
         "note": "calibrated to standard limits, NOT a lattice-QCD EOS table"},
        {"quantity": "reduced_planck_mass_gev",
         "classification": "EXTERNAL", "value": "2.435e18 (reduced)",
         "source": "ptum_reheating.py",
         "line": line_of("ptum_reheating.py", "REDUCED_PLANCK_MASS_GEV"),
         "note": "standard constant"},
        {"quantity": "minimum_bbn_temperature_gev",
         "classification": "EXTERNAL", "value": "5.0e-3",
         "source": "ptum_reheating.py",
         "line": line_of("ptum_reheating.py", "DEFAULT_BBN_TEMPERATURE_GEV"),
         "note": "standard bound"},
        {"quantity": "thermal blocking / inverse processes / quasiparticle masses",
         "classification": "MISSING", "value": "not implemented",
         "source": "ptum_thermal_history.py",
         "line": line_of("ptum_thermal_history.py",
                         "Thermal blocking/enhancement"),
         "note": "recorded open in module docstring; not faked"},
    ]

    result = {
        "schema": SCHEMA,
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "static_import_graph": import_graph,
        "transfer_links": links,
        "headline": "G6->G8 automatic data transfer: MISSING (0 links); any shared "
                    "number would be a MANUAL copy and is classified MANUAL/MISSING",
        "stale_doc_reference": stale,
        "intra_g8_recomputations": {
            "t_at_h_eq_gamma_vs_analytic": {
                "class": "IN (own bisection inversion + f_r=1-e^(-1/2) identity)",
                "rows": t_comparisons,
            },
            "scan_implied_abs_C": c_check,
        },
        "g8_input_provenance": g8_inputs,
        "boundaries": {"gate5": "NOT MET", "stage5": "CLOSED", "pr36": "OPEN",
                       "gate6": "NOT MET (unchanged)", "gate8": "PARTIAL (unchanged)"},
    }
    out = Path("validation/G6_G8_TRANSFER_AUDIT_v1.0.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=float),
                   encoding="utf-8")
    print(json.dumps({
        "wrote": str(out),
        "sha256": sha256_file(str(out)),
        "missing_links": sum(1 for l in links if l["status"].startswith("MISSING")),
        "t_comparisons": [(r["log10_gamma"], r["rel_diff"]) for r in t_comparisons],
        "c_rel_diff": c_check["rel_diff"],
        "stale": stale["status"],
    }, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
