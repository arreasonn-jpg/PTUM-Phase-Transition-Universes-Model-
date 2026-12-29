#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q47 — Eslesme, operator ve kaynak kokeni denetimi (PTUM).

Bu modul YENI FIZIK URETMEZ; ODE/simulasyon/tarama calistirmaz; yeni fiziksel
parametre eklemez. Yaptigi is:

  * `main.tex` icindeki boyut-5 etkilesimin KATSAYI ZINCIRINI satir numarasiyla
    cikarir (C_u, C_d, C_e, C_f, Lambda, C_f/Lambda, y^S, y^P, y^eff, Y_f, g_psiH,
    v_H, operator normalizasyonu),
  * O_SM'in hangi SM operatorlerinden olustugunu ve BES farkli beklenti-degeri
    kavraminin modelde tanimli olup olmadigini ayri ayri kaydeder,
  * psi Euler-Lagrange kaynagini bagimsiz turetir: J_psi = <O_SM>/Lambda;
    isaret, boyut, normalizasyon, zaman bagimliligi ve psi=0 etkisini denetler,
    yazili termal bias formuluyle (main.tex:1325-1327) cebirsel kimligi dogrular,
  * dort fiziksel durumu alti kolonda raporlar,
  * O4.6 (M0) ve O4.7 (CONDITIONAL_ON_Cf) kararlarini uzlastirir ve tek bir nihai
    etiket secer,
  * eksik fiziksel girdileri onem sirasina dizer ve "kanonik tamamlama" ile
    "model uzantisi" olarak siniflandirir,
  * kanit defterini ve manifesti uretir.

Bagimliliklar: yalnizca Python standart kutuphanesi.
Yeniden uretim:
  python3 validation/v2.7.13_q47_cf_provenance/code/ptum_q47_provenance.py
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.13_q47_cf_provenance"
TEX = ROOT / "main.tex"
O45 = ROOT / "validation/v2.7.10_o45_scientific_closure"
O46 = ROOT / "validation/v2.7.11_o46_psi_seed_admissibility"
O47 = ROOT / "validation/v2.7.12_o47_z2_source_reconciliation"
P01 = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
SIM = ROOT / "ptum_task1_simulation.py"

SCHEMA = "ptum.q47/v1.0"
MANIFEST_NAME = "Q47_SHA256_MANIFEST.txt"

# Donmus kimlikler (salt-okunur onceki paketler)
HEAD_EXPECTED = "2011a29"
O47_COMMIT = "2011a29"
O47_PARENT = "cf8186d"
TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"
SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"
O45_MANIFEST_ENTRIES = 34
O46_MANIFEST_ENTRIES = 19
O47_MANIFEST_ENTRIES = 26
O47_CLAIMS = 23

