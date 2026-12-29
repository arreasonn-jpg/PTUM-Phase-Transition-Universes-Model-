#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q52 - cross-sector operator mixing: selection rules and one-loop feasibility.

Independent re-audit of Q51's rule R7 ("external fermion leg count is preserved
because every vertex carries 0 or 2 fermion legs").  The rule is NOT assumed.

Findings encoded here:
  * R7 as stated is WITHDRAWN: its premise does not imply its conclusion, because a
    pair of fermion legs can be contracted internally (4-fermion -> bilinear), so the
    external fermion leg count is not conserved in general; only its parity is.
  * No established symmetry distinguishes the two blocks (F, parity, psi-parity, CP,
    gauge, Lorentz all agree), so no pair may be labelled FORBIDDEN_BY_ESTABLISHED_SYMMETRY.
  * Same-dimension (dim-5 -> dim-5) cross mixing is excluded only by the counterterm /
    1PI external-leg matching argument, which is a DEFINITION of the anomalous-dimension
    matrix, not a symmetry.  It is recorded with its own evidence level.
  * The psi equation of motion in main.tex:2096-2102 contains -O_SM/Lambda, so the two
    sectors are NOT dynamically independent; this is an EOM/matching relation, not an
    ADM entry, and it is recorded as a separate channel.
  * No coefficient, Z, gamma or beta entry is produced anywhere.

Read-only with respect to every earlier package.  Writes only inside
validation/v2.7.19_q52_cross_sector_mixing_feasibility/.

ASCII only.  Standard library only.  Never imports an earlier package module.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.19_q52_cross_sector_mixing_feasibility"
TEX = ROOT / "main.tex"
SIM = ROOT / "ptum_task1_simulation.py"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
TESTS = ROOT / "tests/test_ptum_q52_cross_sector_mixing.py"

PRIOR = {
    "o45": ROOT / "validation/v2.7.10_o45_scientific_closure",
    "o46": ROOT / "validation/v2.7.11_o46_psi_seed_admissibility",
    "o47": ROOT / "validation/v2.7.12_o47_z2_source_reconciliation",
    "q47": ROOT / "validation/v2.7.13_q47_cf_provenance",
    "q48": ROOT / "validation/v2.7.14_q48_osm_renormalized_definition",
    "q49": ROOT / "validation/v2.7.15_q49_one_loop_operator_renormalization",
    "q50": ROOT / "validation/v2.7.16_q50_psi_dim5_bosonic_basis",
    "q501": ROOT / "validation/v2.7.17_q501_gauge_invariant_basis_correction",
    "q51": ROOT / "validation/v2.7.18_q51_combined_dim5_basis_prerequisites",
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
    "q51": ("Q51_SHA256_MANIFEST.txt", 27),
}

MANIFEST_NAME = "Q52_SHA256_MANIFEST.txt"
SCHEMA = "ptum.q52/v1.0"

Q51_HEAD = "af1b918"
Q51_PARENT = "515ba28"
Q50_HEAD = "1a4179c"
Q50_BASE = "329acaf"
Q49_COMMIT = "00d3a4f"

EXPECT_HASH = {
    "tex": "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa",
    "sim": "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9",
    "prereg": "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d",
}

FROZEN = {
    "pr_36": "OPEN", "pr_37": "DRAFT",
    "gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL", "gate_9": "NOT MET",
    "stage_5": "CLOSED", "p01": "NOT STARTED", "s1": "SUSPENDED_PENDING_PREREQUISITE",
    "q47_verdict": "OPERATOR_NOT_PHYSICALLY_SPECIFIED",
    "q48_verdict": "RENORMALIZATION_INCOMPLETE",
    "q49_verdict": "SYMBOLIC_STRUCTURE_ONLY",
    "q50_verdict": "COMPLETE_BOSONIC_DIM5_BASIS",
    "q501_verdict": "Q50_BASIS_CORRECTED",
    "q51_verdict": "COMBINED_BASIS_PARTIAL",
}

VERDICT_OPTIONS = (
    "CROSS_SECTOR_MIXING_FORBIDDEN_BY_ESTABLISHED_SYMMETRY",
    "CROSS_SECTOR_MIXING_POSSIBLE",
    "DIAGRAM_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED",
    "CROSS_SECTOR_MIXING_COMPUTED",
    "INSUFFICIENT_CANONICAL_INPUTS",
)

# decision vocabulary requested for the pair matrix
PAIR_LABELS = (
    "FORBIDDEN_BY_ESTABLISHED_SYMMETRY",
    "POSSIBLE_BY_SYMMETRY",
    "DIAGRAM_TOPOLOGY_POSSIBLE",
    "NOT_ASSESSED",
    "COMPUTED",
)

EVIDENCE_LEVELS = (
    "COMPUTED",
    "ESTABLISHED_MATHEMATICS",
    "ESTABLISHED_ARGUMENT_NOT_FORMALISED",
    "DEFINITIONAL",
    "HEURISTIC",
    "NOT_ESTABLISHED",
)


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
    for key, sha in (("q51_head", Q51_HEAD), ("q51_parent", Q51_PARENT),
                     ("q50_head", Q50_HEAD), ("q50_base", Q50_BASE),
                     ("q49_commit", Q49_COMMIT)):
        resolved = git("rev-parse", "--short", sha).strip()
        ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"],
                                  cwd=str(ROOT), capture_output=True).returncode == 0
        checks[f"{key}_present"] = {"observed": resolved or None, "expected": sha,
                                     "is_ancestor_of_head": ancestor,
                                     "match": resolved == sha and ancestor,
                                     "note": "sabit SHA'ya capalanir; HEAD ile karsilastirilmaz"}

    parent = git("rev-parse", "--short", f"{Q51_HEAD}^").strip()
    checks["q51_parent_is_q501"] = {"observed": parent, "expected": Q51_PARENT,
                                    "match": parent == Q51_PARENT}

    scope = {}
    for key, sha in (("q51_scope", Q51_HEAD), ("q50_scope", Q50_BASE)):
        rows = [ln for ln in git("show", "--name-status", "--format=", sha).splitlines() if ln.strip()]
        scope[key] = (sum(1 for ln in rows if ln.startswith("A")),
                      sum(1 for ln in rows if ln.startswith("M")),
                      sum(1 for ln in rows if ln.startswith("D")))
    checks["q51_change_scope"] = {"observed": scope["q51_scope"], "expected": (28, 0, 0),
                                  "match": scope["q51_scope"] == (28, 0, 0)}
    checks["q50_change_scope"] = {"observed": scope["q50_scope"], "expected": (24, 0, 0),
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
        "note": "dokuz paket (Q51 dahil) yalnizca okunur",
    }

    q51_ver = json.loads((PRIOR["q51"] / "Q51_VERDICT.json").read_text(encoding="utf-8"))
    checks["q51_verdict_recorded"] = {"observed": q51_ver["verdict"],
                                      "expected": FROZEN["q51_verdict"],
                                      "match": q51_ver["verdict"] == FROZEN["q51_verdict"]}
    checks["q51_cross_decision_recorded"] = {
        "observed": q51_ver["sub_decisions"]["cross_sector_mixing"]["decision"],
        "expected": "FORBIDDEN_ALL_PAIRINGS",
        "match": q51_ver["sub_decisions"]["cross_sector_mixing"]["decision"] == "FORBIDDEN_ALL_PAIRINGS"}

    q501_ver = json.loads((PRIOR["q501"] / "Q50_1_VERDICT.json").read_text(encoding="utf-8"))
    checks["q501_verdict_recorded"] = {"observed": q501_ver["verdict"],
                                       "expected": FROZEN["q501_verdict"],
                                       "match": q501_ver["verdict"] == FROZEN["q501_verdict"]}
    q49_basis = json.loads((PRIOR["q49"] / "Q49_OPERATOR_BASIS.json").read_text(encoding="utf-8"))
    checks["q49_basis_recorded"] = {
        "observed": {"species": q49_basis["n_operators"],
                     "complex": q49_basis["flavour_counting"]["total_complex_operators"]},
        "expected": {"species": 3, "complex": 27},
        "match": q49_basis["n_operators"] == 3
        and q49_basis["flavour_counting"]["total_complex_operators"] == 27}
    q48_main = json.loads((PRIOR["q48"] / "Q48_MAIN.json").read_text(encoding="utf-8"))
    checks["q48_verdict_recorded"] = {"observed": q48_main["q48_verdict"],
                                      "expected": FROZEN["q48_verdict"],
                                      "match": q48_main["q48_verdict"] == FROZEN["q48_verdict"]}

    inv = json.loads((PRIOR["q51"] / "Q51_INVARIANTS.json").read_text(encoding="utf-8"))
    checks["frozen_invariants"] = {
        "observed_gate_status": inv["gate_status"], "observed_stage_5": inv["stage_5"],
        "observed_p01": inv["p01"], "observed_s1": inv["s1_status"],
        "match": (inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                         "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
                  and inv["stage_5"] == "CLOSED" and inv["p01"] == "NOT STARTED"
                  and inv["s1_status"] == FROZEN["s1"])}

    failing = [k for k, v in checks.items() if not v.get("match")]
    return {
        "q51_head": Q51_HEAD, "q51_parent": Q51_PARENT, "q50_head": Q50_HEAD,
        "q50_base": Q50_BASE, "q49_commit": Q49_COMMIT,
        "q52_parent": Q51_HEAD,
        "checks": checks, "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "DOGRULANMADI",
        "separation_note": ("Bu dosya yalnizca depo duzeyi dogrulama icerir; hicbir fiziksel iddia "
                            "bu dosyaya dayandirilmaz (Q52 MD 'PROVENANS_VE_DEGISMEZLER_Q52.md')."),
        "read_only_policy": "Q52 hicbir onceki paket dosyasini yazmaz; yalnizca okur.",
    }


