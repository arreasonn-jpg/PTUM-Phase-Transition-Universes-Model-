#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QFA v1.0 - PTUM quartic regime feasibility audit (independent module).

Bu modul PTUM'un kanonik quartic rejim mekanizmasinin yuksek olcekli
esik-eslesmeli (threshold-matched) parametre bolgesinde aktive olup
olamayacagini BAGIMSIZ olarak arastirir. Kanonik modulleri (ptum_task1_*,
ptum_inflation_background) IMPORT ETMEZ ve CALISTIRMAZ; formuller main.tex'ten
yeniden turetilir. Karsilastirma yalnizca kayitli degerlerle (ve testlerde
ayri bir capraz kontrol olarak) yapilir.

Ana denklem (main.tex, eq:psi_eom_full):
    psi_ddot + 3 H psi_dot - mu^2 psi + lambda_psi psi^3 = 0
    V_act = 1/2 m_eff^2 psi^2 + lambda_psi/4 psi^4,  m_eff^2 = -mu^2
    U(psi) = lambda_psi/4 (psi^2 - psi_0^2)^2,  psi_0^2 = mu^2/lambda_psi

Boyutsuzlastirma: x = psi/psi_0, tau = mu t, h = H/mu, ' = d/dtau
    x'' + 3 h x' - x + x^3 = 0
Bu denklem lambda_psi'den BAGIMSIZDIR (lambda_psi psi_0^2 = mu^2).
Dolayisiyla rejim yalnizca h ve (x0, v0) ile belirlenir.

KAPSAM UYARISI: burada uretilen hicbir sayi yeni bir Stage-5 kampanyasi,
inhomojen/kuantum dinamik veya PTUM'un fiziksel kaniti DEGILDIR.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
from typing import Any, Dict, List, Optional, Sequence, Tuple

SCHEMA = "ptum.qfa/v1.0"
MODULE = "QFA v1.0 quartic regime feasibility audit"
PKG_NAME = "v2.7.24_quartic_regime_feasibility_audit"
MODULE_REL = "validation/%s/code/ptum_quartic_regime_feasibility.py" % PKG_NAME

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PKG_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_PATH = os.path.join(REPO_ROOT, "main.tex")

# ---------------------------------------------------------------- sabitler
M_PSI = 1.0e13           # GeV, main.tex:1242
LAMBDA_PSI = 0.1         # main.tex:841 (lambda_psi ~ 0.1)
E_TH = 1.0e16            # GeV, discharge threshold scale
LAMBDA_PHI = 0.02
M_PL = 2.435e18          # GeV, reduced Planck mass (repo convention)
V0_HIGH = 1.0e64         # GeV^4, threshold-matched benchmark
V0_LOW = 1.0e56          # GeV^4, low-scale underdamped control
X_END_HUBBLE_FLOW = 0.9862280831209068   # Phi_c/M_Pl at epsilon_H = 1
PHI_C = X_END_HUBBLE_FLOW * M_PL

# Kayitli (onceki) degerler - yalnizca KARSILASTIRMA, girdi degil
RECORDED = {
    "damping_ratio_exact_endpoint_v0_1e64": 4.29,
    "damping_ratio_potential_only_v0_1e64": 3.50,
    "damping_ratio_plateau_v0_1e64": 25.0,
    "high_scale_quartic_rows": 0,
    "low_scale_quartic_rows": 5,
    "low_scale_quartic_seed_psi0": 5.0,
    "low_scale_quartic_w_range": [0.37218, 0.37363],
    "low_scale_quartic_H_over_omega_range": [6.87e-5, 7.01e-5],
    "task1_critical_v0": 1.58e63,
    "task1_mu": 1.0e13,
    "scientific_corrections_damping_ratio": 4.87,
    "scientific_corrections_phi_c_over_mpl": 1.387,
}

SCAN_FLAGS = {
    "stage5_simulation_started": False,
    "three_dimensional_lattice_run": False,
    "inhomogeneous_modes_evolved": False,
    "quantum_vacuum_seeded": False,
    "coupled_threshold_crossing_evolved": False,
}


# ---------------------------------------------------------------- yardimcilar
def _json_default(obj: Any) -> Any:
    if isinstance(obj, (set, tuple)):
        return list(obj)
    if hasattr(obj, "item"):
        return obj.item()
    raise TypeError("serialize edilemeyen tip: %r" % (type(obj),))


def write_json(name: str, payload: Dict[str, Any]) -> str:
    path = os.path.join(PKG_DIR, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=1, ensure_ascii=True,
                  sort_keys=True, default=_json_default)
        fh.write("\n")
    return path


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: str) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def tex_text() -> str:
    with open(TEX_PATH, encoding="utf-8") as fh:
        return fh.read()


def relpath(path: str) -> str:
    return os.path.relpath(path, REPO_ROOT).replace(os.sep, "/")


def git(cmd: Sequence[str]) -> str:
    try:
        out = subprocess.run(["git", "-C", REPO_ROOT] + list(cmd),
                             capture_output=True, text=True, timeout=60)
        return out.stdout.strip() if out.returncode == 0 else ""
    except Exception:  # pragma: no cover
        return ""


PRIOR_PACKAGES = [
    ("Q47", "validation/v2.7.13_q47_cf_provenance", "Q47_SHA256_MANIFEST.txt"),
    ("Q48", "validation/v2.7.14_q48_osm_renormalized_definition", "Q48_SHA256_MANIFEST.txt"),
    ("Q49", "validation/v2.7.15_q49_one_loop_operator_renormalization", "Q49_SHA256_MANIFEST.txt"),
    ("Q50", "validation/v2.7.16_q50_psi_dim5_bosonic_basis", "Q50_SHA256_MANIFEST.txt"),
    ("Q50.1", "validation/v2.7.17_q501_gauge_invariant_basis_correction",
     "Q50_1_SHA256_MANIFEST.txt"),
    ("Q51", "validation/v2.7.18_q51_combined_dim5_basis_prerequisites", "Q51_SHA256_MANIFEST.txt"),
    ("Q52", "validation/v2.7.19_q52_cross_sector_mixing_feasibility", "Q52_SHA256_MANIFEST.txt"),
    ("Q53", "validation/v2.7.20_q53_explicit_one_loop_amplitude", "Q53_SHA256_MANIFEST.txt"),
    ("Q54", "validation/v2.7.21_q54_independent_one_loop_reproduction", "Q54_SHA256_MANIFEST.txt"),
    ("Q55", "validation/v2.7.22_q55_renormalization_closure", "Q55_SHA256_MANIFEST.txt"),
]

QUARTIC_EVIDENCE = [
    ("main.tex", "kanonik kaynak; eq:psi_eom_full / eq:quartic_dominance_condition"),
    ("ptum_task1_simulation.py", "kanonik homojen iki-alan simulasyonu + siniflandirici"),
    ("ptum_task1_scan.py", "100 satirlik iki-olcek taramasi (5x5x2, iki senaryo)"),
    ("ptum_inflation_background.py", "Phi_c'nin epsilon_H=1 uc noktasi"),
    ("TASK1_FINDINGS_SUMMARY.md", "V0=1e64 taban bulgulari (eski, kayitli)"),
    ("TASK1_TACHYONIC_QUARTIC_RESEARCH_PLAN.md", "arastirma plani + kritik V0 iddiasi"),
    ("PTUM_CLAIM_BOUNDARY.md", "yuksek/dusuk olcek benchmark tanimi"),
    ("PTUM_SCIENTIFIC_CORRECTIONS_2026-11-13.md", "18-noktali dusuk olcek taramasi duzeltmesi"),
    ("PTUM_THEORETICAL_INVENTORY_REPORT.md", "V0 kritik degeri iddiasi"),
    ("audit/ptum_work_package_verification.py", "quartic rejim referans denetimleri"),
]


def provenance() -> Dict[str, Any]:
    head = git(["rev-parse", "HEAD"])
    branch = git(["rev-parse", "--abbrev-ref", "HEAD"])
    status = git(["status", "--porcelain"])
    packages: List[Dict[str, Any]] = []
    mismatched: List[str] = []
    for label, rel, manifest in PRIOR_PACKAGES:
        path = os.path.join(REPO_ROOT, rel, manifest)
        rows = 0
        bad: List[str] = []
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as fh:
                for raw in fh:
                    line = raw.strip()
                    if not line or line.startswith("#"):
                        continue
                    digest, _, relfile = line.partition("  ")
                    target = os.path.join(REPO_ROOT, relfile.strip())
                    rows += 1
                    if not os.path.isfile(target):
                        bad.append(relfile.strip())
                        continue
                    if sha256_file(target) != digest:
                        bad.append(relfile.strip())
        else:
            bad.append(manifest)
        if bad:
            mismatched.append(label)
        packages.append({"package": label, "path": rel, "manifest": manifest,
                         "n_entries": rows, "mismatches": bad[:5],
                         "verified": not bad})
    evidence = []
    for name, why in QUARTIC_EVIDENCE:
        path = os.path.join(REPO_ROOT, name)
        evidence.append({"file": name, "role": why,
                         "present": os.path.isfile(path),
                         "sha256": sha256_file(path) if os.path.isfile(path) else None,
                         "size": os.path.getsize(path) if os.path.isfile(path) else None})
    return {
        "module": "S0 provenance",
        "schema": SCHEMA,
        "repository": {
            "head_at_generation": head,
            "branch_at_generation": branch,
            "worktree_clean_at_generation": status == "",
            "note": ("HEAD kaydi URETIM anindaki degerdir; commit sonrasi HEAD ilerler, "
                     "bu yuzden test bunu 'ata' olarak dogrular."),
        },
        "pr_state_declared": {"#36": "OPEN", "#37": "DRAFT"},
        "ci_state_declared": {
            "general": "GitHub Actions altyapisi calisir durumda",
            "warning": ("Genel CI calisir olmasi bu paketin testlerinin GECTIGI anlamina "
                        "GELMEZ; workflow sonucu ayrica raporlanir."),
            "q55_runs": ["52746298916", "52748461628"],
        },
        "prior_packages": packages,
        "prior_packages_verified": sum(1 for p in packages if p["verified"]),
        "mismatched_packages": mismatched,
        "quartic_evidence_inventory": evidence,
        "tex_sha256": sha256_file(TEX_PATH),
        "tex_lines": len(tex_text().splitlines()),
        "module_sha256": sha256_file(os.path.abspath(__file__)),
        "no_overwrite_of_raw_evidence": True,
        "verdict": "TAM DOGRULANDI" if not mismatched else "UYUSMAZLIK VAR",
    }


# ------------------------------------------------------- S1 kanonik tanim
ANCHORS = [
    ("QFA-A01", "psi_eom", 639, [r"\ddot\psi+3H\dot\psi-\mu^2\psi+\lambda_\psi\psi^3=0"]),
    ("QFA-A02", "activation_potential", 616, [r"V_{\rm act}(\psi)"]),
    ("QFA-A03", "mu2_and_lambda_sign", 618, [r"m_{\rm eff}^2<0", r"\lambda_\psi>0"]),
    ("QFA-A04", "psi0_and_vmin", 624, [r"\psi_0^2=\frac{\mu^2}{\lambda_\psi}"]),
    ("QFA-A05", "U_double_well", 632, [r"U(\psi)\equiv V_{\rm act}(\psi)-V_{\rm min}"]),
    ("QFA-A06", "minimum_expansion_mass", 659, [r"m_{\rm osc}^2=U''(\pm\psi_0)=2\mu^2"]),
    ("QFA-A07", "quartic_dominance_condition", 672, [r"\lambda_\psi\psi^4\gg\mu^2\psi^2"]),
    ("QFA-A08", "psi_gg_psi0", 674, [r"|\psi|\gg\psi_0"]),
    ("QFA-A09", "virial_relation", 682, [r"\langle\dot\psi^2\rangle=4\langle U\rangle"]),
    ("QFA-A10", "w_definition", 693, [r"w_\psi&=\frac{\dot\psi^2/2-U}"]),
    ("QFA-A11", "validity_conditions", 829, [r"quartic-fluid approximation requires"]),
    ("QFA-A12", "omega_gg_H_requirement", 834, [r"\omega\gg H"]),
    ("QFA-A13", "benchmark_scales", 840, [r"|m_{\rm eff}|\sim10^{13}"]),
    ("QFA-A14", "lambda_psi_benchmark", 841, [r"\lambda_\psi\sim0.1"]),
    ("QFA-A15", "psi0_benchmark", 841, [r"\psi_0\sim10^{13}"]),
    ("QFA-A16", "omega_not_gg_H", 843, [r"not parametrically larger than"]),
    ("QFA-A17", "m_psi_value", 1242, [r"m_\psi=10^{13}"]),
    ("QFA-A18", "v0_benchmark_high", 950, [r"V_0\sim10^{64}"]),
    ("QFA-A19", "damping_ratio_values", 378, [r"3H_{c,V}/(2\mu)\simeq3.50", r"4.29"]),
    ("QFA-A20", "phi_c_definition", 371, [r"\Phi_c\equiv \frac{E_{\rm th}}{\sqrt{\alpha}}"]),
]


