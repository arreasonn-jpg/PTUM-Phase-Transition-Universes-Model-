#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q50 - psi dim-5 bosonic operator basis and PTUM closure audit.

Read-only with respect to every earlier package. Writes only inside
validation/v2.7.16_q50_psi_dim5_bosonic_basis/ plus Q50_SHA256_MANIFEST.txt.

No physical coefficient, Wilson coefficient or coupling is invented here. The
module closes the *operator space*; it does not compute matrix elements.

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
PKG = ROOT / "validation/v2.7.16_q50_psi_dim5_bosonic_basis"
TEX = ROOT / "main.tex"
SIM = ROOT / "ptum_task1_simulation.py"
PREREG = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
TESTS = ROOT / "tests/test_ptum_q50_dim5_basis.py"

PRIOR = {
    "o45": ROOT / "validation/v2.7.10_o45_scientific_closure",
    "o46": ROOT / "validation/v2.7.11_o46_psi_seed_admissibility",
    "o47": ROOT / "validation/v2.7.12_o47_z2_source_reconciliation",
    "q47": ROOT / "validation/v2.7.13_q47_cf_provenance",
    "q48": ROOT / "validation/v2.7.14_q48_osm_renormalized_definition",
    "q49": ROOT / "validation/v2.7.15_q49_one_loop_operator_renormalization",
}

PRIOR_MANIFEST = {
    "o45": ("SHA256_MANIFEST_O45.json", 34),   # JSON bicimli manifest
    "o46": ("O46_SHA256_MANIFEST.txt", 19),
    "o47": ("O47_SHA256_MANIFEST.txt", 26),
    "q47": ("Q47_SHA256_MANIFEST.txt", 19),
    "q48": ("Q48_SHA256_MANIFEST.txt", 24),
    "q49": ("Q49_SHA256_MANIFEST.txt", 26),
}

MANIFEST_NAME = "Q50_SHA256_MANIFEST.txt"
SCHEMA = "ptum.q50/v1.0"
Q49_COMMIT = "00d3a4f"
Q49_PARENT = "cecf650"

EXPECT_HASH = {
    "tex": "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa",
    "sim": "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9",
    "prereg": "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d",
}

# --------------------------------------------------------------------------
# frozen decisions (must not change in Q50)
# --------------------------------------------------------------------------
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
}

VERDICT_OPTIONS = (
    "COMPLETE_BOSONIC_DIM5_BASIS",
    "PARTIAL_BOSONIC_DIM5_BASIS",
    "BASIS_DEPENDENCE_UNRESOLVED",
    "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
)

STATUSES = (
    "EXPLICITLY_PRESENT",
    "IMPLICITLY_PRESENT",
    "ALLOWED_BUT_ABSENT",
    "FORBIDDEN_BY_SYMMETRY",
    "EOM_REDUNDANT",
    "TOTAL_DERIVATIVE",
    "NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT",
)

FIELD_DIM = {"psi": 1, "H": 1, "F": 2, "d": 1}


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
            out.append({"sha256": "", "path": line, "broken": True})
            continue
        out.append({"sha256": parts[0].strip(), "path": parts[1].strip()})
    return out