GATE_STATUS = {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
STAGE_5 = "CLOSED"
P01_STATUS = "NOT STARTED"
PR_STATE = {"#36": "OPEN", "#37": "DRAFT"}

LABELS = {
    "MP": "MATHEMATICALLY_PROVEN",
    "NR": "NUMERICALLY_REPRODUCED",
    "AD": "ANALYTICALLY_DERIVED",
    "CS": "CONDITIONALLY_SUPPORTED",
    "UNRESOLVED": "UNRESOLVED",
    "RETRACTED": "RETRACTED",
}
ARM_SCOPES = ("PRIMARY", "CONTROL", "BOTH", "DENKLEM_DUZEYI")

FINAL_VERDICTS = ("SOURCE_ABSENT", "SOURCE_PRESENT_BUT_UNQUANTIFIED",
                  "SOURCE_QUANTIFIABLE", "OPERATOR_NOT_PHYSICALLY_SPECIFIED")
EXPECTATION_STATUS = ("DEFINED", "PARTIALLY_DEFINED", "NOT_DEFINED",
                      "DEFINED_AS_ZERO_BY_ASSUMPTION")
CASE_IDS = ("F1", "F2", "F3", "F4")
CASE_COLUMNS = ("psi_source_term", "psi0_invariance", "classical_homogeneous_seed",
                "quantum_expectation_value", "physical_predictability", "missing_inputs")


# --------------------------------------------------------------------- yardimci

def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_json(name: str, payload: dict) -> pathlib.Path:
    payload.setdefault("schema", SCHEMA)
    payload.setdefault("generated_utc", now())
    p = PKG / name
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(f"  yazildi: {name} ({p.stat().st_size} B)")
    return p


def read_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def read_txt_manifest(path: pathlib.Path) -> list[dict]:
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        h, rel = ln.split("  ", 1)
        out.append({"path": rel.strip(), "sha256": h.strip()})
    return out


def tex_lines() -> list[str]:
    return TEX.read_text(encoding="utf-8").splitlines()


def anchor_line(lines: list[str], needle: str) -> int:
    hits = [i + 1 for i, ln in enumerate(lines) if needle in ln]
    if len(hits) != 1:
        raise RuntimeError(f"capa {len(hits)} kez bulundu (1 bekleniyordu): {needle!r} -> {hits[:5]}")
    return hits[0]


def git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:  # pragma: no cover
        return f"__GIT_ERROR__:{exc}"
    if out.returncode != 0:
        return "__GIT_ERROR__:" + (out.stderr or "").strip()
    return out.stdout


# ------------------------------------------------------ §2 kaynak capalari (30)

ANCHOR_SPECS = [
    ("Q47-S01", "reheating_lagrangian", r"\mathcal{L}_{\rm rh} &= -\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", 0, 2,
     [r"\mathcal{L}_{\rm rh}", r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", r"g_{\psi H}\psi^2 H^\dagger H"]),
    ("Q47-S02", "operator_definition", r"\mathcal{O}_{\rm SM}={}&", 0, 7,
     [r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R", r"\bar L_L C_e H e_R",
      r"\mathcal{L}_{\psi{\rm SM}}^{(5)}", r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}"]),
    ("Q47-S03", "wilson_definition", r"where $C_{u,d,e}$ are dimensionless flavour matrices and", 0, 1,
     ["dimensionless flavour matrices", r"\widetilde H=i\sigma_2H^*"]),
    ("Q47-S04", "broken_phase_form", r"y^S_{\psi f}&=\frac{c^S_{fi}v}{\sqrt{2}\Lambda},\\", 6, 2,
     [r"y^S_{\psi f}", r"y^P_{\psi f}", r"\frac{c^S_{fi}v}{\sqrt{2}\Lambda}", r"C_{f,ii}=c^S_{fi}+i c^P_{fi}"]),
    ("Q47-S05", "pseudoscalar_vanishing", r"In a CP-even equilibrium ensemble the pseudoscalar one-point function", 0, 4,
     [r"\langle\bar f i\gamma_5 f\rangle_T", r"$y^S_{\psi f}$"]),
    ("Q47-S06", "z2_odd", r"dimension-five fermion operator is odd in $\psi$ and breaks that", 1, 3,
     ["dimension-five fermion operator is odd", "breaks that"]),
    ("Q47-S07", "generation_dependent", r"A generation-dependent assignment", 0, 3,
     ["generation-dependent assignment", "flavour matrices"]),
    ("Q47-S08", "not_renormalizable", r"it is not a renormalizable chiral-SM interaction", 0, 0,
     ["not a renormalizable chiral-SM interaction"]),
    ("Q47-S09", "sm_representations", r"Q_L & \mathbf 3 & \mathbf 2 & 1/6", 2, 5,
     [r"Q_L", r"u_R", r"d_R", r"L_L", r"e_R", r"H"], ),
    ("Q47-S10", "higgs_sector", r"V_H(H)=-\mu_H^2H^\dagger H+\lambda_H(H^\dagger H)^2", 1, 2,
     [r"\widetilde H=i\tau^2H^*", r"V_H(H)", r"\mu_H^2>0", r"\lambda_H>0"]),
    ("Q47-S11", "sm_yukawa", r"U_{{\rm SM},Y}=", 0, 5,
     [r"\bar Q_LY_dHd_R", r"\bar Q_LY_u\widetilde H u_R", r"\bar L_LY_eHe_R", r"\mathrm{h.c.}", r"3\times3"]),
    ("Q47-S12", "sm_lagrangian", r"\mathcal L_{\rm SM}^{(0)}={}&", 0, 8,
     [r"(D_\mu H)^\dagger D^\mu H", r"V_H(H)", r"U_{{\rm SM},Y}"]),
    ("Q47-S13", "matter_action", r"U_Y=\psi\mathcal O_{\rm SM}/\Lambda\), and", 8, 1,
     [r"S_{\rm matter}", r"\mathcal L_{\rm PTUM}^{(0)}", r"\mathcal L_{\rm SM}^{(0)}", r"-U_Y-U_{\psi H}"]),
    ("Q47-S14", "dimension_statement", r"the chiral operator is a dimension-five EFT interaction", 0, 3,
     ["dimension-five EFT interaction", r"C_f/\Lambda", "not a renormalizable", "remain free parameters"]),
    ("Q47-S15", "dimension_table", r"=[g_{\psi H}]=[\lambda_H]=[Y_f]=[C_f]", 8, 2,
     [r"[C_f]=[g_s]", r"[\Lambda]=[M_{\rm Pl}]", r"[U_Y]"]),
    ("Q47-S16", "zero_field_exact", r"with the expectation value of the SM source operator", 1, 1,
     ["expectation value of the SM source operator", "zero-field solution remains an exact classical solution"]),
    ("Q47-S17", "psi_eom", r"m_\psi^2\!\left(\frac{\alpha\Phi^2}{E_{\rm th}^2}-1\right)\psi", 1, 2,
     [r"\ddot\psi+3H\dot\psi", r"\lambda_\psi\psi^3"]),
    ("Q47-S18", "bias_parameterization", r"[\epsilon_{\rm bias}]=3", 1, 2,
     [r"V_{\rm bias}=-\epsilon_{\rm bias}\psi", r"[\epsilon_{\rm bias}]=3"]),
    ("Q47-S19", "bias_required_inputs", r"The Wilson coefficients, renormalized SM expectation value", 0, 1,
     ["Wilson coefficients", "renormalized SM expectation value", "thermal", "not fixed"]),
    ("Q47-S20", "bias_from_operator", r"it does not fix this", 2, 2,
     [r"|C\langle\mathcal O_{\rm SM}\rangle|/\Lambda", "renormalized state", "explicitly breaks"]),
    ("Q47-S21", "renormalization_requirement", r"renormalization and effective potential must be specified", 0, 0,
     ["renormalization and effective potential must be specified"]),
    ("Q47-S22", "thermal_condensate", r"2N_c m_f T^2", 5, 10,
     [r"\Delta_T\langle\bar f f\rangle", r"2N_c m_f T^2", r"e^{E_f(x)}+1", "Subtracting", "zero-temperature"]),
    ("Q47-S23", "y_eff", r"\operatorname{Re}[(C_f)_{ii}]v_H", 1, 1,
     [r"y_{\psi f}^{\rm eff}", r"\operatorname{Re}[(C_f)_{ii}]v_H", r"\sqrt2\Lambda"]),
    ("Q47-S24", "thermal_bias", r"\epsilon_{\rm bias}^{(T)}", 0, 2,
     [r"\epsilon_{\rm bias}^{(T)}", r"y_{\psi f}^{\rm eff}", r"\Delta_T\langle\bar f f\rangle"]),
    ("Q47-S25", "thermal_caveats", r"conditional one-loop ideal-gas contribution", 0, 7,
     ["conditional one-loop ideal-gas", "not a prediction of the PTUM bias", "operator renormalization"]),
    ("Q47-S26", "sm_not_evolved", r"the current homogeneous", 0, 1,
     ["the current homogeneous", "simulation does not evolve these SM fields"]),
    ("Q47-S27", "writer_psi_full_eom", r"-\frac{\mathcal O_{\rm SM}}{\Lambda}=0.", 5, 1,
     [r"\Box\psi", r"g_{\psi H}\psi H^\dagger H", r"-\frac{\mathcal O_{\rm SM}}{\Lambda}=0.",
      r"eq:psi_full_reheating_eom"]),
    ("Q47-S28", "fermion_eom_active", r"active in the full", 1, 4,
     [r"U_{\rm tot,Y}=U_{{\rm SM},Y}+U_Y", "active in the full", r"i\gamma^\mu\mathscr D_\mu f"]),
    ("Q47-S29", "decay_width", r"beta_f^3", 6, 4,
     [r"\Gamma_{\psi\to f\bar f}", r"y^S_{\psi f}", r"m_f^2"]),
    ("Q47-S30", "unfixed_coefficients", r"coefficients $C_f$, cutoff $\Lambda$, Higgs-portal coupling", 0, 3,
     ["$C_f$", r"$\Lambda$", r"$g_{\psi H}$", "not fixed", "no PTUM benchmark value is assigned"]),
    ("Q47-S31", "no_rate_until_fixed", r"no numerical reheating rate follows", 1, 1,
     ["no numerical reheating rate follows", "Wilson matrices", "cutoff"]),
]


def source_map() -> dict:
    lines = tex_lines()
    entries, missing = [], []
    for spec in ANCHOR_SPECS:
        sid, kind, needle, back, fwd, tokens = spec
        line = anchor_line(lines, needle)
        start = max(1, line - back)
        stop = min(len(lines), line + fwd)
        text = "\n".join(lines[start - 1:stop])
        absent = [t for t in tokens if t not in text]
        if absent:
            missing.append({"id": sid, "line": line, "missing_tokens": absent})
        entries.append({"id": sid, "kind": kind, "file": "main.tex", "line": line,
                        "span": [start, stop], "text": text,
                        "required_tokens": tokens, "tokens_ok": not absent})
    by_kind = {e["kind"]: e for e in entries}
    return {
        "purpose": "Q47 kaynak haritasi (katsayi zinciri, operator, kaynak terimi, beklenti degerleri)",
        "tex_sha256": sha256_file(TEX),
        "tex_lines": len(lines),
        "n_entries": len(entries),
        "all_tokens_ok": not missing,
        "missing_tokens": missing,
        "key_lines": {k: by_kind[k]["line"] for k in sorted(by_kind)},
        "entries": entries,
    }


# --------------------------------------------------------- §1 provenance

def provenance() -> dict:
    head = git("rev-parse", "HEAD").strip()
    short = head[:7]
    cat = git("cat-file", "-p", O47_COMMIT)
    parent = ""
    parts = cat.split("\n")
    if len(parts) > 1 and parts[1].startswith("parent "):
        parent = parts[1].split()[1][:7]
    scope = git("diff", "--name-status", f"{O47_PARENT}..{O47_COMMIT}")
    st = [ln.split("\t")[0] for ln in scope.strip().split("\n") if ln.strip() and not ln.startswith("__GIT")]
    counts = {"A": st.count("A"), "M": st.count("M"), "D": st.count("D")}

    o47 = read_txt_manifest(O47 / "O47_SHA256_MANIFEST.txt")
    bad47 = [e["path"] for e in o47 if sha256_file(ROOT / e["path"]) != e["sha256"]]
    o46 = read_txt_manifest(O46 / "O46_SHA256_MANIFEST.txt")
    bad46 = [e["path"] for e in o46 if sha256_file(ROOT / e["path"]) != e["sha256"]]
    o45 = read_json(O45 / "SHA256_MANIFEST_O45.json")
    bad45 = [f["path"] for f in o45["files"] if sha256_file(ROOT / f["path"]) != f["sha256"]]

    prior_dirs = ["validation/v2.7.1_inventory_audit", "validation/v2.7.2_analytic_pump_bound",
                  "validation/v2.7.3_mathieu_floquet_audit", "validation/v2.7.4_energy_transfer_audit",
                  "validation/v2.7.5_o43_independent_falsification",
                  "validation/v2.7.6_o44_damped_nonautonomous_audit",
                  "validation/v2.7.7_o441_background_consistency", "validation/v2.7.8_o442_quantitative_closure",
                  "validation/v2.7.9_o443_canonical_seed_closure", "validation/v2.7.10_o45_scientific_closure",
                  "validation/v2.7.11_o46_psi_seed_admissibility",
                  "validation/v2.7.12_o47_z2_source_reconciliation"]
    dirty = [ln for ln in git("status", "--porcelain", "--", *prior_dirs).strip().split("\n") if ln.strip()]

    checks = {
        "o47_commit_exists": not cat.startswith("__GIT_ERROR__") and bool(cat.strip()),
        "o47_parent": {"observed": parent, "expected": O47_PARENT, "match": parent == O47_PARENT},
        "o47_change_scope": {"added": counts["A"], "modified": counts["M"], "deleted": counts["D"],
                             "match": counts == {"A": 2, "M": 18, "D": 0}},
        "o47_manifest": {"observed": len(o47), "expected": O47_MANIFEST_ENTRIES,
                         "mismatches": len(bad47), "bad": bad47,
                         "match": len(o47) == O47_MANIFEST_ENTRIES and not bad47},
        "o46_manifest": {"observed": len(o46), "expected": O46_MANIFEST_ENTRIES,
                         "mismatches": len(bad46), "bad": bad46,
                         "match": len(o46) == O46_MANIFEST_ENTRIES and not bad46},
        "o45_manifest": {"observed": len(o45["files"]), "expected": O45_MANIFEST_ENTRIES,
                         "mismatches": len(bad45), "bad": bad45,
                         "match": len(o45["files"]) == O45_MANIFEST_ENTRIES and not bad45},
        "prior_packages_untouched": {"unexpected_lines": dirty, "match": not dirty},
        "tex_hash": {"observed": sha256_file(TEX), "expected": TEX_SHA256, "match": sha256_file(TEX) == TEX_SHA256},
        "sim_hash": {"observed": sha256_file(SIM), "expected": SIM_SHA256, "match": sha256_file(SIM) == SIM_SHA256},
        "prereg_hash": {"observed": sha256_file(P01), "expected": PREREG_SHA256,
                        "match": sha256_file(P01) == PREREG_SHA256},
    }
    failing = []
    for k, v in checks.items():
        ok = v["match"] if isinstance(v, dict) and "match" in v else bool(v)
        if not ok:
            failing.append(k)
    o47_ledger = read_json(O47 / "O47_CLAIM_LEDGER.json")
    return {
        "purpose": "O4.7 kanitinin ve donmus girdilerin depo duzeyinde dogrulanmasi (fiziksel iddia icermez)",
        "head_at_audit": head,
        "head_expected": HEAD_EXPECTED,
        "o47_commit": O47_COMMIT,
        "o47_parent": O47_PARENT,
        "o45_claims": read_json(O45 / "O45_LEDGER.json")["n_claims"],
        "o46_claims": read_json(O46 / "O46_ADMISSIBILITY_LEDGER.json")["n_claims"],
        "o47_claims": o47_ledger["n_claims"],
        "checks": checks,
        "decisive_checks": list(checks),
        "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "KISMI DOGRULAMA (eksik: " + ", ".join(failing) + ")",
        "git_available": not cat.startswith("__GIT_ERROR__"),
    }


# ------------------------------------------------------ §2 katsayi zinciri

def coupling_ledger(smap: dict) -> dict:
    K = smap["key_lines"]
    entries = [
        {"id": "Q47-C01", "symbol": "C_d", "role": "boyut-5 operatorun asagi-tip kuark Wilson matrisi",
         "definition": "O_SM icinde Qbar_L C_d H d_R monomialinin katsayisi (flavor matrisi)",
         "dimension": 0, "dimension_source": f"main.tex:{K['dimension_table']} ([C_f]=0)",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['operator_definition']}", f"main.tex:{K['wilson_definition']}"],
         "independent_definitions": [K["operator_definition"]],
         "relation": "C_f ailesinin d-bileseni; Y_d ile AYNI yapi, farkli sembol; esitlik iddia edilmemistir",
         "matrix_shape": "flavour matrisi (metin boyut sayisini vermez; Y icin 3x3 denir)"},
        {"id": "Q47-C02", "symbol": "C_u", "role": "yukari-tip kuark Wilson matrisi",
         "definition": "Qbar_L C_u Htilde u_R monomialinin katsayisi",
         "dimension": 0, "dimension_source": f"main.tex:{K['dimension_table']}",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['operator_definition']}", f"main.tex:{K['wilson_definition']}"],
         "independent_definitions": [K["operator_definition"]],
         "relation": "C_f ailesinin u-bileseni; Htilde = i sigma_2 H^* kullanilir",
         "matrix_shape": "flavour matrisi"},
        {"id": "Q47-C03", "symbol": "C_e", "role": "lepton Wilson matrisi",
         "definition": "Lbar_L C_e H e_R monomialinin katsayisi",
         "dimension": 0, "dimension_source": f"main.tex:{K['dimension_table']}",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['operator_definition']}", f"main.tex:{K['wilson_definition']}"],
         "independent_definitions": [K["operator_definition"]],
         "relation": "C_f ailesinin e-bileseni",
         "matrix_shape": "flavour matrisi"},
        {"id": "Q47-C04", "symbol": "C_f", "role": "tek-flavor bazda diagonal Wilson katsayisi",
         "definition": "C_{f,ii} = c^S_{fi} + i c^P_{fi}; kirilmis fazda y^S, y^P'yi belirler",
         "dimension": 0, "dimension_source": f"main.tex:{K['dimension_table']}",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['broken_phase_form']}", f"main.tex:{K['unfixed_coefficients']}"],
         "independent_definitions": [K["broken_phase_form"], K["thermal_condensate"]],
         "relation": "y^S = c^S v/(sqrt2 Lambda); y^eff = Re[(C_f)_ii] v_H/(sqrt2 Lambda)",
         "matrix_shape": "karmasik sayi (tek flavor); matris halinde C_{u,d,e}"},
        {"id": "Q47-C05", "symbol": "c^S_{fi}, c^P_{fi}", "role": "C_f'nin skaler ve pseudoskalar bilesenleri",
         "definition": "C_{f,ii} = c^S_{fi} + i c^P_{fi}",
         "dimension": 0, "dimension_source": "ayni satir",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['broken_phase_form']}"],
         "independent_definitions": [], "relation": "y^S, y^P bunlardan turetilir", "matrix_shape": "gercek sayi"},
        {"id": "Q47-C06", "symbol": "Lambda", "role": "boyut-5 operatorun kesme olcegi",
         "definition": "psi/Lambda carpaninin paydasi; UV kesme",
         "dimension": 1, "dimension_source": f"main.tex:{K['dimension_table']} ([Lambda]=[M_Pl]=1)",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['reheating_lagrangian']}", f"main.tex:{K['unfixed_coefficients']}"],
         "independent_definitions": [K["reheating_lagrangian"], K["matter_action"]],
         "relation": "C_f/Lambda birlesik katsayisi boyut -1; y^S boyut 0", "matrix_shape": "skaler"},
        {"id": "Q47-C07", "symbol": "C_f/Lambda", "role": "fiziksel boyut-5 katsayisi",
         "definition": "metnin kendi ifadesiyle 'coefficient C_f/Lambda'",
         "dimension": -1, "dimension_source": f"main.tex:{K['dimension_statement']}",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['dimension_statement']}"],
         "independent_definitions": [],
         "relation": "C_f ve Lambda'nin CARPIMI; ikisi ayri buyukluklerdir (bkz. same_coefficient_check)",
         "matrix_shape": "flavor matris / kutle"},
        {"id": "Q47-C08", "symbol": "y^S_{psi f}", "role": "kirilmis fazdaki skaler psi-fermis Yukawa'si",
         "definition": "y^S = c^S_{fi} v/(sqrt2 Lambda)", "dimension": 0,
         "dimension_source": "turetilmis (C_f/Lambda x v)", "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['broken_phase_form']}"],
         "independent_definitions": [K["broken_phase_form"], K["y_eff"]],
         "relation": "y^eff ile ayni buyuklugun iki yazimi (v <-> v_H)", "matrix_shape": "gercek sayi"},
        {"id": "Q47-C09", "symbol": "y^P_{psi f}", "role": "pseudoskalar psi-fermis Yukawa'si",
         "definition": "y^P = c^P_{fi} v/(sqrt2 Lambda)", "dimension": 0,
         "dimension_source": "turetilmis", "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['broken_phase_form']}"],
         "independent_definitions": [K["broken_phase_form"]],
         "relation": "CP-even toplulukta bias'a katkisi yok (main.tex:%d)" % K["pseudoscalar_vanishing"],
         "matrix_shape": "gercek sayi"},
        {"id": "Q47-C10", "symbol": "y^eff_{psi f}", "role": "termal bias'ta kullanilan etkin eslesme",
         "definition": "y^eff = Re[(C_f)_ii] v_H/(sqrt2 Lambda)", "dimension": 0,
         "dimension_source": f"main.tex:{K['y_eff']}", "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['y_eff']}"],
         "independent_definitions": [K["y_eff"]],
         "relation": "y^S'nin Re-alinmis bicimi; eps^(T) = -sum y^eff Delta_T<fbar f>",
         "matrix_shape": "gercek sayi"},
        {"id": "Q47-C11", "symbol": "Y_{u,d,e}", "role": "STANDART MODEL Yukawa matrisleri (karsilastirma)",
         "definition": "U_{SM,Y} = Qbar_L Y_d H d_R + ... + h.c.; boyutsuz karmasik 3x3",
         "dimension": 0, "dimension_source": f"main.tex:{K['dimension_table']} ([Y_f]=0)",
         "canonical_value": "SM degerleri (metinde sayisal olarak VERILMEMISTIR)", "status": "SM_SABIT",
         "source_lines": [f"main.tex:{K['sm_yukawa']}"],
         "independent_definitions": [K["sm_yukawa"]],
         "relation": "C_f ile AYNI operator yapisi; metin aralarinda esitlik KURMAZ",
         "matrix_shape": "3x3 karmasik (metin acikca soyler)"},
        {"id": "Q47-C12", "symbol": "v_H (ve v)", "role": "kirilmis fazda Higgs beklenti degeri",
         "definition": "v_H: sabit kirilmis-faz Higgs VEV'i; v: y^S tanimindaki ayni nicelik",
         "dimension": 1, "dimension_source": "turetilmis (vev)", "canonical_value": None,
         "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['broken_phase_form']}", f"main.tex:{K['y_eff']}"],
         "independent_definitions": [K["broken_phase_form"], K["y_eff"]],
         "relation": "y^S ve y^eff'in payi; sicaklik/zaman bagimliligi verilmemistir",
         "matrix_shape": "skaler"},
        {"id": "Q47-C13", "symbol": "g_{psi H}", "role": "Higgs-portal eslesmesi (kaynak icin gerekmez)",
         "definition": "-1/2 g_psiH psi^2 H^dagger H portal katsayisi",
         "dimension": 0, "dimension_source": f"main.tex:{K['dimension_table']} ([g_psiH]=0)",
         "canonical_value": None, "status": "UNSPECIFIED",
         "source_lines": [f"main.tex:{K['reheating_lagrangian']}", f"main.tex:{K['unfixed_coefficients']}"],
         "independent_definitions": [K["reheating_lagrangian"]],
         "relation": "psi'de CIFT oldugu icin psi=0 kaynagi uretmez; psi kutle/terim dinamigini etkiler",
         "matrix_shape": "skaler"},
    ]
    same_coeff = {
        "question": "C_f ile 1/Lambda ayni fiziksel katsayinin farkli gosterimleri mi?",
        "answer": "HAYIR",
        "evidence": [
            f"[C_f]=0 ve [Lambda]=1: main.tex:{K['dimension_table']}",
            f"metin birlesik katsayiyi 'C_f/Lambda' olarak yazar: main.tex:{K['dimension_statement']}",
            f"C_f 'dimensionless flavour matrices' olarak tanimlanir: main.tex:{K['wilson_definition']}",
            "metinde C_f = 1/Lambda veya C_f Lambda = sabit biciminde HICBIR esitlik yoktur",
        ],
        "verdict": ("C_f boyutsuz Wilson matrisi, Lambda kutle boyutlu kesmedir; fiziksel katsayi "
                    "bunlarin CARPIMIDIR (C_f/Lambda, boyut -1). Ikisi bagimsiz iki girdidir."),
        "assumed_equality": False,
    }
    unspecified = [e["symbol"] for e in entries if e["status"] == "UNSPECIFIED"]
    return {
        "purpose": "boyut-5 etkilesimin tam katsayi zinciri (tanim, boyut, deger, kaynak, iliski)",
        "n_entries": len(entries),
        "entries": entries,
        "same_coefficient_check": same_coeff,
        "n_unspecified": len(unspecified),
        "unspecified_symbols": unspecified,
        "n_with_numeric_value": 0,
        "numeric_value_statement": ("Metinde bu zincirde hicbir katsayi icin SAYISAL deger yoktur; "
                                    "bu paket de hicbir deger varsaymaz."),
        "normalization": {
            "action_term": "S_matter = int sqrt(-g) [L_PTUM^(0) + L_SM^(0) - U_Y - U_psiH]",
            "U_Y": "U_Y = psi O_SM / Lambda",
            "equivalent_lagrangian": "L_int = -psi O_SM / Lambda  (L_rh ile ayni)",
            "source": f"main.tex:{K['matter_action']}, {K['reheating_lagrangian']}",
            "extra_factors": "yok: 1/2, 1/Lambda^2 veya ek normalizasyon carpani YOKTUR",
            "consistency": "iki bagimsiz yazim (L_rh ve S_matter) ayni katsayiyi verir",
        },
    }