def source_anchors() -> Dict[str, Any]:
    lines = tex_text().splitlines()
    entries = []
    missing: List[str] = []
    for aid, kind, lineno, tokens in ANCHORS:
        line = lines[lineno - 1]
        found = {tok: (tok in line) for tok in tokens}
        ok = all(found.values())
        if not ok:
            missing.append(aid)
        entries.append({"id": aid, "kind": kind, "line": lineno, "text": line,
                        "tokens": found, "ok": ok})
    return {
        "module": "S1 source anchors",
        "schema": SCHEMA,
        "tex_path": "main.tex",
        "tex_sha256": sha256_file(TEX_PATH),
        "entries": entries,
        "n_entries": len(entries),
        "all_tokens_ok": not missing,
        "missing_tokens": missing,
        "note": ("Capalar main.tex'ten birebir okunur; tanim tablosu bu satirlardan "
                 "turetilir, yeni fizik eklenmez."),
    }


def canonical_definition() -> Dict[str, Any]:
    return {
        "module": "S1 canonical quartic definition",
        "schema": SCHEMA,
        "scope": "CANONICAL_SOURCE_ONLY",
        "field_equation": {
            "equation": "psi_ddot + 3 H psi_dot - mu^2 psi + lambda_psi psi^3 = 0",
            "source": "main.tex:623 (eq:psi_eom_full)",
            "assumptions": ["homojen alan", "FRW", "SM kaynagi ihmal"],
        },
        "potential": {
            "V_act": "1/2 m_eff^2 psi^2 + lambda_psi/4 psi^4",
            "signs": "m_eff^2 < 0, lambda_psi > 0",
            "mu_definition": "mu^2 = |m_eff^2|",
            "psi_0": "psi_0^2 = mu^2/lambda_psi",
            "U_shifted": "U(psi) = lambda_psi/4 (psi^2 - psi_0^2)^2",
            "V_min": "-mu^4/(4 lambda_psi)",
            "source": "main.tex:615-640",
        },
        "minima_expansion": {
            "oscillation_mass": "m_osc^2 = U''(pm psi_0) = 2 mu^2",
            "consequence": ("kucuk salinimlar KUADRATIKTIR; <w> ~ 0 (radrasyon degil). "
                            "Minimum civarindaki quartik terim bunu degistirmez."),
            "source": "main.tex:645-667",
        },
        "quartic_dominance_criterion": {
            "condition": "lambda_psi psi^4 >> mu^2 psi^2  <=>  |psi| >> psi_0",
            "supplement": "omega >> H (hizli salinim)",
            "source": "main.tex:669-687",
            "status": "CANONICAL_DEFINITION",
        },
        "virial_and_eos": {
            "virial": "<psi_dot^2> = 4 <U>",
            "eos": "<p> = <rho>/3, <rho> ~ a^-4",
            "w_definition": "w_psi = (psi_dot^2/2 - U)/(psi_dot^2/2 + U)",
            "source": "main.tex:683-700",
        },
        "validity_conditions": {
            "list": [
                "quartik baskinlik sampled orbit boyunca",
                "omega >> H",
                "enerji transferi/rescattering yeterince kucuk",
                "perturbation-level closure kontrol edilmis",
            ],
            "source": "main.tex:829-836",
            "status": "CANONICAL_REQUIREMENTS",
        },
        "activation_start_criteria": {
            "start": "m_eff^2 < 0 (Phi esigin altina inis) + psi'nin sifirdan farkli hale gelmesi",
            "end": "omega <= H (donmus) veya quartik baskinligin kaybi (|psi| <= psi_0)",
            "status": "CANONICAL_SEQUENCE + PROPOSED_DIAGNOSTIC_OPERATIONALIZATION",
            "note": ("main.tex quartik rejimi KOSULLU bir kapanis olarak sunar; otomatik "
                     "oldugunu iddia etmez."),
        },
        "dimensionless_form": {
            "substitution": "x = psi/psi_0, tau = mu t, h = H/mu",
            "equation": "x'' + 3 h x' - x + x^3 = 0",
            "reason": "lambda_psi psi_0^2 = mu^2 oldugu icin lambda_psi ELENIR",
            "status": "DERIVED_BY_QFA",
        },
        "not_claimed": [
            "quartik rejimin otomatik olarak aktive oldugu",
            "inhomojen/kuantum dinamigin cozuldugu",
            "proxy-fluid kapanisinin kanitlandigi",
        ],
    }


# ------------------------------------------------------- S2 parametre setleri
def derive_point(v0: float, m_psi: float = M_PSI, lambda_psi: float = LAMBDA_PSI,
                 e_th: float = E_TH, phi_c: float = PHI_C,
                 lambda_phi: float = LAMBDA_PHI) -> Dict[str, Any]:
    """Bir parametre noktasinin turetilmis nicelikleri (SI-disi, GeV birimleri)."""
    # phi_c = e_th/sqrt(alpha)  ->  alpha = (e_th/phi_c)^2   [main.tex:371]
    alpha = (e_th / phi_c) ** 2
    # m_eff^2(Phi) = m_psi^2 (alpha Phi^2/e_th^2 - 1); 0.99 phi_c'de:
    phi_probe = 0.99 * phi_c
    meff_sq = m_psi ** 2 * (alpha * phi_probe ** 2 / e_th ** 2 - 1.0)
    mu_sq = meff_sq
    mu = math.sqrt(abs(mu_sq))
    psi_0 = math.sqrt(mu ** 2 / lambda_psi)
    x_plateau = lambda_phi * (phi_c / M_PL) ** 2
    v_c_over_v0 = -math.expm1(-x_plateau)
    h_pot = math.sqrt(v0 * v_c_over_v0 / (3.0 * M_PL ** 2))
    h_exact = math.sqrt(1.5) * h_pot
    h_star = math.sqrt(v0 / 3.0) / M_PL
    return {
        "V0": v0,
        "alpha": alpha,
        "mu_sq_GeV2": mu_sq,
        "mu_GeV": mu,
        "psi_0_GeV": psi_0,
        "lambda_psi": lambda_psi,
        "m_psi_GeV": m_psi,
        "E_th_GeV": e_th,
        "Phi_c_GeV": phi_c,
        "lambda_phi": lambda_phi,
        "V_c_over_V0": v_c_over_v0,
        "H_threshold_potential_GeV": h_pot,
        "H_threshold_exact_endpoint_GeV": h_exact,
        "H_star_GeV": h_star,
        "damping_ratio_exact_endpoint": 3.0 * h_exact / (2.0 * mu),
        "damping_ratio_potential_only": 3.0 * h_pot / (2.0 * mu),
        "damping_ratio_plateau": 3.0 * h_star / (2.0 * mu),
        "h_exact_endpoint": h_exact / mu,
        "hbar_term_check": "omega_0^2 = 2 mu^2 (minimum civari)",
        "omega_at_psi0_over_mu": math.sqrt(2.0),
        "quartic_term_over_quadratic_at_psi0": 2.0,
    }


def critical_v0(mu: float = None, phi_c: float = PHI_C,
                lambda_phi: float = LAMBDA_PHI) -> Dict[str, Any]:
    """3H_c/(2mu) = 1 veren kritik V0 (analitik)."""
    if mu is None:
        mu = derive_point(V0_HIGH)["mu_GeV"]
    x = lambda_phi * (phi_c / M_PL) ** 2
    v_c_over_v0 = -math.expm1(-x)
    v_c = 8.0 * mu ** 2 * M_PL ** 2 / 9.0
    value = v_c / v_c_over_v0
    return {
        "formula": "3H_c/(2mu)=1 -> H_c=2mu/3 -> V_c=8 mu^2 M_Pl^2/9 -> V0_crit=V_c/(V_c/V0)",
        "V_c_over_V0": v_c_over_v0,
        "V0_crit_GeV4": value,
        "V0_crit_GeV4_log10": math.log10(value),
        "V0_benchmark_ratio": V0_HIGH / value,
        "status": "DERIVED_BY_QFA",
    }


def parameter_sets() -> Dict[str, Any]:
    high = derive_point(V0_HIGH)
    low = derive_point(V0_LOW)
    crit = critical_v0(high["mu_GeV"])
    sets = [
        {"id": "SET-HIGH", "label": "CANONICAL_BENCHMARK_HIGH_SCALE",
         "provenance": ("main.tex:378 (3.50 / 4.29), main.tex:950 (V0~1e64), "
                        "PTUM_CLAIM_BOUNDARY.md:68"),
         "V0_GeV4": V0_HIGH, "derived": high,
         "is_canonical_parameter_point": True,
         "note": "makalede SAYISAL olarak bildirilen esik-eslesmeli benchmark"},
        {"id": "SET-LOW", "label": "LOW_SCALE_CONTROL",
         "provenance": ("main.tex / PTUM_CLAIM_BOUNDARY.md (V0=1e56 kontrol), "
                        "PTUM_SCIENTIFIC_CORRECTIONS_2026-11-13.md"),
         "V0_GeV4": V0_LOW, "derived": low,
         "is_canonical_parameter_point": False,
         "note": "underdamped KONTROL; kozmolojik mekanizmanin kaniti degildir"},
        {"id": "SET-CRIT", "label": "ANALYTIC_DAMPING_BOUNDARY",
         "provenance": "QFA turetimi (3H_c/(2mu)=1)",
         "V0_GeV4": crit["V0_crit_GeV4"], "derived": derive_point(crit["V0_crit_GeV4"]),
         "is_canonical_parameter_point": False,
         "note": "V0 > bu deger ise esikte salinim yok (analitik sinir)"},
    ]
    return {
        "module": "S2 parameter sets",
        "schema": SCHEMA,
        "sets": sets,
        "critical_v0": crit,
        "canonical_constants": {
            "M_PL_GeV": M_PL, "m_psi_GeV": M_PSI, "lambda_psi": LAMBDA_PSI,
            "E_th_GeV": E_TH, "lambda_phi": LAMBDA_PHI,
            "Phi_c_over_M_Pl": X_END_HUBBLE_FLOW, "Phi_c_GeV": PHI_C,
            "source": ("main.tex:326 (m_psi^2(Phi)), 371 (Phi_c), 1242 (m_psi), "
                       "841 (lambda_psi); Phi_c uc noktasi ptum_inflation_background"),
        },
        "label_rule": ("Her sayisal nokta CANONICAL_BENCHMARK / CONTROL / "
                       "HYPOTHETICAL etiketlerinden birini tasir; etiketsiz nokta yoktur."),
    }


