#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q48 - Reormalize edilmis SM bilesik operator tanimi (PTUM).

Bu modul YENI FIZIK URETMEZ; simulasyon/ODE/tarama calistirmaz; `C_f`, `Lambda`
ve `<O_SM>` icin metinde bulunmayan HICBIR sayisal deger atamaz.

Yaptigi is:

  * `main.tex` uzerinden O_SM'in kanonik (formal) tanimini yeniden olusturur ve
    dort ayrimi korur (acikca tanimli / kullanilan ama tanimsiz sembol / genel SM
    yapisi / PTUM'a ozel eksik girdi),
  * kuantum bilesik operatorun renormalizasyon HARITASINI cikarir
    (kanonik boyut, mu, Z_O yapisi, dalga fonksiyonu/Yukawa renormalizasyonu,
    EOM-redundant operatorler, Hermitiklik, gauge-invariance, anormal boyut,
    sema secimi) ve hesaplanmamis olanlari MISSING_INPUT olarak isaretler,
  * operator karisim DEFTERINI (baz + karisim yapisi) kurar; karisimi varsayilan
    bir sonuc olarak SUNMAZ,
  * psi kaynak teriminin renormalizasyonunu inceler
    (-psi_R/Lambda_R [O_SM]_R(mu)) ve bes soruyu ayri ayri yanitlar,
  * vakuum/termal beklenti degerleri icin formal gereksinimleri ve termal farkin
    sema bagimliligi tartismasini kaydeder,
  * A / B / C seviyelerini (formal operator / renormalize operator / fiziksel
    beklenti) ayri raporlar,
  * Q47 kararini yeniden degerlendirir (degistirmek icin kanit yeterli degilse
    DEGISTIRMEZ) ve Q48 etiketini secer,
  * eksik girdileri alti sinifa ayirir, kanit defterini ve manifesti uretir.

Dogrulamalar (yalnizca matematik; fiziksel parametre yok):
  - Hermitiklik kimligi: (ubar_L C v_R)^dagger = vbar_R C^dagger u_L
  - Kirallik ayrisimi: fbar_L C f_R + h.c. = Re C fbar f + i Im C fbar gamma5 f
  - Bu kimligin metnin y^S/y^P formuluyle (fazla 2 carpani OLMADAN) uyumu
  - Termal farkin T -> 0 limitinde sifira gitmesi (vakum cikarmasi)
  - Boyut muhasebesi tablosu

Bagimliliklar: yalnizca Python standart kutuphanesi (cmath dahil).
Yeniden uretim:
  python3 validation/v2.7.14_q48_osm_renormalized_definition/code/ptum_q48_renormalization.py
"""

from __future__ import annotations

import cmath
import datetime as _dt
import hashlib
import json
import math
import pathlib
import random
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.14_q48_osm_renormalized_definition"
TEX = ROOT / "main.tex"
O45 = ROOT / "validation/v2.7.10_o45_scientific_closure"
O46 = ROOT / "validation/v2.7.11_o46_psi_seed_admissibility"
O47 = ROOT / "validation/v2.7.12_o47_z2_source_reconciliation"
Q47 = ROOT / "validation/v2.7.13_q47_cf_provenance"
P01 = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
SIM = ROOT / "ptum_task1_simulation.py"

SCHEMA = "ptum.q48/v1.0"
MANIFEST_NAME = "Q48_SHA256_MANIFEST.txt"

HEAD_EXPECTED = "1b52630"
Q47_COMMIT = "1b52630"
Q47_PARENT = "2011a29"
TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"
SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"

MANIFEST_ENTRIES = {
    "o45": 34, "o46": 19, "o47": 26, "q47": 19,
}
CLAIMS_PRIOR = {"o45": 45, "o46": 25, "o47": 23, "q47": 24}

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
VERDICTS = ("FORMAL_OPERATOR_DEFINED", "RENORMALIZED_OPERATOR_DEFINED",
            "RENORMALIZATION_INCOMPLETE", "PHYSICAL_EXPECTATION_UNDEFINED",
            "OPERATOR_NOT_PHYSICALLY_SPECIFIED")
LEVELS = ("A", "B", "C")
MISSING_CLASSES = ("CANONICAL_THEORY_COMPLETION", "QUANTUM_STATE_DETERMINATION",
                   "SCHEME_AND_OPERATOR_BASIS", "THERMAL_COSMOLOGICAL_HISTORY",
                   "WILSON_COEFFICIENT_FIXING", "FUTURE_MODEL_EXTENSIONS")
EVIDENCE_TYPES = ("KAYNAK METNI", "BOYUT MUHASEBESI", "ANALITIK TURETIM", "NUMERIK KIMLIK",
                  "KARAR UZLASTIRMASI", "KAPSAM BEYANI", "SINIFLANDIRMA")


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


# ------------------------------------------------------------- kaynak capalari

ANCHOR_SPECS = [
    ("Q48-S01", "reheating_lagrangian", r"\mathcal{L}_{\rm rh} &= -\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", 0, 2,
     [r"\mathcal{L}_{\rm rh}", r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", r"g_{\psi H}\psi^2 H^\dagger H"]),
    ("Q48-S02", "operator_definition", r"\mathcal{O}_{\rm SM}={}&", 0, 7,
     [r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R", r"\bar L_L C_e H e_R",
      r"\mathrm{h.c.}", r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}"]),
    ("Q48-S03", "wilson_definition", r"where $C_{u,d,e}$ are dimensionless flavour matrices and", 0, 1,
     ["dimensionless flavour matrices", r"\widetilde H=i\sigma_2H^*"]),
    ("Q48-S04", "broken_phase_form", r"y^S_{\psi f}&=\frac{c^S_{fi}v}{\sqrt{2}\Lambda},\\", 6, 2,
     [r"C_{f,ii}=c^S_{fi}+i c^P_{fi}", r"y^S_{\psi f}", r"y^P_{\psi f}", r"\frac{c^S_{fi}v}{\sqrt{2}\Lambda}"]),
    ("Q48-S05", "pseudoscalar_vanishing", r"In a CP-even equilibrium ensemble the pseudoscalar one-point function", 0, 4,
     [r"\langle\bar f i\gamma_5 f\rangle_T", r"$y^S_{\psi f}$"]),
    ("Q48-S06", "z2_odd", r"dimension-five fermion operator is odd in $\psi$ and breaks that", 1, 3,
     ["dimension-five fermion operator is odd", "breaks that"]),
    ("Q48-S07", "gauge_scope", r"Assume $\psi$ is a real Standard Model gauge singlet", 1, 4,
     ["real Standard Model gauge singlet", "gauge-invariant dimension-five operator"]),
    ("Q48-S08", "not_renormalizable", r"it is not a renormalizable chiral-SM interaction", 0, 0,
     ["not a renormalizable chiral-SM interaction"]),
    ("Q48-S09", "sm_representations", r"Q_L & \mathbf 3 & \mathbf 2 & 1/6", 2, 5,
     [r"Q_L", r"u_R", r"d_R", r"L_L", r"e_R", r"H"]),
    ("Q48-S10", "higgs_sector", r"V_H(H)=-\mu_H^2H^\dagger H+\lambda_H(H^\dagger H)^2", 1, 2,
     [r"\widetilde H=i\tau^2H^*", r"\mu_H^2>0", r"\lambda_H>0"]),
    ("Q48-S11", "sm_yukawa", r"U_{{\rm SM},Y}=", 0, 5,
     [r"\bar Q_LY_dHd_R", r"\bar Q_LY_u\widetilde H u_R", r"\bar L_LY_eHe_R", r"3\times3"]),
    ("Q48-S12", "sm_lagrangian", r"\mathcal L_{\rm SM}^{(0)}={}&", 0, 8,
     [r"(D_\mu H)^\dagger D^\mu H", r"V_H(H)", r"U_{{\rm SM},Y}"]),
    ("Q48-S13", "matter_action", r"U_Y=\psi\mathcal O_{\rm SM}/\Lambda\), and", 8, 1,
     [r"S_{\rm matter}", r"\mathcal L_{\rm PTUM}^{(0)}", r"-U_Y-U_{\psi H}"]),
    ("Q48-S14", "dimension_statement", r"the chiral operator is a dimension-five EFT interaction", 0, 3,
     ["dimension-five EFT interaction", r"C_f/\Lambda", "not a renormalizable", "remain free parameters"]),
    ("Q48-S15", "dimension_table", r"=[g_{\psi H}]=[\lambda_H]=[Y_f]=[C_f]", 8, 2,
     [r"[U_Y]", r"[\Lambda]=[M_{\rm Pl}]", r"[C_f]=[g_s]"]),
    ("Q48-S16", "ms_bar_scheme", r"overline{\rm MS}$ renormalization scheme", 4, 1,
     ["renormalization scale", r"\mu_R", "symmetry-breaking scale", r"\overline{\rm MS}"]),
    ("Q48-S17", "zero_field_exact", r"with the expectation value of the SM source operator", 1, 1,
     ["expectation value of the SM source operator", "zero-field solution remains an exact classical solution"]),
    ("Q48-S18", "psi_eom", r"m_\psi^2\!\left(\frac{\alpha\Phi^2}{E_{\rm th}^2}-1\right)\psi", 1, 2,
     [r"\ddot\psi+3H\dot\psi", r"\lambda_\psi\psi^3"]),
    ("Q48-S19", "written_full_eom", r"-\frac{\mathcal O_{\rm SM}}{\Lambda}=0.", 5, 1,
     [r"\Box\psi", r"g_{\psi H}\psi H^\dagger H", r"-\frac{\mathcal O_{\rm SM}}{\Lambda}=0."]),
    ("Q48-S20", "fermion_eom_from_action", r"The fermion equations are obtained by varying", 0, 4,
     [r"U_{\rm tot,Y}", "do", "not imply", "homogeneous code evolves"]),
    ("Q48-S21", "bias_parameterization", r"[\epsilon_{\rm bias}]=3", 1, 2,
     [r"V_{\rm bias}=-\epsilon_{\rm bias}\psi", r"[\epsilon_{\rm bias}]=3"]),
    ("Q48-S22", "bias_required_inputs", r"The Wilson coefficients, renormalized SM expectation value", 0, 1,
     ["renormalized SM expectation value", "not fixed here"]),
    ("Q48-S23", "bias_from_operator", r"it does not fix this", 2, 2,
     [r"|C\langle\mathcal O_{\rm SM}\rangle|/\Lambda", "renormalized state", "explicitly breaks"]),
    ("Q48-S24", "renormalization_requirement", r"renormalization and effective potential must be specified", 0, 0,
     ["renormalization and effective potential must be specified"]),
    ("Q48-S25", "thermal_condensate", r"2N_c m_f T^2", 5, 10,
     [r"\Delta_T\langle\bar f f\rangle", r"e^{E_f(x)}+1", "Subtracting", "zero-temperature"]),
    ("Q48-S26", "y_eff", r"\operatorname{Re}[(C_f)_{ii}]v_H", 1, 1,
     [r"y_{\psi f}^{\rm eff}", r"\sqrt2\Lambda"]),
    ("Q48-S27", "thermal_bias", r"\epsilon_{\rm bias}^{(T)}", 0, 2,
     [r"\epsilon_{\rm bias}^{(T)}", r"\Delta_T\langle\bar f f\rangle"]),
    ("Q48-S28", "thermal_caveats", r"conditional one-loop ideal-gas contribution", 0, 7,
     ["conditional one-loop ideal-gas", "not a prediction of the PTUM bias", "operator renormalization"]),
    ("Q48-S29", "eom_redundancy", r"already accounted for in the off-shell trace", 1, 2,
     ["already accounted for in the off-shell trace", "EOM", r"-g^{\mu\nu}U_{{\rm SM},Y}"]),
    ("Q48-S30", "no_quantum_anomalies", r"quantum trace anomalies", 1, 2,
     ["quantum trace anomalies", "renormalized in-in effective action", "does not evolve these SM fields"]),
    ("Q48-S31", "cw_realtime_scope", r"real-time treatment of", 1, 2,
     ["real-time treatment of", "not specified here"]),
    ("Q48-S32", "thermal_history_machinery", r"T(N)&=\left(\frac{30\rho_r(N)}{\pi^2g_*}\right)^{1/4}", 3, 3,
     [r"T(N)", r"g_*", r"S_{\rm com}"]),
    ("Q48-S33", "no_right_handed_neutrino", r"no right-handed neutrino", 2, 1,
     ["fermion generations", "no right-handed neutrino"]),
    ("Q48-S34", "renorm_module_not_complete", r"not a completed renormalization prescription", 4, 1,
     [r"\Lambda_{\rm EFT}", r"\mu_R", "not a completed renormalization prescription"]),
    ("Q48-S35", "finite_renormalized_variance", r"need not be positive", 2, 2,
     [r"renormalized", r"need not be positive", "must be evaluated"]),
    ("Q48-S36", "unfixed_coefficients", r"coefficients $C_f$, cutoff $\Lambda$, Higgs-portal coupling", 0, 3,
     ["$C_f$", r"$\Lambda$", r"$g_{\psi H}$", "not fixed", "no PTUM benchmark value is assigned"]),
    ("Q48-S37", "no_rate_until_fixed", r"no numerical reheating rate follows", 1, 1,
     ["no numerical reheating rate follows", "Wilson matrices", "cutoff"]),
]


def source_map() -> dict:
    lines = tex_lines()
    entries, missing = [], []
    for sid, kind, needle, back, fwd, tokens in ANCHOR_SPECS:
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
        "purpose": "Q48 kaynak haritasi (operator tanimi, renormalizasyon, kaynak terimi, beklenti degerleri)",
        "tex_sha256": sha256_file(TEX), "tex_lines": len(lines),
        "n_entries": len(entries), "all_tokens_ok": not missing, "missing_tokens": missing,
        "key_lines": {k: by_kind[k]["line"] for k in sorted(by_kind)},
        "entries": entries,
    }


# ------------------------------------------------------------- S1 provenance

def provenance() -> dict:
    head = git("rev-parse", "HEAD").strip()
    cat = git("cat-file", "-p", Q47_COMMIT)
    parent = ""
    parts = cat.split("\n")
    if len(parts) > 1 and parts[1].startswith("parent "):
        parent = parts[1].split()[1][:7]
    scope = git("diff", "--name-status", f"{Q47_PARENT}..{Q47_COMMIT}")
    st = [ln.split("\t")[0] for ln in scope.strip().split("\n") if ln.strip() and not ln.startswith("__GIT")]
    counts = {"A": st.count("A"), "M": st.count("M"), "D": st.count("D")}

    manifests = {
        "o45": (read_json(O45 / "SHA256_MANIFEST_O45.json")["files"], "sha256"),
        "o46": (read_txt_manifest(O46 / "O46_SHA256_MANIFEST.txt"), "sha256"),
        "o47": (read_txt_manifest(O47 / "O47_SHA256_MANIFEST.txt"), "sha256"),
        "q47": (read_txt_manifest(Q47 / "Q47_SHA256_MANIFEST.txt"), "sha256"),
    }
    mchk = {}
    for k, (files, key) in manifests.items():
        bad = [f["path"] for f in files if sha256_file(ROOT / f["path"]) != f[key]]
        mchk[k] = {"observed": len(files), "expected": MANIFEST_ENTRIES[k],
                   "mismatches": len(bad), "bad": bad,
                   "match": len(files) == MANIFEST_ENTRIES[k] and not bad}

    prior_dirs = ["validation/v2.7.1_inventory_audit", "validation/v2.7.2_analytic_pump_bound",
                  "validation/v2.7.3_mathieu_floquet_audit", "validation/v2.7.4_energy_transfer_audit",
                  "validation/v2.7.5_o43_independent_falsification",
                  "validation/v2.7.6_o44_damped_nonautonomous_audit",
                  "validation/v2.7.7_o441_background_consistency",
                  "validation/v2.7.8_o442_quantitative_closure",
                  "validation/v2.7.9_o443_canonical_seed_closure",
                  "validation/v2.7.10_o45_scientific_closure",
                  "validation/v2.7.11_o46_psi_seed_admissibility",
                  "validation/v2.7.12_o47_z2_source_reconciliation",
                  "validation/v2.7.13_q47_cf_provenance"]
    dirty = [ln for ln in git("status", "--porcelain", "--", *prior_dirs).strip().split("\n") if ln.strip()]

    checks = {
        "q47_commit_exists": not cat.startswith("__GIT_ERROR__") and bool(cat.strip()),
        "q47_parent": {"observed": parent, "expected": Q47_PARENT, "match": parent == Q47_PARENT},
        "q47_change_scope": {"added": counts["A"], "modified": counts["M"], "deleted": counts["D"],
                             "match": counts == {"A": 21, "M": 0, "D": 0}},
        "tex_hash": {"observed": sha256_file(TEX), "expected": TEX_SHA256, "match": sha256_file(TEX) == TEX_SHA256},
        "sim_hash": {"observed": sha256_file(SIM), "expected": SIM_SHA256, "match": sha256_file(SIM) == SIM_SHA256},
        "prereg_hash": {"observed": sha256_file(P01), "expected": PREREG_SHA256,
                        "match": sha256_file(P01) == PREREG_SHA256},
        "prior_packages_untouched": {"unexpected_lines": dirty, "match": not dirty},
    }
    for k, v in mchk.items():
        checks[f"{k}_manifest"] = v
    failing = []
    for k, v in checks.items():
        ok = v["match"] if isinstance(v, dict) and "match" in v else bool(v)
        if not ok:
            failing.append(k)
    return {
        "purpose": "Q47 kanitinin ve donmus girdilerin depo duzeyinde dogrulanmasi (fiziksel iddia icermez)",
        "head_at_audit": head, "head_expected": HEAD_EXPECTED,
        "q47_commit": Q47_COMMIT, "q47_parent": Q47_PARENT,
        "claims_prior": dict(CLAIMS_PRIOR),
        "checks": checks, "decisive_checks": list(checks), "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "KISMI DOGRULAMA (eksik: " + ", ".join(failing) + ")",
        "git_available": not cat.startswith("__GIT_ERROR__"),
    }


# ------------------------------------------------- S2 kanonik operator tanimi

def operator_definition(smap: dict) -> dict:
    K = smap["key_lines"]
    components = [
        {"monomial": "Qbar_L C_d H d_R", "fermions": ["Q_L", "d_R"], "higgs": "H",
         "representations": {"Q_L": "(3,2,1/6)", "d_R": "(3,1,-1/3)", "H": "(1,2,1/2)"},
         "yukawa_analogue": "asagi-tip kuark", "complex_conjugate_included": True},
        {"monomial": "Qbar_L C_u Htilde u_R", "fermions": ["Q_L", "u_R"], "higgs": "Htilde = i tau_2 H^*",
         "representations": {"Q_L": "(3,2,1/6)", "u_R": "(3,1,2/3)", "H": "(1,2,1/2)"},
         "yukawa_analogue": "yukari-tip kuark", "complex_conjugate_included": True},
        {"monomial": "Lbar_L C_e H e_R", "fermions": ["L_L", "e_R"], "higgs": "H",
         "representations": {"L_L": "(1,2,-1/2)", "e_R": "(1,1,-1)", "H": "(1,2,1/2)"},
         "yukawa_analogue": "yuklu lepton", "complex_conjugate_included": True},
    ]
    four_way = {
        "explicitly_defined_in_text": [
            {"item": "O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
             "source": f"main.tex:{K['operator_definition']}"},
            {"item": "L_rh = -(psi/Lambda) O_SM - (1/2) g_psiH psi^2 H^dagger H",
             "source": f"main.tex:{K['reheating_lagrangian']}"},
            {"item": "U_Y = psi O_SM / Lambda, S_matter = int sqrt(-g)[L_PTUM + L_SM - U_Y - U_psiH]",
             "source": f"main.tex:{K['matter_action']}"},
            {"item": "Htilde = i tau_2 H^*; H dubleti (1,2,1/2)",
             "source": f"main.tex:{K['higgs_sector']}, {K['sm_representations']}"},
            {"item": "Tam psi EOM'de -O_SM/Lambda terimi",
             "source": f"main.tex:{K['written_full_eom']}-2101"},
            {"item": "Kirilmis fazda L_psi f = -psi fbar(y^S + i y^P gamma5) f, y^S = c^S v/(sqrt2 Lambda)",
             "source": f"main.tex:{K['broken_phase_form']}"},
        ],
        "used_but_not_fully_defined": [
            {"symbol": "C_{u,d,e}", "what_is_missing": "matris boyutu, bilesenler, flavor yapisi, degerler",
             "source": f"main.tex:{K['wilson_definition']}",
             "textual": "'dimensionless flavour matrices' - '3x3' ifadesi C icin YAZILMAMISTIR"},
            {"symbol": "C_f (diagonal)", "what_is_missing": "c^S, c^P degerleri",
             "source": f"main.tex:{K['broken_phase_form']}"},
            {"symbol": "Lambda", "what_is_missing": "deger ve UV mocu", "source": f"main.tex:{K['unfixed_coefficients']}"},
            {"symbol": "<O_SM>", "what_is_missing": "renormalize tanim, durum, deger",
             "source": f"main.tex:{K['renormalization_requirement']}"},
            {"symbol": "v_H (v)", "what_is_missing": "deger ve sicaklik/zaman bagimliligi",
             "source": f"main.tex:{K['y_eff']}"},
            {"symbol": "g_psiH", "what_is_missing": "deger", "source": f"main.tex:{K['unfixed_coefficients']}"},
        ],
        "generic_sm_structure": [
            {"item": "U_{SM,Y} = Qbar_L Y_d H d_R + Qbar_L Y_u Htilde u_R + Lbar_L Y_e H e_R + h.c.; Y: 3x3 karmasik",
             "source": f"main.tex:{K['sm_yukawa']}"},
            {"item": "L_SM^(0) (gauge + Higgs + fermion kinetik + Yukawa)", "source": f"main.tex:{K['sm_lagrangian']}"},
            {"item": "SU(3)xSU(2)xU(1) temsilleri tablosu", "source": f"main.tex:{K['sm_representations']}"},
            {"item": "Sag-elli notrino yok; uc fermiyon nesli", "source": f"main.tex:{K['no_right_handed_neutrino']}"},
        ],
        "ptum_specific_missing_physical_inputs": [
            {"item": "C_f degerleri (Wilson katsayilari)", "status": "MISSING_INPUT",
             "source": f"main.tex:{K['unfixed_coefficients']}"},
            {"item": "Lambda degeri", "status": "MISSING_INPUT", "source": f"main.tex:{K['unfixed_coefficients']}"},
            {"item": "<O_SM> renormalize beklenti degeri", "status": "MISSING_INPUT",
             "source": f"main.tex:{K['bias_from_operator']}"},
            {"item": "operator renormalizasyonu / karisim / sema", "status": "MISSING_INPUT",
             "source": f"main.tex:{K['renormalization_requirement']}"},
            {"item": "termal gecmis ve Higgs gecmisi", "status": "MISSING_INPUT",
             "source": f"main.tex:{K['unfixed_coefficients']}, {K['thermal_caveats']}"},
        ],
    }
    return {
        "purpose": "O_SM'in kanonik (formal) taniminin kaynaklardan yeniden olusturulmasi",
        "level": "A",
        "expression": "O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
        "source": f"main.tex:{K['operator_definition']}",
        "components": components, "n_monomials": 3, "includes_hc": True,
        "fields": {
            "fermions": ["Q_L", "u_R", "d_R", "L_L", "e_R"],
            "higgs": ["H", "Htilde = i tau_2 H^*"],
            "psi": "operatorun ICINDE YOK (psi yalnizca carpan olarak: psi/Lambda)",
        },
        "flavour_structure": {
            "textual": "C_{u,d,e} 'dimensionless flavour matrices'",
            "size_stated_for_C": False,
            "size_stated_for_Y": True,
            "size_Y": "3x3 karmasik",
            "assumed_by_this_package": None,
            "note": "Bu paket C'nin boyutunu/bilesenlerini VARSAYMAZ (kaynak belirtmedikce).",
        },
        "gauge_indices": {
            "textual": ("Metin SU(2)/SU(3) indekslerini ACIKCA yazmaz; yalnizca her monomialin "
                        "gauge-invariant oldugunu ve psi'nin singlet oldugunu belirtir."),
            "explicit_index_notation_in_text": False,
            "gauge_invariance_argument": ("Qbar(3bar,2) x H(1,2) -> (3bar,1) ile d_R(3,1) singlet; "
                                          "Lbar(1,2) x H(1,2) -> (1,1)/(1,3) - yalnizca (1,1) singlet; "
                                          "epsilon yapisi metinde yazili degildir."),
            "source": f"main.tex:{K['gauge_scope']}, {K['sm_representations']}",
        },
        "coefficient_normalization": {
            "expression": "L_int = -(psi/Lambda) O_SM",
            "dimension": {"psi": 1, "Lambda": 1, "O_SM": 4, "total": 4},
            "extra_factors": "yok (1/2 veya 1/Lambda^2 YOK)",
            "hc_handling": ("O_SM icinde h.c. ACIKCA vardir; kirallik projektorleri ile h.c. yutuldugunda "
                            "fazladan 2 carpani CIKMAZ (numerik kimlik ile dogrulandi)"),
            "source": f"main.tex:{K['operator_definition']}, {K['dimension_table']}, {K['dimension_statement']}",
        },
        "four_way_classification": four_way,
        "hermiticity": {"statement": "O_SM, h.c. dahil edildigi icin Hermitiktir", "source":
                        f"main.tex:{K['operator_definition']}", "verified_numerically": True},
        "level_A_status": "TAMAM",
        "level_A_note": ("Formal tanim (alan icerigi, monomlar, h.c., katsayi konumu) KAYNAKTA TAMDIR; "
                         "eksik olan sayisal/gauge-indeks/flavor ayrintilari ve renormalizasyon "
                         "tanimidir (Level B)."),
    }


# ------------------------------------------- S3 kuantum bilesik operator reormalizasyonu

def renormalization_map(smap: dict) -> dict:
    K = smap["key_lines"]
    requirements = [
        {"id": "R01", "item": "kanonik boyut", "status": "BELIRLENMIS",
         "value": "[O_SM] = 4", "source": f"main.tex:{K['dimension_table']}",
         "consequence": ("boyut-4 bilesik operator; ayni boyut ve ayni kuantum sayilarina sahip tum "
                         "operatorlerle karisabilir (boyut-5 DEGIL)"),
         "missing": False},
        {"id": "R02", "item": "renormalizasyon olcegi mu", "status": "KISMI",
         "value": "yalnizca skaler CW potansiyeli icin mu_R = O(E_th) secilir",
         "source": f"main.tex:{K['ms_bar_scheme']}",
         "consequence": "O_SM icin mu tanimi YOK", "missing": True},
        {"id": "R03", "item": "sema secimi", "status": "KISMI",
         "value": "MS-bar (c_i = 3/2) YALNIZCA skaler CW potansiyelinde kullanilir",
         "source": f"main.tex:{K['ms_bar_scheme']}",
         "consequence": "fermiyonik bilesik operator icin sema beyani YOK", "missing": True},
        {"id": "R04", "item": "dalga fonksiyonu renormalizasyonu (fermiyon, Higgs, psi)",
         "status": "YOK", "value": "Z_psi, Z_H, Z_f hesaplanmamis",
         "source": f"main.tex:{K['no_quantum_anomalies']}, {K['renorm_module_not_complete']}",
         "consequence": "Z_O carpani bu faktorlerden etkilenir; hicbiri verilmemistir", "missing": True},
        {"id": "R05", "item": "Yukawa parametresi renormalizasyonu",
         "status": "YOK", "value": "Y_f kosmasi verilmemis",
         "source": f"main.tex:{K['sm_yukawa']}",
         "consequence": "Y_f ve C_f ayni monomial yapisini paylastigi icin birlikte kosmasi gerekir",
         "missing": True},
        {"id": "R06", "item": "Z_O (carpan) ve Z_Oi (karisim) matrisi",
         "status": "YOK", "value": "TANIMSIZ",
         "source": f"main.tex:{K['renormalization_requirement']}",
         "consequence": "renormalize operator [O_SM]_R tanimlanamaz", "missing": True},
        {"id": "R07", "item": "anormal boyut gamma_O",
         "status": "YOK", "value": "hesaplanmamis",
         "source": f"main.tex:{K['renorm_module_not_complete']}",
         "consequence": "mu bagimliligi (kosma) bilinmiyor", "missing": True},
        {"id": "R08", "item": "EOM-redundant operatorler",
         "status": "KISMI", "value": ("metin YALNIZCA bir yerde EOM indirgemesine deginir "
                                      "(off-shell iz; -g^{mu nu} U_SM,Y yeniden eklenmez)"),
         "source": f"main.tex:{K['eom_redundancy']}",
         "consequence": ("EOM ile iliskili operatorlerin bazdan dusulmesi icin sistematik bir aciklama "
                         "YOKTUR; karisim hesabinda bu baz secimi gerekir"), "missing": True},
        {"id": "R09", "item": "Hermitiklik", "status": "BELIRLENMIS",
         "value": "O_SM h.c. dahil -> Hermitik", "source": f"main.tex:{K['operator_definition']}",
         "consequence": "Hermitik bazda Z matrisi Hermitik kisitla baglidir", "missing": False},
        {"id": "R10", "item": "gauge-invariance", "status": "BELIRLENMIS",
         "value": "her monomial SM gauge singleti; psi singlet",
         "source": f"main.tex:{K['gauge_scope']}, {K['sm_representations']}",
         "consequence": "karisim yalnizca gauge-singlet operatorlerle olabilir", "missing": False},
        {"id": "R11", "item": "sayac-terim (counterterm) yapisi",
         "status": "YOK", "value": "Z_O = 1 + delta Z_O ifadesi ve delta Z_O yok",
         "source": f"main.tex:{K['renorm_module_not_complete']}",
         "consequence": "tek-ilmek dahi hesaplanmamis", "missing": True},
        {"id": "R12", "item": "vakuum (sabit) cikarmasi",
         "status": "KISMI", "value": "termal ifadede 'Subtracting the zero-temperature vacuum condensate'",
         "source": f"main.tex:{K['thermal_condensate']}",
         "consequence": "operatorun kendisi icin subtraction kurali tanimli degil", "missing": True},
    ]
    formula = {
        "general_form": "[O_SM]_R(mu) = Z_O(mu) O_SM^bare + sum_i Z_Oi(mu) O_i^bare",
        "usable_in_this_package": False,
        "why": ("uygun operator bazisi, karisim yapisi ve Z katsayilari metinde YOKTUR; ifade bu nedenle "
                "YALNIZCA formal bir gereksinim olarak yazilir, sayisal/analitik olarak DOLDURULMAZ"),
        "requires": ["operator bazisi (boyut 4, ayni kuantum sayilari)",
                     "karisim matrisi Z_Oi", "anormal boyut gamma_O", "sema ve mu secimi",
                     "EOM-redundant operatorlerin bazdan cikarilmasi"],
        "no_numeric_assignment": {"Z_O": False, "Z_Oi": False, "gamma_O": False},
    }
    counting = {
        "statement": ("boyut-4, gauge-singlet, fermiyon-bilineer x Higgs yapisindaki operatorler: "
                      "3 nesil icin 3 tur x 3x3 flavor = 27 karmasik operator (h.c. Hermitiklik ile dahil)"),
        "assumptions": ["3 fermiyon nesli (main.tex:%d)" % K["no_right_handed_neutrino"],
                        "sag-elli notrino yok",
                        "C matrisinin boyutu VARSAYILMADI (flavor-duzeyi sayim)"],
        "n_complex_flavor_operators": 27,
        "additional_basis_elements": ["toplam turevler", "EOM ile yok olan (redundant) kombinasyonlar",
                                      "U_{SM,Y} (ayni monom yapisi, farkli katsayi)"],
        "computed_in_text": False,
    }
    return {
        "purpose": "kuantum bilesik operator O_SM'in renormalizasyon haritasi",
        "level": "B",
        "canonical_dimension": 4,
        "renormalization_formula": formula,
        "requirements": requirements,
        "n_requirements": len(requirements),
        "n_missing": sum(1 for r in requirements if r["missing"]),
        "n_satisfied": sum(1 for r in requirements if not r["missing"]),
        "operator_basis_counting": counting,
        "level_B_status": "EKSIK",
        "anomalous_dimension": {"symbol": "gamma_O", "status": "MISSING_INPUT",
                               "why": "hicbir ilmek hesabi metinde yok (main.tex:%d)" % K["no_quantum_anomalies"]},
        "scheme": {"used_in_text": "MS-bar (yalnizca skaler CW)", "source": f"main.tex:{K['ms_bar_scheme']}",
                   "for_O_SM": "MISSING_INPUT"},
        "conclusion": ("Formal operator tanimi (Level A) tamdir; RENORMALIZE operator tanimi (Level B) "
                       "EKSIKTIR: Z_O, Z_Oi, gamma_O, sema ve mu O_SM icin tanimli degildir."),
    }


# --------------------------------------------------- S4 operator karisim defteri

def mixing_ledger(smap: dict) -> dict:
    K = smap["key_lines"]
    basis = [
        {"id": "M01", "operator": "Qbar_L C_d H d_R", "dimension": 4, "gauge_singlet": True,
         "same_quantum_numbers_as_O_SM": True,
         "mixing_type": "O_SM'in KENDI bileseni (carpan Z_O)",
         "computed_in_text": False, "needs": "flavor-duzeyi Z matrisi"},
        {"id": "M02", "operator": "Qbar_L C_u Htilde u_R", "dimension": 4, "gauge_singlet": True,
         "same_quantum_numbers_as_O_SM": True,
         "mixing_type": "O_SM'in KENDI bileseni (carpan Z_O)", "computed_in_text": False,
         "needs": "flavor-duzeyi Z matrisi"},
        {"id": "M03", "operator": "Lbar_L C_e H e_R", "dimension": 4, "gauge_singlet": True,
         "same_quantum_numbers_as_O_SM": True,
         "mixing_type": "O_SM'in KENDI bileseni (carpan Z_O)", "computed_in_text": False,
         "needs": "flavor-duzeyi Z matrisi"},
        {"id": "M04", "operator": "U_{SM,Y} = Qbar_L Y_d H d_R + ... + h.c.", "dimension": 4,
         "gauge_singlet": True, "same_quantum_numbers_as_O_SM": True,
         "mixing_type": ("ZORUNLU karisim: O_SM ile AYNI monom yapisi; fiziksel olarak yalnizca "
                         "(Y_f + C_f psi/Lambda) kombinasyonu gorunur"),
         "computed_in_text": False, "needs": "Y_f ve C_f'nin birlikte kosmasi; sema"},
        {"id": "M05", "operator": "toplam turevler (partial_mu J^mu)", "dimension": 4,
         "gauge_singlet": True, "same_quantum_numbers_as_O_SM": "kismen",
         "mixing_type": "bazdan dusulebilir (fiziksel etkisiz)", "computed_in_text": False,
         "needs": "baz secimi"},
        {"id": "M06", "operator": "EOM ile yok olan kombinasyonlar (fermiyon/Higgs EOM)",
         "dimension": 4, "gauge_singlet": True, "same_quantum_numbers_as_O_SM": "kismen",
         "mixing_type": ("redundant; metin yalnizca off-shell iz baglaminda EOM indirgemesine deginir "
                         "(main.tex:%d)" % K["eom_redundancy"]),
         "computed_in_text": False, "needs": "sistematik redundant-operator analizi"},
        {"id": "M07", "operator": "psi-dressed Yukawa (psi fbar f)", "dimension": 4,
         "gauge_singlet": True, "same_quantum_numbers_as_O_SM": False,
         "mixing_type": ("ayni SM kuantum sayilari ama EK bir psi icerir; psi sayisi korunuyorsa "
                         "karismaz (psi'nin Z2'si burada kirilmis oldugundan dikkat gerekir)"),
         "computed_in_text": False, "needs": "psi sayisi/simetri analizi"},
        {"id": "M08", "operator": "boyut-6 dort-fermiyon operatorleri", "dimension": 6,
         "gauge_singlet": True, "same_quantum_numbers_as_O_SM": False,
         "mixing_type": "boyut uyusmazligi -> karismaz (boyut-6 etkileri bastirilmis)",
         "computed_in_text": False, "needs": "-"},
        {"id": "M09", "operator": "(H^dagger H) O_SM", "dimension": 6, "gauge_singlet": True,
         "same_quantum_numbers_as_O_SM": False,
         "mixing_type": "boyut 6 -> karismaz", "computed_in_text": False, "needs": "-"},
    ]
    return {
        "purpose": "operator karisim defteri (baz + karisim yapisi); karisim VARSAYILAN SONUC DEGILDIR",
        "level": "B",
        "basis": basis, "n_basis_elements": len(basis),
        "mandatory_mixing": ["M04"],
        "mandatory_mixing_reason": ("O_SM ve U_{SM,Y} ayni alan icerigine sahiptir; dolayisiyla "
                                    "renormalizasyon grubu altinda AYNI operator ailesidir ve fiziksel "
                                    "olarak yalnizca toplam katsayi gorunur."),
        "no_mixing_computed": True,
        "requirements_for_mixing": [
            "uygun operator bazisi (boyut 4, gauge-singlet, flavor-duzeyi)",
            "SM simetri kisitlari (SU(3)xSU(2)xU(1), CP)",
            "hesaplama duzeni (tek-ilmek en az)",
            "sema ve mu secimi",
            "EOM-redundant operatorlerin bazdan cikarilmasi",
        ],
        "not_assumed": "Bu defterde hicbir karisim katsayisi VARSAYILMAMIS veya hesaplanmamistir.",
        "textual_gap": ("metinde 'mixing' 4 kez gecer ve HICBIRI kuantum operator karisimi baglaminda "
                        "degildir: 1097 ve 1152 (flavour mixing), 2186 (flavour mixing constraints), "
                        "5750 (Hessian off-diagonal mixing). Kuantum operator karisimi metinde YOKTUR."),
        "flavour_mixing_status": {
            "statement": ("flavour matrisleri ve onlarin karisim kisitlari metinde belirtilmemistir; "
                          "nesil-bagimli atama bu nedenle gosterilemez"),
            "sources": ["main.tex:1097", "main.tex:1152", "main.tex:2186"],
            "consequence_for_basis": ("flavour-duzeyi baz sayimi (27) yalnizca YAPISAL bir sayimdir; "
                                      "gercek doku (texture) belirtilmedigi icin katsayi duzeyinde "
                                      "bir baz kurulamaz"),
            "assumed_by_this_package": None,
        },
    }


# ------------------------------------- S5 psi kaynak teriminin renormalizasyonu

def source_renormalization(smap: dict) -> dict:
    K = smap["key_lines"]
    answers = [
        {"q": "1. psi alaninin renormalizasyonu kaynak katsayisini nasil etkiler?",
         "answer": ("psi_R = Z_psi^{1/2} psi_bare yazilirsa L_int = -(Z_psi^{1/2} psi_R/Lambda) O_SM olur; "
                    "kaynak katsayisi Z_psi^{1/2} ile carpilir. Ayni sekilde O_SM'in kendi Z_O'su ve "
                    "Lambda'nin kosmasi da carpan olarak girer."),
         "input_needed": "Z_psi (psi dalga fonksiyonu renormalizasyonu)",
         "status": "MISSING_INPUT",
         "source": f"main.tex:{K['renorm_module_not_complete']}"},
        {"q": "2. 1/Lambda bagimsiz bir Wilson katsayisi olarak mi ele alinmali?",
         "answer": ("EFT icinde bagimsiz katsayi C_f/Lambda CARPIMIDIR (boyut -1); Lambda bir olcek "
                    "bookkeeping'idir ve EFT icinde KOSMAZ, kosan sey C_f(mu)'dur. Ancak Lambda'nin "
                    "degeri ve UV mocu FIZIKSEL girdidir (MISSING_INPUT)."),
         "input_needed": "Lambda degeri + C_f(mu) kosmasi",
         "status": "MISSING_INPUT",
         "source": f"main.tex:{K['dimension_statement']}, {K['unfixed_coefficients']}"},
        {"q": "3. C_f/Lambda carpimi icin hangi normalizasyon bilgileri gerekiyor?",
         "answer": ("(i) O_SM'in h.c. dahil normalizasyonu (metinde acik), (ii) H beklenti degeri "
                    "normalizasyonu (<H> = (0, v/sqrt2)) - metnin y^S = c^S v/(sqrt2 Lambda) ifadesi bu "
                    "konvansiyonu kullanir, (iii) y_f ile C_f arasindaki olcek farki (Y_f 3x3 karmasik, "
                    "C_f flavor matrisi), (iv) fermiyon dalga fonksiyonu normalizasyonu."),
         "input_needed": "(iii) ve (iv) eksik; (i) ve (ii) numerik kimlik ile dogrulandi",
         "status": "KISMI",
         "source": f"main.tex:{K['broken_phase_form']}"},
        {"q": "4. mu bagimliligi fiziksel gozlenebilirlerde nasil dengelenmeli?",
         "answer": ("gozlenebilir buyukluklerde mu bagimliligi, C_f(mu) kosmasi ile <O_SM>_R(mu) "
                    "(anormal boyut gamma_O) ve Y_f(mu) kosmasinin toplaminda ortadan kalkmalidir. "
                    "gamma_O ve beta fonksiyonlari metinde YOKTUR; dengeleme gosterilemez."),
         "input_needed": "gamma_O, beta(C_f), beta(Y_f)",
         "status": "MISSING_INPUT",
         "source": f"main.tex:{K['no_quantum_anomalies']}"},
        {"q": "5. Kaynak teriminin renormalizasyonu yalnizca O_SM operatorunun renormalizasyonundan mi ibaret?",
         "answer": ("HAYIR. En az: (i) Z_psi^{1/2}, (ii) Z_O ve Z_Oi karisimi, (iii) Lambda (UV girdisi), "
                    "(iv) Y_f/Higgs ve vev renormalizasyonu (<O_SM> icinde gorunur), (v) U_{SM,Y} ile "
                    "zorunlu karisim, (vi) potansiyeldeki sabit (vakum) cikarmasi."),
         "input_needed": "(i)-(vi) hepsi",
         "status": "MISSING_INPUT",
         "source": f"main.tex:{K['renormalization_requirement']}, {K['bias_from_operator']}"},
    ]
    return {
        "purpose": "psi kaynak teriminin renormalizasyonu: -psi_R/Lambda_R [O_SM]_R(mu)",
        "level": "B/C sinirinda",
        "expression": "L_int^R = -(psi_R/Lambda_R) [O_SM]_R(mu)",
        "answers": answers, "n_questions": len(answers),
        "n_missing": sum(1 for a in answers if a["status"] == "MISSING_INPUT"),
        "n_partial": sum(1 for a in answers if a["status"] == "KISMI"),
        "consistency_requirements": [
            "psi_R = Z_psi^{1/2} psi_bare",
            "[O_SM]_R = Z_O O_SM + sum_i Z_Oi O_i",
            "Lambda_R = Lambda (EFT icinde kosmaz) + UV mocu fiziksel girdi",
            "C_f(mu) kosmasi + gamma_O + beta(Y_f) dengelenmesi",
            "vakum (sabit) terimin potansiyelden cikarilmasi",
        ],
        "not_computed": "Z_psi, Z_O, Z_Oi, gamma_O, beta fonksiyonlari icin SAYISAL/ANALITIK deger URETILMEMISTIR.",
        "conclusion": ("kaynak teriminin renormalizasyonu, O_SM'in renormalizasyonundan DAHA FAZLASINI "
                       "gerektirir; hicbir carpan verilmedigi icin renormalize kaynak tanimlanamaz."),
    }


# ------------------------------------------- S6 beklenti degerleri (formal)

def expectation_requirements(smap: dict) -> dict:
    K = smap["key_lines"]
    concepts = [
        {"id": "EV1", "name": "Bare vakuum beklenti degeri <O_SM>_0^bare",
         "definition": "renormalize edilmemis operatorun vakuumda beklentisi",
         "status": "TANIMSIZ",
         "why": "metin bare beklenti degeri tanimlamaz; renormalize olmayan nicelik UV-iraksak olabilir",
         "source": f"main.tex:{K['bias_from_operator']}",
         "missing": ["operator subtraction kurali"]},
        {"id": "EV2", "name": "Reormalize vakuum beklenti degeri <O_SM>_0,R(mu)",
         "definition": "sema ve mu secilmis, subtraction yapilmis beklenti degeri",
         "status": "TANIMSIZ",
         "why": "metin 'does not fix this renormalized expectation value' der; sema/mu yok",
         "source": f"main.tex:{K['bias_from_operator']}, {K['renormalization_requirement']}",
         "missing": ["sema", "mu", "Z_O/Z_Oi", "vakuum subtraction"]},
        {"id": "EV3", "name": "Sonlu sicaklik beklenti degeri <O_SM>_T",
         "definition": "termodinamik dengede beklenti degeri",
         "status": "KISMI (kosullu)",
         "why": ("yalnizca ideal-gaz tek-ilmek farki Delta_T<fbar f> ve y^eff uzerinden verilir; "
                 "tam beklenti degeri degil"),
         "source": f"main.tex:{K['thermal_condensate']}, {K['y_eff']}, {K['thermal_bias']}",
         "missing": ["C_f", "v_H(T)", "T(t)", "gauge/QCD duzeltmeleri"]},
        {"id": "EV4", "name": "Vakumdan cikarilmis termal fark <O_SM>_T,R - <O_SM>_0,R",
         "definition": "UV-iraksak vakuum parcasinin cikarildigi termal fark",
         "status": "KISMI (formal olarak iyi-gudumlu)",
         "why": ("serbest Dirac gazi icin T-bagimsiz iraksama cikarilir; farkin onde gelen terimi "
                 "m_f T^2 ile orantilidir ve sicaklikla olceklenir"),
         "source": f"main.tex:{K['thermal_condensate']}",
         "missing": ["C_f", "etkilesim duzeltmeleri", "termal kutleler", "sema bagimsizligi kaniti"]},
    ]
    scheme = {
        "statement": ("termal fark, T-bagimsiz UV iraksamasini cikardigi icin onde gelen mertebede sema "
                      "bagimliligini AZALTIR; ancak etkilesim/gauge duzeltmeleri ve kutle yeniden "
                      "tanimlari sema bagimliligi getirebilir. Metin bu duzeltmeleri DISLAR."),
        "reduces_scheme_dependence": "ONDE GELEN MERTEBEDE EVET (serbest gaz)",
        "proven_in_text": False,
        "conditions": ["denge", "sabit fermiyon kutlesi", "ideal Dirac gazi", "vakum cikarmasi"],
        "source": f"main.tex:{K['thermal_condensate']}, {K['thermal_caveats']}",
        "numeric_check": "T -> 0 limitinde fark sifira gider (T^2 prefaktoru + ussel sonum)",
    }
    higgs = {
        "v_h": {"defined": False, "source": f"main.tex:{K['y_eff']}",
                "note": "v_H 'sabit kirilmis-faz Higgs VEV'i' olarak kullanilir; degeri ve T-bagimliligi yok"},
        "ew_transition": {"defined": False,
                          "source": f"main.tex:{K['thermal_caveats']}",
                          "note": "elektrozayif crossover termal bias ifadesinden ACIKCA dislanir"},
        "fermion_condensate": {"defined": "KISMI",
                               "source": f"main.tex:{K['thermal_condensate']}",
                               "note": "yalnizca Delta_T<fbar f> (ideal gaz) verilir; <fbar f>_0 renormalize degeri yok"},
    }
    return {
        "purpose": "vakuum ve termal beklenti degerleri icin formal gereksinimler",
        "concepts": concepts, "n_concepts": len(concepts),
        "status_counts": {s: sum(1 for c in concepts if c["status"] == s)
                          for s in sorted({c["status"] for c in concepts})},
        "thermal_difference": {
            "expression": "Delta<O_SM>_R = <O_SM>_T,R - <O_SM>_0,R",
            "written_form_in_text": "eps^(T) = -sum_f y^eff_{psi f} Delta_T<fbar f>",
            "source": f"main.tex:{K['thermal_bias']}",
            "scheme_discussion": scheme,
        },
        "higgs_and_condensates": higgs,
        "ptum_history": {
            "thermal_history_defined": False,
            "higgs_history_defined": False,
            "note": ("metinde homojen iki-akikanli termal gecmis MAKINERISI vardir (main.tex:%d) ancak "
                     "Higgs gecmisi ve EW crossover YOKTUR; ikisi de MISSING_INPUT'dir" % K["thermal_history_machinery"]),
        },
        "level_C_status": "TANIMSIZ",
        "no_value_assumed": "<O_SM> icin hicbir deger VARSAYILMAMISTIR.",
    }


# ------------------------------------------------------- S7 seviye ayrimi A/B/C

def levels(opdef: dict, renmap: dict, mix: dict, src: dict, ev: dict) -> dict:
    return {
        "purpose": "formal operator / renormalize operator / fiziksel beklenti seviyelerinin ayrilmasi",
        "levels": [
            {"level": "A", "name": "Formal operator tanimi",
             "content": "alan icerigi ve cebirsel yapi (monomlar, h.c., katsayi konumu, gauge-invariance)",
             "status": opdef["level_A_status"],
             "completed": ["O_SM ifadesi", "uc monomial + h.c.", "Htilde tanimi", "psi singlet",
                           "katsayi konumu (psi/Lambda)", "boyut 4", "Hermitiklik"],
             "missing": ["SU(2)/SU(3) indekslerinin acik yazimi (metinde yok)",
                         "C_{u,d,e} matris boyutu ve bilesenleri"]},
            {"level": "B", "name": "Reormalize operator",
             "content": "sema, olcek, operator bazisi ve karisim yapisi",
             "status": renmap["level_B_status"],
             "completed": ["kanonik boyut", "gauge-invariance", "Hermitiklik", "zorunlu U_SM,Y karisimi (yapisal)",
                           "karisim icin gereken baz sayimi"],
             "missing": ["Z_O", "Z_Oi", "gamma_O", "sema (O_SM icin)", "mu (O_SM icin)",
                         "EOM-redundant baz secimi", "karisim hesabi"]},
            {"level": "C", "name": "Fiziksel beklenti degeri",
             "content": "kuantum durumu, termal gecmis, renormalize beklenti degeri",
             "status": ev["level_C_status"],
             "completed": ["formal ifade (Delta_T<fbar f>, y^eff, eps^(T))", "vakum cikarmasi kavrami"],
             "missing": ["kuantum durumu", "termal gecmis", "v_H(T)/EW crossover", "C_f", "Lambda",
                         "<O_SM>_R degeri"]},
        ],
        "summary": {"A": "TAMAM", "B": "EKSIK", "C": "TANIMSIZ"},
        "key_rule": ("A'nin tamamlanmis olmasi, kaynak buyuklugunun HESAPLANABILIR oldugu anlamina GELMEZ."),
    }


# ------------------------------------------------- S8 Q47 kararinin yeniden degerlendirmesi

def reconciliation(levels_d: dict) -> dict:
    return {
        "purpose": "Q47 kararinin Q48 kanitlari karsisinda yeniden degerlendirilmesi",
        "q47_verdict": "OPERATOR_NOT_PHYSICALLY_SPECIFIED",
        "q47_verdict_changed": False,
        "q47_change_condition": ("Ancak Level B (renormalize operator) ve Level C (fiziksel beklenti) "
                                 "tamamlanirsa degistirilir; Q48 bunlari tamamlamamistir."),
        "q48_verdict": "RENORMALIZATION_INCOMPLETE",
        "q48_verdict_options": list(VERDICTS),
        "q48_verdict_reason": ("Level A tamamlandi (formal operator tanimi kaynakta tamdir ve bu pakette "
                               "yeniden olusturuldu). Level B EKSIK: Z_O, Z_Oi, gamma_O, sema ve mu "
                               "O_SM icin tanimli degil; karisim hesabi yok. Level C TANIMSIZ: kuantum "
                               "durumu, termal/Higgs gecmisi ve renormalize beklenti degeri yok. Bu nedenle "
                               "operator RENORMALIZE edilmis bicimde TANIMLI DEGILDIR."),
        "progression": {
            "FORMAL_OPERATOR_DEFINED": {"achieved": True, "level": "A",
                                        "note": "Q48'de elde edildi"},
            "RENORMALIZED_OPERATOR_DEFINED": {"achieved": False, "level": "B",
                                             "why": "Z_O/Z_Oi/gamma_O/sema/mu yok"},
            "RENORMALIZATION_INCOMPLETE": {"achieved": True, "level": "B",
                                           "note": "Q48'nin nihai etiketi"},
            "PHYSICAL_EXPECTATION_UNDEFINED": {"achieved": True, "level": "C",
                                               "note": "ek olarak dogrudur (Level C tanimsiz)"},
            "OPERATOR_NOT_PHYSICALLY_SPECIFIED": {"achieved": True, "level": "B/C",
                                                  "note": "Q47 etiketi; DEGISMEDI"},
        },
        "why_not_upgrade": [
            "Z_O ve Z_Oi icin hicbir hesaplama metinde yok",
            "anormal boyut gamma_O yok",
            "O_SM icin sema ve mu beyani yok",
            "EOM-redundant operatorler sistematik olarak belirlenmemis",
            "kuantum durumu ve termal gecmis tanimli degil",
        ],
        "why_not_downgrade_to_formal_only": ("Level A tamam olsa da operator fiziksel olarak hala "
                                             "tanimlanmamistir; bu nedenle yalnizca FORMAL_OPERATOR_DEFINED "
                                             "demek eksik kalir."),
        "levels_summary": levels_d["summary"],
        "invariants_unchanged": {
            "gate_status": dict(GATE_STATUS), "stage_5": STAGE_5, "p01": P01_STATUS,
            "pr_state": dict(PR_STATE), "claims_prior": dict(CLAIMS_PRIOR),
        },
        "s1_status": ("S1 hala baslatilamaz: kaynak ne tanimli (Level B eksik) ne de hesaplanabilir "
                      "(Level C tanimsiz). O4.6'nin SUSPENDED_PENDING_PREREQUISITE durumu DEGISMEZ."),
        "no_physics_claim": "Q48 yeni bir fiziksel sonuc uretmez; yalnizca tanim/eksik-girdi analizi yapar.",
    }


# ------------------------------------------------------- S9 eksik girdi siniflari

def missing_inputs(renmap: dict, mix: dict, src: dict, ev: dict) -> dict:
    items = [
        {"id": "MI-01", "class": "CANONICAL_THEORY_COMPLETION",
         "input": "Z_psi (psi dalga fonksiyonu) ve psi kutle/portal kosmasi",
         "why": "kaynak katsayisi Z_psi^{1/2} ile carpilir", "decisiveness": "yuksek"},
        {"id": "MI-02", "class": "CANONICAL_THEORY_COMPLETION",
         "input": "fermiyon ve Higgs dalga fonksiyonu renormalizasyonu (Z_f, Z_H)",
         "why": "bilesik operatorun Z_O'su bu faktorlerle karisir", "decisiveness": "yuksek"},
        {"id": "MI-03", "class": "SCHEME_AND_OPERATOR_BASIS",
         "input": "O_SM icin sema ve mu secimi",
         "why": "renormalize tanim semaya baglidir", "decisiveness": "yuksek"},
        {"id": "MI-04", "class": "SCHEME_AND_OPERATOR_BASIS",
         "input": "operator bazisi + EOM-redundant operatorlerin cikarilmasi",
         "why": "karisim matrisinin boyutu baza bagli", "decisiveness": "yuksek"},
        {"id": "MI-05", "class": "SCHEME_AND_OPERATOR_BASIS",
         "input": "Z_O ve Z_Oi (tek-ilmek en az) + anormal boyut gamma_O",
         "why": "renormalize operatorun kendisi", "decisiveness": "kritik"},
        {"id": "MI-06", "class": "QUANTUM_STATE_DETERMINATION",
         "input": "hangi kuantum durumu (vakuum / termal denge / non-equilibrium) ve ilk kosullar",
         "why": "beklenti degeri duruma baglidir", "decisiveness": "kritik"},
        {"id": "MI-07", "class": "QUANTUM_STATE_DETERMINATION",
         "input": "in-in (CTP) formalizmi ve vakum cikarma kurali",
         "why": "gercek-zamanli beklenti degeri icin gerekli; metin disliyor", "decisiveness": "yuksek"},
        {"id": "MI-08", "class": "THERMAL_COSMOLOGICAL_HISTORY",
         "input": "T(t), g_*(T) ve termal denge varsayiminin gecerlilik araligi",
         "why": "Delta_T<fbar f> sicakliga bagli", "decisiveness": "yuksek"},
        {"id": "MI-09", "class": "THERMAL_COSMOLOGICAL_HISTORY",
         "input": "v_H(T) ve elektrozayif crossover islem",
         "why": "kirilmis faz varsayimi v_H gerektirir", "decisiveness": "yuksek"},
        {"id": "MI-10", "class": "WILSON_COEFFICIENT_FIXING",
         "input": "C_{u,d,e} degerleri ve flavor yapisi",
         "why": "kaynak katsayisinin buyuklugu ve isareti", "decisiveness": "kritik"},
        {"id": "MI-11", "class": "WILSON_COEFFICIENT_FIXING",
         "input": "Lambda degeri ve UV mocu",
         "why": "C_f/Lambda olcegi", "decisiveness": "kritik"},
        {"id": "MI-12", "class": "WILSON_COEFFICIENT_FIXING",
         "input": "Y_f ve C_f'nin birlikte kosmasi (zorunlu karisim)",
         "why": "fiziksel olarak yalnizca toplam katsayi gorunur", "decisiveness": "orta"},
        {"id": "MI-13", "class": "FUTURE_MODEL_EXTENSIONS",
         "input": "UV tamamlanma (C_f ve Lambda'yi sabitleyen model)",
         "why": "katsayilarin fiziksel kokenini belirler", "decisiveness": "orta"},
        {"id": "MI-14", "class": "FUTURE_MODEL_EXTENSIONS",
         "input": "psi sektorunun tamamlanmasi (psi'nin kendi semasi, olasi Z2-restorasyonu)",
         "why": "psi renormalizasyonu ve simetri yapisi", "decisiveness": "orta"},
    ]
    counts = {c: sum(1 for i in items if i["class"] == c) for c in MISSING_CLASSES}
    return {
        "purpose": "renormalize O_SM'in vakuum/termal beklenti degerlerini hesaplamak icin eksik girdiler",
        "research_question": ("Renormalize edilmis O_SM operatorunun vakum ve termal beklenti degerlerini "
                              "PTUM'un kozmolojik arka planinda hesaplamak icin hangi kesin fiziksel ve "
                              "kuantum alan kurami girdileri eksiktir?"),
        "items": items, "n_items": len(items),
        "class_counts": counts,
        "summary": ("14 girdi alti sinifa ayrildi: 2 kanonik tamamlama, 2 kuantum durumu, 3 sema/baz, "
                    "2 termal gecmis, 3 Wilson katsayisi, 2 gelecek model uzantisi."),
        "critical_first": ["MI-05 (Z_O/Z_Oi/gamma_O)", "MI-06 (kuantum durumu)", "MI-10 (C_f)", "MI-11 (Lambda)"],
        "next_question": {
            "name": "Q49-OSM-ONE-LOOP-ANOMALOUS-DIMENSION",
            "question": ("O_SM bilesik operatorunun tek-ilmek Z_O/Z_Oi karisim matrisi ve anormal boyutu, "
                         "belirlenmis bir semada (ornegin MS-bar) ve EOM-redundant operatorler bazdan "
                         "cikarilarak hesaplanabilir mi; psi'ye bagli fermiyon kutle kaymasi sema-bagimsiz mi?"),
            "why_this_one": ("Q48, Level B'nin tamamlanmasi icin gereken ilk somut adimin Z_O/Z_Oi/gamma_O "
                             "oldugunu gosterdi; bu adim yeni UV fizigi veya simulasyon gerektirmez."),
            "candidates_considered": 3,
            "deferred": [
                {"name": "Q49X-THERMAL-SCHEME-INDEPENDENCE",
                 "reason": "termal alan teorisi ve termal gecmis girdisi gerektirir"},
                {"name": "Q49X-CF-UV-COMPLETION", "reason": "model uzantisi (UV tamamlanma) gerektirir"},
            ],
        },
        "does_not_change": ["Gate durumlari", "Stage-5", "P01 v1.0", "O4.5/O4.6/O4.7/Q47 iddialari"],
    }


# ------------------------------------------------------------ S10 kanit defteri

def ledger(smap: dict, opdef: dict, renmap: dict, mix: dict, src: dict, ev: dict,
           lev: dict, rec: dict, mi: dict) -> dict:
    K = smap["key_lines"]
    raw = [
        ("Q48-L01", "O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
         "O_SM = sum_{i=d,u,e} (Qbar veya Lbar) C_i (H veya Htilde) (d_R,u_R,e_R) + h.c.",
         f"main.tex:{K['operator_definition']}", "KAYNAK METNI", "yok (tanim duzeyi)",
         "Level A / tum sektorler", "gauge indeksleri metinde yazili degil", "MP"),
        ("Q48-L02", "Operator eylemde -U_Y olarak yer alir; U_Y = psi O_SM/Lambda",
         "S_matter supset -int sqrt(-g) psi O_SM/Lambda",
         f"main.tex:{K['matter_action']}", "KAYNAK METNI", "yok",
         "tam eylem", "katsayilar sabit degil", "MP"),
        ("Q48-L03", "O_SM'in kanonik boyutu 4'tur",
         "dim O_SM = 4", f"main.tex:{K['dimension_table']}", "BOYUT MUHASEBESI", "yok",
         "Level B (baz boyutu)", "-", "MP"),
        ("Q48-L04", "C_{u,d,e} boyutsuz flavor matrisleridir; boyut/bilesen metinde YAZILMAMISTIR",
         "dim C_f = 0; size(C_f) = ?", f"main.tex:{K['wilson_definition']}", "KAYNAK METNI", "yok",
         "Level A", "matris boyutu belirsiz", "MP"),
        ("Q48-L05", "Y_{u,d,e} 3x3 karmasik flavor matrisleridir (C icin bu ifade YOKTUR)",
         "size(Y_f) = 3x3 (complex)", f"main.tex:{K['sm_yukawa']}", "KAYNAK METNI", "yok",
         "genel SM yapisi", "C'ye tasinamaz", "MP"),
        ("Q48-L06", "Fiziksel katsayi C_f/Lambda'dir (boyut -1); Lambda EFT icinde kosmaz",
         "coeff = C_f/Lambda ; dim = -1", f"main.tex:{K['dimension_statement']}", "BOYUT MUHASEBESI",
         "sema-bagimsiz ifade", "Level B", "Lambda degeri yok", "AD"),
        ("Q48-L07", "H.c. dahil operator Hermitiktir",
         "(Qbar_L C H d_R + h.c.)^dagger = ayni ifade", f"main.tex:{K['operator_definition']}",
         "NUMERIK KIMLIK", "yok", "Level A", "-", "NR"),
        ("Q48-L08", "Kirallik ayrisimi: fbar_L C f_R + h.c. = Re C fbar f + i Im C fbar gamma5 f (fazladan 2 carpani YOK)",
         "fbar_L C f_R + h.c. = Re(C) fbar f + i Im(C) fbar gamma5 f",
         f"main.tex:{K['broken_phase_form']}", "NUMERIK KIMLIK", "yok",
         "Level A normalizasyonu", "fazla carpan olmadigi dogrulandi", "NR"),
        ("Q48-L09", "Metnin y^S/y^P formulu bu ayrisimla TUTARLIDIR (normalizasyon hatasi yok)",
         "y^S_{psi f} = c^S v/(sqrt2 Lambda), y^P = c^P v/(sqrt2 Lambda)",
         f"main.tex:{K['broken_phase_form']}", "NUMERIK KIMLIK", "yok", "Level A", "v degeri yok", "NR"),
        ("Q48-L10", "O_SM bir boyut-4 bilesik operator oldugu icin ayni boyut/kuantum sayilarindaki operatorlerle karisabilir",
         "[O_SM]_R = Z_O O_SM + sum_i Z_Oi O_i", f"main.tex:{K['renormalization_requirement']}",
         "ANALITIK TURETIM", "karisim varsayimi YOK", "Level B", "karisim matrisi bilinmiyor", "AD"),
        ("Q48-L11", "U_{SM,Y} ile karisim ZORUNLUDUR (ayni monom yapisi)",
         "L_supset (Y_f + C_f psi/Lambda) (Qbar H d_R) + ...", f"main.tex:{K['sm_yukawa']} vs {K['operator_definition']}",
         "ANALITIK TURETIM", "tek-ilmek karisim hesaplanmadi", "Level B", "kosma ve sema bilinmiyor", "AD"),
        ("Q48-L12", "Flavor-duzeyi baz sayisi: 3 nesil icin 27 karmasik operator (h.c. dahil)",
         "N_basis = 3 tur x 3x3 flavor = 27", f"main.tex:{K['no_right_handed_neutrino']}",
         "ANALITIK TURETIM", "C boyutu VARSAYILMADI (flavor duzeyi sayim)", "Level B",
         "EOM-redundant ve turev operatorleri haric", "AD"),
        ("Q48-L13", "Z_O, Z_Oi ve gamma_O metinde YOKTUR",
         "Z_O = 1 + delta Z_O (hesaplanmamis)", f"main.tex:{K['renorm_module_not_complete']}",
         "KAYNAK METNI", "-", "Level B", "hicbir ilmek hesabi yok", "MP"),
        ("Q48-L14", "Sema yalnizca skaler CW potansiyelinde (MS-bar, mu_R = O(E_th)) kullanilir; O_SM icin sema yok",
         "c_i = 3/2 (MS-bar), mu_R ~ E_th", f"main.tex:{K['ms_bar_scheme']}", "KAYNAK METNI", "-",
         "Level B", "O_SM icin sema/mu yok", "MP"),
        ("Q48-L15", "EOM-redundant operator baz secimi sistematik olarak yapilmamistir",
         "off-shell iz + EOM indirgemesi (yalnizca bir ornek)", f"main.tex:{K['eom_redundancy']}",
         "KAYNAK METNI", "-", "Level B", "baz tam belirlenmemis", "AD"),
        ("Q48-L16", "psi alaninin renormalizasyonu kaynak katsayisini Z_psi^{1/2} ile carpar",
         "L_int = -(Z_psi^{1/2} psi_R/Lambda) O_SM", f"main.tex:{K['renorm_module_not_complete']}",
         "ANALITIK TURETIM", "Z_psi hesaplanmadi", "Level B/C", "Z_psi bilinmiyor", "AD"),
        ("Q48-L17", "Kaynak teriminin renormalizasyonu O_SM'inkinden FAZLASINI gerektirir",
         "gereken: Z_psi, Z_O, Z_Oi, Y_f/Higgs, vev, U_SM,Y karisimi, vakum cikarmasi",
         f"main.tex:{K['renormalization_requirement']}", "ANALITIK TURETIM", "-", "Level B/C",
         "hicbir carpan verilmemis", "AD"),
        ("Q48-L18", "mu bagimliligi gozlenebilirlerde gamma_O + beta(C_f) + beta(Y_f) toplaminda dengelenmelidir",
         "d/dln(mu) [C_f/Lambda <O_SM>_R] = 0 (toplam)", f"main.tex:{K['no_quantum_anomalies']}",
         "ANALITIK TURETIM", "beta fonksiyonlari yok", "Level B/C", "dengeleme gosterilemez", "AD"),
        ("Q48-L19", "Bare ve renormalize vakuum beklenti degerleri TANIMSIZDIR",
         "<O_SM>_0^bare ve <O_SM>_0,R(mu) tanimsiz", f"main.tex:{K['bias_from_operator']}",
         "KAYNAK METNI", "-", "Level C", "sema/mu/subtraction yok", "MP"),
        ("Q48-L20", "Termal beklenti degeri yalnizca ideal-gaz farki uzerinden KISMI verilir",
         "Delta_T<fbar f> = (2 N_c m_f T^2/pi^2) int dx x^2/E (e^E+1)^{-1}",
         f"main.tex:{K['thermal_condensate']}", "KAYNAK METNI", "-", "Level C",
         "etkilesim/gauge/termal kutle yok", "CS"),
        ("Q48-L21", "Vakumdan cikarilmis termal fark T -> 0 limitinde sifira gider (sema bagimliligi onde gelen mertebede azalir)",
         "lim_{T->0} Delta_T<fbar f> = 0", f"main.tex:{K['thermal_condensate']}", "NUMERIK KIMLIK",
         "serbest gaz", "Level C", "etkilesim duzeltmeleri sema bagimliligi getirebilir", "NR"),
        ("Q48-L22", "v_H(T) ve elektrozayif crossover gecmisi TANIMSIZDIR",
         "v_H = const (girdi), crossover dislanmis", f"main.tex:{K['thermal_caveats']}",
         "KAYNAK METNI", "-", "Level C", "Higgs gecmisi yok", "MP"),
        ("Q48-L23", "Seviye ayrimi: A TAMAM, B EKSIK, C TANIMSIZ",
         "levels = {A: complete, B: incomplete, C: undefined}", "bu paket: Q48_LEVELS.json",
         "SINIFLANDIRMA", "-", "tum seviyeler", "-", "AD"),
        ("Q48-L24", "Q48 nihai etiketi RENORMALIZATION_INCOMPLETE; Q47 etiketi DEGISMEDI",
         "verdict = RENORMALIZATION_INCOMPLETE ; q47 unchanged", "bu paket: Q48_RECONCILIATION.json",
         "KARAR UZLASTIRMASI", "-", "Level B/C", "Level B/C tamamlanmadi", "AD"),
        ("Q48-L25", "Eksik girdiler 14 kalem ve 6 siniftir",
         "N_missing = 14 (6 sinif)", "bu paket: Q48_MISSING_INPUTS.json", "SINIFLANDIRMA", "-",
         "Level B/C", "-", "AD"),
        ("Q48-L26", "C_f, Lambda, <O_SM>, Z_O icin HICBIR sayisal deger atanmamistir",
         "numeric assignments = 0", "bu paket: Q48_OPERATOR_DEFINITION.json", "KAPSAM BEYANI", "-",
         "tum seviyeler", "-", "MP"),
    ]
    claims = []
    for cid, st, expr, source, ev_type, renorm, scope, unc, code in raw:
        claims.append({
            "id": cid, "statement": st, "mathematical_expression": expr, "source": source,
            "evidence_type": ev_type, "renormalization_assumption": renorm,
            "physical_scope": scope, "uncertainty": unc,
            "decision_label_code": code, "decision_label": LABELS[code],
        })
    ids = [c["id"] for c in claims]
    return {
        "purpose": "Q48 kanit defteri (her iddia: ID, matematiksel ifade, kaynak, kanit turu, "
                   "renormalizasyon varsayimi, fiziksel kapsam, belirsizlik, karar etiketi)",
        "n_claims": len(claims), "ids_unique": len(ids) == len(set(ids)),
        "label_counts": {LABELS[k]: sum(1 for c in claims if c["decision_label_code"] == k) for k in LABELS},
        "claims": claims,
        "required_fields": ["id", "mathematical_expression", "source", "evidence_type",
                            "renormalization_assumption", "physical_scope", "uncertainty", "decision_label"],
        "relation_to_prior": {"o45": 45, "o46": 25, "o47": 23, "q47": 24, "modified": False},
    }


# ------------------------------------------------------------------ olgunluk

def completion(prov, smap, opdef, renmap, mix, src, ev, lev, rec, mi, led) -> dict:
    anchors_ok = sum(1 for e in smap["entries"] if e["tokens_ok"]) == smap["n_entries"]
    comps = [
        {"component": "provenance (onceki paketler + hash)", "score": 1.0 if not prov["failing_checks"] else 0.0,
         "weight": 0.10,
         "basis": f"{len(prov['decisive_checks']) - len(prov['failing_checks'])}/{len(prov['decisive_checks'])} kontrol"},
        {"component": "formal operator tanimi (Level A)", "score": 1.0 if opdef["level_A_status"] == "TAMAM" else 0.5,
         "weight": 0.16, "basis": "3 monomial + h.c. + katsayi konumu + dortlu ayrim"},
        {"component": "renormalizasyon haritasi (Level B gereksinimleri)", "score": 1.0,
         "weight": 0.16, "basis": f"{renmap['n_requirements']} gereksinim, {renmap['n_missing']} eksik olarak isaretlendi"},
        {"component": "operator karisim defteri", "score": 1.0 if mix["n_basis_elements"] == 9 else 0.5,
         "weight": 0.11, "basis": "9 baz elemani; zorunlu karisim M04 isaretlendi"},
        {"component": "psi kaynak terimi renormalizasyonu (5 soru)", "score": 1.0 if src["n_questions"] == 5 else 0.5,
         "weight": 0.11, "basis": f"5 soru; {src['n_missing']} MISSING_INPUT + {src['n_partial']} KISMI"},
        {"component": "beklenti degeri gereksinimleri", "score": 1.0 if ev["n_concepts"] == 4 else 0.5,
         "weight": 0.10, "basis": "4 kavram + termal fark + sema tartismasi"},
        {"component": "seviye ayrimi A/B/C", "score": 1.0 if lev["summary"] == {"A": "TAMAM", "B": "EKSIK", "C": "TANIMSIZ"} else 0.5,
         "weight": 0.06, "basis": "3 seviye ayri raporlandi"},
        {"component": "Q47 uzlastirmasi + tek etiket", "score": 1.0 if rec["q48_verdict"] in VERDICTS else 0.0,
         "weight": 0.06, "basis": f"Q48: {rec['q48_verdict']}; Q47 degismedi"},
        {"component": "eksik girdi siniflandirmasi", "score": 1.0 if mi["n_items"] == 14 and len(mi["class_counts"]) == 6 else 0.5,
         "weight": 0.04, "basis": "14 girdi / 6 sinif"},
        {"component": "Z_O / Z_Oi / gamma_O'nun SAYISAL hesabi", "score": 0.0, "weight": 0.05,
         "basis": "metinde hicbir ilmek hesabi yok; sayi URETILEMEZ"},
        {"component": "fiziksel beklenti degerinin hesabi", "score": 0.0, "weight": 0.05,
         "basis": "kuantum durumu/termal gecmis/C_f yok; sayi URETILEMEZ"},
    ]
    eng = sum(c["score"] * c["weight"] for c in comps)
    return {
        "definition": ("Yalnizca MUHENDISLIK ve NUMERIK DOGRULAMA olgunlugu. PTUM teorisinin dogruluguna "
                       "veya fiziksel gercekligine dair bir puan DEGILDIR."),
        "components": comps, "weight_sum": round(sum(c["weight"] for c in comps), 10),
        "engineering_maturity_pct": round(100 * eng, 1),
        "anchors_ok": anchors_ok, "n_anchors": smap["n_entries"],
        "evidence_gaps": [
            "Z_O / Z_Oi / gamma_O / Z_psi icin hicbir sayisal ya da analitik katsayi yok",
            "fiziksel beklenti degeri icin durum/termal gecmis/katsayi yok",
            "yeni testler icin CI pytest ozet satiri indirilemiyor (is duzeyi sonuc alinabilir)",
        ],
        "warning": ("Mekanik muhasebe tamligi yuksek olsa da Level B ve Level C'de fiziksel girdiler "
                    "eksiktir; yuzde bu bosluklari gizlemez."),
    }


# --------------------------------------------- SN numerik kimlik dogrulamalari

def _cmat_mul(a, b):
    n, m, p = len(a), len(b), len(b[0])
    return [[sum(a[i][k] * b[k][j] for k in range(m)) for j in range(p)] for i in range(n)]


def _cmat_vec(a, v):
    return [sum(a[i][j] * v[j] for j in range(len(v))) for i in range(len(a))]


def _cvec_add(a, b, ka=1.0, kb=1.0):
    return [ka * a[i] + kb * b[i] for i in range(len(a))]


def _gamma_matrices():
    """Weyl temsili: gamma0, gamma1..3, gamma5 (4x4 karmasik)."""
    I = [[1 + 0j, 0j], [0j, 1 + 0j]]
    Z = [[0j, 0j], [0j, 0j]]
    s1 = [[0j, 1 + 0j], [1 + 0j, 0j]]
    s2 = [[0j, -1j], [1j, 0j]]
    s3 = [[1 + 0j, 0j], [0j, -1 + 0j]]
    def blk(a, b, c, d):
        return [a[i] + b[i] for i in range(2)] + [c[i] + d[i] for i in range(2)]
    g0 = blk(Z, I, I, Z)
    g1 = blk(Z, s1, [[-x for x in row] for row in s1], Z)
    g2 = blk(Z, s2, [[-x for x in row] for row in s2], Z)
    g3 = blk(Z, s3, [[-x for x in row] for row in s3], Z)
    g5 = _cmat_mul(_cmat_mul(_cmat_mul(g0, g1), g2), g3)
    g5 = [[1j * g5[i][j] for j in range(4)] for i in range(4)]
    return g0, (g1, g2, g3), g5


def _PL(g5, sign):
    # sign=+1 -> P_L = (1-g5)/2 ; sign=-1 -> P_R = (1+g5)/2
    out = [[0j] * 4 for _ in range(4)]
    for i in range(4):
        for j in range(4):
            d = 1.0 if i == j else 0.0
            out[i][j] = 0.5 * (d - sign * g5[i][j])
    return out


def _bar(g0, v):
    """vbar = v^dagger gamma0"""
    vd = [complex(v[i]).conjugate() for i in range(4)]
    return [sum(vd[i] * g0[i][j] for i in range(4)) for j in range(4)]


def _bilinear(bar, mat, vec):
    return sum(bar[i] * mat[i][j] * vec[j] for i in range(4) for j in range(4))


def numeric_identities() -> dict:
    """Yalnizca matematik: Hermitiklik, kirallik ayrisimi, y^S normalizasyonu, termal T->0."""
    rng = random.Random(20261225)
    g0, gvec, g5 = _gamma_matrices()
    PL, PR = _PL(g5, +1), _PL(g5, -1)
    checks = []

    # gamma5 ozellikleri
    g5sq = _cmat_mul(g5, g5)
    idm = [[1 + 0j if i == j else 0j for j in range(4)] for i in range(4)]
    checks.append({"id": "N0", "name": "gamma5^2 = 1", "max_abs_diff":
                   max(abs(g5sq[i][j] - idm[i][j]) for i in range(4) for j in range(4)),
                   "tolerance": 1e-12})

    # N1: Hermitiklik kimligi (ubar_L X v_R)^dagger = vbar_R X^dagger u_L
    worst = 0.0
    for _ in range(50):
        u = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(4)]
        v = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(4)]
        X = complex(rng.gauss(0, 1), rng.gauss(0, 1))
        uL = _cmat_vec(PL, u)
        vR = _cmat_vec(PR, v)
        A = _bilinear(_bar(g0, uL), [[X if i == j else 0j for j in range(4)] for i in range(4)], vR)
        Xd = complex(X).conjugate()
        B = _bilinear(_bar(g0, vR), [[Xd if i == j else 0j for j in range(4)] for i in range(4)], uL)
        worst = max(worst, abs(complex(A).conjugate() - B))
    checks.append({"id": "N1", "name": "(ubar_L C v_R)^dagger = vbar_R C^dagger u_L",
                   "max_abs_diff": worst, "tolerance": 1e-12})

    # N2: kirallik ayrisimi fbar_L X f_R + h.c. = Re X fbar f + i Im X fbar g5 f
    worst2 = 0.0
    for _ in range(50):
        f = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(4)]
        X = complex(rng.gauss(0, 1), rng.gauss(0, 1))
        fL, fR = _cmat_vec(PL, f), _cmat_vec(PR, f)
        Xm = [[X if i == j else 0j for j in range(4)] for i in range(4)]
        Xdm = [[complex(X).conjugate() if i == j else 0j for j in range(4)] for i in range(4)]
        lhs = (_bilinear(_bar(g0, fL), Xm, fR)
               + _bilinear(_bar(g0, fR), Xdm, fL))
        re, im = X.real, X.imag
        rhs = (re * _bilinear(_bar(g0, f), idm, f)
               + 1j * im * _bilinear(_bar(g0, f), g5, f))
        worst2 = max(worst2, abs(lhs - rhs))
    checks.append({"id": "N2", "name": "fbar_L C f_R + h.c. = Re C fbar f + i Im C fbar g5 f",
                   "max_abs_diff": worst2, "tolerance": 1e-12,
                   "note": "fazladan 2 carpani YOKTUR; normalizasyon metinle tutarli"})

    # N3: y^S = c^S v/(sqrt2 Lambda) ifadesinin metnin L_psi f formulu ile uyumu
    worst3, worst3_rel = 0.0, 0.0
    for _ in range(50):
        cS, cP = rng.uniform(-2, 2), rng.uniform(-2, 2)
        v = rng.uniform(1, 10)
        Lam = rng.uniform(10, 1000)
        psi = rng.uniform(-1, 1)
        f = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(4)]
        yS = cS * v / (math.sqrt(2.0) * Lam)
        yP = cP * v / (math.sqrt(2.0) * Lam)
        lhs = -psi * _bilinear(_bar(g0, f),
                               [[(yS if i == j else 0j) for j in range(4)] for i in range(4)], f) \
              - psi * 1j * yP * _bilinear(_bar(g0, f), g5, f)
        X = complex(cS, cP)
        fL, fR = _cmat_vec(PL, f), _cmat_vec(PR, f)
        Xm = [[X if i == j else 0j for j in range(4)] for i in range(4)]
        Xdm = [[complex(X).conjugate() if i == j else 0j for j in range(4)] for i in range(4)]
        rhs = -(psi / Lam) * (v / math.sqrt(2.0)) * (
            _bilinear(_bar(g0, fL), Xm, fR) + _bilinear(_bar(g0, fR), Xdm, fL))
        d = abs(lhs - rhs)
        worst3 = max(worst3, d)
        worst3_rel = max(worst3_rel, d / max(1e-300, abs(lhs)))
    checks.append({"id": "N3", "name": "L_psi f formulu ile C_f = c^S + i c^P ayrisiminin uyumu",
                   "max_abs_diff": worst3, "max_rel_diff": worst3_rel, "tolerance": 1e-10,
                   "yS": "c^S v/(sqrt2 Lambda)", "yP": "c^P v/(sqrt2 Lambda)",
                   "note": "fazla 2 carpani yok; metnin normalizasyonu kendi icinde tutarli"})

    # N4: termal farkin T -> 0 davranisi (vakum cikarmasi)
    def thermal(z, n=4000, xmax=None):
        if z <= 0:
            return 1.0
        xmax = xmax if xmax is not None else max(30.0, 12.0 * z)
        h = xmax / n

        def integrand(x):
            e = math.sqrt(x * x + z * z)
            try:
                return x * x / e / (math.exp(e) + 1.0)
            except OverflowError:
                return 0.0
        s = integrand(0.0) + integrand(xmax)
        for i in range(1, n):
            s += (4.0 if i % 2 else 2.0) * integrand(i * h)
        return z * z * s * h / 3.0
    vals = {z: thermal(float(z)) for z in (1, 2, 5, 10, 20, 40)}
    zs = sorted(vals)
    peak = max(vals, key=lambda k: vals[k])
    tail = [z for z in zs if z >= peak]
    tail_decreasing = all(vals[a] > vals[b] for a, b in zip(tail, tail[1:]))
    checks.append({"id": "N4", "name": "Delta_T<fbar f> ~ T^2 * F(m/T); T -> 0 limitinde sifira gider",
                   "F_values": {str(k): round(v, 12) for k, v in vals.items()},
                   "peak_z": peak, "tail_decreasing": tail_decreasing,
                   "z_trend": {str(k): round(vals[k], 12) for k in zs},
                   "limit_zero_at_z40": abs(vals[40.0]) < 1e-10,
                   "tolerance": 1e-10,
                   "note": "vakum (sabit) terimin cikarilmasi T-bagimsiz iraksakligi kaldirir"})

    # N5: boyut muhasebesi
    dims = {"psi": 1, "Lambda": 1, "O_SM": 4}
    checks.append({"id": "N5", "name": "boyut muhasebesi",
                   "U_Y_dim": dims["psi"] + dims["O_SM"] - dims["Lambda"],
                   "coefficient_dim": 0 - dims["Lambda"],
                   "expected_U_Y_dim": 4, "expected_coefficient_dim": -1,
                   "ok": (dims["psi"] + dims["O_SM"] - dims["Lambda"] == 4
                          and (0 - dims["Lambda"]) == -1),
                   "note": "C_f boyutsuz oldugu icin katsayi C_f/Lambda boyutu -1"})

    verdicts = []
    for c in checks:
        if c["id"] == "N5":
            verdicts.append(bool(c["ok"]))
        elif c["id"] == "N4":
            verdicts.append(bool(c["tail_decreasing"] and c["limit_zero_at_z40"]))
        elif "max_abs_diff" in c:
            verdicts.append(c["max_abs_diff"] <= c["tolerance"])
    return {
        "purpose": "numerik kimlik dogrulamalari (yalnizca matematik; fiziksel parametre icermez)",
        "n_checks": len(checks), "checks": checks,
        "all_passed": all(verdicts),
        "failing": [c["id"] for c, ok in zip(checks, verdicts) if not ok],
        "deterministic_seed": 20261225,
        "no_physics_input": ("Hicbir kontrol PTUM parametresi, C_f, Lambda veya <O_SM> degeri "
                             "kullanmaz; yalnizca rastgele spinor/matris kimlikleri ve boyut aritmetigi."),
    }


# ------------------------------------------------------------------- manifest

def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    out = PKG / MANIFEST_NAME
    body = ["# Q48 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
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


def invariants() -> dict:
    return {
        "purpose": "Q48 boyunca degismemesi gereken sinirlar",
        "gate_status": dict(GATE_STATUS), "gate_status_changed": False,
        "stage_5": STAGE_5, "stage_5_changed": False,
        "p01": P01_STATUS, "p01_v1_0_hash": PREREG_SHA256,
        "p01_v1_0_hash_unchanged": sha256_file(P01) == PREREG_SHA256, "p01_v1_1_opened": False,
        "pr_state_declared": dict(PR_STATE), "pr_state_changed_by_this_package": False,
        "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
        "no_new_physics": True, "no_new_parameter_added": True, "no_new_source_term_added": True,
        "numeric_assignments": 0,
        "numeric_assignment_audit": {
            sym: {"assigned": False, "reason": "metinde sayisal deger yok; Q48 de atamaz"}
            for sym in ("C_f", "C_u", "C_d", "C_e", "Lambda", "<O_SM>", "Z_O", "Z_Oi", "gamma_O", "g_psiH")
        },
        "prior_packages_read_only": ["v2.7.10_o45_scientific_closure", "v2.7.11_o46_psi_seed_admissibility",
                                     "v2.7.12_o47_z2_source_reconciliation", "v2.7.13_q47_cf_provenance"],
        "claims_prior": dict(CLAIMS_PRIOR),
        "legend": dict(LABELS),
    }


# ------------------------------------------------------------------ ana akis

def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    manifest_only = "--manifest-only" in argv
    start = _dt.datetime.now()
    print("Q48 - renormalize edilmis SM bilesik operator tanimi")

    if not manifest_only:
        print("S1 provenance")
        prov = provenance()
        write_json("Q48_PROVENANCE.json", prov)
        print(f"  karar: {prov['verdict']}")

        print("S2 kaynak haritasi ve kanonik operator tanimi")
        smap = source_map()
        write_json("Q48_SOURCE_MAP.json", smap)
        opdef = operator_definition(smap)
        write_json("Q48_OPERATOR_DEFINITION.json", opdef)

        print("S3 renormalizasyon haritasi ve karisim defteri")
        renmap = renormalization_map(smap)
        write_json("Q48_RENORMALIZATION_MAP.json", renmap)
        mix = mixing_ledger(smap)
        write_json("Q48_OPERATOR_MIXING_LEDGER.json", mix)

        print("S4 psi kaynak terimi renormalizasyonu")
        src = source_renormalization(smap)
        write_json("Q48_SOURCE_TERM_RENORMALIZATION.json", src)

        print("S5 beklenti degeri gereksinimleri")
        ev = expectation_requirements(smap)
        write_json("Q48_EXPECTATION_VALUE_REQUIREMENTS.json", ev)

        print("S6 seviye ayrimi ve karar")
        lev = levels(opdef, renmap, mix, src, ev)
        write_json("Q48_LEVELS.json", lev)
        rec = reconciliation(lev)
        write_json("Q48_RECONCILIATION.json", rec)

        print("S7 eksik girdi siniflari")
        mi = missing_inputs(renmap, mix, src, ev)
        write_json("Q48_MISSING_INPUTS.json", mi)

        print("S8 numerik kimlikler")
        num = numeric_identities()
        write_json("Q48_NUMERIC_IDENTITIES.json", num)
        if not num["all_passed"]:
            print(f"  UYARI: basarisiz kontroller: {num['failing']}")

        print("S9 degismezler ve defter")
        write_json("Q48_INVARIANTS.json", invariants())
        led = ledger(smap, opdef, renmap, mix, src, ev, lev, rec, mi)
        write_json("Q48_CLAIM_LEDGER.json", led)

        print("S10 olgunluk")
        comp = completion(prov, smap, opdef, renmap, mix, src, ev, lev, rec, mi, led)
        write_json("Q48_COMPLETION.json", comp)

        print("S11 ozet")
        write_json("Q48_MAIN.json", {
            "purpose": "Q48 ozeti",
            "sections": {
                "provenance": prov["verdict"], "anchors": smap["n_entries"],
                "monomials": opdef["n_monomials"],
                "renorm_requirements": renmap["n_requirements"],
                "renorm_missing": renmap["n_missing"],
                "mixing_basis": mix["n_basis_elements"],
                "source_questions": src["n_questions"],
                "expectation_concepts": ev["n_concepts"],
                "levels": lev["summary"],
                "claims": led["n_claims"],
                "missing_inputs": mi["n_items"],
                "numeric_checks": num["n_checks"], "numeric_all_passed": num["all_passed"],
                "q48_verdict": rec["q48_verdict"],
                "q47_verdict": rec["q47_verdict"],
                "engineering_maturity_pct": comp["engineering_maturity_pct"],
            },
            "research_question": mi["research_question"],
            "q48_verdict": rec["q48_verdict"],
            "q47_verdict": rec["q47_verdict"], "q47_verdict_changed": False,
            "levels": lev["summary"],
            "next_question": mi["next_question"]["name"],
            "s1_status": rec["s1_status"],
            "invariants": invariants(),
            "numeric_assignments": 0,
            "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
            "no_new_physics": True, "no_new_parameter_added": True, "no_new_source_term_added": True,
            "completion": {"engineering_maturity_pct": comp["engineering_maturity_pct"],
                           "definition": comp["definition"]},
            "manifest": verify_manifest(),
        })

    print("S12 manifest")
    manifest()
    v = verify_manifest()
    if not manifest_only:
        mj = read_json(PKG / "Q48_MAIN.json")
        mj["manifest"] = v
        (PKG / "Q48_MAIN.json").write_text(
            json.dumps(mj, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        manifest()
        v = verify_manifest()
    print(f"  manifest dogrulama: {v['n_entries']} girdi, {v['mismatches']} uyusmazlik")
    dt = (_dt.datetime.now() - start).total_seconds()
    print(f"bitti - {dt:.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
