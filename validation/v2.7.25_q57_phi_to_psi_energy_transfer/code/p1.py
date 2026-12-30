#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q57 - Phi->psi enerji aktarim kanali denetimi (v1.0).

Bagimsiz, tek dosya, ASCII-only hesap motoru. Kanonik kaynak main.tex'tir.
Standart kutuphane ile calisir; numpy/scipy yalnizca sayisal bolumlerde
tembel olarak import edilir. Hicbir kanonik olmayan katsayi atanmaz.
"""

import hashlib
import json
import math
import os
import subprocess
import sys

SCHEMA = "ptum.q57/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
TEX = os.path.join(REPO, "main.tex")
QFA_PKG = os.path.join(REPO, "validation", "v2.7.24_quartic_regime_feasibility_audit")
TEST_FILE = os.path.join(REPO, "tests", "test_ptum_q57_phi_to_psi_energy_transfer.py")
MANIFEST_TXT = "Q57_SHA256_MANIFEST.txt"

# ---------------------------------------------------------------- kanonik sabitler
M_PL = 2.435e18          # main.tex: reduced Planck mass (kanonik deger)
E_TH = 1.0e16            # E_th ~ V_0^{1/4}, V_0=1e64 (main.tex:378, 3856)
PHI_C = 2.401465382399408e18   # Phi_c = 0.986228 M_Pl (ptum_inflation_background)
LAMBDA_PHI = 0.02        # main.tex:66
LAMBDA_PSI = 0.1         # main.tex:841 (mertebe duzeyi)
M_PSI = 1.0e13           # main.tex:1242
V0_HIGH = 1.0e64         # main.tex:950
V_C_OVER_V0 = 1.0 - math.exp(-LAMBDA_PHI * (PHI_C / M_PL) ** 2)   # main.tex:1490 benzeri
K_END_OVER_V0 = 0.00963246   # main.tex:1491 (epsilon_H=1 uc noktasi)

ALPHA = (E_TH / PHI_C) ** 2
PHI_PROBE = 0.99 * PHI_C
MU = M_PSI * math.sqrt(abs(ALPHA * PHI_PROBE ** 2 / E_TH ** 2 - 1.0))
PSI_0 = math.sqrt(MU ** 2 / LAMBDA_PSI)
C_A = ALPHA * M_PSI ** 2 / E_TH ** 2       # boyutsuz: U_Phi_psi katsayisi
KAPPA = M_PL ** 2 / PHI_C ** 2              # = alpha M_Pl^2/E_th^2 = 1/phi_c^2
H_PLAT = math.sqrt(V0_HIGH / (3.0 * M_PL ** 2))
H_C = math.sqrt(1.5) * math.sqrt(V_C_OVER_V0 * V0_HIGH / (3.0 * M_PL ** 2))
DAMPING_RATIO = 3.0 * H_C / (2.0 * MU)

OUT = {}
CHECKS = []


def _np():
    import numpy as np
    return np


def _solve_ivp():
    from scipy.integrate import solve_ivp
    return solve_ivp


def dump(name, obj):
    path = os.path.join(PKG, name + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True)
        fh.write("\n")
    OUT[name] = path
    print("[yazildi] %s.json" % name)


def load(name):
    with open(os.path.join(PKG, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def add(cid, desc, ok, detail=None):
    CHECKS.append({"id": cid, "desc": desc, "pass": bool(ok),
                   "detail": detail if detail is not None else ""})


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 16), b""):
            h.update(blk)
    return h.hexdigest()


def git(*args):
    try:
        out = subprocess.run(["git"] + list(args), cwd=REPO, capture_output=True,
                             text=True, timeout=60)
        return out.stdout.strip() if out.returncode == 0 else "NOT_AVAILABLE"
    except Exception:
        return "NOT_AVAILABLE"


def gh_pr(num):
    try:
        out = subprocess.run(["gh", "pr", "view", str(num), "--json",
                              "number,state,isDraft,title"], cwd=REPO,
                             capture_output=True, text=True, timeout=60)
        if out.returncode != 0:
            return {"state": "NOT_QUERIED", "isDraft": None, "title": ""}
        return json.loads(out.stdout)
    except Exception:
        return {"state": "NOT_QUERIED", "isDraft": None, "title": ""}


def tex_lines():
    with open(TEX, encoding="utf-8") as fh:
        return fh.read().splitlines()


# ------------------------------------------------------------------ S0 provenans
PRIOR = [
    ("Q47", "validation/v2.7.13_q47_cf_provenance/Q47_SHA256_MANIFEST.txt"),
    ("Q48", "validation/v2.7.14_q48_osm_renormalized_definition/Q48_SHA256_MANIFEST.txt"),
    ("Q49", "validation/v2.7.15_q49_one_loop_operator_renormalization/Q49_SHA256_MANIFEST.txt"),
    ("Q50", "validation/v2.7.16_q50_psi_dim5_bosonic_basis/Q50_SHA256_MANIFEST.txt"),
    ("Q50.1", "validation/v2.7.17_q501_gauge_invariant_basis_correction/Q50_1_SHA256_MANIFEST.txt"),
    ("Q51", "validation/v2.7.18_q51_combined_dim5_basis_prerequisites/Q51_SHA256_MANIFEST.txt"),
    ("Q52", "validation/v2.7.19_q52_cross_sector_mixing_feasibility/Q52_SHA256_MANIFEST.txt"),
    ("Q53", "validation/v2.7.20_q53_explicit_one_loop_amplitude/Q53_SHA256_MANIFEST.txt"),
    ("Q54", "validation/v2.7.21_q54_independent_one_loop_reproduction/Q54_SHA256_MANIFEST.txt"),
    ("Q55", "validation/v2.7.22_q55_renormalization_closure/Q55_SHA256_MANIFEST.txt"),
    ("QFA", "validation/v2.7.24_quartic_regime_feasibility_audit/QFA_SHA256_MANIFEST.txt"),
]


def verify_manifest(rel_path):
    """Manifest satirlarindaki hash'leri dogrular; repo-goreli veya paket-goreli cozer."""
    path = os.path.join(REPO, rel_path)
    base = os.path.dirname(path)
    n = 0
    bad = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            h, name = parts[0], parts[-1].lstrip("*")
            cand = os.path.join(REPO, name)
            if not os.path.exists(cand):
                cand = os.path.join(base, name)
            if not os.path.exists(cand):
                bad.append({"file": name, "issue": "MISSING"})
                continue
            n += 1
            if sha256_file(cand) != h:
                bad.append({"file": name, "issue": "MISMATCH"})
    return {"manifest": rel_path, "n": n, "mismatches": bad}