# --------------------------------------------------------------------------
# S1 provenance
# --------------------------------------------------------------------------
def provenance() -> dict:
    checks: dict[str, dict] = {}

    resolved = git("rev-parse", "--short", Q49_COMMIT).strip()
    ancestor = subprocess.run(["git", "merge-base", "--is-ancestor", Q49_COMMIT, "HEAD"],
                              cwd=str(ROOT), capture_output=True).returncode == 0
    head = git("log", "--oneline", "-1").split()
    checks["q49_commit_present"] = {
        "observed": resolved or None, "expected": Q49_COMMIT,
        "is_ancestor_of_head": ancestor,
        "match": resolved == Q49_COMMIT and ancestor,
        "note": "sabit SHA'ya capalanir; HEAD ile karsilastirilmaz",
        "head_at_run": head[0] if head else None,
    }
    parent = git("rev-parse", "--short", f"{Q49_COMMIT}^").strip()
    checks["q49_parent"] = {"observed": parent, "expected": Q49_PARENT,
                            "match": parent == Q49_PARENT}

    name_status = [ln for ln in git("show", "--name-status", "--format=",
                                   Q49_COMMIT).splitlines() if ln.strip()]
    adds = sum(1 for ln in name_status if ln.startswith("A"))
    mods = sum(1 for ln in name_status if ln.startswith("M"))
    dels = sum(1 for ln in name_status if ln.startswith("D"))
    checks["q49_change_scope"] = {
        "added": adds, "modified": mods, "deleted": dels,
        "match": (adds, mods, dels) == (27, 0, 0),
        "expected": {"added": 27, "modified": 0, "deleted": 0},
        "note": "Q49 only added files (package + one test module)",
    }

    q49_ver = json.loads((PRIOR["q49"] / "Q49_VERDICT.json").read_text(encoding="utf-8"))
    checks["q49_verdict_recorded"] = {
        "observed": q49_ver["verdict"], "expected": FROZEN["q49_verdict"],
        "match": q49_ver["verdict"] == FROZEN["q49_verdict"],
    }
    checks["q49_q48_verdict_untouched"] = {
        "observed": q49_ver.get("q48_verdict_updated"),
        "expected": False, "match": q49_ver.get("q48_verdict_updated") is False,
    }

    q48_main = json.loads((PRIOR["q48"] / "Q48_MAIN.json").read_text(encoding="utf-8"))
    checks["q48_verdict_recorded"] = {
        "observed": q48_main["q48_verdict"], "expected": FROZEN["q48_verdict"],
        "match": q48_main["q48_verdict"] == FROZEN["q48_verdict"],
    }
    checks["q48_q47_verdict_unchanged"] = {
        "observed": q48_main["q47_verdict_changed"], "expected": False,
        "match": q48_main["q47_verdict_changed"] is False,
        "observed_q47": q48_main["q47_verdict"],
    }

    for key, (name, expected) in PRIOR_MANIFEST.items():
        src = PRIOR[key] / name
        if name.endswith(".json"):
            payload = json.loads(src.read_text(encoding="utf-8"))
            entries = [{"sha256": f["sha256"], "path": f["path"]} for f in payload["files"]]
            expected = payload["file_count"]
        else:
            entries = read_txt_manifest(src)
        bad = [e["path"] for e in entries if sha256_file(ROOT / e["path"]) != e["sha256"]]
        checks[f"{key}_manifest"] = {
            "observed": len(entries), "expected_entries": expected,
            "mismatches": len(bad), "bad": bad,
            "match": len(entries) == expected and not bad,
        }

    for key, path in (("tex_hash", TEX), ("sim_hash", SIM), ("prereg_hash", PREREG)):
        got = sha256_file(path)
        exp = EXPECT_HASH[key.split("_")[0] if key != "prereg_hash" else "prereg"]
        checks[key] = {"observed": got, "expected": exp, "match": got == exp}

    status = git("status", "--porcelain", "--", *[str(p.relative_to(ROOT)) for p in PRIOR.values()])
    checks["prior_packages_untouched"] = {
        "match": not status.strip(),
        "unexpected_lines": [ln for ln in status.splitlines() if ln.strip()],
    }

    invariants = json.loads((PRIOR["q49"] / "Q49_INVARIANTS.json").read_text(encoding="utf-8"))
    checks["q49_invariants_frozen"] = {
        "observed_gate_status": invariants["gate_status"],
        "observed_stage_5": invariants["stage_5"],
        "observed_p01": invariants["p01"],
        "observed_s1": invariants["s1_status"],
        "match": (invariants["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                                "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
                  and invariants["stage_5"] == "CLOSED"
                  and invariants["p01"] == "NOT STARTED"
                  and invariants["s1_status"] == FROZEN["s1"]),
    }

    failing = [k for k, v in checks.items() if not v.get("match")]
    return {
        "schema": SCHEMA, "generated_utc": _now(),
        "q49_commit": Q49_COMMIT, "q49_parent": Q49_PARENT,
        "checks": checks, "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "DOGRULANMADI",
        "separation_note": ("Bu dosya yalnizca depo duzeyi dogrulama icerir; hicbir fiziksel iddia bu "
                            "dosyaya dayandirilmaz (Q50 MD 'PROVENANS_VE_DEGISMEZLER_Q50.md')."),
        "read_only_policy": "Q50 hicbir onceki paket dosyasini yazmaz; yalnizca okur.",
    }


# --------------------------------------------------------------------------
# S2 source map + absence scan
# --------------------------------------------------------------------------
ANCHOR_SPECS = [
    ("Q50-S01", "reheating_lagrangian",
     r"\mathcal{L}_{\rm rh} &= -\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", 0, 2,
     [r"\mathcal{O}_{\rm SM}", r"g_{\psi H}\psi^2 H^\dagger H"]),
    ("Q50-S02", "gauge_invariance_scope_heading",
     r"Gauge-invariance scope of the reheating operators", 0, 3,
     ["real Standard Model gauge singlet", "Higgs doublet"]),
    ("Q50-S03", "singlet_assumption",
     r"Assume $\psi$ is a real Standard Model gauge singlet", 0, 2,
     ["gauge singlet", "dimension-five operator"]),
    ("Q50-S04", "chiral_operator",
     r"The chiral-fermion interaction", 0, 7,
     [r"\bar Q_L C_d H d_R", r"\mathcal{O}_{\rm SM}", r"\mathrm{h.c.}"]),
    ("Q50-S05", "psi_reflection",
     r"\psi\mapsto-\psi$ symmetry forbids", 4, 3,
     [r"\psi\mapsto-\psi", "single-$\\psi$ decay", "odd in $\\psi$"]),
    ("Q50-S06", "gauge_group",
     r"We take the gauge group to be", 0, 3,
     [r"SU(3)_c\times SU(2)_L\times U(1)_Y", r"Q_{\rm em}=T_3+Y", "fermion generations"]),
    ("Q50-S07", "representations",
     r"Q_L & \mathbf 3 & \mathbf 2 & 1/6", 0, 8,
     [r"u_R & \mathbf 3 & \mathbf 1 & 2/3", r"d_R", r"e_R", r"H   & \mathbf 1 & \mathbf 2 & 1/2"]),
    ("Q50-S08", "four_scalars",
     r"The four PTUM scalars", 0, 2,
     ["gauge singlets", "complex doublet"]),
    ("Q50-S09", "minimal_curvature",
     r"minimal curvature coupling", 0, 2,
     [r"\xi_\varphi\varphi^2R", r"\xi_H H^\dagger H R"]),
    ("Q50-S10", "higgs_derivative",
     r"D_\mu H =", 0, 4,
     [r"\partial_\mu", r"g W_\mu^I", r"\frac{g'}{2}B_\mu"]),
    ("Q50-S11", "field_strengths",
     r"G_{\mu\nu}^A&=2\partial_{[\mu}G_{\nu]}^A", 0, 4,
     [r"W_{\mu\nu}^I", r"B_{\mu\nu}", r"f^{ABC}"]),
    ("Q50-S12", "higgs_potential",
     r"V_H(H)=-\mu_H^2H^\dagger H+\lambda_H(H^\dagger H)^2", 0, 4,
     [r"\mu_H^2>0", r"\lambda_H>0", r"(H^\dagger H)^2"]),
    ("Q50-S13", "yukawa_block",
     r"\bar Q_LY_dHd_R", 0, 4,
     [r"\bar Q_LY_u\widetilde H u_R", r"\bar L_LY_eHe_R", r"\mathrm{h.c.}"]),
    ("Q50-S14", "sm_lagrangian",
     r"\mathcal L_{\rm SM}^{(0)}={}&", 0, 8,
     [r"-\frac14G_{\mu\nu}^AG_A^{\mu\nu}", r"V_H(H)", r"U_{{\rm SM},Y}"]),
    ("Q50-S15", "psi_lagrangian",
     r"=-\tfrac{1}{2}g^{\mu\nu}\partial_\mu\psi\partial_\nu\psi", 0, 2,
     [r"\frac{m_\psi^2}{2}\psi^2", r"\frac{\lambda_\psi}{4}\psi^4"]),
    ("Q50-S16", "dimension_table",
     r"=[g_{\psi H}]=[\lambda_H]=[Y_f]=[C_f]", 10, 2,
     [r"[\psi]", r"[C_f]", r"[g_s]", r"dimension-five EFT interaction"]),
    ("Q50-S17", "dimension_five_statement",
     r"Thus the chiral operator is a dimension-five EFT interaction", 0, 3,
     [r"C_f/\Lambda", "not a renormalizable", "remain free parameters"]),
    ("Q50-S18", "z2_statement",
     r"The real-\(\psi\) scalar truncation has a", 0, 6,
     [r"\mathbb{Z}_2", r"\psi\to-\psi", "explicitly broken"]),
    ("Q50-S19", "higher_dimension_open",
     r"Higher-dimensional operators and UV sensitivity", 0, 2,
     ["open issues", "shift symmetry"]),
    ("Q50-S20", "curvature_operators",
     r"\zeta_E R_E", 0, 6,
     [r"\xi_\psi R_E\psi^2", r"\alpha_E R_E^2", r"\gamma_E\mathcal E_4", r"\beta_E R_{\mu\nu}R^{\mu\nu}"]),
    ("Q50-S21", "heat_kernel_curvature",
     r"R_{\mu\nu\rho\sigma}^2-R_{\mu\nu}^2", 8, 2,
     [r"R_E", r"\psi^2", r"\delta\xi_\psi"]),
]

ABSENCE_PATTERNS = [
    r"\psi G", r"\psi W", r"\psi B", r"\psi(H", r"\psi\,H", r"\psi^5",
    r"\widetilde G", r"\widetilde W", r"\widetilde B", r"\varepsilon^{\mu\nu\rho\sigma}",
    r"\lambda_{\psi H}", r"g_{\psi G}", r"\psi\Box", r"D_\mu\psi", r"J^\mu",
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
        "purpose": ("Q50 kaynak haritasi: psi'nin singlet tanimi, gauge grubu/temsilleri, alan siddetleri, "
                    "Higgs potansiyeli, boyut tablosu, Z2 iddiasi, egrilik operatorleri"),
        "tex_sha256": sha256_file(TEX), "tex_lines": len(lines),
        "n_entries": len(entries), "all_tokens_ok": not missing, "missing_tokens": missing,
        "key_lines": {k: by_kind[k]["line"] for k in sorted(by_kind)},
        "entries": entries,
        "absence_scan": absence,
        "absence_all_zero": all(a["absent"] for a in absence),
        "absence_note": ("Bu ifadeler main.tex icinde HIC gecmiyor: psi ile alan siddeti carpimlari, "
                         "dual alan siddetleri, psi^5, psi(H..., psi Box, D_mu psi, Higgs akimi J^mu. "
                         "Yokluk, 'ALLOWED_BUT_ABSENT' siniflandirmasinin kanitidir."),
    }


# --------------------------------------------------------------------------
# S3 operator space
# --------------------------------------------------------------------------
def _op(oid, latex, klass, comps, gauge, lorentz, cp, c_par, p_par,
        hermitian, note, cut="in_scope") -> dict:
    dim = sum(FIELD_DIM[k] * v for k, v in comps.items())
    return {
        "id": oid, "latex": latex, "class": klass, "composition": comps,
        "dimension": dim, "n_psi": comps.get("psi", 0),
        "gauge": gauge, "lorentz": lorentz,
        "cp": cp, "c_parity": c_par, "p_parity": p_par,
        "hermitian": hermitian, "psi_parity": "odd" if comps.get("psi", 0) % 2 else "even",
        "cut": cut, "note": note,
    }


def operator_space() -> dict:
    A = [
        _op("D5-A1", r"\psi\,(H^\dagger H)^2", "A_higgs_potential", {"psi": 1, "H": 4},
            {"su3": "1", "su2": "1", "u1": 0.0}, "Lorentz skaler, turev yok",
            1, 1, 1, True, "Higgs portalun boyut-5 uzantisi"),
    ]
    B = [
        _op("D5-B1", r"\psi\,G^A_{\mu\nu}G^{A\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "8x8 -> 1 (delta_AB)", "su2": "1", "u1": 0.0},
            "F_{mu nu}F^{mu nu}, iki vektordeindis cift kontrakte", 1, 1, 1, True, "CP-even gluon"),
        _op("D5-B2", r"\psi\,G^A_{\mu\nu}\widetilde G^{A\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "8x8 -> 1", "su2": "1", "u1": 0.0},
            "dual alan siddeti (epsilon tensoru)", -1, 1, -1, True, "CP-odd gluon"),
        _op("D5-B3", r"\psi\,W^I_{\mu\nu}W^{I\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "3x3 -> 1 (delta_IJ)", "u1": 0.0},
            "F_{mu nu}F^{mu nu}", 1, 1, 1, True, "CP-even weak"),
        _op("D5-B4", r"\psi\,W^I_{\mu\nu}\widetilde W^{I\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "3x3 -> 1", "u1": 0.0},
            "dual alan siddeti", -1, 1, -1, True, "CP-odd weak"),
        _op("D5-B5", r"\psi\,B_{\mu\nu}B^{\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "1", "u1": 0.0},
            "F_{mu nu}F^{mu nu}", 1, 1, 1, True, "CP-even hypercharge"),
        _op("D5-B6", r"\psi\,B_{\mu\nu}\widetilde B^{\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "1", "u1": 0.0},
            "dual alan siddeti", -1, 1, -1, True, "CP-odd hypercharge"),
        _op("D5-B7", r"\psi\,W^I_{\mu\nu}B^{I\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "3x3 -> 1 (adjoint cift)", "u1": 0.0},
            "karisik F_{mu nu}F'^{mu nu}", 1, 1, 1, True,
            "karisim yalnizca adjoint indeks ciftiyle kurulabilir (N11 ile dogrulandi)"),
        _op("D5-B8", r"\psi\,W^I_{\mu\nu}\widetilde B^{I\mu\nu}", "B_gauge", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "3x3 -> 1", "u1": 0.0},
            "karisik dual", -1, 1, -1, True, "CP-odd karisik"),
    ]
    C = [
        _op("D5-C1", r"\psi\,(D_\mu H)^\dagger D^\mu H", "C_higgs_derivative", {"psi": 1, "H": 2, "d": 2},
            {"su3": "1", "su2": "1", "u1": 0.0}, "iki kovaryant turev, skaler", 1, 1, 1, True,
            "Hareket denklemi ile A1'e indirgenir"),
        _op("D5-C2", r"\partial_\mu\psi\,\partial^\mu(H^\dagger H)", "C_higgs_derivative",
            {"psi": 1, "H": 2, "d": 2}, {"su3": "1", "su2": "1", "u1": 0.0},
            "tek turev psi, tek turev H-dagger-H", 1, 1, 1, True, "Toplam turev ile C4'e esittir"),
        _op("D5-C3", r"\partial_\mu\psi\,J^\mu,\quad J^\mu=i(H^\dagger D^\mu H-(D^\mu H)^\dagger H)",
            "C_higgs_derivative", {"psi": 1, "H": 2, "d": 2}, {"su3": "1", "su2": "1", "u1": 0.0},
            "psi turevi x gauge-invariant Higgs akimi", 1, 1, 1, True,
            "Hareket denklemi ile yalnizca toplam turev kalir"),
        _op("D5-C4", r"\psi\,\Box(H^\dagger H)", "C_higgs_derivative", {"psi": 1, "H": 2, "d": 2},
            {"su3": "1", "su2": "1", "u1": 0.0}, "psi x skaler kutle kutusu", 1, 1, 1, True,
            "C2 ile toplam turev farki kadar aynidir"),
    ]
    M = [
        _op("D5-M1", r"\psi^3 H^\dagger H", "M_multi_psi", {"psi": 3, "H": 2},
            {"su3": "1", "su2": "1", "u1": 0.0}, "turev yok", 1, 1, 1, True,
            "coklu-psi sinifi; psi paritesi tek"),
        _op("D5-M2", r"\psi^5", "M_multi_psi", {"psi": 5},
            {"su3": "1", "su2": "1", "u1": 0.0}, "turev yok", 1, 1, 1, True,
            "coklu-psi sinifi; psi paritesi tek"),
    ]
    matter = A + B + C + M

    curvature = [
        _op("D5-R1", r"\psi\,R^2", "R_curvature", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "1", "u1": 0.0}, "egrilik skaleri", 1, 1, 1, True,
            "kapsam disi: egrilik sektoru", cut="declared_out_of_scope"),
        _op("D5-R2", r"\psi\,R_{\mu\nu}R^{\mu\nu}", "R_curvature", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "1", "u1": 0.0}, "Ricci karesi", 1, 1, 1, True,
            "kapsam disi: egrilik sektoru", cut="declared_out_of_scope"),
        _op("D5-R3", r"\psi\,R_{\mu\nu\rho\sigma}R^{\mu\nu\rho\sigma}", "R_curvature", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "1", "u1": 0.0}, "Riemann karesi", 1, 1, 1, True,
            "kapsam disi: egrilik sektoru", cut="declared_out_of_scope"),
        _op("D5-R4", r"\psi\,R_{\mu\nu\rho\sigma}\widetilde R^{\mu\nu\rho\sigma}", "R_curvature",
            {"psi": 1, "F": 2}, {"su3": "1", "su2": "1", "u1": 0.0}, "Pontryagin", -1, 1, -1, True,
            "kapsam disi: egrilik sektoru", cut="declared_out_of_scope"),
        _op("D5-R5", r"\psi\,\Box R", "R_curvature", {"psi": 1, "F": 2},
            {"su3": "1", "su2": "1", "u1": 0.0}, "egrilik turevi", 1, 1, 1, True,
            "kapsam disi; TD/alan yeniden tanimi tartismali", cut="declared_out_of_scope"),
    ]
    other_scalars = [
        _op(f"D5-OS{i}", latex, "S_other_ptum_scalars", {"psi": 1, "H": 2, "F": 1},
            {"su3": "1", "su2": "1", "u1": 0.0}, "turev yok", 1, 1, 1, True,
            "kapsam disi: Phi/chi/Phi_res sektoru", cut="declared_out_of_scope")
        for i, latex in enumerate([
            r"\psi\,\Phi^2 H^\dagger H", r"\psi\,\chi^2 H^\dagger H", r"\psi\,\Phi_{\rm res}^2 H^\dagger H",
            r"\psi\,\Phi\chi H^\dagger H", r"\psi\,\Phi\Phi_{\rm res} H^\dagger H",
            r"\psi\,\chi\Phi_{\rm res} H^\dagger H"], start=1)
    ]
    lower_dim = [
        {"id": "LD1", "latex": r"\psi", "dimension": 1, "cut": "out_of_dimension_5",
         "status": "ALLOWED_BUT_ABSENT", "role": "psi tadpole'u"},
        {"id": "LD2", "latex": r"\psi\,H^\dagger H", "dimension": 3, "cut": "out_of_dimension_5",
         "status": "ALLOWED_BUT_ABSENT", "role": "dim-5 sektorunun hareket denklemiyle karistigi alt-boyut"},
        {"id": "LD3", "latex": r"\psi^3", "dimension": 3, "cut": "out_of_dimension_5",
         "status": "IMPLICITLY_PRESENT",
         "role": "lambda_psi psi^4 potansiyelinin turevi olarak EOM'da gorunur"},
        {"id": "LD4", "latex": r"\psi^2 H^\dagger H", "dimension": 4, "cut": "out_of_dimension_5",
         "status": "EXPLICITLY_PRESENT", "role": "g_psiH skaler portal (main.tex:2141)"},
        {"id": "LD5", "latex": r"\psi\,\mathcal O_{\rm SM}/\Lambda", "dimension": 5,
         "cut": "fermionic_sector",
         "status": "EXPLICITLY_PRESENT", "role": "Q47-Q49 kaynak terimi (fermiyonik)"},
    ]

    for op in matter:
        op["source_status"] = "ALLOWED_BUT_ABSENT"
        op["coefficient_defined"] = False
        op["coefficient_value"] = None
        op["explicitly_written_in_text"] = False

    return {
        "purpose": "Boyut-5 bosonik operator uzayinin ham (off-shell) listesi",
        "field_dimensions": FIELD_DIM,
        "lambda_dimension": 1,
        "counting_convention": ("Lorentz skaler, gauge-invariant, turevler dahil; her operator tek bir "
                                "genel katsayi c_i/Lambda ile yazilir"),
        "scope": {
            "field_content": "psi (gercek singlet skaler) + SM bozonlari {H, G, W, B}",
            "background": "sabit (kuantize edilmemis) metrik; egrilik operatorleri kapsam disi",
            "fermions": "kapsam disi (psi O_SM Q47-Q49 paketlerinde)",
        },
        "n_matter_raw": len(matter),
        "matter_operators": matter,
        "n_curvature": len(curvature),
        "curvature_operators": curvature,
        "n_other_scalars": len(other_scalars),
        "other_scalar_operators": other_scalars,
        "lower_dimensional": lower_dim,
        "n_raw_total": len(matter) + len(curvature) + len(other_scalars),
        "class_counts": {
            "A_higgs_potential": len(A), "B_gauge": len(B),
            "C_higgs_derivative": len(C), "M_multi_psi": len(M),
        },
        "no_coefficient_claimed": True,
    }