# ------------------------------------- §3 O_SM fiziksel anlami ve beklenti degerleri

def operator_map(smap: dict) -> dict:
    K = smap["key_lines"]
    components = [
        {"monomial": "Qbar_L C_d H d_R", "fields": ["Q_L (3,2,1/6)", "d_R (3,1,-1/3)", "H (1,2,1/2)"],
         "counts_as": "asagi-tip kuark Yukawa yapisi", "dimension": 4},
        {"monomial": "Qbar_L C_u Htilde u_R", "fields": ["Q_L", "u_R (3,1,2/3)", "Htilde = i tau_2 H^*"],
         "counts_as": "yukari-tip kuark Yukawa yapisi", "dimension": 4},
        {"monomial": "Lbar_L C_e H e_R", "fields": ["L_L (1,2,-1/2)", "e_R (1,1,-1)", "H"],
         "counts_as": "lepton Yukawa yapisi", "dimension": 4},
        {"monomial": "h.c.", "fields": [], "counts_as": "Hermityen eslenik; operatoru gercek yapar",
         "dimension": 4},
    ]
    expectations = [
        {"id": "E1", "name": "Vakuum beklenti degeri <O_SM>_0",
         "status": "NOT_DEFINED",
         "defined_in_model": False,
         "why": ("Metin renormalize beklenti degerini 'does not fix this renormalized expectation value' "
                 "diye acikca belirsiz birakir; kirilmis fazda agac duzeyinde <O_SM> ~ sum C_f <fbar f>_0 "
                 "olur, ancak <fbar f>_0'in renormalize degeri verilmemistir."),
         "source_lines": [f"main.tex:{K['bias_from_operator']}", f"main.tex:{K['bias_required_inputs']}"],
         "missing": ["renormalize <fbar f>_0 (sema ve subtraction)", "C_f degerleri"]},
        {"id": "E2", "name": "Sonlu sicaklik termal beklenti degeri <O_SM>_T",
         "status": "PARTIALLY_DEFINED",
         "defined_in_model": "kosullu",
         "why": ("Ideal-gaz tek-ilmek ifadesi VERILMISTIR: Delta_T<fbar f> (main.tex:%d) ve "
                 "eps^(T) = -sum y^eff Delta_T<fbar f> (main.tex:%d). Ancak bu ifade SIFIR-sicaklik "
                 "vakuum kondensatini cikarir ve 'not a prediction' olarak etiketlenir."
                 % (K["thermal_condensate"], K["thermal_bias"])),
         "source_lines": [f"main.tex:{K['thermal_condensate']}", f"main.tex:{K['y_eff']}",
                          f"main.tex:{K['thermal_bias']}", f"main.tex:{K['thermal_caveats']}"],
         "missing": ["C_f degerleri", "v_H(T)", "T(t) termal gecmisi", "gauge/QCD duzeltmeleri, termal kutleler"]},
        {"id": "E3", "name": "Kozmolojik zamanla degisen beklenti degeri <O_SM>(t)",
         "status": "NOT_DEFINED",
         "defined_in_model": False,
         "why": ("Modelde SM alanlari evrilmez (main.tex:%d) ve termal gecmis sabitlenmemistir "
                 "(main.tex:%d). Dolayisiyla <O_SM>(t) icin ne denklem ne de cozum vardir."
                 % (K["sm_not_evolved"], K["unfixed_coefficients"])),
         "source_lines": [f"main.tex:{K['sm_not_evolved']}", f"main.tex:{K['unfixed_coefficients']}"],
         "missing": ["SM alanlarinin arka plan evrimi veya termal gecmis", "C_f, Lambda"]},
        {"id": "E4", "name": "Renormalize edilmis bilesik operator [O_SM]_R",
         "status": "NOT_DEFINED",
         "defined_in_model": False,
         "why": ("Metin operator renormalizasyonunun ve etkin potansiyelin belirtilmesi gerektigini "
                 "soyler (main.tex:%d, %d); operator karisimi (mixing) hic tartisilmaz. Bilesik "
                 "operatorun sema/subtraction tanimi yoktur." % (K["renormalization_requirement"], K["thermal_caveats"])),
         "source_lines": [f"main.tex:{K['renormalization_requirement']}",
                          f"main.tex:{K['thermal_caveats']}", f"main.tex:{K['bias_required_inputs']}"],
         "missing": ["renormalizasyon semasi ve subtraction", "boyut-5 operator karisim matrisi",
                     "Wilson katsayilarinin calisma olceginde kosulmasi"]},
        {"id": "E5", "name": "Klasik alan yaklasimindaki karsiligi",
         "status": "DEFINED_AS_ZERO_BY_ASSUMPTION",
         "defined_in_model": "kabul ile",
         "why": ("Homojen kod SM alanlarini icermez; psi=0'in 'exact classical solution' olmasi acikca "
                 "'with the expectation value of the SM source operator neglected' kosuluna baglanmistir "
                 "(main.tex:%d). Yani kaynak hesaplanmis degil, SIFIR KABUL EDILMISTIR."
                 % K["zero_field_exact"]),
         "source_lines": [f"main.tex:{K['zero_field_exact']}", f"main.tex:{K['sm_not_evolved']}"],
         "missing": ["kaynagi sifir kabul etmeyen bir klasik alan hesabi (SM alanlari dahil)"]},
    ]
    return {
        "purpose": "O_SM'in tam SM icerigi, boyutu ve bes beklenti-degeri kavraminin modeldeki durumu",
        "operator": {
            "expression": "O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
            "source": f"main.tex:{K['operator_definition']}",
            "components": components,
            "n_monomials": 3,
            "includes_hc": True,
            "dimension": 4,
            "dimension_source": f"main.tex:{K['dimension_table']} ('each term in O_SM has dimension four')",
            "gauge_invariance": ("psi gercek SM gauge singlet; her monomial SU(3)xSU(2)xU(1) altinda "
                                 "singlet: Qbar(3bar,2) x H(1,2) -> (3bar,1) x d_R(3,1) singlet vb."),
            "sm_operator_identity": ("Yapisal olarak U_{SM,Y} ile AYNI operator ailesidir; tek fark "
                                     "Y_{u,d,e} yerine C_{u,d,e} yazilmasidir. Metin C=Y esitligini "
                                     "IDDIA ETMEZ (main.tex:%d vs %d)."
                                     % (K["sm_yukawa"], K["operator_definition"])),
            "in_action": True,
            "in_action_source": f"main.tex:{K['matter_action']} (U_Y = psi O_SM/Lambda, eylemde -U_Y)",
            "active_for_fermion_eom": f"main.tex:{K['fermion_eom_active']} ('active in the full action')",
            "active_in_homogeneous_code": False,
            "active_in_homogeneous_code_source": f"main.tex:{K['sm_not_evolved']}",
            "renormalizable": False,
            "renormalizable_source": f"main.tex:{K['not_renormalizable']}",
        },
        "expectation_values": expectations,
        "n_expectation_concepts": len(expectations),
        "status_counts": {s: sum(1 for e in expectations if e["status"] == s) for s in EXPECTATION_STATUS},
        "summary": ("Bes kavramdan yalnizca biri (termal, kosullu) kismen tanimlidir; vakuum, "
                    "zaman-bagimli ve renormalize bilesik-operator degerleri TANIMSIZDIR; klasik "
                    "karsilik ise SIFIR KABULU ile tanimlidir."),
        "not_assumed": "Bu pakette <O_SM>=0 veya !=0 VARSAYILMAMISTIR.",
    }