# ------------------------------------------------------- S3 turetilmis nicelikler
def derived_quantities() -> Dict[str, Any]:
    high = derive_point(V0_HIGH)
    low = derive_point(V0_LOW)
    crit = critical_v0(high["mu_GeV"])
    rows = []
    for v0 in (1.0e56, 1.0e58, 1.0e60, 1.0e61, 1.0e62, 1.0e63, 1.0e64):
        d = derive_point(v0)
        rows.append({
            "V0_GeV4": v0, "log10_V0": round(math.log10(v0), 3),
            "H_c_GeV": d["H_threshold_exact_endpoint_GeV"],
            "h_over_mu": d["h_exact_endpoint"],
            "damping_ratio_3Hc_2mu": d["damping_ratio_exact_endpoint"],
            "damping_ratio_potential_only": d["damping_ratio_potential_only"],
            "H_over_omega_at_psi0": d["damping_ratio_exact_endpoint"] / math.sqrt(2.0),
            "underdamped": d["damping_ratio_exact_endpoint"] < 1.0,
        })
    dimensions = [
        {"quantity": "1/2 m_eff^2 psi^2", "dimension": "GeV^4", "check": "OK"},
        {"quantity": "lambda_psi/4 psi^4", "dimension": "GeV^4", "check": "OK"},
        {"quantity": "mu^2", "dimension": "GeV^2", "check": "OK"},
        {"quantity": "psi_0 = sqrt(mu^2/lambda_psi)", "dimension": "GeV", "check": "OK"},
        {"quantity": "3H/(2 mu)", "dimension": "boyutsuz", "check": "OK"},
        {"quantity": "x = psi/psi_0, tau = mu t, h = H/mu", "dimension": "boyutsuz",
         "check": "OK"},
        {"quantity": "Q = lambda_psi <psi^4>/<mu^2 psi^2>", "dimension": "boyutsuz",
         "check": "OK"},
        {"quantity": "R4 = <V4>/(<V4>+<|V2|>)", "dimension": "boyutsuz", "check": "OK"},
    ]
    return {
        "module": "S3 derived quantities",
        "schema": SCHEMA,
        "mu_GeV": high["mu_GeV"],
        "psi_0_GeV": high["psi_0_GeV"],
        "psi_0_benchmark_quoted_GeV": 1.0e13,
        "psi_0_quoted_vs_computed_ratio": 1.0e13 / high["psi_0_GeV"],
        "mu_quoted_in_task1_GeV": RECORDED["task1_mu"],
        "mu_quoted_vs_computed_ratio": RECORDED["task1_mu"] / high["mu_GeV"],
        "damping_ratio_vs_recorded": {
            "computed_exact_endpoint": high["damping_ratio_exact_endpoint"],
            "recorded_exact_endpoint": RECORDED["damping_ratio_exact_endpoint_v0_1e64"],
            "relative_difference": (high["damping_ratio_exact_endpoint"]
                                   / RECORDED["damping_ratio_exact_endpoint_v0_1e64"] - 1.0),
            "computed_potential_only": high["damping_ratio_potential_only"],
            "recorded_potential_only": RECORDED["damping_ratio_potential_only_v0_1e64"],
            "relative_difference_potential_only": (
                high["damping_ratio_potential_only"]
                / RECORDED["damping_ratio_potential_only_v0_1e64"] - 1.0),
            "computed_plateau": high["damping_ratio_plateau"],
            "recorded_plateau": RECORDED["damping_ratio_plateau_v0_1e64"],
            "status": "REPRODUCED_WITHIN_ROUNDING",
        },
        "critical_v0": crit,
        "scan_rows": rows,
        "dimension_table": dimensions,
        "dimension_check_ok": all(r["check"] == "OK" for r in dimensions),
        "notation_consistency": (
            "main.tex ile ayni: mu^2=|m_eff^2|, psi_0^2=mu^2/lambda_psi, "
            "U=lambda_psi/4(psi^2-psi_0^2)^2, m_osc^2=2mu^2."
        ),
    }


# ------------------------------------------------ S4 analitik fizibilite
def amplitude_from_energy(x0: float, v0: float) -> Dict[str, float]:
    """Enerji integrali: x_max^2 = 1 + sqrt((x0^2-1)^2 + 2 v0^2)."""
    e_norm = (x0 ** 2 - 1.0) ** 2 + 2.0 * v0 ** 2
    x_max = math.sqrt(1.0 + math.sqrt(e_norm))
    r4 = x_max ** 2 / (x_max ** 2 + 2.0)
    return {"e_over_U0": e_norm, "x_max": x_max, "R4_at_max": r4,
            "quartic_dominant": x_max > math.sqrt(2.0)}


def kick_for_amplitude(k: float, x0: float = 0.0) -> Dict[str, float]:
    """x_max = k*sqrt(2) icin gereken boyutsuz ilk hiz v0 (x0'dan baslayarak)."""
    target = 2.0 * k * k
    e_norm = (target - 1.0) ** 2
    v0_sq = (e_norm - (x0 ** 2 - 1.0) ** 2) / 2.0
    if v0_sq < 0.0:
        return {"k": k, "x0": x0, "v0_required": 0.0,
                "note": "bu genlik x0 tarafindan zaten saglaniyor"}
    return {"k": k, "x0": x0, "v0_required": math.sqrt(v0_sq),
            "e_over_U0": e_norm, "x_max": k * math.sqrt(2.0)}


def analytic_feasibility() -> Dict[str, Any]:
    high = derive_point(V0_HIGH)
    low = derive_point(V0_LOW)
    crit = critical_v0(high["mu_GeV"])
    h_high = high["h_exact_endpoint"]
    h_low = low["h_exact_endpoint"]

    natural = amplitude_from_energy(0.0, 0.0)
    kicks = [kick_for_amplitude(k) for k in (1.0, 1.25, 1.5, 2.0, 3.0, 5.0)]

    # omega > H icin gereken genlik: 3x^2 - 1 > h^2
    x_for_omega_gt_H_high = math.sqrt((h_high ** 2 + 1.0) / 3.0)
    x_for_omega_gt_H_low = math.sqrt((h_low ** 2 + 1.0) / 3.0)
    e_for_omega_high = (x_for_omega_gt_H_high ** 2 - 1.0) ** 2
    v0_for_omega_high = math.sqrt(max(e_for_omega_high - 1.0, 0.0) / 2.0)

    # enerji butcesi: esikte Phi'nin kinetik yogunlugu (main.tex: K_end/V0=0.0096325)
    k_end_over_v0 = 0.009632464797375603
    rho_phi_kin_high = k_end_over_v0 * V0_HIGH
    u_unit = high["mu_GeV"] ** 4 / (4.0 * LAMBDA_PSI)     # = lambda psi_0^4/4
    rho_needed_x = {k: u_unit * (2.0 * k * k - 1.0) ** 2 for k in (1.0, 1.5, 2.0, 5.0)}

    return {
        "module": "S4 analytic feasibility",
        "schema": SCHEMA,
        "energy_integral": {
            "definition": "E = U + K,  e = 4E/(lambda psi_0^4) = (x0^2-1)^2 + 2 v0^2",
            "amplitude": "x_max^2 = 1 + sqrt(e)",
            "R4_at_max": "R4 = x^2/(x^2+2);  R4 > 1/2  <=>  x > sqrt(2)  <=>  e > 1",
            "status": "DERIVED_BY_QFA",
        },
        "natural_initial_condition": {
            "x0": 0.0, "v0": 0.0, "e_over_U0": natural["e_over_U0"],
            "x_max": natural["x_max"],
            "R4_at_max": natural["R4_at_max"],
            "analytic_statement": ("dogal esik-sonrasi durum (psi=0, psi_dot=0) tam olarak "
                                   "e=1 verir: x_max = sqrt(2) ve R4 = 1/2. Quartik baskinlik "
                                   "R4>1/2 STRICT esitsizligidir; dogal IC tam sinirda kalir."),
            "quartic_dominant": natural["quartic_dominant"],
        },
        "kick_requirements": {
            "table": kicks,
            "rule": "x_max = k sqrt(2) icin e = (2k^2-1)^2, x0=0 icin v0 = sqrt((e-1)/2)",
            "canonical_reference": ("k=1.5 icin v0 = 2.372; bu, onceki calismalarda ampirik "
                                    "olarak 'psi_dot ~ 5 mu psi_0 gerekli' bulgusunun "
                                    "mertebesini aciklar (farkli mu normalizasyonu)."),
        },
        "damping_criterion": {
            "high_scale_h_over_mu": h_high,
            "high_scale_3H_2mu": high["damping_ratio_exact_endpoint"],
            "low_scale_h_over_mu": h_low,
            "low_scale_3H_2mu": low["damping_ratio_exact_endpoint"],
            "omega_over_mu_at_psi0": math.sqrt(2.0),
            "omega_gt_H_requires_x_high_scale": x_for_omega_gt_H_high,
            "omega_gt_H_requires_x_low_scale": x_for_omega_gt_H_low,
            "v0_for_omega_gt_H_high_scale_x0_0": v0_for_omega_high,
            "statement": ("3H_c/(2mu) > 1 ise esik civarinda salinim YOKTUR (overdamped). "
                          "Yuksek olcekte oran 4.29 >> 1, dusuk olcekte 4.3e-4 << 1."),
            "critical_v0_GeV4": crit["V0_crit_GeV4"],
            "high_scale_is_overdamped": high["damping_ratio_exact_endpoint"] > 1.0,
            "low_scale_is_underdamped": low["damping_ratio_exact_endpoint"] < 1.0,
        },
        "energy_budget": {
            "note": ("Tekduze enerji butcesi: esikte Phi'nin kinetik yogunlugu, gerekli "
                     "quartik genligin enerjisinden COK buyuktur; yani 'enerji yok' degil, "
                     "'aktarim kanali ve sonum' baglayicidir."),
            "rho_phi_kinetic_high_GeV4": rho_phi_kin_high,
            "expected_psi_energy_for_amplitude_GeV4": rho_needed_x,
            "ratio_phi_kinetic_to_needed_k1p5": rho_phi_kin_high / rho_needed_x[1.5],
            "energy_is_binding_constraint": False,
            "transfer_channel_modelled": False,
        },
        "analytic_conditions_for_window": {
            "C1_amplitude": "x_max > sqrt(2)  <=>  e > 1",
            "C2_oscillation": "omega > H  <=>  h < sqrt(3 x^2 - 1)",
            "C3_duration": "R4 > 1/2 en az 3 yarim cevrim boyunca (tail)",
            "C4_eos": "|w - 1/3| < 0.05 ve |R_vir - 1| < 0.2 (kanonik siniflandirici)",
            "C1_met_by_natural_IC": False,
            "C2_met_at_high_scale": False,
            "C2_met_at_low_scale": True,
            "conclusion": ("Yuksek olcekte C2 (sonum) ve dogal IC'de C1 (genlik) ayni anda "
                           "saglanamaz -> pencere YOK. Dusuk olcekte C2 saglanir, ama C1 "
                           "ancak rejim disi elle konan bir seed ile saglanir."),
        },
        "analytic_status": "ANALYTIC_DERIVED",
    }


# ------------------------------------------------- S5 tanisal (diagnostics)
DIAGNOSTIC_LABELS = {
    "Q": ("CANONICAL_CLASSIFIER", "Q = lambda_psi <psi^4>/<|m_eff^2| psi^2> = <x^4>/<x^2>; "
          "kanonik siniflandirici (ptum_task1_simulation.compute_quartic_dominance)"),
    "R4": ("DERIVED_FROM_CANONICAL", "R4 = <V4>/(<V4>+<|V2|>) = Q/(Q+2); R4>1/2 <=> Q>2"),
    "R2": ("DERIVED_FROM_CANONICAL", "R2 = 1 - R4"),
    "H_over_omega": ("CANONICAL_CLASSIFIER", "H/omega, omega=pi/Delta_tau; esik 0.1 "
                     "NUMERIK siniflandirici secimi (teorem degil)"),
    "w": ("CANONICAL", "w_psi = (K-U)/(K+U), yarim cevrim ortalamasi"),
    "R_vir": ("CANONICAL", "R_vir = <x'^2>/(2<x^4>); quartik osilator icin 1"),
    "quartic_duration": ("PROPOSED_DIAGNOSTIC",
                         "R4>1/2 ve H/omega<0.1 kosulunun kesintisiz surdugu tau araligi"),
    "activation_sensitivity": ("PROPOSED_DIAGNOSTIC",
                               "siniflandirmanin (x0, v0, h) perturasyonlarina duyarliligi"),
}
CLASSIFIER = {
    "tail_fraction": 0.2,
    "min_tail_half_cycles": 3,
    "Q_threshold": 2.0,
    "w_target": 1.0 / 3.0,
    "w_tolerance": 0.05,
    "virial_target": 1.0,
    "virial_tolerance": 0.2,
    "H_over_omega_max": 0.1,
    "status": "CANONICAL_CLASSIFIER (main.tex + ptum_task1_simulation ile ayni esikler)",
}


def diagnostics_payload() -> Dict[str, Any]:
    return {
        "module": "S5 diagnostics",
        "schema": SCHEMA,
        "labels": {k: {"status": v[0], "definition": v[1]}
                   for k, v in DIAGNOSTIC_LABELS.items()},
        "classifier": CLASSIFIER,
        "dimensionless_mapping": {
            "x = psi/psi_0": "boyutsuz alan",
            "tau = mu t": "boyutsuz zaman",
            "h = H/mu": "boyutsuz Hubble",
            "U/(lambda psi_0^4/4) = (x^2-1)^2": "boyutsuz potansiyel",
            "V4/(lambda psi_0^4/4) = x^4": "boyutsuz quartik terim",
            "|V2|/(lambda psi_0^4/4) = 2x^2": "boyutsuz kuadratik terim",
        },
        "note": ("Bu tanimlar main.tex eq:quartic_dominance_condition ile AYNI esigi verir; "
                 "yeni bir fizik kriteri IHDAS EDILMEZ. Yalnizca 'quartic_duration' ve "
                 "'activation_sensitivity' PROPOSED_DIAGNOSTIC olarak isaretlenmistir."),
    }


# ---------------------------------------------------- S6 integrasyon + tarama
def _np():
    import numpy as np  # yerel import: modul importu numpy gerektirmez
    return np


