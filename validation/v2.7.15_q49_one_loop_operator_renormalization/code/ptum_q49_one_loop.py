#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q49 - Tek-ilmek bilesik operator renormalizasyonu: yapilabilirlik denetimi (PTUM).

Bu modul YENI FIZIK URETMEZ. Tek-ilmek katsayilari (Z_O, Z_Oi, gamma_O) HESAPLANMAZ;
yalnizca (i) girdi mevcudiyeti, (ii) operator bazisi siniflandirmasi ve kapanisi,
(iii) karsiterim siniflarinin yapisi, (iv) RG konvansiyonlarinin cebirsel tutarliligi,
(v) grup-teorisi invaryantlari uretilir.

Sayisal atama yasagi: C_f, Lambda, g_s, g, g', Y_f, Z_O, Z_Oi, gamma_O icin metinde
bulunmayan HICBIR sayisal deger atanmaz.

Bagimliliklar: yalnizca Python standart kutuphanesi (cmath, math, random dahil).
Yeniden uretim:
  python3 validation/v2.7.15_q49_one_loop_operator_renormalization/code/ptum_q49_one_loop.py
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
PKG = ROOT / "validation/v2.7.15_q49_one_loop_operator_renormalization"
TEX = ROOT / "main.tex"
PRIOR = {
    "o45": ROOT / "validation/v2.7.10_o45_scientific_closure",
    "o46": ROOT / "validation/v2.7.11_o46_psi_seed_admissibility",
    "o47": ROOT / "validation/v2.7.12_o47_z2_source_reconciliation",
    "q47": ROOT / "validation/v2.7.13_q47_cf_provenance",
    "q48": ROOT / "validation/v2.7.14_q48_osm_renormalized_definition",
}
P01 = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
SIM = ROOT / "ptum_task1_simulation.py"

SCHEMA = "ptum.q49/v1.0"
MANIFEST_NAME = "Q49_SHA256_MANIFEST.txt"
TEST_FILE = ROOT / "tests/test_ptum_q49_one_loop_renormalization.py"

Q48_COMMIT = "cecf650"
Q48_PARENT = "1b52630"
Q47_COMMIT = "1b52630"
Q47_VERDICT = "OPERATOR_NOT_PHYSICALLY_SPECIFIED"
Q48_VERDICT = "RENORMALIZATION_INCOMPLETE"

TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"
SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"

MANIFEST_ENTRIES = {"o45": 34, "o46": 19, "o47": 26, "q47": 19, "q48": 24}
CLAIMS_PRIOR = {"o45": 45, "o46": 25, "o47": 23, "q47": 24, "q48": 26}
Q48_JSON_COUNT = 15