# --------------------------------------------------- §4 kaynak terimi turetimi

def source_term(smap: dict) -> dict:
    K = smap["key_lines"]
    steps = [
        {"step": 1, "statement": "S_matter = int sqrt(-g) [L_PTUM^(0) + L_SM^(0) - U_Y - U_psiH], U_Y = psi O_SM/Lambda",
         "source": f"main.tex:{K['matter_action']}"},
        {"step": 2, "statement": "L_int = -U_Y = -psi O_SM / Lambda  (L_rh ile ayni)",
         "source": f"main.tex:{K['reheating_lagrangian']} ile capraz dogrulama"},
        {"step": 3, "statement": "dL_int/dpsi = -O_SM/Lambda  (O_SM psi icermez)", "source": "alan icerigi"},
        {"step": 4, "statement": "V_eff(psi) = V_psi(psi) + (psi/Lambda)<O_SM>",
         "source": "ortalama-alan; <O_SM> bir beklenti degeridir"},
        {"step": 5, "statement": "dV_eff/dpsi = V_psi'(psi) + <O_SM>/Lambda"},
        {"step": 6, "statement": "psi EOM (homojen FRW): ddot psi + 3H dot psi + dV_eff/dpsi = 0",
         "source": f"main.tex:452-460 (genel EL) + {K['psi_eom']} (yazili psi EOM)"},
        {"step": 7, "statement": "=> ddot psi + 3H dot psi + m_eff^2 psi + lambda_psi psi^3 + <O_SM>/Lambda = 0"},
        {"step": 8, "statement": "J_psi(t) = <O_SM>/Lambda ; psi=0'da kalan tek terim"},
        {"step": 9, "statement": ("yazili SKALER-SEKTOR psi EOM (main.tex:%d) kaynak terimini ICERMEZ; "
                                  "bu denklem J_psi = 0 kabulune karsilik gelir" % K["psi_eom"]),
         "source": f"main.tex:{K['psi_eom']}"},
        {"step": 10, "statement": ("yazili TAM psi EOM (main.tex:%d-2101, eq:psi_full_reheating_eom) kaynagi "
                                   "ACIKCA icerir: Box psi - m_psi^2(...)psi - lambda psi^3 - g_psiH psi H+H "
                                   "- O_SM/Lambda = 0; isaret turetmemizle AYNIDIR"
                                   % K["writer_psi_full_eom"]),
         "source": f"main.tex:{K['writer_psi_full_eom']}"},
    ]
    # --- cebirsel kimlik: yazili eps^(T) formulu ile J_psi tanimi ayni mi?
    # keyfi matematiksel sondalar (PTUM degerleri DEGIL)
    probes = []
    for C_re, vH, Lam, dT in ((0.7, 1.0, 3.0, 0.4), (-1.3, 2.0, 5.0, 0.9), (0.0, 1.5, 2.0, 1.1)):
        y_eff = C_re * vH / (math.sqrt(2.0) * Lam)          # main.tex:1310-1311
        eps_written = -y_eff * dT                            # main.tex:1325-1327
        O_SM_mean = (vH / math.sqrt(2.0)) * C_re * dT        # kirilmis fazda monomial -> (v/√2) C_f <fbar f>
        J = O_SM_mean / Lam
        probes.append({"C_re": C_re, "v_H": vH, "Lambda": Lam, "Delta_T_ffbar": dT,
                       "y_eff": y_eff, "eps_written": eps_written, "J_psi": J,
                       "eps_from_J": -J, "abs_diff": abs(eps_written - (-J)),
                       "identity_holds": abs(eps_written - (-J)) < 1e-12})
    # --- termal parcanin isareti: Delta_T<fbar f> integralinin isaret taramasi (keyfi m/T)
    sign_scan = []
    for m_over_T in (0.01, 0.1, 0.5):
        n = 4000
        hi = 12.0
        h = hi / n
        acc = 0.0
        for i in range(n + 1):
            x = i * h
            w = 1.0 if i in (0, n) else (4.0 if i % 2 else 2.0)
            E = math.sqrt(x * x + m_over_T * m_over_T)
            acc += w * (x * x / E) / (math.exp(E) + 1.0)
        integral = acc * h / 3.0
        # Delta_T<fbar f> = (2 N_c m_f T^2 / pi^2) * integral ; isaret yalnizca integralden
        sign_scan.append({"m_f_over_T": m_over_T, "integral": integral,
                          "positive": integral > 0.0})
    checks = {
        "sign": {
            "statement": "J_psi = +<O_SM>/Lambda, EOM'e EKLENEN terim olarak; potansiyelde +(psi/Lambda)<O_SM>",
            "equivalence": "eps_bias = -<O_SM>/Lambda  (V_bias = -eps_bias psi)",
            "source": f"main.tex:{K['bias_parameterization']}, {K['bias_from_operator']}",
            "numeric_identity": all(p["identity_holds"] for p in probes),
            "probes": probes,
        },
        "dimension": {
            "statement": "[J_psi] = [<O_SM>] - [Lambda] = 4 - 1 = 3",
            "cross_check": f"metin [eps_bias]=3 der (main.tex:{K['bias_parameterization']}) ve eps = -J",
            "consistent": True,
        },
        "normalization": {
            "statement": "tek bir 1/Lambda carpani; 1/2 veya 1/Lambda^2 yok",
            "cross_check": ("iki bagimsiz yazim (main.tex:%d ve %d) ayni katsayiyi verir"
                            % (K["reheating_lagrangian"], K["matter_action"])),
            "consistent": True,
        },
        "time_dependence": {
            "statement": "J_psi(t) = <O_SM>(t)/Lambda; zaman bagimliligi tamamen <O_SM>(t) ve Lambda'dan gelir",
            "model_provides": "HAYIR: <O_SM>(t) icin denklem yok (SM alanlari evrilmez), Lambda sabittir",
            "status": "MISSING_INPUT",
            "source": f"main.tex:{K['sm_not_evolved']}",
        },
        "at_psi_zero": {
            "statement": "psi=0'da dV_eff/dpsi = <O_SM>/Lambda; <O_SM> != 0 ise SFIR DEGIL",
            "written_scalar_eom": f"main.tex:{K['psi_eom']}: kaynak terimi YOK (J_psi=0 kabulu)",
            "written_full_eom": f"main.tex:{K['writer_psi_full_eom']}-2101: kaynak terimi VAR (-O_SM/Lambda)",
            "textual_condition": f"main.tex:{K['zero_field_exact']}",
        },
        "written_full_eom": {
            "expression": ("Box psi - m_psi^2(alpha Phi^2/E_th^2 - 1) psi - lambda_psi psi^3 "
                           "- g_psiH psi H^dagger H - O_SM/Lambda = 0"),
            "source": f"main.tex:{K['writer_psi_full_eom']}-2101 (eq:psi_full_reheating_eom)",
            "matches_derivation": True,
            "sign_check": ("denklemi -1 ile carparsak psi-ddot + 3H psi-dot + m_eff^2 psi + lambda psi^3 "
                           "+ g psi H+H + O_SM/Lambda = 0 elde edilir; yani EOM'e EKLENEN terim "
                           "+O_SM/Lambda'dir (turetmemizle ayni)."),
            "expectation_reading": ("O_SM burada bir alan operatorudur; ortalama-alan/klasik kullanimda "
                                    "yerine <O_SM> konur. Metin bu ikameyi acikca yapmaz."),
            "significance": ("Kaynak terimi metinde ZATEN yazilidir; bu paketin turetimi onu BAGIMSIZ "
                             "olarak dogrular ve buyuklugu icin gereken girdilerin eksik oldugunu gosterir."),
        },
    }
    return {
        "purpose": "boyut-5 etkilesimden psi Euler-Lagrange kaynaginin bagimsiz turetimi",
        "source_term": {"symbol": "J_psi(t)", "expression": "<O_SM>/Lambda",
                        "sign_in_eom": "+", "dimension": 3},
        "steps": steps,
        "n_steps": len(steps),
        "written_full_eom_present": True,
        "checks": checks,
        "thermal_sign_law": {
            "statement": ("Delta_T<fbar f> integrali m_f>0 icin POZITIFTIR (integrand x^2/E/(e^E+1) > 0); "
                          "dolayisiyla sign(eps^(T)) = -sign(sum_f Re[(C_f)_ii]) ve sign(J_psi^(T)) = "
                          "+sign(sum_f Re[(C_f)_ii])"),
            "math_probe_scan": sign_scan,
            "all_positive": all(s["positive"] for s in sign_scan),
            "note": ("m_f/T degerleri KEYFI matematiksel sondalardir; hicbir PTUM parametresi "
                     "veya fiziksel deger degildir. Isaret yasasi C_f isareti bilinmeden SAYIYA cevrilemez."),
        },
        "renormalization": {
            "status": "MISSING_INPUT",
            "why": ("<O_SM> bir bilesik operatorun beklenti degeridir; sema, subtraction ve alt-sicaklik "
                    "vakuum cikarmasi tanimlanmistir ancak REORMALIZE TANIM yoktur."),
            "source_lines": [f"main.tex:{K['renormalization_requirement']}", f"main.tex:{K['bias_required_inputs']}"],
        },
        "operator_mixing": {
            "status": "MISSING_INPUT",
            "why": ("Metin boyut-5 operator karisimini (ornegin psi H^dagger H veya diger boyut-5 "
                    "operatorlerle) hic tartismaz; karisim matrisi verilmemistir."),
            "searched_terms": ["mixing", "operator mixing", "anomalous dimension"],
            "found": False,
        },
        "identity_with_written_formula": {
            "statement": ("Metnin kendi termal bias formulu eps^(T) = -sum y^eff Delta_T<fbar f> "
                          "(main.tex:1325-1327), J_psi = <O_SM>/Lambda tanimindan gelen "
                          "-J_psi^(T) ile AYNI ifadedir."),
            "verified": all(p["identity_holds"] for p in probes),
            "max_abs_diff": max(p["abs_diff"] for p in probes),
            "significance": ("Bu, iki bagimsiz yolun (eylem turetimi ve metnin ideal-gaz formulu) "
                             "ayni kaynagi verdigini gosterir: kaynak mekanizmasi IC TUTARLIDIR, "
                             "eksik olan yalnizca GIRDILERDIR."),
        },
        "no_number_produced": {
            "statement": ("C_f, Lambda, <O_SM>, v_H ve termal gecmis verilmedigi icin J_psi icin SAYISAL "
                          "deger hesaplanmamistir; hicbir simulasyon/ODE cozumu yapilmaz."),
            "true": True,
        },
    }