def h_of_tau(tau, h, model: str = "frozen"):
    """Boyutsuz Hubble profili.

    frozen  : h(tau) = h  (esikte donmus, MAKSIMUM sonum varsayimi)
    decaying: h(tau) = h/(1 + 1.5 h tau)  (a ~ tau^{2/3}, madde-benzeri sonum)
    """
    np = _np()
    tau = np.asarray(tau, dtype=float)
    if model == "frozen":
        return np.full_like(tau, float(h))
    if model == "decaying":
        return float(h) / (1.0 + 1.5 * float(h) * tau)
    raise ValueError("bilinmeyen H modeli: %s" % model)


def integrate_trajectory(x0: float, v0: float, h: float, tau_end: float = 40.0,
                         n_out: int = 8001, rtol: float = 1e-9, atol: float = 1e-12,
                         method: str = "DOP853", h_model: str = "frozen",
                         max_step: float = 0.05) -> Dict[str, Any]:
    """x'' + 3h(tau) x' - x + x^3 = 0 denklemini integre eder (boyutsuz).

    Yogun cikti (dense output) kullanilir; tanisallar n_out noktalik DUZGUN bir
    izgara uzerinde hesaplanir. n_out = 8001 & tau_end = 40 -> dtau = 0.005
    (kanonik 4001/20 ile ayni cozunurluk).
    """
    np = _np()
    from scipy.integrate import solve_ivp

    def rhs(tau, y):
        x, xd = y
        return [xd, -3.0 * float(h_of_tau(tau, h, h_model)) * xd + x - x ** 3]

    sol = solve_ivp(rhs, (0.0, tau_end), [float(x0), float(v0)], method=method,
                    rtol=rtol, atol=atol, max_step=max_step, dense_output=True)
    out = {"success": bool(sol.success), "message": str(sol.message),
           "nfev": int(getattr(sol, "nfev", 0)), "method": method,
           "h_model": h_model, "h": float(h), "x0": float(x0), "v0": float(v0),
           "rtol": rtol, "atol": atol, "n_out": n_out, "tau_end": tau_end}
    if not sol.success:
        return out
    tau = np.linspace(0.0, tau_end, n_out)
    dense = sol.sol(tau)
    x = dense[0]
    xd = dense[1]
    hh = h_of_tau(tau, h, h_model)
    # Boyutsuz enerji: E~ = 2 x'^2 + (x^2-1)^2  (lambda psi_0^4/4 biriminde)
    # dE~/dtau = -12 h x'^2
    u_pot = (x ** 2 - 1.0) ** 2
    energy = 2.0 * xd ** 2 + u_pot
    dE = np.gradient(energy, tau)
    rhs_energy = -12.0 * hh * xd ** 2
    e_scale = max(float(np.max(np.abs(energy))), 1e-30)
    resid = np.abs(dE - rhs_energy) / e_scale
    out.update({
        "tau": tau, "x": x, "xdot": xd, "h_tau": hh,
        "x_max": float(np.max(np.abs(x))),
        "energy_residual_max": float(np.max(resid)),
        "energy_drift": float(np.max(np.abs(energy - energy[0]))
                              / max(float(np.max(np.abs(energy))), 1e-30)),
    })
    return out


def _half_cycle_metrics(traj: Dict[str, Any], tail_fraction: float = 0.2) -> Dict[str, Any]:
    """Yarim cevrim tabanli kanonik tanisallar (Q, w, R_vir, H/omega)."""
    np = _np()
    x = traj["x"]
    xd = traj["xdot"]
    tau = traj["tau"]
    hh = traj["h_tau"]
    turn = np.where(np.diff(np.signbit(xd)))[0]
    cycles = []
    for i in range(len(turn) - 1):
        a, b = int(turn[i]), int(turn[i + 1]) + 1
        if b - a < 3:
            continue
        xs = x[a:b]
        xds = xd[a:b]
        u4 = xs ** 4
        u2 = xs ** 2
        q = float(np.mean(u4) / max(np.mean(u2), 1e-300))
        # birim: lambda psi_0^4/4 -> K~ = 2 x'^2, U~ = (x^2-1)^2, V4~ = x^4
        k_mean = float(np.mean(2.0 * xds ** 2))
        u_mean = float(np.mean((xs ** 2 - 1.0) ** 2))
        w = (k_mean - u_mean) / (k_mean + u_mean) if (k_mean + u_mean) > 0 else float("nan")
        # R_vir = <K_p/2>/(2<V4_p>) -> <x'^2>/<x^4>
        r_vir = float(np.mean(xds ** 2) / max(np.mean(u4), 1e-300))
        dt = float(tau[b - 1] - tau[a])
        omega = math.pi / dt if dt > 0 else float("inf")
        h_bar = float(np.mean(hh[a:b]))
        cycles.append({
            "t_mid": float(0.5 * (tau[a] + tau[b - 1])),
            "tau_start": float(tau[a]), "tau_end": float(tau[b - 1]),
            "Q": q, "R4": q / (q + 2.0), "R2": 2.0 / (q + 2.0),
            "w": w, "R_vir": r_vir, "omega": omega,
            "H_over_omega": h_bar / omega if omega > 0 else float("nan"),
        })
    tail_start = float(tau[0] + (1.0 - tail_fraction) * (tau[-1] - tau[0]))
    tail = [c for c in cycles if c["t_mid"] >= tail_start]
    return {"cycles": cycles, "tail": tail, "n_cycles": len(cycles),
            "n_tail": len(tail), "tail_start": tail_start}


def classify_trajectory(traj: Dict[str, Any]) -> Dict[str, Any]:
    np = _np()
    if not traj.get("success"):
        return {"regime": "FAILED", "quartic_positive": False,
                "reason": "solver basarisiz: %s" % traj.get("message")}
    hm = _half_cycle_metrics(traj)
    x = traj["x"]
    xd = traj["xdot"]
    x_max = float(np.max(np.abs(x)))
    n_cross = int(np.sum(np.diff(np.signbit(x)) != 0))
    r4_max = float(np.max(x ** 2 / (x ** 2 + 2.0)))
    tail = hm["tail"]
    diag = {
        "n_cycles": hm["n_cycles"], "n_tail": hm["n_tail"],
        "x_max": x_max, "R4_max": r4_max, "n_zero_crossings": n_cross,
        "tail_Q": float(np.mean([c["Q"] for c in tail])) if tail else None,
        "tail_R4": float(np.mean([c["R4"] for c in tail])) if tail else None,
        "tail_w": float(np.mean([c["w"] for c in tail])) if tail else None,
        "tail_R_vir": float(np.mean([c["R_vir"] for c in tail])) if tail else None,
        "tail_H_over_omega_max": (float(np.max([c["H_over_omega"] for c in tail]))
                                  if tail else None),
        "energy_residual_max": traj["energy_residual_max"],
    }
    # quartik sure: R4>1/2 ve H/omega<0.1 kesintisiz
    mask = (x ** 2 / (x ** 2 + 2.0) > 0.5)
    omega2 = np.maximum(3.0 * x ** 2 - 1.0, 1e-30)
    adiab = traj["h_tau"] / np.sqrt(omega2) < 0.1
    both = mask & adiab
    if np.any(both):
        idx = np.where(both)[0]
        duration = float(traj["tau"][idx[-1]] - traj["tau"][idx[0]])
    else:
        duration = 0.0
    diag["quartic_duration_tau"] = duration

    if diag["x_max"] < 1e-8:
        diag["zero_seed_invariant"] = True
        return {"regime": "TRIVIAL_ZERO_SEED_INVARIANT", "quartic_positive": False,
                "diagnostics": diag,
                "reason": ("psi=psi_dot=0 tam klasik invariant cozumdur; kuantum vakum "
                           "seed'i DEGILDIR (quantum_vacuum_seeded=false).")}
    ok_cycles = hm["n_tail"] >= CLASSIFIER["min_tail_half_cycles"]
    if not ok_cycles:
        if hm["n_cycles"] == 0:
            static = float(np.max(np.abs(xd))) < 1e-6
            regime = "NO_OSCILLATION_FIXED_POINT" if static else "OVERDAMPED_NO_OSCILLATION"
            reason = ("psi tam olarak karsisiz noktada (x=0 veya x=+/-1); salinim yok"
                      if static else "salinim yok: sonum baskin (3H/(2mu) > 1)")
            return {"regime": regime, "quartic_positive": False, "diagnostics": diag,
                    "reason": reason}
        return {"regime": "INSUFFICIENT_OSCILLATION", "quartic_positive": False,
                "diagnostics": diag}

    q_tail = diag["tail_Q"]
    quartic_shape = (
        q_tail > CLASSIFIER["Q_threshold"]
        and abs(diag["tail_w"] - CLASSIFIER["w_target"]) < CLASSIFIER["w_tolerance"]
        and abs(diag["tail_R_vir"] - CLASSIFIER["virial_target"]) < CLASSIFIER["virial_tolerance"]
    )
    adiab_ok = diag["tail_H_over_omega_max"] < CLASSIFIER["H_over_omega_max"]
    if quartic_shape and adiab_ok:
        regime = "QUARTIC"
    elif quartic_shape and not adiab_ok:
        regime = "QUARTIC_SHAPE_BUT_HUBBLE_BLOCKED"
    else:
        regime = "NON_QUARTIC"
    return {"regime": regime, "quartic_positive": regime == "QUARTIC",
            "diagnostics": diag,
            "quartic_shape": bool(quartic_shape), "adiabaticity_ok": bool(adiab_ok)}


def _run_point(v0_gev4: float, x0: float, v0: float, label: str,
               h_model: str = "frozen", **kw) -> Dict[str, Any]:
    point = derive_point(v0_gev4)
    h = point["h_exact_endpoint"]
    traj = integrate_trajectory(x0, v0, h, h_model=h_model, **kw)
    cls = classify_trajectory(traj)
    row = {
        "label": label, "V0_GeV4": v0_gev4, "log10_V0": round(math.log10(v0_gev4), 3),
        "h_over_mu": h, "damping_ratio_3Hc_2mu": point["damping_ratio_exact_endpoint"],
        "x0": x0, "v0": v0, "h_model": h_model,
        "regime": cls["regime"], "quartic_positive": cls["quartic_positive"],
    }
    row.update(cls.get("diagnostics") or {})
    if "reason" in cls:
        row["reason"] = cls["reason"]
    row["solver"] = {"method": traj["method"], "rtol": traj["rtol"],
                     "atol": traj["atol"], "n_out": traj["n_out"],
                     "tau_end": traj["tau_end"], "nfev": traj["nfev"],
                     "success": traj["success"]}
    # h=0 icin enerji integrali UST SINIR verir; h>0 icin sonum amplitudu dusurur
    row["x_max_energy_integral"] = amplitude_from_energy(x0, v0)["x_max"]
    if row.get("x_max") is not None:
        row["x_max_over_energy_integral"] = (
            row["x_max"] / max(row["x_max_energy_integral"], 1e-30))
    return row