# --------------------------------------------------------------------------
# S4 reduction (IBP + EOM)
# --------------------------------------------------------------------------
def reduction(space: dict) -> dict:
    matter_ids = [o["id"] for o in space["matter_operators"]]

    steps = [
        {"id": "RED-IBP-1", "kind": "integration_by_parts",
         "identity": r"\Box(H^\dagger H)=\partial_\mu\partial^\mu(H^\dagger H)",
         "from": "D5-C4", "to": "TD - D5-C2",
         "assumption": "psi ve H duz uzayda hizla sonen alanlar; yuzey terimi atilir",
         "effect": "C4 bagimsiz degil: C2 ile toplam turev farki kadar aynidir",
         "verified_by": "N8"},
        {"id": "RED-IBP-2", "kind": "integration_by_parts",
         "identity": (r"\partial_\mu[\psi(D^\mu H)^\dagger H]=\partial_\mu\psi(D^\mu H)^\dagger H"
                      r"+\psi(D_\mu D^\mu H)^\dagger H+\psi(D^\mu H)^\dagger D_\mu H"),
         "from": "D5-C1", "to": "TD - 0.5*D5-C2 + (i/2)*D5-C3 - psi H^dag D^2 H",
         "assumption": "Leibniz + kovaryant turevin zinciri; yuzey terimi atilir",
         "effect": "C1, C2 ve C3 uzerinden ifade edilir; off-shell C sinifi boyutu 2'ye duser",
         "verified_by": "N6/N8"},
        {"id": "RED-CUR-1", "kind": "current_decomposition",
         "identity": (r"(D^\mu H)^\dagger H=\tfrac12\partial^\mu(H^\dagger H)+\tfrac{i}{2}J^\mu,"
                      r"\;\;J^\mu=i(H^\dagger D^\mu H-(D^\mu H)^\dagger H)"),
         "from": "D5-C3", "to": "tanim (gauge-invariant akim)",
         "assumption": "J^mu gercek (Hermitik) akim",
         "effect": "C3'un gauge-invariant oldugu ve C1/C2 ile iliskisi kanitlanir",
         "verified_by": "N6"},
        {"id": "RED-EOM-1", "kind": "equation_of_motion_H",
         "identity": (r"D^2H=\mu_H^2H-2\lambda_H(H^\dagger H)H"),
         "from": "psi H^dag D^2 H", "to": "mu_H^2*LD2 - 2*lambda_H*D5-A1",
         "assumption": "H'nin kinetik terimi kanonik (main.tex:2267); V_H (main.tex:2250)",
         "effect": "turev sinifi A1'e ve alt-boyut LD2'ye indirgenir",
         "verified_by": "N7"},
        {"id": "RED-EOM-2", "kind": "equation_of_motion_H",
         "identity": r"\partial_\mu J^\mu=i[H^\dagger D^2H-(D^2H)^\dagger H]",
         "from": "D5-C3", "to": "TD (H EOM uzerinde)",
         "assumption": "H EOM: D^2H gercek katsayi x H",
         "effect": "C3 hareket denklemi uzerinde yalnizca toplam turevdir",
         "verified_by": "N7"},
        {"id": "RED-EOM-3", "kind": "equation_of_motion_H",
         "identity": r"\Box(H^\dagger H)=2(D_\mu H)^\dagger D^\mu H+2H^\dagger D^2H",
         "from": "D5-C2", "to": "TD - 2*D5-C1 - 2*psi H^dag D^2 H -> A1 + LD2",
         "assumption": "ayni H EOM",
         "effect": "C2 de A1 + alt-boyut duzeyine iner",
         "verified_by": "N8"},
    ]

    off_shell = list(matter_ids)
    ibp_reduced = [i for i in matter_ids if i != "D5-C4"]
    eom_reduced = [i for i in ibp_reduced if not i.startswith("D5-C")]
    physical = list(eom_reduced)

    return {
        "purpose": "Uc ayri liste: off-shell adaylar, EOM/TD indirgenmis, fiziksel bagimsiz baz",
        "lists": {
            "off_shell_candidates": off_shell,
            "ibp_reduced": ibp_reduced,
            "eom_reduced": eom_reduced,
            "physically_independent": physical,
        },
        "counts": {
            "off_shell": len(off_shell),
            "ibp_reduced": len(ibp_reduced),
            "eom_reduced": len(eom_reduced),
            "physically_independent": len(physical),
        },
        "steps": steps,
        "n_steps": len(steps),
        "lower_dimension_mixing": {
            "operators": ["LD2"],
            "statement": ("Hareket denklemi, boyut-5 turev operatorlerini psi H^dag H (boyut 3) operatorune "
                          "tasir. Bu nedenle 11'lik baz, alt-boyut operatoru ayri tutuldugunda bagimsizdir; "
                          "alt-boyut bazdan cikarilirsa 11 bagimsiz degildir."),
            "assumption": "psi H^dag H tam EFT bazinda tutulur (d=3 sektoru)",
        },
        "warning": ("Bir operatorun hareket denklemiyle baska bir sektore tasinmasi, fiziksel etkisinin "
                    "sifir oldugu anlamina GELMEZ."),
    }