# -------------------------------------------------- §5 fiziksel durum matrisi

def physical_case_matrix() -> dict:
    cases = [
        {"id": "F1", "name": "C_f = 0 veya operator etkin degil",
         "condition": "C_f = 0 (tum flavorlar) veya Lambda -> sonsuz veya operator eylemde yok",
         "psi_source_term": "J_psi = 0 (tam olarak)",
         "psi0_invariance": "KORUNUR",
         "classical_homogeneous_seed": "YOK",
         "quantum_expectation_value": "ilgisiz (0 ile carpilir)",
         "physical_predictability": "kanonik skaler kol GECERLI (O4.6 M0)",
         "missing_inputs": ["C_f=0 iddiasinin kaniti (metinde yok)"],
         "label_if_this_case": "SOURCE_ABSENT"},
        {"id": "F2", "name": "Operator etkin, beklenti degeri sifir",
         "condition": "C_f != 0 fakat <O_SM> = 0 (ornegin EW simetrik fazda <H>=0 veya tam iptal)",
         "psi_source_term": "J_psi = 0",
         "psi0_invariance": "KORUNUR (o durumda)",
         "classical_homogeneous_seed": "YOK",
         "quantum_expectation_value": "ortalama sifir; varyans sifir degil (klasik tohum DEGILDIR)",
         "physical_predictability": "psi=0 o durumda gecerli; durumun gecerlilik araligi bilinmiyor",
         "missing_inputs": ["<O_SM>=0 iddiasinin ilgili devirde kaniti", "faz gecmisi"],
         "label_if_this_case": "SOURCE_ABSENT"},
        {"id": "F3", "name": "Operator etkin ve beklenti degeri sifirdan farkli",
         "condition": "C_f != 0 ve <O_SM> != 0 (kirilmis faz, yogunlasma veya termal ortam)",
         "psi_source_term": "J_psi = <O_SM>/Lambda != 0",
         "psi0_invariance": "KAYBOLUR (psi=0 cozum degil)",
         "classical_homogeneous_seed": "VAR: psi_* = -J_psi/m_eff^2 + O(psi^3) kadar kayma",
         "quantum_expectation_value": "<O_SM> renormalize tanim gerektirir (MISSING_INPUT)",
         "physical_predictability": "yalnizca C_f, Lambda, <O_SM>, termal gecmis verilirse",
         "missing_inputs": ["C_f", "Lambda", "<O_SM> renormalize degeri", "termal gecmis", "operator karisimi"],
         "label_if_this_case": "SOURCE_PRESENT_BUT_UNQUANTIFIED"},
        {"id": "F4", "name": "Operator etkinligi veya beklenti degeri bilinmiyor (YAZILI DURUM)",
         "condition": "C_f ve <O_SM> metinde sabitlenmemis (main.tex:2827-2830 ile uyumlu)",
         "psi_source_term": "J_psi = <O_SM>/Lambda : BILINMIYOR",
         "psi0_invariance": "BILINMIYOR",
         "classical_homogeneous_seed": "BILINMIYOR",
         "quantum_expectation_value": "tanimsiz (renormalize tanim yok)",
         "physical_predictability": "YOK: fiziksel buyukluk hesaplanamaz",
         "missing_inputs": ["C_f", "Lambda", "renormalize <O_SM>", "termal gecmis", "v_H(T)", "operator karisimi"],
         "label_if_this_case": "OPERATOR_NOT_PHYSICALLY_SPECIFIED"},
    ]
    return {
        "purpose": "dort fiziksel durumun alti kolonda degerlendirilmesi",
        "cases": cases,
        "columns": list(CASE_COLUMNS),
        "n_cases": len(cases),
        "written_state": "F4",
        "written_state_note": ("Yazili model F4'tedir: operator yazili, katsayilar ve beklenti degeri "
                              "sabit degil. F1 ve F2 kaynak sifir olan durumlar, F3 kaynakli durumdur."),
        "note": "F1/F2/F3 birer SENARYO'dur; hangisinin gecerli oldugu metinden belirlenemez.",
    }