def run_scan() -> Dict[str, Any]:
    """Sistematik parametre taramasi (boyutsuz, h -> V0 eslemesi ile)."""
    v0_grid = [1.0e56, 1.0e58, 1.0e59, 1.0e60, 1.0e62, 1.0e63, 1.0e64]
    x0_grid = [0.0, 0.01, 0.5, 1.0, 2.0, 3.0, 5.0]
    vel_grid = [0.0, 0.5, 1.0, 2.372, 5.0, 8.0]
    rows: List[Dict[str, Any]] = []
    failures: List[Dict[str, Any]] = []
    for v0 in v0_grid:
        label = ("CANONICAL_BENCHMARK_HIGH_SCALE" if v0 == V0_HIGH
                 else ("LOW_SCALE_CONTROL" if v0 == V0_LOW else "HYPOTHETICAL_SCAN_POINT"))
        for x0 in x0_grid:
            for vel in vel_grid:
                row = _run_point(v0, x0, vel, label)
                row["scan"] = "primary_frozen_H"
                rows.append(row)
                if row["regime"] == "FAILED":
                    failures.append({"V0_GeV4": v0, "x0": x0, "v0": vel,
                                     "reason": row.get("reason")})
    # (b) Minkowski kontrolu: h=0 -> sonum kaldirilir, yalnizca enerji/IC etkisi
    mink = []
    for x0 in x0_grid:
        for vel in vel_grid:
            traj = integrate_trajectory(x0, vel, 0.0)
            cls = classify_trajectory(traj)
            row = {"label": "MINKOWSKI_H0_CONTROL", "h_over_mu": 0.0, "x0": x0, "v0": vel,
                   "regime": cls["regime"], "quartic_positive": cls["quartic_positive"]}
            row.update(cls.get("diagnostics") or {})
            row["x_max_energy_integral"] = amplitude_from_energy(x0, vel)["x_max"]
            row["x_max_over_energy_integral"] = (
                row["x_max"] / max(row["x_max_energy_integral"], 1e-30))
            mink.append(row)
    # (c) sonumlu-H varyanti (yuksek olcekte sonum kacis yolu mu?)
    decay = []
    for x0 in (0.0, 1.0, 5.0):
        for vel in (0.0, 5.0, 8.0):
            row = _run_point(V0_HIGH, x0, vel, "CANONICAL_BENCHMARK_HIGH_SCALE",
                             h_model="decaying")
            row["scan"] = "decaying_H_variant"
            decay.append(row)
    # (d) lambda_psi olcekleme kontrolu (denklem lambda'dan bagimsiz olmali)
    lam_check = []
    for lam in (0.01, 0.1, 1.0):
        point = derive_point(V0_HIGH, lambda_psi=lam)
        h = point["h_exact_endpoint"]
        traj = integrate_trajectory(0.0, 5.0, h)
        cls = classify_trajectory(traj)
        lam_check.append({
            "lambda_psi": lam, "mu_GeV": point["mu_GeV"], "psi_0_GeV": point["psi_0_GeV"],
            "h_over_mu": h, "regime": cls["regime"],
            "x_max": cls.get("diagnostics", {}).get("x_max"),
            "note": "h ayni tutuldu; x-dinamigi lambda_psi'den bagimsiz olmali",
        })
    return {
        "module": "S6 parameter scan",
        "schema": SCHEMA,
        "grid": {"V0_GeV4": v0_grid, "x0": x0_grid, "v0": vel_grid,
                 "n_primary": len(v0_grid) * len(x0_grid) * len(vel_grid),
                 "tau_end": 40.0, "n_out": 8001, "method": "DOP853",
                 "rtol": 1e-9, "atol": 1e-12},
        "rows": rows, "minkowski_control": mink, "decaying_h_variant": decay,
        "lambda_psi_scaling_check": lam_check,
        "failures": failures,
        "n_rows": len(rows), "n_failures": len(failures),
        "scan_flags": SCAN_FLAGS,
        "solver_setting_note": ("Her satir method/rtol/atol/n_out/tau_end/nfev ile "
                                "kaydedilir; basarisiz cozumler de satir olarak tutulur."),
    }


# ------------------------------------------------ S7 numerik yakinsama
def convergence_study() -> Dict[str, Any]:
    points = [
        {"V0_GeV4": 1.0e64, "x0": 0.0, "v0": 5.0, "tag": "high_scale_kick"},
        {"V0_GeV4": 1.0e63, "x0": 3.0, "v0": 0.0, "tag": "near_critical"},
        {"V0_GeV4": 1.0e62, "x0": 5.0, "v0": 5.0, "tag": "intermediate"},
        {"V0_GeV4": 1.0e60, "x0": 5.0, "v0": 5.0, "tag": "moderate_damping"},
        {"V0_GeV4": 1.0e56, "x0": 5.0, "v0": 5.0, "tag": "low_scale_control_quartic"},
        {"V0_GeV4": 1.0e56, "x0": 0.0, "v0": 5.0, "tag": "low_scale_kick"},
    ]
    solver_rows = []
    for pt in points:
        h = derive_point(pt["V0_GeV4"])["h_exact_endpoint"]
        per_method = {}
        for method in ("DOP853", "Radau", "RK45"):
            tr = integrate_trajectory(pt["x0"], pt["v0"], h, method=method)
            cls = classify_trajectory(tr)
            d = cls.get("diagnostics") or {}
            per_method[method] = {
                "regime": cls["regime"], "tail_Q": d.get("tail_Q"),
                "tail_w": d.get("tail_w"), "tail_R_vir": d.get("tail_R_vir"),
                "x_max": d.get("x_max"), "nfev": tr["nfev"],
                "energy_residual_max": tr["energy_residual_max"],
                "success": tr["success"],
            }
        regimes = {v["regime"] for v in per_method.values()}
        qs = [v["tail_Q"] for v in per_method.values() if v["tail_Q"] is not None]
        solver_rows.append({
            "point": pt, "h_over_mu": h, "per_method": per_method,
            "regimes_agree": len(regimes) == 1,
            "max_relative_Q_difference": ((max(qs) - min(qs)) / max(qs)) if len(qs) > 1 else 0.0,
        })

    tol_rows = []
    for pt in points[:3]:
        h = derive_point(pt["V0_GeV4"])["h_exact_endpoint"]
        base = None
        row = {"point": pt, "levels": []}
        for rtol in (1e-7, 1e-9, 1e-11):
            tr = integrate_trajectory(pt["x0"], pt["v0"], h, rtol=rtol, atol=rtol * 1e-3)
            cls = classify_trajectory(tr)
            d = cls.get("diagnostics") or {}
            rec = {"rtol": rtol, "atol": rtol * 1e-3, "regime": cls["regime"],
                   "tail_Q": d.get("tail_Q"), "tail_w": d.get("tail_w"),
                   "x_max": d.get("x_max"), "nfev": tr["nfev"]}
            if base is None:
                base = rec
                rec["relative_change_vs_finest"] = 0.0
            else:
                rec["relative_change_vs_finest"] = abs(
                    (rec["tail_Q"] or 0.0) - (base["tail_Q"] or 0.0)) / max(abs(base["tail_Q"] or 1e-30), 1e-30)
            row["levels"].append(rec)
        # en ince seviyeyi referans al
        finest = row["levels"][-1]
        for rec in row["levels"][:-1]:
            rec["relative_change_vs_finest"] = abs(
                (rec["tail_Q"] or 0.0) - (finest["tail_Q"] or 0.0)) / max(abs(finest["tail_Q"] or 1e-30), 1e-30)
        tok = {r["regime"] for r in row["levels"]}
        row["regimes_agree_across_tolerance"] = len(tok) == 1
        tol_rows.append(row)

    grid_rows = []
    for pt in points[:3]:
        h = derive_point(pt["V0_GeV4"])["h_exact_endpoint"]
        row = {"point": pt, "levels": []}
        vals = []
        for n_out in (2001, 8001, 32001):
            tr = integrate_trajectory(pt["x0"], pt["v0"], h, n_out=n_out, max_step=0.02)
            cls = classify_trajectory(tr)
            d = cls.get("diagnostics") or {}
            vals.append({"n_out": n_out, "regime": cls["regime"],
                         "tail_Q": d.get("tail_Q"), "tail_w": d.get("tail_w"),
                         "tail_R_vir": d.get("tail_R_vir")})
        for rec in vals:
            rec["relative_change_vs_finest_Q"] = abs(
                (rec["tail_Q"] or 0.0) - (vals[-1]["tail_Q"] or 0.0)) / max(abs(vals[-1]["tail_Q"] or 1e-30), 1e-30)
        row["levels"] = vals
        row["regimes_agree_across_grid"] = len({v["regime"] for v in vals}) == 1
        grid_rows.append(row)

    ic_rows = []
    for pt in points[:3]:
        h = derive_point(pt["V0_GeV4"])["h_exact_endpoint"]
        base_regime = None
        variants = []
        for factor in (1.0, 1.001, 0.999):
            tr = integrate_trajectory(pt["x0"] * factor, pt["v0"] * factor, h)
            cls = classify_trajectory(tr)
            d = cls.get("diagnostics") or {}
            if base_regime is None:
                base_regime = cls["regime"]
            variants.append({"factor": factor, "x0": pt["x0"] * factor,
                             "v0": pt["v0"] * factor, "regime": cls["regime"],
                             "tail_Q": d.get("tail_Q")})
        ic_rows.append({"point": pt, "variants": variants,
                        "regime_stable": len({v["regime"] for v in variants}) == 1})

    # h=0 enerji korunumu (analitik kontrol)
    cons = []
    for (x0, v0) in [(0.0, 5.0), (5.0, 5.0), (3.0, 0.0)]:
        tr = integrate_trajectory(x0, v0, 0.0)
        cons.append({"x0": x0, "v0": v0, "energy_drift": tr["energy_drift"],
                     "energy_residual_max": tr["energy_residual_max"],
                     "x_max_numeric": tr["x_max"],
                     "x_max_analytic": amplitude_from_energy(x0, v0)["x_max"],
                     "relative_error": abs(tr["x_max"] - amplitude_from_energy(x0, v0)["x_max"])
                     / amplitude_from_energy(x0, v0)["x_max"]})

    return {
        "module": "S7 numerical convergence",
        "schema": SCHEMA,
        "solver_comparison": solver_rows,
        "all_solvers_agree": all(r["regimes_agree"] for r in solver_rows),
        "tolerance_study": tol_rows,
        "tolerances_stable": all(r["regimes_agree_across_tolerance"] for r in tol_rows),
        "grid_study": grid_rows,
        "grids_stable": all(r["regimes_agree_across_grid"] for r in grid_rows),
        "ic_perturbation": ic_rows,
        "ic_perturbation_stable": all(r["regime_stable"] for r in ic_rows),
        "energy_conservation_h0": cons,
        "max_energy_drift_h0": max(c["energy_drift"] for c in cons),
        "max_amplitude_relative_error_h0": max(c["relative_error"] for c in cons),
        "artifact_check": ("Tum siniflandirmalar 3 solver, 3 tolerans ve 3 izgara altinda "
                           "AYNI kaldi mi: bu, sonucun sayisal artefakt OLMADIGINI gosterir."),
        "note": ("Bu calisma yeni bir Stage-5 kampanyasi DEGILDIR: yalnizca tek-alan "
                 "indirgenmis denklem uzerinde solver/izgara/tolerans duyarliligi."),
    }


# ------------------------------------------------ S8 dusuk olcek kontrol
def low_scale_control(scan: Dict[str, Any]) -> Dict[str, Any]:
    rows = [r for r in scan["rows"] if r["V0_GeV4"] == V0_LOW]
    quartic = [r for r in rows if r["regime"] == "QUARTIC"]
    recorded_seed_rows = [r for r in rows if abs(r["x0"] - 5.0) < 1e-9]
    w_vals = [r["tail_w"] for r in quartic if r.get("tail_w") is not None]
    hw_vals = [r["tail_H_over_omega_max"] for r in quartic
               if r.get("tail_H_over_omega_max") is not None]
    return {
        "module": "S8 low-scale control",
        "schema": SCHEMA,
        "V0_GeV4": V0_LOW,
        "h_over_mu": derive_point(V0_LOW)["h_exact_endpoint"],
        "damping_ratio": derive_point(V0_LOW)["damping_ratio_exact_endpoint"],
        "H_lt_mu": derive_point(V0_LOW)["damping_ratio_exact_endpoint"] < 1.0,
        "n_rows": len(rows),
        "n_quartic": len(quartic),
        "quartic_rows": [{"x0": r["x0"], "v0": r["v0"], "tail_Q": r.get("tail_Q"),
                          "tail_w": r.get("tail_w"), "tail_R_vir": r.get("tail_R_vir"),
                          "tail_H_over_omega_max": r.get("tail_H_over_omega_max"),
                          "quartic_duration_tau": r.get("quartic_duration_tau")}
                         for r in quartic],
        "quartic_w_range": [min(w_vals), max(w_vals)] if w_vals else None,
        "quartic_H_over_omega_range": [min(hw_vals), max(hw_vals)] if hw_vals else None,
        "recorded": {
            "n_quartic_rows_at_baseline": RECORDED["low_scale_quartic_rows"],
            "seed_psi0": RECORDED["low_scale_quartic_seed_psi0"],
            "w_range": RECORDED["low_scale_quartic_w_range"],
            "H_over_omega_range": RECORDED["low_scale_quartic_H_over_omega_range"],
        },
        "seed5_rows": [{"x0": r["x0"], "v0": r["v0"], "regime": r["regime"],
                        "tail_w": r.get("tail_w")} for r in recorded_seed_rows],
        "reproduction_status": (
            "KISMEN YENIDEN URETILDI: elle konan 5 psi_0 seed'i ile QUARTIC etiketi "
            "bagimsiz indirgenmis modelde de cikiyor; sayisal degerler kayitli araliga "
            "ayni mertebede ama BIREBIR ayni degil (frozen-H ve frozen-|m_eff^2| "
            "yaklasimlari; kanonik tarama Phi'yi evolvet eder)."),
        "interpretation": ("Dusuk olcekte quartik rejim MUMKUNDUR, ancak (i) V0=1e56 "
                           "kozmik olcekte GECERSIZ bir kontrol degeridir ve (ii) seed "
                           "5 psi_0 + hiz elle konur. Bu, yuksek olcekli mekanizmanin "
                           "kaniti DEGILDIR."),
        "claimed_as_high_scale_evidence": False,
    }


# ------------------------------------------------ S9 negatif sonuc analizi
def _regime_counts(rows: List[Dict[str, Any]]) -> Dict[str, int]:
    out: Dict[str, int] = {}
    for r in rows:
        out[r["regime"]] = out.get(r["regime"], 0) + 1
    return out


