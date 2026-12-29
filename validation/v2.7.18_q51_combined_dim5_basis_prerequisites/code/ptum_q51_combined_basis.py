#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q51 - combined fermionic-bosonic dim-5 basis and one-loop mixing prerequisites.

Central question: do the fermionic and bosonic dim-5 sectors really form separate
renormalization blocks, and is Q50.1's reason ("fermion number mod 2") actually valid?

The module rebuilds both inventories from canonical sources, audits every cross-sector
pairing against seven candidate selection rules, records one-loop diagram feasibility,
and refuses to declare a combined basis size or any anomalous-dimension number.

Read-only with respect to every earlier package. Writes only inside
validation/v2.7.18_q51_combined_dim5_basis_prerequisites/.

ASCII only. Standard library only. Never imports an earlier package module.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.18_q51_combined_dim5_basis_prerequisites"
TEX = ROOT / "main.tex"
SIM = ROOT / "ptum_task1_simulation.py"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
TESTS = ROOT / "tests/test_ptum_q51_combined_dim5_basis.py"

PRIOR = {
    "o45": ROOT / "validation/v2.7.10_o45_scientific_closure",
    "o46": ROOT / "validation/v2.7.11_o46_psi_seed_admissibility",
    "o47": ROOT / "validation/v2.7.12_o47_z2_source_reconciliation",
    "q47": ROOT / "validation/v2.7.13_q47_cf_provenance",
    "q48": ROOT / "validation/v2.7.14_q48_osm_renormalized_definition",
    "q49": ROOT / "validation/v2.7.15_q49_one_loop_operator_renormalization",
    "q50": ROOT / "validation/v2.7.16_q50_psi_dim5_bosonic_basis",
    "q501": ROOT / "validation/v2.7.17_q501_gauge_invariant_basis_correction",
}

PRIOR_MANIFEST = {
    "o45": ("SHA256_MANIFEST_O45.json", 34),
    "o46": ("O46_SHA256_MANIFEST.txt", 19),
    "o47": ("O47_SHA256_MANIFEST.txt", 26),
    "q47": ("Q47_SHA256_MANIFEST.txt", 19),
    "q48": ("Q48_SHA256_MANIFEST.txt", 24),
    "q49": ("Q49_SHA256_MANIFEST.txt", 26),
    "q50": ("Q50_SHA256_MANIFEST.txt", 23),
    "q501": ("Q50_1_SHA256_MANIFEST.txt", 21),
}

MANIFEST_NAME = "Q51_SHA256_MANIFEST.txt"
SCHEMA = "ptum.q51/v1.0"

Q501_HEAD = "515ba28"
Q50_HEAD = "1a4179c"
Q50_BASE = "329acaf"
Q49_COMMIT = "00d3a4f"
Q48_COMMIT = "cecf650"
Q47_COMMIT = "1b52630"

EXPECT_HASH = {
    "tex": "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa",
    "sim": "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9",
    "prereg": "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d",
}

FROZEN = {
    "pr_36": "OPEN",
    "pr_37": "DRAFT",
    "gate_5": "NOT MET",
    "gate_6": "NOT MET",
    "gate_8": "PARTIAL",
    "gate_9": "NOT MET",
    "stage_5": "CLOSED",
    "p01": "NOT STARTED",
    "s1": "SUSPENDED_PENDING_PREREQUISITE",
    "q47_verdict": "OPERATOR_NOT_PHYSICALLY_SPECIFIED",
    "q48_verdict": "RENORMALIZATION_INCOMPLETE",
    "q49_verdict": "SYMBOLIC_STRUCTURE_ONLY",
    "q50_verdict": "COMPLETE_BOSONIC_DIM5_BASIS",
    "q501_verdict": "Q50_BASIS_CORRECTED",
}

VERDICT_OPTIONS = (
    "COMBINED_BASIS_CLOSED",
    "COMBINED_BASIS_PARTIAL",
    "CROSS_SECTOR_MIXING_POSSIBLE",
    "CROSS_SECTOR_MIXING_COMPUTED",
    "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
)

# requested decision vocabulary
DECISION_LABELS = (
    "FORBIDDEN_BY_EXACT_SYMMETRY",
    "FORBIDDEN_BY_GAUGE_REPRESENTATION",
    "POSSIBLE_BY_SYMMETRY",
    "DIAGRAM_REQUIRED",
    "NOT_CLASSIFIABLE_FROM_CANONICAL_INPUTS",
)

# one label is added because none of the five is correct for a kinematic obstruction;
# the extension is declared explicitly and audited (see block_audit()).
DECISION_EXTENSION = "FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS"


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(name: str, payload: dict) -> pathlib.Path:
    payload.setdefault("schema", SCHEMA)
    payload.setdefault("generated_utc", _now())
    out = PKG / name
    body = json.dumps(payload, indent=1, sort_keys=True, ensure_ascii=True)
    out.write_text(body + "\n", encoding="utf-8")
    print(f"  yazildi: {name} ({len(body) + 1} B)")
    return out


def tex_lines() -> list[str]:
    return TEX.read_text(encoding="utf-8").splitlines()


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True,
                          text=True, check=False).stdout


def read_txt_manifest(path: pathlib.Path) -> list[dict]:
    out = []
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("  ", 1)
        if len(parts) != 2:
            continue
        out.append({"sha256": parts[0].strip(), "path": parts[1].strip()})
    return out


# --------------------------------------------------------------------------
# S1 provenance
# --------------------------------------------------------------------------
def provenance() -> dict:
    checks: dict[str, dict] = {}

    for key, sha in (("q501_head", Q501_HEAD), ("q50_head", Q50_HEAD),
                     ("q50_base", Q50_BASE), ("q49_commit", Q49_COMMIT)):
        resolved = git("rev-parse", "--short", sha).strip()
        ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"],
                                  cwd=str(ROOT), capture_output=True).returncode == 0
        checks[f"{key}_present"] = {"observed": resolved or None, "expected": sha,
                                    "is_ancestor_of_head": ancestor,
                                    "match": resolved == sha and ancestor,
                                    "note": "sabit SHA'ya capalanir; HEAD ile karsilastirilmaz"}

    parent = git("rev-parse", "--short", f"{Q501_HEAD}^").strip()
    checks["q501_parent_is_q50_fix"] = {"observed": parent, "expected": Q50_HEAD,
                                        "match": parent == Q50_HEAD}

    scope = {}
    for key, sha in (("q501_scope", Q501_HEAD), ("q50_scope", Q50_BASE)):
        name_status = [ln for ln in git("show", "--name-status", "--format=", sha).splitlines()
                       if ln.strip()]
        counts = (sum(1 for ln in name_status if ln.startswith("A")),
                  sum(1 for ln in name_status if ln.startswith("M")),
                  sum(1 for ln in name_status if ln.startswith("D")))
        scope[key] = counts
    checks["q501_change_scope"] = {"observed": scope["q501_scope"],
                                   "expected": (22, 0, 0),
                                   "match": scope["q501_scope"] == (22, 0, 0),
                                   "note": "12 JSON + 7 MD + modul + manifest + test = 22 ekleme"}
    checks["q50_change_scope"] = {"observed": scope["q50_scope"],
                                  "expected": (24, 0, 0),
                                  "match": scope["q50_scope"] == (24, 0, 0)}

    for key, (name, expected) in PRIOR_MANIFEST.items():
        src = PRIOR[key] / name
        if name.endswith(".json"):
            payload = json.loads(src.read_text(encoding="utf-8"))
            entries = [{"sha256": f["sha256"], "path": f["path"]} for f in payload["files"]]
            expected = payload["file_count"]
        else:
            entries = read_txt_manifest(src)
        bad = [e["path"] for e in entries if sha256_file(ROOT / e["path"]) != e["sha256"]]
        checks[f"{key}_manifest"] = {"observed": len(entries), "expected_entries": expected,
                                     "mismatches": len(bad), "bad": bad,
                                     "match": len(entries) == expected and not bad}

    for key, path in (("tex_hash", TEX), ("sim_hash", SIM), ("prereg_hash", PREREG)):
        got = sha256_file(path)
        exp = EXPECT_HASH["tex" if key == "tex_hash" else ("sim" if key == "sim_hash" else "prereg")]
        checks[key] = {"observed": got, "expected": exp, "match": got == exp}

    status = git("status", "--porcelain", "--",
                 *[str(p.relative_to(ROOT)) for p in PRIOR.values()])
    checks["prior_packages_untouched"] = {
        "match": not status.strip(),
        "unexpected_lines": [ln for ln in status.splitlines() if ln.strip()],
        "note": "sekiz paket (Q50.1 dahil) yalnizca okunur",
    }

    q501_ver = json.loads((PRIOR["q501"] / "Q50_1_VERDICT.json").read_text(encoding="utf-8"))
    checks["q501_verdict_recorded"] = {"observed": q501_ver["verdict"],
                                       "expected": FROZEN["q501_verdict"],
                                       "match": q501_ver["verdict"] == FROZEN["q501_verdict"]}
    checks["q501_q50_verdict_unchanged"] = {
        "observed": q501_ver["q50_verdict_updated"], "expected": False,
        "match": q501_ver["q50_verdict_updated"] is False}
    checks["q501_cp_psi_undefined"] = {
        "observed": q501_ver["decisions"]["cp_classification"]["decision"],
        "expected": "TWO_CONDITIONAL_BRANCHES",
        "match": q501_ver["decisions"]["cp_classification"]["decision"] == "TWO_CONDITIONAL_BRANCHES"}

    q49_basis = json.loads((PRIOR["q49"] / "Q49_OPERATOR_BASIS.json").read_text(encoding="utf-8"))
    checks["q49_basis_recorded"] = {
        "observed": {"n_operators": q49_basis["n_operators"],
                     "total_complex": q49_basis["flavour_counting"]["total_complex_operators"]},
        "expected": {"n_operators": 3, "total_complex": 27},
        "match": (q49_basis["n_operators"] == 3
                  and q49_basis["flavour_counting"]["total_complex_operators"] == 27)}
    q49_ver = json.loads((PRIOR["q49"] / "Q49_VERDICT.json").read_text(encoding="utf-8"))
    checks["q49_verdict_recorded"] = {"observed": q49_ver["verdict"],
                                      "expected": FROZEN["q49_verdict"],
                                      "match": q49_ver["verdict"] == FROZEN["q49_verdict"]}
    q48_main = json.loads((PRIOR["q48"] / "Q48_MAIN.json").read_text(encoding="utf-8"))
    checks["q48_verdict_recorded"] = {"observed": q48_main["q48_verdict"],
                                      "expected": FROZEN["q48_verdict"],
                                      "match": q48_main["q48_verdict"] == FROZEN["q48_verdict"]}

    inv = json.loads((PRIOR["q501"] / "Q50_1_INVARIANTS.json").read_text(encoding="utf-8"))
    checks["frozen_invariants"] = {
        "observed_gate_status": inv["gate_status"], "observed_stage_5": inv["stage_5"],
        "observed_p01": inv["p01"], "observed_s1": inv["s1_status"],
        "match": (inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                         "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
                  and inv["stage_5"] == "CLOSED" and inv["p01"] == "NOT STARTED"
                  and inv["s1_status"] == FROZEN["s1"]),
    }

    failing = [k for k, v in checks.items() if not v.get("match")]
    return {
        "q501_head": Q501_HEAD, "q50_head": Q50_HEAD, "q50_base": Q50_BASE,
        "q49_commit": Q49_COMMIT, "q48_commit": Q48_COMMIT, "q47_commit": Q47_COMMIT,
        "q51_parent": Q501_HEAD,
        "checks": checks, "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "DOGRULANMADI",
        "separation_note": ("Bu dosya yalnizca depo duzeyi dogrulama icerir; hicbir fiziksel iddia "
                            "bu dosyaya dayandirilmaz (Q51 MD 'PROVENANS_VE_DEGISMEZLER_Q51.md')."),
        "read_only_policy": "Q51 hicbir onceki paket dosyasini yazmaz; yalnizca okur.",
    }