# --------------------------------------------------------------------------
# S2 source map
# --------------------------------------------------------------------------
ANCHOR_SPECS = [
    ("Q52-S01", "gauge_group", "We take the gauge group to be", 0, 3,
     [r"SU(3)_c\times SU(2)_L\times U(1)_Y", r"Q_{\rm em}=T_3+Y"]),
    ("Q52-S02", "three_generations", "fermion generations, and no right-handed neutrino", 1, 1,
     ["three", "fermion generations"]),
    ("Q52-S03", "fermion_representations", r"Q_L & \mathbf 3 & \mathbf 2 & 1/6", 0, 8,
     [r"L_L & \mathbf 1 & \mathbf 2 & -1/2", r"e_R & \mathbf 1 & \mathbf 1 & -1"]),
    ("Q52-S04", "psi_equation_of_motion", r"\Box\psi", 2, 8,
     [r"m_\psi^2", r"\lambda_\psi\psi^3", r"g_{\psi H}\psi H^\dagger H",
      r"\frac{\mathcal O_{\rm SM}}{\Lambda}=0"]),
    ("Q52-S05", "higgs_equation", "The Higgs equation, treating", 1, 8,
     ["independent", r"H^\dagger"]),
    ("Q52-S06", "psi_sm_operator", r"\mathcal{O}_{\rm SM}={}&", 0, 5,
     [r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R", r"\bar L_L C_e H e_R",
      r"\mathrm{h.c.}"]),
    ("Q52-S07", "psi_sm_lagrangian", r"\mathcal{L}_{\psi{\rm SM}}^{(5)}", 0, 3,
     [r"\psi", r"\Lambda"]),
    ("Q52-S08", "flavour_matrices_C", "where $C_{u,d,e}$ are dimensionless flavour matrices", 0, 2,
     ["dimensionless", "flavour matrices"]),
    ("Q52-S09", "diagonal_coefficient", "C_{f,ii}=c^S_{fi}+i c^P_{fi}", 2, 4,
     ["single-flavour mass basis", "diagonal"]),
    ("Q52-S10", "psi_ff_yukawa", r"y^S_{\psi f}&=\frac{c^S_{fi}v}", 1, 1,
     [r"y^P_{\psi f}", r"\gamma_5"]),
    ("Q52-S11", "cp_even_ensemble", "CP-even equilibrium ensemble", 0, 2,
     [r"\langle\bar f i\gamma_5 f\rangle_T", "ideal-gas"]),
    ("Q52-S12", "fermion_operator_odd_in_psi", "dimension-five fermion operator is odd in", 0, 3,
     ["generation-universal", "Yukawa", "odd"]),
    ("Q52-S13", "flavour_textures_unspecified",
     "has not been demonstrated because the flavour matrices", 0, 2,
     ["mixing constraints", "unspecified"]),
    ("Q52-S14", "z2_explicit_breaking", "The real-\\(\\psi\\) scalar truncation has a", 0, 4,
     [r"\mathbb{Z}_2", r"\psi\to-\psi", "explicitly broken"]),
    ("Q52-S15", "z2_spontaneous", r"\psi_{\rm min}=\pm\sqrt{-m_{\rm eff}^2/\lambda_\psi}", 6, 2,
     ["domain-wall", "Z_2"]),
    ("Q52-S16", "dimension_table", r"=[g_{\psi H}]=[\lambda_H]=[Y_f]=[C_f]", 8, 2,
     [r"[C_f]", "dimension-five EFT interaction"]),
    ("Q52-S17", "sm_yukawa_potential", r"\bar Q_LY_dHd_R", 0, 5,
     [r"\bar Q_LY_u\widetilde H u_R", r"\bar L_LY_eHe_R", r"\mathrm{h.c.}"]),
    ("Q52-S18", "yukawa_3x3", "are dimensionless complex", 0, 2,
     [r"3\times3", "flavour matrices"]),
    ("Q52-S19", "covariant_field_equations", "The corresponding covariant field equations", 0, 6,
     [r"\Box\psi", r"U_{\rm tot,Y}", r"U_{{\rm SM},Y}", r"U_Y"]),
    ("Q52-S20", "fermion_equation", r"i\gamma^\mu\mathscr D_\mu f", 0, 8,
     [r"\frac{\partial U_{\rm tot,Y}}{\partial\bar f}", "independent fermions"]),
    ("Q52-S21", "ptum_operator_active", "Since the PTUM operator", 0, 4,
     [r"U_Y=\psi\mathcal O_{\rm SM}/\Lambda", "full"]),
    ("Q52-S22", "higgs_potential", r"V_H(H)=-\mu_H^2H^\dagger H+\lambda_H(H^\dagger H)^2", 0, 2,
     [r"(H^\dagger H)^2", r"\lambda_H>0"]),
    ("Q52-S23", "curvature_scope", "minimal curvature coupling", 0, 1, [r"\xi_\varphi", r"\xi_H"]),
    ("Q52-S24", "scheme_vocab_cw", "where $n_i$ counts the degrees of freedom", 0, 5,
     ["renormalization scale", "scheme-dependent constant", r"\overline{\rm MS}"]),
    ("Q52-S25", "no_eft_inputs_selected", "No EFT cutoff, renormalized", 1, 3,
     ["finite matching conditions", "fermion loops", "selected here"]),
]

ABSENCE_PATTERNS = [
    "fermion number", "lepton number", "baryon number", "Noether", "Grassmann",
    "anomalous dimension", "evanescent", "NDR", "Feynman gauge", "gauge fixing",
    "Z_{ij}", "operator mixing", "mixing matrix", "naive dimensional", r"\mathrm{CP}",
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
        "purpose": ("Q52 kaynak haritasi: psi hareket denklemi (-O_SM/Lambda terimi dahil), "
                    "Higgs denklemi, O_SM ve C_f, c^S/c^P, psi-paritesi, Z2 dallari, boyut tablosu, "
                    "sema sozcugunun kapsami"),
        "tex_sha256": sha256_file(TEX), "tex_lines": len(lines),
        "n_entries": len(entries), "all_tokens_ok": not missing, "missing_tokens": missing,
        "key_lines": {e["kind"]: e["line"] for e in entries},
        "entries": entries,
        "absence_scan": absence,
        "absence_all_zero": all(a["absent"] for a in absence),
        "absence_note": ("main.tex'te 'fermion number', 'Noether', 'Grassmann', 'anomalous dimension', "
                         "'operator mixing', 'mixing matrix', 'Z_{ij}' ve 'CP' komutu HIC gecmiyor. "
                         "Q50.1/Q51'in dayandigi 'fermiyon sayisi mod 2' ifadesi kanonik metinde "
                         "BULUNMAZ; bu, R7 denetiminin gerekcesini olusturur."),
        "decisive_anchor": {
            "kind": "psi_equation_of_motion",
            "line": entries[3]["line"],
            "why": ("psi denklemi -O_SM/Lambda terimini icerir: fermiyonik operator psi'yi "
                    "kaynaklar, yani iki sektor DINAMIK OLARAK BAGIMSIZ DEGILDIR. Bu bir EOM/esik "
                    "ilisksidir, ADM elemani degildir."),
        },
    }


# --------------------------------------------------------------------------
# S3 independent audit of R7
# --------------------------------------------------------------------------
def _topology_counterterm(n_yukawa: int) -> dict:
    """Field content of the local counterterm needed for the 'closed ring' topology.

    Operator: psi(x) Qbar_L(x) H(x) d_R(x).  The two fermion legs Qbar and d are
    joined by a chain of n Yukawa vertices; each Yukawa vertex carries one Higgs leg.
    A counterterm must absorb EVERY external leg, so its field content is fixed.
    """
    fermion_legs = 2
    higgs = 1 + n_yukawa
    dim = 1.0 + 1.5 * fermion_legs + 1.0 * higgs
    return {"n_yukawa": n_yukawa, "psi": 1, "fermion_legs": fermion_legs, "higgs": higgs,
            "mass_dimension": dim, "is_bosonic": fermion_legs == 0}