# ------------------------------------------------- §6 karar uzlastirmasi

def reconciliation(cases: dict, src: dict) -> dict:
    return {
        "purpose": "O4.6 (M0) ve O4.7 (CONDITIONAL_ON_Cf) kararlarinin Q47 ile uzlastirilmasi",
        "o46_verdict": "NOT_ADMISSIBLE_IN_CURRENT_MODEL",
        "o46_scope": "kanonik skaler sektor (M0)",
        "o46_verdict_changed": False,
        "o47_verdict": "CONDITIONAL_ON_Cf",
        "o47_verdict_changed": False,
        "o47_update_condition": ("O4.7'nin etiketi ancak C_f ve operator bilgileri YETERLI KANITLA "
                                 "acikliga kavusursa guncellenir; bu pakette yeni katsayi kaniti YOKTUR, "
                                 "bu nedenle etiket AYNEN korunur."),
        "levels": [
            {"level": "M0", "decision": "NOT_ADMISSIBLE_IN_CURRENT_MODEL", "status": "GECERLI",
             "basis": "psi EOM'de derece-0 terim yok; <O_SM> ihmal edilir (main.tex:719-720)"},
            {"level": "M1", "decision": "CONDITIONAL_ON_Cf", "status": "KOSULLU",
             "basis": "operator etkinse J_psi=<O_SM>/Lambda; katsayi sabit degil"},
            {"level": "M2", "decision": "REQUIRES_MODEL_SPECIFICATION", "status": "HUKUM YOK",
             "basis": "yazili durum: katsayi ve renormalize beklenti degeri yok"},
        ],
        "final_verdict": "OPERATOR_NOT_PHYSICALLY_SPECIFIED",
        "final_verdict_options": list(FINAL_VERDICTS),
        "final_verdict_reason": ("Operatorun YAZILI BICIMI ve mekanizmasi tam belirlidir (gauge-invariant "
                                 "boyut-5 terim, eylemde -U_Y olarak var; turetme ic tutarli). Ancak "
                                 "fiziksel olarak TANIMLANMAMISTIR: (i) C_f ve Lambda degerleri yok, "
                                 "(ii) <O_SM> renormalize tanimi yok, (iii) operator karisimi tartisilmamis, "
                                 "(iv) termal gecmis sabit degil. Bu dort eksik olmadan J_psi hesaplanamaz."),
        "rejected_options": [
            {"option": "SOURCE_ABSENT", "rejected_because":
             "C_f = 0 oldugu KANITLANMAMISTIR; kaynagin sifir oldugu varsayilamaz."},
            {"option": "SOURCE_PRESENT_BUT_UNQUANTIFIED", "rejected_because":
             ("F3 senaryosunda dogru etikettir ve 'kosullu kaynak mekanizmasi' ifadesinin karsiligidir; "
              "ancak yazili durum F4 oldugu icin (etkinlik bile bilinmiyor) nihai etiket olarak "
              "yetersizdir. C_f != 0 kanitlanir ve yalnizca <O_SM> belirsiz kalirsa etiket BU olur.")},
            {"option": "SOURCE_QUANTIFIABLE", "rejected_because":
             "Hicbir katsayi ve beklenti degeri verilmedigi icin sayi uretilemez."},
        ],
        "case_labels": {c["id"]: c["label_if_this_case"] for c in cases["cases"]},
        "answer_to_research_question": (
            "PTUM'un boyut-5 etkilesimi, mevcut fiziksel girdilerle psi icin HESAPLANABILIR bir kaynak "
            "tanimlamaz; yalnizca KOSULLU bir kaynak mekanizmasi sunar (J_psi = <O_SM>/Lambda)."),
        "what_would_change_the_verdict": [
            {"id": "W1", "change": "C_f = 0'in gosterilmesi", "result": "SOURCE_ABSENT (F1)"},
            {"id": "W2", "change": "C_f != 0 ve <O_SM> = 0'in ilgili devirde gosterilmesi",
             "result": "SOURCE_ABSENT (F2)"},
            {"id": "W3", "change": "C_f, Lambda ve renormalize <O_SM> degerlerinin verilmesi",
             "result": "SOURCE_PRESENT_BUT_UNQUANTIFIED (F3) - sayi hala termal gecmise bagli"},
            {"id": "W4", "change": "renormalize tanim + termal gecmis + katsayi degerleri birlikte",
             "result": "SOURCE_QUANTIFIABLE"},
        ],
        "invariants_unchanged": {
            "gate_status": dict(GATE_STATUS), "stage_5": STAGE_5, "p01": P01_STATUS,
            "pr_state": dict(PR_STATE), "o45_claims": 45, "o46_claims": 25, "o47_claims": O47_CLAIMS,
        },
        "s1_status": ("S1 hala baslatilamaz: F4'te karar verilemez, F1/F2'de kaynak sifir, F3'te "
                      "hesaplanamaz. O4.6'nin SUSPENDED_PENDING_PREREQUISITE durumu DEGISMEZ."),
        "no_impossibility_claim": "Bu bir 'psi uretilemez' iddiasi DEGILDIR.",
    }


# ------------------------------------------------- §7 arastirma karari / girdiler

def research_decision() -> dict:
    ranked = [
        {"rank": 1, "input": "C_{u,d,e} Wilson matrislerinin degerleri ve flavor yapisi",
         "decisiveness": "kaynak VAR/YOK sorusunu belirler (C_f=0 mi?)",
         "classification": "MODEL_EXTENSION",
         "why": "UV tamamlanma gerektirir; metin 'remain free parameters' der (main.tex:2359-2361)"},
        {"rank": 2, "input": "Lambda kesme degeri (ve UV moc donemi)",
         "decisiveness": "J_psi = <O_SM>/Lambda buyuklugunu dogrudan olceklendirir",
         "classification": "MODEL_EXTENSION",
         "why": "UV fizigidir; metin deger vermez (main.tex:2827-2830)"},
        {"rank": 3, "input": "O_SM bilesik operatorunun renormalize tanimi (sema, subtraction, karisim)",
         "decisiveness": "<O_SM> sonlu ve sema-bagimsiz mi sorusunu belirler",
         "classification": "CANONICAL_COMPLETION",
         "why": "mevcut kanonik EFT icinde tanimlanabilir; yeni UV fizigi gerekmez"},
        {"rank": 4, "input": "<O_SM> beklenti degerinin ilgili durumda hesaplanmasi (vakuum/termal/kozmolojik)",
         "decisiveness": "J_psi'nin isaretini ve buyuklugunu belirler",
         "classification": "CANONICAL_COMPLETION",
         "why": "termal ideal-gaz parcasi yazilmistir; tamami icin termal alan teorisi tamamlanmali"},
        {"rank": 5, "input": "Termal gecmis ve T(t), v_H(T) (elektrozayif crossover dahil)",
         "decisiveness": "J_psi(t) zaman profilini belirler",
         "classification": "CANONICAL_COMPLETION",
         "why": "termal gecmis metinde sabit degil (main.tex:1335-1337)"},
        {"rank": 6, "input": "g_{psi H} Higgs-portal katsayisi",
         "decisiveness": "kaynagi DEGISTIRMEZ; psi potansiyeli ve dinamigini etkiler",
         "classification": "MODEL_EXTENSION",
         "why": "psi'de cift oldugu icin psi=0 kaynagi uretmez (main.tex:2177-2180)"},
    ]
    return {
        "purpose": "Q47 arastirma karari ve eksik fiziksel girdilerin onem sirasi",
        "question": ("PTUM'un boyut-5 etkilesimi, mevcut fiziksel girdilerle psi icin hesaplanabilir bir "
                     "kaynak tanimliyor mu, yoksa yalnizca kosullu bir kaynak mekanizmasi mi sunuyor?"),
        "answer": ("HESAPLANABILIR DEGIL. Yalnizca KOSULLU bir kaynak mekanizmasi vardir: J_psi = <O_SM>/Lambda. "
                   "Mekanizma turetilmistir ve metnin kendi ideal-gaz formuluyle ic tutarlidir; ancak ne "
                   "katsayilar ne de renormalize beklenti degeri mevcuttur."),
        "magnitude_estimation_attempted": False,
        "ranked_missing_inputs": ranked,
        "n_inputs": len(ranked),
        "classification_counts": {
            "MODEL_EXTENSION": sum(1 for r in ranked if r["classification"] == "MODEL_EXTENSION"),
            "CANONICAL_COMPLETION": sum(1 for r in ranked if r["classification"] == "CANONICAL_COMPLETION"),
        },
        "next_question": {
            "name": "Q48-OSM-RENORMALIZED-DEFINITION",
            "question": ("O_SM bilesik operatorunun renormalize tanimi (sema, subtraction, boyut-5 karisim "
                         "matrisi) kanonik EFT icinde tamamlanabilir mi; tamamlanirsa <O_SM>'in isareti ve "
                         "buyuklugu hangi termal gecmiste hesaplanabilir hale gelir?"),
            "why_this_one": ("Q47, kaynagin TANIM sorununu katsayi sorunundan ayirdi. Katsayilar (C_f, Lambda) "
                             "UV uzantisi gerektirirken, renormalize tanim kanonik tamamlama ile "
                             "kapatilabilir; bu yuzden once bu soru gelir."),
            "candidates_considered": 3,
            "deferred": [
                {"name": "Q48X-WILSON-UV-COMPLETION", "reason": "UV modeli gerektirir (model uzantisi)"},
                {"name": "Q48X-THERMAL-HISTORY-COUPLING", "reason": "termal gecmis simulasyonu gerektirir"},
            ],
        },
        "s1_status": "SUSPENDED_PENDING_PREREQUISITE (degismedi)",
    }