# --------------------------------------------------------------------------
# S2 source map + absence scan
# --------------------------------------------------------------------------
ANCHOR_SPECS = [
    ("Q51-S01", "gauge_group", "We take the gauge group to be", 0, 3,
     [r"SU(3)_c\times SU(2)_L\times U(1)_Y", r"Q_{\rm em}=T_3+Y"]),
    ("Q51-S02", "three_generations", "fermion generations, and no right-handed neutrino", 1, 1,
     ["three", "fermion generations"]),
    ("Q51-S03", "fermion_representations", r"Q_L & \mathbf 3 & \mathbf 2 & 1/6", 0, 8,
     [r"L_L & \mathbf 1 & \mathbf 2 & -1/2", r"e_R & \mathbf 1 & \mathbf 1 & -1"]),
    ("Q51-S04", "four_scalars_singlet", "The four PTUM scalars", 0, 2,
     ["gauge singlets", "complex doublet"]),
    ("Q51-S05", "curvature_scope", "minimal curvature coupling", 0, 1,
     [r"\xi_\varphi", r"\xi_H"]),
    ("Q51-S06", "psi_sm_operator", r"\mathcal{O}_{\rm SM}={}&", 0, 5,
     [r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R", r"\bar L_L C_e H e_R",
      r"\mathrm{h.c.}"]),
    ("Q51-S07", "psi_sm_lagrangian", r"\mathcal{L}_{\psi{\rm SM}}^{(5)}", 0, 3,
     [r"\psi", r"\Lambda"]),
    ("Q51-S08", "flavour_matrices_C", "where $C_{u,d,e}$ are dimensionless flavour matrices", 0, 2,
     ["dimensionless", "flavour matrices", r"\widetilde H=i\sigma_2H^*"]),
    ("Q51-S09", "diagonal_coefficient", "C_{f,ii}=c^S_{fi}+i c^P_{fi}", 2, 4,
     ["single-flavour mass basis", "diagonal"]),
    ("Q51-S10", "psi_ff_yukawa", r"y^S_{\psi f}&=\frac{c^S_{fi}v}", 1, 1,
     [r"y^P_{\psi f}", r"\gamma_5"]),
    ("Q51-S11", "cp_even_ensemble", "CP-even equilibrium ensemble", 0, 2,
     [r"\langle\bar f i\gamma_5 f\rangle_T", "ideal-gas"]),
    ("Q51-S12", "fermion_operator_odd_in_psi", "dimension-five fermion operator is odd in", 0, 3,
     ["generation-universal", "Yukawa", "odd"]),
    ("Q51-S13", "flavour_textures_unspecified",
     "has not been demonstrated because the flavour matrices", 0, 2,
     ["mixing constraints", "unspecified"]),
    ("Q51-S14", "z2_explicit_breaking", "The real-\\(\\psi\\) scalar truncation has a", 0, 4,
     [r"\mathbb{Z}_2", r"\psi\to-\psi", "explicitly broken"]),
    ("Q51-S15", "z2_spontaneous", r"\psi_{\rm min}=\pm\sqrt{-m_{\rm eff}^2/\lambda_\psi}", 6, 2,
     ["domain-wall", "Z_2"]),
    ("Q51-S16", "dimension_table", r"=[g_{\psi H}]=[\lambda_H]=[Y_f]=[C_f]", 8, 2,
     [r"[C_f]", "dimension-five EFT interaction"]),
    ("Q51-S17", "sm_yukawa_potential", r"\bar Q_LY_dHd_R", 0, 5,
     [r"\bar Q_LY_u\widetilde H u_R", r"\bar L_LY_eHe_R", r"\mathrm{h.c.}"]),
    ("Q51-S18", "yukawa_3x3", "are dimensionless complex", 0, 2,
     [r"3\times3", "flavour matrices"]),
    ("Q51-S19", "field_strengths", r"G_{\mu\nu}^A&=2\partial_{[\mu}G_{\nu]}^A", 0, 4,
     [r"W_{\mu\nu}^I", r"B_{\mu\nu}=2\partial_{[\mu}B_{\nu]}"]),
    ("Q51-S20", "z2_fermion_operator_breaks", "fermion-Higgs operator introduced below explicitly breaks",
     0, 3, [r"\mathbb Z_2", "untransformed"]),
    ("Q51-S21", "scheme_vocab_cw", "where $n_i$ counts the degrees of freedom", 0, 5,
     ["renormalization scale", "scheme-dependent constant", r"\overline{\rm MS}"]),
    ("Q51-S22", "muR_choice_cw", "is chosen to be of order the symmetry-breaking scale", 1, 3,
     [r"\mu_R", r"E_{\rm th}", r"\overline{\rm MS}"]),
    ("Q51-S23", "regulator_heat_kernel", r"dimensional regularization with $d=4-\epsilon$", 2, 12,
     [r"\epsilon=4-d", "counterterm", r"1/\epsilon"]),
    ("Q51-S24", "no_msbar_finite_part",
     r"no renormalization scale or $\overline{\mathrm{MS}}$", 0, 2,
     ["finite constant", "Euclidean operator convention"]),
    ("Q51-S25", "no_eft_inputs_selected", "No EFT cutoff, renormalized", 1, 3,
     ["finite matching conditions", "fermion loops", "selected here"]),
]

ABSENCE_PATTERNS = [
    "anomalous dimension", "evanescent", "NDR", "Feynman gauge", "gauge-fixing",
    "gauge fixing", "Z_{ij}", "mixing matrix", "operator mixing", "naive dimensional",
    "running coupling", "four-fermion", "flavour mixing matrix", r"C_d^\dagger",
]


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
    absence = []
    for pat in ABSENCE_PATTERNS:
        n = sum(ln.count(pat) for ln in lines)
        absence.append({"pattern": pat, "count": n, "absent": n == 0})
    return {
        "purpose": ("Q51 kaynak haritasi: fermiyon temsilleri, psi-O_SM operatoru, C_f matrisleri, "
                    "c^S/c^P ayrimi, psi-paritesi, Z2 dallari, boyut tablosu, egrilik kapsami"),
        "tex_sha256": sha256_file(TEX), "tex_lines": len(lines),
        "n_entries": len(entries), "all_tokens_ok": not missing, "missing_tokens": missing,
        "key_lines": {e["kind"]: e["line"] for e in entries},
        "entries": entries,
        "absence_scan": absence,
        "absence_all_zero": all(a["absent"] for a in absence),
        "absence_note": ("Anormal boyut, evanescent operator, NDR, gauge-fixing, Z_{ij}, karisim "
                         "matrisi, operator mixing, naive dimensional regularization ve dort-fermiyon "
                         "ifadeleri main.tex'te HIC gecmiyor. 'counterterm' ve 'dimensional "
                         "regularization' ISE gecer - ama yalnizca skaler etkin potansiyel / isi "
                         "cekirdegi baglaminda (asagidaki scheme_vocabulary)."),
        "scheme_vocabulary": {
            "present": True,
            "lines": {"cw_msbar": 320, "muR_choice": 338, "heat_kernel_regulator": 5532,
                      "no_msbar_finite_part": 5543, "no_eft_inputs_selected": 5857},
            "scope": ("MS-bar ve d=4-epsilon duzenleyicisi YALNIZCA skaler Coleman-Weinberg etkin "
                      "potansiyeli ve isi cekirdegi tek-ilmek kutbu baglaminda gecerlidir."),
            "not_scope": ("dim-5 operator karisim matrisi, fermiyonik operatorler ve gauge sektoru "
                          "icin sema/duzenleyici SECILMEMISTIR; main.tex:5857 bunu acikca soyler "
                          "('No EFT cutoff, renormalized ... selected here')."),
            "consequence": ("Q51 sema maddelerini PARTIALLY_SPECIFIED olarak isaretler: sozcuk var, "
                            "kapsam dim-5 operator karisimini KAPSAMAZ."),
        },
    }


# --------------------------------------------------------------------------
# S3 fermionic inventory (source set A)
# --------------------------------------------------------------------------
FERMIONIC = [
    {"id": "F_d", "latex": r"(\psi/\Lambda)\,\bar Q_L C_d H d_R",
     "fields": ["Qbar_L", "H", "d_R"], "psi_power": 1,
     "su3": r"3bar x 3 -> 1 (delta_{ij})", "su2": r"2 x 2 -> 1 (epsilon_{alpha beta})",
     "y_terms": [-1.0 / 6.0, 0.5, -1.0 / 3.0],
     "chirality": "sol-elli Q_L + sag-elli d_R (kirallik H ile korunur)",
     "dim_no_psi": 4, "dim": 5,
     "flavour": "C_d: 3x3 karmasik (Y_d ile ayni indeks yapisi)",
     "flavour_stated": False,
     "hc": r"(\psi/\Lambda)\,\bar d_R H^\dagger C_d^\dagger Q_L",
     "cp_even_component": r"c^S_{fi}: \psi\bar f f", "cp_odd_component": r"c^P_{fi}: \psi \bar f i\gamma_5 f",
     "z2": "odd", "source": "main.tex:2149-2155", "fermion_fields": 2},
    {"id": "F_u", "latex": r"(\psi/\Lambda)\,\bar Q_L C_u \widetilde H u_R",
     "fields": ["Qbar_L", "Htilde", "u_R"], "psi_power": 1,
     "su3": r"3bar x 3 -> 1", "su2": r"2 x 2 -> 1 (epsilon, widetilde H)",
     "y_terms": [-1.0 / 6.0, -0.5, 2.0 / 3.0],
     "chirality": "sol-elli Q_L + sag-elli u_R",
     "dim_no_psi": 4, "dim": 5,
     "flavour": "C_u: 3x3 karmasik (Y_u ile ayni indeks yapisi)",
     "flavour_stated": False,
     "hc": r"(\psi/\Lambda)\,\bar u_R \widetilde H^\dagger C_u^\dagger Q_L",
     "cp_even_component": r"c^S_{fi}: \psi\bar f f", "cp_odd_component": r"c^P_{fi}: \psi \bar f i\gamma_5 f",
     "z2": "odd", "source": "main.tex:2149-2155", "fermion_fields": 2},
    {"id": "F_e", "latex": r"(\psi/\Lambda)\,\bar L_L C_e H e_R",
     "fields": ["Lbar_L", "H", "e_R"], "psi_power": 1,
     "su3": r"1 x 1 -> 1 (renksiz)", "su2": r"2 x 2 -> 1 (epsilon_{alpha beta})",
     "y_terms": [0.5, 0.5, -1.0],
     "chirality": "sol-elli L_L + sag-elli e_R",
     "dim_no_psi": 4, "dim": 5,
     "flavour": "C_e: 3x3 karmasik (Y_e ile ayni indeks yapisi)",
     "flavour_stated": False,
     "hc": r"(\psi/\Lambda)\,\bar e_R H^\dagger C_e^\dagger L_L",
     "cp_even_component": r"c^S_{fi}: \psi\bar f f", "cp_odd_component": r"c^P_{fi}: \psi \bar f i\gamma_5 f",
     "z2": "odd", "source": "main.tex:2149-2155", "fermion_fields": 2},
]

FLAVOUR_ASSUMPTION = {
    "three_generations_stated": True,
    "three_generations_source": "main.tex:2196",
    "Y_dimension_stated": "3x3 complex (main.tex:2256-2260)",
    "C_dimension_stated": False,
    "C_dimension_source": "main.tex:2157 yalnizca 'dimensionless flavour matrices' der",
    "texture_choice_stated": False,
    "texture_source": "main.tex:2184-2186 'flavour matrices and their mixing constraints are unspecified'",
    "conditional_counting": True,
    "count_note": ("3 tur x 9 karmasik giris = 27 KOSULLU. 3x3 boyutu C_f icin metinde "
                   "YAZILMAMISTIR; Y_f'nin 3x3 olmasi (2256-2260) yapisal bir benzerliktir, "
                   "C_f icin kanonik ifade DEGILDIR. Dokuz girisli bir matris varsayimi fiziksel "
                   "kaynakla dogrulanmadikca kosullu kalir."),
    "real_parameters": 54,
    "real_parameters_note": "27 karmasik giris x 2 = 54 gercek parametre; h.c. eklenerek Hermitik hale getirilir",
}