def r7_audit() -> dict:
    questions = [
        {"id": "Q1", "question": "Fermiyon paritesi gercekte neyi korur?",
         "quantity": "(-1)^{#fermiyon alani} (Z2 derecelendirme)",
         "answer": ("Her renormalize edilebilir vertex bu derecelendirmeyi korur; ancak "
                    "psi-Qbar-H-d (iki fermiyon alani) ve psi(H^dag H)^2 (sifir fermiyon alani) "
                    "AYNI +1 degerini alir. Dolayisiyla bu nicelik iki blogu AYIRT ETMEZ."),
         "values": {"fermionic_block": 1, "bosonic_block": 1},
         "distinguishes": False, "evidence_level": "ESTABLISHED_MATHEMATICS"},
        {"id": "Q2", "question": "Fermiyon sayisi (U(1)_F) korunuyor mu?",
         "quantity": "F = #fermiyon - #antifermiyon",
         "answer": ("Lagrangian'in tum vertexleri F-notr (Yukawa: -1+1=0; gauge: -1+1=0) -> U(1)_F "
                    "TAM simetri. Fakat Qbar_L H d_R icin F=0, psi(H^dag H)^2 icin F=0: AYNI. "
                    "U(1)_F de iki blogu ayirt etmez."),
         "values": {"fermionic_block": 0, "bosonic_block": 0},
         "distinguishes": False, "evidence_level": "ESTABLISHED_MATHEMATICS"},
        {"id": "Q3", "question": "Dis fermiyon bacagi sayisi etkilesimli diyagramlarda korunuyor mu?",
         "quantity": "harici fermiyon bacak sayisi",
         "answer": ("HAYIR. Bir fermiyon bacak cifti kendi arasinda kontrakte edilebilir; o zaman "
                    "harici bacak sayisi 2 azalir. Klasik ornek: dort-fermiyon operatorunun iki "
                    "bacagi bir dongu olarak kapanir ve kalani bir fermiyon bilineerine (kutle/dalga "
                    "fonksiyonu) katkida bulunur. Yani bacak sayisi degil, yalnizca PARITESI korunur."),
         "values": {"four_fermion_legs": 4, "contracted": 2, "remaining": 2},
         "distinguishes": "yalnizca parite", "evidence_level": "ESTABLISHED_MATHEMATICS"},
        {"id": "Q4", "question": "Yukawa vertex'leri fermiyonik operator eklemesindeki cizgileri kapatabilir mi?",
         "quantity": "psi Qbar H d eklemesinin iki fermiyon bacagi",
         "answer": ("Kapatma icin Qbar ile d bacagi birlesmelidir. Propagator Qbar-Q ve d-dbar "
                    "ciftlerini baglar; Qbar ile d'yi dogrudan baglayan propagator YOKTUR. Bunlari "
                    "tek bir Yukawa vertex'i birlestirebilir, ama o vertex bir H bacagi daha verir. "
                    "Kapanma mumkundur; ancak karisiterim TUM harici bacaklari sogurmak zorunda "
                    "oldugu icin iki fermiyon bacagi karisiterimde KALIR."),
         "values": _topology_counterterm(3),
         "distinguishes": "hayir (ama sonuc fermiyonik kalir)",
         "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED"},
        {"id": "Q5", "question": "Kapali fermiyon donguleri bosonik dis alanlara katki uretebilir mi?",
         "quantity": "fermiyon dongusu -> bosonik operator",
         "answer": ("EVET: fermiyon dongusu psi F^2 (Q51 D4) veya psi(H^dag H)^2 gibi tamamen bosonik "
                    "operatorler uretebilir. Ancak bu, BOSONIK bir eklemeden (0 harici fermiyon) "
                    "kaynaklanir; 2 harici fermiyon bacagi olan bir amplitudun diverjansini 0 bacakli "
                    "bir operatore cevirmez."),
         "values": {"bosonic_from_fermion_loop": True, "converts_2_leg_to_0_leg": False},
         "distinguishes": "hayir", "evidence_level": "ESTABLISHED_MATHEMATICS"},
        {"id": "Q6", "question": "Operator karisiminin gerektirdigi gercek secim kurallari nelerdir?",
         "quantity": "1PI karsiterim yapisi",
         "answer": ("(i) Ayni boyutlu operator karisimi, 1PI Green fonksiyonunun diverjansi olarak "
                    "TANIMLANIR; karsiterim o amplitudun TUM harici bacaklarini tasimak zorundadir. "
                    "(ii) Bu bir SIMETRI degil, karisim matrisinin TANIMIDIR. (iii) Fermiyon cifti "
                    "kontraksiyonlari ALT-noktali fonksiyonlara katki verir; bu ADM karisimi degildir, "
                    "ama Higgs vakum beklenti degeri alindiginda fiziksel olarak ONEMLIDIR (esik "
                    "eslestirmesi). (iv) Simetri tabanli kurallar (F, parite, gauge, Lorentz) bu "
                    "ciftleri ayirt ETMEZ."),
         "values": {"symmetry_rules_distinguishing": 0, "definitional_rule": "counterterm_matching"},
         "distinguishes": "tanim duzeyinde", "evidence_level": "DEFINITIONAL"},
    ]

    counterexample = {
        "id": "CX1",
        "name": "dort-fermiyon -> fermiyon bilineeri (bacak sayisi korunmaz)",
        "structure": "(fbar Gamma f)(fbar Gamma f) eklemesi; iki bacak bir dongu olarak kapanir",
        "leg_count_before": 4, "leg_count_after": 2, "delta": -2,
        "consequence": ("R7'nin 'harici fermiyon bacagi sayisi korunur' ifadesi GENEL OLARAK "
                        "YANLISTIR. R7'nin dayandigi oncul ('her vertex 0 veya 2 fermiyon bacagi "
                        "tasir') bu sonucu GEREKTIRMEZ."),
        "evidence_level": "ESTABLISHED_MATHEMATICS",
        "note": ("Bu, R7'nin ETIKET olarak geri cekilmesinin gerekcesidir. Yine de dim-5 -> dim-5 "
                 "karisimi icin ayri bir arguman (karsiterim bacak eslesmesi) kaydedilir."),
    }

    topology = [_topology_counterterm(n) for n in range(0, 5)]
    topology_ok = all(not t["is_bosonic"] for t in topology)

    return {
        "purpose": ("Q51 R7 kuralinin BAGIMSIZ denetimi: oncul, sonuc ve alti alt soru. R7 "
                    "kanitlanmis kabul EDILMEZ."),
        "q51_rule": {
            "id": "R7",
            "statement": ("Her vertex 0 veya 2 fermiyon bacagi tasir; bu nedenle karsiterim ayni "
                          "harici alan icerigine sahip olmalidir."),
            "q51_label": "FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS",
            "premise": "her vertex 0 veya 2 fermiyon bacagi tasir",
            "conclusion": "harici fermiyon bacak sayisi korunur -> 2 vs 0 karisamaz",
            "status": "WITHDRAWN_AS_STATED",
            "why_withdrawn": ("Oncul dogrudur ama sonucu GEREKTIRMEZ: bacak cifti kontrakte "
                              "edilebilir (CX1), o zaman bacak sayisi 2 azalir. Yalnizca parite "
                              "korunur; parite ise iki blokta aynidir (Q1)."),
        },
        "six_questions": questions,
        "n_questions": len(questions),
        "counterexample": counterexample,
        "constructive_topology": {
            "id": "T1",
            "name": "halka topolojisi: Qbar ve d bacaklarini Yukawa zinciriyle birlestirme",
            "operator": r"\psi(x)\bar Q_L(x) H(x) d_R(x)",
            "construction": ("Qbar ve d bacaklarini n Yukawa vertex'inden olusan bir zincirle "
                             "birlestir; her vertex bir H bacagi verir. Karsiterim TUM harici "
                             "bacaklari tasimalidir."),
            "table": topology,
            "all_counterterms_fermionic": topology_ok,
            "conclusion": ("n=0..4 icin karisiterim HER ZAMAN iki fermiyon bacagi tasir; hicbir n "
                           "degeri bosonik bir karisiterim vermez. Dolayisiyla dim-5 fermiyonik -> "
                           "dim-5 bosonik ADM girisi bu topoloji ailesinden CIKMAZ."),
            "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED",
            "limit": ("Bu, topolojinin YOKLUGUNU gosteren bir alan sayimi argumanidir; sifirdan "
                      "farkli bir diverjans HESABI degildir."),
        },
        "symmetry_search": {
            "candidates_tested": ["U(1)_F", "mod-2 fermiyon paritesi", "psi-paritesi", "CP",
                                  "gauge temsili", "Lorentz yapisi"],
            "n_distinguishing": 0,
            "conclusion": ("Bu calismada iki blogu ayirt eden HICBIR kurulmus simetri bulunmadi. "
                           "Bu nedenle hicbir cift FORBIDDEN_BY_ESTABLISHED_SYMMETRY etiketi ALAMAZ."),
        },
        "replacement_rule_installed": False,
        "replacement_rule_note": ("R7'nin yerine yeni bir KURAL konulmadi. Yalnizca (a) karisim "
                                  "matrisinin TANIMI (karsiterim bacak eslesmesi) ve (b) topoloji "
                                  "T1'in alan sayimi ayri ayri kaydedildi; ikisi de simetri degildir."),
        "label_withdrawn": "FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS",
        "q51_nine_of_nine_status": "UNVERIFIED_RECLASSIFIED_AS_NOT_ASSESSED",
        "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED",
    }


# --------------------------------------------------------------------------
# S4 pair matrix (3 fermionic species x 9 bosonic operators = 27)
# --------------------------------------------------------------------------
FERMIONIC = [
    {"id": "F_d", "latex": r"(\psi/\Lambda)\bar Q_L C_d H d_R", "species": "down-type",
     "fermion_fields": 2, "cp": "c^S (skaler, CP-even) + c^P (pseudoskalar, CP-odd)",
     "interactions": ["Yukawa Q_L-H-d_R", "gauge SU(3) x SU(2) x U(1)", "psi fbar f (c^S)",
                      "psi fbar i gamma5 f (c^P)"]},
    {"id": "F_u", "latex": r"(\psi/\Lambda)\bar Q_L C_u \widetilde H u_R", "species": "up-type",
     "fermion_fields": 2, "cp": "c^S (skaler, CP-even) + c^P (pseudoskalar, CP-odd)",
     "interactions": ["Yukawa Q_L-Htilde-u_R", "gauge SU(3) x SU(2) x U(1)", "psi fbar f (c^S)",
                      "psi fbar i gamma5 f (c^P)"]},
    {"id": "F_e", "latex": r"(\psi/\Lambda)\bar L_L C_e H e_R", "species": "lepton",
     "fermion_fields": 2, "cp": "c^S (skaler, CP-even) + c^P (pseudoskalar, CP-odd)",
     "interactions": ["Yukawa L_L-H-e_R", "gauge SU(2) x U(1)", "psi fbar f (c^S)",
                      "psi fbar i gamma5 f (c^P)"]},
]

BOSONIC = [
    {"id": "A1", "latex": r"\psi (H^\dagger H)^2", "class": "higgs_portal_extension", "psi_power": 1},
    {"id": "G1", "latex": r"\psi G^A_{\mu\nu}G^{A\mu\nu}", "class": "gauge_field_strength", "psi_power": 1},
    {"id": "G2", "latex": r"\psi G^A_{\mu\nu}\widetilde G^{A\mu\nu}", "class": "gauge_dual", "psi_power": 1},
    {"id": "W1", "latex": r"\psi W^I_{\mu\nu}W^{I\mu\nu}", "class": "gauge_field_strength", "psi_power": 1},
    {"id": "B1", "latex": r"\psi B_{\mu\nu}B^{\mu\nu}", "class": "gauge_field_strength", "psi_power": 1},
    {"id": "W2", "latex": r"\psi W^I_{\mu\nu}\widetilde W^{I\mu\nu}", "class": "gauge_dual", "psi_power": 1},
    {"id": "B2", "latex": r"\psi B_{\mu\nu}\widetilde B^{\mu\nu}", "class": "gauge_dual", "psi_power": 1},
    {"id": "M1", "latex": r"\psi^3 H^\dagger H", "class": "multi_psi", "psi_power": 3},
    {"id": "M2", "latex": r"\psi^5", "class": "multi_psi", "psi_power": 5},
]

MISSING = ["C_f (boyut/texture/deger)", "Y_f degerleri", "g, g_s, g' degerleri",
           "Lambda degeri", "mu / esik", "duzenleyici + sema", "gamma_5 recetesi",
           "evanescent taban", "alan Z'leri"]


def pair_matrix() -> dict:
    rows = []
    n = 0
    for f in FERMIONIC:
        for b in BOSONIC:
            n += 1
            rows.append({
                "id": f"P{n:02d}",
                "fermionic": f["id"], "bosonic": b["id"],
                "fermionic_latex": f["latex"], "bosonic_latex": b["latex"],
                "fermion_class": f["species"], "boson_class": b["class"],
                "mass_dimension": {"fermionic": 5, "bosonic": 5, "equal": True},
                "gauge": {"fermionic": "SU(3) x SU(2) x U(1) singleti", "bosonic": "singlet",
                          "both_singlets": True},
                "lorentz": {"fermionic": "skaler (fbar ... f)", "bosonic": "skaler",
                            "both_scalars": True},
                "cp": {"fermionic": f["cp"],
                       "bosonic": ("CP(psi) metinde tanimsiz: iki kosullu dal (Q50.1, Q51)"),
                       "distinguishes": False},
                "psi_parity": {"fermionic": -1, "bosonic": -1, "equal": True},
                "other_defined_symmetries": {"U(1)_F": [0, 0], "mod2_fermion_parity": [1, 1]},
                "relevant_interactions": f["interactions"],
                "possible_topology": ("ayni boyutlu (dim-5) karsiterim: T1 alan sayimi bosonik "
                                      "karsiterim vermiyor; kontraksiyon kanallari icin bkz. "
                                      "Q52_CHANNEL_TABLE.json"),
                "lowest_possible_loop_order": None,
                "required_missing_inputs": MISSING,
                "decision": "NOT_ASSESSED",
                "decision_basis": "COUNTERTERM_MATCHING_DEFINITIONAL",
                "symmetry_forbidding": None,
                "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED",
                "adm_entry_computed": False,
                "note": ("Simetri tabanli bir yasak YOK; etiket bu yuzden NOT_ASSESSED. Karisim "
                         "matrisi tanimi geregi ayni boyutlu capraz giris beklenmez, ama bu bir "
                         "SIMETRI kaniti degildir."),
            })
    labels = {}
    for r in rows:
        labels[r["decision"]] = labels.get(r["decision"], 0) + 1
    return {
        "purpose": ("Uc fermiyonik tur x dokuz bosonik operator = 27 cift. Her cift icin boyut, "
                    "gauge, Lorentz, CP, psi-paritesi, etkilesimler, topoloji, eksik girdiler ve "
                    "TEK bir karar kaydedilir."),
        "fermionic_species": [f["id"] for f in FERMIONIC],
        "bosonic_operators": [b["id"] for b in BOSONIC],
        "n_pairs": len(rows),
        "pairs": rows,
        "label_counts": labels,
        "labels_requested": list(PAIR_LABELS),
        "n_computed": labels.get("COMPUTED", 0),
        "n_forbidden_by_established_symmetry": labels.get("FORBIDDEN_BY_ESTABLISHED_SYMMETRY", 0),
        "n_possible": labels.get("POSSIBLE_BY_SYMMETRY", 0),
        "n_topology_possible": labels.get("DIAGRAM_TOPOLOGY_POSSIBLE", 0),
        "n_not_assessed": labels.get("NOT_ASSESSED", 0),
        "q51_pair_mapping": {
            "Q51-P1 (F_d<->A1)": ["P01"], "Q51-P2 (F_u<->A1)": ["P10"],
            "Q51-P3 (F_e<->A1)": ["P19"], "Q51-P4 (F_d<->psiHH, dim-3)": ["CH2"],
            "Q51-P5 (F_d<->G1)": ["P02"], "Q51-P6 (F_u<->W1)": ["P13"],
            "Q51-P7 (F_e<->B1)": ["P23"],
            "Q51-P8 (CP-odd fermionic<->dual gauge)": ["P03", "P06", "P08", "P12", "P15", "P17",
                                                       "P21", "P24", "P26"],
            "Q51-P9 (F_d<->M2)": ["P09"],
        },
        "q51_nine_pairs_inside_matrix": ["P01", "P02", "P03", "P06", "P08", "P09", "P10", "P13",
                                         "P19", "P23"],
        "statement": ("27 ciftin tamami NOT_ASSESSED: hicbiri kurulmus bir simetriyle yasaklanmis "
                      "degildir ve hicbiri hesaplanmamistir. Bu, Q51'in '9/9 yasak' sonucunun "
                      "DOGRULANMADIGI anlamina gelir."),
    }


