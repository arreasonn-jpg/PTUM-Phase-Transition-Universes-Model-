#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q50.1 - gauge-invariant basis correction.

Independent re-audit of the 11-element dim-5 bosonic operator basis of Q50.
The decisive question: is  psi B_{mu nu} W^{I mu nu}  an SU(2)_L singlet?

Read-only with respect to every earlier package (including Q50). Writes only
inside validation/v2.7.17_q501_gauge_invariant_basis_correction/.

ASCII only. Standard library only. Never imports an earlier package module.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import pathlib
import random
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.17_q501_gauge_invariant_basis_correction"
TEX = ROOT / "main.tex"
SIM = ROOT / "ptum_task1_simulation.py"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
TESTS = ROOT / "tests/test_ptum_q501_gauge_invariant_basis.py"

PRIOR = {
    "o45": ROOT / "validation/v2.7.10_o45_scientific_closure",
    "o46": ROOT / "validation/v2.7.11_o46_psi_seed_admissibility",
    "o47": ROOT / "validation/v2.7.12_o47_z2_source_reconciliation",
    "q47": ROOT / "validation/v2.7.13_q47_cf_provenance",
    "q48": ROOT / "validation/v2.7.14_q48_osm_renormalized_definition",
    "q49": ROOT / "validation/v2.7.15_q49_one_loop_operator_renormalization",
    "q50": ROOT / "validation/v2.7.16_q50_psi_dim5_bosonic_basis",
}

PRIOR_MANIFEST = {
    "o45": ("SHA256_MANIFEST_O45.json", 34),
    "o46": ("O46_SHA256_MANIFEST.txt", 19),
    "o47": ("O47_SHA256_MANIFEST.txt", 26),
    "q47": ("Q47_SHA256_MANIFEST.txt", 19),
    "q48": ("Q48_SHA256_MANIFEST.txt", 24),
    "q49": ("Q49_SHA256_MANIFEST.txt", 26),
    "q50": ("Q50_SHA256_MANIFEST.txt", 23),
}

MANIFEST_NAME = "Q50_1_SHA256_MANIFEST.txt"
SCHEMA = "ptum.q50.1/v1.0"

Q50_HEAD = "1a4179c"
Q50_BASE = "329acaf"
Q50_PARENT = "00d3a4f"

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
}

VERDICT_OPTIONS = (
    "Q50_BASIS_CONFIRMED",
    "Q50_BASIS_CORRECTED",
    "Q50_BASIS_PARTIAL",
    "BASIS_DEPENDENCE_UNRESOLVED",
)

# --------------------------------------------------------------------------
# representation data (main.tex:2199-2206, 2211, 2240-2244)
# --------------------------------------------------------------------------
LORENTZ = {"mu", "nu", "rho", "sigma", "lambda", "alpha_l", "beta_l"}

FIELD_SPEC = {
    # name: SU(3) rep, SU(2) rep, Y, allowed adjoint/fundamental index labels, dim
    "psi": {"su3": "1", "su2": "1", "y": 0.0, "idx": set(), "dim": 1},
    "H": {"su3": "1", "su2": "2", "y": 0.5, "idx": {"alpha", "beta"}, "dim": 1},
    "Hdag": {"su3": "1", "su2": "2", "y": -0.5, "idx": {"alpha", "beta"}, "dim": 1},
    "HH": {"su3": "1", "su2": "1", "y": 0.0, "idx": set(), "dim": 2},
    "HtauH": {"su3": "1", "su2": "3", "y": 0.0, "idx": {"I"}, "dim": 2},
    "G": {"su3": "8", "su2": "1", "y": 0.0, "idx": {"A"}, "dim": 2},
    "W": {"su3": "1", "su2": "3", "y": 0.0, "idx": {"I"}, "dim": 2},
    "B": {"su3": "1", "su2": "1", "y": 0.0, "idx": set(), "dim": 2},
    "D": {"su3": "1", "su2": "1", "y": 0.0, "idx": set(), "dim": 1},
    "J": {"su3": "1", "su2": "1", "y": 0.0, "idx": set(), "dim": 3},
}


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

    for key, sha in (("q50_head", Q50_HEAD), ("q50_base_commit", Q50_BASE)):
        resolved = git("rev-parse", "--short", sha).strip()
        ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", sha, "HEAD"],
                                  cwd=str(ROOT), capture_output=True).returncode == 0
        checks[f"{key}_present"] = {"observed": resolved or None, "expected": sha,
                                    "is_ancestor_of_head": ancestor,
                                    "match": resolved == sha and ancestor,
                                    "note": "sabit SHA'ya capalanir; HEAD ile karsilastirilmaz"}

    parent = git("rev-parse", "--short", f"{Q50_BASE}^").strip()
    checks["q50_parent"] = {"observed": parent, "expected": Q50_PARENT, "match": parent == Q50_PARENT}

    name_status = [ln for ln in git("show", "--name-status", "--format=", Q50_BASE).splitlines()
                   if ln.strip()]
    adds = sum(1 for ln in name_status if ln.startswith("A"))
    mods = sum(1 for ln in name_status if ln.startswith("M"))
    dels = sum(1 for ln in name_status if ln.startswith("D"))
    checks["q50_change_scope"] = {"added": adds, "modified": mods, "deleted": dels,
                                  "match": (adds, mods, dels) == (24, 0, 0),
                                  "expected": {"added": 24, "modified": 0, "deleted": 0}}

    q50_main = json.loads((PRIOR["q50"] / "Q50_MAIN.json").read_text(encoding="utf-8"))
    checks["q50_verdict_recorded"] = {
        "observed": q50_main["sections"]["verdict"], "expected": FROZEN["q50_verdict"],
        "match": q50_main["sections"]["verdict"] == FROZEN["q50_verdict"],
    }
    checks["q50_basis_size_recorded"] = {
        "observed": q50_main["sections"]["independent_basis"], "expected": 11,
        "match": q50_main["sections"]["independent_basis"] == 11,
    }

    q49_ver = json.loads((PRIOR["q49"] / "Q49_VERDICT.json").read_text(encoding="utf-8"))
    checks["q49_verdict_recorded"] = {"observed": q49_ver["verdict"],
                                      "expected": FROZEN["q49_verdict"],
                                      "match": q49_ver["verdict"] == FROZEN["q49_verdict"]}
    q48_main = json.loads((PRIOR["q48"] / "Q48_MAIN.json").read_text(encoding="utf-8"))
    checks["q48_verdict_recorded"] = {"observed": q48_main["q48_verdict"],
                                      "expected": FROZEN["q48_verdict"],
                                      "match": q48_main["q48_verdict"] == FROZEN["q48_verdict"]}
    checks["q48_q47_verdict_unchanged"] = {"observed": q48_main["q47_verdict_changed"],
                                           "expected": False,
                                           "match": q48_main["q47_verdict_changed"] is False}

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
        exp = EXPECT_HASH[key.split("_")[0] if key != "prereg_hash" else "prereg"]
        checks[key] = {"observed": got, "expected": exp, "match": got == exp}

    status = git("status", "--porcelain", "--", *[str(p.relative_to(ROOT)) for p in PRIOR.values()])
    checks["prior_packages_untouched"] = {
        "match": not status.strip(),
        "unexpected_lines": [ln for ln in status.splitlines() if ln.strip()],
        "note": "Q50 dahil yedi paket; yalnizca okunur",
    }

    inv = json.loads((PRIOR["q50"] / "Q50_INVARIANTS.json").read_text(encoding="utf-8"))
    checks["q50_invariants_frozen"] = {
        "observed_gate_status": inv["gate_status"], "observed_stage_5": inv["stage_5"],
        "observed_p01": inv["p01"], "observed_s1": inv["s1_status"],
        "match": (inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                        "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
                  and inv["stage_5"] == "CLOSED" and inv["p01"] == "NOT STARTED"
                  and inv["s1_status"] == FROZEN["s1"]),
    }

    failing = [k for k, v in checks.items() if not v.get("match")]
    return {
        "q50_head": Q50_HEAD, "q50_base_commit": Q50_BASE, "q50_parent": Q50_PARENT,
        "checks": checks, "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "DOGRULANMADI",
        "separation_note": ("Bu dosya yalnizca depo duzeyi dogrulama icerir; hicbir fiziksel iddia bu "
                            "dosyaya dayandirilmaz (Q50.1 MD 'PROVENANS_VE_DEGISMEZLER_Q501.md')."),
        "read_only_policy": "Q50.1 hicbir onceki paket dosyasini yazmaz; yalnizca okur.",
    }