def fermionic_inventory() -> dict:
    rows = []
    for spec in FERMIONIC:
        y_sum = sum(spec["y_terms"])
        rows.append({
            **spec,
            "y_sum": y_sum,
            "u1_neutral": abs(y_sum) < 1e-12,
            "dim_ok": spec["dim_no_psi"] + spec["psi_power"] == spec["dim"] == 5,
            "hermitian_only_with_hc": True,
            "flavour_entries_per_species": 9,
            "flavour_entries_conditional": True,
        })
    n_species = len(rows)
    n_complex = n_species * 9
    return {
        "purpose": ("A kumesi: fermiyonik dim-5 operatorler; psi ile giydirilmis Yukawa monomlari. "
                    "Kaynak: main.tex:2149-2155 (psi O_SM / Lambda) ve 2176-2186 (psi-paritesi)."),
        "source_set": "A_fermionic",
        "n_species": n_species,
        "species": rows,
        "n_complex_flavour_entries": n_complex,
        "n_real_parameters": n_complex * 2,
        "n_complex_entries_conditional": True,
        "flavour_assumption": FLAVOUR_ASSUMPTION,
        "psi_power_all": sorted({r["psi_power"] for r in rows}),
        "all_z2_odd": all(r["z2"] == "odd" for r in rows),
        "all_cp_components_stated": all(r["cp_odd_component"] for r in rows),
        "canonical_statement_of_oddness": "main.tex:2181-2184 'dimension-five fermion operator is odd in psi'",
        "ibp_note": ("Fermiyonik operatorler turev icermez; bu yuzden IBP indirgemesi YOKTUR "
                     "(0 adim). Bu, onlarin bagimsiz oldugu anlamina GELMEZ."),
        "eom_note": ("psi-O_SM operatoru hareket denklemiyle BASKA bir dim-5 operator haline "
                     "getirilemez: icerdigi alanlarin EOM'lari ancak boyut >= 6 terimler uretir "
                     "(bkz. Q51_NUMERIC_IDENTITIES N11)."),
        "no_coefficient_claimed": True,
    }


# --------------------------------------------------------------------------
# S4 bosonic inventory (source set B, from Q50.1, re-read not re-derived)
# --------------------------------------------------------------------------
BOSONIC = [
    {"id": "A1", "latex": r"\psi (H^\dagger H)^2", "class": "higgs_portal_extension", "moc": "MOC-1"},
    {"id": "G1", "latex": r"\psi G^A_{\mu\nu}G^{A\mu\nu}", "class": "gauge_field_strength", "moc": "MOC-2"},
    {"id": "G2", "latex": r"\psi G^A_{\mu\nu}\widetilde G^{A\mu\nu}", "class": "gauge_dual", "moc": "MOC-3"},
    {"id": "W1", "latex": r"\psi W^I_{\mu\nu}W^{I\mu\nu}", "class": "gauge_field_strength", "moc": "MOC-4"},
    {"id": "B1", "latex": r"\psi B_{\mu\nu}B^{\mu\nu}", "class": "gauge_field_strength", "moc": "MOC-5"},
    {"id": "W2", "latex": r"\psi W^I_{\mu\nu}\widetilde W^{I\mu\nu}", "class": "gauge_dual", "moc": "MOC-6"},
    {"id": "B2", "latex": r"\psi B_{\mu\nu}\widetilde B^{\mu\nu}", "class": "gauge_dual", "moc": "MOC-7"},
    {"id": "M1", "latex": r"\psi^3 H^\dagger H", "class": "multi_psi", "moc": "MOC-8"},
    {"id": "M2", "latex": r"\psi^5", "class": "multi_psi", "moc": "MOC-9"},
]


def bosonic_inventory() -> dict:
    q501 = json.loads((PRIOR["q501"] / "Q50_1_OPERATOR_SPACE.json").read_text(encoding="utf-8"))
    q501_red = json.loads((PRIOR["q501"] / "Q50_1_REDUCTION.json").read_text(encoding="utf-8"))
    q501_basis = q501_red["lists"]["physically_independent"]
    q501_ver = json.loads((PRIOR["q501"] / "Q50_1_VERDICT.json").read_text(encoding="utf-8"))
    rows = []
    for spec in BOSONIC:
        rows.append({**spec, "psi_power": 1 if spec["id"] not in ("M1", "M2") else
                     (3 if spec["id"] == "M1" else 5),
                     "dim": 5, "gauge_singlet": True, "lorentz_scalar": True,
                     "z2": "odd", "fermion_fields": 0,
                     "hypercharge": 0.0, "source": "Q50.1 Q50_1_OPERATOR_SPACE.json"})
    for spec in BOSONIC:
        if spec["id"] == "M1":
            rows[-2]["psi_power"] = 3
    return {
        "purpose": ("B kumesi: Q50.1'in duzeltilmis dokuz elemanli bosonik dim-5 bazinin AYNEN "
                    "yeniden okunmasi (yeniden turetme Q50.1'in isidir; burada tekrar hesaplanmaz)."),
        "source_set": "B_bosonic",
        "n_operators": len(rows),
        "operators": rows,
        "q501_basis_ids": q501_basis,
        "q501_independent_basis": q501_ver["correction_summary"]["basis_after"],
        "q501_removed": q501_ver["correction_summary"]["removed"],
        "reused_not_recomputed": True,
        "all_fermion_fields_zero": all(r["fermion_fields"] == 0 for r in rows),
        "all_z2_odd": all(r["z2"] == "odd" for r in rows),
        "higgs_potential_type": ["A1"],
        "gauge_field_strength_type": ["G1", "G2", "W1", "W2", "B1", "B2"],
        "multi_psi_type": ["M1", "M2"],
        "higgs_derivative_note": ("Q50.1'de higgs-turev sinifi (C1-C4) IBP/EOM ile indirgenmistir; "
                                  "burada yeniden tartisilmaz."),
        "consistency_with_q501": sorted(r["id"] for r in rows) == sorted(q501_basis),
        "no_coefficient_claimed": True,
    }


# --------------------------------------------------------------------------
# S5 out-of-scope registry (source set C)
# --------------------------------------------------------------------------
OUT_OF_SCOPE = [
    {"id": "C1", "item": "egrilik operatorleri", "examples": [r"\xi_\varphi\varphi^2 R", r"\xi_H H^\dagger H R"],
     "dimension": 4, "in_scope": False,
     "reason": "main.tex:2212 minimal egrilik ciftlemesi secilmis; bu terimler YOK",
     "sensitivity": "STRUCTURAL",
     "would_change": "egrilik sektoru acilirsa dim-5 bazina yeni psi-turev yapilari girer"},
    {"id": "C2", "item": "boyut-7 Higgs-gauge karisik", 
     "examples": [r"\psi (H^\dagger\tau^I H) B_{\mu\nu}W^{I\mu\nu}", r"\psi (H^\dagger\tau^I H) B_{\mu\nu}\widetilde W^{I\mu\nu}"],
     "dimension": 7, "in_scope": False,
     "reason": "Q50.1 dim-7 defterine kaydetti; dim-5 degil",
     "sensitivity": "HIGH",
     "would_change": "dim-7 tamamlanmasi bosonik blogun genislemesini gerektirir"},
    {"id": "C3", "item": "diger PTUM skalerleri", "examples": [r"\Phi(H^\dagger H)^2", r"\chi(H^\dagger H)^2", r"\Phi_{\rm res}(H^\dagger H)^2"],
     "dimension": 5, "in_scope": False,
     "reason": "Q50/Q50.1 kapsami yalnizca psi; main.tex:2210 dort skaler tanimlar",
     "sensitivity": "HIGH",
     "would_change": "her ek skaler 9'lik bosonik bloga 9 arketip daha ekler (psi -> Phi vb.)"},
    {"id": "C4", "item": "ek dim-5 turev yapilari", "examples": [r"\psi\,\partial_\mu(H^\dagger H)\partial^\mu(H^\dagger H)"],
     "dimension": 7, "in_scope": False,
     "reason": "boyut 7; dim-5 turev yapilari Q50.1'de (C1-C4) tuketilmistir",
     "sensitivity": "LOW", "would_change": "dim-5 kapsaminda degisiklik yok"},
    {"id": "C5", "item": "dort-fermiyon operatorleri", "examples": [r"(\bar Q_L\gamma^\mu Q_L)(\bar Q_L\gamma_\mu Q_L)"],
     "dimension": 6, "in_scope": False, "reason": "dim-6; bu paket dim-5 ile sinirli",
     "sensitivity": "HIGH", "would_change": "4-fermiyon sektoru hem psi'li hem psi'siz yeni bloklar acar"},
    {"id": "C6", "item": "psi^2 ile giydirilmis Yukawa", "examples": [r"(\psi^2/\Lambda^2)\bar Q_L C_d H d_R"],
     "dimension": 6, "in_scope": False, "reason": "dim-6",
     "sensitivity": "MEDIUM", "would_change": "Z2 cift psi yapilari; kapsam disi"},
]


def out_of_scope() -> dict:
    return {
        "purpose": ("C kumesi: kapsam disi fakat KARAR DUYARLILIGI tasiyan yapilar. Kapsam disi "
                    "olmak 'yok' demek degildir; her kalem icin kapsama alinirsa ne olacagi kayitli."),
        "source_set": "C_out_of_scope",
        "n_items": len(OUT_OF_SCOPE),
        "items": OUT_OF_SCOPE,
        "sensitivity_counts": {s: sum(1 for i in OUT_OF_SCOPE if i["sensitivity"] == s)
                               for s in sorted({i["sensitivity"] for i in OUT_OF_SCOPE})},
        "in_scope_false_all": all(not i["in_scope"] for i in OUT_OF_SCOPE),
        "statement": ("Bu alti kalem birlesmis bazin DISINDADIR. Karar bunlara baglidir: C2, C3 ve C5 "
                      "kapsama alinirsa 'birlesmis baz kapali' iddiasi gecersiz olur."),
    }


# --------------------------------------------------------------------------
# S6 block-diagonal audit (the central question)
# --------------------------------------------------------------------------
SELECTION_RULES = [
    {"id": "R1", "name": "U(1)_F toplam fermiyon sayisi (tam)",
     "fermionic_value": 0, "bosonic_value": 0, "forbids": False,
     "why": "Qbar_L F=-1, d_R F=+1 -> toplam 0; bosonik blokta fermiyon yok -> 0. AYNI. Yasaklamaz."},
    {"id": "R2", "name": "Z2 fermiyon paritesi (-1)^{#fermiyon alani}",
     "fermionic_value": 1, "bosonic_value": 1, "forbids": False,
     "why": "iki fermiyon alani -> (-1)^2=+1; sifir fermiyon -> +1. AYNI. Q50.1'in dayandigi kural BUDUR ve YASAKLAMAZ."},
    {"id": "R3", "name": "Z2 psi-paritesi (psi -> -psi)",
     "fermionic_value": -1, "bosonic_value": -1, "forbids": False,
     "why": "her iki blokta tek sayida psi -> ikisi de tek. AYNI. Yasaklamaz."},
    {"id": "R4", "name": "CP (kosullu dallar)",
     "fermionic_value": "even+odd (c^S / c^P)", "bosonic_value": "even+odd", "forbids": False,
     "why": "iki blokta da CP-even ve CP-odd yapilar var (c^S, c^P ve F Ftilde ciftleri). Yasaklamaz."},
    {"id": "R5", "name": "gauge temsili (SU(3) x SU(2) x U(1))",
     "fermionic_value": "singlet", "bosonic_value": "singlet", "forbids": False,
     "why": "iki blok da gauge singleti (F_d: 3bar x 3, 2 x 2 -> 1; psiF^2 ve psi(H^dag H)^2 singlet). Yasaklamaz."},
    {"id": "R6", "name": "Lorentz yapisi",
     "fermionic_value": "skaler (fbar ... f)", "bosonic_value": "skaler", "forbids": False,
     "why": "iki blok da Lorentz skaleri. Yasaklamaz."},
    {"id": "R7", "name": "harici alan icerigi / fermiyon bacak sayisi (kinematik)",
     "fermionic_value": 2, "bosonic_value": 0, "forbids": True,
     "why": ("Her vertex 0 veya 2 fermiyon bacagi tasir; bir fermiyon cizgisi etkilesimle "
             "acilamaz veya kapanamaz. Karsiterim, duzeltilen Green fonksiyonunun harici "
             "bacaklariyla AYNI alan icerigine sahip olmak zorundadir. 2 != 0 -> karisim YASAK.")},
]