def channel_table() -> dict:
    channels = [
        {"id": "CH1", "name": "vev indirgemesi: dim-5 fermiyonik -> dim-4 psi fbar f",
         "before": r"(\psi/\Lambda)\bar Q_L C_d H d_R", "after": r"\psi\bar f (y^S + i y^P\gamma_5) f",
         "dim_before": 5, "dim_after": 4, "loop_order": 0, "is_uv_mixing": False,
         "channel_status": "OPEN_UNCOMPUTED",
         "evidence": "main.tex:2160-2173 (kanonik ifade)",
         "missing_inputs": ["v", "C_f", "y^S/y^P", "esik eslestirme semasi"],
         "note": ("Agac duzeyinde esik eslestirmesi; UV karisim KANITI DEGILDIR. DIM-4 sektoru "
                  "dim-5 operatorlerle karisabilir (ayni harici alan icerigi) ve hesaplanmamistir.")},
        {"id": "CH2", "name": "kontraksiyon: dim-5 fermiyonik -> dim-3 psi H^dag H",
         "before": r"(\psi/\Lambda)\bar Q_L C_d H d_R", "after": r"\psi H^\dagger H",
         "dim_before": 5, "dim_after": 3, "loop_order": 0, "is_uv_mixing": False,
         "channel_status": "OPEN_UNCOMPUTED",
         "evidence": "boyut sayimi: psi(1) + 2H(2) = 3",
         "missing_inputs": ["C_f", "Lambda", "esik eslestirme"],
         "note": ("Iki fermiyon bacagi tek bir Yukawa vertex'iyle kapatilirsa dis alan sayisi 3'e "
                  "duser; dongu olmadigi icin diverjans yoktur, yalnizca esik/matching katkisi vardir.")},
        {"id": "CH3", "name": "EOM iliskisi: psi denklemi O_SM/Lambda icerir",
         "before": r"\Box\psi - m_{\rm eff}^2\psi - \lambda_\psi\psi^3 - g_{\psi H}\psi H^\dagger H - \mathcal O_{\rm SM}/\Lambda = 0",
         "after": r"\psi \leftrightarrow \mathcal O_{\rm SM}/(\Lambda m_{\rm eff}^2)",
         "dim_before": 5, "dim_after": 5, "loop_order": None, "is_uv_mixing": False,
         "channel_status": "EOM_RELATION_EXISTS_NOT_ADM",
         "evidence": "main.tex:2096-2102 (psi denklemi)",
         "missing_inputs": ["m_eff^2 ifadesi", "Lambda", "redundant operator tabani"],
         "note": ("Iki sektor DINAMIK OLARAK BAGIMSIZ DEGILDIR: fermiyonik operator psi'yi kaynaklar. "
                  "Ancak alan yeniden tanimlamalari >= 8 alanli yapilar uretir (CH4), yani dim-5 "
                  "bazinda ADM capraz girisi dogurmaz. Bu, esik/matching icin KRITIK, ADM icin degil.")},
        {"id": "CH4", "name": "EOM alan yeniden tanimi -> dim-5 baz disi yapilar",
         "before": r"\delta\psi \propto \mathcal O_{\rm SM}/\Lambda", "after": r"\mathcal O_{\rm SM}(H^\dagger H)^2/(\Lambda m^2)",
         "dim_before": 5, "dim_after": 5, "loop_order": None, "is_uv_mixing": False,
         "channel_status": "EXCLUDED_BY_POWER_COUNTING",
         "evidence": "alan sayimi: 8 alan, iki kutle bastirmasi",
         "missing_inputs": [],
         "note": ("Kutle boyutu 5 olsa da alan sayisi 8'dir ve iki bastirma tasir; dim-5 EFT bazina "
                  "GIRMEZ. Bu yuzden psi EOM'u dim-5 capraz karisim uretmez.")},
    ]
    return {
        "purpose": ("Cift matrisinden AYRI tutulan kanal tablosu: boyut-dusuren kontraksiyonlar, "
                    "EOM iliskileri ve esik eslestirmesi. Bunlar UV karisim matrisi DEGILDIR."),
        "channels": channels, "n_channels": len(channels),
        "open_uncomputed": sum(1 for c in channels if c["channel_status"] == "OPEN_UNCOMPUTED"),
        "uv_mixing_channels": sum(1 for c in channels if c["is_uv_mixing"]),
        "statement": ("Kanal tablosu, Q51'in R7 gerekcesinin ATLADIGI olguyu kaydeder: psi denklemi "
                      "fermiyonik operatoru icerir, yani iki sektor esik duzeyinde baglidir. Bu "
                      "UV karisim DEGILDIR ve hicbir katsayi hesaplanmamistir."),
    }


# --------------------------------------------------------------------------
# S5 diagram classes
# --------------------------------------------------------------------------
DIAGRAM_CLASSES = [
    {"id": "D1", "name": "Yukawa vertex'leriyle fermiyon cizgilerinin kapanmasi (halka)",
     "vertices": [r"\bar Q_L H d_R (Yukawa)", r"(\psi/\Lambda)\bar Q_L H d_R (psi-giydirilmis)"],
     "external_fields": {"psi": 1, "fermions": 2, "higgs": 1},
     "loop_topology": "fermiyon halkasi + n Yukawa bacagi",
     "dimension_counting": "n=0..4 icin karisiterim 1 psi + 2 fermiyon + (1+n) H tasir",
     "symmetry_obstruction": "YOK (simetri yasaklamaz)",
     "missing_inputs": ["C_f", "Y_f", "Lambda", "sema"],
     "cross_sector_output_possible": False,
     "coefficient_produced": False,
     "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED"},
    {"id": "D2", "name": "Higgs dis alanlari ureten fermiyon donguleri",
     "vertices": ["Yukawa", r"\lambda_H (H^\dagger H)^2"],
     "external_fields": {"psi": 1, "fermions": 0, "higgs": 4},
     "loop_topology": "fermiyon dongusu + higgs bacaklari",
     "dimension_counting": "psi(H^dag H)^2 = 5 (bosonik eklemeden bosonik cikti)",
     "symmetry_obstruction": "YOK",
     "missing_inputs": ["C_f", "Y_f", "lambda_H"],
     "cross_sector_output_possible": False,
     "coefficient_produced": False,
     "evidence_level": "ESTABLISHED_MATHEMATICS"},
    {"id": "D3", "name": "Gauge vertex'leri iceren fermiyon donguleri",
     "vertices": ["gauge f f", "Yukawa", r"g_{\psi H}\psi^2 H^\dagger H"],
     "external_fields": {"psi": 1, "fermions": 0, "higgs": 0, "gauge": 2},
     "loop_topology": "iki ilmekli fermiyon dongusu",
     "dimension_counting": "psi F^2 = 5",
     "symmetry_obstruction": "YOK",
     "missing_inputs": ["C_f", "g, g_s, g'", "sema"],
     "cross_sector_output_possible": False,
     "coefficient_produced": False,
     "evidence_level": "ESTABLISHED_MATHEMATICS"},
    {"id": "D4", "name": "Skaler etkilesimlerle ek Higgs bacaklari",
     "vertices": [r"\lambda_\psi\psi^4", r"g_{\psi H}\psi^2H^\dagger H", r"\lambda_H(H^\dagger H)^2"],
     "external_fields": {"psi": 1, "fermions": 0, "higgs": 4},
     "loop_topology": "balik/sekiz topolojisi",
     "dimension_counting": "psi^3 H^dag H ve psi(H^dag H)^2 = 5",
     "symmetry_obstruction": "YOK",
     "missing_inputs": ["lambda_psi", "lambda_H", "g_{psi H}"],
     "cross_sector_output_possible": False,
     "coefficient_produced": False,
     "evidence_level": "ESTABLISHED_MATHEMATICS"},
    {"id": "D5", "name": "CP-tek / CP-cift ayrimi (gamma5 ve dual operatorler)",
     "vertices": [r"\psi\bar f i\gamma_5 f (c^P)", r"\psi F\widetilde F", "gauge f f"],
     "external_fields": {"psi": 1, "fermions": 2},
     "loop_topology": "tek ilmek + epsilon tensor",
     "dimension_counting": "psi F Ftilde = 5",
     "symmetry_obstruction": "YOK; gamma5 semasi secilmeden TANIMSIZ",
     "missing_inputs": ["gamma_5 recetesi", "evanescent taban", "C_f"],
     "cross_sector_output_possible": False,
     "coefficient_produced": False,
     "evidence_level": "DEFINITIONAL"},
    {"id": "D6", "name": "EOM ve IBP donusumlerinin karisim uzerindeki etkisi",
     "vertices": [r"\Box\psi (psi EOM)", r"\mathcal O_{\rm SM}/\Lambda (psi EOM terimi)"],
     "external_fields": {"psi": 2, "fermions": 2},
     "loop_topology": "yok (yeniden yazim)",
     "dimension_counting": "alan sayimi >= 8 -> dim-5 baz disi (CH4)",
     "symmetry_obstruction": "YOK; ama baz disi",
     "missing_inputs": ["redundant operator tabani", "m_eff^2 ifadesi"],
     "cross_sector_output_possible": False,
     "coefficient_produced": False,
     "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED"},
    {"id": "D7", "name": "Vev sonrasi dim-4 psi fbar f sektoru",
     "vertices": [r"\psi\bar f (y^S + i y^P\gamma_5) f", "gauge f f", "Yukawa"],
     "external_fields": {"psi": 1, "fermions": 2},
     "loop_topology": "tek ilmek (dim-4 operator karisimi)",
     "dimension_counting": "dim-4 x dim-4 -> dim-4 (psi fbar f)",
     "symmetry_obstruction": "YOK: ayni harici alan icerigi -> karisim MUMKUN",
     "missing_inputs": ["y^S, y^P", "C_f", "esik semasi", "mu"],
     "cross_sector_output_possible": True,
     "coefficient_produced": False,
     "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED"},
]