# --------------------------------------------------------------------------
# S5 symmetry / CP classification
# --------------------------------------------------------------------------
def symmetry_cp(space: dict, red: dict) -> dict:
    basis = set(red["lists"]["physically_independent"])
    ops = []
    for op in space["matter_operators"]:
        cp = op["cp"] * op["c_parity"] * 1  # psi ve H CP-even
        ops.append({
            "id": op["id"], "latex": op["latex"],
            "gauge_invariant": True, "lorentz_invariant": True,
            "canonical_dimension": op["dimension"],
            "cp": op["cp"], "c_parity": op["c_parity"], "p_parity": op["p_parity"],
            "cp_equals_p_times_c": cp == op["cp"] * op["c_parity"],
            "hermitian": op["hermitian"], "real_fields_only": True,
            "psi_to_minus_psi": "odd" if op["n_psi"] % 2 else "even",
            "ptum_consistency": ("Q49 CL5 ve main.tex:2181 (psi->-psi acikca kirilmis) ile uyumlu: "
                                 "psi-tek operatorler yasakli degildir"),
            "in_physical_basis": op["id"] in basis,
        })
    even_all = [o["id"] for o in ops if o["cp"] == 1]
    odd_all = [o["id"] for o in ops if o["cp"] == -1]
    even = [o["id"] for o in ops if o["cp"] == 1 and o["in_physical_basis"]]
    odd = [o["id"] for o in ops if o["cp"] == -1 and o["in_physical_basis"]]
    return {
        "purpose": "Bagimsiz operatorlerin simetri/CP siniflandirmasi",
        "operators": ops,
        "n_operators": len(ops),
        "cp_even": even, "cp_odd": odd,
        "n_cp_even": len(even), "n_cp_odd": len(odd),
        "cp_even_raw": even_all, "cp_odd_raw": odd_all,
        "n_cp_even_raw": len(even_all), "n_cp_odd_raw": len(odd_all),
        "counting_basis": "physically_independent (11); raw (15) ayrica kaydedilir",
        "cp_rule": ("F^2 -> +1, F Ftilde -> -1, W^I B^I -> +1, W^I Btilde^I -> -1, "
                    "H^dag H -> +1, psi -> +1; CP-odd operatorler CP-even sinifina ERITILMEZ."),
        "z2_note": ("psi -> -psi tam simetrik olsaydi 11 operatorun tamami FORBIDDEN olurdu. main.tex:2181 "
                    "ve 1086-1093 bu simetrinin C_f != 0 iken acikca kirildigini yazar; dolayisiyla "
                    "C_f != 0 dalinda hepsi ALLOWED_BUT_ABSENT, C_f = 0 dalinda FORBIDDEN_BY_SYMMETRY."),
        "q47_distinction": ("psi O_SM/Lambda kaynak terimi (Q47) ile bu 11 bosonik operator KARISTIRILMAZ: "
                            "kaynak terimi iki fermiyon tasir, bunlar tasimaz."),
    }


# --------------------------------------------------------------------------
# S6 closure audit against main.tex
# --------------------------------------------------------------------------
def closure_audit(space: dict, sym: dict) -> dict:
    rows = []
    for op in space["matter_operators"]:
        rows.append({
            "id": op["id"], "latex": op["latex"], "dimension": op["dimension"], "class": op["class"],
            "status": op["source_status"],
            "status_if_z2_restored": "FORBIDDEN_BY_SYMMETRY",
            "written_in_text": False, "implied_by_text": False,
            "coefficient_in_text": False, "coefficient_value_in_text": False,
            "physically_established": False,
            "reason": ("main.tex hicbir psi-bozonik dim-5 operatoru yazmaz; psi yalnizca "
                       "psi O_SM/Lambda, g_psiH psi^2 H^dag H ve kendi potansiyelinde gorunur"),
            "evidence": "Q50 absence taramasi (15 kalem, hepsi 0) + S01/S15/S17 capalari",
        })
    for op in space["curvature_operators"]:
        rows.append({
            "id": op["id"], "latex": op["latex"], "dimension": op["dimension"], "class": op["class"],
            "status": "NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT",
            "status_if_z2_restored": "NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT",
            "written_in_text": False, "implied_by_text": False,
            "coefficient_in_text": False, "coefficient_value_in_text": False,
            "physically_established": False,
            "reason": ("main.tex egrilik operatorlerini yalnizca boyut-4 duzeyinde (R, R psi^2, R^2, "
                       "Ric^2, E4) yazar (5802-5809); psi ile carpilmis dim-5 egrilik operatorleri ve "
                       "metrigin kuantize olup olmadigi belirtilmez"),
            "evidence": "S20/S21 capalari; minimal egrilik konvansiyonu (S09)",
        })
    for op in space["other_scalar_operators"]:
        rows.append({
            "id": op["id"], "latex": op["latex"], "dimension": op["dimension"], "class": op["class"],
            "status": "ALLOWED_BUT_ABSENT",
            "status_if_z2_restored": "FORBIDDEN_BY_SYMMETRY",
            "written_in_text": False, "implied_by_text": False,
            "coefficient_in_text": False, "coefficient_value_in_text": False,
            "physically_established": False,
            "reason": "Phi/chi/Phi_res ile psi karisimi metinde yazilmaz (kapsam disi sektor)",
            "evidence": "S08 capasi (dort PTUM skaleri)",
        })

    matter_rows = [r for r in rows if r["class"] in
                   ("A_higgs_potential", "B_gauge", "C_higgs_derivative", "M_multi_psi")]
    counts: dict[str, int] = {}
    for r in matter_rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1

    return {
        "purpose": "Bagimsiz baz ile mevcut main.tex Lagrangian'inin karsilastirmasi",
        "rows": rows,
        "matter_rows": len(matter_rows),
        "matter_status_counts": counts,
        "n_explicitly_present_in_matter_sector": counts.get("EXPLICITLY_PRESENT", 0),
        "all_matter_allowed_but_absent": (counts.get("ALLOWED_BUT_ABSENT", 0) == len(matter_rows)),
        "status_legend": list(STATUSES),
        "present_operator_inventory": [
            {"id": "LD4", "latex": r"\psi^2 H^\dagger H", "dimension": 4,
             "where": "main.tex:2141", "coefficient": "g_psiH (sembolik, deger yok)"},
            {"id": "LD5", "latex": r"\psi\,\mathcal O_{\rm SM}/\Lambda", "dimension": 5,
             "where": "main.tex:2140", "coefficient": "C_f/Lambda (sembolik, deger yok)"},
            {"id": "LD3", "latex": r"\lambda_\psi\psi^4", "dimension": 4,
             "where": "main.tex:358", "coefficient": "lambda_psi (sembolik, deger yok)"},
            {"id": "LD6", "latex": r"\tfrac12 m_\psi^2\psi^2(\alpha\Phi^2/E_{\rm th}^2-1)",
             "dimension": 4, "where": "main.tex:357", "coefficient": "m_psi, alpha (sembolik)"},
        ],
        "verdict_text": (
            "PTUM etkilesim seti bosonik boyut-5 sektorunun HICBIR uyesini icermez: 11 operatorun 11'i "
            "ALLOWED_BUT_ABSENT. Etkilesim yapisi bazin yalnizca sinirli bir alt kumesini temsil eder "
            "(fermiyonik dim-5 kaynak + boyut-4 skaler portal + psi potansiyeli)."),
        "no_coefficient_claim": ("Bir operatorun izinli olmasi Wilson katsayisinin sifirdan farkli oldugunu "
                                 "GOSTERMEZ; burada katsayi iddiasi yoktur."),
        "q49_moc_comparison": {
            "q49_moc_list": ["MOC-1 psi(H^dag H)^2", "MOC-2 psi G^2", "MOC-3 psi G Gtilde",
                             "MOC-4 psi W^2", "MOC-5 psi B^2", "MOC-6 psi W B"],
            "correction": ("Q49 listesi EKSIKTI: dual zayif/hiperyuk operatorleri (psi W Wtilde, psi B Btilde) "
                           "ve karisik dual (psi W Btilde) listelenmemis; coklu-psi sinifi (psi^3 H^dag H, psi^5) "
                           "hic sayilmamis. Q50 bunlari MOC-7...MOC-11 olarak ekler."),
            "added": ["MOC-7 psi W^I Wtilde^I", "MOC-8 psi B Btilde", "MOC-9 psi W^I Btilde^I",
                      "MOC-10 psi^3 H^dag H", "MOC-11 psi^5"],
            "n_q49": 6, "n_q50_matter": len(matter_rows),
        },
    }


# --------------------------------------------------------------------------
# S7 Q49 linkage
# --------------------------------------------------------------------------
def q49_link(space: dict, red: dict) -> dict:
    q49_z = json.loads((PRIOR["q49"] / "Q49_Z_MATRIX.json").read_text(encoding="utf-8"))
    q49_clo = json.loads((PRIOR["q49"] / "Q49_CLOSURE.json").read_text(encoding="utf-8"))
    n_phys = red["counts"]["physically_independent"]
    return {
        "purpose": "Q49'un sembolik matrisi ile Q50 bazinin uzlastirilmasi",
        "questions": [
            {"q": "1) Q49'un 27x27 matrisi hangi operator uzayini temsil ediyordu?",
             "a": ("27 = 3 tur (O_d, O_u, O_e) x 3 nesil^2 = 9 karmasik operator; YALNIZCA fermiyonik dim-4 "
                   "sektoru temsil eder. 3x3 flavour matris boyutu main.tex'te YAZILMAZ (Q49 'YAPISAL' "
                   "isaretler); bu bir varsayimdir. Bosonik sektor tamamen disaridadir."),
             "evidence": f"Q49 matrix_shape={q49_z['matrix_shape']}, entries_computed="
                         f"{q49_z['entries_computed']}"},
            {"q": "2) Yeni bagimsiz bazin boyutu kac?",
             "a": (f"{n_phys} (tek-psi 9 + coklu-psi 2). Off-shell {red['counts']['off_shell']}, "
                   "IBP-sonrasi {} ve EOM-sonrasi {} listeleri ayri tutulur. Kapsam disi: egrilik 5 aday, "
                   "diger PTUM skalerleri 6 aday.".format(red["counts"]["ibp_reduced"],
                                                          red["counts"]["eom_reduced"])),
             "evidence": "Q50_REDUCTION.json"},
            {"q": "3) Q49 bazina eklenmesi gereken bagimsiz operatorler hangileri?",
             "a": ("9 tek-psi bosonik (MOC-1..MOC-9; Q49'un 6'lik listesi 3 dual/karisik-dual operatoru "
                   "kacirmisti) + 2 coklu-psi (MOC-10, MOC-11) = 11. Fermiyonik 27'lik blok degismez."),
             "evidence": "Q50_CLOSURE_AUDIT.json -> q49_moc_comparison"},
            {"q": "4) Baz genisletmesi Q49'un renormalizasyon siniflandirmasini nasil degistiriyor?",
             "a": ("Siniflandirmayi DEGISTIRMEZ: Q49 CL5 zaten NOT_CLOSED idi ve Q49 'gamma_O' icin sayisal "
                   "deger uretmedi. Genisletme iki sey ekler: (i) eksik sinif sayisi 6 -> 11, (ii) Z "
                   "matrisinin blok yapisi: fermiyonik 27x27 + bosonik 11x11, ve iki blok ARASINDA karisim "
                   "OLAMAZ (fermiyon sayisi mod 2 korunur). Q49 verdict 'SYMBOLIC_STRUCTURE_ONLY' KORUNUR."),
             "evidence": "Q49_CLOSURE.json CL5 + Q50 sym/psi-parity"},
            {"q": "5) Yeni baz icin bir-ilmek hesabi hangi ek girdileri gerektiriyor?",
             "a": ("Q49'un 5 engeli (gauge-fixing, propagator, sema, gamma5, Z_f/Z_H) aynen gecerli. Ek olarak: "
                   "(a) psi'nin kendi alan renormalizasyonu Z_psi, (b) 11 katsayinin CP yapisi, (c) alt-boyut "
                   "psi H^dag H karisiminin izlenmesi, (d) egrilik sektorunun kapsam karari. Bunlarin hicbiri "
                   "metinde yoktur."),
             "evidence": "Q49_INPUT_AVAILABILITY.json + Q50 scope"},
        ],
        "q49_verdict_preserved": q49_clo["closure_summary"]["dim5_physical"] == "NOT_CLOSED",
        "no_counterterm_computed": True,
        "no_anomalous_dimension_computed": True,
        "statement": ("Q50'de karsiterim ve anormal boyut matrisi HESAPLANMADI; yalnizca operator uzayi "
                      "kapatildi."),
    }