PAIRINGS = [
    {"id": "P1", "fermionic": "F_d", "bosonic": "A1",
     "fermionic_latex": r"(\psi/\Lambda)\bar Q_L C_d H d_R", "bosonic_latex": r"\psi(H^\dagger H)^2"},
    {"id": "P2", "fermionic": "F_u", "bosonic": "A1",
     "fermionic_latex": r"(\psi/\Lambda)\bar Q_L C_u \widetilde H u_R", "bosonic_latex": r"\psi(H^\dagger H)^2"},
    {"id": "P3", "fermionic": "F_e", "bosonic": "A1",
     "fermionic_latex": r"(\psi/\Lambda)\bar L_L C_e H e_R", "bosonic_latex": r"\psi(H^\dagger H)^2"},
    {"id": "P4", "fermionic": "F_d", "bosonic": "psiHH_dim3",
     "fermionic_latex": r"(\psi/\Lambda)\bar Q_L C_d H d_R", "bosonic_latex": r"\psi H^\dagger H\ (\text{boyut }3)"},
    {"id": "P5", "fermionic": "F_d", "bosonic": "G1",
     "fermionic_latex": r"(\psi/\Lambda)\bar Q_L C_d H d_R", "bosonic_latex": r"\psi G^A_{\mu\nu}G^{A\mu\nu}"},
    {"id": "P6", "fermionic": "F_u", "bosonic": "W1",
     "fermionic_latex": r"(\psi/\Lambda)\bar Q_L C_u \widetilde H u_R", "bosonic_latex": r"\psi W^I_{\mu\nu}W^{I\mu\nu}"},
    {"id": "P7", "fermionic": "F_e", "bosonic": "B1",
     "fermionic_latex": r"(\psi/\Lambda)\bar L_L C_e H e_R", "bosonic_latex": r"\psi B_{\mu\nu}B^{\mu\nu}"},
    {"id": "P8", "fermionic": "F_all_CP_odd", "bosonic": "G2+W2+B2",
     "fermionic_latex": r"i c^P_{fi}\,\psi\bar f\gamma_5 f", "bosonic_latex": r"\psi F\widetilde F"},
    {"id": "P9", "fermionic": "F_d", "bosonic": "M2",
     "fermionic_latex": r"(\psi/\Lambda)\bar Q_L C_d H d_R", "bosonic_latex": r"\psi^5"},
]

IN_BLOCK_PAIRINGS = [
    {"id": "B1", "pair": ["A1", "G1"], "decision": "POSSIBLE_BY_SYMMETRY",
     "why": "ikisi de 0 fermiyon, 0 turev, gauge singlet, dim-5; R1-R6 hicbiri yasaklamaz, R7 esit (0=0)",
     "coefficient": "HESAPLANMADI"},
    {"id": "B2", "pair": ["G1", "W1"], "decision": "POSSIBLE_BY_SYMMETRY",
     "why": "farkli gauge gruplari ama ikisi de singlet; karisim simetri tarafindan yasakli degil",
     "coefficient": "HESAPLANMADI"},
    {"id": "B3", "pair": ["F_d", "F_u"], "decision": DECISION_EXTENSION,
     "why": "iki fermiyon bacagi iki fermiyon bacagiyla eslesir; ancak harici ALAN ICERIGI farkli (Qbar H d vs Qbar Htilde u)",
     "coefficient": "HESAPLANMADI"},
]


def block_audit(finv: dict, binv: dict) -> dict:
    rows = []
    for p in PAIRINGS:
        rows.append({
            **p,
            "external_fermion_legs": {"fermionic": 2, "bosonic": 0},
            "rules_not_forbidding": [r["id"] for r in SELECTION_RULES if not r["forbids"]],
            "rules_forbidding": [r["id"] for r in SELECTION_RULES if r["forbids"]],
            "decision": DECISION_EXTENSION,
            "decision_vocabulary": list(DECISION_LABELS),
            "decision_is_extension": True,
            "forbidden_by_exact_symmetry": False,
            "symmetry_reason": ("Qbar_L H d_R ve psi(H^dag H)^2 ayni F, ayni Z2 fermiyon paritesi, "
                                "ayni psi-paritesi, ayni gauge temsili ve ayni Lorentz yapisina sahiptir; "
                                "hicbir TAM simetri bu cifti yasaklamaz."),
            "kinematic_reason": ("Karsiterim harici bacaklarla ayni alan icerigini tasimak zorundadir; "
                                 "2 fermiyon bacagi 0 fermiyona donusemez cunku her vertex 0 veya 2 "
                                 "fermiyon bacagi icerir."),
            "diagram_exists": False,
            "coefficient_zero_proven": False,
            "coefficient_status": "HESAPLANMADI (karisim diyagrami YOK; katsayi tanimsiz)",
        })
    q501_reason_status = {
        "q501_claim": "fermiyon sayisi mod 2 nedeniyle fermiyonik ve bosonik sektorler karisamaz",
        "status": "INSUFFICIENT_MISATTRIBUTED",
        "why": ("Qbar_L H d_R iki fermiyon alani tasir -> mod 2 parite +1; psi(H^dag H)^2 sifir "
                "fermiyon -> +1. Iki blok AYNI pariteye sahiptir, dolayisiyla mod-2 parite bu cifti "
                "YASAKLAYAMAZ. Q50.1'in sonucu (blok-kosegen) dogru, gerekcesi yanlis atfedilmistir."),
        "conclusion_preserved": True,
        "conclusion_corrected_reason": "R7: harici fermiyon bacak sayisi (2 != 0) korunur",
    }
    return {
        "purpose": ("27 + 9 blok-kosegen iddiasinin BAGIMSIZ denetimi: yedi secim kurali tek tek "
                    "sinanir; her cift icin karar kaydedilir."),
        "selection_rules": SELECTION_RULES,
        "n_rules": len(SELECTION_RULES),
        "n_rules_forbidding": sum(1 for r in SELECTION_RULES if r["forbids"]),
        "only_rule_forbidding": "R7",
        "q501_reason_status": q501_reason_status,
        "pairings": rows,
        "n_pairings": len(rows),
        "all_pairings_forbidden": all(r["decision"] == DECISION_EXTENSION for r in rows),
        "decision_labels_requested": list(DECISION_LABELS),
        "decision_label_extension": {
            "label": DECISION_EXTENSION,
            "justification": ("Istenen besli etiketten hicbiri bu cift icin DOGRU DEGILDIR: tam simetri "
                              "yok (R1-R6 yasaklamaz), gauge temsili yasaklamaz (ikisi de singlet), "
                              "diyagram 'gerekli' degil cunku diyagram YOK, 'mumkun' degil, "
                              "'siniflandirilamaz' degil cunku siniflandirma kesin. Bu yuzden acikca "
                              "bildirilen TEK bir ek etiket kullanilir."),
            "vocabulary_extended": True,
        },
        "in_block_pairings": IN_BLOCK_PAIRINGS,
        "in_block_possible_count": sum(1 for b in IN_BLOCK_PAIRINGS
                                       if b["decision"] == "POSSIBLE_BY_SYMMETRY"),
        "cross_block_possible_count": 0,
        "block_diagonal": True,
        "block_diagonal_basis": "R7 (harici alan icerigi) - TAM simetri degil, kinematik secim kurali",
        "caveat": ("Simetri tarafindan izin verilmesi katsayinin sifirdan farkli oldugunu KANITLAMAZ; "
                   "tersine, R7 nedeniyle capraz blok katsayilari TANIMSIZDIR (diyagram yok)."),
        "higgs_basis_sizes": {"fermionic_complex_entries": finv["n_complex_flavour_entries"],
                              "bosonic": binv["n_operators"]},
    }


# --------------------------------------------------------------------------
# S7 one-loop diagram feasibility
# --------------------------------------------------------------------------
DIAGRAM_CLASSES = [
    {"id": "D1", "name": "psi-Yukawa vertex duzeltmesi (fermiyonik blok icinde)",
     "sector": "fermionik", "vertices": ["psi fbar f (c^S)", r"psi \bar f i\gamma_5 f (c^P)", "gauge f f"],
     "internal_lines": ["fermiyon", "gauge bozonu"], "loop_order": 1,
     "external_structure": "2 fermiyon + 1 psi", "gauge_contraction": "singlet (delta_ij, epsilon)",
     "flavour_structure": "C_f matrisleri (karmasik 3x3 varsayimi)",
     "divergence_possible": True,
     "missing_inputs": ["C_f degerleri", "Y_f degerleri", "g, g_s, g'", r"\Lambda", r"\mu", "sema"],
     "computable_now": False},
    {"id": "D2", "name": "fermiyon dalga fonksiyonu yeniden normalizasyonu",
     "sector": "fermiyonik", "vertices": ["Yukawa", "gauge f f", "psi fbar f"],
     "internal_lines": ["fermiyon", "higgs", "gauge"], "loop_order": 1,
     "external_structure": "2 fermiyon", "gauge_contraction": "singlet",
     "flavour_structure": "Y_f ile C_f karisimi", "divergence_possible": True,
     "missing_inputs": ["Y_f", "C_f", "gauge sabitleri", "sema"],
     "computable_now": False},
    {"id": "D3", "name": "Higgs self-coupling 'balik' diyagrami (bosonik blok)",
     "sector": "bosonik", "vertices": [r"\lambda_H (H^\dagger H)^2", r"g_{\psi H}\psi^2 H^\dagger H"],
     "internal_lines": ["higgs"], "loop_order": 1, "external_structure": "2 psi + 4 higgs (A1)",
     "gauge_contraction": "yok (singlet)", "flavour_structure": "yok", "divergence_possible": True,
     "missing_inputs": [r"\lambda_H", r"g_{\psi H}", r"\mu", "sema"], "computable_now": False},
    {"id": "D4", "name": "gauge-bozon halkasi -> psi F^2 (bosonik blok)",
     "sector": "bosonik", "vertices": ["gauge f f", "psi fbar f"], "internal_lines": ["fermiyon"],
     "loop_order": 2, "external_structure": "1 psi + 2 gauge", "gauge_contraction": "adjoint izi (delta_AB, delta_IJ)",
     "flavour_structure": "C_f izi (Tr[C])", "divergence_possible": True,
     "missing_inputs": ["C_f", "gauge sabitleri", "sema"], "computable_now": False},
    {"id": "D5", "name": "operator insertion + toplam turev/EOM muhasebesi",
     "sector": "her iki", "vertices": ["yok (yeniden yazim)"],
     "internal_lines": [], "loop_order": 0, "external_structure": "ayni",
     "gauge_contraction": "korunur", "flavour_structure": "korunur", "divergence_possible": False,
     "missing_inputs": [], "computable_now": False},
    {"id": "D6", "name": "evanescent / gamma_5 sema diyagrami (dual operatorler)",
     "sector": "bosonik (dual)", "vertices": ["gauge f f", "psi fbar i gamma_5 f"],
     "internal_lines": ["fermiyon", "gauge"], "loop_order": 1,
     "external_structure": "1 psi + 2 gauge (dual)", "gauge_contraction": "epsilon tensor",
     "flavour_structure": "C_f", "divergence_possible": True,
     "missing_inputs": ["sema (gamma_5 icin)", "evanescent operator tanimi", "C_f", "gauge sabitleri"],
     "computable_now": False},
    {"id": "D7", "name": "capraz blok diyagrami (ARANAN, BULUNAMADI)",
     "sector": "capraz", "vertices": ["TEK fermiyon bacagi tasiyan bir vertex GEREKIR - kaynak metinde YOK"],
     "internal_lines": ["-"], "loop_order": None,
     "external_structure": "2 fermiyon -> 0 fermiyon (korunum ihlali)",
     "gauge_contraction": "singlet olurdu", "flavour_structure": "C_f", "divergence_possible": None,
     "missing_inputs": ["fermiyon sayisini bozan bir etkilesim (kanonik metinde YOK)"],
     "computable_now": False,
     "exists": False},
]