def diagram_classes() -> dict:
    rows = [{**d, "status": "REGISTERED_NOT_COMPUTED"} for d in DIAGRAM_CLASSES]
    return {
        "purpose": ("Yedi diyagram sinifi: gerekli vertexler, dis alan sayisi, dongu topolojisi, "
                    "boyut sayimi, olasi simetri engeli ve eksik girdiler."),
        "classes": rows, "n_classes": len(rows),
        "n_cross_sector_output_possible": sum(1 for d in rows if d["cross_sector_output_possible"]),
        "n_computed": 0,
        "statement": ("Diyagram CIZIMI/TOPOLOJISI ile gercek Feynman genligi hesabi ayridir. "
                      "Hicbir genlik hesaplanmadi; hicbir katsayi uretilmedi."),
    }


# --------------------------------------------------------------------------
# S6 vev reduction / low-energy matching
# --------------------------------------------------------------------------
def vev_reduction() -> dict:
    objects = [
        {"id": "V1", "name": "simetri kirilmasi oncesi dim-5 tanim", "dimension": 5,
         "expression": r"(\psi/\Lambda)\bar Q_L C_d H d_R",
         "status": "CANONICAL", "source": "main.tex:2149-2155",
         "is_uv_mixing": False,
         "note": "gauge-invariant, psi'de tek, tam tanim."},
        {"id": "V2", "name": "Higgs vev'i sonrasi etkin dim-4 etkilesim", "dimension": 4,
         "expression": r"\psi\bar f (y^S_{\psi f} + i y^P_{\psi f}\gamma_5) f",
         "status": "CANONICAL", "source": "main.tex:2160-2173",
         "is_uv_mixing": False,
         "note": ("y^S=c^S v/(sqrt2 Lambda), y^P=c^P v/(sqrt2 Lambda). Bu bir VEV indirgemesidir; "
                  "UV karisim matrisi DEGILDIR.")},
        {"id": "V3", "name": "EFT bazinda gercek UV karisim", "dimension": 5,
         "expression": r"O_i^{\rm bare}=Z_{ij}O_j^{\rm ren},\ \gamma=Z^{-1}\mu dZ/d\mu",
         "status": "NOT_COMPUTED", "source": "Q49/Q51 konvansiyonlari",
         "is_uv_mixing": True,
         "note": ("UV karisim yalnizca Z/gamma uzerinden tanimlanir. Hicbir eleman hesaplanmadi; "
                  "vev indirgemesi burada KANIT olarak KULLANILAMAZ.")},
        {"id": "V4", "name": "dusuk enerjili etkin etkilesim ve esik duzeltmesi", "dimension": 4,
         "expression": r"\mathcal L_{\rm eff}(\mu\sim v)\ \text{ile eslesme}",
         "status": "NOT_COMPUTED", "source": "main.tex:5853-5857 (EFT girdileri secilmemis)",
         "is_uv_mixing": False,
         "note": ("Esik eslestirmesi ve finite matching kosullari metinde SECILMEMIS; hesaplanmadi.")},
    ]
    return {
        "purpose": ("Vev indirgemesinin dort ayri nesne olarak ayrilmasi: dim-5 tanim, vev sonrasi "
                    "dim-4 etkin etkilesim, UV karisim, dusuk enerji eslestirmesi."),
        "objects": objects, "n_objects": len(objects),
        "dim4_structures": 6,
        "dim4_note": "3 tur (d,u,e) x {skaler (c^S), pseudoskalar (c^P)} = 6 dim-4 yapi",
        "vev_used_as_uv_mixing_proof": False,
        "separation_statement": ("Vev indirgemesi UV renormalizasyonunda operator karisimi KANITI "
                                 "olarak kullanilmadi. Dim-4 sektorun dim-5 operatorlerle karisimi "
                                 "AYRI bir hesap gerektirir ve yapilmadi."),
        "physical_consequence": ("Dusuk enerjide psi fbar f etkilesimi gozlenebilir; ancak bu, UV'de "
                                 "Z matrisinin capraz girisi oldugu anlamina GELMEZ."),
    }


# --------------------------------------------------------------------------
# S7 renormalization prerequisites (16 items)
# --------------------------------------------------------------------------
PREREQUISITES = [
    ("R01", "tam etkilesim Lagrangiyeni (dim-4 + dim-5)", "PARTIALLY_SPECIFIED", "main.tex:2149-2155, 2256-2272",
     "dim-4 SM + psi O_SM/Lambda yazili; dim-6+ ve diger skaler sektorler yok"),
    ("R02", "C_f matrislerinin tanimi ve flavour yapisi", "NOT_SPECIFIED", "main.tex:2157, 2184-2186",
     "boyut (3x3?) ve texture belirtilmemis"),
    ("R03", "psi'nin CP donusumu", "NOT_SPECIFIED", None,
     "'CP(psi)' metinde TANIMLI DEGIL (Q50.1/Q51 ile ayni)"),
    ("R04", "psi-paritesinin tam veya kirik olmasi", "PARTIALLY_SPECIFIED", "main.tex:1086-1089, 2181-2184",
     "acik kirilma (C_f != 0) ve kendiliginden kirilma dallari var; hangisinin secildigi belirtilmemis"),
    ("R05", "EFT cutoff Lambda ve Wilson normalizasyonu", "PARTIALLY_SPECIFIED", "main.tex:2154-2159, 2356",
     "1/Lambda yapisi var; Lambda degeri ve normalizasyon kosulu yok"),
    ("R06", "alan renormalizasyonlari (Z_H, Z_psi, Z_f, Z_A)", "NOT_SPECIFIED", None,
     "hicbiri tanimli degil"),
    ("R07", "dimensional regularization konvansiyonlari (dim-5 sektor)", "NOT_SPECIFIED", "main.tex:5532",
     "d=4-epsilon yalnizca skaler isi cekirdegi icin"),
    ("R08", "MS-bar operator renormalizasyon recetesi", "NOT_SPECIFIED", "main.tex:5543, 5857",
     "MS-bar yalnizca skaler CW/beta oracle icin; operator karisimi icin YOK"),
    ("R09", "gamma_5 ve CP-tek operator recetesi", "NOT_SPECIFIED", None,
     "NDR/HV main.tex'te HIC gecmiyor (yokluk taramasi 0)"),
    ("R10", "evanescent operatorlar", "NOT_SPECIFIED", None, "tanim yok"),
    ("R11", "EOM/IBP redundant operator muamelesi", "NOT_SPECIFIED", "main.tex:2096-2102",
     "psi EOM yazili ama redundant operator TABANI secilmemis"),
    ("R12", "gauge fixing ve gauge bagimsizligi kontrolleri", "NOT_SPECIFIED", None,
     "gauge-fixing / R_xi / Feynman gauge hic gecmiyor"),
    ("R13", "matching ve esik kosullari", "NOT_SPECIFIED", "main.tex:5857",
     "finite matching conditions secilmemis"),
    ("R14", "Yukawa matrisleri Y_f degerleri", "PARTIALLY_SPECIFIED", "main.tex:2256-2260",
     "3x3 karmasik yazili; degerler yok"),
    ("R15", "skaler potansiyel parametreleri", "PARTIALLY_SPECIFIED", "main.tex:2250-2253, 2096-2102",
     "isaretler ve semboller var; sayi yok"),
    ("R16", "CP-tek operatorler icin sema secimi (dual sektor)", "NOT_SPECIFIED", None,
     "psi F Ftilde icin sema yok"),
]


def prerequisites() -> dict:
    rows = [{"id": i, "item": it, "status": st, "source": src, "consequence": cons,
             "value_assigned": False} for i, it, st, src, cons in PREREQUISITES]
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    return {
        "purpose": "Gercek bir bir-ilmek hesabina gecis icin gereken 16 girdi ve durumlari.",
        "items": rows, "n_items": len(rows), "status_counts": counts,
        "n_specified": counts.get("SPECIFIED", 0),
        "n_partially_specified": counts.get("PARTIALLY_SPECIFIED", 0),
        "n_not_specified": counts.get("NOT_SPECIFIED", 0),
        "no_value_invented": True,
        "blocker_statement": ("16 kalemin hicbiri TAM belirtilmemis; 4'u kismen. Bu nedenle hicbir "
                              "Z, gamma veya beta elemani hesaplanamaz."),
        "new_vs_q51": ["R03 (psi CP donusumu)", "R04 (psi-paritesi durumu)", "R13 (matching/esik)",
                       "R16 (dual sektor sema secimi)"],
    }