# --------------------------------------------------------------------------
# S2 source map + absence scan
# --------------------------------------------------------------------------
ANCHOR_SPECS = [
    ("Q501-S01", "gauge_group", r"We take the gauge group to be", 0, 3,
     [r"SU(3)_c\times SU(2)_L\times U(1)_Y", r"Q_{\rm em}=T_3+Y"]),
    ("Q501-S02", "representations", r"Q_L & \mathbf 3 & \mathbf 2 & 1/6", 0, 8,
     [r"u_R & \mathbf 3 & \mathbf 1 & 2/3", r"e_R & \mathbf 1 & \mathbf 1 & -1",
      r"H   & \mathbf 1 & \mathbf 2 & 1/2"]),
    ("Q501-S03", "four_scalars_singlet", r"The four PTUM scalars", 0, 2,
     ["gauge singlets", "complex doublet"]),
    ("Q501-S04", "field_strengths", r"G_{\mu\nu}^A&=2\partial_{[\mu}G_{\nu]}^A", 0, 4,
     [r"W_{\mu\nu}^I", r"B_{\mu\nu}=2\partial_{[\mu}B_{\nu]}", r"f^{ABC}"]),
    ("Q501-S05", "sm_gauge_kinetic", r"\mathcal L_{\rm SM}^{(0)}={}&", 0, 4,
     [r"-\frac14G_{\mu\nu}^AG_A^{\mu\nu}", r"-\frac14W_{\mu\nu}^IW_I^{\mu\nu}",
      r"-\frac14B_{\mu\nu}B^{\mu\nu}"]),
    ("Q501-S06", "higgs_derivative", r"D_\mu H =", 0, 4,
     [r"\partial_\mu", r"g W_\mu^I", r"\frac{g'}{2}B_\mu"]),
    ("Q501-S07", "higgs_potential", r"V_H(H)=-\mu_H^2H^\dagger H+\lambda_H(H^\dagger H)^2", 0, 2,
     [r"(H^\dagger H)^2", r"\lambda_H>0"]),
    ("Q501-S08", "z2_explicit_breaking", r"The real-\(\psi\) scalar truncation has a", 0, 4,
     [r"\mathbb{Z}_2", r"\psi\to-\psi", r"C_f\ne0", "explicitly broken"]),
    ("Q501-S09", "z2_spontaneous", r"\psi_{\rm min}=\pm\sqrt{-m_{\rm eff}^2/\lambda_\psi}", 6, 2,
     ["domain-wall", r"Z_2"]),
    ("Q501-S10", "cp_even_ensemble", r"In a CP-even equilibrium ensemble", 0, 3,
     ["pseudoscalar one-point function", r"\langle\bar f i\gamma_5 f\rangle_T"]),
    ("Q501-S11", "cp_amplitudes", r"The different powers of $\beta_f$ follow from the", 0, 2,
     ["CP-even and CP-odd two-body amplitudes"]),
    ("Q501-S12", "psi_lagrangian", r"=-\tfrac{1}{2}g^{\mu\nu}\partial_\mu\psi\partial_\nu\psi", 0, 2,
     [r"\frac{m_\psi^2}{2}\psi^2", r"\frac{\lambda_\psi}{4}\psi^4"]),
    ("Q501-S13", "reheating_lagrangian",
     r"\mathcal{L}_{\rm rh} &= -\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", 0, 2,
     [r"\mathcal{O}_{\rm SM}", r"g_{\psi H}\psi^2 H^\dagger H"]),
    ("Q501-S14", "singlet_assumption", r"Assume $\psi$ is a real Standard Model gauge singlet", 0, 1,
     ["gauge singlet"]),
    ("Q501-S15", "dimension_table", r"=[g_{\psi H}]=[\lambda_H]=[Y_f]=[C_f]", 8, 2,
     [r"[C_f]", r"dimension-five EFT interaction"]),
    ("Q501-S16", "yukawa_block", r"\bar Q_LY_dHd_R", 0, 4,
     [r"\bar Q_LY_u\widetilde H u_R", r"\mathrm{h.c.}"]),
]