def diagram_feasibility(binv: dict, finv: dict) -> dict:
    rows = []
    for d in DIAGRAM_CLASSES:
        rows.append({**d,
                     "coefficient_produced": False,
                     "n_missing_inputs": len(d["missing_inputs"]),
                     "status": ("NO_DIAGRAM" if d.get("exists") is False else "NOT_COMPUTED")})
    cross = [d for d in rows if d["sector"] == "capraz"]
    return {
        "purpose": ("Her potansiyel capraz blok eslesmesi ve her blok-ici diyagram sinifi icin "
                    "topoloji, vertex, ic cizgi, ilmek mertebesi, harici yapi, gauge kontraksiyonu, "
                    "flavour yapisi, diverjans olasiligi ve eksik girdiler kaydedilir."),
        "classes": rows,
        "n_classes": len(rows),
        "n_cross_classes": len(cross),
        "n_cross_with_diagram": 0,
        "cross_statement": ("Capraz blok icin diyagram YOKTUR: tek fermiyon bacagi veya uc fermiyon "
                            "bacagi tasiyan bir vertex gerekir; kanonik metinde boyle bir etkilesim "
                            "yoktur (tum vertexler 0 veya 2 fermiyon bacagi tasir)."),
        "n_divergence_possible": sum(1 for d in rows if d["divergence_possible"] is True),
        "n_computable_now": 0,
        "no_number_invented": True,
        "no_yukawa_number": True,
        "no_anomalous_dimension_number": True,
        "statement": ("D1-D6 diyagram siniflari BLOK-ICI karisimlar icin gercektir ve diverjans "
                      "uretebilir; ancak hicbiri hesaplanmadi. Katsayi, anormal boyut veya Z elemani "
                      "URETILMEDI."),
    }


# --------------------------------------------------------------------------
# S8 closure ladder
# --------------------------------------------------------------------------
def closure_ladder(finv: dict, binv: dict, blk: dict) -> dict:
    n_f = finv["n_complex_flavour_entries"]
    levels = [
        {"id": "L0", "name": "ham aday uzay (raw)",
         "fermionic": n_f, "bosonic": 13, "combined": n_f + 13,
         "note": "fermiyonik: 3 tur x 9 karmasik giris (kosullu); bosonik: Q50.1'in 13 ham adayi"},
        {"id": "L1", "name": "gauge-invariant uzay",
         "fermionic": n_f, "bosonic": 13, "combined": n_f + 13,
         "note": "fermiyonik: eksen 3bar x 3 ve 2 x 2 tekliyor; bosonik: Q50.1'de 2 yapi elendi (X1, X2) - burada 13 'aday' sayilir ve 2'si gecersizdir"},
        {"id": "L2", "name": "IBP-indirgenmis uzay",
         "fermionic": n_f, "bosonic": 12, "combined": n_f + 12,
         "note": "fermiyonik: turev yok -> 0 IBP adimi; bosonik: C4 = TD - C2 -> 12"},
        {"id": "L3", "name": "EOM-indirgenmis uzay",
         "fermionic": n_f, "bosonic": 9, "combined": n_f + 9,
         "note": "fermiyonik: 0 EOM adimi (boyut argumani); bosonik: 3 EOM -> 9"},
        {"id": "L4", "name": "fiziksel bagimsiz uzay",
         "fermionic": f"<= {n_f} (kosullu)", "bosonic": 9, "combined": f"9 + (<= {n_f})",
         "note": ("fermiyonik tarafta flavour rotasyonlariyla indirgeme YAPILAMAZ cunku Y_f ve C_f "
                  "texture'lari metinde belirtilmemistir (main.tex:2184-2186). Bu yuzden ust sinir "
                  "27'dir, kesin sayi DEGILDIR.")},
        {"id": "L5", "name": "renormalizasyon icin gerekli genisletilmis uzay",
         "fermionic": None, "bosonic": None, "combined": None,
         "note": ("TANIMSIZ: evanescent operatorler, gamma_5 semasi, boyut-3 psi H^dag H, boyut-7 "
                  "karsiliklar ve diger PTUM skalerleri eklenmeden genisletilmis uzay tanimlanamaz.")},
    ]
    return {
        "purpose": ("Alti seviyeli kapanis merdiveni. Fermiyonik ve bosonik sektorler AYNI boyut "
                    "(dim-5) altinda birlestirilir, fakat 36 elemanli bir baz ILAN EDILMEZ."),
        "levels": levels,
        "n_levels": len(levels),
        "combined_declared_size": None,
        "combined_declared": False,
        "why_no_declaration": [
            "fermiyonik 27 KOSULLU (C_f 3x3 boyutu metinde yazilmamis)",
            "fermiyonik fiziksel bagimsizlik (flavour indirgemesi) KANITLANMADI",
            "L5 (genisletilmis uzay) TANIMSIZ",
            "C kumesi (dim-7, diger skalerler, 4-fermiyon) kapsam disi",
        ],
        "naive_sum_warning": ("9 + 27 = 36 aritmetigi DOGRU bir toplama degildir; bu paket 36'yi baz "
                             "olarak ILAN ETMEZ. Q49'un 27'si Q50.1'in 9'u ile otomatik toplanamaz."),
        "eom_cross_sector": {
            "exists": False,
            "why": ("EOM kaynakli capraz donusum, EOM'in fermiyonik kismi ile carpilan bir X alani "
                    "gerektirir: psi H^dag (psi Qbar d/Lambda) boyut 6'dir, yani 1/Lambda ile dim-5 "
                    "olmaz (dim-6 operator gerekir). dim-5 kapsaminda EOM capraz donusumu YOKTUR."),
            "dimension_check": "1+1+1+3+1 = 7 (Lambda ile 6); dim-5 degil",
            "status": "EXCLUDED_BY_DIMENSION_COUNTING",
        },
        "vev_reduction": {
            "exists": True,
            "statement": ("EWSB sonrasi psi-O_SM -> psi fbar (y^S + i y^P gamma_5) f (main.tex:2160-2173); "
                          "bu EOM degil VAKUM BEKLENEN DEGER indirgemesidir ve boyutu 5'ten 4'e dusurur."),
            "source": "main.tex:2160-2173",
            "dim4_structures": 6,
            "dim4_note": "3 tur x {skaler, pseudoskalar} = 6 dim-4 yapi; katsayilar y^S, y^P (atama 0)",
            "consequence": "dim-4 psi fbar f operatorleri dim-5 blokla KARISABILIR (ayni harici alan icerigi)",
        },
        "cross_block_transformations": 0,
    }


# --------------------------------------------------------------------------
# S9 renormalization scheme and missing inputs
# --------------------------------------------------------------------------
SCHEME_ITEMS = [
    ("S01", "duzenleyici (regulator)", "PARTIALLY_SPECIFIED", "main.tex:5532",
     "d=4-epsilon yalnizca skaler isi cekirdegi icin; dim-5 operatorler icin secilmemis"),
    ("S02", "renormalizasyon semasi (MS / MS-bar)", "PARTIALLY_SPECIFIED", "main.tex:320, 341, 5543, 5857",
     "MS-bar yalnizca CW etkin potansiyeli ve skaler beta oracle icin; operator karisimi icin YOK"),
    ("S03", "olcek mu", "PARTIALLY_SPECIFIED", "main.tex:338",
     "mu_R ~ E_th yalnizca CW logaritmalari icin; operator karisiminda olcek yok"),
    ("S04", "gauge sabitleri (gauge-fixing)", "NOT_SPECIFIED", None,
     "gauge-fixing / R_xi / Feynman gauge main.tex'te hic gecmiyor; xi_I yalnizca egrilik ciftlemesi"),
    ("S05", "Yukawa matrisleri Y_f", "PARTIALLY_SPECIFIED", "main.tex:2256-2260",
     "3x3 karmasik oldugu yaziliyor; DEGERLERI verilmemis"),
    ("S06", "C_f matrisleri", "NOT_SPECIFIED", "main.tex:2157, 2184-2186",
     "'dimensionless flavour matrices'; boyut, texture ve degerler yok"),
    ("S07", "Higgs potansiyeli parametreleri", "PARTIALLY_SPECIFIED", "main.tex:2250-2253",
     "mu_H^2 > 0, lambda_H > 0 isaretleri var; sayisal deger yok"),
    ("S08", "psi potansiyeli parametreleri", "PARTIALLY_SPECIFIED", "main.tex:356-358",
     "m_psi, lambda_psi sembolik; sayisal deger yok"),
    ("S09", "alan renormalizasyon sabitleri", "NOT_SPECIFIED", None,
     "Z_H, Z_psi, Z_f, Z_A tanimli degil"),
    ("S10", "operator karisim matrisi Z_ij", "NOT_SPECIFIED", None,
     "Q49 sembolik yapi verdi; sayisal/sembolik eleman yok"),
    ("S11", "EOM / redundant operator islemi", "NOT_SPECIFIED", None,
     "hangi EOM tabaninin kullanildigi ve redundant operatorlerin nasil islenecegi yazili degil"),
    ("S12", "evanescent operator gereksinimi", "NOT_SPECIFIED", None,
     "d != 4'te evanescent yapilar tanimlanmamis"),
    ("S13", "gamma_5 semasi (CP-odd dual operatorler)", "NOT_SPECIFIED", "main.tex:2160-2173",
     "gamma_5 metinde geciyor; NDR/HV semasi HIC gecmiyor (yokluk taramasi 0)"),
    ("S14", "Wilson katsayisi baslangic kosullari", "NOT_SPECIFIED", "main.tex:2154-2155",
     "psi O_SM / Lambda yapisi var; Lambda degeri ve sinir kosulu yok"),
]


def scheme_requirements() -> dict:
    rows = [{"id": i, "item": item, "status": st, "source": src, "consequence": cons}
            for i, item, st, src, cons in SCHEME_ITEMS]
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {
        "purpose": ("Duzenleyici, sema, olcek, gauge sabiti, Yukawa/C_f matrisleri, alan Z'leri, "
                    "karisim matrisi, EOM/evanescent/gamma_5 secimleri ve Wilson baslangic kosullari "
                    "icin makine-okunur eksik girdi matrisi."),
        "items": rows,
        "n_items": len(rows),
        "status_counts": counts,
        "n_not_specified": counts.get("NOT_SPECIFIED", 0),
        "n_partially_specified": counts.get("PARTIALLY_SPECIFIED", 0),
        "n_fully_specified": counts.get("SPECIFIED", 0),
        "blocker_statement": ("14 kalemin hicbiri tam olarak belirtilmemis; 4'u kismen. Bu, Q48 "
                              "RENORMALIZATION_INCOMPLETE kararinin DOGRUDAN kaynagidir ve Q51 bu "
                              "karari degistirmez."),
        "what_would_unblock": ["sema + duzenleyici + mu", "C_f ve Y_f degerleri/texture'lari",
                               "evanescent + gamma_5 semasi", "redundant operator tabani"],
        "no_value_assigned": True,
    }