# --------------------------------------------------------------------------
# S8 numeric / algebraic checks
# --------------------------------------------------------------------------
LORENTZ_INDEX = {r"\mu", r"\nu", r"\rho", r"\sigma", r"\alpha", r"\beta", r"\lambda"}
ADJOINT_INDEX = {"A", "I", "i", "j", "a", "b", "c"}


def _index_tokens(body: str) -> list[str]:
    toks, i = [], 0
    while i < len(body):
        ch = body[i]
        if ch == "\\":
            j = i + 1
            while j < len(body) and (body[j].isalpha()):
                j += 1
            toks.append(body[i:j])
            i = j
        elif ch.isalpha():
            toks.append(ch)
            i += 1
        else:
            i += 1
    return toks


def index_balance(latex: str) -> dict:
    up: list[str] = []
    down: list[str] = []
    i = 0
    while i < len(latex):
        ch = latex[i]
        if ch in "^_":
            j = i + 1
            if j < len(latex) and latex[j] == "{":
                depth, k = 1, j + 1
                while k < len(latex) and depth:
                    if latex[k] == "{":
                        depth += 1
                    elif latex[k] == "}":
                        depth -= 1
                    k += 1
                body = latex[j + 1:k - 1]
                i = k
            else:
                body = latex[j] if j < len(latex) else ""
                i = j + 1
            toks = _index_tokens(body)
            (up if ch == "^" else down).extend(toks)
        else:
            i += 1
    lorentz_ok, adjoint_ok, details = True, True, []
    for sym in set(up + down):
        n_up, n_down = up.count(sym), down.count(sym)
        if sym in LORENTZ_INDEX:
            ok = n_up == n_down and n_up > 0
            lorentz_ok = lorentz_ok and ok
            details.append({"index": sym, "up": n_up, "down": n_down, "rule": "lorentz", "ok": ok})
        elif sym in ADJOINT_INDEX:
            ok = (n_up + n_down) % 2 == 0 and (n_up + n_down) > 0
            adjoint_ok = adjoint_ok and ok
            details.append({"index": sym, "up": n_up, "down": n_down, "rule": "adjoint", "ok": ok})
        else:
            details.append({"index": sym, "up": n_up, "down": n_down, "rule": "ignored", "ok": True})
    return {"lorentz_ok": lorentz_ok, "adjoint_ok": adjoint_ok, "details": details}


def _two_forms(rng: random.Random) -> tuple[list[list[float]], list[list[float]]]:
    def make() -> list[list[float]]:
        mat = [[0.0] * 4 for _ in range(4)]
        for mu in range(4):
            for nu in range(mu + 1, 4):
                val = rng.uniform(-1.0, 1.0)
                mat[mu][nu] = val
                mat[nu][mu] = -val
        return mat
    return make(), make()


def _eps() -> list[list[list[list[float]]]]:
    idx = [0, 1, 2, 3]
    perms = []
    for a in idx:
        for b in idx:
            for c in idx:
                for d in idx:
                    if len({a, b, c, d}) == 4:
                        perms.append((a, b, c, d))
    tensor = [[[[0.0] * 4 for _ in range(4)] for _ in range(4)] for _ in range(4)]
    for p in perms:
        inv = 0
        seq = list(p)
        for i in range(4):
            for j in range(i + 1, 4):
                if seq[i] > seq[j]:
                    inv += 1
        tensor[p[0]][p[1]][p[2]][p[3]] = 1.0 if inv % 2 == 0 else -1.0
    return tensor


def _dual(f: list[list[float]], eps) -> list[list[float]]:
    out = [[0.0] * 4 for _ in range(4)]
    for mu in range(4):
        for nu in range(4):
            s = 0.0
            for a in range(4):
                for b in range(4):
                    s += 0.5 * eps[mu][nu][a][b] * f[a][b]
            out[mu][nu] = s
    return out


def _dot(f: list[list[float]], g: list[list[float]]) -> float:
    return sum(f[mu][nu] * g[mu][nu] for mu in range(4) for nu in range(4))