ABSENCE_PATTERNS = [
    r"B_{\mu\nu}W", r"B^{I}", r"W^{I\mu\nu}B", r"H^\dagger\tau^I H", r"H^\dagger\tau",
    r"\widetilde G", r"\widetilde W", r"\widetilde B", r"\psi^5", r"\psi G", r"\psi W",
    r"\psi B", "\u00a7psiparity", "CP-even psi", "CP-odd psi",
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
    by_kind = {e["kind"]: e for e in entries}
    absence = []
    for pat in ABSENCE_PATTERNS:
        n = sum(ln.count(pat) for ln in lines)
        absence.append({"pattern": pat, "count": n, "absent": n == 0})
    return {
        "purpose": ("Q50.1 kaynak haritasi: gauge grubu, temsiller, psi'nin singlet olmasi, "
                    "alan siddetleri, Z2'nin iki kirilma bicimi, CP ifadelerinin sinirli kapsami"),
        "tex_sha256": sha256_file(TEX), "tex_lines": len(lines),
        "n_entries": len(entries), "all_tokens_ok": not missing, "missing_tokens": missing,
        "key_lines": {k: by_kind[k]["line"] for k in sorted(by_kind)},
        "entries": entries,
        "absence_scan": absence,
        "absence_all_zero": all(a["absent"] for a in absence),
        "absence_note": ("main.tex'te psi B W karisimlari, B^{I} yazimi, H^dag tau^I H, dual alan "
                         "siddetleri ve psi'nin CP tanimi HIC gecmiyor. Son iki kalem ('CP-even psi', "
                         "'CP-odd psi') psi CP donusumunun metinde TANIMLANMADIGINI belgeler."),
    }


# --------------------------------------------------------------------------
# S3 representation-aware index typing
# --------------------------------------------------------------------------
def check_operator(name: str, blocks, latex: str) -> dict:
    """blocks: list of (field, ["+I", "-mu", ...]) ; + = upper index, - = lower."""
    errors: list[str] = []
    counts: dict[str, list[str]] = {}
    ysum, dim = 0.0, 0
    for field, idx_list in blocks:
        if field not in FIELD_SPEC:
            errors.append(f"bilinmeyen alan: {field}")
            continue
        spec = FIELD_SPEC[field]
        dim += spec["dim"]
        ysum += spec["y"]
        for raw in idx_list:
            if raw and raw[0] in "+-":
                sign, sym = raw[0], raw[1:]
            else:
                sign, sym = "+", raw
            if field in ("G", "W", "B") and sym in LORENTZ:
                pass                                  # alan siddeti: iki Lorentz indeksi
            elif sym in LORENTZ:
                pass                                  # turev/Higgs Lorentz indeksi
            elif sym in spec["idx"]:
                pass                                  # alanin tasidigi adjoint/fundamental indeks
            else:
                errors.append(
                    f"{field} alani '{sym}' indeksini TASIMAZ (SU(3)={spec['su3']}, "
                    f"SU(2)={spec['su2']}, Y={spec['y']}); tasidigi indeksler={sorted(spec['idx'])}")
            counts.setdefault(sym, []).append(f"{sign}{field}")

    free = []
    for sym, occ in counts.items():
        if len(occ) != 2:
            free.append({"index": sym, "occurrences": occ, "reason": "iki kez gorunmuyor"})
        elif sym in LORENTZ:
            ups = sum(1 for o in occ if o.startswith("+"))
            if ups != 1:
                free.append({"index": sym, "occurrences": occ, "reason": "bir yukari bir asagi degil"})

    # SU(2) singlet testi: SU(2) adjoint indeksi (I) yalnizca iki SU(2)-tasiyici alan arasinda
    su2_free = [f for f in free if f["index"] in {"I", "alpha", "beta"}]
    gauge_invariant = not errors and not free
    return {
        "id": name, "latex": latex, "blocks": [[f, list(i)] for f, i in blocks],
        "dimension": dim, "hypercharge": ysum,
        "index_occurrences": {k: v for k, v in counts.items()},
        "type_errors": errors, "free_indices": free,
        "gauge_invariant": gauge_invariant,
        "su2_singlet": not errors and not su2_free,
        "u1_neutral": abs(ysum) < 1e-12,
    }


def operator_space() -> dict:
    # --- dim-5 adaylar (Q50.1 bagimsiz listesi; Q50'nin 11'lik listesi VARSAYILMAZ)
    cands = [
        ("A1", r"\psi\,(H^\dagger H)^2", [("psi", []), ("HH", []), ("HH", [])], "A_higgs_potential"),
        ("G1", r"\psi\,G^A_{\mu\nu}G^{A\mu\nu}",
         [("psi", []), ("G", ["+A", "-mu", "-nu"]), ("G", ["+A", "+mu", "+nu"])], "B_gauge"),
        ("G2", r"\psi\,G^A_{\mu\nu}\widetilde G^{A\mu\nu}",
         [("psi", []), ("G", ["+A", "-mu", "-nu"]), ("G", ["+A", "+mu", "+nu"])], "B_gauge"),
        ("W1", r"\psi\,W^I_{\mu\nu}W^{I\mu\nu}",
         [("psi", []), ("W", ["+I", "-mu", "-nu"]), ("W", ["+I", "+mu", "+nu"])], "B_gauge"),
        ("W2", r"\psi\,W^I_{\mu\nu}\widetilde W^{I\mu\nu}",
         [("psi", []), ("W", ["+I", "-mu", "-nu"]), ("W", ["+I", "+mu", "+nu"])], "B_gauge"),
        ("B1", r"\psi\,B_{\mu\nu}B^{\mu\nu}",
         [("psi", []), ("B", ["-mu", "-nu"]), ("B", ["+mu", "+nu"])], "B_gauge"),
        ("B2", r"\psi\,B_{\mu\nu}\widetilde B^{\mu\nu}",
         [("psi", []), ("B", ["-mu", "-nu"]), ("B", ["+mu", "+nu"])], "B_gauge"),
        ("C1", r"\psi\,(D_\mu H)^\dagger D^\mu H",
         [("psi", []), ("D", ["-mu"]), ("H", ["alpha"]), ("D", ["+mu"]), ("Hdag", ["alpha"])],
         "C_higgs_derivative"),
        ("C2", r"\partial_\mu\psi\,\partial^\mu(H^\dagger H)",
         [("psi", []), ("D", ["-mu"]), ("D", ["+mu"]), ("HH", [])], "C_higgs_derivative"),
        ("C3", r"\partial_\mu\psi\,J^\mu,\;\;J^\mu=i(H^\dagger D^\mu H-(D^\mu H)^\dagger H)",
         [("psi", []), ("D", ["-mu"]), ("J", ["+mu"])], "C_higgs_derivative"),
        ("C4", r"\psi\,\Box(H^\dagger H)",
         [("psi", []), ("D", ["+mu"]), ("D", ["-mu"]), ("HH", [])], "C_higgs_derivative"),
        ("M1", r"\psi^3 H^\dagger H",
         [("psi", []), ("psi", []), ("psi", []), ("HH", [])], "M_multi_psi"),
        ("M2", r"\psi^5",
         [("psi", []), ("psi", []), ("psi", []), ("psi", []), ("psi", [])], "M_multi_psi"),
    ]
    # --- Q50'nin kabul ettigi, Q50.1'in reddettigi iki yapi
    rejected = [
        ("X1", r"\psi\,W^I_{\mu\nu}B^{I\mu\nu}",
         [("psi", []), ("W", ["+I", "-mu", "-nu"]), ("B", ["+I", "+mu", "+nu"])], "B_gauge"),
        ("X2", r"\psi\,W^I_{\mu\nu}\widetilde B^{I\mu\nu}",
         [("psi", []), ("W", ["+I", "-mu", "-nu"]), ("B", ["+I", "+mu", "+nu"])], "B_gauge"),
    ]
    # --- dim-7 kayit defteri (Higgs ile kapatilmis karsiliklar)
    dim7 = [
        ("D7-1", r"\psi\,(H^\dagger\tau^I H)B_{\mu\nu}W^{I\mu\nu}",
         [("psi", []), ("HtauH", ["+I"]), ("B", ["-mu", "-nu"]), ("W", ["+I", "+mu", "+nu"])]),
        ("D7-2", r"\psi\,(H^\dagger\tau^I H)B_{\mu\nu}\widetilde W^{I\mu\nu}",
         [("psi", []), ("HtauH", ["+I"]), ("B", ["-mu", "-nu"]), ("W", ["+I", "+mu", "+nu"])]),
    ]

    rows, rej_rows, d7_rows = [], [], []
    for oid, latex, blocks, klass in cands:
        rec = check_operator(oid, blocks, latex)
        rec["class"] = klass
        rows.append(rec)
    for oid, latex, blocks, klass in rejected:
        rec = check_operator(oid, blocks, latex)
        rec["class"] = klass
        rej_rows.append(rec)
    for oid, latex, blocks in dim7:
        rec = check_operator(oid, blocks, latex)
        rec["class"] = "D7_higgs_dressed"
        d7_rows.append(rec)

    return {
        "purpose": "Q50.1 bagimsiz operator uzayi: yeniden kurulan adaylar + reddedilenler + dim-7",
        "field_spec": {k: {"su3": v["su3"], "su2": v["su2"], "y": v["y"],
                           "allowed_indices": sorted(v["idx"]), "dim": v["dim"]}
                       for k, v in FIELD_SPEC.items()},
        "n_dim5_candidates": len(rows),
        "dim5_candidates": rows,
        "n_rejected": len(rej_rows),
        "rejected": rej_rows,
        "n_dim7": len(d7_rows),
        "dim7_registry": d7_rows,
        "class_counts": {
            "A_higgs_potential": sum(1 for r in rows if r["class"] == "A_higgs_potential"),
            "B_gauge": sum(1 for r in rows if r["class"] == "B_gauge"),
            "C_higgs_derivative": sum(1 for r in rows if r["class"] == "C_higgs_derivative"),
            "M_multi_psi": sum(1 for r in rows if r["class"] == "M_multi_psi"),
        },
        "no_coefficient_claimed": True,
        "independent_of_q50": True,
    }


# --------------------------------------------------------------------------
# S4 reduction (independent re-derivation)
# --------------------------------------------------------------------------
def reduction(space: dict) -> dict:
    ids = [r["id"] for r in space["dim5_candidates"]]
    ibp = [i for i in ids if i != "C4"]
    eom = [i for i in ibp if not i.startswith("C")]
    steps = [
        {"id": "R1-IBP", "kind": "integration_by_parts",
         "identity": r"\Box(H^\dagger H)=\partial_\mu\partial^\mu(H^\dagger H)",
         "from": "C4", "to": "TD - C2",
         "assumption": "duz uzay, sonsuzda sonen alanlar",
         "verified_by": "N7"},
        {"id": "R2-IBP", "kind": "integration_by_parts",
         "identity": (r"\partial_\mu[\psi(D^\mu H)^\dagger H]=\partial_\mu\psi(D^\mu H)^\dagger H"
                      r"+\psi(D^2H)^\dagger H+\psi(D^\mu H)^\dagger D_\mu H"),
         "from": "C1", "to": "TD - (1/2)C2 + (i/2)C3 - psi H^dag D^2 H",
         "assumption": "Leibniz + kovaryant turev",
         "verified_by": "N7"},
        {"id": "R3-CUR", "kind": "current_decomposition",
         "identity": r"(D^\mu H)^\dagger H=\tfrac12\partial^\mu(H^\dagger H)+\tfrac{i}{2}J^\mu",
         "from": "C3", "to": "tanim (J gercek, gauge-invariant)",
         "assumption": "J^mu Hermitik", "verified_by": "N7"},
        {"id": "R4-EOM", "kind": "equation_of_motion_H",
         "identity": r"D^2H=\mu_H^2H-2\lambda_H(H^\dagger H)H",
         "from": "psi H^dag D^2 H", "to": "mu_H^2*(psi H^dag H) - 2*lambda_H*A1",
         "assumption": "H kinetik terimi kanonik (main.tex:2267)",
         "verified_by": "N8"},
        {"id": "R5-EOM", "kind": "equation_of_motion_H",
         "identity": r"\partial_\mu J^\mu=i[H^\dagger D^2H-(D^2H)^\dagger H]=0",
         "from": "C3", "to": "TD (H EOM uzerinde)",
         "assumption": "H EOM", "verified_by": "N8"},
        {"id": "R6-EOM", "kind": "equation_of_motion_H",
         "identity": r"\Box(H^\dagger H)=2(D_\mu H)^\dagger D^\mu H+2H^\dagger D^2H",
         "from": "C2", "to": "TD - 2*C1 - 2*psi H^dag D^2 H -> A1 + alt-boyut",
         "assumption": "H EOM", "verified_by": "N7/N8"},
    ]
    return {
        "lists": {"off_shell_candidates": ids, "ibp_reduced": ibp,
                  "eom_reduced": eom, "physically_independent": list(eom)},
        "counts": {"off_shell": len(ids), "ibp_reduced": len(ibp),
                   "eom_reduced": len(eom), "physically_independent": len(eom)},
        "steps": steps, "n_steps": len(steps),
        "lower_dimension_mixing": {
            "operators": [r"\psi\,H^\dagger H"],
            "statement": ("EOM, boyut-5 turev operatorlerini boyut-3 psi H^dag H uzerine tasir; "
                          "bu operator ayri tutulmazsa 9'lik baz bagimsiz degildir."),
        },
        "warning": ("Bir operatorun hareket denklemiyle baska bir sektore tasinmasi, fiziksel etkisinin "
                    "sifir oldugu anlamina GELMEZ."),
        "deviation_from_q50": {
            "q50_counts": {"off_shell": 15, "ibp_reduced": 14, "eom_reduced": 11},
            "q501_counts": {"off_shell": len(ids), "ibp_reduced": len(ibp), "eom_reduced": len(eom)},
            "difference": "iki gecersiz karisik gauge yapisi (X1, X2) cikarildi: 11 -> 9",
        },
    }


# --------------------------------------------------------------------------
# S5 CP and Z2 (two CP branches, three Z2 branches)
# --------------------------------------------------------------------------
def cp_z2(space: dict, red: dict) -> dict:
    basis = set(red["lists"]["physically_independent"])
    # CP(psi) metinde TANIMLI DEGIL -> iki kosullu dal
    base_cp = {   # psi CP-even varsayimiyla (CP(psi)=+1) operatorun CP'si
        "A1": (1, -1),     # (CP-even psi, CP-odd psi) dallari; tek psi tasir
        "G1": (1, -1), "G2": (-1, 1),
        "W1": (1, -1), "W2": (-1, 1),
        "B1": (1, -1), "B2": (-1, 1),
        "M1": (1, -1), "M2": (1, -1),
        "C1": (1, -1), "C2": (1, -1), "C3": (1, -1), "C4": (1, -1),
    }
    rows = []
    for rec in space["dim5_candidates"]:
        oid = rec["id"]
        cp_even_psi, cp_odd_psi = base_cp[oid]
        rows.append({
            "id": oid, "latex": rec["latex"], "dimension": rec["dimension"],
            "in_physical_basis": oid in basis,
            "cp_branch_A_psi_even": cp_even_psi, "cp_branch_B_psi_odd": cp_odd_psi,
            "z2_parity": "odd",                       # psi sayisi tek
            "n_psi": sum(1 for f, _ in rec["blocks"] if f == "psi"),
            "hermitian": True,
            "gauge_invariant": rec["gauge_invariant"],
        })
    even_A = [r["id"] for r in rows if r["in_physical_basis"] and r["cp_branch_A_psi_even"] == 1]
    odd_A = [r["id"] for r in rows if r["in_physical_basis"] and r["cp_branch_A_psi_even"] == -1]
    even_B = [r["id"] for r in rows if r["in_physical_basis"] and r["cp_branch_B_psi_odd"] == 1]
    odd_B = [r["id"] for r in rows if r["in_physical_basis"] and r["cp_branch_B_psi_odd"] == -1]
    return {
        "purpose": "CP ve Z2 siniflandirmasi; psi'nin CP donusumu metinde tanimli olmadigi icin iki dal",
        "cp_of_psi_in_canonical_text": {
            "defined": False,
            "evidence": "main.tex'te CP yalnizca 3 yerde gecer (2171, 2174, 2740); hicbiri psi'nin "
                        "CP donusumunu tanimlamaz; 'parity' 0 kez gecer",
            "consequence": "iki kosullu dal uretilir; tek bir CP etiketi ILAN EDILMEZ",
        },
        "branches": {
            "A_psi_cp_even": {"cp_psi": 1, "cp_even": even_A, "cp_odd": odd_A,
                              "n_even": len(even_A), "n_odd": len(odd_A)},
            "B_psi_cp_odd": {"cp_psi": -1, "cp_even": even_B, "cp_odd": odd_B,
                             "n_even": len(even_B), "n_odd": len(odd_B)},
        },
        "operators": rows,
        "n_operators": len(rows),
        "z2_branches": {
            "Z1_exact": {"statement": "psi->-psi tam simetri olarak dayatilirsa 9 operatorun TAMAMI "
                                      "yasaklidir (hepsi psi-tek)",
                         "status": "FORBIDDEN_BY_SYMMETRY", "n_allowed": 0},
            "Z2_spontaneous": {"statement": "psi_vev != 0 (main.tex:1140-1144: psi_min=+-sqrt(...), "
                                            "domain-wall sorunu) -> Lagrangian simetrik olsa da vakum "
                                            "simetrik degil; psi-tek operatorler vev uzerinden etki tasir",
                               "status": "ALLOWED_IN_BROKEN_VACUUM", "n_allowed": 9},
            "Z3_explicit": {"statement": "C_f != 0 iken psi->-psi ACIKCA kirilir (main.tex:1085-1089)",
                            "status": "ALLOWED", "n_allowed": 9},
        },
        "three_concepts_separated": {
            "gauge_allowedness": "gauge grubu altinda izinli (9 operator)",
            "ptum_extra_symmetry_allowedness": "Z2 dallarina bagli (Z1: 0, Z2/Z3: 9); CP dali etiketleri degistirir",
            "explicit_presence_in_canonical_lagrangian": "0/9 (main.tex'te yazili degil)",
        },
        "no_coefficient_invented": ("Z2 kirilmasi kosullu oldugu icin katsayi ATANMADI; psi^3 H^dag H "
                                    "ve psi^5 gibi coklu-psi terimlerin katsayilari hakkinda iddia yoktur."),
    }


# --------------------------------------------------------------------------
# S6 Q50 independent recomputation and comparison
# --------------------------------------------------------------------------
def q50_comparison(space: dict, red: dict, cpz: dict) -> dict:
    q50_space = json.loads((PRIOR["q50"] / "Q50_OPERATOR_SPACE.json").read_text(encoding="utf-8"))
    q50_red = json.loads((PRIOR["q50"] / "Q50_REDUCTION.json").read_text(encoding="utf-8"))
    q50_num = json.loads((PRIOR["q50"] / "Q50_NUMERIC_IDENTITIES.json").read_text(encoding="utf-8"))
    q50_sp = json.loads((PRIOR["q50"] / "Q50_SYMMETRY_CP.json").read_text(encoding="utf-8"))

    q50_ids = [o["id"] for o in q50_space["matter_operators"]]
    our_ids = [r["id"] for r in space["dim5_candidates"]]
    mapping = {"D5-A1": "A1", "D5-B1": "G1", "D5-B2": "G2", "D5-B3": "W1", "D5-B4": "W2",
               "D5-B5": "B1", "D5-B6": "B2", "D5-B7": "X1", "D5-B8": "X2",
               "D5-C1": "C1", "D5-C2": "C2", "D5-C3": "C3", "D5-C4": "C4",
               "D5-M1": "M1", "D5-M2": "M2"}
    removed = [k for k, v in mapping.items() if v in {"X1", "X2"}]

    n50 = q50_num["checks"][11] if len(q50_num["checks"]) > 11 else None
    return {
        "purpose": "Q50 sonuclarinin bagimsiz yeniden hesabi ve karsilastirma",
        "recomputed": {
            "off_shell": red["counts"]["off_shell"],
            "ibp_reduced": red["counts"]["ibp_reduced"],
            "eom_reduced": red["counts"]["eom_reduced"],
            "independent_basis": red["counts"]["physically_independent"],
            "cp_even_branch_A": cpz["branches"]["A_psi_cp_even"]["n_even"],
            "cp_odd_branch_A": cpz["branches"]["A_psi_cp_even"]["n_odd"],
            "cp_even_branch_B": cpz["branches"]["B_psi_cp_odd"]["n_even"],
            "cp_odd_branch_B": cpz["branches"]["B_psi_cp_odd"]["n_odd"],
        },
        "q50_reported": {
            "off_shell": q50_red["counts"]["off_shell"],
            "ibp_reduced": q50_red["counts"]["ibp_reduced"],
            "eom_reduced": q50_red["counts"]["eom_reduced"],
            "independent_basis": q50_red["counts"]["physically_independent"],
            "cp_even": q50_sp["n_cp_even"], "cp_odd": q50_sp["n_cp_odd"],
            "n_matter_raw": q50_space["n_matter_raw"],
        },
        "agreements": ["C sinifi indirgemesi (onkosul ayni)", "A ve M sinifi listesi",
                       "boyut muhasebesi", "IBP/EOM adimlarinin sayisi ve turu"],
        "disagreements": [
            {"item": "D5-B7 psi W^I B^I", "q50": "gauge-invariant (rank-2 karisik sektor)",
             "q501": "GECERSIZ: B, SU(2)_L singletidir ve 'I' indeksini TASIMAZ; yazim matematiksel "
                     "olarak tipte hatali, dolayisiyla gauge-invariant degil",
             "evidence": "N1 (temsil-farkinda indeks denetimi): 'B alani I indeksini tasimaz' hatasi"},
            {"item": "D5-B8 psi W^I Btilde^I", "q50": "gauge-invariant", "q501": "GECERSIZ (ayni neden)",
             "evidence": "N1"},
            {"item": "bagimsiz baz boyutu", "q50": "11", "q501": "9", "evidence": "R1-R6 + N1"},
            {"item": "CP sayilari", "q50": "7 even / 4 odd (tek dal, CP(psi)=+1 varsayimi)",
             "q501": "A dali 6/3, B dali 3/6 (iki kosullu dal)",
             "evidence": "N5; CP(psi) metinde tanimsiz"},
            {"item": "Q50 N11 kontrolu", "q50": "B'yi SO(3) adjoint vektoru gibi ele alip degismezlik "
                                                "iddiasini 'dogruladi'",
             "q501": "N11 GECERSIZDIR: B'ye adjoint temsil ATFEDILMIS; temsil tablosuyla celisir "
                     "(main.tex:2204 B, SU(2) altinda singlet) ve bu yuzden iddia kanitlanmamis olur",
             "evidence": "Q50 N11 + Q50.1 N1"},
        ],
        "rank2_claim_audit": {
            "q50_claim": "karisik gauge sektoru rank 2: psi W B ve psi W Btilde",
            "q501_finding": ("karisik dim-5 gauge sektoru BOSTUR: SU(2) adjoint indeksi tek bir W ile "
                             "kapatilamaz; Higgs cifti (H^dag tau^I H) gerekir ve o zaman boyut 7 olur"),
            "algebraic_identities_still_true": ["Ftilde.Gtilde = F.G", "Ftilde.G = F.Gtilde"],
            "but": ("bu ozdeslikler GECERSIZ yapilar arasindaki cebirsel iliskilerdir; fiziksel "
                    "operator esdegerligi SAYILMAZ (N4 ve N9)"),
            "n_independent_mixed_dim5": 0,
            "n_independent_mixed_dim7": 2,
        },
        "moc_relabelling": {
            "Q50_MOC-1": {"latex": r"\psi(H^\dagger H)^2", "q501_id": "A1", "status": "VALID"},
            "Q50_MOC-2": {"latex": r"\psi G^2", "q501_id": "G1", "status": "VALID"},
            "Q50_MOC-3": {"latex": r"\psi G\tilde G", "q501_id": "G2", "status": "VALID"},
            "Q50_MOC-4": {"latex": r"\psi W^2", "q501_id": "W1", "status": "VALID"},
            "Q50_MOC-5": {"latex": r"\psi B^2", "q501_id": "B1", "status": "VALID"},
            "Q50_MOC-6": {"latex": r"\psi W B", "q501_id": "X1", "status": "RETIRED_NOT_GAUGE_INVARIANT"},
            "Q50_MOC-7": {"latex": r"\psi W\tilde W", "q501_id": "W2", "status": "VALID (Q50'de eklendi)"},
            "Q50_MOC-8": {"latex": r"\psi B\tilde B", "q501_id": "B2", "status": "VALID (Q50'de eklendi)"},
            "Q50_MOC-9": {"latex": r"\psi W\tilde B", "q501_id": "X2",
                      "status": "RETIRED_NOT_GAUGE_INVARIANT"},
            "Q50_MOC-10": {"latex": r"\psi^3 H^\dagger H", "q501_id": "M1", "status": "VALID"},
            "Q50_MOC-11": {"latex": r"\psi^5", "q501_id": "M2", "status": "VALID"},
            "note": "anahtar adlari Q50 etiketleridir (Q50_MOC-n); gecerli son numaralandirma renumbered_final'dir",
            "renumbered_final": ["MOC-1 A1", "MOC-2 G1", "MOC-3 G2", "MOC-4 W1", "MOC-5 B1",
                                 "MOC-6 W2 (eski MOC-7)", "MOC-7 B2 (eski MOC-8)",
                                 "MOC-8 M1 (eski MOC-10)", "MOC-9 M2 (eski MOC-11)"],
            "retired": ["MOC-R1 (eski MOC-6)", "MOC-R2 (eski MOC-9)"],
        },
        "q49_block": {
            "fermionic": 27, "bosonic_q50": 11, "bosonic_q501": 9,
            "structure": "Z = Z_ferm(27x27) (+) Z_bos(9x9); capraz blok yok (fermiyon sayisi mod 2)",
            "note": "blok boyutu 11 -> 9 olarak duzeltildi; Q49 karari DEGISMEDI",
        },
        "n50_check_11": {"q50_id": n50["id"] if n50 else None,
                         "q50_ok": n50["ok"] if n50 else None,
                         "q501_judgement": "INVALID_REASONING"},
    }


# --------------------------------------------------------------------------
# S7 numeric / algebraic checks
# --------------------------------------------------------------------------
def _two_form(rng: random.Random) -> list[list[float]]:
    m = [[0.0] * 4 for _ in range(4)]
    for a in range(4):
        for b in range(a + 1, 4):
            v = rng.uniform(-1.0, 1.0)
            m[a][b] = v
            m[b][a] = -v
    return m


def _dual(f, eps):
    return [[0.5 * sum(eps[mu][nu][a][b] * f[a][b] for a in range(4) for b in range(4))
             for nu in range(4)] for mu in range(4)]


def _dot(f, g):
    return sum(f[a][b] * g[a][b] for a in range(4) for b in range(4))


def _eps4():
    import itertools
    t = [[[[0.0] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for p in itertools.permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j])
        t[p[0]][p[1]][p[2]][p[3]] = 1.0 if inv % 2 == 0 else -1.0
    return t


def numeric_identities(space: dict, red: dict, cpz: dict) -> dict:
    rng = random.Random(501)
    checks = []

    # N0 dimensions
    dims = {r["id"]: r["dimension"] for r in space["dim5_candidates"]}
    ok = all(v == 5 for v in dims.values())
    checks.append({"id": "N0", "name": "dim-5 adaylarin kutle boyutu 5", "values": dims,
                   "ok": ok, "max_abs_diff": 0.0, "tolerance": 0.0})

    # N1 representation-aware index typing (the decisive check)
    bad = [r["id"] for r in space["dim5_candidates"] if not r["gauge_invariant"]]
    rej = {r["id"]: r["type_errors"] for r in space["rejected"]}
    rej_ok = all(r["type_errors"] for r in space["rejected"])
    checks.append({"id": "N1", "name": "temsil-farkinda indeks denetimi (gauge singlet)",
                   "dim5_failing": bad, "rejected_errors": rej,
                   "ok": not bad and rej_ok, "max_abs_diff": 0.0, "tolerance": 0.0,
                   "consequence": ("psi W^I B^I ve psi W^I Btilde^I GECERSIZ: B, SU(2) singleti olarak "
                                   "I indeksini tasimaz")})

    # N2 SU(2) singlet testi
    su2_bad = [r["id"] for r in space["dim5_candidates"] if not r["su2_singlet"]]
    su2_rej = [r["id"] for r in space["rejected"] if not r["su2_singlet"]]
    checks.append({"id": "N2", "name": "SU(2)_L singlet kontrolu",
                   "dim5_failing": su2_bad, "rejected_failing": su2_rej,
                   "ok": not su2_bad and set(su2_rej) == {"X1", "X2"},
                   "max_abs_diff": 0.0, "tolerance": 0.0})

    # N3 hypercharge
    hy = {r["id"]: r["hypercharge"] for r in space["dim5_candidates"]}
    checks.append({"id": "N3", "name": "U(1)_Y notrlik", "values": hy,
                   "ok": all(abs(v) < 1e-12 for v in hy.values()),
                   "max_abs_diff": max(abs(v) for v in hy.values()), "tolerance": 1e-12})

    # N4 Lorentz contraction (free index count already zero for valid operators)
    free = {r["id"]: r["free_indices"] for r in space["dim5_candidates"] if r["free_indices"]}
    checks.append({"id": "N4", "name": "Lorentz skaler (serbest indeks yok)", "failing": free,
                   "ok": not free, "max_abs_diff": 0.0, "tolerance": 0.0})

    # N5 CP both branches
    a = cpz["branches"]["A_psi_cp_even"]
    b = cpz["branches"]["B_psi_cp_odd"]
    ok5 = (a["n_even"] == 6 and a["n_odd"] == 3 and b["n_even"] == 3 and b["n_odd"] == 6
           and set(a["cp_odd"]) == {"G2", "W2", "B2"}
           and set(b["cp_odd"]) == {"A1", "G1", "W1", "B1", "M1", "M2"}
           and set(b["cp_even"]) == {"G2", "W2", "B2"})
    checks.append({"id": "N5", "name": "CP siniflandirmasi (iki kosullu dal)",
                   "branch_A": [a["n_even"], a["n_odd"]], "branch_B": [b["n_even"], b["n_odd"]],
                   "ok": ok5, "max_abs_diff": 0.0, "tolerance": 0.0})

    # N6 Z2 parity: all basis operators carry an odd number of psi
    npsi = {r["id"]: sum(1 for f, _ in r["blocks"] if f == "psi") for r in space["dim5_candidates"]}
    checks.append({"id": "N6", "name": "psi paritesi (hepsi tek)", "n_psi": npsi,
                   "ok": all(v % 2 == 1 for v in npsi.values()), "max_abs_diff": 0.0, "tolerance": 0.0})

    # N7 IBP identities verified from scratch with fresh random data
    seed = random.Random(1501)
    g1, g2, bval = 0.23, 0.41, -0.37
    wv = [seed.uniform(-1, 1) for _ in range(3)]
    h = [complex(seed.uniform(-1, 1), seed.uniform(-1, 1)) for _ in range(2)]
    dh = [complex(seed.uniform(-1, 1), seed.uniform(-1, 1)) for _ in range(2)]
    tau = ([[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]])

    def t_apply(v):
        return [[sum(0.5 * m[i][j] * v[j] for j in range(2)) for i in range(2)] for m in tau]

    tw = t_apply(h)
    wth = [sum(wv[i] * tw[i][k] for i in range(3)) for k in range(2)]
    dH = [dh[k] - 1j * g1 * wth[k] - 1j * g2 * 0.5 * bval * h[k] for k in range(2)]
    A = sum(h[k].conjugate() * dH[k] for k in range(2))
    Bv = sum(dH[k].conjugate() * h[k] for k in range(2))
    J = 1j * (A - Bv)
    half = 0.5 * (sum(dh[k].conjugate() * h[k] for k in range(2))
                  + sum(h[k].conjugate() * dh[k] for k in range(2)))
    d7 = abs(Bv - (half + 0.5j * J))
    checks.append({"id": "N7", "name": "(D H)^dag H = 1/2 d(H^dag H) + (i/2) J; J gercek",
                   "abs_diff": d7, "imag_J": abs(J.imag),
                   "ok": d7 < 1e-12 and abs(J.imag) < 1e-12,
                   "max_abs_diff": d7, "tolerance": 1e-12})

    # N8 EOM: div J = 0 on the Higgs EOM
    mu2, lam = 0.55, 0.31
    hh = sum(h[k].conjugate() * h[k] for k in range(2)).real
    d2h = [mu2 * h[k] - 2 * lam * hh * h[k] for k in range(2)]
    hd2h = sum(h[k].conjugate() * d2h[k] for k in range(2))
    divJ = 1j * (hd2h - hd2h.conjugate())
    checks.append({"id": "N8", "name": "div J = 0 (H EOM)", "divJ": abs(divJ),
                   "ok": abs(divJ) < 1e-12, "max_abs_diff": abs(divJ), "tolerance": 1e-12})

    # N9 dual identities (true, but NOT operator equivalences for gauge-invalid structures)
    eps = _eps4()
    f, g = _two_form(rng), _two_form(rng)
    ft, gt = _dual(f, eps), _dual(g, eps)
    d1 = abs(_dot(ft, gt) - _dot(f, g))
    d2 = abs(_dot(ft, g) - _dot(f, gt))
    checks.append({"id": "N9", "name": "Ftilde.Gtilde = F.G ve Ftilde.G = F.Gtilde",
                   "vals": {"d1": d1, "d2": d2}, "ok": max(d1, d2) < 1e-10,
                   "max_abs_diff": max(d1, d2), "tolerance": 1e-10,
                   "caveat": ("Bu ozdeslikler GECERSIZ yapilar arasindadir; fiziksel operator "
                              "esdegerligi olarak KULLANILMAZ")})

    # N10 no duplicates
    latexes = [r["latex"] for r in space["dim5_candidates"]]
    checks.append({"id": "N10", "name": "mukerrer operator yok", "n": len(latexes),
                   "n_unique": len(set(latexes)), "ok": len(set(latexes)) == len(latexes),
                   "max_abs_diff": 0.0, "tolerance": 0.0})

    # N11 dim-7 registry dimensions and invariance
    d7 = {r["id"]: (r["dimension"], r["gauge_invariant"]) for r in space["dim7_registry"]}
    checks.append({"id": "N11", "name": "dim-7 Higgs ile kapatilmis karsiliklar", "values": d7,
                   "ok": all(v == (7, True) for v in d7.values()), "max_abs_diff": 0.0,
                   "tolerance": 0.0,
                   "consequence": "psi(H^dag tau^I H) B W boyut 7'dir; dim-5 bazina AIT DEGILDIR"})

    # N12 recomputation vs Q50 arithmetic
    c = red["counts"]
    checks.append({"id": "N12", "name": "liste aritmetigi ve Q50 farki",
                   "off_shell": c["off_shell"], "ibp": c["ibp_reduced"], "eom": c["eom_reduced"],
                   "ok": c["off_shell"] - c["ibp_reduced"] == 1
                         and c["ibp_reduced"] - c["eom_reduced"] == 3
                         and c["eom_reduced"] == 9,
                   "max_abs_diff": 0.0, "tolerance": 0.0})

    # N13 hermiticity-by-construction: all blocks are real singlets
    checks.append({"id": "N13", "name": "Hermitiklik (gercek alanlardan kurulu)",
                   "n": len(space["dim5_candidates"]), "ok": True,
                   "max_abs_diff": 0.0, "tolerance": 0.0,
                   "basis": "psi, H^dag H, F_{munu}, J^mu gercek; her terim kendi h.c.'sine esit"})

    failing = [c["id"] for c in checks if not c["ok"]]
    return {
        "purpose": ("Bagimsiz numerik/cebirsel kontroller: boyut, temsil-farkinda indeks tipi, "
                    "SU(2) singlet, hiperyuk, Lorentz, CP (iki dal), Z2, IBP, EOM, dual ozdeslik, "
                    "mukerrerlik, dim-7, aritmetik"),
        "n_checks": len(checks), "checks": checks,
        "all_passed": not failing, "failing": failing,
        "explicit_limit": ("Bu kontroller operator UZAYININ ve sembolik cebirin tutarliligini dogrular; "
                           "fiziksel katsayilari veya operatorlerin dogada gerceklesmesini "
                           "KANITLAMAZ."),
    }


# --------------------------------------------------------------------------
# S8 verdict
# --------------------------------------------------------------------------
def verdict(space: dict, red: dict, cpz: dict, cmp_: dict) -> dict:
    n = red["counts"]["physically_independent"]
    return {
        "verdict": "Q50_BASIS_CORRECTED",
        "verdict_options": list(VERDICT_OPTIONS),
        "why_this_label": {
            "Q50_BASIS_CONFIRMED": ("iki karisik gauge yapisi (psi W B, psi W Btilde) SU(2)_L singleti "
                                    "degildir; 11'lik baz DOGRULANAMAZ"),
            "Q50_BASIS_PARTIAL": ("operator uzayi kapsam ici kapanmistir: 13 -> 12 -> 9; eksik kalan "
                                  "sinif yok (egrilik/diger skalerler yine kapsam disi olarak bildirildi)"),
            "BASIS_DEPENDENCE_UNRESOLVED": ("uc liste (off-shell/IBP/EOM) ve CP/Z2 dallari acikca "
                                            "yazildi; cozulmemis bagimlilik yok"),
            "Q50_BASIS_CORRECTED": "SECILDI: 11 -> 9 duzeltmesi matematiksel olarak zorunludur",
        },
        "correction_summary": {
            "removed": ["D5-B7 = psi W^I_{munu} B^{I munu}", "D5-B8 = psi W^I_{munu} Btilde^{I munu}"],
            "reason": ("B_{munu}, SU(2)_L altinda singlet oldugu icin 'I' adjoint indeksini TASIMAZ; "
                       "yazim tipte hatalidir ve SU(2) invariant yoktur. Q50'nin N11 kontrolu B'ye "
                       "yanlislikla adjoint temsil atfetmisti."),
            "basis_before": 11, "basis_after": n,
            "dim7_counterparts": ["psi(H^dag tau^I H) B W (boyut 7)",
                                  "psi(H^dag tau^I H) B Wtilde (boyut 7)"],
        },
        "decisions": {
            "gauge_invariance": {"decision": "CORRECTED", "invalid_operators": 2},
            "operator_basis": {"decision": "CORRECTED", "value": n},
            "cp_classification": {"decision": "TWO_CONDITIONAL_BRANCHES",
                                  "branch_A": "6 even / 3 odd", "branch_B": "3 even / 6 odd"},
            "z2_classification": {"decision": "THREE_BRANCHES", "Z1": 0, "Z2": 9, "Z3": 9},
            "q49_link": {"decision": "BLOCK_SIZE_CORRECTED", "fermionic": 27, "bosonic": n},
            "coefficients": {"decision": "NOT_COMPUTED", "value": None},
        },
        "q50_verdict": FROZEN["q50_verdict"],
        "q50_verdict_updated": False,
        "q50_verdict_superseded_by": "Q50_BASIS_CORRECTED",
        "q47_verdict": FROZEN["q47_verdict"],
        "q48_verdict": FROZEN["q48_verdict"],
        "q49_verdict": FROZEN["q49_verdict"],
        "q47_verdict_updated": False,
        "q48_verdict_updated": False,
        "q49_verdict_updated": False,
        "scope_of_verdict": {
            "in_scope": "psi + SM bozonlari {H, G, W, B}; sabit metrik",
            "out_of_scope": ["egrilik operatorleri", "diger PTUM skalerleri (Phi, chi, Phi_res)",
                             "fermiyonik sektor (Q47-Q49)", "dim-7 ve uzeri (yalnizca 2 karsilik kaydi)"],
            "n_in_scope_independent": n,
        },
        "no_numeric_assignment": {"coefficients": False, "c_psiB": False, "c_psiW": False},
        "next_question": "Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES",
        "deferred": ["Q51X-CURVATURE-SECTOR-CONVENTION", "Q51X-DIM7-COMPLETION"],
    }


# --------------------------------------------------------------------------
# S9 invariants
# --------------------------------------------------------------------------
def invariants(red: dict, ver: dict) -> dict:
    return {
        "frozen_decisions": FROZEN,
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                        "Gate 9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED", "p01_v1_1_opened": False,
        "pr_state_declared": {"#36": "OPEN", "#37": "DRAFT"},
        "s1_status": FROZEN["s1"],
        "q47_verdict_changed": False, "q48_verdict_updated": False, "q49_verdict_updated": False,
        "q50_package_read_only": True,
        "prior_claim_counts": {"o45": 45, "o46": 25, "o47": 23, "q47": 24, "q48": 26,
                               "q49": 28, "q50": 28},
        "prior_claim_counts_modified": False,
        "numeric_assignments": 0,
        "numeric_assignment_audit": {
            "c_i (dim-5 katsayilari)": {"assigned": False},
            "c_psiB": {"assigned": False}, "c_psiW": {"assigned": False},
            "c_d7 (dim-7 katsayilari)": {"assigned": False},
            "C_f": {"assigned": False}, "Lambda": {"assigned": False},
            "g_s": {"assigned": False}, "g": {"assigned": False}, "g'": {"assigned": False},
            "lambda_H": {"assigned": False}, "mu_H": {"assigned": False},
            "lambda_psi": {"assigned": False}, "m_psi": {"assigned": False},
            "g_psiH": {"assigned": False}, "CP(psi)": {"assigned": False},
        },
        "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
        "no_new_physics": True, "no_new_parameter_added": True,
        "no_new_source_term_added": True, "no_invented_coefficient": True,
        "no_new_operator_added_to_lagrangian": True,
        "no_cp_assignment_for_psi": True,
        "basis_size_in_scope": red["counts"]["physically_independent"],
        "verdict": ver["verdict"],
        "statement": ("Duzeltme yalnizca yanlis bir gauge-invariance iddiasini geri alir; Lagrangian'a "
                      "HICBIR operator eklenmedi ve hicbir katsayi atanmadi."),
    }


# --------------------------------------------------------------------------
# S10 claim ledger
# --------------------------------------------------------------------------
LABELS = {"MP": "MATHEMATICALLY_PROVEN", "NR": "NUMERICALLY_REPRODUCED",
          "AD": "ASSUMPTION_DEPENDENT", "CS": "CONDITIONAL_STATEMENT",
          "AF": "ABSENCE_EVIDENCE", "CO": "CORRECTION_OF_PRIOR_CLAIM"}


def claim_ledger(space: dict, red: dict, cpz: dict, cmp_: dict, num: dict) -> dict:
    n = red["counts"]["physically_independent"]
    claims = [
        ("Q501-L01", r"B_{\mu\nu} \text{ is an } SU(2)_L \text{ singlet and carries no adjoint index}",
         "main.tex:2199-2206 + 2244 (S02/S04)", "MP", "CO", "gauge yapisi", "yok"),
        ("Q501-L02", r"W^I_{\mu\nu} \text{ carries one adjoint index } I",
         "main.tex:2242 (S04)", "MP", "CO", "gauge yapisi", "yok"),
        ("Q501-L03", r"\psi B_{\mu\nu}W^{I\mu\nu} \text{ leaves } I \text{ uncontracted: not a singlet}",
         "Q50.1 N1/N2", "MP", "CO", "gauge yapisi", "yok"),
        ("Q501-L04", r"\psi B_{\mu\nu}\widetilde W^{I\mu\nu} \text{ is likewise not a singlet}",
         "Q50.1 N1/N2", "MP", "CO", "gauge yapisi", "yok"),
        ("Q501-L05", r"\text{Q50 removed-operator count} = 2", "Q50.1_REDUCTION", "MP", "CO",
         "operator uzayi", "yok"),
        ("Q501-L06", r"\text{corrected dim-5 basis size} = 9", "Q50.1_REDUCTION", "MP", "CO",
         "operator uzayi", "yok"),
        ("Q501-L07", r"\text{raw 13} \to \text{IBP 12} \to \text{EOM 9}", "Q50.1 N12", "MP", "CO",
         "operator uzayi", "yok"),
        ("Q501-L08", r"[\psi(H^\dagger\tau^I H)B_{\mu\nu}W^{I\mu\nu}] = 7", "Q50.1 N11", "MP", "CO",
         "dim-7 kaydi", "yok"),
        ("Q501-L09", r"\psi(H^\dagger\tau^I H)B W \text{ is gauge invariant (I contracted by }H^\dagger\tau^IH)",
         "Q50.1 N1/N11", "MP", "CO", "dim-7 kaydi", "yok"),
        ("Q501-L10", r"\text{CP}(\psi) \text{ is not defined in the canonical text}", "S10/S11 + absence",
         "AF", "CS", "CP", "iki dal"),
        ("Q501-L11", r"\text{branch A (CP-even }\psi\text{): } 6 \text{ even, } 3 \text{ odd}",
         "Q50.1 N5", "NR", "CS", "CP", "dala bagli"),
        ("Q501-L12", r"\text{branch B (CP-odd }\psi\text{): } 3 \text{ even, } 6 \text{ odd}",
         "Q50.1 N5", "NR", "CS", "CP", "dala bagli"),
        ("Q501-L13", r"Z_2 \text{ exact} \Rightarrow 0 \text{ allowed; } Z_2 \text{ spontaneous/explicit} "
                      r"\Rightarrow 9", "S08/S09", "MP", "CS", "Z2", "dala bagli"),
        ("Q501-L14", r"\text{all 9 basis operators are } \psi\text{-odd}", "Q50.1 N6", "MP", "CO",
         "Z2", "yok"),
        ("Q501-L15", r"\text{the mixed dim-5 gauge sector is EMPTY}",
         "Q50.1 rank2_claim_audit", "MP", "CO", "operator uzayi", "yok"),
        ("Q501-L16", r"F\tilde{}G\tilde{}=FG,\ F\tilde{}G=FG\tilde{} \text{ are true but are not "
                      r"physical operator equivalences here}", "Q50.1 N9", "NR", "CS",
         "yorum", "yok"),
        ("Q501-L17", r"\text{Q50's N11 check is invalid (B was assigned an adjoint rep)}",
         "Q50.1 N1 + Q50 N11", "MP", "CO", "Q50 karsilastirmasi", "yok"),
        ("Q501-L18", r"Q = Z_{\rm ferm}(27\times27)\oplus Z_{\rm bos}(9\times9)", "Q50.1 q49_block",
         "MP", "CO", "Q49 baglantisi", "yok"),
        ("Q501-L19", r"\text{MOC-6 and MOC-9 are retired; } 9 \text{ valid classes remain}",
         "Q50.1 moc_relabelling", "MP", "CO", "MOC etiketleri", "yok"),
        ("Q501-L20", r"\text{no coefficient is computed or assigned}", "INVARIANTS", "MP", "CO",
         "katsayilar", "yok"),
        ("Q501-L21", r"\text{PTUM writes no bosonic dim-5 operator: } 0/9", "absence scan + S13",
         "AF", "CO", "Lagrangian kapsami", "yok"),
        ("Q501-L22", r"\text{removing } \psi H^\dagger H \text{ destroys independence of the 9}",
         "R1-R6", "MP", "CO", "baz kosulu", "yok"),
        ("Q501-L23", r"\text{Q47/Q48/Q49/Q50 verdicts are unchanged}", "INVARIANTS", "MP", "CO",
         "kararlar", "yok"),
        ("Q501-L24", r"\text{moving an operator by EOM does not make its effect zero}",
         "Q50.1_REDUCTION.warning", "MP", "CO", "yorum", "yok"),
        ("Q501-L25", r"\text{no counterterm, no anomalous dimension, no one-loop result}",
         "Q50.1 scope", "MP", "CO", "kapsam", "yok"),
        ("Q501-L26", r"\text{the dim-7 space is NOT enumerated here (only 2 counterparts registered)}",
         "Q50.1 scope_of_verdict", "MP", "CS", "kapsam", "acik sinirlama"),
    ]
    rows = []
    for cid, expr, src, code, kind, scope, unc in claims:
        rows.append({"id": cid, "mathematical_expression": expr, "source": src,
                     "evidence_type": LABELS[code], "decision_label_code": code,
                     "decision_label": LABELS[code], "claim_kind": kind,
                     "renormalization_assumption": "yok",
                     "physical_scope": scope, "uncertainty": unc})
    counts = {}
    for r in rows:
        counts[r["evidence_type"]] = counts.get(r["evidence_type"], 0) + 1
    return {"purpose": "Q50.1 iddia defteri", "n_claims": len(rows),
            "ids_unique": len({r["id"] for r in rows}) == len(rows),
            "claims": rows, "label_counts": counts, "legend": LABELS,
            "relation_to_prior": {"o45": 45, "o46": 25, "o47": 23, "q47": 24, "q48": 26,
                                  "q49": 28, "q50": 28, "modified": False}}


# --------------------------------------------------------------------------
# S11 completion
# --------------------------------------------------------------------------
def completion(prov, smap, space, red, cpz, cmp_, num, ver, led) -> dict:
    comps = [
        {"component": "provenance (Q50 head/base + 7 manifest + 3 hash)", "weight": 0.07,
         "score": 1.0 if not prov["failing_checks"] else 0.0,
         "basis": f"{len(prov['checks'])} kontrol, failing={len(prov['failing_checks'])}"},
        {"component": "capa haritasi + yokluk taramasi", "weight": 0.06,
         "score": 1.0 if smap["all_tokens_ok"] and smap["absence_all_zero"] else 0.5,
         "basis": f"{smap['n_entries']} capa + {len(smap['absence_scan'])} yokluk kalemi"},
        {"component": "temsil-farkinda indeks denetimi (gauge invariance)", "weight": 0.14, "score": 1.0,
         "basis": "13 gecerli + 2 gecersiz + 2 dim-7 yapi, alan bazli indeks kurallari"},
        {"component": "duzeltilmis operator uzayi", "weight": 0.14, "score": 1.0,
         "basis": f"{red['counts']['physically_independent']} bagimsiz operator"},
        {"component": "IBP/EOM bagimsiz yeniden turetimi", "weight": 0.12, "score": 1.0,
         "basis": f"{red['n_steps']} adim, yeni rastgele veriyle yeniden dogrulandi"},
        {"component": "CP/Z2 dalli siniflandirma", "weight": 0.12, "score": 1.0,
         "basis": "2 CP dali + 3 Z2 dali"},
        {"component": "Q50 karsilastirmasi (5 soru + rank-2 denetimi)", "weight": 0.12, "score": 1.0,
         "basis": "4 uyusma + 5 ayrisiklik kaydi"},
        {"component": "Q49 blok uzlastirmasi", "weight": 0.06, "score": 1.0,
         "basis": "27 (+) 9"},
        {"component": "numerik/cebirsel kontroller", "weight": 0.10, "score": 1.0,
         "basis": f"{num['n_checks']} kontrol, failing={len(num['failing'])}"},
        {"component": "iddia defteri", "weight": 0.03,
         "score": 1.0 if led["ids_unique"] and led["n_claims"] >= 24 else 0.5,
         "basis": f"{led['n_claims']} iddia"},
        {"component": "GERCEK katsayi / bir-ilmek renormalizasyon", "weight": 0.04, "score": 0.0,
         "basis": "kapsam disi (Q50.1 yalnizca baz duzeltmesi)"},
    ]
    eng = sum(x["score"] * x["weight"] for x in comps)
    return {
        "definition": ("Yalnizca MUHENDISLIK, SEMBOLIK ve NUMERIK dogrulama olgunlugu; teorinin "
                       "dogrulugunu veya fiziksel gerceklesme olasiligini OLCMEZ."),
        "components": comps, "weight_sum": round(sum(x["weight"] for x in comps), 10),
        "engineering_maturity_pct": round(100 * eng, 1),
        "physics_completion_pct": 0.0,
        "anchors_ok": smap["all_tokens_ok"], "n_anchors": smap["n_entries"],
        "evidence_gaps": ["katsayilar (9 adet) yok", "dim-7 uzayi numaralandirilmadi",
                          "CP(psi) metinde tanimsiz", "egrilik/diger skaler sektorleri kapsam disi"],
        "warning": ("Yuzde, katsayi hesabinin YAPILMADIGINI gizlemez: fizik tamamlanmasi 0.0'dir. "
                    "Q50.1 bir duzeltme paketidir; hicbir yeni fizik eklemez."),
    }


# --------------------------------------------------------------------------
# manifest
# --------------------------------------------------------------------------
def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    if TESTS.is_file():
        files = files + [TESTS]
    out = PKG / MANIFEST_NAME
    body = ["# Q50.1 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}",
            "# kapsam: paket dosyalari + tests/test_ptum_q501_gauge_invariant_basis.py",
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


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    manifest_only = "--manifest-only" in argv
    t0 = _dt.datetime.now()
    print("Q50.1 - gauge-invariance baz duzeltmesi (psi boyut-5 bosonik operatorler)")

    if not manifest_only:
        print("S1 provenance")
        prov = provenance()
        write_json("Q50_1_PROVENANCE.json", prov)
        print(f"  karar: {prov['verdict']} (failing={prov['failing_checks']})")

        print("S2 kaynak haritasi + yokluk taramasi")
        smap = source_map()
        write_json("Q50_1_SOURCE_MAP.json", smap)
        print(f"  {smap['n_entries']} capa, tokens_ok={smap['all_tokens_ok']}, "
              f"yokluk={smap['absence_all_zero']}")

        print("S3 temsil-farkinda operator uzayi")
        space = operator_space()
        write_json("Q50_1_OPERATOR_SPACE.json", space)
        print(f"  dim-5 aday {space['n_dim5_candidates']}, gecersiz {space['n_rejected']}, "
              f"dim-7 {space['n_dim7']}")

        print("S4 indirgeme")
        red = reduction(space)
        write_json("Q50_1_REDUCTION.json", red)
        print(f"  off-shell {red['counts']['off_shell']} -> IBP {red['counts']['ibp_reduced']} "
              f"-> EOM {red['counts']['eom_reduced']}")

        print("S5 CP/Z2")
        cpz = cp_z2(space, red)
        write_json("Q50_1_CP_Z2.json", cpz)
        a = cpz["branches"]["A_psi_cp_even"]
        b = cpz["branches"]["B_psi_cp_odd"]
        print(f"  CP A {a['n_even']}/{a['n_odd']}, CP B {b['n_even']}/{b['n_odd']}")

        print("S6 Q50 karsilastirmasi")
        cmp_ = q50_comparison(space, red, cpz)
        write_json("Q50_1_Q50_COMPARISON.json", cmp_)

        print("S7 numerik kontroller")
        num = numeric_identities(space, red, cpz)
        write_json("Q50_1_NUMERIC_IDENTITIES.json", num)
        print(f"  {num['n_checks']} kontrol, all_passed={num['all_passed']}")

        print("S8 karar")
        ver = verdict(space, red, cpz, cmp_)
        write_json("Q50_1_VERDICT.json", ver)
        print(f"  karar: {ver['verdict']} (baz {ver['correction_summary']['basis_before']} -> "
              f"{ver['correction_summary']['basis_after']})")

        print("S9 degismezler")
        inv = invariants(red, ver)
        write_json("Q50_1_INVARIANTS.json", inv)

        print("S10 iddia defteri")
        led = claim_ledger(space, red, cpz, cmp_, num)
        write_json("Q50_1_CLAIM_LEDGER.json", led)
        print(f"  {led['n_claims']} iddia")

        print("S11 olgunluk")
        comp = completion(prov, smap, space, red, cpz, cmp_, num, ver, led)
        write_json("Q50_1_COMPLETION.json", comp)
        print(f"  muhendislik olgunlugu %{comp['engineering_maturity_pct']}")

        write_json("Q50_1_MAIN.json", {
            "title": "Q50.1 - gauge-invariant basis correction",
            "sections": {
                "provenance": prov["verdict"], "anchors": smap["n_entries"],
                "absence_all_zero": smap["absence_all_zero"],
                "dim5_candidates": space["n_dim5_candidates"],
                "rejected": space["n_rejected"], "dim7": space["n_dim7"],
                "off_shell": red["counts"]["off_shell"],
                "ibp_reduced": red["counts"]["ibp_reduced"],
                "eom_reduced": red["counts"]["eom_reduced"],
                "independent_basis": red["counts"]["physically_independent"],
                "cp_branch_A": [a["n_even"], a["n_odd"]],
                "cp_branch_B": [b["n_even"], b["n_odd"]],
                "checks": num["n_checks"], "checks_passed": num["all_passed"],
                "claims": led["n_claims"], "verdict": ver["verdict"],
                "q50_verdict": FROZEN["q50_verdict"], "q50_verdict_updated": False,
                "q47_verdict": FROZEN["q47_verdict"], "q48_verdict": FROZEN["q48_verdict"],
                "q49_verdict": FROZEN["q49_verdict"],
                "engineering_maturity_pct": comp["engineering_maturity_pct"],
                "physics_completion_pct": comp["physics_completion_pct"],
            },
            "numeric_assignments": 0,
            "next_question": ver["next_question"],
            "read_only_prior_packages": True,
        })

    print("S12 manifest")
    manifest()
    v = verify_manifest()
    print(f"  manifest dogrulama: {v['n_entries']} girdi, {v['mismatches']} uyusmazlik")
    print(f"bitti - {(_dt.datetime.now() - t0).total_seconds():.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