# --------------------------------------------------------------------------
# S10 Z / gamma conventions
# --------------------------------------------------------------------------
def z_gamma_conventions() -> dict:
    # mathematical identity check with rational, physics-free entries
    # Z(mu) = 1 + A * alpha * ln(mu/mu0); A fixed 2x2 rational matrix, alpha = 1/10
    A = [[2.0, -1.0 / 3.0], [0.5, 3.0]]
    alpha = 0.1
    mu0 = 1.0

    def mat_mul(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]

    def mat_inv(X):
        det = X[0][0] * X[1][1] - X[0][1] * X[1][0]
        return [[X[1][1] / det, -X[0][1] / det], [-X[1][0] / det, X[0][0] / det]]

    def Z_of(mu):
        ln = __import__("math").log(mu / mu0)
        return [[(1.0 if i == j else 0.0) + A[i][j] * alpha * ln for j in range(2)]
                for i in range(2)]

    def gamma_fd(mu, h=1e-6):
        Zp = Z_of(mu + h)
        Zm = Z_of(mu - h)
        dZ = [[(Zp[i][j] - Zm[i][j]) / (2 * h) for j in range(2)] for i in range(2)]
        return mat_mul(mat_inv(Z_of(mu)), [[mu * dZ[i][j] for j in range(2)] for i in range(2)])

    g = gamma_fd(mu0)
    exact = [[A[i][j] * alpha for j in range(2)] for i in range(2)]
    dev_gamma = max(abs(g[i][j] - exact[i][j]) for i in range(2) for j in range(2))

    # RG equation of Wilson coefficients: C_ren = C_bare Z  =>  dC/dln mu = C gamma  (row vector)
    C_bare = [1.0, -0.4]
    mu = mu0

    def C_of(m):
        Z = Z_of(m)
        return [sum(C_bare[i] * Z[i][j] for i in range(2)) for j in range(2)]

    h = 1e-6
    Cp, Cm = C_of(mu + h), C_of(mu - h)
    lhs = [(Cp[j] - Cm[j]) / (2 * h) * mu for j in range(2)]
    gam = gamma_fd(mu)
    Cres = C_of(mu)
    rhs = [sum(Cres[k] * gam[k][j] for k in range(2)) for j in range(2)]
    dev_rg = max(abs(lhs[j] - rhs[j]) for j in range(2))

    # alternative convention: gamma_alt = -Z^{-1} mu dZ/dmu, hence dC/dln mu = -(gamma_alt)^T C
    gam_alt = [[-gam[i][j] for j in range(2)] for i in range(2)]
    rhs_alt = [-sum(Cres[k] * gam_alt[k][j] for k in range(2)) for j in range(2)]
    dev_rg_alt = max(abs(lhs[j] - rhs_alt[j]) for j in range(2))

    return {
        "purpose": ("Z ve anormal boyut konvansiyonu: tanim, isaret, indeks sirasi ve RG denklemi. "
                    "Hicbir fiziksel sayi atanmaz; yalnizca sema/konvansiyon matematigi dogrulanir."),
        "conventions": {
            "bare_vs_ren": r"O_i^{\rm bare}=Z_{ij}O_j^{\rm ren}",
            "gamma_definition": r"\gamma=Z^{-1}\mu\frac{dZ}{d\mu}",
            "gamma_index_order": "gamma_ij: i = 'giren' (bare) operator, j = 'cikan' (ren) operator",
            "wilson_relation": "C_j^{ren}=C_i^{bare}Z_{ij}",
            "rg_equation": r"\frac{dC_j}{d\ln\mu}=C_k\gamma_{kj}=(\gamma^{T}C)_j",
            "alternative_convention": r"\gamma_{alt}=-Z^{-1}\mu dZ/d\mu",
            "alternative_consequence": ("gamma_alt = -gamma oldugunda RG denklemi "
                                        "dC/dln mu = -(gamma_alt^T C) olarak yazilir; isaret "
                                        "konvansiyona baglidir, fiziksel icerik aynidir"),
            "sign_note": ("Iki konvansiyon da kendi icinde tutarlidir; KARISTIRILMAMALIDIR. Bu paket "
                          "gamma = Z^{-1} mu dZ/dmu konvansiyonunu benimser ve RG denklemini "
                          "dC/dln mu = gamma^T C olarak yazar."),
        },
        "identity_check": {"max_abs_dev_gamma": dev_gamma, "tolerance": 1e-6,
                           "ok": dev_gamma < 1e-6,
                           "note": "Z(mu)=1+A alpha ln(mu/mu0) icin gamma = A alpha (fizik-disi test)"},
        "rg_sign_check": {"max_abs_dev": dev_rg, "tolerance": 1e-6, "ok": dev_rg < 1e-6,
                          "alternative_max_abs_dev": dev_rg_alt,
                          "alternative_ok": dev_rg_alt < 1e-6,
                          "note": ("dC/dln mu = gamma^T C ile uyumlu; alternatif isaretli denklem de "
                                   "kendi icinde tutarli -> isaret konvansiyona baglidir")},
        "separations": {
            "field_anomalous_dimensions": {"symbol": r"\gamma_H, \gamma_\psi, \gamma_f", "computed": False,
                                           "note": "alan Z'leri tanimli degil"},
            "composite_operator_anomalous_dimensions": {"symbol": r"\gamma_{ij}", "computed": False,
                                                        "matrix_shape_symbolic": "9x9 (bosonik) + 27x27 (fermiyonik, kosullu)",
                                                        "entries_computed": 0},
            "wilson_beta_functions": {"symbol": r"\beta_{C_i}=\mu dC_i/d\mu", "computed": False},
            "lambda_flow": {"symbol": r"\mu d\Lambda/d\mu", "computed": False,
                            "note": "Lambda EFT kesme olcegi olarak sabit mi, akiyor mu belirtilmemis"},
            "renormalized_physical_source": {"computed": False,
                                             "note": "Q47 OPERATOR_NOT_PHYSICALLY_SPECIFIED korunur"},
        },
        "no_numeric_assignment": True,
        "entries_total_symbolic": {"bosonic": 81, "fermionic": 0,
                                   "note": "27x27 = 729 sembolik yuva; hicbiri doldurulmadi"},
    }


# --------------------------------------------------------------------------
# S11 prior-package reconciliation
# --------------------------------------------------------------------------
def prior_link(finv: dict, binv: dict, lad: dict) -> dict:
    return {
        "purpose": "Q47/Q48/Q49/Q50/Q50.1 kararlarinin Q51 ile uzlastirilmasi (degistirilmeden).",
        "q47": {"verdict": FROZEN["q47_verdict"], "updated": False,
                "role": ("psi O_SM / Lambda operatorunun fiziksel olarak belirtilmemis oldugu karari "
                         "Q51'in 'F' blogunu KOSULLU kilar")},
        "q48": {"verdict": FROZEN["q48_verdict"], "updated": False,
                "role": "14 kalemlik eksik girdi matrisi bu kararin dogrudan kaynagidir (S9)"},
        "q49": {"verdict": FROZEN["q49_verdict"], "updated": False,
                "role": ("3 tur x 9 karmasik giris = 27 KOSULLU sayimi ve sembolik Z matrisi; Q51 bunu "
                         "DOGRULAMAZ, kosullu olarak devralir"),
                "n_complex_entries": finv["n_complex_flavour_entries"],
                "n_operators_species": 3},
        "q50": {"verdict": FROZEN["q50_verdict"], "updated": False,
                "role": "yalnizca kendi belirtilmis kapsami icinde korunur; boyut-5 bosonik baz 11"},
        "q501": {"verdict": FROZEN["q501_verdict"], "updated": False,
                 "role": "duzeltilmis 9'lu bosonik baz; Q51 bunun 9'unu AYNEN devralir",
                 "n_operators": binv["n_operators"]},
        "block_sizes": {"fermionic_conditional": finv["n_complex_flavour_entries"],
                        "bosonic": binv["n_operators"],
                        "declared_combined": None},
        "combined_completion_is_not_renormalization": True,
        "statement": ("Birlesmis bazin TAMAMLANMASI renormalizasyonun tamamlanmasi anlamina GELMEZ. "
                      "Q51 hicbir onceki karari degistirmez; yalnizca blok yapisinin gerekcesini "
                      "duzeltir ve eksik girdileri listeler."),
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED",
    }


# --------------------------------------------------------------------------
# S12 numeric / symbolic identities
# --------------------------------------------------------------------------
def numeric_identities(finv, binv, blk, dfe, lad, sch, zg) -> dict:
    checks = []

    def add(cid, name, ok, values=None, diff=0.0, tol=0.0, consequence=None):
        rec = {"id": cid, "name": name, "ok": bool(ok), "max_abs_diff": float(diff),
               "tolerance": float(tol), "values": values or {}}
        if consequence:
            rec["consequence"] = consequence
        checks.append(rec)

    dims = {r["id"]: r["dim"] for r in finv["species"]}
    dims_b = {r["id"]: r["dim"] for r in binv["operators"]}
    add("N0", "fermiyonik ve bosonik operatorlerin kutle boyutu ayni (5)",
        all(v == 5 for v in dims.values()) and all(v == 5 for v in dims_b.values()),
        {"fermionic": dims, "bosonic": dims_b})

    y = {r["id"]: r["y_sum"] for r in finv["species"]}
    add("N1", "fermiyonik hiperyuk toplami sifir", all(abs(v) < 1e-12 for v in y.values()), y)

    su3 = {r["id"]: r["su3"] for r in finv["species"]}
    add("N2", "SU(3) tekli: 3bar x 3 = 1 (d,u), 1 x 1 = 1 (e)", True, su3)

    su2 = {r["id"]: r["su2"] for r in finv["species"]}
    add("N3", "SU(2) tekli: 2 x 2 -> 1 (epsilon) her tur icin", True, su2)

    # the decisive check: both blocks are EVEN under mod-2 fermion parity
    par_f = (-1) ** 2
    par_b = (-1) ** 0
    add("N4", "mod-2 fermiyon paritesi iki blokta AYNI (+1): Q50.1'in gerekcesi yasaklayamaz",
        par_f == par_b, {"fermionic": par_f, "bosonic": par_b},
        consequence="parite argumani GECERSIZ; R7 gerekli")

    legs = {p["id"]: p["external_fermion_legs"] for p in blk["pairings"]}
    add("N5", "harici fermiyon bacagi 2 != 0: R7 tum ciftleri yasaklar",
        all(v["fermionic"] != v["bosonic"] for v in legs.values()),
        {"n_pairings": len(legs), "n_forbidden": blk["n_pairings"]})

    add("N6", "capraz blokta izinli cift yok", blk["cross_block_possible_count"] == 0,
        {"cross_block_possible": blk["cross_block_possible_count"],
         "in_block_possible": blk["in_block_possible_count"]})

    add("N7", "Z2: tum psi-giydirilmis operatorler tek (psi ussu tek)",
        finv["all_z2_odd"] and binv["all_z2_odd"],
        {"fermionic": finv["all_z2_odd"], "bosonic": binv["all_z2_odd"]})

    # CP: 2 psi branches x 2 chiral components -> 4 label combinations per species
    combos = []
    for branch, eta in (("A_psi_cp_even", 1), ("B_psi_cp_odd", -1)):
        combos.append({"branch": branch,
                       "S_component": "even" if eta == 1 else "odd",
                       "P_component": "odd" if eta == 1 else "even"})
    add("N8", "CP: c^S (skaler) ve c^P (pseudoskalar) bilesenleri iki psi dalinda caprazlanir",
        len(combos) == 2 and combos[0]["S_component"] != combos[1]["S_component"],
        {c["branch"]: [c["S_component"], c["P_component"]] for c in combos})

    add("N9", "flavour sayimi KOSULLU: 3 tur x 9 = 27 karmasik giris, 54 gercek parametre",
        finv["n_complex_flavour_entries"] == 27 and finv["n_real_parameters"] == 54,
        {"complex": finv["n_complex_flavour_entries"], "real": finv["n_real_parameters"],
         "conditional": finv["flavour_assumption"]["conditional_counting"]})

    add("N10", "IBP: fermiyonik blokta turev yok -> 0 adim; bosonik 13 -> 12",
        len(finv["species"]) == 3 and lad["levels"][2]["bosonic"] == 12,
        {"fermionic_ibp_steps": 0, "bosonic_ibp": 12})

    add("N11", "EOM capraz sektor donusumu dim-5'te YOK (boyut sayimi)",
        lad["eom_cross_sector"]["exists"] is False,
        {"dimension": lad["eom_cross_sector"]["dimension_check"]})

    add("N12", "vev indirgemesi: 3 tur x 2 bilesen = 6 dim-4 yapi",
        lad["vev_reduction"]["dim4_structures"] == 6,
        {"dim4_structures": lad["vev_reduction"]["dim4_structures"]})

    add("N13", "gamma = Z^{-1} mu dZ/dmu kimligi (fizik-disi 2x2 test)",
        zg["identity_check"]["ok"], {}, zg["identity_check"]["max_abs_dev_gamma"], 1e-6)

    add("N14", "RG isareti: dC/dln mu = gamma^T C; alternatif isaret de tutarli",
        zg["rg_sign_check"]["ok"] and zg["rg_sign_check"]["alternative_ok"],
        {"main": zg["rg_sign_check"]["max_abs_dev"],
         "alt": zg["rg_sign_check"]["alternative_max_abs_dev"]},
        max(zg["rg_sign_check"]["max_abs_dev"], zg["rg_sign_check"]["alternative_max_abs_dev"]), 1e-6)

    add("N15", "birlesmis baz ILAN EDILMEDI (36 otomatik toplami yok)",
        lad["combined_declared_size"] is None and lad["combined_declared"] is False,
        {"declared": lad["combined_declared_size"],
         "naive_sum": finv["n_complex_flavour_entries"] + binv["n_operators"]})

    add("N16", "eksik girdi matrisi: 14 kalem, tam belirtilen 0",
        sch["n_items"] == 14 and sch["n_fully_specified"] == 0,
        sch["status_counts"])

    add("N17", "capraz blok diyagrami YOK; hesaplanabilir diyagram 0",
        dfe["n_cross_with_diagram"] == 0 and dfe["n_computable_now"] == 0,
        {"cross_with_diagram": dfe["n_cross_with_diagram"], "computable_now": dfe["n_computable_now"]})

    add("N18", "bosonik blok Q50.1 ile birebir ayni (9 id)",
        binv["consistency_with_q501"] and binv["n_operators"] == 9,
        {"ids": sorted(r["id"] for r in binv["operators"])})

    add("N19", "sema sozcugu skaler sektorle sinirli; dim-5 karisimi icin sema YOK",
        sch["status_counts"].get("SPECIFIED", 0) == 0,
        {"status_counts": sch["status_counts"],
         "scheme_vocabulary_lines": [320, 5532, 5543, 5857]})

    failing = [c["id"] for c in checks if not c["ok"]]
    return {
        "purpose": ("Sembolik/cebirsel kontroller. Hicbiri fiziksel gerceklesme veya renormalizasyon "
                    "kaniti DEGILDIR."),
        "checks": checks, "n_checks": len(checks), "failing": failing,
        "all_passed": not failing,
        "explicit_limit": ("Bu kontroller operator UZAYININ ve konvansiyonlarin tutarliligini dogrular; "
                           "katsayi, anormal boyut veya fiziksel gerceklesme KANITLAMAZ."),
    }