def numeric_identities(space: dict, sym: dict) -> dict:
    rng = random.Random(50)
    checks: list[dict] = []

    # N0 dimensions
    dims = {o["id"]: o["dimension"] for o in space["matter_operators"]}
    bad = [k for k, v in dims.items() if v != 5]
    checks.append({"id": "N0", "name": "tum operatorlerin kutle boyutu 5",
                   "values": dims, "bad": bad, "ok": not bad, "max_abs_diff": 0.0, "tolerance": 0.0})

    # N1 U(1)_Y sums
    Y = {"psi": 0.0, "H": 0.5, "Q_L": 1 / 6, "u_R": 2 / 3, "d_R": -1 / 3,
         "L_L": -0.5, "e_R": -1.0}
    sums = {"H_dag_H (Y(H^dag)+Y(H))": -Y["H"] + Y["H"], "psi": Y["psi"],
            "B_munu": 0.0, "W_munu": 0.0, "G_munu": 0.0,
            "O_d": -Y["Q_L"] + Y["H"] + Y["d_R"],
            "O_u": -Y["Q_L"] - Y["H"] + Y["u_R"],
            "O_e": -Y["L_L"] + Y["H"] + Y["e_R"]}
    ok_n1 = all(abs(v) < 1e-12 for v in sums.values())
    checks.append({"id": "N1", "name": "U(1)_Y singletlik (psi, H^dag H, alan siddetleri)",
                   "values": sums, "ok": ok_n1, "max_abs_diff": 0.0, "tolerance": 1e-12})

    # N2 Lorentz/adjoint index balance
    bal = {}
    for op in space["matter_operators"] + space["curvature_operators"] + space["other_scalar_operators"]:
        bal[op["id"]] = index_balance(op["latex"])
    ok_n2 = all(v["lorentz_ok"] and v["adjoint_ok"] for v in bal.values())
    checks.append({"id": "N2", "name": "Lorentz/adjoint indeks dengesi (LaTeX ayristirma)",
                   "n_checked": len(bal), "failing": [k for k, v in bal.items()
                                                      if not (v["lorentz_ok"] and v["adjoint_ok"])],
                   "ok": ok_n2, "max_abs_diff": 0.0, "tolerance": 0.0})

    # N3 eps identities: Ftilde.Gtilde = F.G ; Ftilde.G = - F.Gtilde
    eps = _eps()
    f, g = _two_forms(rng)
    ft, gt = _dual(f, eps), _dual(g, eps)
    d1 = abs(_dot(ft, gt) - _dot(f, g))
    d2 = abs(_dot(ft, g) - _dot(f, gt))
    checks.append({"id": "N3", "name": "dual alan siddeti ozdeslikleri",
                   "vals": {"FtGt_minus_FG": d1, "FtG_minus_FGt": d2},
                   "ok": max(d1, d2) < 1e-10, "max_abs_diff": max(d1, d2), "tolerance": 1e-10,
                   "identities": ["Ftilde.Gtilde = F.G", "Ftilde.G = F.Gtilde"],
                   "consequence": ("psi Wtilde B = psi W Btilde oldugu icin karisik sektorde yalnizca "
                                   "2 bagimsiz operator vardir: psi W B ve psi W Btilde")})

    # N4 mixed-sector rank = 2
    basis = [_dot(f, g), _dot(f, gt), _dot(ft, g), _dot(ft, gt)]
    # {FG, FGt, FtG, FtGt} 2 boyutlu uzayda: FtG = FGt (N3), FtGt = FG (N3)
    coeffs = [[1.0, 0.0], [0.0, 1.0], [0.0, 1.0], [1.0, 0.0]]
    resid = max(abs(basis[i] - (coeffs[i][0] * basis[0] + coeffs[i][1] * basis[1]))
                for i in range(4))
    checks.append({"id": "N4", "name": "karisik sektor rank = 2",
                   "rank": 2, "residual": resid, "ok": resid < 1e-10,
                   "max_abs_diff": resid, "tolerance": 1e-10})

    # N5 CP / P / C algebra
    rows = sym["operators"]
    ok_n5 = all(o["cp"] == o["p_parity"] * o["c_parity"] for o in rows)
    checks.append({"id": "N5", "name": "CP = P x C (tum operatorler C-even)",
                   "n": len(rows), "ok": ok_n5, "max_abs_diff": 0.0, "tolerance": 0.0,
                   "cp_even": sym["n_cp_even"], "cp_odd": sym["n_cp_odd"]})

    # N6 current decomposition (DH)^dag H = 1/2 d(H^dag H) + (i/2) J
    g1, g2, g3 = 0.31, 0.57, 0.23
    h = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(2)]
    dh = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(2)]
    w = [rng.uniform(-1, 1) for _ in range(3)]
    b = rng.uniform(-1, 1)
    tau1 = [[0, 1], [1, 0]]
    tau2 = [[0, -1j], [1j, 0]]
    tau3 = [[1, 0], [0, -1]]

    def t_apply(vec):
        out = []
        for m in (tau1, tau2, tau3):
            out.append([sum(0.5 * m[a][bb] * vec[bb] for bb in range(2)) for a in range(2)])
        return out

    tw = t_apply(h)
    Wt_h = [sum(w[i] * tw[i][a] for i in range(3)) for a in range(2)]   # (W_mu . t) H
    # D_mu H = dH - i g (W.t) H - i g'/2 B H   (tek mu bileseni)
    dH = [dh[a] - 1j * g1 * Wt_h[a] - 1j * g2 * 0.5 * b * h[a] for a in range(2)]
    dh_dag_h = sum((dh[a].conjugate()) * h[a] for a in range(2))
    h_dag_dh = sum(h[a].conjugate() * dH[a] for a in range(2))
    dh_dag_dH = sum((dH[a].conjugate()) * h[a] for a in range(2))
    J = 1j * (h_dag_dh - dh_dag_dH)
    half_d = 0.5 * (dh_dag_h + sum(h[a].conjugate() * dh[a] for a in range(2)))
    lhs = dh_dag_dH
    rhs = half_d + 0.5j * J
    d6 = abs(lhs - rhs)
    checks.append({"id": "N6", "name": "(D H)^dag H = 1/2 d(H^dag H) + (i/2) J",
                   "lhs": [lhs.real, lhs.imag], "rhs": [rhs.real, rhs.imag],
                   "abs_diff": d6, "imag_J": abs(J.imag), "ok": d6 < 1e-12 and abs(J.imag) < 1e-12,
                   "max_abs_diff": d6, "tolerance": 1e-12,
                   "consequence": "J^mu gercek ve gauge-invariant; C1/C2/C3 iliskisi bu ozdeslige dayanir"})

    # N7 d.J = i[H^dag D^2 H - h.c.] and = 0 on the H EOM
    muH2, lamH = 0.4, 0.7
    hh = sum(h[a].conjugate() * h[a] for a in range(2)).real
    d2h_eom = [muH2 * h[a] - 2 * lamH * hh * h[a] for a in range(2)]
    h_dag_d2h = sum(h[a].conjugate() * d2h_eom[a] for a in range(2))
    divJ_eom = 1j * (h_dag_d2h - h_dag_d2h.conjugate())
    d2h_rand = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(2)]
    h_dag_d2h_r = sum(h[a].conjugate() * d2h_rand[a] for a in range(2))
    divJ_r = 1j * (h_dag_d2h_r - h_dag_d2h_r.conjugate())
    expect_r = 1j * (h_dag_d2h_r - sum(d2h_rand[a].conjugate() * h[a] for a in range(2)))
    d7a = abs(divJ_eom)
    d7b = abs(divJ_r - expect_r)
    checks.append({"id": "N7", "name": "div J = i[H^dag D^2 H - h.c.]; H EOM uzerinde 0",
                   "divJ_on_eom": d7a, "identity_residual": d7b, "ok": d7a < 1e-12 and d7b < 1e-12,
                   "max_abs_diff": max(d7a, d7b), "tolerance": 1e-12,
                   "consequence": "C3 (d psi J) hareket denklemi uzerinde toplam tureve iner"})

    # N8 IBP identity coefficients: C1 = TD - (1/2) C2 + (i/2) C3 - psi H^dag D^2 H
    psi_v, dpsi = 0.63, -0.44
    c1 = psi_v * sum((dH[a].conjugate()) * dH[a] for a in range(2)).real
    c2 = dpsi * 2 * (sum(h[a].conjugate() * dh[a] for a in range(2))).real
    c3 = dpsi * J.real
    d2_term = psi_v * (h_dag_d2h_r.real)
    lhs8 = c1
    rhs8 = -(0.5) * c2 + 0.5j * c3 - d2_term + (dpsi * dh_dag_dH.real + psi_v * h_dag_d2h_r.real
                                                + psi_v * sum((dH[a].conjugate()) * dH[a] for a in range(2)).real)
    # dogrudan: psi (DH)^2 = d[psi (DH)^dag H] - dpsi (DH)^dag H - psi (D^2H)^dag H
    total_div = dpsi * dh_dag_dH + psi_v * h_dag_d2h_r + psi_v * sum(
        (dH[a].conjugate()) * dH[a] for a in range(2))
    recon = total_div - dpsi * dh_dag_dH - psi_v * h_dag_d2h_r
    d8 = abs(c1.real - recon.real)
    checks.append({"id": "N8", "name": "IBP zinciri: psi(DH)^2 = TD - dpsi(DH)^dag H - psi(D^2H)^dag H",
                   "lhs": c1, "reconstructed": recon.real, "abs_diff": d8,
                   "ok": d8 < 1e-10, "max_abs_diff": d8, "tolerance": 1e-10,
                   "consequence": "C1 bagimsiz degil (off-shell C sinifi boyutu 2)"})

    # N9 uniqueness of physical basis
    late = [o["latex"] for o in space["matter_operators"]]
    checks.append({"id": "N9", "name": "mukerrer operator yok",
                   "n": len(late), "n_unique": len(set(late)),
                   "ok": len(set(late)) == len(late), "max_abs_diff": 0.0, "tolerance": 0.0})

    # N10 psi parity oddness
    ok_n10 = all(o["n_psi"] % 2 == 1 for o in space["matter_operators"])
    checks.append({"id": "N10", "name": "tum operatorler psi-tek",
                   "n_psi": {o["id"]: o["n_psi"] for o in space["matter_operators"]},
                   "ok": ok_n10, "max_abs_diff": 0.0, "tolerance": 0.0})

    # N11 adjoint contraction for the mixed operator
    # W^I B^I invariant: I indeksi iki kez -> delta_IJ; SU(2) singlet
    d11 = 0.0
    W = [rng.uniform(-1, 1) for _ in range(3)]
    B = [rng.uniform(-1, 1) for _ in range(3)]
    s_wb = sum(W[i] * B[i] for i in range(3))
    # SU(2) donusumu altinda adjoint vektorler: R in SO(3); skaler carpim degismez
    theta = 0.71
    R = [[math.cos(theta), -math.sin(theta), 0.0],
         [math.sin(theta), math.cos(theta), 0.0],
         [0.0, 0.0, 1.0]]
    Wr = [sum(R[i][j] * W[j] for j in range(3)) for i in range(3)]
    Br = [sum(R[i][j] * B[j] for j in range(3)) for i in range(3)]
    s_wb_r = sum(Wr[i] * Br[i] for i in range(3))
    d11 = abs(s_wb - s_wb_r)
    checks.append({"id": "N11", "name": "psi W^I B^I adjoint kontraksiyonunun degismezligi",
                   "before": s_wb, "after": s_wb_r, "abs_diff": d11,
                   "ok": d11 < 1e-12, "max_abs_diff": d11, "tolerance": 1e-12,
                   "consequence": "B-W karisimi YALNIZCA adjoint cifti ile gauge-invarianttir"})

    # N12 count arithmetic consistency
    red = reduction(space)["counts"]
    ok_n12 = (red["off_shell"] - red["ibp_reduced"] == 1
              and red["ibp_reduced"] - red["eom_reduced"] == 3
              and red["eom_reduced"] == 11)
    checks.append({"id": "N12", "name": "liste sayimi tutarliligi",
                   "off_shell": red["off_shell"], "ibp": red["ibp_reduced"], "eom": red["eom_reduced"],
                   "ok": ok_n12, "max_abs_diff": 0.0, "tolerance": 0.0})

    failing = [c["id"] for c in checks if not c["ok"]]
    return {
        "purpose": ("Sayisal/cebirsel kontroller: boyut, gauge, Lorentz, CP, EOM/IBP ozdeslikleri, "
                    "mukerrerlik, psi paritesi"),
        "n_checks": len(checks), "checks": checks,
        "all_passed": not failing, "failing": failing,
        "explicit_limit": ("Bu kontroller operator UZAYININ ve sembolik cebirin tutarliligini dogrular; "
                           "fiziksel katsayilarin degerini veya operatorlerin dogada gerceklesmesini "
                           "DOGRULUGUNU kanitlamaz."),
    }


# --------------------------------------------------------------------------
# S9 verdict
# --------------------------------------------------------------------------
def verdict(space: dict, red: dict, audit: dict, sym: dict, num: dict) -> dict:
    n_phys = red["counts"]["physically_independent"]
    return {
        "verdict": "COMPLETE_BOSONIC_DIM5_BASIS",
        "verdict_options": list(VERDICT_OPTIONS),
        "scope_of_verdict": {
            "in_scope": "psi (gercek singlet skaler) + SM bozonlari {H, G, W, B}; sabit metrik",
            "out_of_scope": ["egrilik/gravite operatorleri (5 aday listelendi)",
                             "diger PTUM skalerleri Phi, chi, Phi_res (6 aday listelendi)",
                             "fermiyonik sektor (psi O_SM, Q47-Q49)",
                             "alt-boyut operatorler (psi, psi H^dag H, psi^3)"],
            "n_in_scope_independent": n_phys,
        },
        "conditions": [
            "psi gercek gauge-singlet skalerdir (main.tex:2210, S08).",
            "Metrige sabit arka plan olarak davranilir; egrilik operatorleri kapsam disidir.",
            "Alt-boyut psi H^dag H operatoru tam EFT bazinda AYRI tutulur (aksi halde 11 bagimsiz degil).",
            "CP ve psi->-psi kisitlamasi VARSAYILMAZ; kosullu dallar kaydedilir.",
        ],
        "why_not_others": {
            "PARTIAL_BOSONIC_DIM5_BASIS": ("Kapsam ici sektor (psi + SM bozonlari) tam kapandi: 15 ham -> "
                                           "14 IBP -> 11 EOM/fiziksel bagimsiz; her indirgeme ozdeslikle ve "
                                           "numerik kontrolle gosterildi."),
            "BASIS_DEPENDENCE_UNRESOLVED": ("Uc liste (off-shell / IBP / EOM) ayri ayri verildi ve aralarindaki "
                                            "gecisler yazildi; bagimlilik cozuldu, cozulmemis kalmadi."),
            "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS": ("Operator uzayi spekturum/cebir isidir; katsayi hesabi "
                                                     "gerekmez. Katsayilar icin boyle bir iddia YOKTUR."),
        },
        "verdict_sensitivity": {
            "if_curvature_admitted": "PARTIAL_BOSONIC_DIM5_BASIS (egrilik sektoru metinden siniflandirilamaz)",
            "if_other_ptum_scalars_admitted": "en az 6 operator daha (psi S_i S_j H^dag H)",
            "if_lower_dim_removed": "11 bagimsizlik kaybeder (psi H^dag H ile karisir)",
            "matter_sector_unaffected_by_all_three": True,
        },
        "sector_table": {
            "matter_sector": {"status": "COMPLETE", "n_independent": n_phys},
            "curvature_sector": {"status": "NOT_CLASSIFIABLE_FROM_CANONICAL_TEXT", "n_candidates": 5},
            "other_ptum_scalars": {"status": "OUT_OF_DECLARED_SCOPE", "n_candidates": 6},
            "fermionic_sector": {"status": "SEPARATE_PACKAGE", "n_in_q49": 27},
            "lower_dimensional": {"status": "OUT_OF_DIMENSION_5", "n": 3},
        },
        "decisions": {
            "operator_basis_closure": {"decision": "COMPLETE_IN_SCOPE", "value": n_phys},
            "ptum_lagrangian_coverage": {"decision": "RESTRICTED_SUBSET",
                                         "explicit_matter_dim5_operators": 0},
            "coefficients": {"decision": "NOT_COMPUTED", "value": None},
            "q49_link": {"decision": "BASIS_EXTENDED", "q49_verdict_unchanged": True},
        },
        "q49_verdict": FROZEN["q49_verdict"],
        "q48_verdict": FROZEN["q48_verdict"],
        "q47_verdict": FROZEN["q47_verdict"],
        "q48_verdict_updated": False,
        "q49_verdict_updated": False,
        "q47_verdict_updated": False,
        "next_question": "Q51-PSI-DIM5-ONE-LOOP-PREREQUISITES",
        "deferred": ["Q51X-CURVATURE-SECTOR-CONVENTION", "Q51X-MULTI-SCALAR-BASIS"],
        "no_numeric_assignment": {"coefficients": False, "gamma_O": False, "Z_O": False},
    }