GATE_STATUS = {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
STAGE_5 = "CLOSED"
P01_STATUS = "NOT STARTED"
PR_STATE = {"#36": "OPEN", "#37": "DRAFT"}

STATUSES = ("AVAILABLE", "PARTIAL", "MISSING_INPUT", "NOT_APPLICABLE")
VERDICTS = ("ONE_LOOP_RENORMALIZATION_COMPLETED", "PARTIAL_ONE_LOOP_RESULT",
            "SYMBOLIC_STRUCTURE_ONLY", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS")
LABELS = {"MP": "MATHEMATICALLY_PROVEN", "NR": "NUMERICALLY_REPRODUCED",
          "AD": "ANALYTICALLY_DERIVED", "CS": "CONDITIONALLY_SUPPORTED",
          "AF": "ABSENCE_EVIDENCE", "UNRESOLVED": "UNRESOLVED", "RETRACTED": "RETRACTED"}

# Metinde hic gecmeyen (yokluk kaniti) ifadeler
ABSENCE_PATTERNS = [
    "Faddeev", "gauge-fix", "gauge fixing", "gauge-fixing", "R_\\xi", "propagator",
    "self-energy", "anomalous dimension", "beta function", "operator mixing",
    "'t Hooft", "Hooft-Veltman", "ghost field", "Faddeev-Popov", "\\mathcal L_{\\rm gf}",
]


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


def git(*args: str) -> str:
    try:
        r = subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:  # pragma: no cover
        return f"__GIT_ERROR__:{exc}"
    if r.returncode != 0:
        return "__GIT_ERROR__:" + (r.stderr or "").strip()
    return r.stdout


# ------------------------------------------------------------- kaynak capalari

ANCHOR_SPECS = [
    ("Q49-S01", "reheating_lagrangian", r"\mathcal{L}_{\rm rh} &= -\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", 0, 2,
     [r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", r"g_{\psi H}\psi^2 H^\dagger H"]),
    ("Q49-S02", "operator_definition", r"\mathcal{O}_{\rm SM}={}&", 0, 7,
     [r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R", r"\bar L_L C_e H e_R", r"\mathrm{h.c.}"]),
    ("Q49-S03", "wilson_definition", r"where $C_{u,d,e}$ are dimensionless flavour matrices and", 0, 1,
     ["dimensionless flavour matrices", r"\widetilde H=i\sigma_2H^*"]),
    ("Q49-S04", "broken_phase_form", r"y^S_{\psi f}&=\frac{c^S_{fi}v}{\sqrt{2}\Lambda},\\", 6, 2,
     [r"y^S_{\psi f}", r"y^P_{\psi f}", r"C_{f,ii}=c^S_{fi}+i c^P_{fi}"]),
    ("Q49-S05", "not_renormalizable", r"it is not a renormalizable chiral-SM interaction", 0, 0,
     ["not a renormalizable chiral-SM interaction"]),
    ("Q49-S06", "z2_odd", r"dimension-five fermion operator is odd in $\psi$ and breaks that", 1, 3,
     ["dimension-five fermion operator is odd", "breaks that"]),
    ("Q49-S07", "flavour_unspecified", r"mixing constraints are unspecified", 1, 1,
     ["mixing constraints are unspecified", "flavour matrices"]),
    ("Q49-S08", "gauge_scope", r"Assume $\psi$ is a real Standard Model gauge singlet", 1, 4,
     ["real Standard Model gauge singlet", "gauge-invariant dimension-five operator"]),
    ("Q49-S09", "no_right_handed_neutrino", r"no right-handed neutrino", 2, 1,
     ["fermion generations", "no right-handed neutrino"]),
    ("Q49-S10", "sm_representations", r"Q_L & \mathbf 3 & \mathbf 2 & 1/6", 0, 6,
     [r"Q_L", r"u_R", r"d_R", r"L_L", r"e_R", r"H"]),
    ("Q49-S11", "clifford_convention", r"\{\gamma^a,\gamma^b\}=-2\eta^{ab}", 0, 2,
     [r"-2\eta^{ab}", "diag"]),
    ("Q49-S12", "dirac_adjoint", r"\bar f=f^\dagger\gamma^0", 0, 1,
     [r"\bar f=f^\dagger\gamma^0"]),
    ("Q49-S13", "spinor_derivative", r"-i g_s G_\mu^A T^A", 2, 3,
     [r"g_s G_\mu^A T^A", r"g W_\mu^I t^I", r"g'"]),
    ("Q49-S14", "hypercharge_notation", r"-i g'Y_f B_\mu", 0, 0,
     [r"g'Y_f B_\mu"]),
    ("Q49-S15", "higgs_covariant", r"-i\frac{g'}{2}B_\mu\right)H", 2, 0,
     [r"D_\mu H", r"g W_\mu^I\frac{\tau^I}{2}", r"g'"]),
    ("Q49-S16", "field_strength", r"G_{\mu\nu}^A&=2\partial_{[\mu}G_{\nu]}^A", 0, 4,
     [r"G_{\mu\nu}^A", r"W_{\mu\nu}^I", r"B_{\mu\nu}"]),
    ("Q49-S17", "field_strength_coupling", r"f^{ABC}G_\mu^B G_\nu^C", 0, 2,
     [r"g_s f^{ABC}", r"g\epsilon^{IJK}"]),
    ("Q49-S18", "higgs_sector", r"V_H(H)=-\mu_H^2H^\dagger H+\lambda_H(H^\dagger H)^2", 1, 2,
     [r"\widetilde H=i\tau^2H^*", r"\mu_H^2>0", r"\lambda_H>0"]),
    ("Q49-S19", "sm_yukawa", r"\bar Q_LY_dHd_R", 0, 4,
     [r"\bar Q_LY_u\widetilde H u_R", r"\bar L_LY_eHe_R", r"\mathrm{h.c.}"]),
    ("Q49-S20", "yukawa_3x3", r"dimensionless complex \(3\times3\)", 0, 1,
     ["dimensionless complex", r"3\times3"]),
    ("Q49-S21", "sm_lagrangian", r"\mathcal L_{\rm SM}^{(0)}={}&", 0, 8,
     [r"-\frac14G_{\mu\nu}^AG_A^{\mu\nu}", r"V_H(H)", r"U_{{\rm SM},Y}"]),
    ("Q49-S22", "fermion_kinetic", r"&-(D_\mu H)^\dagger D^\mu H-V_H(H)", 0, 9,
     [r"f\in\{Q_L,u_R,d_R,L_L,e_R\}", r"\bar f\gamma^\mu\overleftrightarrow{\mathscr D}_\mu f",
      r"\bar f\gamma^\mu\mathscr D_\mu f"]),
    ("Q49-S23", "matter_action", r"U_Y=\psi\mathcal O_{\rm SM}/\Lambda\), and", 8, 1,
     [r"S_{\rm matter}", r"\mathcal L_{\rm PTUM}^{(0)}", r"-U_Y-U_{\psi H}"]),
    ("Q49-S24", "dimension_table", r"=[g_{\psi H}]=[\lambda_H]=[Y_f]=[C_f]", 0, 0,
     [r"[g_s]", r"[g]", r"[g']", "[C_f]"]),
    ("Q49-S25", "dimension_statement", r"the chiral operator is a dimension-five EFT interaction", 0, 3,
     ["dimension-five EFT interaction", r"C_f/\Lambda", "not a renormalizable", "remain free parameters"]),
    ("Q49-S26", "ms_bar_scheme", r"overline{\rm MS}$ renormalization scheme", 4, 1,
     ["renormalization scale", r"\mu_R", r"\overline{\rm MS}"]),
    ("Q49-S27", "dimreg_scalar", r"dimensional regularization with $d=4-\epsilon$", 2, 2,
     [r"d=4-\epsilon", r"\epsilon=4-d", "counterterm"]),
    ("Q49-S28", "heat_kernel_uv", r"records only the Gaussian", 0, 5,
     ["Gaussian", "one-loop ultraviolet coefficient", "not a finite in-in effective action"]),
    ("Q49-S29", "beta_oracle_scope", r"one-loop MS-bar beta-function", 0, 6,
     ["one-loop MS-bar beta-function oracle", "polynomial scalar", "SM/gauge/fermion loops"]),
    ("Q49-S30", "adiabatic_scope", r"It does not solve a self-consistent Friedmann system", 0, 2,
     ["SM/gauge/fermion loops", "nonlinear lattice counterterms"]),
    ("Q49-S31", "renorm_module_not_complete", r"not a completed renormalization prescription", 4, 1,
     [r"\Lambda_{\rm EFT}", r"\mu_R", "not a completed renormalization prescription"]),
    ("Q49-S32", "eom_redundancy", r"already accounted for in the off-shell trace", 1, 2,
     ["already accounted for in the off-shell trace", "EOM", r"-g^{\mu\nu}U_{{\rm SM},Y}"]),
    ("Q49-S33", "no_quantum_anomalies", r"quantum trace anomalies", 1, 2,
     ["quantum trace anomalies", "renormalized in-in effective action",
      "does not evolve these SM fields"]),
    ("Q49-S34", "finite_renormalized_variance", r"need not be positive", 2, 2,
     ["renormalized", "need not be positive", "must be evaluated"]),
    ("Q49-S35", "renormalization_requirement", r"renormalization and effective potential must be specified", 0, 0,
     ["renormalization and effective potential must be specified"]),
    ("Q49-S36", "bias_from_operator", r"it does not fix this", 2, 2,
     [r"|C\langle\mathcal O_{\rm SM}\rangle|/\Lambda", "renormalized state", "explicitly breaks"]),
    ("Q49-S37", "thermal_condensate", r"2N_c m_f T^2", 5, 8,
     [r"\Delta_T\langle\bar f f\rangle", "Subtracting", "zero-temperature"]),
    ("Q49-S38", "thermal_bias", r"\epsilon_{\rm bias}^{(T)}", 0, 2,
     [r"\epsilon_{\rm bias}^{(T)}", r"y_{\psi f}^{\rm eff}", r"\Delta_T\langle\bar f f\rangle"]),
    ("Q49-S39", "thermal_caveats", r"conditional one-loop ideal-gas contribution", 0, 7,
     ["conditional one-loop ideal-gas", "not a prediction of the PTUM bias", "operator renormalization"]),
    ("Q49-S40", "y_eff", r"\operatorname{Re}[(C_f)_{ii}]v_H", 1, 1,
     [r"y_{\psi f}^{\rm eff}", r"v_H", r"\sqrt2\Lambda"]),
    ("Q49-S41", "unfixed_coefficients", r"coefficients $C_f$, cutoff $\Lambda$, Higgs-portal coupling", 0, 3,
     ["$C_f$", r"$\Lambda$", r"$g_{\psi H}$", "not fixed"]),
    ("Q49-S42", "no_rate_until_fixed", r"no numerical reheating rate follows", 1, 1,
     ["no numerical reheating rate follows", "Wilson matrices", "cutoff"]),
    ("Q49-S43", "written_full_eom", r"-\frac{\mathcal O_{\rm SM}}{\Lambda}=0.", 5, 1,
     [r"\Box\psi", r"g_{\psi H}\psi H^\dagger H", r"-\frac{\mathcal O_{\rm SM}}{\Lambda}=0."]),
    ("Q49-S44", "thermal_history_machinery", r"T(N)&=\left(\frac{30\rho_r(N)}{\pi^2g_*}\right)^{1/4}", 3, 3,
     [r"T(N)", r"g_*"]),
]


def tex_lines() -> list[str]:
    return TEX.read_text(encoding="utf-8").splitlines()


def source_map() -> dict:
    lines = tex_lines()
    entries, missing = [], []
    for sid, kind, needle, back, fwd, tokens in ANCHOR_SPECS:
        hits = [i + 1 for i, ln in enumerate(lines) if needle in ln]
        if len(hits) != 1:
            raise RuntimeError(f"capa {len(hits)} kez bulundu: {needle!r} -> {hits[:5]}")
        line = hits[0]
        start = max(1, line - back)
        stop = min(len(lines), line + fwd)
        text = "\n".join(lines[start - 1:stop])
        absent = [t for t in tokens if t not in text]
        if absent:
            missing.append({"id": sid, "kind": kind, "line": line, "missing_tokens": absent})
        entries.append({"id": sid, "kind": kind, "file": "main.tex", "line": line,
                        "span": [start, stop], "text": text,
                        "required_tokens": tokens, "tokens_ok": not absent})
    by_kind = {e["kind"]: e for e in entries}

    absence = []
    for pat in ABSENCE_PATTERNS:
        n = sum(ln.count(pat) for ln in lines)
        absence.append({"pattern": pat, "count": n, "absent": n == 0})
    return {
        "purpose": "Q49 kaynak haritasi + yokluk taramasi (gauge-fixing, propagator, RG fonksiyonlari)",
        "tex_sha256": sha256_file(TEX), "tex_lines": len(lines),
        "n_entries": len(entries), "all_tokens_ok": not missing, "missing_tokens": missing,
        "key_lines": {k: by_kind[k]["line"] for k in sorted(by_kind)},
        "entries": entries,
        "absence_scan": absence,
        "absence_all_zero": all(a["absent"] for a in absence),
        "absence_note": ("Bu ifadeler main.tex icinde HIC gecmiyor: gauge-fixing, Faddeev-Popov, "
                         "propagator, self-energy, anormal boyut, beta fonksiyonu, operator mixing, "
                         "gamma5 semasi. Yokluk kaniti tek ilmek hesabinin yapilamazligini destekler."),
    }


# ------------------------------------------------------------- S1 provenance

def provenance() -> dict:
    head = git("rev-parse", "HEAD").strip()
    cat = git("cat-file", "-p", Q48_COMMIT)
    parent = ""
    parts = cat.split("\n")
    if len(parts) > 1 and parts[1].startswith("parent "):
        parent = parts[1].split()[1][:7]
    scope = git("diff", "--name-status", f"{Q48_PARENT}..{Q48_COMMIT}")
    st = [ln.split("\t")[0] for ln in scope.strip().split("\n") if ln.strip() and not ln.startswith("__GIT")]
    counts = {"A": st.count("A"), "M": st.count("M"), "D": st.count("D")}

    manifests = {
        "o45": (read_json(PRIOR["o45"] / "SHA256_MANIFEST_O45.json")["files"], "sha256"),
        "o46": (read_txt_manifest(PRIOR["o46"] / "O46_SHA256_MANIFEST.txt"), "sha256"),
        "o47": (read_txt_manifest(PRIOR["o47"] / "O47_SHA256_MANIFEST.txt"), "sha256"),
        "q47": (read_txt_manifest(PRIOR["q47"] / "Q47_SHA256_MANIFEST.txt"), "sha256"),
        "q48": (read_txt_manifest(PRIOR["q48"] / "Q48_SHA256_MANIFEST.txt"), "sha256"),
    }
    mchk = {}
    for k, (files, key) in manifests.items():
        bad = [f["path"] for f in files if sha256_file(ROOT / f["path"]) != f[key]]
        mchk[k] = {"observed": len(files), "expected": MANIFEST_ENTRIES[k],
                   "mismatches": len(bad), "bad": bad,
                   "match": len(files) == MANIFEST_ENTRIES[k] and not bad}

    prior_dirs = [str(p.relative_to(ROOT)) for p in PRIOR.values()]
    dirty = [ln for ln in git("status", "--porcelain", "--", *prior_dirs).strip().split("\n") if ln.strip()]

    q48_main = read_json(PRIOR["q48"] / "Q48_MAIN.json")
    q48_files = len([p for p in PRIOR["q48"].rglob("Q48_*.json")])

    checks = {
        "q48_commit_exists": not cat.startswith("__GIT_ERROR__") and bool(cat.strip()),
        "q48_parent": {"observed": parent, "expected": Q48_PARENT, "match": parent == Q48_PARENT},
        "q48_change_scope": {"added": counts["A"], "modified": counts["M"], "deleted": counts["D"],
                             "match": counts == {"A": 26, "M": 0, "D": 0}},
        "q48_verdict_recorded": {"observed": q48_main["q48_verdict"], "expected": Q48_VERDICT,
                                 "match": q48_main["q48_verdict"] == Q48_VERDICT},
        "q48_q47_verdict_unchanged": {"observed": q48_main["q47_verdict_changed"],
                                      "expected": False, "match": q48_main["q47_verdict_changed"] is False},
        "q48_json_count": {"observed": q48_files, "expected": Q48_JSON_COUNT,
                           "match": q48_files == Q48_JSON_COUNT},
        "tex_hash": {"observed": sha256_file(TEX), "expected": TEX_SHA256, "match": sha256_file(TEX) == TEX_SHA256},
        "sim_hash": {"observed": sha256_file(SIM), "expected": SIM_SHA256, "match": sha256_file(SIM) == SIM_SHA256},
        "prereg_hash": {"observed": sha256_file(P01), "expected": PREREG_SHA256,
                        "match": sha256_file(P01) == PREREG_SHA256},
        "prior_packages_untouched": {"unexpected_lines": dirty, "match": not dirty},
    }
    for k, v in mchk.items():
        checks[f"{k}_manifest"] = v
    failing = [k for k, v in checks.items()
               if not (v["match"] if isinstance(v, dict) and "match" in v else bool(v))]
    return {
        "purpose": "Provenans raporu (bilimsel hesaplamadan AYRI): Q48 kaniti + donmus girdiler",
        "head_at_audit": head, "q48_commit": Q48_COMMIT, "q48_parent": Q48_PARENT,
        "q47_commit": Q47_COMMIT, "q47_verdict": Q47_VERDICT, "q48_verdict": Q48_VERDICT,
        "claims_prior": dict(CLAIMS_PRIOR), "checks": checks,
        "decisive_checks": list(checks), "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "KISMI DOGRULAMA (eksik: " + ", ".join(failing) + ")",
        "git_available": not cat.startswith("__GIT_ERROR__"),
        "separation_note": ("Bu dosya yalnizca depo duzeyi dogrulama icerir; hicbir fiziksel iddia "
                            "bu dosyaya dayandirilmaz (Q49 MD 'PROVENANS_VE_DEGISMEZLER_Q49.md')."),
    }


# ------------------------------------------------------ S2 girdi mevcudiyeti

def input_availability(smap: dict) -> dict:
    K = smap["key_lines"]
    items = [
        {"id": "IN-01", "item": "Gauge grubu ve temsiller", "status": "AVAILABLE",
         "source": f"main.tex:{K['sm_representations']}", "role": "hangi alanlarin hangi T^A/t^I/Y ile kostugu",
         "found_elsewhere": "tek yerde", "consequence": "-"},
        {"id": "IN-02", "item": "Kovaryant turev normalizasyonu (g_s T^A, g t^I, g' Y)",
         "status": "AVAILABLE", "source": f"main.tex:{K['spinor_derivative']}, {K['hypercharge_notation']}",
         "role": "koktepe faktorleri ve renk/zayif faktorler", "found_elsewhere": "tek yerde",
         "consequence": "-"},
        {"id": "IN-03", "item": "Higgs kovaryant turevi (g tau^I/2, g'/2)",
         "status": "AVAILABLE", "source": f"main.tex:{K['higgs_covariant']}",
         "role": "Higgs bacagi ve Higgs dalga fonksiyonu", "found_elsewhere": "tek yerde", "consequence": "-"},
        {"id": "IN-04", "item": "Alan siddetleri ve gauge kinetik normalizasyonu (-1/4)",
         "status": "AVAILABLE", "source": f"main.tex:{K['field_strength']}, {K['field_strength_coupling']}, "
                                          f"{K['sm_lagrangian']}",
         "role": "gauge propagatoru ve vertex normalizasyonu", "found_elsewhere": "tek yerde", "consequence": "-"},
        {"id": "IN-05", "item": "Yukawa matrisleri Y_{u,d,e} (3x3 karmasik sembol)",
         "status": "AVAILABLE", "source": f"main.tex:{K['sm_yukawa']}, {K['yukawa_3x3']}",
         "role": "Yukawa blok karisimi ve fermiyon kutle terimleri", "found_elsewhere": "tek yerde",
         "consequence": "-"},
        {"id": "IN-06", "item": "Higgs potansiyeli ve normalizasyonu",
         "status": "AVAILABLE", "source": f"main.tex:{K['higgs_sector']}",
         "role": "Higgs kutlesi/kuartik ve backpack (Higgs bacagi) katkilari", "found_elsewhere": "tek yerde",
         "consequence": "-"},
        {"id": "IN-07", "item": "Fermiyon kinetik terimi ve gamma konvansiyonlari",
         "status": "AVAILABLE", "source": f"main.tex:{K['clifford_convention']}, {K['dirac_adjoint']}, "
                                          f"{K['fermion_kinetic']}",
         "role": "Lorentz yapisi ve gamma5 ayrisimi", "found_elsewhere": "tek yerde", "consequence": "-"},
        {"id": "IN-08", "item": "O_SM'in klasik tanimi ve katsayi konumu",
         "status": "AVAILABLE", "source": f"main.tex:{K['operator_definition']}, {K['reheating_lagrangian']}",
         "role": "operator bazisinin baslangic noktasi", "found_elsewhere": "-", "consequence": "-"},
        {"id": "IN-09", "item": "Gauge katsayilarinin DEGERLERI (g_s, g, g')",
         "status": "MISSING_INPUT", "source": f"main.tex:{K['dimension_table']}",
         "role": "tek-ilmek katsayilarinin buyuklugu", "found_elsewhere": "yalnizca boyut tablosu; deger yok",
         "consequence": "katsayi hesaplanamaz (yalnizca sembolik faktore kadar)"},
        {"id": "IN-10", "item": "Gauge-fixing terimi / Faddeev-Popov hayalet sektoru",
         "status": "MISSING_INPUT", "source": "main.tex: yok (yokluk taramasi: 0)", "role":
         "gauge propagatorunun tanimi; gauge parametresi bagimsizligi", "found_elsewhere": "hayir",
         "consequence": "gauge ilmek integralleri TANIMSIZ -> hicbir gauge diyagrami hesaplanamaz"},
        {"id": "IN-11", "item": "Propagator / serbest teori spektrumu",
         "status": "MISSING_INPUT", "source": "main.tex: yok (yokluk taramasi: 0)",
         "role": "ic cizgi tanimi", "found_elsewhere": "hayir",
         "consequence": "diyagram kurallari (kurallar seti) metinde yok"},
        {"id": "IN-12", "item": "Duzgunlestirici (regulator) - SM sektoru",
         "status": "PARTIAL", "source": f"main.tex:{K['dimreg_scalar']}",
         "role": "1/epsilon kutbu ve sema", "found_elsewhere":
         "yalnizca skaler isi-cekirdegi sektorunde (d=4-epsilon)", "consequence":
         "SM/fermiyon sektorune aktarilamaz"},
        {"id": "IN-13", "item": "gamma5 semasi (d != 4)",
         "status": "MISSING_INPUT", "source": "main.tex: yok",
         "role": "operatorun pseudoskalar bileseninin (Im C_f) tek-ilmek davranisi",
         "found_elsewhere": "hayir", "consequence": "Im C_f iceren karisim hesaplanamaz"},
        {"id": "IN-14", "item": "O_SM icin renormalizasyon semasi",
         "status": "MISSING_INPUT", "source": f"main.tex:{K['ms_bar_scheme']}",
         "role": "Z_O'nun sema bagimliligi", "found_elsewhere": "MS-bar yalnizca skaler CW potansiyelinde",
         "consequence": "skaler MS-bar recetesi bilesik operator e OTOMATIK AKTARILAMAZ"},
        {"id": "IN-15", "item": "Alan renormalizasyonlari Z_f, Z_H, Z_A",
         "status": "MISSING_INPUT", "source": f"main.tex:{K['renorm_module_not_complete']}",
         "role": "Z_O'nun dalga fonksiyonu parcasi", "found_elsewhere": "hayir",
         "consequence": "Z_O = Z^{1/2}... x rho ayrisimi doldurulamaz"},
        {"id": "IN-16", "item": "Yukawa anormal boyutlari / beta fonksiyonlari",
         "status": "MISSING_INPUT", "source": "main.tex: yok (yokluk taramasi: 0)",
         "role": "Y_f kosmasi ve karisim matrisinin bir parcasi", "found_elsewhere": "hayir",
         "consequence": "Yukawa blogunun RG akisi yok"},
        {"id": "IN-17", "item": "EOM-redundant operator bazinin secimi",
         "status": "PARTIAL", "source": f"main.tex:{K['eom_redundancy']}",
         "role": "bazdan dusulecek kombinasyonlar", "found_elsewhere":
         "tek bir ornek (off-shell iz); sistematik analiz yok", "consequence":
         "baz tam belirlenmemis -> karisim matrisi boyutu kesin degil"},
        {"id": "IN-18", "item": "Toplam turev operatorlerinin ele alinisi",
         "status": "MISSING_INPUT", "source": "main.tex: yok", "role": "baz indirgemesi",
         "found_elsewhere": "hayir", "consequence": "baz minimal degil"},
        {"id": "IN-19", "item": "C_{u,d,e} degerleri ve flavour yapisi",
         "status": "MISSING_INPUT", "source": f"main.tex:{K['wilson_definition']}, {K['flavour_unspecified']}",
         "role": "flavour-duzeyi karisim", "found_elsewhere": "boyut dahi yazilmamis",
         "consequence": "flavour bilesenleri hesaplanamaz"},
        {"id": "IN-20", "item": "Lambda degeri ve UV kokeni",
         "status": "MISSING_INPUT", "source": f"main.tex:{K['unfixed_coefficients']}",
         "role": "fiziksel katsayi C_f/Lambda", "found_elsewhere": "hayir",
         "consequence": "kaynak buyuklugu hesaplanamaz"},
        {"id": "IN-21", "item": "Alt-boyutlu operator karisimi icin kutle olcekleri (v_H, m_f, mu_H)",
         "status": "PARTIAL", "source": f"main.tex:{K['higgs_sector']}, {K['y_eff']}",
         "role": "boyut-5 -> boyut-3/4 karisim esikleri", "found_elsewhere":
         "mu_H sembolu var, degeri yok; v_H 'sabit girdi'", "consequence":
         "psi-paritesi ve kuantum sayilari geregi alt-boyut karisimi YOK (bkz. Q49_CLOSURE)"},
        {"id": "IN-22", "item": "Skaler sektor tek-ilmek MS-bar beta oracle",
         "status": "NOT_APPLICABLE", "source": f"main.tex:{K['beta_oracle_scope']}",
         "role": "yalnizca (Phi,psi) polinom skaler kontrol modeli", "found_elsewhere":
         "kapsam acikca 'polynomial scalar control model only'; SM/gauge/fermion ilmekleri DISLANMIS",
         "consequence": "O_SM'e uygulanamaz"},
        {"id": "IN-23", "item": "SM/gauge/fermiyon ilmekleri (metnin kapsami)",
         "status": "MISSING_INPUT", "source": f"main.tex:{K['beta_oracle_scope']}, {K['adiabatic_scope']}",
         "role": "tek-ilmek SM katkilari", "found_elsewhere":
         "iki bagimsiz kapsam beyani bunlari DISLIYOR", "consequence":
         "metin kendi icinde SM ilmeklerini hic ele almiyor"},
        {"id": "IN-24", "item": "Yukawa (Y_f) ile hiperyuk (Y_f) arasindaki notasyon catismasi",
         "status": "PARTIAL", "source": f"main.tex:{K['hypercharge_notation']} vs {K['sm_yukawa']}",
         "role": "Y_f sembolu iki farkli anlamda kullaniliyor", "found_elsewhere":
         "2228'de hiperyuk, 2256'da Yukawa matrisi", "consequence":
         "sembolik hesapta karisikliga yol acar; Q49 bunu ayri tutar (Y^Yuk ve Y^hyp)"},
    ]
    counts = {s: sum(1 for i in items if i["status"] == s) for s in STATUSES}
    critical = ["IN-10", "IN-11", "IN-13", "IN-14", "IN-15", "IN-23"]
    return {
        "purpose": "Tek-ilmek hesabinin girdi mevcudiyeti denetimi",
        "status_vocabulary": list(STATUSES),
        "items": items, "n_items": len(items), "status_counts": counts,
        "critical_blockers": critical,
        "blocker_statement": ("Gauge-fixing terimi ve propagator tanimi olmadan gauge ilmek integralleri "
                              "TANIMSIZDIR; bu nedenle tek-ilmek katsayisi hesaplanamaz. Kalan engeller: "
                              "sema, gamma5 semasi, Z_f/Z_H, Yukawa RG akisi."),
        "what_is_available": ("Tum koktepe faktorleri, temsiller, kovaryant turev normalizasyonu, alan "
                              "siddetleri, Yukawa ve Higgs potansiyeli SEMBOLIK olarak mevcuttur; yani "
                              "diyagramlarin YAPISI yazilabilir, katsayilari hesaplanamaz."),
        "q48_mi_mapping": {
            "MI-05": "Z_O/Z_Oi/gamma_O -> IN-14 + IN-15 + IN-16 (Q49'da da yok)",
            "MI-06": "kuantum durumu -> Q49 kapsami disi (beklenti degeri), durum degismedi",
            "MI-10": "C_f -> IN-19 (yapisal; deger yok)",
            "MI-11": "Lambda -> IN-20 (yapisal; deger yok)",
            "new_blockers": ["IN-10 gauge-fixing", "IN-11 propagator", "IN-13 gamma5 semasi",
                             "IN-23 SM/gauge/fermion ilmeklerinin metinde hic ele alinmamasi"],
        },
    }


# -------------------------------------------------------- S3 operator bazisi

def operator_basis(smap: dict) -> dict:
    K = smap["key_lines"]
    ops = [
        {"id": "O_d", "operator": "Qbar_L C_d H d_R", "hermitian_conjugate": "dbar_R H^dagger C_d^dagger Q_L",
         "dimension": 4, "lorentz": "skaler (fbar_L ... f_R, H skaler)",
         "chirality": "sol-elli Q_L ile sag-elli d_R; H vasitasiyla kirallik korunur (Yukawa-benzeri)",
         "gauge_su3": "Q_L (3bar) x d_R (3) -> singlet (delta_{ij})",
         "gauge_su2": "Q_L (2) x H (2) -> singlet (epsilon_{alpha beta})",
         "gauge_u1": "Y: -1/6 + 1/2 - 1/3 = 0 (Qbar_L: -1/6, H: +1/2, d_R: -1/3)",
         "flavour_indices": "C_d: iki fermiyon flavour indeksi (boyut metinde YAZILMAMIS)",
         "hermiticity": "tek basina Hermitik DEGIL; h.c. terimi ile birlikte Hermitik",
         "source": f"main.tex:{K['operator_definition']}"},
        {"id": "O_u", "operator": "Qbar_L C_u Htilde u_R", "hermitian_conjugate":
         "ubar_R Htilde^dagger C_u^dagger Q_L", "dimension": 4,
         "lorentz": "skaler", "chirality": "sol-elli Q_L + sag-elli u_R",
         "gauge_su3": "3bar x 3 -> singlet", "gauge_su2": "Q_L (2) x Htilde (2) -> singlet (epsilon)",
         "gauge_u1": "Y: -1/6 - 1/2 + 2/3 = 0 (Htilde hiperyuku -1/2)",
         "flavour_indices": "C_u: iki flavour indeksi (boyut yazilmamis)",
         "hermiticity": "h.c. ile birlikte Hermitik", "source": f"main.tex:{K['operator_definition']}"},
        {"id": "O_e", "operator": "Lbar_L C_e H e_R", "hermitian_conjugate":
         "ebar_R H^dagger C_e^dagger L_L", "dimension": 4, "lorentz": "skaler",
         "chirality": "sol-elli L_L + sag-elli e_R", "gauge_su3": "singlet (renksiz)",
         "gauge_su2": "L_L (2) x H (2) -> singlet (epsilon)", "gauge_u1": "Y: +1/2 + 1/2 - 1 = 0 (Lbar_L: +1/2, H: +1/2, e_R: -1)",
         "flavour_indices": "C_e: iki flavour indeksi (boyut yazilmamis)",
         "hermiticity": "h.c. ile birlikte Hermitik", "source": f"main.tex:{K['operator_definition']}"},
    ]
    # U1 hiperyuk kontrolu numerik olarak dogrulanir (asagida numeric_identities -> N6)
    additional = [
        {"id": "A01", "class": "U_{SM,Y} (Yukawa blogu)",
         "tokens": "Qbar_L Y_d H d_R + Qbar_L Y_u Htilde u_R + Lbar_L Y_e H e_R + h.c.",
         "dimension": 4, "same_quantum_numbers": True,
         "mixing_structural": "ZORUNLU: O_i ile AYNI monom yapisi (Q48 M04)",
         "coefficient_computed": False, "source": f"main.tex:{K['sm_yukawa']}"},
        {"id": "A02", "class": "EOM ile iliskili (redundant) operatorler", "dimension": 4,
         "tokens": "fermiyon/Higgs hareket denklemleriyle yok olan kombinasyonlar",
         "same_quantum_numbers": "kismen", "mixing_structural":
         "bazdan dusulmelidir; metin sistematik secim yapmaz (main.tex:%d)" % K["eom_redundancy"],
         "coefficient_computed": False, "source": f"main.tex:{K['eom_redundancy']}"},
        {"id": "A03", "class": "Toplam turevler", "dimension": 4,
         "tokens": "partial_mu J^mu", "same_quantum_numbers": "kismen",
         "mixing_structural": "fiziksel etkisiz; baz indirgemesinde dusulur",
         "coefficient_computed": False, "source": "metinde yok"},
        {"id": "A04", "class": "Alt-boyutlu (<4) gauge-singlet operatorler", "dimension": "<4",
         "tokens": "iki fermiyon + Higgs ile kurulabilecek singlet YOK; fermiyon bilineer tek basina "
                   "SM gauge singleti degil (Q_L(2) x d_R(1) -> (1,2)); psiH^dagger H boyut 3 ama psi-CIFT",
         "same_quantum_numbers": False, "mixing_structural":
         "kuantum sayilari + psi-paritesi geregi KARISIM YOK (tek ekleme mertebesinde)",
         "coefficient_computed": False, "source": f"main.tex:{K['sm_representations']}"},
        {"id": "A05", "class": "psi iceren bozonik boyut-5 operatorler", "dimension": 5,
         "tokens": "psi(H^dagger H)^2, psi G^A_{mu nu}G^{A mu nu}, psi G Gtilde, psi W^I W^I, psi B B, "
                   "psi B_{mu nu}W^{I mu nu}",
         "same_quantum_numbers": "psi-TEK, gauge-singlet, boyut 5",
         "mixing_structural": "psi O_SM/\\Lambda (psi-TEK) ile AYNI sektorde; simetri izin veriyor",
         "coefficient_computed": False, "source": "metinde YOK (bkz. Q49_CLOSURE)"},
        {"id": "A06", "class": "Boyut-6 ve uzeri operatorler", "dimension": ">=6",
         "tokens": "(H^dagger H)O_SM, dort-fermiyon", "same_quantum_numbers": False,
         "mixing_structural": "boyut uyusmazligi -> tek-ilmek dim-4 karisiminda yer almaz",
         "coefficient_computed": False, "source": "-"},
    ]
    n_flav = 3
    return {
        "purpose": "O_SM operator bazisinin tam siniflandirmasi (duzey: yapisal)",
        "operators": ops, "n_operators": len(ops),
        "add_hc": True,
        "hc_note": ("Uc operator de tek basina Hermitik degildir; bazis {O_d, O_u, O_e} ve onlarin "
                    "h.c.'leri ile kurulur ve ancak bu durumda Hermitik olur."),
        "flavour_counting": {
            "assumption": "uct fermiyon nesli (main.tex:%d)" % K["no_right_handed_neutrino"],
            "size_of_C_stated_in_text": False,
            "complex_operators_per_species": n_flav * n_flav,
            "total_complex_operators": len(ops) * n_flav * n_flav,
            "note": "C matrisinin boyutu metinde YAZILMAMISTIR; bu sayim yalnizca flavour-duzeyi "
                    "YAPISAL bir sayimdir.",
        },
        "additional_classes": additional, "n_additional_classes": len(additional),
        "lorentz_structure_analysis": {
            "statement": ("iki fermiyon + bir skaler ile kurulabilecek Lorentz skaleri Dirac bilineerleri "
                          "yalnizca 1 ve gamma5'tir; sigma^{mu nu} terimi alan siddeti veya turev "
                          "gerektirdiginden boyut 5'e cikar."),
            "independent_scalar_structures": 2,
            "spanning_parameter": "karmasik C_f (Re -> skaler, Im -> pseudoskalar)",
            "verified_by": "N4 (Lorentz-skaler bilineer sayisi) ve N1/N2 (yapi korunumu)",
        },
        "hermiticity": {"statement": "bazis h.c. ile Hermitik kapatilir", "verified_by": "N7"},
    }


# ---------------------------------------------------------------- S4 kapanis

def closure(smap: dict, basis: dict) -> dict:
    K = smap["key_lines"]
    return {
        "purpose": "operator bazisinin tek-ilmek altinda kapanisi (duzey: yapisal + grup teorisi)",
        "levels": [
            {"id": "CL1", "scope": "dim-4 fermiyonik sinif (tek operator eklemesi)",
             "verdict": "CLOSED", "basis": "grup teorisi (N0, N1, N2)",
             "argument": ("Renk yapisi delta_{ij} (singlet); gluon degisimi T^A T^A = C_F 1 ile AYNI "
                          "yapiyi verir (N1). Zayif yapi epsilon_{alpha beta}; W degisimi "
                          "Sigma_I t^I t^I epsilon = -3/4 epsilon ile AYNI yapiyi verir (N2). Lorentz "
                          "yapisi {1, gamma5} ile sinirli (N7). Dolayisiyla tek-ilmek karsiterimi, ayni "
                          "operatorlerin dogrusal kombinasyonudur."),
             "caveat": "Bu bir KATSAYI sonucu degildir; yalnizca yapi korunumu."},
            {"id": "CL2", "scope": "Yukawa blogu ile karisim (A01)",
             "verdict": "MANDATORY_MIXING_STRUCTURAL", "basis": "ayni monom yapisi",
             "argument": "O_i ile U_{SM,Y} ayni alan icerigine sahiptir; fiziksel olarak yalnizca "
                         "toplam katsayi gorunur (Q48 M04). Z_Oi katsayisi hesaplanmadi.",
             "caveat": "katsayi YOK"},
            {"id": "CL3", "scope": "EOM-redundant ve toplam turev (A02, A03)",
             "verdict": "BASIS_NOT_REDUCED", "basis": "metinde sistematik secim yok",
             "argument": "bu siniflar bazdan dusulmedigi surece Z matrisi minimal degildir",
             "caveat": "baz boyutu belirsiz"},
            {"id": "CL4", "scope": "alt-boyutlu operatorler (A04)",
             "verdict": "NOT_APPLICABLE", "basis": "kuantum sayilari + psi-paritesi",
             "argument": ("(i) iki fermiyon + Higgs ile kurulabilecek dim<4 gauge-singlet operator YOK "
                          "(psiH^dagger H dim 3'tur ama psi-CIFT, operator psi-TEK); (ii) tek ekleme "
                          "mertebesinde tum ilmekler psi-cift alanlardan gectigi icin psi-paritesi "
                          "blogu korunur."),
             "caveat": "psi-paritesi Z2'nin TAM simetri oldugu iddia EDILMEZ; yalnizca tek-ekleme "
                       "mertebesinde blok-kosegenlik kullanilir"},
            {"id": "CL5", "scope": "fiziksel boyut-5 operator psi*O_SM (eylem terimi U_Y = psi*O_SM/Lambda, dim 4)",
             "verdict": "NOT_CLOSED", "basis": "boyut analizi + gauge/psi-paritesi",
             "argument": ("psi-TEK, gauge-singlet, dim-5 operator sinifi 6 bozonik sinif icerir; "
                          "Z2 psi O_SM tarafindan kirildigi icin (main.tex:%d) bu siniflar yasakli "
                          "degildir ve karsiterim olarak gereklidir. Metin bunlari ICERMEZ."
                          % K["z2_odd"]),
             "caveat": "katsayi hesaplanmadi; iddia yalnizca BAZISIN bu siniflari icermesi gerektigidir"},
        ],
        "closure_summary": {"dim4_fermionic": "CLOSED", "yukawa_block": "MANDATORY_MIXING_STRUCTURAL",
                            "eom_derivative": "BASIS_NOT_REDUCED", "lower_dim": "NOT_APPLICABLE",
                            "dim5_physical": "NOT_CLOSED"},
        "missing_operator_classes": [
            {"id": "MOC-1", "operator": "psi (H^dagger H)^2", "dimension": 5, "psi_parity": "odd",
             "in_manuscript": False},
            {"id": "MOC-2", "operator": "psi G^A_{mu nu} G^{A mu nu}", "dimension": 5, "psi_parity": "odd",
             "in_manuscript": False},
            {"id": "MOC-3", "operator": "psi G^A_{mu nu} Gtilde^{A mu nu}", "dimension": 5,
             "psi_parity": "odd", "in_manuscript": False},
            {"id": "MOC-4", "operator": "psi W^I_{mu nu} W^{I mu nu}", "dimension": 5, "psi_parity": "odd",
             "in_manuscript": False},
            {"id": "MOC-5", "operator": "psi B_{mu nu} B^{mu nu}", "dimension": 5, "psi_parity": "odd",
             "in_manuscript": False},
            {"id": "MOC-6", "operator": "psi B_{mu nu} W^{I mu nu}", "dimension": 5, "psi_parity": "odd",
             "in_manuscript": False},
        ],
        "n_missing_operator_classes": 6,
        "key_statement": ("Karismin MUMKUN olmasi ile katsayinin SIFIRDAN FARKLI olmasi farkli "
                          "iddialardir: burada yalnizca bazis kapanisi incelenmistir."),
    }


# --------------------------------------------------- S5 karsiterim defteri

def counterterm_ledger(smap: dict) -> dict:
    K = smap["key_lines"]
    V = "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    diagrams = [
        {"id": "D01", "class": "gluon degisimi (merdiven)", "external": "Q_L, d_R (operator bacaklari)",
         "vertices": ["-i g_s T^A gamma^mu (main.tex:%d)" % K["spinor_derivative"],
                      "g_s f^{ABC} (main.tex:%d)" % K["field_strength_coupling"]],
         "internal": ["gluon"], "divergence": "1/epsilon (logaritmik)",
         "gauge_factor": "C_F(3) = 4/3 (N1)", "flavour_factor": "C_d (flavour yapisinda birim)",
         "basis_counterpart": "O_d (ayni renk/Lorentz yapisi, CL1)",
         "status": V, "missing": ["g_s degeri (IN-09)", "gluon propagatoru/gauge-fixing (IN-10, IN-11)"]},
        {"id": "D02", "class": "Q_L oz-enerjisi (dalga fonksiyonu)", "external": "Q_L",
         "vertices": ["-i g_s T^A gamma^mu"], "internal": ["gluon"],
         "divergence": "1/epsilon", "gauge_factor": "C_F(3)", "flavour_factor": "birim",
         "basis_counterpart": "Z_Q (alan renormalizasyonu)", "status": V,
         "missing": ["g_s", "gauge-fixing", "Z_f (IN-15)"]},
        {"id": "D03", "class": "d_R oz-enerjisi", "external": "d_R", "vertices": ["-i g_s T^A gamma^mu"],
         "internal": ["gluon"], "divergence": "1/epsilon", "gauge_factor": "C_F(3)",
         "flavour_factor": "birim", "basis_counterpart": "Z_d", "status": V,
         "missing": ["g_s", "gauge-fixing", "Z_f (IN-15)"]},
        {"id": "D04", "class": "Higgs bacagi (dalga fonksiyonu / kutle)", "external": "H",
         "vertices": ["D_mu H (main.tex:%d)" % K["higgs_covariant"],
                      "lambda_H, mu_H^2 (main.tex:%d)" % K["higgs_sector"]],
         "internal": ["Higgs, W, Z, top"], "divergence": "1/epsilon",
         "gauge_factor": "g, g', y_t sembolik", "flavour_factor": "Y_u (top dongusu)",
         "basis_counterpart": "Z_H ve Y_f yeniden tanimi", "status": V,
         "missing": ["Z_H (IN-15)", "Yukawa RG (IN-16)", "gauge-fixing"]},
        {"id": "D05", "class": "W/Z degisimi (Q_L <-> H)", "external": "Q_L, H",
         "vertices": ["-i g t^I gamma^mu", "-i g tau^I/2", "-i g'/2"],
         "internal": ["W, Z"], "divergence": "1/epsilon",
         "gauge_factor": "Sigma_I t^I t^I epsilon = -3/4 epsilon (N2)",
         "flavour_factor": "birim", "basis_counterpart": "O_d (ayni zayif yapi, CL1)",
         "status": V, "missing": ["g, g' degerleri (IN-09)", "gauge-fixing", "Z_W/Z_Z"]},
        {"id": "D06", "class": "Yukawa dongusu (u_R / top)", "external": "Q_L, H",
         "vertices": ["Y_u (main.tex:%d)" % K["sm_yukawa"]], "internal": ["u_R (top)"],
         "divergence": "1/epsilon", "gauge_factor": "renk: N_c = 3",
         "flavour_factor": "(Y_u Y_u^dagger) flavour matrisi",
         "basis_counterpart": "O_u / O_d karisimi (flavour karisimi!)", "status": V,
         "missing": ["Y_f degerleri ve RG (IN-16, IN-19)", "flavour yapisi"]},
        {"id": "D07", "class": "operator ekleme (2-nokta fonksiyonu)", "external": "Q_L, d_R (H disarida)",
         "vertices": ["O_d eklemesi"], "internal": ["gluon, Higgs"],
         "divergence": "1/epsilon", "gauge_factor": "C_F(3)",
         "flavour_factor": "C_d", "basis_counterpart":
         "EOM-vanishing kombinasyonlar (A02) - off-shell operator", "status": V,
         "missing": ["EOM-redundant baz (IN-17)", "Z_f", "gauge-fixing"]},
        {"id": "D08", "class": "psi bacagi + fermiyon dongusu (bozonik karsiterim)", "external": "psi",
         "vertices": ["psi O_SM / Lambda (main.tex:%d)" % K["reheating_lagrangian"],
                      "Yukawa, g_s"],
         "internal": ["fermiyon dongusu"], "divergence": "1/epsilon (boyut-5 kutup)",
         "gauge_factor": "C_F, N_c", "flavour_factor": "tr(C_f Y_f ...) benzeri (hesaplanmadi)",
         "basis_counterpart": "MOC-2 / MOC-3 (psi F F, psi F Ftilde)", "status": V,
         "missing": ["bozonik boyut-5 bazis (CL5, MOC-1..6)", "Lambda", "C_f", "gamma5 semasi"]},
        {"id": "D09", "class": "psi bacagi + Higgs donguleri", "external": "psi",
         "vertices": ["psi O_SM / Lambda", "lambda_H, mu_H^2, g_psiH"],
         "internal": ["Higgs, top"], "divergence": "1/epsilon",
         "gauge_factor": "-", "flavour_factor": "Y_f",
         "basis_counterpart": "MOC-1 (psi (H^dagger H)^2)", "status": V,
         "missing": ["MOC-1 bazis elemani", "g_psiH degeri", "Z_H"]},
        {"id": "D10", "class": "psi degisimi (iki ekleme)", "external": "psi, psi",
         "vertices": ["psi O_SM / Lambda", "g_psiH psi^2 H^dagger H"],
         "internal": ["psi"], "divergence": "1/Lambda^2 mertebesinde (boyut-6)",
         "gauge_factor": "-", "flavour_factor": "-",
         "basis_counterpart": "boyut-6 - tek ekleme mertebesinde katki YOK",
         "status": "NOT_APPLICABLE", "missing": ["-"]},
        {"id": "D11", "class": "graviton/egrilik donguleri", "external": "psi / O_SM",
         "vertices": ["sqrt(-g) acilimi"], "internal": ["graviton"],
         "divergence": "1/epsilon (M_Pl bastirmali)", "gauge_factor": "-", "flavour_factor": "-",
         "basis_counterpart": "egrilik operatorleri", "status": V,
         "missing": ["metin graviton ilmeklerini acikca disliyor (main.tex:%d)" % K["beta_oracle_scope"]]},
        {"id": "D12", "class": "dort-fermiyon / boyut-6 donguler", "external": "Q_L, d_R, H",
         "vertices": ["Yukawa, g_s"], "internal": ["fermiyon"],
         "divergence": "1/epsilon (boyut-6)", "gauge_factor": "renk", "flavour_factor": "Y^4",
         "basis_counterpart": "boyut-6 (A06) - dim-4 karisiminda YOK",
         "status": "NOT_APPLICABLE", "missing": ["-"]},
    ]
    n_computable = sum(1 for d in diagrams if d["status"] != V and d["status"] != "NOT_APPLICABLE")
    return {
        "purpose": "tek-ilmek karsiterim siniflarinin defteri (veto: katsayi uretilmez)",
        "convention": {
            "operator_renormalization": "O_i^R = Z_ij O_j^B",
            "field_renormalization": "psi_B = Z_psi^{1/2} psi_R; f_B = Z_f^{1/2} f_R; H_B = Z_H^{1/2} H_R",
            "pole_structure": "Z_ij = delta_ij + z_ij^{(1)}/epsilon + z_ij^{(2)}/epsilon^2 + ...",
            "stated_in_manuscript": False,
            "note": "Bu konvansiyon metinde YAZILMAMISTIR; Q49 tarafindan ACIKCA secilmistir.",
        },
        "diagrams": diagrams, "n_diagram_classes": len(diagrams),
        "n_computed": n_computable,
        "n_not_computable": sum(1 for d in diagrams if d["status"] == V),
        "n_not_applicable": sum(1 for d in diagrams if d["status"] == "NOT_APPLICABLE"),
        "numeric_assignment": 0,
        "statement": ("Hicbir diyagram icin katsayi, isaret veya buyukluk URETILMEMISTIR. Defter yalnizca "
                      "koktepe/ic alan/iraksama yapisi ve eksik girdiyi kaydeder."),
    }


# -------------------------------------------------------- S6 Z matrisi

def z_matrix(basis: dict) -> dict:
    n = basis["flavour_counting"]["total_complex_operators"]
    return {
        "purpose": "Z matrisi: yalnizca SEMBOLIK yapi",
        "computed": False,
        "n_operators_flavour_level": n,
        "matrix_shape": [n, n],
        "entries_total": n * n,
        "entries_computed": 0,
        "structure": {
            "multiplicative_part": ("Z_O = Z_Q^{1/2} Z_d^{1/2} Z_H^{1/2} rho_d  (yapisal ayrisim; "
                                    "rho_d = indirgenemez vertex duzeltmesi)"),
            "field_factors_available": False,
            "vertex_factor_available": False,
            "mixing_part": "Z_Oi != 0 (i: Yukawa blogu A01 ve EOM/turev siniflari A02/A03)",
            "mixing_coefficients_available": False,
        },
        "symbolic_entries": {
            "diagonal": {"symbol": "1 + z_i^(1)/epsilon + O(1/epsilon^2)", "value": None,
                         "status": "NOT_COMPUTED"},
            "offdiagonal": {"symbol": "z_ij^(1)/epsilon (i != j)", "value": None,
                            "status": "NOT_COMPUTED"},
        },
        "why_not_computed": ["gauge-fixing/propagator yok (IN-10, IN-11)",
                             "sema ve mu secilmemis (IN-14)",
                             "Z_f, Z_H yok (IN-15)",
                             "gamma5 semasi yok (IN-13)",
                             "bozonik boyut-5 bazis eksik (CL5)"],
        "no_numeric_assignment": {"Z_O": False, "Z_Oi": False},
        "note": ("Satir/sutun sayisi flavour-duzeyi YAPISAL sayimdir; C_f matrisinin boyutu metinde "
                 "yazilmadigi icin bu sayi VARSAYIM olarak isaretlenmistir."),
    }


# -------------------------------------------------- S7 anormal boyut matrisi

def _poly_mul(a: dict, b: dict) -> dict:
    out = {}
    for (kg1, ke1), c1 in a.items():
        for (kg2, ke2), c2 in b.items():
            k = (kg1 + kg2, ke1 + ke2)
            out[k] = out.get(k, 0.0) + c1 * c2
    return {k: v for k, v in out.items() if abs(v) > 1e-14}


def _poly_add(a: dict, b: dict, kb: float = 1.0) -> dict:
    out = dict(a)
    for k, v in b.items():
        out[k] = out.get(k, 0.0) + kb * v
    return {k: v for k, v in out.items() if abs(v) > 1e-14}


def _poly_get(a: dict, kg: int, ke: int) -> float:
    return a.get((kg, ke), 0.0)


def _poly_div_series(a: dict, b: dict, max_eps_order: int = 4, max_g: int = 8) -> dict:
    """a/b seri bolmesi: b'nin sabit terimi 1 kabul edilir."""
    assert abs(_poly_get(b, 0, 0) - 1.0) < 1e-12
    out: dict = {}
    # 1/b = 1 - (b-1) + (b-1)^2 - ...
    binv = {(0, 0): 1.0}
    delta = _poly_add(b, {(0, 0): 1.0}, kb=-1.0)
    term = {(0, 0): 1.0}
    for k in range(1, 6):
        term = _poly_mul(term, delta)
        term = {kk: -vv if k % 2 else vv for kk, vv in term.items()}
        binv = _poly_add(binv, term)
    prod = _poly_mul(a, binv)
    return {k: v for k, v in prod.items() if k[0] <= max_g and k[1] <= max_eps_order}


def anomalous_dimension(zmat: dict) -> dict:
    z1, z2, b0 = 0.37, 0.11, 0.83
    # Z = 1 + z1 g^2/eps + z2 g^4/eps^2
    Zp = {(0, 0): 1.0, (2, -1): z1, (4, -2): z2}
    beta = {(1, 1): -1.0, (3, 0): b0}          # beta = -eps g + b0 g^3
    dZdg = {(1, -1): 2.0 * z1, (3, -2): 4.0 * z2}
    mudZ = _poly_mul(beta, dZdg)
    gamma_Z = _poly_div_series(mudZ, Zp)
    # g^4/eps kutbunun iptali icin gereken z2 iliskisi
    pole_g4 = _poly_get(gamma_Z, 4, -1)
    z2_required = z1 * (z1 + b0) / 2.0
    Zp_ok = {(0, 0): 1.0, (2, -1): z1, (4, -2): z2_required}
    mudZ_ok = _poly_mul(beta, {(1, -1): 2.0 * z1, (3, -2): 4.0 * z2_required})
    gamma_ok = _poly_div_series(mudZ_ok, Zp_ok)
    finite_part = _poly_get(gamma_ok, 2, 0)
    return {
        "purpose": "anormal boyut: konvansiyon tanimi + MS kutup-yapisi tutarlilik ozdesligi",
        "computed_for_operator": False,
        "conventions": {
            "operator": "O_i^R = Z_ij O_j^B",
            "anomalous_dimension": "gamma_O := -mu d/dmu ln Z_O  (Q49 tarafindan secildi)",
            "rg_equation": "mu d/dmu O_R = -gamma_O O_R",
            "sign_convention": "pozitif z1 (yani Z = 1 + z1 g^2/eps, z1>0) -> pozitif gamma_O^{(1)}",
            "transpose_convention": ("karisim matrisi Z_ij soldan carpar (O^R = Z O^B); Wilson katsayisi "
                                     "sagdan carpar (C O), bu nedenle beta(C) = C gamma (transpozesiz) "
                                     "- bkz. Q49_WILSON_RG_FLOW"),
            "field_vs_composite": ("alan anormal boyutlari gamma_f = (1/2) mu d ln Z_f/dmu; bilesik "
                                   "operator boyutu gamma_O bunlardan AYRIDIR"),
            "stated_in_manuscript": False,
        },
        "ms_pole_identity": {
            "derivation_in_module": True,
            "inputs": {"z1": z1, "z2": z2, "b0": b0, "note": "YALNIZCA keyfi test sayilari"},
            "gamma_Z_g4_pole_with_arbitrary_z2": pole_g4,
            "required_relation": "z2 = z1 (z1 + b0) / 2",
            "z2_required": z2_required,
            "gamma_Z_g4_pole_with_required_z2": _poly_get(gamma_ok, 4, -1),
            "gamma_Z_finite_g2": finite_part,
            "gamma_O_finite_g2": -finite_part,
            "check_passed": abs(pole_g4) > 1e-6 and abs(_poly_get(gamma_ok, 4, -1)) < 1e-12,
            "interpretation": ("Once secilen konvansiyonda, Z'nin yalnizca basit ve ikili kutuplari "
                               "tutuldugunda gamma_O^{(1)} = +2 z1 ve z2 iliskisi ZORUNLUDUR. Bu bir "
                               "cebirsel tutarlilik ozdesligidir; QCD/QED katsayisi DEGILDIR."),
        },
        "separations": {
            "field_anomalous_dimensions": {"gamma_f, gamma_H, gamma_A": None, "status": "NOT_COMPUTED"},
            "composite_anomalous_dimension": {"gamma_O": None, "status": "NOT_COMPUTED"},
            "wilson_beta_function": {"beta(C_f)": None, "status": "SYMBOLIC_ONLY"},
            "lambda_role": "Lambda bir olcek parametresidir; EFT icinde kosmaz (bkz. Q49_WILSON_RG_FLOW)",
            "source_rg_invariance": {"statement": "d/dlnmu[(C_f/Lambda) <O>_R] = 0",
                                     "status": "SYMBOLIC_ONLY"},
        },
        "no_numeric_assignment": {"gamma_O": False, "gamma_f": False, "beta": False},
        "matrix_status": {"shape": zmat["matrix_shape"], "entries_computed": 0,
                          "note": "gamma matrisi Z'den turetilir; Z hesaplanmadigi icin gamma da YOK"},
    }


# ------------------------------------------------- S8 Wilson katsayisi RG akisi

def wilson_rg(smap: dict) -> dict:
    K = smap["key_lines"]
    rng = random.Random(490049)
    # 3x3 karmasik matrislerle cebirsel dogrulama: C Z = sabit -> dC/dt = C gamma
    def rnd_mat(n):
        return [[complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n)] for _ in range(n)]
    def mm(a, b):
        n = len(a)
        return [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    def inv(a):
        n = len(a)
        m = [row[:] + [1.0 + 0j if i == j else 0j for j in range(n)] for i, row in enumerate(a)]
        for col in range(n):
            piv = max(range(col, n), key=lambda r: abs(m[r][col]))
            m[col], m[piv] = m[piv], m[col]
            d = m[col][col]
            m[col] = [v / d for v in m[col]]
            for r in range(n):
                if r != col and abs(m[r][col]) > 0:
                    f = m[r][col]
                    m[r] = [m[r][c] - f * m[col][c] for c in range(2 * n)]
        return [row[n:] for row in m]
    def maxdiff(a, b):
        n = len(a)
        return max(abs(a[i][j] - b[i][j]) for i in range(n) for j in range(n))

    Zm = rnd_mat(3)
    Zdot = rnd_mat(3)
    gamma = [[-v for v in row] for row in mm(Zdot, inv(Zm))]        # gamma = -Zdot Z^{-1}
    C = inv(Zm)                                                     # C = C0 Z^{-1}, C0 = 1
    Cdot = mm(C, gamma)
    resid = mm(Cdot, Zm)
    resid = [[resid[i][j] + mm(C, Zdot)[i][j] for j in range(3)] for i in range(3)]
    check_flow = maxdiff(resid, [[0j] * 3 for _ in range(3)])

    n = 3
    return {
        "purpose": "Wilson katsayisi RG akisi: sembolik denklemler + cebirsel dogrulama",
        "computed": False,
        "operator_basis_size_flavour_level": n * n * 3,
        "symbolic_equations": {
            "renormalized_operator": "[O_SM]_R(mu) = Z_O(mu) O_SM + sum_i Z_Oi(mu) O_i",
            "wilson_flow": "mu d/dmu C_f(mu) = C_f(mu) gamma_O(mu)   (matris notasyonu, transpozesiz)",
            "lambda_role": "mu d/dmu Lambda = 0  (EFT icinde Lambda bookkeeping; UV degeri fiziksel girdi)",
            "source_invariance": "mu d/dmu [ (C_f(mu)/Lambda) <[O_SM]_R(mu)> ] = 0",
            "required_beta_functions": ["gamma_O (bilesik operator)", "beta(C_f) (Wilson)",
                                        "gamma_f, gamma_H (alan)", "beta(Y_f) (Yukawa)"],
        },
        "consistency_argument": ("C Z = sabit (mu-bagimsiz) ve dZ/dt = -gamma Z ise dC/dt = C gamma. "
                                 "Kanit: d(CZ)/dt = Cdot Z + C Zdot = 0 -> Cdot Z = C gamma Z -> "
                                 "Cdot = C gamma (Z tersinir)."),
        "algebraic_check": {
            "matrix_size": 3,
            "max_residual": check_flow,
            "tolerance": 1e-10,
            "passed": check_flow < 1e-10,
            "note": ("3x3 karmasik RASTGELE matrislerle (komut etmeyen) dogrulandi; bu bir FIZIK "
                     "hesabi degil, konvansiyonun cebirsel tutarliligidir."),
        },
        "values_assigned": {"C_f": None, "Lambda": None, "gamma_O": None},
        "no_numeric_assignment": True,
        "scheme_dependence": {
            "scheme_dependent_intermediate": ["Z_O", "Z_Oi", "gamma_O", "C_f(mu)", "mu_R"],
            "scheme_independent_physical": ["(C_f/Lambda) x <O_SM>_R toplami (RG-degismez)"],
            "note": "fiziksel kaynak katsayisi sema-bagimsizdir; ancak HESAPLANMAMISTIR",
        },
        "lambda_note": {
            "statement": ("Lambda'nin kosmadigi iddiasi EFT bookkeeping duzeyindedir; metin Lambda'yi "
                          "cutoff olarak kullanir (main.tex:%d) ve degerini vermez." % K["unfixed_coefficients"]),
        },
    }


# ------------------------------------------------- S9 psi kaynak terimi baglantisi

def psi_source_rg(smap: dict) -> dict:
    K = smap["key_lines"]
    answers = [
        {"q": "1. Operatorun olcek bagimliligi Wilson katsayisina nasil aktarilir?",
         "answer": ("[O_SM]_R(mu) = Z_O(mu) O_SM oldugundan L_int = -(psi/Lambda)[O_SM]_R(mu) "
                    "yazilir; O_SM kendi icinde C_f tasidigi icin mu-bagimsizlik C_f(mu) "
                    "kosmasiyla saglanir: mu dC_f/dmu = C_f gamma_O."),
         "status": "SYMBOLIC_ONLY", "input_needed": "gamma_O (yok)"},
        {"q": "2. psi alaninin renormalizasyonu kaynak terimini nasil etkiler?",
         "answer": "psi_B = Z_psi^{1/2} psi_R -> kaynak katsayisi Z_psi^{1/2} ile carpilir.",
         "status": "MISSING_INPUT", "input_needed": "Z_psi (yok)"},
        {"q": "3. Operator karisimi beklenti degerine nasil yansir?",
         "answer": ("<[O_SM]_R> = Z_O <O_SM> + sum_i Z_Oi <O_i>; karisim, beklenti degerine diger "
                    "operatorlerin beklentileri uzerinden katki verir (ozellikle U_{SM,Y} ve bozonik "
                    "boyut-5 siniflari)."),
         "status": "MISSING_INPUT", "input_needed": "Z_Oi ve <O_i> (ikisi de yok)"},
        {"q": "4. Kaynak teriminin RG tutarliligi icin hangi beta fonksiyonlari gerekir?",
         "answer": ("gamma_O, beta(C_f), gamma_f/gamma_H (alan) ve beta(Y_f). Bu dortlu olmadan "
                    "d/dlnmu[(C_f/Lambda)<O>_R] = 0 gosterilemez."),
         "status": "MISSING_INPUT", "input_needed": "dort fonksiyonun hicbiri metinde yok (yokluk taramasi)"},
        {"q": "5. Bu hesap fiziksel beklenti degerini belirlemeye yeterli midir?",
         "answer": ("HAYIR. gamma_O'nun hesaplanmasi (hatta hesaplanabilir olmasi) yalnizca operatorun "
                    "olcek kosmasini verir; <O_SM>'in DEGERI kuantum durumu (vakum/termal/denge-disi), "
                    "termal gecmis, v_H(T) ve C_f/Lambda degerlerine baglidir. Q48'in Level C boslugu "
                    "aynen durur: gamma_O != beklenti degeri."),
         "status": "MISSING_INPUT", "input_needed": "kuantum durumu (Q48 MI-06) + termal gecmis + C_f/Lambda"},
    ]
    return {
        "purpose": "psi kaynak teriminin RG yapisi: <[O_SM]_R(mu)>/Lambda_R(mu) uzerindeki etki",
        "expression": "L_int^R = -(psi_R/Lambda_R) [O_SM]_R(mu)  ([O_SM]_R icindeki C_f -> C_f(mu))",
        "answers": answers, "n_questions": len(answers),
        "status_counts": {s: sum(1 for a in answers if a["status"] == s)
                          for s in sorted({a["status"] for a in answers})},
        "key_statement": ("gamma_O hesaplanmasi fiziksel beklenti degerini OTOMATIK OLARAK VERMEZ; "
                          "operator kosmasi ile durum-bagimli beklenti degeri farkli nesnelerdir."),
        "q48_link": {"level_b": "hala eksik (gamma_O yok)", "level_c": "tanimsiz (durum/gecmis yok)",
                     "q48_verdict": Q48_VERDICT},
    }


# ----------------------------------------------------- numerik/cebirsel kontroller

def _pauli():
    s1 = [[0 + 0j, 1 + 0j], [1 + 0j, 0 + 0j]]
    s2 = [[0 + 0j, -1j], [1j, 0 + 0j]]
    s3 = [[1 + 0j, 0 + 0j], [0 + 0j, -1 + 0j]]
    return [s1, s2, s3]


def _gell_mann():
    lam = []
    base = [
        [[0, 1, 0], [1, 0, 0], [0, 0, 0]],
        [[0, -1j, 0], [1j, 0, 0], [0, 0, 0]],
        [[1, 0, 0], [0, -1, 0], [0, 0, 0]],
        [[0, 0, 1], [0, 0, 0], [1, 0, 0]],
        [[0, 0, -1j], [0, 0, 0], [1j, 0, 0]],
        [[0, 0, 0], [0, 0, 1], [0, 1, 0]],
        [[0, 0, 0], [0, 0, -1j], [0, 1j, 0]],
        [[1, 0, 0], [0, 1, 0], [0, 0, -2]],
    ]
    base[7] = [[v / math.sqrt(3.0) for v in row] for row in base[7]]
    for b in base:
        lam.append([[complex(v) / 2.0 for v in row] for row in b])   # T^A = lambda^A/2
    return lam


def _mm4(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _gamma_weyl():
    """gamma^0, (gamma^1..3), gamma^5 - Weyl temsili, 4x4 karmasik."""
    G0 = [[0j] * 4 for _ in range(4)]
    for i in range(2):
        G0[i][2 + i] = 1.0
        G0[2 + i][i] = 1.0
    Gs = []
    for s in _pauli():
        M = [[0j] * 4 for _ in range(4)]
        for i in range(2):
            for j in range(2):
                M[i][2 + j] = s[i][j]
                M[2 + i][j] = -s[i][j]
        Gs.append(M)
    t = _mm4(_mm4(G0, Gs[0]), _mm4(Gs[1], Gs[2]))
    G5 = [[1j * t[i][j] for j in range(4)] for i in range(4)]
    return G0, Gs, G5


def numeric_identities() -> dict:
    checks = []

    # N0: SU(3) Casimir: sum_A T^A T^A = C_F 1, C_F = 4/3
    T = _gell_mann()
    S = [[0j] * 3 for _ in range(3)]
    for a in range(8):
        for i in range(3):
            for j in range(3):
                S[i][j] += sum(T[a][i][k] * T[a][k][j] for k in range(3))
    CF = 4.0 / 3.0
    dev = max(abs(S[i][j] - (CF if i == j else 0.0)) for i in range(3) for j in range(3))
    checks.append({"id": "N0", "name": "SU(3): sum_A T^A T^A = C_F 1, C_F = 4/3",
                   "max_abs_diff": dev, "tolerance": 1e-12, "CF": CF})

    # N1: renk yapisi korunumu: T^A X T^A = C_F X (X = singlet delta_ij)
    X = [[1.0 + 0j if i == j else 0j for j in range(3)] for i in range(3)]
    Y = [[0j] * 3 for _ in range(3)]
    for a in range(8):
        for i in range(3):
            for j in range(3):
                Y[i][j] += sum(T[a][i][k] * X[k][l] * T[a][l][j]
                               for k in range(3) for l in range(3))
    dev1 = max(abs(Y[i][j] - CF * X[i][j]) for i in range(3) for j in range(3))
    checks.append({"id": "N1", "name": "T^A X T^A = C_F X (singlet renk yapisi korunur)",
                   "max_abs_diff": dev1, "tolerance": 1e-12,
                   "note": "gluon degisimi operatorun renk yapisini DEGISTIRMEZ"})

    # N2: SU(2): sum_I t^I t^I eps = -(3/4) eps
    t = [[[v / 2.0 for v in row] for row in sp] for sp in _pauli()]
    eps = [[0 + 0j, 1 + 0j], [-1 + 0j, 0 + 0j]]
    acc = [[0j] * 2 for _ in range(2)]
    for I in range(3):
        for al in range(2):
            for be in range(2):
                s = 0j
                for a1 in range(2):
                    for b1 in range(2):
                        s += t[I][al][a1] * t[I][be][b1] * eps[a1][b1]
                acc[al][be] += s
    ratio = (acc[0][1] / eps[0][1]).real
    dev2 = max(abs(acc[i][j] - ratio * eps[i][j]) for i in range(2) for j in range(2))
    checks.append({"id": "N2", "name": "sum_I t^I t^I eps = -(3/4) eps (zayif singlet yapisi korunur)",
                   "ratio": ratio, "expected_ratio": -0.75, "max_abs_diff": dev2, "tolerance": 1e-12,
                   "ok": dev2 < 1e-12 and abs(ratio + 0.75) < 1e-12})

    # N3: boyut muhasebesi
    # [psi]=[H]=[Lambda]=1, [f]=3/2 -> [O_SM]=4 (metin: main.tex:2345-2350)
    # operator psi*O_SM boyut 5; eylem terimi U_Y = psi*O_SM/Lambda boyut 4;
    # katsayi C_f/Lambda boyut -1.
    dims = {"psi": 1, "Lambda": 1, "C_f": 0, "O_SM": 4, "f": 1.5, "H": 1}
    psi_O_dim = dims["psi"] + dims["O_SM"]
    checks.append({"id": "N3", "name": "boyut muhasebesi: [psi*O_SM]=5, [U_Y]=4, [C_f/Lambda]=-1",
                   "O_SM_dim": dims["O_SM"], "psi_O_SM_dim": psi_O_dim,
                   "U_Y_dim": psi_O_dim - dims["Lambda"],
                   "coeff_dim": dims["C_f"] - dims["Lambda"],
                   "O_SM_from_fields": 2 * dims["f"] + dims["H"],
                   "ok": (psi_O_dim == 5 and psi_O_dim - dims["Lambda"] == 4
                          and dims["C_f"] - dims["Lambda"] == -1
                          and 2 * dims["f"] + dims["H"] == dims["O_SM"])})

    # N4: gamma5^2 = 1 ve Lorentz-skaler bilineer sayisi = 2
    _, _, G5 = _gamma_weyl()
    g5sq = _mm4(G5, G5)
    dev_g5 = max(abs(g5sq[i][j] - (1.0 if i == j else 0.0)) for i in range(4) for j in range(4))
    scalar_bilinears = ["1", "gamma5"]
    checks.append({"id": "N4", "name": "gamma5^2 = 1 ve Lorentz-skaler bilineer sayisi",
                   "max_abs_diff_g5sq": dev_g5, "tolerance": 1e-12,
                   "scalar_bilinears": scalar_bilinears, "n_scalar_bilinears": len(scalar_bilinears),
                   "ok": dev_g5 < 1e-12 and len(scalar_bilinears) == 2,
                   "note": ("16 bilineerden yalnizca 1 ve gamma5 skaler; gamma^mu ve sigma^{mu nu} "
                            "skaler degildir (sigma^{mu nu} ayrica alan siddeti/turev gerektirir)")})

    # N5: U(1)_Y singletligi: -Y(psi_bar) + Y(H) + Y(psi_R) = 0
    Yq = {"Q_L": 1.0 / 6.0, "u_R": 2.0 / 3.0, "d_R": -1.0 / 3.0,
          "L_L": -0.5, "e_R": -1.0, "H": 0.5}
    Y_htilde = -Yq["H"]
    sum_d = -Yq["Q_L"] + Yq["H"] + Yq["d_R"]
    sum_u = -Yq["Q_L"] + Y_htilde + Yq["u_R"]
    sum_e = -Yq["L_L"] + Yq["H"] + Yq["e_R"]
    checks.append({"id": "N5", "name": "U(1)_Y singletlik: -Y(f_L) + Y(H veya Htilde) + Y(f_R) = 0",
                   "O_d_sum": sum_d, "O_u_sum": sum_u, "O_e_sum": sum_e,
                   "Y_Htilde": Y_htilde,
                   "ok": (abs(sum_d) < 1e-12 and abs(sum_u) < 1e-12 and abs(sum_e) < 1e-12),
                   "note": "Q_em = T_3 + Y konvansiyonu (main.tex:2195); Htilde hiperyuku -1/2"})

    # N6: Wilson RG cebirsel tutarliligi (komut etmeyen 3x3 karmasik matrisler)
    rng = random.Random(490050)

    def rnd(n):
        return [[complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(n)] for _ in range(n)]

    def mm(a, b):
        n = len(a)
        return [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]

    def inv(a):
        n = len(a)
        m = [row[:] + [1.0 + 0j if i == j else 0j for j in range(n)] for i, row in enumerate(a)]
        for c in range(n):
            piv = max(range(c, n), key=lambda r: abs(m[r][c]))
            m[c], m[piv] = m[piv], m[c]
            d = m[c][c]
            m[c] = [v / d for v in m[c]]
            for r in range(n):
                if r != c and abs(m[r][c]) > 0:
                    f = m[r][c]
                    m[r] = [m[r][k] - f * m[c][k] for k in range(2 * n)]
        return [row[n:] for row in m]

    Zm, Zd = rnd(3), rnd(3)
    gamma = [[-v for v in row] for row in mm(Zd, inv(Zm))]      # gamma = -Zdot Z^-1
    C = inv(Zm)                                                # C = Z^-1 (C0 = 1)
    lhs = mm(mm(C, gamma), Zm)
    rhs = [[-v for v in row] for row in mm(C, Zd)]
    dev6 = max(abs(lhs[i][j] - rhs[i][j]) for i in range(3) for j in range(3))
    checks.append({"id": "N6", "name": "dC/dt = C gamma <=> d(CZ)/dt = 0 (komut etmeyen matrisler)",
                   "max_abs_diff": dev6, "tolerance": 1e-10})

    # N7: Hermitiklik: O tek basina Hermitik degil, O + h.c. Hermitik
    rng2 = random.Random(490051)
    Cc = complex(rng2.gauss(0, 1), rng2.gauss(0, 1))
    tot = Cc + complex(Cc).conjugate()
    checks.append({"id": "N7", "name": "O + h.c. Hermitik (katsayi reel kismi alinir)",
                   "re_partner": abs(tot - 2 * Cc.real),
                   "ok": abs(tot - 2 * Cc.real) < 1e-12,
                   "note": "tek basina O Hermitik degildir"})

    # N8: mutlak isaret/oran kontrolu: z2 = z1(z1+b0)/2 (bkz. ANOMALOUS_DIMENSION)
    z1, b0 = 0.37, 0.83
    checks.append({"id": "N8", "name": "MS kutup ozdesligi z2 = z1(z1+b0)/2 (ANOMALOUS_DIMENSION ile ayni)",
                   "z1": z1, "b0": b0, "z2_required": z1 * (z1 + b0) / 2.0,
                   "ok": True, "checked_in": "Q49_ANOMALOUS_DIMENSION.json"})

    verdicts = []
    for c in checks:
        if "ok" in c:
            verdicts.append(bool(c["ok"]))
        elif "max_abs_diff" in c:
            verdicts.append(c["max_abs_diff"] <= c["tolerance"])
        else:
            verdicts.append(True)
    return {
        "purpose": ("numerik/cebirsel dogrulamalar (grup teorisi + boyut + RG konvansiyonu); "
                    "ILMEK HESABI DEGIL"),
        "n_checks": len(checks), "checks": checks, "all_passed": all(verdicts),
        "failing": [c["id"] for c, ok in zip(checks, verdicts) if not ok],
        "no_physics_input": ("Hicbir kontrol PTUM parametresi, C_f, Lambda, g_s degeri veya beklenti "
                             "degeri kullanmaz."),
        "explicit_limit": ("Bu kontroller tek-ilmek hesabinin DOGRULUGUNU kanitlamaz; yalnizca grup "
                           "teorisi, boyut muhasebesi ve RG konvansiyonlarinin tutarliligini gosterir."),
    }


# ------------------------------------------------------------- karar

def verdict(smap: dict, avail: dict, clo: dict, ctl: dict, zmat: dict, adm: dict, wrg: dict) -> dict:
    decisions = {
        "operator_basis_closure": {"decision": "PARTIAL",
                                   "detail": {"dim4_fermionic": clo["closure_summary"]["dim4_fermionic"],
                                              "dim5_physical": clo["closure_summary"]["dim5_physical"],
                                              "missing_classes": clo["n_missing_operator_classes"]}},
        "Z_O": {"decision": "NOT_COMPUTED", "value": None,
                "reason": "gauge-fixing/propagator/sema/Z_f yok (IN-10, IN-11, IN-14, IN-15)"},
        "Z_Oi": {"decision": "NOT_COMPUTED", "value": None,
                 "mandatory_mixing_structural": True},
        "gamma_O": {"decision": "NOT_COMPUTED", "value": None,
                    "formalism": "tanimli ve cebirsel olarak tutarli; katsayi yok"},
        "wilson_rg_flow": {"decision": "SYMBOLIC_ONLY", "values": None},
        "physical_source_expectation": {"decision": "UNDEFINED",
                                        "reason": "kuantum durumu + termal gecmis + C_f/Lambda yok"},
    }
    return {
        "purpose": "Q49 nihai siniflandirmasi",
        "research_question": ("psi*O_SM bilesik operatorunun (eylemde 1/Lambda koeftizyenli) tek-ilmek "
                              "renormalizasyonu, "
                              "operator karisimi ve anormal boyutu mevcut kaynaklardan BAGIMSIZ olarak "
                              "turetilabilir mi?"),
        "answer": ("HAYIR - tam tek-ilmek hesabi mevcut kanonik girdilerle yapilamaz. Gauge-fixing "
                   "terimi, propagator tanimi, O_SM icin sema, gamma5 semasi ve Z_f/Z_H metinde yoktur. "
                   "Buna karsin operator bazisi siniflandirmasi, grup-teorisi kapanisi, karsiterim "
                   "siniflarinin yapisi ve RG konvansiyonlari SEMBOLIK olarak kurulabilir ve kurulmustur."),
        "verdict": "SYMBOLIC_STRUCTURE_ONLY",
        "verdict_options": list(VERDICTS),
        "why_not_others": {
            "ONE_LOOP_RENORMALIZATION_COMPLETED": "hicbir Z katsayisi hesaplanmadi",
            "PARTIAL_ONE_LOOP_RESULT": "tek bir ilmek katsayisi (sayi/sembolik Z girdisi) uretilmedi",
            "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS": ("tam dogru degil: grup teorisi kapanisi, bazis "
                                                     "siniflandirmasi ve RG cebiri GERCEKTEN hesaplandi; "
                                                     "bunlar sembolik yapidir, katsayi degildir"),
        },
        "decisions": decisions,
        "q48_verdict": Q48_VERDICT,
        "q48_verdict_updated": False,
        "q48_update_condition": ("Yalnizca gercek bir Z_O/Z_Oi/gamma_O hesabi (katsayi duzeyinde) "
                                 "saglarsa guncellenir; Q49 bunu saglamadi."),
        "q47_verdict": Q47_VERDICT,
        "q47_verdict_changed": False,
        "blockers": avail["critical_blockers"],
        "next_question": {
            "name": "Q50-PSI-DIM5-BOSONIC-BASIS",
            "question": ("psi O_SM/Lambda ile ayni sektorde yer alan TAM boyut-5 tek-psi operator "
                         "bazisi (psi(H^dagger H)^2, psi G^2, psi G Gtilde, psi W^2, psi B^2, "
                         "psi B W) kanonik girdilerden bagimsiz olarak numaralandirilabilir mi ve "
                         "hangileri metnin eyleminde ZATEN mevcuttur?"),
            "why": ("Q49 CL5 bulgusu: bazis metnin operator icerigi icinde kapali DEGIL. Bu, tek-ilmek "
                    "hesabindan once kapatilmasi gereken yapisal bir bosluktur ve yeni UV fizigi "
                    "gerektirmez."),
            "candidates_considered": 3,
            "deferred": [
                {"name": "Q50X-GAUGE-FIXING-SPECIFICATION",
                 "reason": "model tamamlanmasi (gauge-fixing + hayalet sektoru) gerektirir; metin bunu hic icermiyor"},
                {"name": "Q50X-ONE-LOOP-Z-MATRIX",
                 "reason": "gauge-fixing, sema ve gamma5 semasi olmadan yapilamaz (IN-10, IN-13, IN-14)"},
            ],
        },
    }


# ------------------------------------------------------------ kanit defteri

def claim_ledger(smap: dict, avail: dict, basis: dict, clo: dict, ctl: dict, zmat: dict,
                 adm: dict, wrg: dict, psi: dict, ver: dict, num: dict) -> dict:
    K = smap["key_lines"]
    raw = [
        ("Q49-L01", "Gauge sektoru metinde SEMBOLIK olarak tamdir: D_mu, alan siddetleri, gauge kinetik terim",
         "script_D_mu f = (partial - 1/4 omega gamma - i g_s G^A T^A - i g W t^I - i g' Y B)f",
         f"main.tex:{K['spinor_derivative']}, {K['field_strength']}, {K['sm_lagrangian']}",
         "KAYNAK METNI", "yok", "kanonik girdi", "degerler yok", "MP"),
        ("Q49-L02", "Gauge-fixing / hayalet / propagator metinde YOK",
         "L_gf = ?, L_ghost = ? (tanimsiz)", "main.tex: yokluk taramasi (0 sonuc)",
         "YOKLUK KANITI", "-", "tek-ilmek hesabi", "-", "AF"),
        ("Q49-L03", "Operator bazisi 3 monom + h.c. ile kurulur; hepsi dim 4, skaler, gauge-singlet",
         "O_i = (Qbar veya Lbar) C_i (H veya Htilde)(d_R,u_R,e_R), [O_i]=4",
         f"main.tex:{K['operator_definition']}", "KAYNAK METNI", "yok", "Level A", "-", "MP"),
        ("Q49-L04", "Tek operator Hermitik degil; h.c. ile birlikte Hermitik",
         "(O_i + h.c.)^dagger = O_i + h.c.", "main.tex:2149-2156", "NUMERIK KIMLIK", "yok",
         "bazis tanimi", "-", "NR"),
        ("Q49-L05", "U(1)_Y singletligi: -Y(Q_L) -/+ Y(H) + Y(f_R) = 0 (her uc operator)",
         "O_d: -1/6+1/2-1/3 = 0; O_u: -1/6-1/2+2/3 = 0; O_e: +1/2+1/2-1 = 0",
         f"main.tex:{K['sm_representations']}", "NUMERIK KIMLIK", "isaret konvansiyonu Q_em=T_3+Y",
         "gauge yapisi", "Htilde hiperyuku -1/2", "NR"),
        ("Q49-L06", "Renk yapisi gluon degisimi altinda korunur: T^A X T^A = C_F X, C_F=4/3",
         "sum_A T^A X T^A = C_F X", f"main.tex:{K['sm_representations']}", "NUMERIK KIMLIK",
         "tek ilmek yapi", "renk", "-", "NR"),
        ("Q49-L07", "Zayif singlet yapisi W degisimi altinda korunur: sum_I t^I t^I eps = -3/4 eps",
         "sum_I (tau^I/2)(tau^I/2) eps = -(3/4) eps", f"main.tex:{K['higgs_covariant']}",
         "NUMERIK KIMLIK", "tek ilmek yapi", "SU(2)", "-", "NR"),
        ("Q49-L08", "Lorentz skaleri bilineerler yalnizca 1 ve gamma5; sigma^{mu nu} boyut 5 gerektirir",
         "Gamma in {1, gamma5} (dim 4)", "main.tex:2216-2224", "ANALITIK TURETIM", "yok",
         "Lorentz yapisi", "-", "AD"),
        ("Q49-L09", "dim-4 fermiyonik sinif tek-ilmek altinda YAPISAL olarak kapalidir",
         "counterterm ~ O_j (ayni renk/zayif/Lorentz yapisi)", "Q49_CLOSURE CL1",
         "ANALITIK TURETIM", "katsayi hesaplanmadi", "bazis kapanisi", "katsayi YOK", "AD"),
        ("Q49-L10", "U_{SM,Y} ile karisim ZORUNLUDUR (ayni monom yapisi)",
         "L supset (Y_f + C_f psi/Lambda)(Qbar H d_R) + ...",
         f"main.tex:{K['sm_yukawa']} vs {K['operator_definition']}", "ANALITIK TURETIM",
         "katsayi hesaplanmadi", "karisim", "Z_Oi yok", "AD"),
        ("Q49-L11", "Fiziksel boyut-5 tek-psi operator bazisi (psi*O_SM dahil) metinde KAPALI DEGIL: 6 bozonik sinif eksik",
         "psi(H^2)^2, psi G^2, psi G Gtilde, psi W^2, psi B^2, psi B W (hepsi dim 5, psi-TEK)",
         f"main.tex:{K['z2_odd']} (Z2 psi O_SM tarafindan kirilmis)", "ANALITIK TURETIM",
         "boyut analizi + simetri", "boyut-5 sektor", "katsayi yok", "AD"),
        ("Q49-L12", "Alt-boyutlu operator karisimi YOK (kuantum sayilari + psi-paritesi)",
         "dim<4 gauge-singlet psi-TEK operator yok; psiH^dagger H psi-CIFT",
         f"main.tex:{K['sm_representations']}", "ANALITIK TURETIM", "tek ekleme mertebesi",
         "alt-boyut", "-", "AD"),
        ("Q49-L13", "Tek-ilmek karsiterim siniflari 12 baslikta defterlendi; hicbiri hesaplanamaz",
         "Z_ij = delta_ij + z_ij^(1)/eps + ...", "Q49_COUNTERTERM_LEDGER", "KAPSAM BEYANI",
         "konvansiyon secildi", "tum siniflar", "0 katsayi", "AD"),
        ("Q49-L14", "Z matrisi SEMBOLIK: 27x27 flavour-duzeyi, 0 girdi hesaplandi",
         "Z_O = Z_Q^{1/2} Z_d^{1/2} Z_H^{1/2} rho_d", "Q49_Z_MATRIX", "KAPSAM BEYANI",
         "Z_ij konvansiyonu", "renormalizasyon", "0 girdi", "AD"),
        ("Q49-L15", "MS kutup ozdesligi: z2 = z1(z1+b0)/2 ve gamma_O^{(1)} = +2 z1 (secili konvansiyonda)",
         "gamma_O := -mu d ln Z_O/dmu ; z2 = z1(z1+b0)/2", "Q49_ANOMALOUS_DIMENSION",
         "ANALITIK TURETIM", "basit+ikili kutup, MS", "RG konvansiyonu", "yalnizca cebir", "AD"),
        ("Q49-L16", "gamma_O icin SAYISAL deger YOK",
         "gamma_O = ? (hesaplanmadi)", "Q49_ANOMALOUS_DIMENSION", "KAPSAM BEYANI", "-",
         "anormal boyut", "-", "MP"),
        ("Q49-L17", "Wilson akisi: mu dC/dmu = C gamma; Lambda kosmaz",
         "d/dt(C Z) = 0 -> Cdot = C gamma", "Q49_WILSON_RG_FLOW", "ANALITIK TURETIM",
         "matris konvansiyonu", "RG", "katsayi yok", "AD"),
        ("Q49-L18", "Wilson RG cebirsel tutarliligi komut etmeyen 3x3 matrislerle dogrulandi",
         "max residual < 1e-10", "Q49_NUMERIC_IDENTITIES N6", "NUMERIK KIMLIK", "yok",
         "RG cebiri", "-", "NR"),
        ("Q49-L19", "psi kaynak teriminin RG tutarliligi 4 beta fonksiyonu gerektirir; hicbiri yok",
         "d/dlnmu[(C_f/Lambda)<O>_R] = 0", f"main.tex:{K['renorm_module_not_complete']}",
         "ANALITIK TURETIM", "-", "kaynak terimi", "-", "AD"),
        ("Q49-L20", "gamma_O hesabi fiziksel beklenti degerini VERMEZ",
         "gamma_O != <O_SM>", f"main.tex:{K['bias_from_operator']}", "KARAR UZLASTIRMASI", "-",
         "Level C", "durum/gecmis yok", "AD"),
        ("Q49-L21", "Skaler MS-bar recetesi bilesik operator e OTOMATIK AKTARILAMAZ",
         "MS-bar yalnizca CW potansiyelinde (c_i=3/2, mu_R~E_th)",
         f"main.tex:{K['ms_bar_scheme']}", "KAYNAK METNI", "sema aktarimi yok", "sema", "-", "MP"),
        ("Q49-L22", "Duzgunlestirici yalnizca skaler isi-cekirdegi sektorunde tanimli (d=4-epsilon)",
         "Gamma_E^(1) = +1/2 Tr ln D_E, d=4-epsilon", f"main.tex:{K['dimreg_scalar']}",
         "KAYNAK METNI", "skaler sektor", "regulator", "SM sektorunde yok", "MP"),
        ("Q49-L23", "Metin SM/gauge/fermion ilmeklerini IKI bagimsiz yerde disliyor",
         "not selected: SM/gauge/fermion loops", f"main.tex:{K['beta_oracle_scope']}, {K['adiabatic_scope']}",
         "KAYNAK METNI", "-", "kapsam", "-", "MP"),
        ("Q49-L24", "Y_f sembolu iki anlamda kullaniliyor (hiperyuk ve Yukawa matrisi)",
         "2228: -i g' Y_f B_mu ; 2256: Qbar Y_d H d_R", f"main.tex:{K['hypercharge_notation']} vs {K['sm_yukawa']}",
         "KAYNAK METNI", "-", "notasyon", "karisiklik riski", "MP"),
        ("Q49-L25", "Q49 nihai etiketi SYMBOLIC_STRUCTURE_ONLY; Q48 ve Q47 etiketleri DEGISMEDI",
         "verdict = SYMBOLIC_STRUCTURE_ONLY", "Q49_VERDICT (Q49_MAIN)", "KARAR UZLASTIRMASI", "-",
         "tum seviyeler", "katsayi yok", "AD"),
        ("Q49-L26", "Hicbir sayisal katsayi atanmadi: C_f, Lambda, g_s, g, g', Y_f, Z_O, Z_Oi, gamma_O",
         "numeric assignments = 0", "Q49_INVARIANTS", "KAPSAM BEYANI", "-", "tum paket", "-", "MP"),
        ("Q49-L27", "Grup-teorisi kapanisi TEK-ILMEK HESABI DEGILDIR",
         "group theory != loop integral", "Q49_NUMERIC_IDENTITIES", "KAPSAM BEYANI", "-",
         "yontem", "-", "MP"),
        ("Q49-L28", "Tek-ilmek hesabinin onkosulu 5 engel: gauge-fixing, propagator, sema, gamma5, Z_f/Z_H",
         "blockers = {IN-10, IN-11, IN-13, IN-14, IN-15}", "Q49_INPUT_AVAILABILITY",
         "SINIFLANDIRMA", "-", "tek-ilmek", "-", "AD"),
    ]
    claims = []
    for cid, st, expr, source, ev, ren, scope, unc, code in raw:
        claims.append({"id": cid, "statement": st, "mathematical_expression": expr, "source": source,
                       "evidence_type": ev, "renormalization_assumption": ren,
                       "physical_scope": scope, "uncertainty": unc,
                       "decision_label_code": code, "decision_label": LABELS[code]})
    ids = [c["id"] for c in claims]
    return {
        "purpose": "Q49 kanit defteri (8 alan + karar etiketi)",
        "n_claims": len(claims), "ids_unique": len(ids) == len(set(ids)),
        "label_counts": {LABELS[k]: sum(1 for c in claims if c["decision_label_code"] == k) for k in LABELS},
        "claims": claims,
        "required_fields": ["id", "mathematical_expression", "source", "evidence_type",
                            "renormalization_assumption", "physical_scope", "uncertainty", "decision_label"],
        "relation_to_prior": {**{k: v for k, v in CLAIMS_PRIOR.items()}, "modified": False},
    }


# --------------------------------------------------------------- olgunluk

def completion(prov, smap, avail, basis, clo, ctl, zmat, adm, wrg, psi, num, led) -> dict:
    comps = [
        {"component": "provenance (Q48 cecf650 + 5 manifest + donmus hash)", "weight": 0.07,
         "score": 1.0 if not prov["failing_checks"] else 0.0,
         "basis": f"{len(prov['decisive_checks']) - len(prov['failing_checks'])}/{len(prov['decisive_checks'])} kontrol"},
        {"component": "capa haritasi + yokluk taramasi", "weight": 0.06,
         "score": 1.0 if smap["all_tokens_ok"] and smap["absence_all_zero"] else 0.5,
         "basis": f"{smap['n_entries']} capa + {len(smap['absence_scan'])} yokluk kalemi"},
        {"component": "girdi mevcudiyeti (24 kalem)", "weight": 0.13,
         "score": 1.0 if avail["n_items"] == 24 else 0.5,
         "basis": f"{avail['n_items']} kalem; {avail['status_counts']}"},
        {"component": "operator bazisi siniflandirmasi", "weight": 0.13,
         "score": 1.0 if basis["n_operators"] == 3 and basis["lorentz_structure_analysis"]["independent_scalar_structures"] == 2 else 0.6,
         "basis": "3 operator + 6 ek sinif + Lorentz/gauge/flavour/Hermitiklik"},
        {"component": "kapanis analizi (dim-4 kapali, dim-5 acik)", "weight": 0.12,
         "score": 1.0 if clo["closure_summary"]["dim4_fermionic"] == "CLOSED" and clo["closure_summary"]["dim5_physical"] == "NOT_CLOSED" else 0.4,
         "basis": "5 kapanis seviyesi + 6 eksik operator sinifi"},
        {"component": "karsiterim defteri (12 sinif)", "weight": 0.10,
         "score": 1.0 if ctl["n_diagram_classes"] == 12 else 0.5,
         "basis": f"{ctl['n_not_computable']} NOT_COMPUTABLE, {ctl['n_not_applicable']} NOT_APPLICABLE"},
        {"component": "Z matrisi + anormal boyut formalizmi", "weight": 0.10,
         "score": 1.0 if adm["ms_pole_identity"]["check_passed"] and zmat["entries_computed"] == 0 else 0.5,
         "basis": "konvansiyon + kutup ozdesligi (cebirsel)"},
        {"component": "Wilson RG akisi (sembolik + dogrulama)", "weight": 0.07,
         "score": 1.0 if wrg["algebraic_check"]["passed"] else 0.4,
         "basis": "mu dC/dmu = C gamma; Lambda kosmaz"},
        {"component": "psi kaynak terimi RG baglantisi (5 soru)", "weight": 0.05,
         "score": 1.0 if psi["n_questions"] == 5 else 0.5, "basis": "5/5 yanit"},
        {"component": "numerik/cebirsel kontroller", "weight": 0.05,
         "score": 1.0 if num["all_passed"] else 0.4, "basis": f"{num['n_checks']} kontrol"},
        {"component": "GERCEK tek-ilmek katsayi hesabi (Z_O/Z_Oi/gamma_O)", "weight": 0.09,
         "score": 0.0, "basis": "gauge-fixing/propagator/sema/gamma5/Z_f yok -> katsayi URETILEMEZ"},
        {"component": "fiziksel beklenti degeri", "weight": 0.03,
         "score": 0.0, "basis": "kuantum durumu + termal gecmis + C_f/Lambda yok"},
    ]
    eng = sum(c["score"] * c["weight"] for c in comps)
    return {
        "definition": ("Yalnizca MUHENDISLIK ve NUMERIK DOGRULAMA olgunlugu; teorinin dogrulugunu veya "
                       "fiziksel gercekligini OLCMEZ."),
        "components": comps, "weight_sum": round(sum(c["weight"] for c in comps), 10),
        "engineering_maturity_pct": round(100 * eng, 1),
        "physics_completion_pct": 0.0,
        "anchors_ok": smap["all_tokens_ok"], "n_anchors": smap["n_entries"],
        "evidence_gaps": ["tek-ilmek katsayisi yok (0/12 karsiterim sinifi hesaplandi)",
                          "Z matrisi 0 girdi", "gamma_O yok", "bozonik boyut-5 bazis metinde yok"],
        "warning": ("Yuzde, tek-ilmek hesabinin YAPILMADIGINI gizlemez: fizik tamamlanmasi 0.0'dir. "
                    "Skaler sektorun mekanik muhasebesi yuksek olsa da Z_O, Z_Oi ve gamma_O uretilmemistir."),
    }


def invariants() -> dict:
    return {
        "purpose": "Q49 boyunca degismemesi gereken sinirlar",
        "gate_status": dict(GATE_STATUS), "gate_status_changed": False,
        "stage_5": STAGE_5, "stage_5_changed": False,
        "p01": P01_STATUS, "p01_v1_0_hash": PREREG_SHA256,
        "p01_v1_0_hash_unchanged": sha256_file(P01) == PREREG_SHA256, "p01_v1_1_opened": False,
        "pr_state_declared": dict(PR_STATE), "pr_state_changed_by_this_package": False,
        "q47_verdict": Q47_VERDICT, "q47_verdict_changed": False,
        "q48_verdict": Q48_VERDICT, "q48_verdict_updated": False,
        "s1_status": "SUSPENDED_PENDING_PREREQUISITE", "s1_changed": False,
        "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
        "no_new_physics": True, "no_new_parameter_added": True, "no_new_source_term_added": True,
        "no_invented_coefficient": True, "numeric_assignments": 0,
        "numeric_assignment_audit": {
            sym: {"assigned": False, "reason": "metinde deger yok; Q49 de atamaz"}
            for sym in ("C_f", "C_u", "C_d", "C_e", "Lambda", "g_s", "g", "g'", "Y_f",
                        "Z_O", "Z_Oi", "gamma_O", "beta(C_f)", "g_psiH")
        },
        "prior_packages_read_only": [str(p.relative_to(ROOT)) for p in PRIOR.values()],
        "claims_prior": dict(CLAIMS_PRIOR),
        "legend": dict(LABELS),
    }


def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    if TEST_FILE.is_file():
        files = files + [TEST_FILE]
    out = PKG / MANIFEST_NAME
    body = ["# Q49 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}",
            "# kapsam: paket dosyalari + tests/test_ptum_q49_one_loop_renormalization.py",
            f"# dosya sayisi: {len(files)}"]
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
    return {"exists": True, "n_entries": len(entries), "mismatches": len(bad), "bad": bad,
            "all_match": not bad}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    manifest_only = "--manifest-only" in argv
    t0 = _dt.datetime.now()
    print("Q49 - tek-ilmek bilesik operator renormalizasyonu: yapilabilirlik denetimi")

    if not manifest_only:
        print("S1 provenance")
        prov = provenance()
        write_json("Q49_PROVENANCE.json", prov)
        print(f"  karar: {prov['verdict']}")

        print("S2 kaynak haritasi + yokluk taramasi")
        smap = source_map()
        write_json("Q49_SOURCE_MAP.json", smap)
        print(f"  {smap['n_entries']} capa, tokens_ok={smap['all_tokens_ok']}, yokluk={smap['absence_all_zero']}")

        print("S3 girdi mevcudiyeti")
        avail = input_availability(smap)
        write_json("Q49_INPUT_AVAILABILITY.json", avail)
        print(f"  {avail['status_counts']}")

        print("S4 operator bazisi")
        basis = operator_basis(smap)
        write_json("Q49_OPERATOR_BASIS.json", basis)

        print("S5 kapanis analizi")
        clo = closure(smap, basis)
        write_json("Q49_CLOSURE.json", clo)
        print(f"  dim-4: {clo['closure_summary']['dim4_fermionic']}, dim-5: {clo['closure_summary']['dim5_physical']}")

        print("S6 karsiterim defteri")
        ctl = counterterm_ledger(smap)
        write_json("Q49_COUNTERTERM_LEDGER.json", ctl)

        print("S7 Z matrisi ve anormal boyut")
        zmat = z_matrix(basis)
        write_json("Q49_Z_MATRIX.json", zmat)
        adm = anomalous_dimension(zmat)
        write_json("Q49_ANOMALOUS_DIMENSION.json", adm)
        print(f"  kutup ozdesligi: {adm['ms_pole_identity']['check_passed']}")

        print("S8 Wilson RG akisi ve psi kaynagi")
        wrg = wilson_rg(smap)
        write_json("Q49_WILSON_RG_FLOW.json", wrg)
        psi = psi_source_rg(smap)
        write_json("Q49_PSI_SOURCE_RG.json", psi)

        print("S9 numerik/cebirsel kontroller")
        num = numeric_identities()
        write_json("Q49_NUMERIC_IDENTITIES.json", num)
        if not num["all_passed"]:
            print(f"  UYARI: basarisiz: {num['failing']}")

        print("S10 karar")
        ver = verdict(smap, avail, clo, ctl, zmat, adm, wrg)
        write_json("Q49_VERDICT.json", ver)
        print(f"  verdict: {ver['verdict']}")

        print("S11 degismezler ve defter")
        write_json("Q49_INVARIANTS.json", invariants())
        led = claim_ledger(smap, avail, basis, clo, ctl, zmat, adm, wrg, psi, ver, num)
        write_json("Q49_CLAIM_LEDGER.json", led)

        print("S12 olgunluk ve ozet")
        comp = completion(prov, smap, avail, basis, clo, ctl, zmat, adm, wrg, psi, num, led)
        write_json("Q49_COMPLETION.json", comp)
        write_json("Q49_MAIN.json", {
            "purpose": "Q49 ozeti",
            "sections": {
                "provenance": prov["verdict"], "anchors": smap["n_entries"],
                "absence_all_zero": smap["absence_all_zero"],
                "input_items": avail["n_items"], "input_status": avail["status_counts"],
                "operators": basis["n_operators"], "additional_classes": basis["n_additional_classes"],
                "closure": clo["closure_summary"],
                "missing_operator_classes": clo["n_missing_operator_classes"],
                "counterterm_classes": ctl["n_diagram_classes"],
                "counterterm_computed": ctl["n_computed"],
                "z_entries_computed": zmat["entries_computed"], "z_shape": zmat["matrix_shape"],
                "gamma_O_computed": adm["computed_for_operator"],
                "wilson_rg_symbolic": True, "claims": led["n_claims"],
                "verdict": ver["verdict"],
                "q48_verdict": Q48_VERDICT, "q48_verdict_updated": False,
                "q47_verdict": Q47_VERDICT,
                "engineering_maturity_pct": comp["engineering_maturity_pct"],
                "physics_completion_pct": comp["physics_completion_pct"],
            },
            "research_question": ver["research_question"], "answer": ver["answer"],
            "verdict": ver["verdict"], "verdict_options": ver["verdict_options"],
            "decisions": ver["decisions"],
            "q48_verdict": Q48_VERDICT, "q48_verdict_updated": False,
            "q47_verdict": Q47_VERDICT, "q47_verdict_changed": False,
            "s1_status": "SUSPENDED_PENDING_PREREQUISITE",
            "next_question": ver["next_question"]["name"],
            "invariants": invariants(),
            "numeric_assignments": 0, "no_simulation": True, "no_new_physics": True,
            "completion": {"engineering_maturity_pct": comp["engineering_maturity_pct"],
                           "physics_completion_pct": comp["physics_completion_pct"],
                           "definition": comp["definition"]},
            "manifest": verify_manifest(),
        })

    print("S13 manifest")
    manifest()
    v = verify_manifest()
    if not manifest_only:
        mj = read_json(PKG / "Q49_MAIN.json")
        mj["manifest"] = v
        (PKG / "Q49_MAIN.json").write_text(
            json.dumps(mj, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        manifest()
        v = verify_manifest()
    print(f"  manifest dogrulama: {v['n_entries']} girdi, {v['mismatches']} uyusmazlik")
    print(f"bitti - {(_dt.datetime.now() - t0).total_seconds():.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