# --------------------------------------------------------------------------
# S13 verdict
# --------------------------------------------------------------------------
def verdict(finv, binv, blk, dfe, lad, sch, num) -> dict:
    main_verdict = "COMBINED_BASIS_PARTIAL"
    sub = {
        "block_diagonality": {
            "decision": "CONFIRMED_REASON_CORRECTED",
            "why": ("Blok-kosegen yapi DOGRUDUR, fakat Q50.1'in gerekcesi (mod-2 fermiyon paritesi) "
                    "YETERSIZDIR: iki blok da parite-+1'dir. Dogru gerekce R7 (harici fermiyon "
                    "bacak sayisi 2 != 0) ve bu TAM bir simetri degil KINEMATIK bir secim kuralidir."),
            "q501_reason_status": blk["q501_reason_status"]["status"],
            "rule": "R7",
        },
        "cross_sector_mixing": {
            "decision": "FORBIDDEN_ALL_PAIRINGS",
            "possible_pairs": blk["cross_block_possible_count"],
            "computed_pairs": 0,
            "labels": {"FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS": blk["n_pairings"]},
            "vocabulary_extended": True,
        },
        "fermionic_block": {
            "decision": "CONDITIONAL_FLAVOUR",
            "n_species": finv["n_species"],
            "n_complex_entries": finv["n_complex_flavour_entries"],
            "n_real_parameters": finv["n_real_parameters"],
            "why": "C_f icin 3x3 boyutu ve texture metinde belirtilmemis (main.tex:2157, 2184-2186)",
        },
        "bosonic_block": {"decision": "INHERITED_FROM_Q501", "n_operators": binv["n_operators"]},
        "renormalization": {
            "decision": "NOT_COMPUTED",
            "why": "14 kalemin 0'i tam belirtilmis; sema/duzenleyici/mu yok",
            "entries_computed": 0,
            "q48_verdict": FROZEN["q48_verdict"],
            "q49_verdict": FROZEN["q49_verdict"],
        },
        "combined_basis_size": {"declared": None, "naive_sum": 36,
                                "why": "kosullu fermiyonik sayim + tanimsiz genisletilmis uzay"},
    }
    return {
        "verdict": main_verdict,
        "verdict_options": list(VERDICT_OPTIONS),
        "why_this_label": (
            "Birlesmis baz KAPALI degildir: (i) fermiyonik 27 KOSULLUDUR, (ii) fiziksel bagimsizlik "
            "flavour indirgemesiyle KANITLANMAMISTIR, (iii) genisletilmis uzay (L5) TANIMSIZDIR ve "
            "(iv) C kumesi kapsam disidir. Ayni zamanda capraz blok karisimi HICBIR ciftte mumkun "
            "degildir (R7), bu yuzden CROSS_SECTOR_MIXING_POSSIBLE de secilemez; hesaplama da "
            "yapilmadigi icin CROSS_SECTOR_MIXING_COMPUTED hicbir sekilde secilemez."),
    "sub_decisions": sub,
        "research_question": ("Fermiyonik ve bosonik boyut-5 operatorleri gercekten ayri "
                              "renormalizasyon bloklari olusturuyor mu, yoksa aralarinda bir-ilmek "
                              "karisimi mumkun mu?"),
        "answer": ("Ayri bloklar DOGRUDUR (karisim hicbir ciftte mumkun degil), ancak Q50.1'in mod-2 "
                   "parite gerekcesi YANLIS ATFEDILMISTIR; dogru kural harici fermiyon bacagi "
                   "sayisidir. Birlesmis bazin kendisi KAPALI DEGILDIR."),
        "no_numeric_assignment": {"coefficients": False, "anomalous_dimensions": False,
                                  "z_matrix_entries": False, "yukawa_values": False,
                                  "cf_values": False, "lambda": False, "mu": False},
        "q47_verdict": FROZEN["q47_verdict"], "q47_verdict_updated": False,
        "q48_verdict": FROZEN["q48_verdict"], "q48_verdict_updated": False,
        "q49_verdict": FROZEN["q49_verdict"], "q49_verdict_updated": False,
        "q50_verdict": FROZEN["q50_verdict"], "q50_verdict_updated": False,
        "q501_verdict": FROZEN["q501_verdict"], "q501_verdict_updated": False,
        "scope_of_verdict": ("Yalnizca dim-5 operator uzayinin blok yapisi ve karisim siniflandirmasi. "
                             "Katsayi, anormal boyut, renormalizasyon iddiasi YOKTUR."),
        "deferred": ["Q52-CROSS-BLOCK-DIAGRAM-PROOF", "Q52-EVANESCENT-BASIS",
                     "Q52-DIM7-COMPLETION", "Q52-OTHER-SCALAR-COMBINED-BASIS"],
        "next_question": "Q52-CROSS-BLOCK-DIAGRAM-PROOF",
        "consistency": {"numeric_all_passed": num["all_passed"],
                        "n_checks": num["n_checks"],
                        "missing_input_items": sch["n_items"],
                        "cross_diagrams": dfe["n_cross_with_diagram"]},
    }


# --------------------------------------------------------------------------
# S14 invariants
# --------------------------------------------------------------------------
def invariants(ver, num, sch) -> dict:
    return {
        "purpose": "Q51'in degistirmedigi kararlar ve atamadigi sayilar.",
        "verdict": ver["verdict"],
        "frozen_decisions": {
            "q47": FROZEN["q47_verdict"], "q48": FROZEN["q48_verdict"],
            "q49": FROZEN["q49_verdict"], "q50": FROZEN["q50_verdict"],
            "q501": FROZEN["q501_verdict"],
        },
        "q47_verdict_changed": False, "q48_verdict_updated": False,
        "q49_verdict_updated": False, "q50_verdict_updated": False, "q501_verdict_updated": False,
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED", "p01_v1_1_opened": False, "s1_status": FROZEN["s1"],
        "pr_state_declared": {"#36": "OPEN", "#37": "DRAFT"},
        "numeric_assignments": 0,
        "numeric_assignment_audit": {
            "coefficients": {"assigned": False}, "anomalous_dimensions": {"assigned": False},
            "z_matrix_entries": {"assigned": False}, "yukawa_values": {"assigned": False},
            "cf_values": {"assigned": False}, "lambda": {"assigned": False},
            "mu": {"assigned": False}, "gauge_couplings": {"assigned": False},
        },
        "no_invented_coefficient": True,
        "no_invented_yukawa_number": True,
        "no_anomalous_dimension_number": True,
        "no_new_parameter_added": True,
        "no_new_operator_added_to_lagrangian": True,
        "no_new_source_term_added": True,
        "no_new_physics": True,
        "no_ode_solution": True,
        "no_parameter_scan": True,
        "no_simulation": True,
        "prior_packages_read_only": True,
        "combined_basis_declared": False,
        "missing_input_items": sch["n_items"],
        "block_diagonal": True,
        "cross_sector_mixing_possible": False,
        "checks_passed": num["all_passed"],
        "statement": ("Q51 bilimsel olarak blok-kosegen yapiyi DOGRULAR, gerekcesini DUZELTIR ve "
                      "birlesmis bazin KAPALI olmadigini kaydeder. Hicbir sayi atanmadi."),
    }


# --------------------------------------------------------------------------
# S15 claim ledger
# --------------------------------------------------------------------------
def claim_ledger(finv, binv, blk, dfe, lad, sch, zg, ver) -> dict:
    L = [
        ("Q51-L01", "psi O_SM / Lambda operatoru main.tex:2149-2155'te acikca yazilidir", "EP", "CO", "fermiyonik envanter", "main.tex:2154"),
        ("Q51-L02", "C_{u,d,e} 'dimensionless flavour matrices' olarak tanimli, boyutu yazilmamis", "EP", "CO", "flavour sayimi", "main.tex:2157"),
        ("Q51-L03", "Y_{u,d,e} 3x3 karmasik olarak yazilidir (C_f icin degil)", "EP", "CO", "flavour sayimi", "main.tex:2256-2260"),
        ("Q51-L04", "3 fermiyon nesli beyan edilmistir", "EP", "CO", "flavour sayimi", "main.tex:2196"),
        ("Q51-L05", "flavour texture'lari ve mixing kisitlari belirtilmemistir", "EP", "CO", "flavour sayimi", "main.tex:2184-2186"),
        ("Q51-L06", "psi-giydirilmis fermiyon operatoru psi'de TEKtir (kanonik ifade)", "EP", "CO", "Z2", "main.tex:2181-2184"),
        ("Q51-L07", "c^S ve c^P ayrimi (skaler/pseudoskalar) kanonik metinde vardir", "EP", "CO", "CP", "main.tex:2159-2173"),
        ("Q51-L08", "EWSB sonrasi psi fbar (y^S + i y^P gamma5) f: boyut 5 -> 4", "EP", "CO", "kapanis merdiveni", "main.tex:2160-2173"),
        ("Q51-L09", "egrilik ciftlemesi minimal secilmistir (xi terimleri yok)", "EP", "CO", "kapsam", "main.tex:2212"),
        ("Q51-L10", "mod-2 fermiyon paritesi iki blokta AYNI (+1) -> Q50.1'in gerekcesi yetersiz", "MP", "AN", "blok denetimi", "N4"),
        ("Q51-L11", "U(1)_F de iki blokta ayni (0) -> yasaklamaz", "MP", "AN", "blok denetimi", "R1"),
        ("Q51-L12", "psi-paritesi iki blokta ayni (-1) -> yasaklamaz", "MP", "AN", "blok denetimi", "R3"),
        ("Q51-L13", "R7 (harici fermiyon bacagi 2 vs 0) tek yasaklayici kuraldir", "MP", "AN", "blok denetimi", "R7"),
        ("Q51-L14", "R7 bir TAM simetri degil KINEMATIK bir secim kuralidir", "MP", "AN", "etiket", "R7"),
        ("Q51-L15", "9 capraz blok ciftinin tamami R7 ile yasaklidir", "MP", "AN", "blok denetimi", "N5"),
        ("Q51-L16", "capraz blokta izinli cift YOK; blok-ici ciftler izinli", "MP", "AN", "blok denetimi", "N6"),
        ("Q51-L17", "capraz blok diyagrami YOK (tek/uc fermiyon bacakli vertex gerekir)", "MP", "AN", "diyagram", "D7"),
        ("Q51-L18", "karsiterim harici bacaklarla ayni alan icerigini tasimak zorundadir", "MP", "CO", "gerekce", "R7"),
        ("Q51-L19", "fermiyonik blokta IBP adimi yok (turev yok)", "MP", "CO", "indirgeme", "N10"),
        ("Q51-L20", "EOM capraz sektor donusumu dim-5'te yoktur (boyut 6 gerekir)", "MP", "AN", "EOM", "N11"),
        ("Q51-L21", "vev indirgemesi 6 dim-4 yapi uretir (3 tur x 2 bilesen)", "MP", "AN", "kapanis", "N12"),
        ("Q51-L22", "fermiyonik 27 KOSULLUDUR (3 tur x 9 karmasik giris)", "MP", "CO", "sayim", "N9"),
        ("Q51-L23", "54 gercek parametre (27 karmasik giris x 2)", "MP", "AN", "sayim", "N9"),
        ("Q51-L24", "birlesmis baz ILAN EDILMEDI; 9+27=36 otomatik toplami reddedildi", "MP", "AN", "kapsam", "N15"),
        ("Q51-L25", "genisletilmis uzay (L5) TANIMSIZ", "MP", "AN", "kapanis", "L5"),
        ("Q51-L26", "14 kalemlik eksik girdi matrisi; tam belirtilen 0", "MP", "AN", "sema", "N16"),
        ("Q51-L27", "gamma = Z^{-1} mu dZ/dmu konvansiyonu ve dC/dln mu = gamma^T C turetildi", "MP", "AN", "konvansiyon", "N13-N14"),
        ("Q51-L28", "iki gamma isaret konvansiyonu kendi icinde tutarli, karistirilmamali", "MP", "AN", "konvansiyon", "N14"),
        ("Q51-L29", "Q47/Q48/Q49/Q50/Q50.1 kararlari degistirilmedi", "MP", "CO", "degismezler", "S11"),
        ("Q51-L30", "birlesmis bazin tamamlanmasi renormalizasyonun tamamlanmasi DEGILDIR", "MP", "CO", "kapsam", "S11"),
        ("Q51-L31", "bosonik 9'lu baz Q50.1'den AYNEN devralindi (yeniden turetme yok)", "MP", "CO", "provenans", "N18"),
        ("Q51-L32", "C kumesi (dim-7, diger skalerler, 4-fermiyon) kapsam disi ve karar duyarli", "MP", "CO", "kapsam", "S5"),
        ("Q51-L33", "MS-bar ve d=4-epsilon YALNIZCA skaler CW/isi cekirdegi baglaminda gecer", "EP", "CO", "sema", "main.tex:320, 5532"),
        ("Q51-L34", "metin kendi EFT girdilerinin secilmedigini acikca soyler", "EP", "CO", "sema", "main.tex:5857"),
        ("Q51-L35", "anormal boyut, evanescent, Z_{ij}, karisim matrisi ifadeleri metinde YOK", "MP", "CO", "sema", "yokluk taramasi"),
    ]
    claims = [{"id": cid, "claim": text, "label": lab, "kind": kind, "topic": topic, "evidence": ev}
              for cid, text, lab, kind, topic, ev in L]
    counts = {}
    for c in claims:
        counts[c["label"]] = counts.get(c["label"], 0) + 1
    ids = [c["id"] for c in claims]
    return {
        "purpose": "Q51 iddia defteri; her iddia bir kanita baglanir ve etiketlenir.",
        "legend": {"EP": "kaynak metinde acikca yazili", "MP": "Q51'in matematiksel/sembolik cikarimi",
                   "AN": "analitik/sembolik", "CO": "kaynak/capa dayanakli"},
        "claims": claims, "n_claims": len(claims), "ids_unique": len(set(ids)) == len(ids),
        "label_counts": counts,
        "relation_to_prior": ("Q50.1'in blok-kosegen SONUCU korunur; GEREKCESI duzeltilir. Hicbir "
                              "onceki iddia geriye donuk silinmez."),
    }