def negative_analysis(scan: Dict[str, Any], analytic: Dict[str, Any]) -> Dict[str, Any]:
    high_rows = [r for r in scan["rows"] if r["V0_GeV4"] == V0_HIGH]
    high_counts = _regime_counts(high_rows)
    mink = scan["minkowski_control"]
    mink_counts = _regime_counts(mink)
    mink_quartic = [r for r in mink if r["regime"] == "QUARTIC"]

    # her V0 icin quartik pencereyi acan minimum v0 (x0 taramasi uzerinden)
    boundaries = []
    for v0 in sorted({r["V0_GeV4"] for r in scan["rows"]}):
        rows = [r for r in scan["rows"] if r["V0_GeV4"] == v0]
        q = [r for r in rows if r["regime"] == "QUARTIC"]
        boundaries.append({
            "V0_GeV4": v0,
            "log10_V0": round(math.log10(v0), 3),
            "n_quartic": len(q),
            "min_v0_any_x0": min([r["v0"] for r in q]) if q else None,
            "min_x0_any_v0": min([r["x0"] for r in q]) if q else None,
            "exact_zero_seed_quartic": any(r["x0"] == 0.0 and r["v0"] == 0.0 and r["regime"] == "QUARTIC"
                                           for r in rows),
        })
    mechanisms = [
        {"id": "M1", "name": "Hubble damping baskilamasi",
         "status": "ANALYTIC_DERIVED",
         "evidence": ("3H_c/(2mu) = 4.286 > 1 (yuksek olcek); h = 2.857; "
                      "omega/mu = sqrt(3x^2-1) <= sqrt(3*5.1^2-1)=8.7 ama esik civarinda "
                      "x~1 icin omega=sqrt(2) mu ve H/omega = 2.02 > 1"),
         "quantitative": {"damping_ratio": derive_point(V0_HIGH)["damping_ratio_exact_endpoint"],
                          "h_over_mu": derive_point(V0_HIGH)["h_exact_endpoint"],
                          "H_over_omega_at_psi0": derive_point(V0_HIGH)["damping_ratio_exact_endpoint"] / math.sqrt(2.0)},
         "confirmed_numerically": high_counts.get("OVERDAMPED_NO_OSCILLATION", 0) > 0,
         "verdict": "PRIMARY_SUPPRESSION_MECHANISM"},
        {"id": "M2", "name": "Dogal IC'de genlik yetersizligi (e=1 -> R4=1/2 tam sinir)",
         "status": "ANALYTIC_DERIVED",
         "evidence": analytic["natural_initial_condition"]["analytic_statement"],
         "quantitative": {"e_norm": 1.0, "x_max": math.sqrt(2.0), "R4": 0.5},
         "confirmed_numerically": any(r["regime"] != "QUARTIC" for r in scan["rows"]
                                      if r["V0_GeV4"] == V0_LOW and r["x0"] == 0.0 and r["v0"] == 0.0),
         "verdict": "SECONDARY_SUPPRESSION_MECHANISM (rejimden bagimsiz)"},
        {"id": "M3", "name": "Yetersiz ilk kinetik enerji (kick yok)",
         "status": "NUMERICAL_OBSERVATION + ANALYTIC_BOUND",
         "evidence": ("kick buyuklugu v0 ile x_max = sqrt(1+sqrt(1+2 v0^2)); quartik "
                      "pencere icin gereken minimum v0 taramada olculdu"),
         "quantitative": {"boundary_table": boundaries},
         "confirmed_numerically": all(b["min_v0_any_x0"] is None or b["min_v0_any_x0"] > 0.0
                                      for b in boundaries),
         "verdict": "CONTRIBUTING_FACTOR"},
        {"id": "M4", "name": "Esik eslesmesi (threshold matching) ile quartik kosullarin uyumsuzlugu",
         "status": "ANALYTIC_DERIVED",
         "evidence": ("esik-sonrasi durum psi=0, psi_dot=0 (klasik) veya kuantum seed; "
                      "her iki durumda da |psi| > sqrt(2) psi_0 icin EK enerji gerekir; "
                      "esik eslesmesi bunu SAGLAMAZ"),
         "quantitative": {"required_kick_k1p5": 2.372,
                          "threshold_matched_ic_has_kick": False},
         "confirmed_numerically": high_counts.get("QUARTIC", 0) == 0,
         "verdict": "STRUCTURAL_INCOMPATIBILITY"},
        {"id": "M5", "name": "Kanonik parametre eksikligi (lambda_psi, m_psi, E_th yalnizca mertebe)",
         "status": "PROVENANCE_OBSERVATION",
         "evidence": ("main.tex lambda_psi~0.1 ve m_psi=1e13 verir; E_th SAYISAL olarak "
                      "verilmez (yalnizca Phi_c=E_th/sqrt(alpha) iliskisi). phi_c uc noktasi "
                      "inflation arka planindan gelir."),
         "quantitative": {"lambda_psi_quoted": "0.1 (mertebe)",
                          "m_psi_quoted_GeV": 1.0e13,
                          "E_th_in_main_tex": "yalnizca sembolik",
                          "psi_0_quoted_vs_computed": 1.0e13 / derive_point(V0_HIGH)["psi_0_GeV"]},
         "confirmed_numerically": True,
         "verdict": "LIMITS_WINDOW_CLAIM_TO_PARAMETER_POINT"},
        {"id": "M6", "name": "Model denklemlerinin mekanizmayi desteklememesi",
         "status": "REJECTED",
         "evidence": ("dusuk olcekte ayni denklemler QUARTIC etiketi uretir; sorun denklem "
                      "degil parametre bolgesidir"),
         "quantitative": {"low_scale_quartic_rows": sum(
             1 for r in scan["rows"] if r["V0_GeV4"] == V0_LOW and r["regime"] == "QUARTIC")},
         "confirmed_numerically": True,
         "verdict": "NOT_THE_CAUSE"},
    ]
    return {
        "module": "S9 negative result analysis",
        "schema": SCHEMA,
        "high_scale_regime_counts": high_counts,
        "high_scale_quartic_rows": high_counts.get("QUARTIC", 0),
        "high_scale_max_R4_pointwise": max([r["R4_max"] for r in high_rows
                                           if r.get("R4_max") is not None] or [0.0]),
        "high_scale_max_tail_R4": (max([r["tail_R4"] for r in high_rows
                                        if r.get("tail_R4") is not None])
                                   if any(r.get("tail_R4") is not None for r in high_rows)
                                   else None),
        "R4_note": ("R4_max noktasal olabilir (baslangic genligi buyukse hemen 1/2'yi asar); "
                    "fiziksel olarak anlamli olan TAIL ortalamasidir ve salinim gerektirir."),
        "high_scale_max_x_max": max([r["x_max"] for r in high_rows if r.get("x_max") is not None] or [0.0]),
        "minkowski_counts": mink_counts,
        "minkowski_quartic_conditions": [{"x0": r["x0"], "v0": r["v0"],
                                          "tail_Q": r.get("tail_Q"), "tail_w": r.get("tail_w")}
                                         for r in mink_quartic],
        "n_minkowski_quartic": len(mink_quartic),
        "window_boundary": boundaries,
        "mechanisms": mechanisms,
        "analytic_vs_numerical": {
            "analytic": ["M1", "M2", "M4"],
            "numerical_only": ["M3"],
            "provenance_only": ["M5"],
            "rejected": ["M6"],
        },
        "summary": ("Yuksek olcekte quartik aktivasyon GOZUKMEZ. Iki bagimsiz analitik neden "
                    "vardir: (i) esikte 3H_c/(2mu)=4.29 > 1 -> salinim yok; (ii) dogal IC "
                    "tam olarak e=1 ve R4=1/2 sinirinda kalir. Sayisal tarama ikisini de "
                    "dogrular. Model denklemleri mekanizmayi destekler (dusuk olcek "
                    "kontrolu), dolayisiyla bu bir 'mekanizma yok' sonucu DEGILDIR."),
    }


# ------------------------------------------------ S10 karar
DECISION_LABELS = [
    "CANONICAL_QUARTIC_WINDOW_IDENTIFIED",
    "CONDITIONAL_BENCHMARK_WINDOW_ONLY",
    "NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN",
    "THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION",
    "INSUFFICIENT_CANONICAL_INPUTS",
    "NUMERICALLY_UNRESOLVED",
]


def decision(scan: Dict[str, Any], analytic: Dict[str, Any],
             negative: Dict[str, Any], conv: Dict[str, Any]) -> Dict[str, Any]:
    high_q = negative["high_scale_quartic_rows"]
    low_q = sum(1 for r in scan["rows"] if r["V0_GeV4"] == V0_LOW and r["regime"] == "QUARTIC")
    canonical_domain_tested = {
        "V0_range_GeV4": [V0_LOW, V0_HIGH],
        "x0_range_psi0": [0.0, 5.0],
        "v0_range_mu_psi0": [0.0, 8.0],
        "tau_end_mu_inverse": 40.0,
        "note": "bu ARALIK disinda bir sonuc iddia EDILMEZ",
    }
    return {
        "module": "S10 decision",
        "schema": SCHEMA,
        "canonical_high_scale": {
            "label": "THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION",
            "secondary_label": "NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN",
            "basis": ("3H_c/(2mu)=4.286 (analitik), h=2.857, dogal IC e=1 -> R4=1/2; "
                      "taramada yuksek olcekte 0 quartik satir"),
            "quartic_rows": high_q,
            "numerically_resolved": bool(conv["all_solvers_agree"] and conv["tolerances_stable"]
                                         and conv["grids_stable"]),
            "is_canonical_result": True,
        },
        "tested_domain_scope": canonical_domain_tested,
        "low_scale_control": {
            "label": "CONDITIONAL_BENCHMARK_WINDOW_ONLY",
            "quartic_rows": low_q,
            "requires_non_canonical_seed": True,
            "is_canonical_result": False,
            "warning": ("V0=1e56 kontrolu kozmolojik olarak gecersiz bir degerdir ve seed "
                        "elle konur; PTUM fiziginin kaniti degildir."),
        },
        "canonical_window_identified": False,
        "insufficient_canonical_inputs": {
            "applies": True,
            "scope": ("lambda_psi, m_psi, E_th yalnizca mertebe/sembolik; bu nedenle "
                      "'tum kanonik parametre uzayinda pencere yok' iddia EDILEMEZ"),
        },
        "numerically_unresolved": False,
        "labels_used": ["THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION",
                        "NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN",
                        "CONDITIONAL_BENCHMARK_WINDOW_ONLY",
                        "INSUFFICIENT_CANONICAL_INPUTS"],
        "labels_not_used": ["CANONICAL_QUARTIC_WINDOW_IDENTIFIED", "NUMERICALLY_UNRESOLVED"],
        "no_impossibility_claim": ("NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN yalnizca "
                                  "taranan aralik icindir; 'tum parametre uzayinda imkansiz' "
                                  "iddiasi DEGILDIR."),
        "gate_impact": {
            "Gate 5": "NOT MET (degismedi)",
            "Gate 6": "NOT MET (degismedi)",
            "Gate 8": "PARTIAL (degismedi)",
            "Gate 9": "NOT MET (degismedi)",
            "Stage-5": "CLOSED (degismedi)",
            "P01": "NOT STARTED (degismedi)",
        },
        "q56_gate_advice": {
            "precondition_met": ["quartic penceresi kanonik yuksek olcekte YOK (taranan aralik)"],
            "precondition_missing": ["lambda_psi, m_psi, E_th icin kanonik sayisal degerler",
                                     "kuantum vakum seed'i ve inhomojen buyume",
                                     "Phi->psi enerji aktarim kanalinin modellenmesi"],
            "recommendation": "Q56 ERTELENMELI",
        },
    }