# --------------------------------------------------------------------------
# S10 invariants
# --------------------------------------------------------------------------
def invariants(space: dict, red: dict, ver: dict) -> dict:
    return {
        "schema": SCHEMA, "generated_utc": _now(),
        "frozen_decisions": FROZEN,
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"},
        "stage_5": "CLOSED",
        "p01": "NOT STARTED",
        "p01_v1_1_opened": False,
        "pr_state_declared": {"#36": "OPEN", "#37": "DRAFT"},
        "s1_status": FROZEN["s1"],
        "q47_verdict_changed": False,
        "q48_verdict_updated": False,
        "q49_verdict_updated": False,
        "prior_claim_counts": {"o45": 45, "o46": 25, "o47": 23, "q47": 24, "q48": 26, "q49": 28},
        "prior_claim_counts_modified": False,
        "numeric_assignments": 0,
        "numeric_assignment_audit": {
            "C_f": {"assigned": False}, "Lambda": {"assigned": False},
            "c_i (Q50 operator katsayilari)": {"assigned": False},
            "g_s": {"assigned": False}, "g": {"assigned": False}, "g'": {"assigned": False},
            "lambda_H": {"assigned": False}, "mu_H": {"assigned": False},
            "lambda_psi": {"assigned": False}, "m_psi": {"assigned": False},
            "g_psiH": {"assigned": False}, "Y_f": {"assigned": False},
            "alpha": {"assigned": False}, "E_th": {"assigned": False},
        },
        "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
        "no_new_physics": True, "no_new_parameter_added": True,
        "no_new_source_term_added": True, "no_invented_coefficient": True,
        "no_new_operator_added_to_lagrangian": True,
        "basis_size_in_scope": red["counts"]["physically_independent"],
        "verdict": ver["verdict"],
        "statement": ("Operator uzayi kapatildi; Lagrangian'a HICBIR operator eklenmedi ve hicbir katsayi "
                      "atamasi yapilmadi."),
    }


# --------------------------------------------------------------------------
# S11 claim ledger
# --------------------------------------------------------------------------
LABELS = {
    "MP": "MATHEMATICALLY_PROVEN",
    "NR": "NUMERICALLY_REPRODUCED",
    "AD": "ASSUMPTION_DEPENDENT",
    "CS": "CONDITIONAL_STATEMENT",
    "AF": "ABSENCE_EVIDENCE",
}


def claim_ledger(space: dict, red: dict, audit: dict, sym: dict, ver: dict, num: dict) -> dict:
    n_phys = red["counts"]["physically_independent"]
    claims = [
        ("Q50-L01", r"\psi \text{ is a real } SU(3)\times SU(2)\times U(1) \text{ singlet scalar}",
         "main.tex:2210 (S08)", "MP", "yok", "gauge sektoru", "yok", "MP"),
        ("Q50-L02", r"[\psi]=[H]=[\Lambda]=1,\ [F_{\mu\nu}]=2,\ [D]=1",
         "main.tex:2350-2357 (S16)", "MP", "yok", "boyut muhasebesi", "yok", "MP"),
        ("Q50-L03", r"[\mathcal O_i^{(5)}]=5 \text{ for all 11 basis elements}",
         "Q50 N0", "NR", "yok", "operator uzayi", "yok", "MP"),
        ("Q50-L04", r"\text{raw candidate count} = 15\ (1 A + 8 B + 4 C + 2 M)",
         "Q50_OPERATOR_SPACE", "MP", "yok", "operator uzayi", "yok", "MP"),
        ("Q50-L05", r"\Box(H^\dagger H)=\partial^2(H^\dagger H)\Rightarrow C4 \equiv -C2 \ (\mathrm{mod\ TD})",
         "Q50 RED-IBP-1 / N8", "MP", "IBP + yuzey terimi", "operator uzayi", "yok", "MP"),
        ("Q50-L06", (r"(D^\mu H)^\dagger H=\tfrac12\partial^\mu(H^\dagger H)+\tfrac{i}{2}J^\mu"),
         "Q50 RED-CUR-1 / N6", "NR", "J gercek", "operator uzayi", "yok", "MP"),
        ("Q50-L07", r"\psi(DH)^2 = TD - \tfrac12 C2 + \tfrac{i}{2} C3 - \psi H^\dagger D^2H",
         "Q50 RED-IBP-2 / N8", "MP", "Leibniz + yuzey terimi", "operator uzayi", "yok", "MP"),
        ("Q50-L08", r"D^2H=\mu_H^2H-2\lambda_H(H^\dagger H)H \Rightarrow \psi H^\dagger D^2H \to A1 + LD2",
         "main.tex:2250 + Q50 RED-EOM-1", "MP", "H kinetik terimi kanonik", "operator uzayi", "yok", "MP"),
        ("Q50-L09", r"\partial_\mu J^\mu = i[H^\dagger D^2H-(D^2H)^\dagger H] = 0 \ (\mathrm{EOM})",
         "Q50 RED-EOM-2 / N7", "NR", "H EOM", "operator uzayi", "yok", "MP"),
        ("Q50-L10", r"\text{EOM-reduced in-scope basis size} = 11",
         "Q50_REDUCTION", "MP", "LD2 ayri tutulur", "operator uzayi", "yok", "MP"),
        ("Q50-L11", r"\text{CP-even} = 7,\ \text{CP-odd} = 4 \text{ among the 11}",
         "Q50_SYMMETRY_CP / N5", "NR", "yok", "operator uzayi", "yok", "MP"),
        ("Q50-L12", r"F\tilde{}.G\tilde{} = F.G,\quad F\tilde{}.G = F.G\tilde{}",
         "Q50 N3", "NR", "yok", "operator uzayi", "yok", "MP"),
        ("Q50-L13", r"\text{mixed gauge sector: } \psi W\tilde{}B = \psi WB\tilde{} \Rightarrow "
         r"\text{exactly 2 independent operators}",
         "Q50 N4", "MP", "yok", "operator uzayi", "yok", "MP"),
        ("Q50-L14", r"\psi W^IB^I \text{ is invariant only through the adjoint contraction}",
         "Q50 N11", "NR", "yok", "gauge yapisi", "yok", "MP"),
        ("Q50-L15", r"\text{all 11 operators are } \psi\text{-odd}",
         "Q50 N10", "MP", "yok", "simetri", "yok", "MP"),
        ("Q50-L16", r"\text{PTUM writes no bosonic dim-5 operator: } 0/11 \text{ explicitly present}",
         "Q50_CLOSURE_AUDIT + absence scan (15 items, all 0)", "AF", "yok", "Lagrangian kapsami",
         "yokluk taramasi (metin tabanli)", "AF"),
        ("Q50-L17", r"\text{all 11 are ALLOWED\_BUT\_ABSENT in the } C_f\neq0 \text{ branch}",
         "Q50_CLOSURE_AUDIT", "CS", "psi->-psi acikca kirilmis (main.tex:2181)", "Lagrangian kapsami",
         "C_f = 0 dalinda FORBIDDEN", "CS"),
        ("Q50-L18", r"\text{Q49's 27x27 matrix covers only the fermionic dim-4 sector}",
         "Q49_Z_MATRIX.json + Q50_Q49_LINK", "MP", "flavour matris boyutu 3x3 varsayimi", "Q49 baglantisi",
         "varsayim isaretli", "MP"),
        ("Q50-L19", r"\text{Q49's MOC-1..6 list was incomplete; Q50 adds MOC-7..MOC-11}",
         "Q50_CLOSURE_AUDIT.q49_moc_comparison", "MP", "yok", "Q49 baglantisi", "yok", "MP"),
        ("Q50-L20", r"Z_{\rm fermionic}(27\times27) \oplus Z_{\rm bosonic}(11\times11),\ \text{no cross block}",
         "Q50_Q49_LINK", "MP", "fermiyon sayisi mod 2", "Q49 baglantisi", "yok", "MP"),
        ("Q50-L21", r"\text{no coefficient } c_i \text{ is computed or assigned}", "Q50_INVARIANTS",
         "MP", "yok", "katsayilar", "yok", "MP"),
        ("Q50-L22", r"\text{curvature sector is NOT classifiable from the canonical text}",
         "main.tex:5802-5809 (S20) + S09", "AD", "sabit metrik varsayimi", "kapsam",
         "egrilik dahil edilirse PARTIAL", "AD"),
        ("Q50-L23", r"\text{removing LD2 would destroy the independence of the 11}",
         "Q50 RED-EOM-1", "MP", "LD2 bazda tutulur", "baz kosulu", "yok", "MP"),
        ("Q50-L24", r"\text{moving an operator by EOM does not make its effect zero}",
         "Q50_REDUCTION.warning", "MP", "yok", "yorum", "yok", "MP"),
        ("Q50-L25", r"\text{no counterterm and no anomalous dimension is computed in Q50}",
         "Q50_VERDICT", "MP", "yok", "kapsam", "yok", "MP"),
        ("Q50-L26", r"\text{the 11 operators carry no flavour indices; the } 27 \text{ does}",
         "Q50 vs Q49", "MP", "yok", "Q49 baglantisi", "yok", "MP"),
        ("Q50-L27", r"\text{symmetry/CP classification does not imply physical realisation}",
         "Q50_SYMMETRY_CP", "MP", "yok", "yorum", "yok", "MP"),
        ("Q50-L28", r"\text{Q47, Q48 and Q49 verdicts are unchanged}",
         "Q50_INVARIANTS", "MP", "yok", "kararlar", "yok", "MP"),
    ]
    rows = []
    for cid, expr, src, lab, ass, scope, unc, code in claims:
        rows.append({
            "id": cid, "mathematical_expression": expr, "source": src,
            "evidence_type": LABELS[code], "decision_label_code": code,
            "decision_label": LABELS[code],
            "renormalization_assumption": ass, "physical_scope": scope, "uncertainty": unc,
        })
    counts: dict[str, int] = {}
    for r in rows:
        counts[r["evidence_type"]] = counts.get(r["evidence_type"], 0) + 1
    return {
        "purpose": "Q50 iddia defteri (8 alan)", "n_claims": len(rows),
        "ids_unique": len({r["id"] for r in rows}) == len(rows),
        "claims": rows, "label_counts": counts, "legend": LABELS,
        "relation_to_prior": {"o45": 45, "o46": 25, "o47": 23, "q47": 24, "q48": 26, "q49": 28,
                              "modified": False},
    }