# --------------------------------------------------------------------------
# S8 Q51 correction ledger
# --------------------------------------------------------------------------
def q51_correction() -> dict:
    items = [
        {"q51_claim": "Q51-L10", "topic": "mod-2 fermiyon paritesi iki blokta ayni (+1)",
         "status": "CONFIRMED", "evidence_level": "ESTABLISHED_MATHEMATICS",
         "note": "Q52 bagimsiz olarak dogruladi (N3)."},
        {"q51_claim": "Q51-L11", "topic": "U(1)_F iki blokta ayni (0)", "status": "CONFIRMED",
         "evidence_level": "ESTABLISHED_MATHEMATICS", "note": "dogru ve ayirt edici degil."},
        {"q51_claim": "Q51-L12", "topic": "psi-paritesi iki blokta ayni (-1)", "status": "CONFIRMED",
         "evidence_level": "ESTABLISHED_MATHEMATICS", "note": "dogru."},
        {"q51_claim": "Q51-L13", "topic": "R7 tek yasaklayici kuraldir",
         "status": "WITHDRAWN", "evidence_level": "NOT_ESTABLISHED",
         "note": ("R7'nin onculu sonucu gerektirmiyor; bacak cifti kontrakte edilebilir (CX1). "
                  "Q52 hicbir kurulmus simetri bulmadi.")},
        {"q51_claim": "Q51-L14", "topic": "R7 bir tam simetri degil kinematik kural",
         "status": "REVISED", "evidence_level": "NOT_ESTABLISHED",
         "note": "R7 ne simetri ne de kanitlanmis kinematik kural: yalnizca bir SEZGISELLIK."},
        {"q51_claim": "Q51-L15", "topic": "9 capraz ciftin tamami R7 ile yasaklidir",
         "status": "REVISED", "evidence_level": "NOT_ESTABLISHED",
         "note": "Q52'de 27 ciftin tamami NOT_ASSESSED olarak yeniden siniflandirildi."},
        {"q51_claim": "Q51-L16", "topic": "capraz blokta izinli cift yok",
         "status": "REVISED", "evidence_level": "NOT_ESTABLISHED",
         "note": "Izinli cift olmadigi gosterilmedi; yalnizca yasak oldugu gosterilmedi."},
        {"q51_claim": "Q51-L17", "topic": "capraz blok diyagrami yok",
         "status": "REVISED", "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED",
         "note": ("T1 alan sayimi, ayni boyutlu bosonik karisiterimin cikmadigini GOSTERIR; ancak bu "
                  "sifirdan farkli diverjans hesabi degildir ve genel bir yasaklama degildir.")},
        {"q51_claim": "Q51-L18", "topic": "karsiterim harici bacaklari tasimalidir",
         "status": "CONFIRMED", "evidence_level": "DEFINITIONAL",
         "note": ("Dogru, ama bu KARISIM MATRISININ TANIMIDIR, bir simetri degildir; Q51 bunu "
                  "'kinematik secim kurali' olarak ETIKETLEMESI yanlisti.")},
        {"q51_claim": "Q51 alt karari cross_sector_mixing=FORBIDDEN_ALL_PAIRINGS",
         "status": "CORRECTED", "evidence_level": "NOT_ESTABLISHED",
         "note": "Q52: NOT_ESTABLISHED; 27 cift NOT_ASSESSED."},
        {"q51_claim": "Q51 -L19", "topic": "psi EOM'unu dikkate almama",
         "status": "MISSED", "evidence_level": "ESTABLISHED_MATHEMATICS",
         "note": ("Q51, psi denkleminin -O_SM/Lambda terimini (main.tex:2096-2102) hic tartismadi. "
                  "Iki sektor EOM duzeyinde BAGLIDIR; bu UV karisim degildir ama esik eslestirmesi "
                  "icin kritiktir (CH3).")},
    ]
    counts = {}
    for i in items:
        counts[i["status"]] = counts.get(i["status"], 0) + 1
    return {
        "purpose": ("Q51 iddialarinin Q52 tarafindan yeniden degerlendirilmesi. Q51 paketi "
                    "DEGISTIRILMEZ; duzeltme burada kayitlidir."),
        "items": items, "n_items": len(items), "status_counts": counts,
        "q51_package_modified": False,
        "q51_main_verdict": FROZEN["q51_verdict"],
        "q51_main_verdict_affected": False,
        "why_main_verdict_unchanged": ("Q51'in ana karari (COMBINED_BASIS_PARTIAL) bazin kapanisiyla "
                                       "ilgilidir ve capraz karisim iddiasina DAYANMAZ; yalnizca alt "
                                       "karar duzeltilir."),
        "q51_sub_decision_corrected": {"field": "cross_sector_mixing.decision",
                                       "from": "FORBIDDEN_ALL_PAIRINGS",
                                       "to": "NOT_ESTABLISHED"},
        "q51_label_withdrawn": "FORBIDDEN_BY_FIELD_CONTENT_KINEMATICS",
    }


# --------------------------------------------------------------------------
# S9 numeric / symbolic checks
# --------------------------------------------------------------------------
def numeric_identities(prov, smap, r7, pairs, chans, diag, vev, prereq, corr) -> dict:
    checks = []

    def add(cid, name, ok, values=None, diff=0.0, tol=0.0, consequence=None):
        rec = {"id": cid, "name": name, "ok": bool(ok), "max_abs_diff": float(diff),
               "tolerance": float(tol), "values": values or {}}
        if consequence:
            rec["consequence"] = consequence
        checks.append(rec)

    add("N0", "27 cift, her biri TAM olarak bir etiket", pairs["n_pairs"] == 27
        and all(p["decision"] in PAIR_LABELS for p in pairs["pairs"]),
        {"n_pairs": pairs["n_pairs"], "labels": pairs["label_counts"]})

    add("N1", "kurulmus simetriyle yasaklanan cift sayisi 0",
        pairs["n_forbidden_by_established_symmetry"] == 0
        and all(p["symmetry_forbidding"] is None for p in pairs["pairs"]),
        {"n_forbidden": pairs["n_forbidden_by_established_symmetry"]},
        consequence="hicbir cift FORBIDDEN_BY_ESTABLISHED_SYMMETRY etiketi alamaz")

    add("N2", "hicbir cift COMPUTED degil (gercek diverjans hesabi yok)",
        pairs["n_computed"] == 0 and all(not p["adm_entry_computed"] for p in pairs["pairs"]),
        {"n_computed": pairs["n_computed"]})

    add("N3", "mod-2 fermiyon paritesi iki blokta ayni (+1) -> ayirt etmez",
        r7["six_questions"][0]["distinguishes"] is False,
        r7["six_questions"][0]["values"])

    add("N4", "U(1)_F iki blokta ayni (0) -> ayirt etmez",
        r7["six_questions"][1]["distinguishes"] is False, r7["six_questions"][1]["values"])

    cx = r7["counterexample"]
    add("N5", "karsi ornek: 4 fermiyon bacagi -> 2 (bacak sayisi KORUNMAZ)",
        cx["leg_count_before"] - cx["leg_count_after"] == 2 and cx["delta"] == -2,
        {"before": cx["leg_count_before"], "after": cx["leg_count_after"], "delta": cx["delta"]},
        consequence="R7'nin onculu sonucu gerektirmez -> etiket geri cekildi")

    t1 = r7["constructive_topology"]
    add("N6", "T1: n=0..4 icin karisiterim her zaman fermiyonik (2 bacak)",
        t1["all_counterterms_fermionic"]
        and all(t["fermion_legs"] == 2 for t in t1["table"]),
        {"rows": [(t["n_yukawa"], t["mass_dimension"], t["is_bosonic"]) for t in t1["table"]]})

    add("N7", "R7 geri cekildi ve yerine YENI kural konmadi",
        r7["q51_rule"]["status"] == "WITHDRAWN_AS_STATED"
        and r7["replacement_rule_installed"] is False,
        {"status": r7["q51_rule"]["status"],
         "replacement": r7["replacement_rule_installed"]})

    add("N8", "27 ciftte boyut esitligi (5 = 5)", all(p["mass_dimension"]["equal"] for p in pairs["pairs"]),
        {"n": pairs["n_pairs"]})
    add("N9", "27 ciftte gauge tekil (iki blok da singlet)",
        all(p["gauge"]["both_singlets"] for p in pairs["pairs"]), {"n": pairs["n_pairs"]})
    add("N10", "27 ciftte psi-paritesi ayni (-1)",
        all(p["psi_parity"]["equal"] and p["psi_parity"]["fermionic"] == -1 for p in pairs["pairs"]),
        {"n": pairs["n_pairs"]})
    add("N11", "CP iki blokta da ayirt etmiyor (CP(psi) tanimsiz)",
        all(not p["cp"]["distinguishes"] for p in pairs["pairs"]), {"n": pairs["n_pairs"]})

    add("N12", "psi EOM'u O_SM/Lambda icerir (kanonik capa)",
        "psi_equation_of_motion" in smap["key_lines"]
        and smap["decisive_anchor"]["line"] == smap["key_lines"]["psi_equation_of_motion"],
        {"line": smap["key_lines"]["psi_equation_of_motion"]},
        consequence="iki sektor EOM duzeyinde bagli (CH3)")

    add("N13", "EOM alan yeniden tanimi dim-5 baz disi (>= 8 alan)",
        any(c["id"] == "CH4" and c["channel_status"] == "EXCLUDED_BY_POWER_COUNTING"
            for c in chans["channels"]), {"channels": chans["n_channels"]})

    add("N14", "vev indirgemesi UV karisim kaniti olarak kullanilmadi",
        vev["vev_used_as_uv_mixing_proof"] is False and vev["dim4_structures"] == 6,
        {"dim4": vev["dim4_structures"]})

    add("N15", "on kosul matrisi: 16 kalem, tam belirtilen 0",
        prereq["n_items"] == 16 and prereq["n_specified"] == 0 and prereq["no_value_invented"],
        prereq["status_counts"])

    add("N16", "hicbir Z / gamma / beta elemani uretilmedi",
        all(not d["coefficient_produced"] for d in diag["classes"]) and diag["n_computed"] == 0,
        {"n_computed": diag["n_computed"]})

    add("N17", "Q51 duzeltmesi: 1 geri cekme, 4 revizyon, 4 onay, 1 duzeltme, 1 eksik",
        corr["status_counts"].get("WITHDRAWN", 0) == 1
        and corr["status_counts"].get("REVISED", 0) == 4
        and corr["status_counts"].get("CONFIRMED", 0) == 4
        and corr["q51_package_modified"] is False,
        corr["status_counts"])

    add("N18", "provenans: 9 manifest 0 uyusmazlik, 3 kanonik hash",
        prov["verdict"] == "TAM DOGRULANDI" and not prov["failing_checks"],
        {"failing": prov["failing_checks"], "n_manifests": len(PRIOR_MANIFEST)})

    add("N19", "kanonik metinde 'fermion number' YOK (yokluk taramasi)",
        any(a["pattern"] == "fermion number" and a["count"] == 0 for a in smap["absence_scan"]),
        {"absence_all_zero": smap["absence_all_zero"]})

    add("N20", "kanal tablosu: 2 acik/hesaplanmamis kanal, UV karisim kanali 0",
        chans["open_uncomputed"] == 2 and chans["uv_mixing_channels"] == 0,
        {"open": chans["open_uncomputed"], "uv": chans["uv_mixing_channels"]})

    failing = [c["id"] for c in checks if not c["ok"]]
    return {
        "purpose": ("Sembolik/cebirsel ve yapisal kontroller. Hicbiri fiziksel gerceklesme, katsayi "
                    "veya renormalizasyon kaniti DEGILDIR."),
        "checks": checks, "n_checks": len(checks), "failing": failing, "all_passed": not failing,
        "explicit_limit": ("Bu kontroller secim kurallarinin, etiketlerin ve konvansiyonlarin "
                           "tutarliligini dogrular; hicbir Z/gamma/beta elemani hesaplanmadi."),
    }