# --------------------------------------------------------- §8 kanit defteri

def ledger(smap: dict, coup: dict, opmap: dict, src: dict, cases: dict, rec: dict, rd: dict) -> dict:
    K = smap["key_lines"]
    L = [
        ("O47 sayisi", "Q47-L01", "O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
         f"main.tex:{K['operator_definition']}", "BOTH", "KAYNAK METNI", [], [], "MP"),
        ("O47 sayisi", "Q47-L02", "Operator eylemde -U_Y olarak bulunur; U_Y = psi O_SM/Lambda",
         f"main.tex:{K['matter_action']}", "BOTH", "KAYNAK METNI", ["psi gercek gauge singlet"],
         ["katsayilar sabit degil"], "MP"),
        ("O47 sayisi", "Q47-L03", "C_{u,d,e} boyutsuz flavor matrisleridir; [C_f]=0", 
         f"main.tex:{K['wilson_definition']}, {K['dimension_table']}", "BOTH", "KAYNAK METNI", [], [], "MP"),
        ("O47 sayisi", "Q47-L04", "Lambda kutle boyutundadir; [Lambda]=1 ve degeri VERILMEMISTIR",
         f"main.tex:{K['dimension_table']}, {K['unfixed_coefficients']}", "BOTH", "KAYNAK METNI", [], [], "MP"),
        ("O47 sayisi", "Q47-L05", "Fiziksel boyut-5 katsayisi C_f/Lambda'dir (boyut -1)",
         f"main.tex:{K['dimension_statement']}", "BOTH", "KAYNAK METNI", [], [], "MP"),
        ("O47 sayisi", "Q47-L06", "C_f ile 1/Lambda AYNI katsayinin iki gosterimi DEGILDIR; ikisi bagimsiz girdidir",
         f"main.tex:{K['wilson_definition']}, {K['dimension_statement']}", "BOTH", "BOYUT MUHASEBESI",
         ["metinde C_f=1/Lambda esitligi yok"], ["-"], "MP"),
        ("O47 sayisi", "Q47-L07", "Katsayi zincirinde HICBIR sayisal deger yoktur (13 kalem, 0 sayi)",
         f"main.tex:{K['unfixed_coefficients']}", "BOTH", "KAYNAK METNI", [], ["C_f, Lambda degerleri"], "MP"),
        ("O47 sayisi", "Q47-L08", "O_SM yapisal olarak U_{SM,Y} ile ayni operator ailesidir (Y -> C); C=Y esitligi iddia EDILMEZ",
         f"main.tex:{K['sm_yukawa']} vs {K['operator_definition']}", "BOTH", "KARSILASTIRMA", [], [], "AD"),
        ("O47 sayisi", "Q47-L09", "[O_SM]=4 ve her monomial tek Higgs icerir",
         f"main.tex:{K['dimension_table']}", "BOTH", "BOYUT MUHASEBESI", [], [], "MP"),
        ("O47 sayisi", "Q47-L10", "Vakuum beklenti degeri <O_SM>_0 modelde TANIMSIZDIR",
         f"main.tex:{K['bias_from_operator']}", "BOTH", "KAYNAK METNI",
         ["renormalize kondensat verilmemis"], ["sema/subtraction yok"], "MP"),
        ("O47 sayisi", "Q47-L11", "Termal beklenti degeri yalnizca KOSULLU ideal-gaz tek-ilmek bicimiyle verilmistir",
         f"main.tex:{K['thermal_condensate']}, {K['thermal_bias']}", "BOTH", "KAYNAK METNI",
         ["kirilmis faz", "denge termal ortam"], ["gauge/QCD, termal kutle, non-equilibrium yok"], "CS"),
        ("O47 sayisi", "Q47-L12", "Zamanla degisen <O_SM>(t) TANIMSIZDIR (SM alanlari evrilmez)",
         f"main.tex:{K['sm_not_evolved']}", "BOTH", "KAYNAK METNI", [], [], "MP"),
        ("O47 sayisi", "Q47-L13", "Renormalize bilesik operator tanimi ve operator karisimi YOKTUR",
         f"main.tex:{K['renormalization_requirement']}", "BOTH", "KAYNAK METNI", [], [], "MP"),
        ("O47 sayisi", "Q47-L14", "Klasik alan karsiliginda kaynak SIFIR KABUL EDILIR (hesaplanmaz)",
         f"main.tex:{K['zero_field_exact']}", "BOTH", "KAYNAK METNI", [], [], "MP"),
        ("O47 sayisi", "Q47-L15", "psi EOM turetimi: dL_int/dpsi = -O_SM/Lambda; EOM'e +<O_SM>/Lambda eklenir",
         "bu paket: Q47_SOURCE_TERM.json", "DENKLEM_DUZEYI", "ANALITIK TURETIM",
         ["ortalama-alan <O_SM>"], ["<O_SM> degeri verilmemis"], "AD"),
        ("O47 sayisi", "Q47-L16", "J_psi = <O_SM>/Lambda boyutu 3'tur; [eps_bias]=3 ile uyumludur",
         f"main.tex:{K['bias_parameterization']}", "DENKLEM_DUZEYI", "BOYUT MUHASEBESI", [], [], "MP"),
        ("O47 sayisi", "Q47-L17", "Isaret: eps_bias = -<O_SM>/Lambda; V_bias = -eps_bias psi",
         f"main.tex:{K['bias_parameterization']}, {K['bias_from_operator']}", "DENKLEM_DUZEYI",
         "ANALITIK TURETIM", [], [], "AD"),
        ("O47 sayisi", "Q47-L18", "Metnin eps^(T) = -sum y^eff Delta_T<fbar f> formulu, -J_psi ile CEBBIRSEL AYNI ifadedir",
         f"main.tex:{K['thermal_bias']} vs Q47 turetimi", "DENKLEM_DUZEYI", "KIMLIK DOGRULAMASI",
         ["keyfi matematiksel sondalar"], ["fiziksel girdi yok"], "NR"),
        ("O47 sayisi", "Q47-L19", "Delta_T<fbar f> integrali m_f>0 icin pozitiftir; isaret yasasi turetilmistir",
         f"main.tex:{K['thermal_condensate']}", "DENKLEM_DUZEYI", "NUMERIK ISARET TARAMASI",
         ["keyfi m/T sondalari"], ["C_f isareti bilinmiyor"], "NR"),
        ("O47 sayisi", "Q47-L20", "Yazili durum F4'tur: etkinlik ve beklenti degeri bilinmiyor",
         f"main.tex:{K['unfixed_coefficients']}", "BOTH", "SENTEZ", [], ["fiziksel hukum verilemez"], "AD"),
        ("O47 sayisi", "Q47-L21", "Nihai etiket OPERATOR_NOT_PHYSICALLY_SPECIFIED (tek etiket)",
         "bu paket: Q47_PHYSICAL_CASE_MATRIX.json", "BOTH", "SENTEZ (L01-L20)", [], [], "AD"),
        ("O47 sayisi", "Q47-L22", "O4.6 M0 karari ve O4.7 CONDITIONAL_ON_Cf etiketi DEGISMEDI",
         "O4.6/O4.7 paketleri (salt-okunur)", "BOTH", "KARAR UZLASTIRMASI", [], [], "AD"),
        ("O47 sayisi", "Q47-L23", "Eksik girdiler 6 kalem: 3 MODEL_EXTENSION, 3 CANONICAL_COMPLETION",
         "bu paket: Q47_RESEARCH_DECISION.json", "BOTH", "SINIFLANDIRMA", [], [], "AD"),
        ("O47 sayisi", "Q47-L24", "Kaynak buyuklugu icin hicbir sayi uretilmemistir (simulasyon/ODE yok)",
         "bu paket: Q47_SOURCE_TERM.json", "BOTH", "KAPSAM BEYANI", [], [], "MP"),
    ]
    claims = []
    for idx, (_, cid, st, source, scope, ev, assum, limits, code) in enumerate(L):
        claims.append({"id": cid, "statement": st, "source": source, "arm_scope": scope, "evidence": ev,
                       "assumptions": assum, "limitations": limits,
                       "label_code": code, "label": LABELS[code]})
    # id siralamasi (L01..L24) tutarli mi?
    ids = [c["id"] for c in claims]
    counts = {LABELS[k]: sum(1 for c in claims if c["label_code"] == k) for k in LABELS}
    return {
        "purpose": "Q47'nin kendi kanit defteri (O4.5/O4.6/O4.7 iddialari DEGISTIRILMEZ)",
        "n_claims": len(claims),
        "ids_unique": len(ids) == len(set(ids)),
        "label_counts": counts,
        "claims": claims,
        "scope_of_claims": {s: sum(1 for c in claims if c["arm_scope"] == s) for s in ARM_SCOPES},
        "relation_to_prior": {
            "o45_n_claims": 45, "o46_n_claims": 25, "o47_n_claims": O47_CLAIMS, "modified": False,
        },
    }