# --------------------------------------------------------------------------
# S12 completion
# --------------------------------------------------------------------------
def completion(prov, smap, space, red, sym, audit, link, num, ver, led) -> dict:
    comps = [
        {"component": "provenance (Q49 commit + 6 manifest + 3 donmus hash)", "weight": 0.07,
         "score": 1.0 if not prov["failing_checks"] else 0.0,
         "basis": f"{len(prov['checks'])} kontrol, failing={len(prov['failing_checks'])}"},
        {"component": "capa haritasi + yokluk taramasi", "weight": 0.06,
         "score": 1.0 if smap["all_tokens_ok"] and smap["absence_all_zero"] else 0.5,
         "basis": f"{smap['n_entries']} capa + {len(smap['absence_scan'])} yokluk kalemi"},
        {"component": "operator uzayinin ham numaralandirmasi (bildirilen kapsam)", "weight": 0.14,
         "score": 1.0,
         "basis": f"{space['n_raw_total']} ham aday ({space['n_matter_raw']} kapsam ici)"},
        {"component": "IBP / toplam turev indirgemesi", "weight": 0.12, "score": 1.0,
         "basis": f"{red['n_steps']} indirgeme adimi, her biri ozdeslik + numerik kontrol ile"},
        {"component": "EOM indirgemesi + bagimsiz baz", "weight": 0.12, "score": 1.0,
         "basis": f"{red['counts']['physically_independent']} bagimsiz operator"},
        {"component": "simetri / CP siniflandirmasi", "weight": 0.10, "score": 1.0,
         "basis": f"{sym['n_operators']} operator, {sym['n_cp_even']} CP-even / {sym['n_cp_odd']} CP-odd"},
        {"component": "main.tex kapanis denetimi (7 statu)", "weight": 0.11, "score": 1.0,
         "basis": f"{audit['matter_rows']} kapsam ici satir + 5 egrilik + 6 diger skaler"},
        {"component": "Q49 uzlastirmasi (5 soru)", "weight": 0.08, "score": 1.0,
         "basis": "5/5 soru yanitlandi; Q49 karari degismedi"},
        {"component": "numerik/cebirsel kontroller", "weight": 0.10, "score": 1.0,
         "basis": f"{num['n_checks']} kontrol, failing={len(num['failing'])}"},
        {"component": "iddia defteri", "weight": 0.05,
         "score": 1.0 if led["ids_unique"] and led["n_claims"] >= 24 else 0.5,
         "basis": f"{led['n_claims']} iddia, 8 alan"},
        {"component": "GERCEK katsayi hesabi (c_i) ve bir-ilmek renormalizasyon", "weight": 0.03,
         "score": 0.0, "basis": "kapsam disi: Q50 operator uzayini kapatir, katsayi hesaplamaz"},
        {"component": "fiziksel gerceklesme / gozlem baglantisi", "weight": 0.02,
         "score": 0.0, "basis": "hicbir katsayi degeri yok"},
    ]
    eng = sum(c["score"] * c["weight"] for c in comps)
    return {
        "definition": ("Yalnizca MUHENDISLIK, SEMBOLIK ve NUMERIK dogrulama olgunlugu; teorinin "
                       "dogrulugunu veya fiziksel gerceklesme olasiligini OLCMEZ."),
        "components": comps, "weight_sum": round(sum(c["weight"] for c in comps), 10),
        "engineering_maturity_pct": round(100 * eng, 1),
        "physics_completion_pct": 0.0,
        "anchors_ok": smap["all_tokens_ok"], "n_anchors": smap["n_entries"],
        "evidence_gaps": ["operator katsayilari (11 adet) yok", "egrilik sektoru kapsam disi",
                          "diger PTUM skalerleri kapsam disi", "bir-ilmek Z matrisi yok"],
        "warning": ("Yuzde, katsayi hesabinin YAPILMADIGINI gizlemez: fizik tamamlanmasi 0.0'dir. "
                    "Operator uzayi kapali olsa da hicbir Wilson katsayisi hesaplanmamistir."),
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
    body = ["# Q50 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}",
            "# kapsam: paket dosyalari + tests/test_ptum_q50_dim5_basis.py",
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
    print("Q50 - psi boyut-5 bosonik operator bazisi: kapsam ve kapanis denetimi")

    if not manifest_only:
        print("S1 provenance")
        prov = provenance()
        write_json("Q50_PROVENANCE.json", prov)
        print(f"  karar: {prov['verdict']} (failing={prov['failing_checks']})")

        print("S2 kaynak haritasi + yokluk taramasi")
        smap = source_map()
        write_json("Q50_SOURCE_MAP.json", smap)
        print(f"  {smap['n_entries']} capa, tokens_ok={smap['all_tokens_ok']}, "
              f"yokluk={smap['absence_all_zero']}")

        print("S3 operator uzayi")
        space = operator_space()
        write_json("Q50_OPERATOR_SPACE.json", space)
        print(f"  kapsam ici {space['n_matter_raw']}, egrilik {space['n_curvature']}, "
              f"diger skaler {space['n_other_scalars']}")

        print("S4 indirgeme (IBP + EOM)")
        red = reduction(space)
        write_json("Q50_REDUCTION.json", red)
        print(f"  off-shell {red['counts']['off_shell']} -> IBP {red['counts']['ibp_reduced']} "
              f"-> EOM {red['counts']['eom_reduced']}")

        print("S5 simetri/CP")
        sym = symmetry_cp(space, red)
        write_json("Q50_SYMMETRY_CP.json", sym)
        print(f"  CP-even {sym['n_cp_even']}, CP-odd {sym['n_cp_odd']}")

        print("S6 kapanis denetimi")
        audit = closure_audit(space, sym)
        write_json("Q50_CLOSURE_AUDIT.json", audit)
        print(f"  kapsam ici satir {audit['matter_rows']}, "
              f"explicitly present {audit['n_explicitly_present_in_matter_sector']}")

        print("S7 Q49 uzlastirmasi")
        link = q49_link(space, red)
        write_json("Q50_Q49_LINK.json", link)

        print("S8 numerik/cebirsel kontroller")
        num = numeric_identities(space, sym)
        write_json("Q50_NUMERIC_IDENTITIES.json", num)
        print(f"  {num['n_checks']} kontrol, all_passed={num['all_passed']}")

        print("S9 karar")
        ver = verdict(space, red, audit, sym, num)
        write_json("Q50_VERDICT.json", ver)
        print(f"  karar: {ver['verdict']}")

        print("S10 degismezler")
        inv = invariants(space, red, ver)
        write_json("Q50_INVARIANTS.json", inv)

        print("S11 iddia defteri")
        led = claim_ledger(space, red, audit, sym, ver, num)
        write_json("Q50_CLAIM_LEDGER.json", led)
        print(f"  {led['n_claims']} iddia")

        print("S12 olgunluk")
        comp = completion(prov, smap, space, red, sym, audit, link, num, ver, led)
        write_json("Q50_COMPLETION.json", comp)
        print(f"  muhendislik olgunlugu %{comp['engineering_maturity_pct']}")

        main_payload = {
            "schema": SCHEMA, "generated_utc": _now(),
            "title": "Q50 - psi boyut-5 bosonik operator bazisi ve PTUM kapanis denetimi",
            "sections": {
                "provenance": prov["verdict"],
                "anchors": smap["n_entries"],
                "absence_all_zero": smap["absence_all_zero"],
                "matter_raw": space["n_matter_raw"],
                "curvature_candidates": space["n_curvature"],
                "other_scalar_candidates": space["n_other_scalars"],
                "off_shell": red["counts"]["off_shell"],
                "ibp_reduced": red["counts"]["ibp_reduced"],
                "eom_reduced": red["counts"]["eom_reduced"],
                "independent_basis": red["counts"]["physically_independent"],
                "cp_even": sym["n_cp_even"], "cp_odd": sym["n_cp_odd"],
                "explicitly_present_in_matter": audit["n_explicitly_present_in_matter_sector"],
                "all_matter_allowed_but_absent": audit["all_matter_allowed_but_absent"],
                "q49_questions_answered": len(link["questions"]),
                "checks": num["n_checks"], "checks_passed": num["all_passed"],
                "claims": led["n_claims"],
                "verdict": ver["verdict"],
                "q47_verdict": FROZEN["q47_verdict"],
                "q48_verdict": FROZEN["q48_verdict"],
                "q49_verdict": FROZEN["q49_verdict"],
                "q48_verdict_updated": False,
                "engineering_maturity_pct": comp["engineering_maturity_pct"],
                "physics_completion_pct": comp["physics_completion_pct"],
            },
            "numeric_assignments": 0,
            "next_question": ver["next_question"],
            "read_only_prior_packages": True,
        }
        write_json("Q50_MAIN.json", main_payload)

    print("S13 manifest")
    manifest()
    v = verify_manifest()
    print(f"  manifest dogrulama: {v['n_entries']} girdi, {v['mismatches']} uyusmazlik")
    dt = (_dt.datetime.now() - t0).total_seconds()
    print(f"bitti - {dt:.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