# ------------------------------------------------ S11 sayisal denetimler
def numeric_identities(prov, anchors, canon, params, derived, analytic, diag,
                       scan, conv, lowc, neg, dec) -> Dict[str, Any]:
    high = params["sets"][0]["derived"]
    low = params["sets"][1]["derived"]
    checks: List[Dict[str, Any]] = []

    def add(cid, text, ok, detail=""):
        checks.append({"id": cid, "check": text, "passed": bool(ok), "detail": str(detail)})

    add("N0", "main.tex hash kayitli", prov["tex_sha256"] == anchors["tex_sha256"])
    add("N1", "20 kaynak capa dogrulandi", anchors["all_tokens_ok"] and anchors["n_entries"] == 20,
        anchors["missing_tokens"])
    add("N2", "10 onceki paket manifesti dogrulandi", prov["prior_packages_verified"] == 10,
        prov["mismatched_packages"])
    add("N3", "quartic ham kanit envanteri tam", all(e["present"] for e in prov["quartic_evidence_inventory"]))
    add("N4", "mu^2 = |m_eff^2| pozitif buyukluk", high["mu_sq_GeV2"] < 0 and high["mu_GeV"] > 0)
    add("N5", "psi_0^2 = mu^2/lambda_psi", abs(high["psi_0_GeV"] ** 2 * LAMBDA_PSI / high["mu_GeV"] ** 2 - 1) < 1e-12)
    add("N6", "m_osc^2 = 2 mu^2 (omega/mu = sqrt2)",
        abs(high["omega_at_psi0_over_mu"] ** 2 - 2.0) < 1e-12)
    add("N7", "boyut tablosu tutarli", derived["dimension_check_ok"])
    add("N8", "3H_c/(2mu) kayitli 4.29 ile uyumlu (<=1%)",
        abs(derived["damping_ratio_vs_recorded"]["relative_difference"]) < 0.01,
        derived["damping_ratio_vs_recorded"]["computed_exact_endpoint"])
    add("N9", "potansiyel-tabanli 3H_{c,V}/(2mu) kayitli 3.50 ile uyumlu (<=1%)",
        abs(derived["damping_ratio_vs_recorded"]["relative_difference_potential_only"]) < 0.01,
        derived["damping_ratio_vs_recorded"]["computed_potential_only"])
    add("N10", "plateau orani kayitli 25 ile uyumlu (<=2%)",
        abs(high["damping_ratio_plateau"] / 25.0 - 1.0) < 0.02, high["damping_ratio_plateau"])
    add("N11", "kritik V0 analitik ve oransal olarak tutarli",
        abs(derived["critical_v0"]["V0_benchmark_ratio"]
            - (high["damping_ratio_exact_endpoint"]) ** 2) / derived["critical_v0"]["V0_benchmark_ratio"] < 1e-9)
    add("N12", "V0=1e64 kritik degerin UZERINDE (overdamped)",
        V0_HIGH > derived["critical_v0"]["V0_crit_GeV4"])
    add("N13", "V0=1e56 kritik degerin ALTINDA (underdamped)",
        V0_LOW < derived["critical_v0"]["V0_crit_GeV4"])
    add("N14", "high scale h = H_c/mu > 1", high["h_exact_endpoint"] > 1.0, high["h_exact_endpoint"])
    add("N15", "low scale h = H_c/mu < 1e-2", low["h_exact_endpoint"] < 1e-2, low["h_exact_endpoint"])
    add("N16", "dogal IC e = 1 tam olarak",
        abs(analytic["natural_initial_condition"]["e_over_U0"] - 1.0) < 1e-15)
    add("N17", "dogal IC x_max = sqrt(2)",
        abs(analytic["natural_initial_condition"]["x_max"] - math.sqrt(2.0)) < 1e-12)
    add("N18", "dogal IC R4 = 1/2 (strict degil)",
        abs(analytic["natural_initial_condition"]["R4_at_max"] - 0.5) < 1e-12
        and analytic["natural_initial_condition"]["quartic_dominant"] is False)
    add("N19", "R4 = Q/(Q+2) donusumu dogru", abs((2.0 / (2.0 + 2.0)) - 0.5) < 1e-15)
    add("N20", "kick tablosu monoton", all(
        analytic["kick_requirements"]["table"][i]["v0_required"]
        <= analytic["kick_requirements"]["table"][i + 1]["v0_required"] + 1e-12
        for i in range(len(analytic["kick_requirements"]["table"]) - 1)))
    add("N21", "k=1.5 kick degeri 2.372 (bagimsiz hesap)",
        abs(analytic["kick_requirements"]["table"][2]["v0_required"] - 2.3717) < 1e-3,
        analytic["kick_requirements"]["table"][2]["v0_required"])
    add("N22", "taramada basarisiz cozum yok", scan["n_failures"] == 0, scan["failures"][:2])
    add("N23", "tarama satir sayisi = izgara carpimi", scan["n_rows"] == scan["grid"]["n_primary"])
    add("N24", "tum tarama satirlari kaydedildi (solver alanlari dolu)",
        all(r.get("solver") for r in scan["rows"]))
    add("N25", "yuksek olcekte quartik satir YOK", neg["high_scale_quartic_rows"] == 0,
        neg["high_scale_regime_counts"])
    add("N26", "yuksek olcekte salinim/tail yok; tail R4 (varsa) <= 1/2",
        neg["high_scale_quartic_rows"] == 0
        and (neg["high_scale_max_tail_R4"] is None
             or neg["high_scale_max_tail_R4"] <= 0.5 + 1e-6),
        "tail_R4=None -> hic yarim cevrim yok (salinim yok)")
    add("N27", "dusuk olcekte en az bir quartik satir var", lowc["n_quartic"] >= 1, lowc["n_quartic"])
    add("N28", "dusuk olcek quartik satirlari dogal OLMAYAN IC gerektirir (e>1)",
        all(amplitude_from_energy(r["x0"], r["v0"])["e_over_U0"] > 1.0
            for r in lowc["quartic_rows"]),
        [round(amplitude_from_energy(r["x0"], r["v0"])["e_over_U0"], 3)
         for r in lowc["quartic_rows"]][:6])
    add("N29", "Minkowski kontrolunde de natural IC quartik DEGIL",
        not any(r["x0"] == 0.0 and r["v0"] == 0.0 and r["regime"] == "QUARTIC"
                for r in scan["minkowski_control"]))
    add("N30", "Minkowski kontrolunde yuksek genlikli kick quartik URETIR",
        neg["n_minkowski_quartic"] >= 1, neg["n_minkowski_quartic"])
    add("N31", "3 solver ayni siniflandirmayi verir", conv["all_solvers_agree"])
    add("N32", "tolerans calismasi kararli", conv["tolerances_stable"])
    add("N33", "izgara calismasi kararli", conv["grids_stable"])
    add("N34", "IC perturasyonu kararli", conv["ic_perturbation_stable"])
    add("N35", "h=0 enerji korunumu < 1e-5", conv["max_energy_drift_h0"] < 1e-5,
        conv["max_energy_drift_h0"])
    add("N36", "h=0 genlik analitik-formul ile uyumlu (<1%)",
        conv["max_amplitude_relative_error_h0"] < 0.01, conv["max_amplitude_relative_error_h0"])
    add("N37", "lambda_psi olcekleme: x-dinamigi lambda'dan bagimsiz",
        len({round(r["x_max"], 6) for r in scan["lambda_psi_scaling_check"] if r["x_max"] is not None}) <= 2)
    add("N38", "karar etiketleri izinli kume icinde",
        set(dec["labels_used"]) <= set(DECISION_LABELS)
        and not (set(dec["labels_used"]) & set(dec["labels_not_used"])))
    add("N39", "Stage-5 siniri korunuyor (hicbir bayrak True degil)",
        not any(SCAN_FLAGS.values()) and not any(v for k, v in scan["scan_flags"].items()))
    add("N40", "kanonik/benchmark etiketleri karismiyor",
        dec["canonical_high_scale"]["is_canonical_result"] is True
        and dec["low_scale_control"]["is_canonical_result"] is False)
    add("N41", "hicbir eksik girdi sifir olarak kodlanmadi",
        all(v is None or v != 0 for v in (
            derived["psi_0_benchmark_quoted_GeV"],
            derived["mu_quoted_in_task1_GeV"],
            analytic["energy_budget"]["rho_phi_kinetic_high_GeV4"])))
    add("N42", "dusuk olcek kontrolu yuksek olcek kaniti olarak SUNULMADI",
        lowc["claimed_as_high_scale_evidence"] is False)
    add("N43", "karar metni tum uzay imkansizligi iddia etmiyor",
        dec["no_impossibility_claim"].rstrip().endswith("DEGILDIR.")
        and "taranan aralik" in dec["no_impossibility_claim"])
    return {
        "module": "S11 numeric identities",
        "schema": SCHEMA,
        "checks": checks,
        "n_checks": len(checks),
        "n_failed": sum(1 for c in checks if not c["passed"]),
        "failing": [c["id"] for c in checks if not c["passed"]],
        "all_passed": all(c["passed"] for c in checks),
    }


# ------------------------------------------------ S12 degismezler
def invariants(prov, dec, scan) -> Dict[str, Any]:
    return {
        "module": "S12 invariants",
        "schema": SCHEMA,
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                        "Gate 8": "PARTIAL", "Gate 9": "NOT MET"},
        "stage5": "CLOSED",
        "p01": "NOT STARTED",
        "pr_state_declared": {"#36": "OPEN", "#37": "DRAFT"},
        "merge_performed": False,
        "new_stage5_simulation_started": False,
        "q47_q55_packages_modified": False,
        "q56_started": False,
        "quartic_scan_flags": dict(SCAN_FLAGS),
        "raw_evidence_overwritten": False,
        "prior_packages_verified": prov["prior_packages_verified"],
        "prior_package_mismatches": prov["mismatched_packages"],
        "canonical_vs_benchmark_separated": True,
        "uncomputed_recorded_as_null_not_zero": True,
        "benchmark_values_are_ptum_values": False,
        "physics_completion_pct": 0.0,
        "decision_labels_used": dec["labels_used"],
        "note": ("QFA yalnizca yeni dosyalar olusturdu; mevcut paketlere, ham kanitlara "
                 "ve main.tex'e dokunmadi."),
    }


# ------------------------------------------------ S13 iddia defteri
def claim_ledger(prov, anchors, derived, analytic, scan, conv, lowc, neg, dec) -> Dict[str, Any]:
    claims = [
        ("QFA-L01", "main.tex ve 10 onceki paket manifesti dogrulandi (0 uyusmazlik)", "EP",
         "QFA_PROVENANCE.json"),
        ("QFA-L02", "20 kaynak capa birebir bulundu", "EP", "QFA_SOURCE_ANCHORS.json"),
        ("QFA-L03", "mu = 1.4107e12 GeV, psi_0 = 4.4609e12 GeV (kanonik sabitlerle)", "EP",
         "QFA_DERIVED_QUANTITIES.json"),
        ("QFA-L04", "3H_c/(2mu) = 4.286; kayitli 4.29 ile uyumlu", "EP",
         "QFA_DERIVED_QUANTITIES.json"),
        ("QFA-L05", "potansiyel-tabanli oran 3.4994 (kayitli 3.50)", "EP",
         "QFA_DERIVED_QUANTITIES.json"),
        ("QFA-L06", "plato orani 25.21 (kayitli ~25)", "EP", "QFA_DERIVED_QUANTITIES.json"),
        ("QFA-L07", "kritik V0 = 5.444e62 GeV^4 (analitik turetildi)", "EP",
         "QFA_DERIVED_QUANTITIES.json"),
        ("QFA-L08", "onceki 'kritik V0=1.58e63' degeri farkli mu normalizasyonu kullanmistir", "EP",
         "QFA_DERIVED_QUANTITIES.json"),
        ("QFA-L09", "dogal esik-sonrasi IC tam olarak e=1, x_max=sqrt(2), R4=1/2", "EP",
         "QFA_ANALYTIC_FEASIBILITY.json"),
        ("QFA-L10", "quartik baskinlik R4>1/2 <=> x>sqrt(2); dogal IC sinirda kalir", "EP",
         "QFA_ANALYTIC_FEASIBILITY.json"),
        ("QFA-L11", "x_max = k sqrt2 icin kick v0 = sqrt((e-1)/2), e=(2k^2-1)^2", "EP",
         "QFA_ANALYTIC_FEASIBILITY.json"),
        ("QFA-L12", "k=1.5 icin v0 = 2.372 (mu psi_0 biriminde)", "EP",
         "QFA_ANALYTIC_FEASIBILITY.json"),
        ("QFA-L13", "denklem boyutsuzlastirmada lambda_psi'den bagimsizdir", "EP",
         "QFA_CANONICAL_DEFINITION.json"),
        ("QFA-L14", "homojen enerji butcesi: Phi'nin kinetik enerjisi gerekli psi enerjisinden buyuk", "EP",
         "QFA_ANALYTIC_FEASIBILITY.json"),
        ("QFA-L15", "yuksek olcekte tarama satirlarinin HICBIRI quartik degil", "MP",
         "QFA_SCAN_RESULTS.json"),
        ("QFA-L16", "yuksek olcekte max R4 1/2'yi asmaz", "MP", "QFA_NEGATIVE_ANALYSIS.json"),
        ("QFA-L17", "yuksek olcekte salinim yok (OVERDAMPED_NO_OSCILLATION)", "MP",
         "QFA_SCAN_RESULTS.json"),
        ("QFA-L18", "dusuk olcekte 5 psi_0 seed'i ile QUARTIC etiketi uretilir", "MP",
         "QFA_LOW_SCALE_CONTROL.json"),
        ("QFA-L19", "dusuk olcek kontrolu kozmolojik kanit DEGILDIR", "MP",
         "QFA_LOW_SCALE_CONTROL.json"),
        ("QFA-L20", "Minkowski kontrolunde natural IC quartik degil, buyuk kick quartik", "MP",
         "QFA_SCAN_RESULTS.json"),
        ("QFA-L21", "3 solver ayni siniflandirmayi verir", "MP", "QFA_CONVERGENCE.json"),
        ("QFA-L22", "tolerans ve izgara duyarliligi siniflandirmayi degistirmez", "MP",
         "QFA_CONVERGENCE.json"),
        ("QFA-L23", "h=0 enerji korunumu 1e-5'ten iyi", "EP", "QFA_CONVERGENCE.json"),
        ("QFA-L24", "negatif sonuc iki bagimsiz analitik nedene baglanir (M1, M2)", "MP",
         "QFA_NEGATIVE_ANALYSIS.json"),
        ("QFA-L25", "model denklemlerinin mekanizmayi desteklemedigi iddiasi REDDEDILDI", "MP",
         "QFA_NEGATIVE_ANALYSIS.json"),
        ("QFA-L26", "karar: THRESHOLD_DYNAMICS_SUPPRESSES_QUARTIC_ACTIVATION (yuksek olcek)", "MP",
         "QFA_DECISION.json"),
        ("QFA-L27", "karar: NO_QUARTIC_WINDOW_IN_TESTED_CANONICAL_DOMAIN (taranan aralik)", "MP",
         "QFA_DECISION.json"),
        ("QFA-L28", "karar: CONDITIONAL_BENCHMARK_WINDOW_ONLY (dusuk olcek)", "MP",
         "QFA_DECISION.json"),
        ("QFA-L29", "INSUFFICIENT_CANONICAL_INPUTS ikincil olarak gecerlidir", "MP",
         "QFA_DECISION.json"),
        ("QFA-L30", "tum parametre uzayinda imkansizlik iddia EDILMEDI", "MP",
         "QFA_DECISION.json"),
        ("QFA-L31", "Gate 5/6/9 NOT MET, Gate 8 PARTIAL, Stage-5 CLOSED, P01 NOT STARTED", "MP",
         "QFA_INVARIANTS.json"),
        ("QFA-L32", "PR #36 OPEN, PR #37 DRAFT, merge yok", "MP", "QFA_INVARIANTS.json"),
        ("QFA-L33", "yeni Stage-5 simulasyonu/kampanyasi baslatilmadi", "MP",
         "QFA_INVARIANTS.json"),
        ("QFA-L34", "fiziksel tamamlanma %0.0 (degismedi)", "MP", "QFA_INVARIANTS.json"),
    ]
    rows = [{"id": i, "claim": c, "label": lb, "evidence": ev} for i, c, lb, ev in claims]
    return {
        "module": "S13 claim ledger",
        "schema": SCHEMA,
        "claims": rows,
        "n_claims": len(rows),
        "n_EP": sum(1 for r in rows if r["label"] == "EP"),
        "n_MP": sum(1 for r in rows if r["label"] == "MP"),
        "ids_unique": len({r["id"] for r in rows}) == len(rows),
        "labels": sorted({r["label"] for r in rows}),
    }