# --------------------------------------------------------------------------
# S10 verdict
# --------------------------------------------------------------------------
def verdict(r7, pairs, chans, diag, vev, prereq, corr, num) -> dict:
    main = "INSUFFICIENT_CANONICAL_INPUTS"
    subs = {
        "r7_rule": {
            "decision": "WITHDRAWN_AS_STATED",
            "label_withdrawn": r7["label_withdrawn"],
            "replacement_rule_installed": False,
            "evidence_level": "ESTABLISHED_MATHEMATICS (karsi ornek CX1) + NOT_ESTABLISHED (sonuc)",
            "why": ("Oncul (her vertex 0/2 fermiyon bacagi) dogru, ama sonucu gerektirmiyor: "
                    "bacak cifti kontrakte edilebilir, bacak sayisi 2 azalir (CX1)."),
        },
        "symmetry_based_forbiddenness": {
            "decision": "NOT_ESTABLISHED",
            "n_pairs_forbidden_by_established_symmetry": 0,
            "n_pairs_assessed": pairs["n_pairs"],
            "candidates_tested": ["U(1)_F", "mod-2 fermiyon paritesi", "psi-paritesi", "CP",
                                  "gauge temsili", "Lorentz yapisi"],
            "why": "Hicbir kurulmus simetri iki blogu ayirt etmiyor (N3, N4, N9-N11).",
        },
        "pair_classification": {
            "decision": "ALL_NOT_ASSESSED",
            "n_not_assessed": pairs["n_not_assessed"],
            "basis": "COUNTERTERM_MATCHING_DEFINITIONAL",
            "why": ("Karisim matrisi TANIMI geregi ayni harici alan icerigini gerektirir; bu bir "
                    "simetri kaniti degildir, bu yuzden FORBIDDEN_BY_ESTABLISHED_SYMMETRY "
                    "kullanilmadi ve COMPUTED hic kullanilmadi."),
        },
        "same_dimension_uv_mixing": {
            "decision": "NOT_COMPUTED",
            "excluded_by": "COUNTERTERM_MATCHING (tanim)",
            "evidence_level": "ESTABLISHED_ARGUMENT_NOT_FORMALISED",
            "entries_computed": 0,
        },
        "contraction_channels": {
            "decision": "DIAGRAM_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED",
            "channels": [c["id"] for c in chans["channels"] if c["channel_status"] == "OPEN_UNCOMPUTED"],
            "diagram_class": "D7",
            "why": ("Boyut dusuren kontraksiyonlar ve vev/esik eslestirmesi topolojik olarak "
                    "MUMKUNDUR; hicbiri hesaplanmadi."),
        },
        "eom_relation": {
            "decision": "EXISTS_NOT_ADM",
            "source": "main.tex:2096-2102",
            "why": ("psi denklemi -O_SM/Lambda icerir: iki sektor EOM duzeyinde baglidir. Alan "
                    "yeniden tanimi yapilari >= 8 alanli oldugu icin dim-5 ADM girisi degildir."),
        },
        "q51_correction": {
            "decision": "SUB_DECISION_CORRECTED",
            "from": "FORBIDDEN_ALL_PAIRINGS", "to": "NOT_ESTABLISHED",
            "q51_package_modified": False,
            "q51_main_verdict_unchanged": True,
        },
        "vev_reduction": {"decision": "SEPARATED_NOT_USED_AS_UV_PROOF",
                          "dim4_structures": vev["dim4_structures"]},
        "renormalization": {"decision": "NOT_COMPUTED", "items_missing": prereq["n_not_specified"],
                            "items_partial": prereq["n_partially_specified"], "items_total": prereq["n_items"]},
    }
    return {
        "verdict": main,
        "verdict_options": list(VERDICT_OPTIONS),
        "why_this_label": (
            "Uc bulgu ayni anda gecerli: (i) simetri tabanli yasaklama YOK (0/27), (ii) ayni boyutlu "
            "UV karisimi hesaplanmadi ve yalnizca tanim duzeyinde dislanabiliyor, (iii) boyut dusuren "
            "kontraksiyon ve esik kanallari MUMKUN ama hesaplanmamis. Bu nedenle ne "
            "FORBIDDEN_BY_ESTABLISHED_SYMMETRY, ne CROSS_SECTOR_MIXING_POSSIBLE, ne de "
            "CROSS_SECTOR_MIXING_COMPUTED secilebilir. En ihtiyatli ortak sonuc: hesaplama icin "
            "gereken kanonik girdilerin YETERSIZ olmasidir."),
        "sub_decisions": subs,
        "research_question": ("PTUM'nin mevcut etkilesimleri altinda fermiyonik dim-5 operator "
                              "eklemeleri, bosonik dim-5 operatorlere UV diverjansi yoluyla "
                              "karisabilir mi?"),
        "answer": ("Karisimin YASAGI KANITLANMAMISTIR. Hicbir kurulmus simetri iki blogu ayirt etmiyor; "
                   "ayni boyutlu karisim yalnizca karisim matrisinin tanimi geregi beklenmez. Boyut "
                   "dusuren kanallar (vev, kontraksiyon) mumkun ama hesaplanmamis. psi EOM'u iki "
                   "sektoru baglar. Hicbir katsayi, Z, gamma veya beta uretilmedi."),
        "no_numeric_assignment": {"z_entries": False, "gamma_entries": False, "beta_functions": False,
                                  "wilson_coefficients": False, "adm_entries": False,
                                  "mixing_coefficients": False},
        "q47_verdict": FROZEN["q47_verdict"], "q47_verdict_updated": False,
        "q48_verdict": FROZEN["q48_verdict"], "q48_verdict_updated": False,
        "q49_verdict": FROZEN["q49_verdict"], "q49_verdict_updated": False,
        "q50_verdict": FROZEN["q50_verdict"], "q50_verdict_updated": False,
        "q501_verdict": FROZEN["q501_verdict"], "q501_verdict_updated": False,
        "q51_verdict": FROZEN["q51_verdict"], "q51_verdict_updated": False,
        "q51_sub_decision_corrected": True,
        "scope_of_verdict": ("Yalnizca secim kurallarinin ve karisim siniflandirmasinin yeniden "
                             "denetimi. Katsayi, anormal boyut, renormalizasyon iddiasi YOKTUR."),
        "deferred": ["Q53-EXPLICIT-ONE-LOOP-AMPLITUDE", "Q53-THRESHOLD-MATCHING-SPEC",
                     "Q53-EVANESCENT-AND-GAMMA5-SCHEME", "Q53-DIM4-SECTOR-MIXING"],
        "next_question": "Q53-EXPLICIT-ONE-LOOP-AMPLITUDE",
        "consistency": {"checks_passed": num["all_passed"], "n_checks": num["n_checks"],
                        "pairs_not_assessed": pairs["n_not_assessed"],
                        "q51_corrections": corr["status_counts"]},
    }


# --------------------------------------------------------------------------
# S11 invariants
# --------------------------------------------------------------------------
def invariants(ver, num, prereq, corr) -> dict:
    return {
        "purpose": "Q52'nin degistirmedigi kararlar ve atamadigi sayilar.",
        "verdict": ver["verdict"],
        "q47_verdict_changed": False, "q48_verdict_updated": False, "q49_verdict_updated": False,
        "q50_verdict_updated": False, "q501_verdict_updated": False, "q51_verdict_updated": False,
        "q51_sub_decision_corrected": True,
        "frozen_decisions": {"q47": FROZEN["q47_verdict"], "q48": FROZEN["q48_verdict"],
                             "q49": FROZEN["q49_verdict"], "q50": FROZEN["q50_verdict"],
                             "q501": FROZEN["q501_verdict"], "q51": FROZEN["q51_verdict"]},
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                        "Gate 9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED", "p01_v1_1_opened": False, "s1_status": FROZEN["s1"],
        "pr_state_declared": {"#36": "OPEN", "#37": "DRAFT"},
        "numeric_assignments": 0,
        "numeric_assignment_audit": {k: {"assigned": False} for k in
                                     ("z_entries", "gamma_entries", "beta_functions",
                                      "wilson_coefficients", "adm_entries", "mixing_coefficients",
                                      "yukawa_values", "cf_values", "lambda", "mu")},
        "no_invented_coefficient": True,
        "no_invented_z_gamma_beta": True,
        "no_new_parameter_added": True,
        "no_new_operator_added_to_lagrangian": True,
        "no_new_source_term_added": True,
        "no_new_physics": True,
        "no_simulation_started": True,
        "no_ode_solution": True,
        "no_parameter_scan": True,
        "prior_packages_read_only": True,
        "q51_package_modified": corr["q51_package_modified"],
        "r7_label_withdrawn": True,
        "replacement_rule_installed": False,
        "pairs_forbidden_by_established_symmetry": 0,
        "pairs_computed": 0,
        "missing_prerequisites": prereq["n_items"],
        "checks_passed": num["all_passed"],
        "statement": ("Q52 simetri tabanli yasaklamayi GERI CEKER, hicbir yeni kural kurmaz ve hicbir "
                      "sayi atamaz. Q51 alt karari duzeltilir; Q51/Q50.1/Q50/Q49/Q48/Q47 ana "
                      "kararlari degismez."),
    }