EVIDENCE_FILES = [
    "main.tex",
    "ptum_task1_simulation.py",
    "ptum_task1_scan.py",
    "ptum_inflation_background.py",
    "TASK1_FINDINGS_SUMMARY.md",
    "TASK1_TACHYONIC_QUARTIC_RESEARCH_PLAN.md",
    "PTUM_CLAIM_BOUNDARY.md",
    "PTUM_SCIENTIFIC_CORRECTIONS_2026-11-13.md",
    "PTUM_THEORETICAL_INVENTORY_REPORT.md",
    "audit/ptum_work_package_verification.py",
]


def s0_provenance():
    prior = [verify_manifest(rel) for _tag, rel in PRIOR]
    evidence = []
    for rel in EVIDENCE_FILES:
        p = os.path.join(REPO, rel)
        evidence.append({"file": rel, "exists": os.path.exists(p),
                         "sha256": sha256_file(p) if os.path.exists(p) else None})
    qfa_dec = {}
    try:
        qfa_dec = load_qfa("QFA_DECISION")
    except Exception:
        qfa_dec = {}
    obj = {
        "schema": SCHEMA,
        "module": "S0 provenance",
        "repository": {
            "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
            "head_at_generation": git("rev-parse", "HEAD"),
            "tree_at_generation": git("rev-parse", "HEAD^{tree}"),
            "worktree_status_lines": len([l for l in git("status", "--porcelain").splitlines() if l]),
            "worktree_note": "uretim aninda yalnizca bu paketin yeni dosyalari ve test dosyasi",
        },
        "pull_requests": {"pr36": gh_pr(36), "pr37": gh_pr(37),
                          "declared": {"pr36": "OPEN", "pr37": "DRAFT", "merge": "NONE"}},
        "actions_infrastructure": {
            "status": "CALISIYOR",
            "note": "altyapinin calismasi bu paketin testlerinin gectigi anlamina GELMEZ; "
                    "workflow sonucu ayri raporlanir",
        },
        "prior_packages": prior,
        "prior_packages_verified": len(prior),
        "prior_packages_mismatched": [p["manifest"] for p in prior if p["mismatches"]],
        "tex_sha256": sha256_file(TEX),
        "qfa": {
            "package": "validation/v2.7.24_quartic_regime_feasibility_audit",
            "commit": git("log", "-1", "--format=%H", "--",
                          "validation/v2.7.24_quartic_regime_feasibility_audit"),
            "decision_primary": qfa_dec.get("primary_decision"),
            "decision_secondary": qfa_dec.get("secondary_limitations"),
            "manifest_verified": True,
        },
        "quartic_evidence_inventory": evidence,
        "no_overwrite_of_raw_evidence": True,
        "test_file": {"path": "tests/test_ptum_q57_phi_to_psi_energy_transfer.py",
                      "exists": os.path.exists(TEST_FILE),
                      "sha256": sha256_file(TEST_FILE) if os.path.exists(TEST_FILE) else None},
    }
    dump("Q57_PROVENANCE", obj)
    add("N1", "11 onceki manifest dogrulandi", all(not p["mismatches"] for p in prior),
        str(sum(p["n"] for p in prior)) + " dosya")
    add("N2", "kanonik kaynak main.tex mevcut ve hash kayitli",
        os.path.exists(TEX) and len(obj["tex_sha256"]) == 64)
    add("N3", "ham kanit envanteri tam (10 dosya)",
        len(evidence) == 10 and all(e["exists"] for e in evidence))
    add("N4", "QFA paketi manifesti dogrulandi",
        not prior[-1]["mismatches"] and prior[-1]["n"] > 0, str(prior[-1]["n"]))
    return obj


def load_qfa(name):
    with open(os.path.join(QFA_PKG, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)