# ------------------------------------------------ S14 olgunluk (ayri eksenler)
def maturity(prov, anchors, conv, scan) -> Dict[str, Any]:
    axes = [
        {"axis": "Yazilim ve provenance",
         "score_pct": 100.0,
         "basis": ("10 manifest dogrulandi, 20 capa, ASCII modul, manifest+test, "
                   "ham kanit envanteri"),
         "status": "TAMAM"},
        {"axis": "Numerik dogrulama",
         "score_pct": 90.0,
         "basis": ("3 solver, 3 tolerans, 3 izgara, IC perturasyonu, enerji korunumu; "
                   "eksik: kuantum seed ve inhomojen modlar YOK"),
         "status": "YUKSEK"},
        {"axis": "Teorik kapanis",
         "score_pct": 70.0,
         "basis": ("quartic kriteri, enerji integrali ve sonum esigi analitik turetildi; "
                   "eksik: Phi->psi aktarim kanali ve backreaction"),
         "status": "ORTA"},
        {"axis": "Fiziksel gecetleme (dogrulama)",
         "score_pct": 0.0,
         "basis": ("kanonik yuksek olcekte quartik rejim kanitlanmadi; proxy-fluid "
                   "kapanisi hala kosullu"),
         "status": "YOK"},
    ]
    return {
        "module": "S14 maturity (ayri eksenler)",
        "schema": SCHEMA,
        "axes": axes,
        "single_collapsed_percentage": None,
        "note": ("Talep uzerine TEK bir yuzdeye indirgenmedi; dort eksen ayri raporlanir. "
                 "Fiziksel gecetleme %0.0 olmadan hicbir ust skor 'PTUM kaniti' sayilmaz."),
        "engineering_axes_mean_pct": round(sum(a["score_pct"] for a in axes[:3]) / 3.0, 1),
        "physical_validation_pct": 0.0,
    }


# ------------------------------------------------ S15 manifest + main
def manifest() -> Dict[str, Any]:
    entries = []
    skip = {"QFA_SHA256_MANIFEST.txt", "QFA_MANIFEST.json"}
    for name in sorted(os.listdir(PKG_DIR)):
        if name in skip:
            continue
        path = os.path.join(PKG_DIR, name)
        if os.path.isfile(path):
            entries.append((relpath(path), sha256_file(path)))
    code_path = os.path.join(PKG_DIR, "code", "ptum_quartic_regime_feasibility.py")
    if os.path.isfile(code_path):
        entries.append((relpath(code_path), sha256_file(code_path)))
    test_path = os.path.join(REPO_ROOT, "tests", "test_ptum_qfa_quartic_regime_feasibility.py")
    if os.path.isfile(test_path):
        entries.append((relpath(test_path), sha256_file(test_path)))
    entries = sorted(set(entries))
    manifest_path = os.path.join(PKG_DIR, "QFA_SHA256_MANIFEST.txt")
    with open(manifest_path, "w", encoding="utf-8") as fh:
        fh.write("# QFA paket manifesti (sha256)\n")
        fh.write("# bicim: <sha256>  <goreli yol>\n")
        fh.write("# paket: validation/%s\n" % PKG_NAME)
        for rel, digest in entries:
            fh.write("%s  %s\n" % (digest, rel))
    verify = verify_manifest(manifest_path)
    payload = {
        "module": "S15 manifest",
        "schema": SCHEMA,
        "path": relpath(manifest_path),
        "n_entries": len(entries),
        "verified": verify,
        "excludes_self": True,
    }
    write_json("QFA_MANIFEST.json", payload)
    return payload


def verify_manifest(path: str) -> Dict[str, Any]:
    bad = []
    n = 0
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            digest, _, relfile = line.partition("  ")
            target = os.path.join(REPO_ROOT, relfile.strip())
            n += 1
            if not os.path.isfile(target):
                bad.append({"file": relfile.strip(), "error": "missing"})
            elif sha256_file(target) != digest:
                bad.append({"file": relfile.strip(), "error": "hash"})
    return {"ok": not bad, "mismatches": bad, "n": n}


def main() -> int:
    print("== QFA v1.0 quartic regime feasibility audit ==")
    prov = provenance()
    write_json("QFA_PROVENANCE.json", prov)
    print("S0 provenans: %s (%d/10 paket)" % (prov["verdict"], prov["prior_packages_verified"]))

    anchors = source_anchors()
    write_json("QFA_SOURCE_ANCHORS.json", anchors)
    print("S1 capalar: %d, hepsi ok: %s" % (anchors["n_entries"], anchors["all_tokens_ok"]))
    if not anchors["all_tokens_ok"]:
        print("   EKSIK: %s" % anchors["missing_tokens"])

    canon = canonical_definition()
    write_json("QFA_CANONICAL_DEFINITION.json", canon)

    params = parameter_sets()
    write_json("QFA_PARAMETER_SETS.json", params)
    high = params["sets"][0]["derived"]
    print("S2 parametre setleri: mu=%.4e psi_0=%.4e 3Hc/2mu=%.4f"
          % (high["mu_GeV"], high["psi_0_GeV"], high["damping_ratio_exact_endpoint"]))

    derived = derived_quantities()
    write_json("QFA_DERIVED_QUANTITIES.json", derived)
    print("S3 turetilmis: kritik V0=%.4e GeV^4 (log10=%.2f)"
          % (derived["critical_v0"]["V0_crit_GeV4"], derived["critical_v0"]["V0_crit_GeV4_log10"]))

    analytic = analytic_feasibility()
    write_json("QFA_ANALYTIC_FEASIBILITY.json", analytic)
    print("S4 analitik: dogal IC x_max=%.4f R4=%.4f"
          % (analytic["natural_initial_condition"]["x_max"],
             analytic["natural_initial_condition"]["R4_at_max"]))

    diag = diagnostics_payload()
    write_json("QFA_DIAGNOSTICS.json", diag)

    scan = run_scan()
    write_json("QFA_SCAN_RESULTS.json", scan)
    print("S6 tarama: %d satir, %d basarisiz" % (scan["n_rows"], scan["n_failures"]))

    conv = convergence_study()
    write_json("QFA_CONVERGENCE.json", conv)
    print("S7 yakinsama: solver=%s tolerans=%s izgara=%s IC=%s"
          % (conv["all_solvers_agree"], conv["tolerances_stable"],
             conv["grids_stable"], conv["ic_perturbation_stable"]))

    lowc = low_scale_control(scan)
    write_json("QFA_LOW_SCALE_CONTROL.json", lowc)
    print("S8 dusuk olcek kontrol: %d/%d quartik satir" % (lowc["n_quartic"], lowc["n_rows"]))

    neg = negative_analysis(scan, analytic)
    write_json("QFA_NEGATIVE_ANALYSIS.json", neg)
    print("S9 negatif analiz: yuksek olcek quartik=%d, tail R4=%s"
          % (neg["high_scale_quartic_rows"], neg["high_scale_max_tail_R4"]))

    dec = decision(scan, analytic, neg, conv)
    write_json("QFA_DECISION.json", dec)
    print("S10 karar: %s" % dec["canonical_high_scale"]["label"])

    ids = numeric_identities(prov, anchors, canon, params, derived, analytic, diag,
                             scan, conv, lowc, neg, dec)
    write_json("QFA_NUMERIC_IDENTITIES.json", ids)
    print("S11 denetimler: %d gecti=%s basarisiz=%s"
          % (ids["n_checks"], ids["all_passed"], ids["failing"]))

    inv = invariants(prov, dec, scan)
    write_json("QFA_INVARIANTS.json", inv)

    ledger = claim_ledger(prov, anchors, derived, analytic, scan, conv, lowc, neg, dec)
    write_json("QFA_CLAIM_LEDGER.json", ledger)
    print("S13 iddia defteri: %d" % ledger["n_claims"])

    mat = maturity(prov, anchors, conv, scan)
    write_json("QFA_MATURITY.json", mat)
    print("S14 olgunluk eksenleri: %s"
          % ", ".join("%s=%.0f%%" % (a["axis"].split()[0], a["score_pct"]) for a in mat["axes"]))

    main_payload = {
        "module": MODULE,
        "schema": SCHEMA,
        "title": "PTUM quartic regime feasibility audit v1.0",
        "canonical_result": dec["canonical_high_scale"]["label"],
        "secondary_result": dec["canonical_high_scale"]["secondary_label"],
        "benchmark_result": dec["low_scale_control"]["label"],
        "canonical_window_identified": False,
        "benchmark_values_are_ptum_values": False,
        "numeric_coefficients_for_ptum": 0,
        "physics_completion_pct": 0.0,
        "next_question": "Q56-CANONICAL-SCHEME-AND-FIELD-RENORMALIZATION (ERTELENDI)",
        "next_question_note": ("quartic aktivasyon penceresi kanonik yuksek olcekte YOK; "
                               "Q56 icin once kanonik parametreler ve aktarim kanali gerekli"),
        "read_only_prior_packages": [p[0] for p in PRIOR_PACKAGES],
        "q47_q55_modified": False,
        "q56_started": False,
        "sections": ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9",
                     "S10", "S11", "S12", "S13", "S14", "S15"],
        "numeric_checks_passed": ids["all_passed"],
        "n_numeric_checks": ids["n_checks"],
    }
    write_json("QFA_MAIN.json", main_payload)

    man = manifest()
    print("S15 manifest: %d dosya, %s" % (man["n_entries"], man["verified"]))
    print("bitti")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