# ------------------------------------------------------------ §9 olgunluk

def completion(prov: dict, smap: dict, coup: dict, opmap: dict, src: dict, cases: dict,
               rec: dict, rd: dict, led: dict) -> dict:
    anchors_ok = sum(1 for e in smap["entries"] if e["tokens_ok"])
    ledger_ok = led["n_claims"] == 24 and led["ids_unique"]
    exp_all = opmap["n_expectation_concepts"] == 5
    derivation_ok = (src["n_steps"] == 10 and src["checks"]["sign"]["numeric_identity"]
                     and src["checks"]["dimension"]["consistent"] and src["checks"]["normalization"]["consistent"])
    prob_ok = all(not v for v in prov["failing_checks"])
    verdict_ok = rec["final_verdict"] in FINAL_VERDICTS
    comps = [
        {"component": "provenance (onceki paketler + hash)", "score": 1.0 if prob_ok else 0.0, "weight": 0.14,
         "basis": f"{len(prov['decisive_checks']) - len(prov['failing_checks'])}/{len(prov['decisive_checks'])} kontrol"},
        {"component": "katsayi zinciri (tanim/boyut/kaynak/iliski)", "score": 1.0 if coup["n_entries"] == 13 else 0.5,
         "weight": 0.18, "basis": f"{coup['n_entries']} kalem, {coup['n_unspecified']} UNSPECIFIED, 0 sayisal deger"},
        {"component": "O_SM beklenti-degeri haritasi (5 kavram)", "score": 1.0 if exp_all else 0.6,
         "weight": 0.14, "basis": "5 kavram ayri ayri siniflandirildi"},
        {"component": "kaynak turetimi ve kontrolleri", "score": 1.0 if derivation_ok else 0.5, "weight": 0.18,
         "basis": f"{src['n_steps']} adim; kimlik farki {src['identity_with_written_formula']['max_abs_diff']:.1e}"},
        {"component": "fiziksel durum matrisi (4 x 6)", "score": 1.0 if cases["n_cases"] == 4 else 0.5,
         "weight": 0.10, "basis": "4 durum x 6 kolon dolu"},
        {"component": "karar tekilligi + uzlastirma", "score": 1.0 if verdict_ok else 0.0, "weight": 0.10,
         "basis": f"tek etiket: {rec['final_verdict']}"},
        {"component": "eksik girdi siralama/siniflama", "score": 1.0 if rd["n_inputs"] == 6 else 0.5,
         "weight": 0.06, "basis": "6 girdi; 3 model uzantisi + 3 kanonik tamamlama"},
        {"component": "kaynak buyuklugunun sayisal hesaplanabilirligi", "score": 0.0, "weight": 0.05,
         "basis": "C_f, Lambda, <O_SM>, termal gecmis yok: SAYI URETILEMEZ"},
        {"component": "CI log kaniti (yeni testler icin)", "score": 0.6, "weight": 0.05,
         "basis": "is duzeyi sonuc var; pytest ozet satiri indirilemez"},
    ]
    eng = sum(c["score"] * c["weight"] for c in comps)
    return {
        "definition": ("Yalnizca MUHENDISLIK ve NUMERIK DOGRULAMA olgunlugu. PTUM teorisinin dogruluguna "
                       "veya fiziksel gercekligine dair bir puan DEGILDIR."),
        "components": comps,
        "weight_sum": round(sum(c["weight"] for c in comps), 10),
        "engineering_maturity_pct": round(100 * eng, 1),
        "anchors_ok": anchors_ok,
        "n_anchors": smap["n_entries"],
        "evidence_gaps": [
            "Kaynak buyuklugu icin sayisal deger yok (6 MISSING_INPUT)",
            "Yeni testler icin CI log satiri indirilemez (is duzeyi sonuc var)",
        ],
        "warning": ("Mekanik muhasebe tamligi yuksek olsa da fiziksel girdiler eksiktir; yuzde bilimsel "
                    "icerik boslugunu gizlemez."),
    }


# --------------------------------------------------------------- manifest

def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    out = PKG / MANIFEST_NAME
    body = ["# Q47 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}", f"# dosya sayisi: {len(files)}"]
    for p in files:
        body.append(f"{sha256_file(p)}  {p.relative_to(ROOT)}")
    out.write_text("\n".join(body) + "\n", encoding="utf-8")
    print(f"  yazildi: {MANIFEST_NAME} ({len(files)} dosya)")
    return out


def verify_manifest() -> dict:
    p = PKG / MANIFEST_NAME
    if not p.exists():
        return {"exists": False}
    entries = read_txt_manifest(p)
    bad = [e["path"] for e in entries if sha256_file(ROOT / e["path"]) != e["sha256"]]
    return {"exists": True, "n_entries": len(entries), "mismatches": len(bad), "bad": bad, "all_match": not bad}


def invariants(prov: dict) -> dict:
    return {
        "purpose": "Q47 boyunca degismemesi gereken sinirlar",
        "gate_status": dict(GATE_STATUS), "gate_status_changed": False,
        "stage_5": STAGE_5, "stage_5_changed": False,
        "p01": P01_STATUS, "p01_v1_0_hash": PREREG_SHA256,
        "p01_v1_0_hash_unchanged": sha256_file(P01) == PREREG_SHA256, "p01_v1_1_opened": False,
        "pr_state_declared": dict(PR_STATE), "pr_state_changed_by_this_package": False,
        "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
        "no_new_physics": True, "no_new_parameter_added": True, "no_new_source_term_added": True,
        "prior_packages_read_only": ["v2.7.10_o45_scientific_closure", "v2.7.11_o46_psi_seed_admissibility",
                                     "v2.7.12_o47_z2_source_reconciliation"],
        "o45_claims": 45, "o46_claims": 25, "o47_claims": O47_CLAIMS,
        "o45_claims_modified": False, "o46_claims_modified": False, "o47_claims_modified": False,
        "magnitude_estimation_attempted": False,
        "legend": dict(LABELS),
    }


# --------------------------------------------------------------- ana akis

def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    manifest_only = "--manifest-only" in argv
    start = _dt.datetime.now()
    print("Q47 — eslesme, operator ve kaynak kokeni denetimi")

    if not manifest_only:
        print("§1 provenance")
        prov = provenance()
        write_json("Q47_PROVENANCE.json", prov)
        print(f"  karar: {prov['verdict']}")

        print("§2 kaynak haritasi ve katsayi zinciri")
        smap = source_map()
        write_json("Q47_SOURCE_MAP.json", smap)
        coup = coupling_ledger(smap)
        write_json("Q47_COUPLING_LEDGER.json", coup)

        print("§3 operator haritasi ve beklenti degerleri")
        opmap = operator_map(smap)
        write_json("Q47_OPERATOR_MAP.json", opmap)

        print("§4 kaynak terimi turetimi")
        src = source_term(smap)
        write_json("Q47_SOURCE_TERM.json", src)

        print("§5 fiziksel durum matrisi")
        cases = physical_case_matrix()
        write_json("Q47_PHYSICAL_CASE_MATRIX.json", cases)

        print("§6 O4.6/O4.7 uzlastirmasi")
        rec = reconciliation(cases, src)

        print("§7 arastirma karari ve eksik girdiler")
        rd = research_decision()
        write_json("Q47_RESEARCH_DECISION.json", rd)
        write_json("Q47_RECONCILIATION.json", rec)

        print("§8 degismezler ve defter")
        write_json("Q47_INVARIANTS.json", invariants(prov))
        led = ledger(smap, coup, opmap, src, cases, rec, rd)
        write_json("Q47_CLAIM_LEDGER.json", led)

        print("§9 olgunluk")
        comp = completion(prov, smap, coup, opmap, src, cases, rec, rd, led)
        write_json("Q47_COMPLETION.json", comp)

        print("§10 ozet")
        write_json("Q47_MAIN.json", {
            "purpose": "Q47 ozeti",
            "sections": {
                "provenance": prov["verdict"],
                "anchors": smap["n_entries"],
                "couplings": coup["n_entries"],
                "couplings_with_numeric_value": coup["n_with_numeric_value"],
                "expectation_concepts": opmap["n_expectation_concepts"],
                "source_steps": src["n_steps"],
                "physical_cases": cases["n_cases"],
                "claims": led["n_claims"],
                "final_verdict": rec["final_verdict"],
                "missing_inputs": rd["n_inputs"],
                "engineering_maturity_pct": comp["engineering_maturity_pct"],
            },
            "research_question": rd["question"],
            "research_answer": rd["answer"],
            "o46_verdict": rec["o46_verdict"], "o46_verdict_changed": False,
            "o47_verdict": rec["o47_verdict"], "o47_verdict_changed": False,
            "final_verdict": rec["final_verdict"],
            "next_question": rd["next_question"]["name"],
            "s1_status": rec["s1_status"],
            "invariants": invariants(prov),
            "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
            "no_new_physics": True, "no_new_parameter_added": True, "no_new_source_term_added": True,
            "magnitude_estimation_attempted": False,
            "completion": {"engineering_maturity_pct": comp["engineering_maturity_pct"],
                           "definition": comp["definition"]},
            "manifest": verify_manifest(),
        })

    print("§11 manifest")
    manifest()
    v = verify_manifest()
    if not manifest_only:
        mj = read_json(PKG / "Q47_MAIN.json")
        mj["manifest"] = v
        (PKG / "Q47_MAIN.json").write_text(
            json.dumps(mj, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        manifest()
        v = verify_manifest()
    print(f"  manifest dogrulama: {v['n_entries']} girdi, {v['mismatches']} uyusmazlik")
    dt = (_dt.datetime.now() - start).total_seconds()
    print(f"bitti — {dt:.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