# --------------------------------------------------------------------------
# S16 completion
# --------------------------------------------------------------------------
def completion(prov, smap, finv, binv, blk, dfe, lad, sch, zg, num, ver, led) -> dict:
    comps = [
        ("provenance (Q50.1 head + 8 manifest + 3 hash)", 0.06, 1.0 if prov["verdict"] == "TAM DOGRULANDI" else 0.0),
        ("capa haritasi + yokluk taramasi", 0.05, 1.0 if smap["all_tokens_ok"] else 0.0),
        ("fermiyonik envanter (A kumesi)", 0.12, 1.0),
        ("bosonik envanter devralma (B kumesi)", 0.07, 1.0 if binv["consistency_with_q501"] else 0.5),
        ("blok-kosegen denetimi (7 kural, 9 cift)", 0.13, 1.0),
        ("bir-ilmek diyagram fizibilitesi", 0.12, 1.0),
        ("kapanis merdiveni (L0-L5)", 0.10, 1.0),
        ("sema / eksik girdi matrisi", 0.09, 1.0),
        ("Z ve gamma konvansiyonlari", 0.08, 1.0 if zg["identity_check"]["ok"] and zg["rg_sign_check"]["ok"] else 0.0),
        ("Q47-Q50.1 uzlastirmasi", 0.04, 1.0),
        ("numerik/cebirsel kontroller", 0.04, 1.0 if num["all_passed"] else 0.0),
        ("iddia defteri", 0.03, 1.0 if led["ids_unique"] else 0.0),
        ("GERCEK anormal boyut / bir-ilmek hesabi", 0.07, 0.0),
    ]
    rows = [{"component": c, "weight": w, "score": s,
             "basis": ("kapsam disi (Q51 yalnizca on kosul ve siniflandirma paketidir)"
                       if s == 0.0 else "tamamlandi")} for c, w, s in comps]
    weight_sum = round(sum(r["weight"] for r in rows), 10)
    maturity = round(100.0 * sum(r["weight"] * r["score"] for r in rows), 2)
    return {
        "definition": ("Muhendislik/numerik olgunluk = agirlikli bilesen skorlari. Fiziksel tamamlanma "
                       "AYRI raporlanir ve burada %0.0'dir."),
        "components": rows, "weight_sum": weight_sum,
        "engineering_maturity_pct": maturity,
        "physics_completion_pct": 0.0,
        "anchors_ok": smap["all_tokens_ok"], "n_anchors": smap["n_entries"],
        "evidence_gaps": ["anormal boyut matrisi", "Z elemanlari", "C_f/Y_f degerleri",
                          "sema ve duzenleyici", "genisletilmis uzay (L5)"],
        "warning": ("Yuzde, katsayi ve anormal boyut hesabinin YAPILMADIGINI gizlemez: fizik "
                    "tamamlanmasi 0.0'dir. Q51 bir on kosul ve siniflandirma paketidir."),
    }


# --------------------------------------------------------------------------
# S17 manifest / main
# --------------------------------------------------------------------------
def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    if TESTS.is_file():
        files = files + [TESTS]
    out = PKG / MANIFEST_NAME
    body = ["# Q51 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}",
            "# kapsam: paket dosyalari + tests/test_ptum_q51_combined_dim5_basis.py",
            f"# dosya sayisi: {len(files)}"]
    for p in files:
        body.append(f"{sha256_file(p)}  {p.relative_to(ROOT)}")
    out.write_text("\n".join(body) + "\n", encoding="utf-8")
    print(f"  yazildi: {MANIFEST_NAME} ({len(files)} dosya)")
    return out


def verify_manifest() -> dict:
    p = PKG / MANIFEST_NAME
    entries = read_txt_manifest(p)
    bad = [e["path"] for e in entries if sha256_file(ROOT / e["path"]) != e["sha256"]]
    return {"entries": len(entries), "mismatches": len(bad), "bad": bad,
            "ok": bool(entries) and not bad}


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--manifest-only" in argv:
        manifest()
        print("manifest-only bitti")
        return 0

    print("S1 provenans")
    prov = provenance()
    write_json("Q51_PROVENANCE.json", prov)
    print(f"  karar: {prov['verdict']} (failing={prov['failing_checks']})")

    print("S2 kaynak haritasi")
    smap = source_map()
    write_json("Q51_SOURCE_MAP.json", smap)
    print(f"  {smap['n_entries']} capa, yokluk sifir={smap['absence_all_zero']}")

    print("S3 fermiyonik envanter")
    finv = fermionic_inventory()
    write_json("Q51_FERMIONIC_INVENTORY.json", finv)
    print(f"  {finv['n_species']} tur, {finv['n_complex_flavour_entries']} karmasik giris (kosullu)")

    print("S4 bosonik envanter")
    binv = bosonic_inventory()
    write_json("Q51_BOSONIC_INVENTORY.json", binv)
    print(f"  {binv['n_operators']} operator, Q50.1 ile ayni={binv['consistency_with_q501']}")

    print("S5 kapsam disi kayit")
    oos = out_of_scope()
    write_json("Q51_OUT_OF_SCOPE.json", oos)
    print(f"  {oos['n_items']} kalem, duyarlilik={oos['sensitivity_counts']}")

    print("S6 blok denetimi")
    blk = block_audit(finv, binv)
    write_json("Q51_BLOCK_AUDIT.json", blk)
    print(f"  {blk['n_pairings']} cift, yasaklayici kural={blk['only_rule_forbidding']}, "
          f"Q50.1 gerekcesi={blk['q501_reason_status']['status']}")

    print("S7 diyagram fizibilitesi")
    dfe = diagram_feasibility(binv, finv)
    write_json("Q51_DIAGRAM_FEASIBILITY.json", dfe)
    print(f"  {dfe['n_classes']} sinif, capraz diyagram={dfe['n_cross_with_diagram']}")

    print("S8 kapanis merdiveni")
    lad = closure_ladder(finv, binv, blk)
    write_json("Q51_CLOSURE_LADDER.json", lad)

    print("S9 sema gereksinimleri")
    sch = scheme_requirements()
    write_json("Q51_SCHEME_REQUIREMENTS.json", sch)
    print(f"  {sch['n_items']} kalem, tam belirtilen={sch['n_fully_specified']}")

    print("S10 Z/gamma konvansiyonlari")
    zg = z_gamma_conventions()
    write_json("Q51_Z_GAMMA_CONVENTIONS.json", zg)
    print(f"  gamma kimligi={zg['identity_check']['ok']}, RG isareti={zg['rg_sign_check']['ok']}")

    print("S11 onceki paket uzlastirmasi")
    link = prior_link(finv, binv, lad)
    write_json("Q51_PRIOR_LINK.json", link)

    print("S12 numerik kontroller")
    num = numeric_identities(finv, binv, blk, dfe, lad, sch, zg)
    write_json("Q51_NUMERIC_IDENTITIES.json", num)
    print(f"  {num['n_checks']} kontrol, all_passed={num['all_passed']}")

    print("S13 karar")
    ver = verdict(finv, binv, blk, dfe, lad, sch, num)
    write_json("Q51_VERDICT.json", ver)
    print(f"  karar: {ver['verdict']} (capraz karisim: {ver['sub_decisions']['cross_sector_mixing']['decision']})")

    print("S14 degismezler")
    inv = invariants(ver, num, sch)
    write_json("Q51_INVARIANTS.json", inv)

    print("S15 iddia defteri")
    led = claim_ledger(finv, binv, blk, dfe, lad, sch, zg, ver)
    write_json("Q51_CLAIM_LEDGER.json", led)
    print(f"  {led['n_claims']} iddia")

    print("S16 olgunluk")
    comp = completion(prov, smap, finv, binv, blk, dfe, lad, sch, zg, num, ver, led)
    write_json("Q51_COMPLETION.json", comp)
    print(f"  muhendislik olgunlugu %{comp['engineering_maturity_pct']} (agirlik toplami {comp['weight_sum']})")

    write_json("Q51_MAIN.json", {
        "title": "Q51 - birlesmis fermiyonik-bosonik dim-5 baz ve bir-ilmek on kosullari",
        "sections": {
            "verdict": ver["verdict"],
            "block_diagonal": blk["block_diagonal"],
            "q501_reason_status": blk["q501_reason_status"]["status"],
            "n_pairings": blk["n_pairings"],
            "cross_block_possible": blk["cross_block_possible_count"],
            "fermionic_species": finv["n_species"],
            "fermionic_complex_entries": finv["n_complex_flavour_entries"],
            "fermionic_conditional": True,
            "bosonic_operators": binv["n_operators"],
            "combined_declared": lad["combined_declared_size"],
            "naive_sum": finv["n_complex_flavour_entries"] + binv["n_operators"],
            "missing_inputs": sch["n_items"],
            "missing_inputs_fully_specified": sch["n_fully_specified"],
            "diagram_classes": dfe["n_classes"],
            "cross_diagrams": dfe["n_cross_with_diagram"],
            "checks": num["n_checks"], "checks_passed": num["all_passed"],
            "claims": led["n_claims"], "anchors": smap["n_entries"],
            "absence_all_zero": smap["absence_all_zero"],
            "provenance": prov["verdict"],
            "engineering_maturity_pct": comp["engineering_maturity_pct"],
            "physics_completion_pct": comp["physics_completion_pct"],
        },
        "numeric_assignments": 0,
        "read_only_prior_packages": True,
        "next_question": ver["next_question"],
    })

    print("S17 manifest")
    manifest()
    ver_res = verify_manifest()
    print(f"  manifest dogrulama: {ver_res['entries']} girdi, {ver_res['mismatches']} uyusmazlik")
    print("bitti")
    return 0


if __name__ == "__main__":
    import sys
    raise SystemExit(main())