# --------------------------------------------------------------------------
# S12 claim ledger
# --------------------------------------------------------------------------
def claim_ledger(r7, pairs, chans, diag, vev, prereq, corr) -> dict:
    L = [
        ("Q52-L01", "psi denklemi -O_SM/Lambda terimini icerir", "EP", "CO", "kaynak", "main.tex:2096-2102"),
        ("Q52-L02", "psi denklemi O_SM uzerinden fermiyonik operatoru kaynaklar", "MP", "AN", "EOM", "N12"),
        ("Q52-L03", "O_SM = Qbar C_d H d_R + Qbar C_u Htilde u_R + Lbar C_e H e_R + h.c.", "EP", "CO", "envanter", "main.tex:2149-2155"),
        ("Q52-L04", "C_f icin 3x3 boyutu metinde YAZILMAMISTIR", "EP", "CO", "flavour", "main.tex:2157"),
        ("Q52-L05", "flavour texture'lari belirtilmemistir", "EP", "CO", "flavour", "main.tex:2184-2186"),
        ("Q52-L06", "psi-giydirilmis fermiyon operatoru psi'de tektir", "EP", "CO", "Z2", "main.tex:2181-2184"),
        ("Q52-L07", "metinde 'fermion number' / 'Noether' / 'Grassmann' HIC gecmiyor", "MP", "CO", "yokluk", "yokluk taramasi"),
        ("Q52-L08", "mod-2 fermiyon paritesi iki blokta ayni (+1)", "MP", "AN", "R7 denetimi", "N3"),
        ("Q52-L09", "U(1)_F iki blokta ayni (0)", "MP", "AN", "R7 denetimi", "N4"),
        ("Q52-L10", "psi-paritesi iki blokta ayni (-1)", "MP", "AN", "R7 denetimi", "N10"),
        ("Q52-L11", "harici fermiyon bacak sayisi GENEL OLARAK korunmaz (4 -> 2)", "MP", "AN", "R7 denetimi", "CX1/N5"),
        ("Q52-L12", "R7'nin onculu sonucu gerektirmez -> etiket geri cekildi", "MP", "AN", "R7 denetimi", "N7"),
        ("Q52-L13", "T1 alan sayimi: dim-5 fermiyonik -> bosonik karisiterim cikmaz", "MP", "AN", "topoloji", "N6"),
        ("Q52-L14", "T1 bir alan sayimi argumanidir, diverjans hesabi degildir", "MP", "AN", "topoloji", "T1"),
        ("Q52-L15", "hicbir kurulmus simetri iki blogu ayirt etmiyor", "MP", "AN", "simetri aramasi", "N1"),
        ("Q52-L16", "27 ciftin hicbiri FORBIDDEN_BY_ESTABLISHED_SYMMETRY degil", "MP", "AN", "cift matrisi", "N1"),
        ("Q52-L17", "27 ciftin tamami NOT_ASSESSED olarak siniflandirildi", "MP", "AN", "cift matrisi", "N0"),
        ("Q52-L18", "karisim matrisi tanimi karsiterim bacak eslesmesini gerektirir", "MP", "DEF", "tanim", "Q6"),
        ("Q52-L19", "bu tanim bir SIMETRI degildir", "MP", "AN", "tanim", "N17"),
        ("Q52-L20", "hicbir cift COMPUTED degil; 0 katsayi uretildi", "MP", "CO", "kapsam", "N2/N16"),
        ("Q52-L21", "vev indirgemesi 6 dim-4 yapi uretir (3 tur x 2 bilesen)", "MP", "AN", "vev", "N14"),
        ("Q52-L22", "vev indirgemesi UV karisim kaniti DEGILDIR", "MP", "AN", "vev", "N14"),
        ("Q52-L23", "psi EOM'u iki sektoru baglar; alan yeniden tanimi >= 8 alanli", "MP", "AN", "EOM", "N13"),
        ("Q52-L24", "boyut dusuren iki kanal (CH1, CH2) MUMKUN ama hesaplanmadi", "MP", "AN", "kanallar", "N20"),
        ("Q52-L25", "16 on kosul kaleminin 0'i tam belirtilmis", "MP", "CO", "on kosullar", "N15"),
        ("Q52-L26", "Q51'in R7 dayanakli 9/9 sonucu DOGRULANMAMISTIR", "MP", "AN", "Q51 duzeltmesi", "N17"),
        ("Q52-L27", "Q51 paketi degistirilmedi; yalnizca alt karar duzeltildi", "MP", "CO", "provenans", "N17"),
        ("Q52-L28", "Q51 ana karari (COMBINED_BASIS_PARTIAL) capraz iddiaya dayanmadigi icin etkilenmez", "MP", "AN", "Q51 duzeltmesi", "S8"),
        ("Q52-L29", "yedi diyagram sinifi kaydedildi; hicbiri hesaplanmadi", "MP", "CO", "diyagramlar", "N16"),
        ("Q52-L30", "gamma_5/evanescent semasi olmadan dual sektor hesabi TANIMSIZ", "MP", "AN", "on kosullar", "R09/R10/R16"),
        ("Q52-L31", "Q47/Q48/Q49/Q50/Q50.1/Q51 ana kararlari korunur", "MP", "CO", "degismezler", "S11"),
    ]
    claims = [{"id": cid, "claim": t, "label": lab, "kind": k, "topic": tp, "evidence": ev}
              for cid, t, lab, k, tp, ev in L]
    counts = {}
    for c in claims:
        counts[c["label"]] = counts.get(c["label"], 0) + 1
    ids = [c["id"] for c in claims]
    return {
        "purpose": "Q52 iddia defteri; her iddia bir kanita baglanir.",
        "legend": {"EP": "kaynak metinde acikca yazili", "MP": "Q52'nin matematiksel/sembolik cikarimi",
                   "AN": "analitik/sembolik", "CO": "kaynak/capa dayanakli",
                   "DEF": "tanim duzeyinde"},
        "claims": claims, "n_claims": len(claims), "ids_unique": len(set(ids)) == len(ids),
        "label_counts": counts,
        "relation_to_prior": ("Q51'in R7 dayanakli capraz karisim sonucu GERI CEKILIR; hicbir onceki "
                              "paket dosyasi degistirilmez."),
    }


# --------------------------------------------------------------------------
# S13 completion
# --------------------------------------------------------------------------
def completion(prov, smap, r7, pairs, chans, diag, vev, prereq, corr, num, ver, led) -> dict:
    comps = [
        ("provenance (Q51 head + 9 manifest + 3 hash)", 0.07, 1.0 if prov["verdict"] == "TAM DOGRULANDI" else 0.0),
        ("capa haritasi + yokluk taramasi", 0.05, 1.0 if smap["all_tokens_ok"] and smap["absence_all_zero"] else 0.0),
        ("R7 bagimsiz denetimi (6 soru + karsi ornek + T1)", 0.15, 1.0),
        ("27 ciftlik karisim matrisi", 0.13, 1.0 if pairs["n_pairs"] == 27 else 0.0),
        ("diyagram siniflari (7)", 0.12, 1.0 if diag["n_classes"] == 7 else 0.0),
        ("vev / dim-4 ayrimi", 0.08, 1.0 if vev["vev_used_as_uv_mixing_proof"] is False else 0.0),
        ("on kosul matrisi (16)", 0.09, 1.0 if prereq["n_items"] == 16 else 0.0),
        ("Q51 duzeltme defteri", 0.08, 1.0 if corr["q51_package_modified"] is False else 0.0),
        ("numerik/cebirsel kontroller", 0.07, 1.0 if num["all_passed"] else 0.0),
        ("iddia defteri", 0.04, 1.0 if led["ids_unique"] else 0.0),
        ("karar ve degismezler", 0.05, 1.0 if ver["verdict"] in VERDICT_OPTIONS else 0.0),
        ("GERCEK bir-ilmek genlik / Z-gamma-beta hesabi", 0.07, 0.0),
    ]
    rows = [{"component": c, "weight": w, "score": s,
             "basis": ("kapsam disi (Q52 yalnizca secim kurali ve fizibilite paketidir)"
                       if s == 0.0 else "tamamlandi")} for c, w, s in comps]
    weight_sum = round(sum(r["weight"] for r in rows), 10)
    maturity = round(100.0 * sum(r["weight"] * r["score"] for r in rows), 2)
    return {
        "definition": ("Muhendislik/numerik olgunluk = agirlikli bilesen skorlari. Fiziksel tamamlanma "
                       "AYRI raporlanir ve burada %0.0'dir."),
        "components": rows, "weight_sum": weight_sum,
        "engineering_maturity_pct": maturity, "physics_completion_pct": 0.0,
        "anchors_ok": smap["all_tokens_ok"], "n_anchors": smap["n_entries"],
        "evidence_gaps": ["bir-ilmek genlik", "Z matrisi", "gamma", "beta", "C_f/Y_f degerleri",
                          "gamma_5 semasi", "evanescent taban", "esik eslestirmesi"],
        "warning": ("Yuzde, katsayi ve anormal boyut hesabinin YAPILMADIGINI gizlemez: fizik "
                    "tamamlanmasi 0.0'dir. Q52 bir secim kurali ve fizibilite paketidir."),
    }


# --------------------------------------------------------------------------
# S14 manifest / main
# --------------------------------------------------------------------------
def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    if TESTS.is_file():
        files = files + [TESTS]
    out = PKG / MANIFEST_NAME
    body = ["# Q52 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}",
            "# kapsam: paket dosyalari + tests/test_ptum_q52_cross_sector_mixing.py",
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
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--manifest-only" in argv:
        manifest()
        print("manifest-only bitti")
        return 0

    print("S1 provenans")
    prov = provenance()
    write_json("Q52_PROVENANCE.json", prov)
    print(f"  karar: {prov['verdict']} (failing={prov['failing_checks']})")

    print("S2 kaynak haritasi")
    smap = source_map()
    write_json("Q52_SOURCE_MAP.json", smap)
    print(f"  {smap['n_entries']} capa, yokluk sifir={smap['absence_all_zero']}")

    print("S3 R7 bagimsiz denetimi")
    r7 = r7_audit()
    write_json("Q52_R7_AUDIT.json", r7)
    print(f"  R7: {r7['q51_rule']['status']}, yeni kural={r7['replacement_rule_installed']}")

    print("S4 cift matrisi")
    pairs = pair_matrix()
    write_json("Q52_PAIR_MATRIX.json", pairs)
    print(f"  {pairs['n_pairs']} cift, etiketler={pairs['label_counts']}")

    print("S5 kanal tablosu")
    chans = channel_table()
    write_json("Q52_CHANNEL_TABLE.json", chans)
    print(f"  {chans['n_channels']} kanal, acik/hesaplanmamis={chans['open_uncomputed']}")

    print("S6 diyagram siniflari")
    diag = diagram_classes()
    write_json("Q52_DIAGRAM_CLASSES.json", diag)
    print(f"  {diag['n_classes']} sinif, capraz cikti mumkun={diag['n_cross_sector_output_possible']}")

    print("S7 vev ayrimi")
    vev = vev_reduction()
    write_json("Q52_VEV_REDUCTION.json", vev)
    print(f"  {vev['n_objects']} nesne, UV kaniti olarak kullanildi mi={vev['vev_used_as_uv_mixing_proof']}")

    print("S8 on kosullar")
    prereq = prerequisites()
    write_json("Q52_PREREQUISITES.json", prereq)
    print(f"  {prereq['n_items']} kalem, tam belirtilen={prereq['n_specified']}")

    print("S9 Q51 duzeltme defteri")
    corr = q51_correction()
    write_json("Q52_Q51_CORRECTION.json", corr)
    print(f"  {corr['n_items']} kalem, durumlar={corr['status_counts']}")

    print("S10 numerik kontroller")
    num = numeric_identities(prov, smap, r7, pairs, chans, diag, vev, prereq, corr)
    write_json("Q52_NUMERIC_IDENTITIES.json", num)
    print(f"  {num['n_checks']} kontrol, all_passed={num['all_passed']}")

    print("S11 karar")
    ver = verdict(r7, pairs, chans, diag, vev, prereq, corr, num)
    write_json("Q52_VERDICT.json", ver)
    print(f"  karar: {ver['verdict']}")

    print("S12 degismezler")
    inv = invariants(ver, num, prereq, corr)
    write_json("Q52_INVARIANTS.json", inv)

    print("S13 iddia defteri")
    led = claim_ledger(r7, pairs, chans, diag, vev, prereq, corr)
    write_json("Q52_CLAIM_LEDGER.json", led)
    print(f"  {led['n_claims']} iddia")

    print("S14 olgunluk")
    comp = completion(prov, smap, r7, pairs, chans, diag, vev, prereq, corr, num, ver, led)
    write_json("Q52_COMPLETION.json", comp)
    print(f"  muhendislik olgunlugu %{comp['engineering_maturity_pct']} (agirlik toplami {comp['weight_sum']})")

    write_json("Q52_MAIN.json", {
        "title": "Q52 - capraz sektor operator karisimi: secim kurallari ve bir-ilmek fizibilitesi",
        "sections": {
            "verdict": ver["verdict"],
            "r7_status": r7["q51_rule"]["status"],
            "replacement_rule_installed": r7["replacement_rule_installed"],
            "label_withdrawn": r7["label_withdrawn"],
            "pairs": pairs["n_pairs"],
            "pairs_not_assessed": pairs["n_not_assessed"],
            "pairs_forbidden_by_symmetry": pairs["n_forbidden_by_established_symmetry"],
            "pairs_computed": pairs["n_computed"],
            "channels": chans["n_channels"],
            "open_channels": chans["open_uncomputed"],
            "diagram_classes": diag["n_classes"],
            "prerequisites": prereq["n_items"],
            "prerequisites_specified": prereq["n_specified"],
            "q51_sub_decision_corrected": True,
            "q51_verdict_updated": False,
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

    print("S15 manifest")
    manifest()
    res = verify_manifest()
    print(f"  manifest dogrulama: {res['entries']} girdi, {res['mismatches']} uyusmazlik")
    print("bitti")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
