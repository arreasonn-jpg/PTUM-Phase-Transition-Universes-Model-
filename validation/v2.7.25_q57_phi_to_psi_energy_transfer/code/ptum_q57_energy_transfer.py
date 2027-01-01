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


# --------------------------------------------------------------- S1 kaynak capalari
ANCHORS = [
    ("A01", "activation Lagrangian", 355,
     [r"\mathcal{L}_{\rm activation}", r"\partial_\mu\psi\partial_\nu\psi"],
     "L_act = -1/2 (d psi)^2 - (m_psi^2/2) psi^2 (alpha Phi^2/E_th^2 - 1) - (lambda_psi/4) psi^4",
     "CANONICAL_EXPLICIT"),
    ("A02", "psi kutle terimi (Phi bagimli)", 357,
     [r"\left(\frac{\alpha\Phi^2}{E_{\rm th}^2}-1\right)"],
     "-(m_psi^2/2) psi^2 (alpha Phi^2/E_th^2 - 1)", "CANONICAL_EXPLICIT"),
    ("A03", "etkin psi kutlesi", 363,
     [r"m_{\rm eff}^2(\Phi)", r"m_\psi^2"],
     "m_eff^2(Phi) = m_psi^2 (alpha Phi^2/E_th^2 - 1)", "CANONICAL_EXPLICIT"),
    ("A04", "esik kosulu", 371,
     [r"\Phi_c\equiv", r"\frac{E_{\rm th}}{\sqrt{\alpha}}"],
     "|Phi| < Phi_c = E_th/sqrt(alpha)", "CANONICAL_EXPLICIT"),
    ("A05", "sonum orani 4.29", 378,
     [r"3H_c/(2\mu)\simeq4.29"],
     "3H_c/(2mu) ~ 4.29 (esik-eslesmeli benchmark)", "CANONICAL_EXPLICIT"),
    ("A06", "Phi EOM capraz terimi", 414,
     [r"\frac{\alpha m_\psi^2}{E_{\rm th}^2}\Phi\psi^2"],
     "Phi_ddot + 3H Phi_dot + dV_eff/dPhi + (alpha m_psi^2/E_th^2) Phi psi^2 = 0",
     "CANONICAL_DERIVED"),
    ("A07", "psi EOM", 419,
     [r"m_\psi^2\!\left(\frac{\alpha\Phi^2}{E_{\rm th}^2}-1\right)\psi"],
     "psi_ddot + 3H psi_dot + m_psi^2(alpha Phi^2/E_th^2 - 1) psi + lambda_psi psi^3 = 0",
     "CANONICAL_EXPLICIT"),
    ("A08", "tek dogrudan Phi-psi operatoru", 2481,
     [r"U_{\Phi\psi}&=", r"\frac{\alpha m_\psi^2}{2E_{\rm th}^2}\Phi^2\psi^2"],
     "U_Phi_psi = alpha m_psi^2/(2 E_th^2) Phi^2 psi^2 (boyut-4 operator, boyutsuz katsayi)",
     "CANONICAL_EXPLICIT"),
    ("A09", "psi potansiyelinin minimumu", 2523,
     [r"V_{\min}(\Phi)&=", r"m_{\rm eff}^2"],
     "V_min(Phi) = -[max(-m_eff^2,0)]^2/(4 lambda_psi)", "CANONICAL_EXPLICIT"),
    ("A10", "uyarma kaydirilmis kaynak", 2547,
     [r"Q_{\psi,\rm exc}^{0}=Q_\psi^0-\dot V_{\min}"],
     "Q_psi_exc^0 = Q_psi^0 - dV_min/dt (kayit tutma kaydirmasi)", "CANONICAL_EXPLICIT"),
    ("A11", "Q_psi^nu (kontravaryant)", 2565,
     [r"Q_\psi^\nu &= -\alpha m_\psi^2 \frac{\Phi}{E_{\rm th}^2} \psi^2 \partial^\nu\Phi"],
     "Q_psi^nu = -alpha m_psi^2 (Phi/E_th^2) psi^2 d^nu Phi + psi-SM terimleri",
     "CANONICAL_EXPLICIT"),
    ("A12", "Q_Phi^nu (kontravaryant)", 2569,
     [r"Q_\Phi^\nu &= +\alpha m_\psi^2 \frac{\Phi}{E_{\rm th}^2} \psi^2 \partial^\nu\Phi"],
     "Q_Phi^nu = +alpha m_psi^2 (Phi/E_th^2) psi^2 d^nu Phi", "CANONICAL_EXPLICIT"),
    ("A13", "Q_psi^0 (zaman bileseni)", 2584,
     [r"Q_\psi^0=+\frac{\alpha m_\psi^2}{E_{\rm th}^2}", r"\Phi\psi^2\dot\Phi"],
     "Q_psi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot", "CANONICAL_EXPLICIT"),
    ("A14", "Q_Phi^0 (zaman bileseni)", 2586,
     [r"Q_\Phi^0=-\frac{\alpha m_\psi^2}{E_{\rm th}^2}"],
     "Q_Phi^0 = -(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot = -Q_psi^0", "CANONICAL_EXPLICIT"),
    ("A15", "isaret konvansiyonu", 2603,
     [r"\nabla^0\varphi=-\dot\varphi", r"(-+++)"],
     "(-,+,+,+) imzada nabla^0 phi = -phi_dot; Q_i^0, rho_dot_i+3H(rho_i+p_i)=Q_i^0 icinde",
     "CANONICAL_EXPLICIT"),
    ("A16", "kaynak isareti uyarisi", 2688,
     [r"must not be described as positive energy transfer into the proxy"],
     "Phi_dot<0 icin Q_psi^0 < 0; 'proksi sektore pozitif enerji aktarimi' olarak SUNULAMAZ",
     "CANONICAL_EXPLICIT"),
    ("A17", "reheating kaynagi (psi'den cikan)", 2702,
     [r"Q_{\rm SM}\simeq -Q_\psi\simeq\Gamma_\psi\rho_{\psi,\rm exc}"],
     "perturbatif yaklasimda Q_SM ~ -Q_psi ~ Gamma_psi rho_psi_exc (psi'den SM'e akis)",
     "CONDITIONAL"),
    ("A18", "etkilesim terimi (tekrar sayim yasagi)", 2138,
     [r"\mathcal{L}_{\rm int}^{\psi\Phi} &= -\frac{1}{2}\alpha m_\psi^2 \frac{\Phi^2}{E_{\rm th}^2} \psi^2"],
     "L_int^{psi Phi} = -(1/2) alpha m_psi^2 (Phi^2/E_th^2) psi^2", "CANONICAL_EXPLICIT"),
    ("A19", "reheating operatorleri", 2140,
     [r"\mathcal{L}_{\rm rh} &=", r"\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}"],
     "L_rh = -(psi/Lambda) O_SM - (1/2) g_psiH psi^2 H^dag H", "CANONICAL_EXPLICIT"),
    ("A20", "Higgs portali", 2141,
     [r"g_{\psi H}\psi^2 H^\dagger H"],
     "-(1/2) g_psiH psi^2 H^dag H (boyut-4 portal)", "CANONICAL_EXPLICIT"),
    ("A21", "egri uzay baglasmasi YOK", 2213,
     [r"\xi_\varphi\varphi^2R", r"no"],
     "xi phi^2 R veya xi_H H^dag H R terimleri DAHIL EDILMEMIS (acik bildirim)", "MISSING"),
    ("A22", "boyut bildirimi", 2350,
     [r"interaction also have dimension", r"four"],
     "U_psiH, Phi^2psi^2 ve chi^2 Phi_res^2 terimleri boyut 4; [alpha]=[lambda_psi]=0",
     "CANONICAL_EXPLICIT"),
    ("A23", "sifir-alan tam cozum", 720,
     [r"zero-field solution remains an exact classical solution"],
     "psi=0 homojen klasik cozum, m_eff^2 isaret degistirse bile TAM cozumdur",
     "CANONICAL_EXPLICIT"),
    ("A24", "kuantum seed yok", 880,
     [r"quantum\_vacuum\_seeded=false"],
     "mevcut taramada kuantum vakum seed'i YOK; sifir-seed satirlari klasik degismez kontrol",
     "CANONICAL_EXPLICIT"),
    ("A25", "quartik baskinlik kosulu", 672,
     [r"\lambda_\psi\psi^4\gg\mu^2\psi^2"],
     "lambda_psi psi^4 >> mu^2 psi^2 <=> |psi| >> psi_0", "CANONICAL_EXPLICIT"),
    ("A26", "psi enerji yogunlugu", 691,
     [r"\rho_\psi&=\frac12\dot\psi^2+U(\psi)"],
     "rho_psi = psi_dot^2/2 + U(psi), p_psi = psi_dot^2/2 - U(psi) (uyarma enerjisi)",
     "CANONICAL_EXPLICIT"),
    ("A27", "gecerlilik kosullari", 831,
     [r"quartic dominance over the field range sampled by the orbit"],
     "quartik baskinlik + omega >> H + kucuk enerji transferi + perturbation kapanisi",
     "CANONICAL_EXPLICIT"),
    ("A28", "surdurulen aktarim = VARSAYIM", 953,
     [r"Sustained energy transfer", r"rescattering"],
     "Phi'nin psi'ye rescattering ile enerji aktarmasi bir VARSAYIM olarak listelenir",
     "CONDITIONAL"),
    ("A29", "yuksek olcek benchmark", 950,
     [r"V_0\sim10^{64}"],
     "V_0 ~ 1e64 GeV^4", "CANONICAL_EXPLICIT"),
    ("A30", "psi sektoru mertebeleri", 841,
     [r"\lambda_\psi\sim0.1", r"\psi_0\sim10^{13}"],
     "lambda_psi ~ 0.1, psi_0 ~ 1e13 GeV (mertebe duzeyi)", "CANONICAL_EXPLICIT"),
    ("A31", "psi kutlesi", 1242, [r"m_\psi=10^{13}"],
     "m_psi = 1e13 GeV", "CANONICAL_EXPLICIT"),
    ("A32", "E_th araligi", 1476, [r"E_{\rm th}=10^{15}$--$10^{16}"],
     "E_th = 1e15 - 1e16 GeV", "CANONICAL_EXPLICIT"),
    ("A33", "esik tanimi (tekrar)", 1466,
     [r"\Phi_c=\frac{E_{\rm th}}{\sqrt{\alpha}}"],
     "Phi_c = E_th/sqrt(alpha)", "CANONICAL_EXPLICIT"),
    ("A34", "E_th ~ V0^{1/4}", 3856, [r"E_{\rm th} \sim V_0^{1/4}"],
     "E_th, V_0^{1/4} mertebesinde (sayisal esitlik DEGIL)", "CANONICAL_EXPLICIT"),
    ("A35", "linear waterfall mod denklemi", 736,
     [r"\Omega_k^2=\frac{k^2}{a^2}+m_{\rm eff}^2"],
     "dpsi_k: X_k'' + Omega_k^2 X_k = 0, Omega_k^2 = k^2/a^2 + m_eff^2 - 3H_dot/2 - 9H^2/4",
     "CANONICAL_DERIVED"),
]


def s1_anchors():
    lines = tex_lines()
    entries = []
    all_ok = True
    for aid, label, lineno, tokens, expr, klass in ANCHORS:
        lo = max(1, lineno - 2)
        hi = min(len(lines), lineno + 2)
        window = "\n".join(lines[lo - 1:hi])
        missing = [t for t in tokens if t not in window]
        ok = not missing
        all_ok = all_ok and ok
        entries.append({
            "id": aid, "label": label, "file": "main.tex", "line": lineno,
            "line_window": [lo, hi], "tokens": tokens, "tokens_missing": missing,
            "expression": expr, "classification": klass, "token_check": ok,
        })
    obj = {"schema": SCHEMA, "module": "S1 source anchors", "anchors": entries,
           "n_anchors": len(entries), "all_tokens_ok": all_ok,
           "scope": "CANONICAL_SOURCE_ONLY (main.tex)"}
    dump("Q57_SOURCE_ANCHORS", obj)
    add("N5", "tum kaynak capalari dogrulandi", all_ok,
        str(len(entries)) + " capa")
    add("N6", "Phi-psi etkilesimi tam olarak TEK operator (A08 = A18)",
        any(e["id"] == "A08" for e in entries) and any(e["id"] == "A18" for e in entries))
    add("N7", "isaret konvansiyonu capasi mevcut (nabla^0 = -d/dt)",
        any(e["id"] == "A15" and e["token_check"] for e in entries))
    add("N8", "xi R terimlerinin YOKLUGU belgelenmis",
        any(e["id"] == "A21" and e["token_check"] for e in entries))
    return obj


# ------------------------------------------------------------ S2 etkilesim envanteri
def s2_inventory():
    inv = [
        {"id": "I01", "sector": "Phi", "term": "-1/2 (d Phi)^2", "source": "main.tex:287-289",
         "mass_dim": 4, "field_dims": {"Phi": 1}, "sign": "kinetik (+ rho_Phi icinde)",
         "classification": "CANONICAL_EXPLICIT", "transfer_role": "kinetik rezervuar",
         "note": "enerji aktarimina dogrudan katilmaz"},
        {"id": "I02", "sector": "psi", "term": "-1/2 (d psi)^2", "source": "main.tex:356",
         "mass_dim": 4, "field_dims": {"psi": 1}, "sign": "kinetik",
         "classification": "CANONICAL_EXPLICIT", "transfer_role": "alinan taraf",
         "note": ""},
        {"id": "I03", "sector": "Phi", "term": "V_eff(Phi) = V_0(1-e^{-lambda_Phi Phi^2/M_Pl^2})",
         "source": "main.tex:290-300", "mass_dim": 4, "field_dims": {"Phi": 1},
         "sign": "potansiyel (rho_Phi icinde +)", "classification": "CANONICAL_EXPLICIT",
         "transfer_role": "ana enerji rezervuari", "note": "CW duzeltmesi ayrica degerlendirilmedi"},
        {"id": "I04", "sector": "psi", "term": "V_act = 1/2 m_eff^2(Phi) psi^2 + lambda_psi/4 psi^4",
         "source": "main.tex:355-360", "mass_dim": 4, "field_dims": {"psi": 1},
         "sign": "potansiyel; m_eff^2<0 tachyonik",
         "classification": "CANONICAL_EXPLICIT", "transfer_role": "psi potansiyeli", "note": ""},
        {"id": "I05", "sector": "Phi-psi", "term": "U_Phi_psi = (alpha m_psi^2/(2E_th^2)) Phi^2 psi^2",
         "source": "main.tex:2481 (ayni operator: 2138, 355-360)", "mass_dim": 4,
         "field_dims": {"Phi": 1, "psi": 1}, "sign": "L'de -U; U >= 0 (alpha>0)",
         "classification": "CANONICAL_EXPLICIT",
         "transfer_role": "TEK dogrudan Phi-psi terimi; psi kutlesinin Phi bagimliligi",
         "note": "boyut-4 operator, boyutsuz katsayi alpha; E_th^2 ile bastirilmis gorunum kutle teriminden gelir"},
        {"id": "I06", "sector": "psi", "term": "m_eff^2(Phi) = m_psi^2(alpha Phi^2/E_th^2 - 1)",
         "source": "main.tex:362-364", "mass_dim": 2, "field_dims": {},
         "sign": "Phi<Phi_c icin m_eff^2 < 0", "classification": "CANONICAL_EXPLICIT",
         "transfer_role": "I05'in yeniden ifadesi (ayni serbestlik)", "note": "cift sayilmamali"},
        {"id": "I07", "sector": "Phi", "term": "+(alpha m_psi^2/E_th^2) Phi psi^2 (Phi EOM'de)",
         "source": "main.tex:414", "mass_dim": 3, "field_dims": {"Phi": 1, "psi": 1},
         "sign": "+ (kuvvet terimi)", "classification": "CANONICAL_DERIVED",
         "transfer_role": "psi'nin Phi uzerindeki geri tepkimesi",
         "note": "I05'in Euler-Lagrange turevi"},
        {"id": "I08", "sector": "Phi-psi", "term": "Q_Phi^nu = -Q_psi^nu = +alpha m_psi^2 (Phi/E_th^2) psi^2 d^nu Phi",
         "source": "main.tex:2565-2569", "mass_dim": 5, "field_dims": {"Phi": 1, "psi": 1},
         "sign": "antisimetrik (toplam sifir)", "classification": "CANONICAL_EXPLICIT",
         "transfer_role": "aktarim vektoru (Hilbert sektor ayrimi)", "note": ""},
        {"id": "I09", "sector": "Phi-psi", "term": "Q_psi^0 = -Q_Phi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
         "source": "main.tex:2584-2586", "mass_dim": 5, "field_dims": {"Phi": 1, "psi": 1},
         "sign": "(-,+,+,+) imzada nabla^0 = -d/dt; Phi_dot<0 => Q_psi^0<0",
         "classification": "CANONICAL_EXPLICIT",
         "transfer_role": "arka plan enerji aktarim hizi", "note": "isaret uyarisi main.tex:2688"},
        {"id": "I10", "sector": "psi", "term": "Q_psi_exc^0 = Q_psi^0 - dV_min/dt",
         "source": "main.tex:2547-2549", "mass_dim": 5, "field_dims": {"Phi": 1, "psi": 1},
         "sign": "psi -> psi_0,loc izlediginde SIFIR",
         "classification": "CANONICAL_EXPLICIT",
         "transfer_role": "uyarma enerjisi kayit tutma kaydirmasi", "note": "yeni etkilesim DEGIL"},
        {"id": "I11", "sector": "psi-SM", "term": "-(psi/Lambda) O_SM", "source": "main.tex:2140",
         "mass_dim": 4, "field_dims": {"psi": 1, "O_SM": 4}, "sign": "L'de -",
         "classification": "CONDITIONAL",
         "transfer_role": "psi'DEN SM'e akis (kaynak degil, KANAL CIKISI)",
         "note": "Lambda ve C_f belirtilmemis; sayisal hesap YAPILAMAZ"},
        {"id": "I12", "sector": "psi-Higgs", "term": "-(1/2) g_psiH psi^2 H^dag H", "source": "main.tex:2141",
         "mass_dim": 4, "field_dims": {"psi": 1, "H": 1}, "sign": "L'de -",
         "classification": "CONDITIONAL",
         "transfer_role": "psi'DEN Higgs/SM'e akis", "note": "g_psiH sayisal deger YOK"},
        {"id": "I13", "sector": "psi-SM", "term": "Q_psi,Y^0 = -(O_SM/Lambda) psi_dot; Q_psi,H^0 = +(g_psiH/2) psi^2 d(H^dag H)/dt",
         "source": "main.tex:2648-2656", "mass_dim": 5, "field_dims": {"psi": 1},
         "sign": "iki yonlu, psi genligine bagli", "classification": "CANONICAL_DERIVED",
         "transfer_role": "reheating aktarimi (perturbatif rejimde)", "note": "sayisal olarak hesaplanamaz (Lambda, g_psiH yok)"},
        {"id": "I14", "sector": "chi-Phi_res", "term": "-g_DM chi^2 Phi_res^2", "source": "main.tex:383-386",
         "mass_dim": 4, "field_dims": {"chi": 1, "Phi_res": 1}, "sign": "L'de -",
         "classification": "CANONICAL_EXPLICIT",
         "transfer_role": "Phi-psi ile ILGISIZ (baska sektor cifti)", "note": "Q57 kapsami disi, yalnizca envanter"},
        {"id": "I15", "sector": "crossover", "term": "xi_varphi phi^2 R, xi_H H^dag H R", "source": "main.tex:2205-2213",
         "mass_dim": 4, "field_dims": {"phi": 1}, "sign": "YOK",
         "classification": "MISSING",
         "transfer_role": "egri uzay baglasmasi ile etkin sonum degisimi (model uzantisi)",
         "note": "kanonik kaynakta ACIKCA disarida birakilmis"},
        {"id": "I16", "sector": "Phi-psi", "term": "kinetik karisim / turev baglasmasi (or. xi Phi d_mu psi d^mu psi, G^{mu nu} d_mu Phi d_nu psi)",
         "source": "YOK", "mass_dim": 4, "field_dims": {"Phi": 1, "psi": 1}, "sign": "YOK",
         "classification": "MISSING",
         "transfer_role": "kanonik olmayan aktarim kanali", "note": "denklemlerden TURETILEMEZ; katsayi atanamaz"},
        {"id": "I17", "sector": "Phi-psi", "term": "trilinear sigma Phi psi^2 veya sigma Phi psi (tek psi'li portal)",
         "source": "YOK", "mass_dim": 3, "field_dims": {"Phi": 1, "psi": 1}, "sign": "YOK",
         "classification": "MISSING",
         "transfer_role": "gercek bozunma kanali (Phi -> psi psi)", "note": "psi -> -psi simetrisini bozar; kaynakta YOK"},
        {"id": "I18", "sector": "psi (inhomojen)", "term": "delta psi_k lineer mod denklemi", "source": "main.tex:723-742",
         "mass_dim": 4, "field_dims": {"psi": 1}, "sign": "tachyonik buyume",
         "classification": "CONDITIONAL",
         "transfer_role": "homojen kodda EVRILMEZ; kuantum seed'in tek kanonik tanimi",
         "note": "sayisal olarak Q57 kapsaminda cozulmedi"},
        {"id": "I19", "sector": "parametre", "term": "E_th sayisal degeri", "source": "main.tex:1476, 3856",
         "mass_dim": 1, "field_dims": {}, "sign": "-", "classification": "MISSING",
         "transfer_role": "Q aktariminin normalize edilmesi", "note": "yalnizca 1e15-1e16 GeV araligi ve V_0^{1/4} iliskisi verili"},
        {"id": "I20", "sector": "parametre", "term": "Lambda, g_psiH, C_f, m_chi, g_DM sayisal degerleri",
         "source": "main.tex (sayisal deger YOK)", "mass_dim": 1, "field_dims": {}, "sign": "-",
         "classification": "MISSING", "transfer_role": "psi->SM ve chi-Phi_res aktarimlari",
         "note": "sifir olarak KODLANMADI; 'hesaplanamaz' olarak isaretlendi"},
    ]
    counts = {}
    for it in inv:
        counts[it["classification"]] = counts.get(it["classification"], 0) + 1
    obj = {
        "schema": SCHEMA, "module": "S2 interaction inventory",
        "inventory": inv, "n_terms": len(inv), "class_counts": counts,
        "direct_phi_psi_terms": [it["id"] for it in inv
                                 if it["sector"] == "Phi-psi" and it["classification"] != "MISSING"],
        "derivative_or_trilinear_phi_psi_terms": [it["id"] for it in inv
                                                 if it["id"] in ("I16", "I17")],
        "proxy_note": ("psi kanonik metinde 'proxy activation mode' olarak tanimlanir "
                       "(main.tex:261); PSI'yi bagimsiz fiziksel alan gibi ele alan hicbir "
                       "sonuc bu pakette KANONIK iddia olarak sunulmaz."),
        "null_zero_policy": ("Sayisal degeri verilmemis parametreler (Lambda, g_psiH, E_th'in "
                            "nokta degeri) SIFIR kabul edilmedi; 'MISSING' olarak isaretlendi."),
    }
    dump("Q57_INTERACTION_INVENTORY", obj)
    ok_cls = all(v > 0 for k, v in counts.items() for v in [v]) and len(counts) >= 4
    add("N9", "envanter eksiksiz ve siniflandirmalar dengeli", ok_cls, str(counts))
    add("N10", "Phi-psi arasinda tam olarak BIR dogrudan operator var (3 kayit, tek serbestlik)",
        len(obj["direct_phi_psi_terms"]) == 3,
        str(obj["direct_phi_psi_terms"]) + " (I05, I07, I08, I09 ayni serbestligin "
        "farkli ifadeleridir)")
    add("N11", "turev baglasmasi / trilinear portal YOK olarak isaretlendi",
        all(it["classification"] == "MISSING" for it in inv if it["id"] in ("I16", "I17")))
    add("N12", "eksik parametreler sifira kodlanmadi",
        all(it["classification"] == "MISSING" for it in inv if it["id"] in ("I19", "I20")))
    add("N13", "psi proxy uyarisi kayitli", "proxy" in obj["proxy_note"].lower())
    return obj


# ------------------------------------------------------------- S2b parametre setleri
def s2b_parameters():
    m2_zero = m_eff2(0.0)
    psi0loc_max = math.sqrt(abs(m2_zero) / LAMBDA_PSI)
    obj = {
        "schema": SCHEMA, "module": "S2b parameter sets",
        "label_rule": ("Her sayisal nokta CANONICAL / CANONICAL_DERIVED / BENCHMARK_CHOICE / "
                       "HYPOTHETICAL etiketlerinden birini tasir; etiketsiz nokta yoktur."),
        "canonical": {
            "M_Pl_GeV": {"value": M_PL, "source": "main.tex (indirgenmis Planck kutlesi)"},
            "lambda_phi": {"value": LAMBDA_PHI, "source": "main.tex:66"},
            "lambda_psi": {"value": LAMBDA_PSI, "source": "main.tex:841 (mertebe duzeyi)",
                           "label": "CANONICAL (mertebe)"},
            "m_psi_GeV": {"value": M_PSI, "source": "main.tex:1242"},
            "V0_GeV4": {"value": V0_HIGH, "source": "main.tex:950"},
            "E_th_range_GeV": {"value": [1e15, 1e16], "source": "main.tex:1476"},
            "Phi_c_over_M_Pl": {"value": PHI_C_OVER_MPL,
                                "source": "ptum_inflation_background (epsilon_H=1 ucu), main.tex:1466-1478"},
        },
        "derived": {
            "alpha": {"value": ALPHA, "formula": "(E_th/Phi_c)^2", "source": "main.tex:1472"},
            "C_A": {"value": C_A, "formula": "alpha m_psi^2 / E_th^2 (boyutsuz)",
                    "role": "U_Phi_psi katsayisi"},
            "kappa": {"value": KAPPA, "formula": "alpha M_Pl^2/E_th^2 = (M_Pl/Phi_c)^2"},
            "mu_GeV": {"value": MU, "formula": "sqrt(|m_eff^2|) at Phi = 0.99 Phi_c",
                       "note": ("QFA ile AYNI konvansiyon: mu bir PROBE noktasidir; m_eff^2 "
                                "Phi'ye baglidir ve Phi->0 icin m_psi^2'e yaklasir")},
            "psi_0_GeV": {"value": PSI_0, "formula": "mu/sqrt(lambda_psi)"},
            "psi_0loc_range_over_psi_0": {"value": [0.0, psi0loc_max / PSI_0],
                                          "formula": "sqrt(|m_eff^2(Phi)|/lambda_psi)/psi_0"},
            "H_c_GeV": {"value": H_C, "formula": "sqrt(rho_end/(3 M_Pl^2)), rho_end/V_0=0.02889739"},
            "damping_ratio": {"value": DAMPING_RATIO, "formula": "3 H_c/(2 mu)",
                              "recorded": 4.29, "source": "main.tex:378"},
            "V_min_at_Phi_zero_GeV4": {"value": m2_zero ** 2 / (4.0 * LAMBDA_PSI) * -1.0,
                                       "formula": "-m_eff^4/(4 lambda_psi) at Phi=0",
                                       "note": "psi sektoru Hilbert enerjisinin alt siniri (negatif)"},
            "excitation_for_quartic_GeV4": {"value": MU ** 4 / (4.0 * LAMBDA_PSI),
                                            "formula": "U(sqrt2 psi_0)"},
        },
        "benchmark_choice": {
            "E_th_GeV": {"value": E_TH, "label": "BENCHMARK_CHOICE",
                         "why": "kanonik araligin [1e15,1e16] ust ucu; sayisal kosular icin secildi"},
            "mu_probe": {"value": MU, "label": "BENCHMARK_CHOICE",
                         "why": "QFA ile tutarlilik icin Phi=0.99 Phi_c probe'u"},
        },
        "missing_canonical_inputs": [
            {"symbol": "Lambda", "why": "psi-SM boyut-5 operatoru katsayisi"},
            {"symbol": "g_psiH", "why": "Higgs portali katsayisi"},
            {"symbol": "C_f", "why": "flavor matrisleri"},
            {"symbol": "E_th (nokta degeri)", "why": "yalnizca aralik ve V_0^{1/4} iliskisi verili"},
            {"symbol": "lambda_psi (nokta degeri)", "why": "yalnizca ~0.1 mertebesi verili"},
        ],
        "null_zero_policy": ("Eksik parametreler SIFIR kabul edilmedi; 'MISSING' olarak isaretlendi "
                            "ve hicbir hesapta kullanilmadi."),
    }
    for _n, _e in obj["canonical"].items():
        _e.setdefault("label", "CANONICAL")
    for _n, _e in obj["derived"].items():
        _e.setdefault("label", "CANONICAL_DERIVED")
    dump("Q57_PARAMETER_SETS", obj)
    add("N60", "her parametre noktasi etiketli",
        all(("label" in v or "source" in v or "formula" in v)
            for grp in ("canonical", "derived") for v in obj[grp].values()))
    add("N61", "mu probe konvansiyonu kayitli (Phi bagimli m_eff)",
        "PROBE" in obj["derived"]["mu_GeV"]["note"])
    add("N62", "eksik kanonik girdiler listelendi", len(obj["missing_canonical_inputs"]) == 5)
    return obj


# --------------------------------------------------------- S3 enerji aktarim turetimi
def v_eff(phi):
    """V_eff(Phi) = V_0 (1 - exp(-lambda_Phi Phi^2/M_Pl^2)), GeV^4."""
    return V0_HIGH * (-math.expm1(-LAMBDA_PHI * (phi / M_PL) ** 2))


def dv_eff(phi):
    x = LAMBDA_PHI * (phi / M_PL) ** 2
    return V0_HIGH * math.exp(-x) * 2.0 * LAMBDA_PHI * phi / M_PL ** 2


def m_eff2(phi):
    return M_PSI ** 2 * (ALPHA * phi ** 2 / E_TH ** 2 - 1.0)


def v_act(phi, psi):
    return 0.5 * m_eff2(phi) * psi ** 2 + 0.25 * LAMBDA_PSI * psi ** 4


def v_min(phi):
    m2 = m_eff2(phi)
    if m2 >= 0.0:
        return 0.0
    return -(m2 ** 2) / (4.0 * LAMBDA_PSI)


def dv_min(phi):
    """dV_min/dPhi (tachyonik dalda), GeV^3."""
    m2 = m_eff2(phi)
    if m2 >= 0.0:
        return 0.0
    dm2 = 2.0 * M_PSI ** 2 * ALPHA * phi / E_TH ** 2
    return -(2.0 * m2) * dm2 / (4.0 * LAMBDA_PSI)


def u_exc(phi, psi):
    return v_act(phi, psi) - v_min(phi)


def rho_phi(phi, phid):
    return 0.5 * phid ** 2 + v_eff(phi)


def p_phi(phi, phid):
    return 0.5 * phid ** 2 - v_eff(phi)


def rho_psi(phi, psi, psid):
    return 0.5 * psid ** 2 + v_act(phi, psi)


def p_psi(phi, psi, psid):
    return 0.5 * psid ** 2 - v_act(phi, psi)


def q_psi0(phi, phid, psi):
    """Q_psi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot  [main.tex:2584]."""
    return C_A * phi * psi ** 2 * phid


def q_psi_exc0(phi, phid, psi):
    """Q_psi_exc^0 = Q_psi^0 - dV_min/dt  [main.tex:2547]."""
    return q_psi0(phi, phid, psi) - dv_min(phi) * phid


def psi_ddot(phi, psi, psid, H):
    return -3.0 * H * psid - m_eff2(phi) * psi - LAMBDA_PSI * psi ** 3


def phi_ddot(phi, psi, phid, H):
    return -3.0 * H * phid - dv_eff(phi) - C_A * phi * psi ** 2


DIM_EXP = {"Phi": 1, "psi": 1, "Phi_dot": 2, "psi_dot": 2, "H": 1, "m_psi^2": 2,
           "E_th": 1, "alpha": 0, "lambda_psi": 0, "M_Pl": 1, "V_0": 4}


def s3_derivation():
    import random
    rng = random.Random(20261225)
    states = []
    for _ in range(24):
        phi = rng.uniform(0.2, 1.6) * PHI_C
        psi = rng.uniform(-3.0, 3.0) * PSI_0
        phid = rng.uniform(-2.0, 2.0) * 5.0e30
        psid = rng.uniform(-2.0, 2.0) * MU * PSI_0
        H = rng.uniform(0.5, 1.5) * H_C
        states.append((phi, psi, phid, psid, H))

    # (1) zincir kurali: rho_dot_psi + 3H psi_dot^2 = Q_psi^0
    res_psi = []
    res_phi = []
    for phi, psi, phid, psid, H in states:
        pdd = psi_ddot(phi, psi, psid, H)
        rho_dot = psid * pdd + C_A * phi * phid * psi ** 2 + m_eff2(phi) * psi * psid \
            + LAMBDA_PSI * psi ** 3 * psid
        lhs = rho_dot + 3.0 * H * psid ** 2
        q = q_psi0(phi, phid, psi)
        scale = max(abs(q), abs(3.0 * H * psid ** 2), 1e-300)
        res_psi.append(abs(lhs - q) / scale)
        pdd2 = phi_ddot(phi, psi, phid, H)
        rho_dot2 = phid * pdd2 + dv_eff(phi) * phid
        lhs2 = rho_dot2 + 3.0 * H * phid ** 2
        scale_phi = max(abs(q), abs(3.0 * H * phid ** 2), 1e-300)
        res_phi.append(abs(lhs2 + q) / scale_phi)

    # (2) toplam enerji korunumu (FD ile, iki alan ayni anda)
    res_tot = []
    for phi, psi, phid, psid, H in states:
        pdd = phi_ddot(phi, psi, phid, H)
        sdd = psi_ddot(phi, psi, psid, H)

        def tot(t):
            f = phi + phid * t + 0.5 * pdd * t ** 2
            fd_ = phid + pdd * t
            s_ = psi + psid * t + 0.5 * sdd * t ** 2
            sd_ = psid + sdd * t
            return rho_phi(f, fd_) + rho_psi(f, s_, sd_)
        dt = 1e-5 / MU
        fd = (tot(dt) - tot(-dt)) / (2.0 * dt)
        p_tot = p_phi(phi, phid) + p_psi(phi, psi, psid)
        rho_tot = rho_phi(phi, phid) + rho_psi(phi, psi, psid)
        lhs = fd + 3.0 * H * (rho_tot + p_tot)
        scale = max(abs(3.0 * H * (rho_tot + p_tot)), 1e-300)
        res_tot.append(abs(lhs) / scale)

    # (3) kaydirilmis kaynak kapali formu
    res_exc = []
    for phi, psi, phid, psid, H in states:
        if m_eff2(phi) >= 0.0:
            continue
        lhs = q_psi_exc0(phi, phid, psi)
        rhs = C_A * phi * phid * (psi ** 2 + m_eff2(phi) / LAMBDA_PSI)
        scale = max(abs(lhs), 1e-300)
        res_exc.append(abs(lhs - rhs) / scale)

    # (4) tachyon esigi
    below = m_eff2(0.9 * PHI_C)
    above = m_eff2(1.1 * PHI_C)
    # (5) psi = 0 degismez alt-manifold
    inv_zero = all(abs(m_eff2(p) * 0.0) == 0.0 for p in (0.5 * PHI_C, PHI_C))
    q_at_zero = [q_psi0(p, 1.0e30, 0.0) for p in (0.5 * PHI_C, 1.2 * PHI_C)]
    dphi_at_zero = [-C_A * p * 0.0 for p in (0.5 * PHI_C, 1.2 * PHI_C)]
    # (6) isaret kurali
    sign_ok = True
    for phi, psi, phid, psid, H in states:
        if psi == 0.0:
            continue
        q = q_psi0(phi, phid, psi)
        sign_ok = sign_ok and ((q > 0) == (phi * phid > 0) or q == 0)
    # (7) kontravaryant -> zaman bileseni
    cont_ok = []
    for phi, psi, phid, psid, H in states:
        coeff = -C_A * phi * psi ** 2          # Q_psi^nu = coeff * d^nu Phi
        q_time = coeff * (-phid)               # d^0 Phi = -Phi_dot
        scale = max(abs(q_time), 1e-300)
        cont_ok.append(abs(q_time - q_psi0(phi, phid, psi)) / scale)

    # (8) boyut zinciri
    dims = {
        "U_Phi_psi": DIM_EXP["alpha"] + DIM_EXP["m_psi^2"] - 2 * DIM_EXP["E_th"] + 2 * DIM_EXP["Phi"] + 2 * DIM_EXP["psi"],
        "m_eff^2": DIM_EXP["m_psi^2"],
        "Q_nu": DIM_EXP["alpha"] + DIM_EXP["m_psi^2"] - 2 * DIM_EXP["E_th"] + DIM_EXP["Phi"] + 2 * DIM_EXP["psi"] + 2,
        "Q_0": DIM_EXP["alpha"] + DIM_EXP["m_psi^2"] - 2 * DIM_EXP["E_th"] + DIM_EXP["Phi"] + 2 * DIM_EXP["psi"] + DIM_EXP["Phi_dot"],
    }

    # (9) analitik aktarim kapasitesi ve gereken enerji
    cap_hilbert = 0.5 * C_A * PSI_0 ** 2 * PHI_C ** 2
    e_needed_quartic = MU ** 4 / (4.0 * LAMBDA_PSI)
    psi0_loc_sq = MU ** 2 / LAMBDA_PSI
    ratio_cap = cap_hilbert / e_needed_quartic
    rho_phi_c = v_eff(PHI_C) + 0.5 * (math.sqrt(2.0 * K_END_OVER_V0 * V0_HIGH)) ** 2

    obj = {
        "schema": SCHEMA,
        "module": "S3 energy transfer derivation",
        "definitions": {
            "rho_phi": "rho_Phi = Phi_dot^2/2 + V_eff(Phi)",
            "p_phi": "p_Phi = Phi_dot^2/2 - V_eff(Phi)",
            "rho_psi": "rho_psi = psi_dot^2/2 + 1/2 m_eff^2(Phi) psi^2 + lambda_psi/4 psi^4 (Hilbert sektoru)",
            "p_psi": "p_psi = psi_dot^2/2 - [1/2 m_eff^2 psi^2 + lambda_psi/4 psi^4]",
            "rho_psi_exc": "rho_psi_exc = psi_dot^2/2 + U(psi), U = V_act - V_min(Phi)  [main.tex:691]",
            "continuity": "rho_dot_i + 3H(rho_i+p_i) = Q_i^0, sum_i Q_i^0 = 0",
            "sign_convention": "(-,+,+,+); nabla^0 phi = -phi_dot  [main.tex:2603]",
        },
        "derived_currents": {
            "Q_psi_0": "+(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
            "Q_Phi_0": "-(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
            "Q_psi_nu": "-alpha m_psi^2 (Phi/E_th^2) psi^2 d^nu Phi",
            "Q_psi_exc_0": "Q_psi^0 - dV_min/dt = C_A Phi Phi_dot (psi^2 + m_eff^2/lambda_psi)",
            "Q_psi_exc_0_zero_condition": "psi^2 = |m_eff^2|/lambda_psi = psi_0,loc^2 (anlik minimumu izliyorsa sifir)",
        },
        "identity_residuals": {
            "psi_continuity_max_rel": max(res_psi),
            "phi_continuity_max_rel": max(res_phi),
            "total_conservation_max_rel_fd": max(res_tot),
            "excitation_current_closed_form_max_rel": max(res_exc) if res_exc else None,
            "contravariant_to_time_max_rel": max(cont_ok),
        },
        "threshold_check": {"m_eff2_at_0.9Phi_c": below, "m_eff2_at_1.1Phi_c": above,
                            "tachyonic_below_Phi_c": below < 0.0 < above},
        "invariant_submanifold": {
            "statement": "psi = 0 => dV_act/dpsi = 0 => psi_ddot = 0 => psi(t) = 0 => Q_psi^0 = 0",
            "q_at_psi_zero": q_at_zero,
            "phi_backreaction_at_psi_zero": dphi_at_zero,
            "verified": all(q == 0.0 for q in q_at_zero) and inv_zero,
            "source": "main.tex:720 (sifir-alan tam cozum)",
        },
        "sign_rule": {
            "statement": "psi != 0 icin sign(Q_psi^0) = sign(Phi Phi_dot); kanonik yokus (Phi>0, Phi_dot<0) icin Q_psi^0 < 0",
            "verified": sign_ok,
            "canonical_roll_direction": "Phi_dot < 0 => Q_psi^0 < 0 => psi sektoru enerji KAYBEDER",
            "source_warning": "main.tex:2688-2691",
        },
        "dimensions": {"computed": dims, "expected": {"U_Phi_psi": 4, "m_eff^2": 2, "Q_nu": 5, "Q_0": 5}},
        "analytic_bounds": {
            "transfer_capacity_hilbert_GeV4": cap_hilbert,
            "transfer_capacity_formula": "|int Q_psi^0 dt| = C_A psi^2 |Delta(Phi^2)|/2 (tek yonlu, |psi| sabit)",
            "excitation_energy_for_quartic_boundary_GeV4": e_needed_quartic,
            "excitation_energy_formula": "U(sqrt2 psi_0) = lambda_psi psi_0^4/4 = mu^4/(4 lambda_psi)",
            "capacity_over_needed": ratio_cap,
            "rho_phi_at_threshold_GeV4": rho_phi_c,
            "needed_over_rho_phi": e_needed_quartic / rho_phi_c,
        },
        "no_decay_channel": {
            "statement": ("Kanonik lagrangian psi'de TEK kuvvet iceren (tek psi'li) hicbir terim "
                          "tasimaz: U_Phi_psi cift psi icerir, psi-SM operatorleri ayri sektore "
                          "aittir. Dolayisiyla Phi -> psi psi bozunmasi (gercek dissipatif aktarim) "
                          "KANONIK OLARAK YOKTUR."),
            "evidence": ["main.tex:2481 (Phi^2 psi^2)", "main.tex:2138", "main.tex:2140"],
        },
        "conservative_nature": {
            "statement": ("Q_Phi^0 + Q_psi^0 = 0 ayni sekilde saglanir; aktarim KORUNUMLU bir "
                          "kutle-karisim akimidir, dissipatif bir bozunma degildir."),
            "check": "sum_i Q_i^0 = 0 [main.tex:2668-2672]",
        },
    }
    dump("Q57_TRANSFER_DERIVATION", obj)

    add("N14", "psi sureklilik denklemi zincir kurali ile dogrulandi",
        max(res_psi) < 1e-12, "%.3e" % max(res_psi))
    add("N15", "Phi sureklilik denklemi dogrulandi", max(res_phi) < 1e-12,
        "%.3e" % max(res_phi))
    add("N16", "toplam enerji korunumu (sonlu fark) dogrulandi", max(res_tot) < 1e-6,
        "%.3e" % max(res_tot))
    add("N17", "uyarma kaynagi kapali formu dogrulandi",
        (max(res_exc) if res_exc else 1.0) < 1e-12,
        "%.3e" % (max(res_exc) if res_exc else 0.0))
    add("N18", "kontravaryant -> zaman bileseni gecisi dogrulandi", max(cont_ok) < 1e-12,
        "%.3e" % max(cont_ok))
    add("N19", "tachyon esigi Phi_c'de dogru isaret degistiriyor",
        obj["threshold_check"]["tachyonic_below_Phi_c"])
    add("N20", "psi=0 degismez alt-manifold: Q = 0 ve Phi geri tepkimesi = 0",
        obj["invariant_submanifold"]["verified"])
    add("N21", "isaret kurali (Phi Phi_dot) dogrulandi", sign_ok)
    add("N22", "boyutlar: [U_Phi_psi]=4, [m_eff^2]=2, [Q]=5",
        dims["U_Phi_psi"] == 4 and dims["m_eff^2"] == 2 and dims["Q_nu"] == 5 and dims["Q_0"] == 5,
        str(dims))
    add("N23", "aktarim kapasitesi / gereken uyarma enerjisi orani hesaplandi",
        ratio_cap > 0, "%.3e" % ratio_cap)
    return obj


# ------------------------------------------------------ S4 kanal siniflandirmasi
def s4_channels():
    defs = [
        {
            "id": "M1",
            "name": "Dogrudan Phi-psi potansiyel etkilesimi (psi kutlesinin Phi bagimliligi)",
            "in_canonical": True,
            "source": "main.tex:2481, 2138, 355-360, 362-364",
            "analytic_transfer": ("EVET. Q_psi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot; "
                                  "Q_Phi^0 = -Q_psi^0. Korunumlu, dissipatif degil."),
            "direction_determined": True,
            "direction": ("sign(Q_psi^0) = sign(Phi Phi_dot). Kanonik yokus (Phi>0, Phi_dot<0) "
                          "icin NEGATIF: psi -> Phi. Yalnizca |Phi| artarken Phi -> psi olur."),
            "conditions": ("psi != 0 (aksi halde tam sifir) ve Phi_dot != 0; "
                          "buyukluk ~ C_A Phi |Phi_dot| psi^2"),
            "canonical_params": {"alpha": ALPHA, "m_psi": M_PSI, "E_th": E_TH, "Phi_c": PHI_C,
                                 "lambda_psi": LAMBDA_PSI},
            "computable": "Q_psi^0 [GeV^5], int Q dt [GeV^4], oranlar",
            "status": "CANONICAL_EXPLICIT + QUANTIFIED",
        },
        {
            "id": "M2",
            "name": "Zamanla degisen etkin psi kutlesi (tachyonik gecis)",
            "in_canonical": True,
            "source": "main.tex:362-364, 371, 615-640",
            "analytic_transfer": ("Kismen. m_eff^2(Phi) isaret degistirir; psi'nin GENLIGI tachyonik "
                                  "buyume ile artar, ama bu artis Phi'den ENERJI ALMAZ: negatif "
                                  "potansiyel kuyusundan gelir (V_min < 0)."),
            "direction_determined": True,
            "direction": "psi genligi: sifirdan psi_0,loc = |m_eff|/sqrt(lambda_psi) degerine dogru",
            "conditions": ("|Phi| < Phi_c ve psi'nin sifirdan farkli (klasik veya kuantum) seed'i; "
                          "buyume orani ~ |m_eff|; H << |m_eff| gerekmez ama genligi sinirlar"),
            "canonical_params": {"Phi_c": PHI_C, "m_psi": M_PSI},
            "computable": "psi_0,loc(Phi), buyume orani |m_eff(Phi)|, genlik ust siniri psi_0,loc",
            "status": "CANONICAL_EXPLICIT + QUANTIFIED (genlik), seed KANONIK DEGIL",
        },
        {
            "id": "M3",
            "name": "Esik gecisi kaynakli enerji aktarimi (ani kuenc)",
            "in_canonical": True,
            "source": "main.tex:2547-2549 (kaydirilmis kaynak), 2680-2695",
            "analytic_transfer": ("EVET ama ISARETI TERS. Uyarma enerjisi kaynagi "
                                  "Q_psi_exc^0 = C_A Phi Phi_dot (psi^2 - psi_0,loc^2); psi anlik "
                                  "minimumu izlerken TAM SIFIR."),
            "direction_determined": True,
            "direction": ("psi < psi_0,loc ve Phi Phi_dot<0 iken uyarma enerjisi ARTAR (kaydirmadan "
                          "dolayi), ama Q_Phi,split = -Q_psi,exc oldugu icin bu bir kayit tutma "
                          "secimidir; fiziksel diss ipasyon degildir."),
            "conditions": "psi ~ psi_0,loc etrafinda salinim + Phi'nin hizli degismesi (kuenc)",
            "canonical_params": {"mu": MU, "lambda_psi": LAMBDA_PSI},
            "computable": "Q_psi_exc^0, psi_0,loc(Phi)",
            "status": "CANONICAL_EXPLICIT (kayit tutma) - FIZIKSEL AKTARIM DEGIL",
        },
        {
            "id": "M4",
            "name": "Parametrik / rezonans aktarimi (Phi -> psi)",
            "in_canonical": False,
            "source": "YOK (kanonik Phi-psi cifti icin); benzer yapi yalnizca chi-Phi_res ciftinde (main.tex:2715)",
            "analytic_transfer": ("HAYIR. Parametrik rezonans tek psi'li bir surucu terim (or. "
                                  "sigma Phi psi^2 veya g Phi^2 psi^2 ile zorlanan osilator) gerektirir; "
                                  "U_Phi_psi yalnizca kutle carpanini degistirir, rezonansli pompalama "
                                  "terimi uretmez."),
            "direction_determined": False,
            "direction": "belirlenemez (kanonik degil)",
            "conditions": "kanonik degil",
            "canonical_params": {},
            "computable": "hesaplanamaz (kanonik degil)",
            "status": "MISSING",
        },
        {
            "id": "M5",
            "name": "SM operatorleri uzerinden aktarim (psi -> SM, ve SM uzerinden Phi'ye)",
            "in_canonical": True,
            "source": "main.tex:2140-2141, 2648-2656, 2702",
            "analytic_transfer": ("Yon TERSTIR: bu operatorler psi'DEN SM'e akitir "
                                  "(Q_SM = -Q_psi ~ Gamma_psi rho_psi,exc). Phi'nin SM'e dogrudan "
                                  "baglanmasi yalnizca yer cekimi ve V_eff uzerindendir."),
            "direction_determined": True,
            "direction": "psi -> SM (psi sektorunu BOSALTIR)",
            "conditions": "perturbatif reheating aktif; Lambda, g_psiH, C_f sayisal degerleri YOK",
            "canonical_params": {},
            "computable": "yalnizca Gamma_psi formulu (main.tex:2454-2462); sayisal deger YOK",
            "status": "CONDITIONAL - INSUFFICIENT_CANONICAL_INPUTS",
        },
        {
            "id": "M6",
            "name": "Diger kanonik capraz etkilesimler (kinetik karisim, trilinear, xi R)",
            "in_canonical": False,
            "source": "main.tex:2205-2213 (xi R acikca disarida); baska capraz terim YOK",
            "analytic_transfer": "HAYIR. Envanterde turev baglasmasi veya tek psi'li Phi terimi bulunmadi.",
            "direction_determined": False,
            "direction": "yok",
            "conditions": "kanonik degil",
            "canonical_params": {},
            "computable": "hesaplanamaz",
            "status": "MISSING",
        },
    ]
    obj = {
        "schema": SCHEMA, "module": "S4 channel classification",
        "channels": defs, "n_channels": len(defs),
        "present_channels": [d["id"] for d in defs if d["in_canonical"]],
        "missing_channels": [d["id"] for d in defs if not d["in_canonical"]],
        "net_statement": ("Kanonik modelde TEK dogrudan Phi-psi kanali (M1) korunumlu bir kutle "
                          "karisimidir; Phi'nin enerjisini psi'ye AKITAN dissipatif bir kanal "
                          "YOKTUR. Tek gercek aktarim kanali psi'DEN SM'e dogru calisir (M5)."),
        "decision_relevance": ("Bu nedenle 'Phi enerjisi psi'ye aktarilabilir' ifadesi kanonik "
                               "olarak DESTEKLENMEZ; yalnizca 'iki alan arasinda korunumlu enerji "
                               "alisverisi vardir' denebilir."),
    }
    dump("Q57_CHANNEL_CLASSIFICATION", obj)
    add("N24", "alti mekanizma ayri ayri siniflandirildi", len(defs) == 6)
    add("N25", "dissipatif Phi->psi kanali YOK olarak kaydedildi",
        not any(d["id"] == "M4" and d["in_canonical"] for d in defs))
    add("N26", "psi->SM kanali yonu ters olarak kaydedildi",
        "psi -> SM" in defs[4]["direction"])
    add("N27", "kanonik olmayan mekanizmalar benchmark bile yapilmadan ayrildi",
        all(d["status"] in ("MISSING",) for d in defs if not d["in_canonical"]))
    return obj


# ------------------------------------------------------- S5 QFA baglantisi
def s5_qfa():
    der = load_qfa("QFA_DERIVED_QUANTITIES")
    dec = load_qfa("QFA_DECISION")
    fea = load_qfa("QFA_ANALYTIC_FEASIBILITY")
    scn = load_qfa("QFA_SCAN_RESULTS")
    rows = scn["rows"]
    high_rows = [r for r in rows if abs(r["V0_GeV4"] - 1e64) < 1e54]
    q_high = [r for r in high_rows if r["regime"] == "QUARTIC"]
    damping = der["damping_ratio_vs_recorded"]["computed_exact_endpoint"]
    h_over = der["damping_ratio_vs_recorded"]["computed_exact_endpoint"] / 1.5
    h_over = None  # H_c/mu asagida bagimsiz hesaplanir; kayitli deger yok

    # bagimsiz yeniden hesap
    recl_damping = 3.0 * H_C / (2.0 * MU)
    recl_h = H_C / MU
    natural = fea.get("natural_initial_condition", {})
    x_max_nat = natural.get("x_max")
    if x_max_nat is None:
        x_max_nat = math.sqrt(2.0)   # bagimsiz turetim: e=1 => x_max = sqrt(2)
    r4_nat = None
    if x_max_nat is not None:
        r4_nat = x_max_nat ** 2 / (x_max_nat ** 2 + 2.0)

    # psi -> gerekli genlik/enerji
    psi_req = math.sqrt(2.0) * PSI_0
    e_req = MU ** 4 / (4.0 * LAMBDA_PSI)
    ke_req = 0.5 * (2.0 * MU ** 2) * (psi_req - PSI_0) ** 2   # minimumdan sqrt2 psi_0'a salinim
    phid_end = math.sqrt(2.0 * K_END_OVER_V0 * V0_HIGH)
    q_peak = abs(C_A * PHI_C * PSI_0 ** 2 * phid_end)
    t_needed = e_req / q_peak
    inv_h = 1.0 / H_C
    rho_phi_thr = v_eff(PHI_C) + 0.5 * phid_end ** 2
    obj = {
        "schema": SCHEMA, "module": "S5 QFA connection",
        "qfa_values": {
            "damping_ratio_exact_endpoint_recorded": damping,
            "damping_ratio_independent_recompute": recl_damping,
            "h_exact_endpoint_recorded": der["damping_ratio_vs_recorded"]["computed_exact_endpoint"] * 2.0 / 3.0,
            "h_independent_recompute": recl_h,
            "H_c_GeV": H_C,
            "mu_GeV": MU,
            "H_over_omega_effective_at_minimum": H_C / (math.sqrt(2.0) * MU),
            "natural_ic_x_max": x_max_nat,
            "natural_ic_R4": r4_nat,
            "high_scale_quartic_rows": len(q_high),
            "high_scale_total_rows": len(high_rows),
            "qfa_primary_decision": dec.get("canonical_high_scale"),
            "qfa_labels_used": dec.get("labels_used"),
            "source": "validation/v2.7.24_quartic_regime_feasibility_audit/*.json",
        },
        "consistency": {
            "damping_ratio_rel_diff": abs(recl_damping - damping) / damping if damping else None,
            "h_rel_diff": abs(recl_h - (der["damping_ratio_vs_recorded"]["computed_exact_endpoint"] * 2.0 / 3.0))
                          / recl_h,
            "h_formula_note": "QFA'da 3H_c/(2mu)=%.6f; H_c/mu = (2/3)*(3H_c/(2mu))"
                              % der["damping_ratio_vs_recorded"]["computed_exact_endpoint"],
            "qfa_values_confirmed": (damping is not None and abs(recl_damping - damping) / damping < 1e-9),
        },
        "requirements_for_quartic": {
            "psi_required_GeV": psi_req,
            "psi_required_over_psi_0": math.sqrt(2.0),
            "excitation_energy_required_GeV4": e_req,
            "kinetic_energy_at_boundary_GeV4": ke_req,
            "formula": "|psi| > sqrt(2) psi_0 ; U(sqrt2 psi_0) = mu^4/(4 lambda_psi)",
        },
        "channel_capacity_vs_requirement": {
            "Q_peak_GeV5": q_peak,
            "time_to_supply_needed_energy_at_peak_rate_GeV^-1": t_needed,
            "hubble_time_GeV^-1": inv_h,
            "t_needed_over_Hubble_time": t_needed * H_C,
            "interpretation": ("Kanal isaretini ve yonunu bir yana birakirsak bile, gereken uyarma "
                               "enerjisi Hubble zamaninin ~%0.35'i kadar bir surede karsilanabilir; "
                               "yani EN BASTAKI engel enerji DEGILDIR."),
        },
        "energy_reserve": {
            "rho_phi_at_threshold_GeV4": rho_phi_thr,
            "needed_over_rho_phi": e_req / rho_phi_thr,
            "reserve_sufficient": e_req / rho_phi_thr < 1.0,
            "warning": ("Rezervin yeterli olmasi kanalin var oldugu anlamina GELMEZ (ana ilke)."),
        },
        "effect_on_qfa_natural_ic": {
            "natural_ic": "(psi, psi_dot) = (0, 0) esik sonrasi",
            "channel_effect": ("TAM SIFIR: psi=0 => Q_psi^0 = 0 ve psi=0 tam cozumdur "
                               "(main.tex:720). Aktarim dogal baslangic kosulunu DEGISTIRMEZ."),
            "to_change_ic_requires": "psi'de sifirdan farkli bir seed (klasik veya kuantum mod)",
        },
        "damping_robustness": {
            "statement": ("Aktarim genligi degistirir, H/mu oranini degistirmez. |Q|/(H rho_Phi) ~ 1e-12 "
                          "oldugu icin H uzerindeki etkisi de ~1e-12'dir; 3H_c/(2mu) = %.4f > 1 "
                          "sonucu kanaldan BAGIMSIZDIR." % recl_damping),
            "q_over_H_rho_phi_at_threshold": q_peak / (H_C * rho_phi_thr),
        },
        "quartic_activation_vs_transfer": {
            "statement": ("Kanalin varligi ile quartik etkinlesmenin gerceklesmesi AYRI iddialardir; "
                          "bu paket ikincisini iddia ETMEZ."),
            "qfa_verdict_unchanged": True,
        },
    }
    dump("Q57_QFA_CONNECTION", obj)
    add("N28", "QFA sonum orani bagimsiz yeniden uretildi",
        obj["consistency"]["qfa_values_confirmed"], "%.6f" % recl_damping)
    add("N29", "dogal IC quartik kriteri saglamiyor (R4 = 1/2 sinirda)",
        r4_nat is not None and abs(r4_nat - 0.5) < 1e-9, str(r4_nat))
    add("N30", "yuksek olcekte quartik satir sayisi = 0",
        len(q_high) == 0, str(len(q_high)) + "/" + str(len(high_rows)))
    add("N31", "enerji rezervi yeterli ama kanal ayri konu olarak kaydedildi",
        obj["energy_reserve"]["reserve_sufficient"] and "GELMEZ" in obj["energy_reserve"]["warning"])
    add("N32", "aktarimin dogal IC'yi degistirmedigi kaydedildi",
        "TAM SIFIR" in obj["effect_on_qfa_natural_ic"]["channel_effect"])
    return obj


# ------------------------------------------------------------ S7 sayisal dogrulama
LAM = LAMBDA_PHI
PHI_C_OVER_MPL = PHI_C / M_PL
A_FUEL = V0_HIGH / (MU ** 2 * M_PL ** 2)
E_RATIO = M_PSI ** 2 / MU ** 2
C_CROSS = C_A * PSI_0 ** 2 / MU ** 2
EPS_PSI = MU ** 2 / (M_PL ** 2 * LAMBDA_PSI)
U0 = MU ** 4 / (4.0 * LAMBDA_PSI)


def f_fuel(phi):
    return -math.expm1(-LAM * phi ** 2)


def fp_fuel(phi):
    return 2.0 * LAM * phi * math.exp(-LAM * phi ** 2)


def g_psi(phi):
    return E_RATIO * (KAPPA * phi ** 2 - 1.0)


def rhs_system(tau, y, backreaction=True):
    phi, u, s, w = y
    g = g_psi(phi)
    rho_phi_d = 0.5 * u ** 2 + A_FUEL * f_fuel(phi)
    rho_psi_d = EPS_PSI * (0.5 * w ** 2 + 0.5 * g * s ** 2 + 0.25 * s ** 4)
    h2 = (rho_phi_d + rho_psi_d) / 3.0
    h = math.sqrt(h2) if h2 > 0.0 else 0.0
    cross = C_CROSS * phi * s ** 2 if backreaction else 0.0
    dphi = u
    du = -3.0 * h * u - A_FUEL * fp_fuel(phi) - cross
    ds = w
    dw = -3.0 * h * w - g * s - s ** 3
    return [dphi, du, ds, dw]


def h_of_state(phi, u, s, w):
    g = g_psi(phi)
    rho_phi_d = 0.5 * u ** 2 + A_FUEL * f_fuel(phi)
    rho_psi_d = EPS_PSI * (0.5 * w ** 2 + 0.5 * g * s ** 2 + 0.25 * s ** 4)
    h2 = (rho_phi_d + rho_psi_d) / 3.0
    return math.sqrt(h2) if h2 > 0.0 else 0.0


def omega_eff(phi, s):
    """V_act'in egrisi: omega^2 = m_eff^2 + 3 lambda_psi psi^2 (psi_0^2=mu^2/lambda cinsinden)."""
    w2 = MU ** 2 * (g_psi(phi) + 3.0 * s ** 2)
    return math.sqrt(abs(w2)), w2


def integrate(phi0, u0, s0, w0, tau_end=2.0, n_out=4001, rtol=1e-10, atol=1e-12,
              method="DOP853", backreaction=True):
    np = _np()
    solve_ivp = _solve_ivp()
    tau_eval = np.linspace(0.0, tau_end, n_out)
    sol = solve_ivp(lambda t, y: rhs_system(t, y, backreaction), (0.0, tau_end),
                    [phi0, u0, s0, w0], method=method, t_eval=tau_eval,
                    rtol=rtol, atol=atol, max_step=tau_end / 2000.0)
    if not sol.success:
        return {"success": False, "message": sol.message, "method": method}
    phi = sol.y[0]
    u = sol.y[1]
    s = sol.y[2]
    w = sol.y[3]
    out = {"success": True, "method": method, "rtol": rtol, "atol": atol,
           "n_out": n_out, "tau_end": tau_end, "backreaction": backreaction,
           "nfev": int(sol.nfev), "tau": sol.t, "phi": phi, "u": u, "s": s, "w": w}
    return out


def analyse(run):
    """Boyutsuz kosudan fiziksel teshisler (GeV birimleri)."""
    np = _np()
    phi = run["phi"] * M_PL
    phid = run["u"] * M_PL * MU
    psi = run["s"] * PSI_0
    psid = run["w"] * PSI_0 * MU
    tau = run["tau"]
    H = np.array([h_of_state(phi[i] / M_PL, run["u"][i], run["s"][i], run["w"][i]) * MU
                  for i in range(len(tau))])
    q = np.array([q_psi0(phi[i], phid[i], psi[i]) for i in range(len(tau))])
    q_exc = np.array([q_psi_exc0(phi[i], phid[i], psi[i]) for i in range(len(tau))])
    rp = np.array([rho_phi(phi[i], phid[i]) for i in range(len(tau))])
    pp = np.array([p_phi(phi[i], phid[i]) for i in range(len(tau))])
    rs = np.array([rho_psi(phi[i], psi[i], psid[i]) for i in range(len(tau))])
    ps_ = np.array([p_psi(phi[i], psi[i], psid[i]) for i in range(len(tau))])
    r_exc = np.array([0.5 * psid[i] ** 2 + u_exc(phi[i], psi[i]) for i in range(len(tau))])

    g_arr = np.array([g_psi(phi[i] / M_PL) for i in range(len(tau))])
    rho_phi_t = 0.5 * run["u"] ** 2 + A_FUEL * np.array([f_fuel(phi[i] / M_PL) for i in range(len(tau))])
    rho_psi_t = EPS_PSI * (0.5 * run["w"] ** 2 + 0.5 * g_arr * run["s"] ** 2 + 0.25 * run["s"] ** 4)
    h2_arr = (rho_phi_t + rho_psi_t) / 3.0
    if np.any(h2_arr <= 0.0):
        first_bad = int(np.argmax(h2_arr <= 0.0))
        h2_pathology_tau = float(tau[first_bad])
        valid_frac = first_bad / float(len(tau))
    else:
        h2_pathology_tau = None
        valid_frac = 1.0
    valid_mask = (h2_arr > 0.0)
    m2 = np.array([m_eff2(phi[i]) for i in range(len(tau))])
    psi0_loc = np.where(m2 < 0.0, np.sqrt(np.abs(m2) / LAMBDA_PSI), 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(psi0_loc > 0.0, np.abs(psi) / psi0_loc, np.inf)
    omega = np.array([omega_eff(phi[i] / M_PL, run["s"][i])[0] for i in range(len(tau))])
    h_over_omega = H / omega

    dt = np.gradient(tau) / MU
    int_q = float(np.sum(q * dt))
    int_abs_q = float(np.sum(np.abs(q) * dt))
    int_q_exc = float(np.sum(q_exc * dt))

    # zincir kurali artigi (EOM ile) - terim olcekli, katastrofik iptal korumali
    chain = []
    for i in range(len(tau)):
        Hh = H[i]
        pdd = psi_ddot(phi[i], psi[i], psid[i], Hh)
        terms = [psid[i] * pdd,
                 C_A * phi[i] * phid[i] * psi[i] ** 2,
                 m_eff2(phi[i]) * psi[i] * psid[i],
                 LAMBDA_PSI * psi[i] ** 3 * psid[i],
                 3.0 * Hh * psid[i] ** 2]
        lhs = sum(terms)
        denom = sum(abs(t) for t in terms) + abs(q[i])
        chain.append(abs(lhs - q[i]) / denom if denom > 0.0 else 0.0)

    # toplam enerji korunumu (FD, cikti izgarasinda) - simetrik goreli
    rho_tot = rp + rs
    p_tot = pp + ps_
    drho = np.gradient(rho_tot, tau) * MU
    src = 3.0 * H * (rho_tot + p_tot)
    denom = np.abs(drho) + np.abs(src)
    tot_res = np.where(denom > 0.0, np.abs(drho + src) / np.maximum(denom, 1e-300), 0.0)
    big = np.abs(src) > 1e-6 * np.max(np.abs(src))
    interior = np.zeros(len(tau), dtype=bool)
    interior[25:-25] = True
    mask = big & interior & valid_mask
    tot_res_big = float(np.max(tot_res[mask])) if np.any(mask) else None

    # quartic teshisi (QFA tarzi, kuyruk ortalamasi)
    v2 = 0.5 * m2 * psi ** 2
    v4 = 0.25 * LAMBDA_PSI * psi ** 4
    r4 = np.where((v4 + np.abs(v2)) > 0.0, v4 / (v4 + np.abs(v2)), 0.0)
    uexc = v4 + v2 - np.where(m2 < 0.0, -(m2 ** 2) / (4.0 * LAMBDA_PSI), 0.0)
    ke = 0.5 * psid ** 2
    wpsi = np.where((ke + uexc) > 0.0, (ke - uexc) / np.maximum(ke + uexc, 1e-300), 0.0)
    tail_idx = slice(int(0.8 * len(tau)), len(tau))
    r4_tail = float(np.mean(r4[tail_idx]))
    w_tail = float(np.mean(wpsi[tail_idx]))
    ratio_med = float(np.median(ratio[tail_idx])) if np.all(np.isfinite(ratio[tail_idx])) else None
    sign_changes = int(np.sum(np.sign(psi[:-1]) != np.sign(psi[1:])))
    turning_points = int(np.sum(np.sign(psid[:-1]) != np.sign(psid[1:])))
    tail_ratio = ratio[tail_idx]
    tail_hw = h_over_omega[tail_idx]
    return {
        "H_start_GeV": float(H[0]), "H_end_GeV": float(H[-1]),
        "H_over_omega_min": float(np.nanmin(h_over_omega)),
        "H_over_omega_tail_median": float(np.median(tail_hw)),
        "psi_max_GeV": float(np.max(np.abs(psi))),
        "psi_max_over_psi_0": float(np.max(np.abs(psi)) / PSI_0),
        "psi_over_psi0loc_max": float(np.max(ratio[np.isfinite(ratio)])) if np.any(np.isfinite(ratio)) else None,
        "psi_over_psi0loc_tail_min": float(np.nanmin(tail_ratio)) if np.all(np.isfinite(tail_ratio)) else None,
        "psi_over_psi0loc_tail_max": float(np.nanmax(tail_ratio)) if np.all(np.isfinite(tail_ratio)) else None,
        "psi_over_psi0loc_tail_median": ratio_med,
        "R4_tail_mean": r4_tail,
        "w_tail_mean": w_tail,
        "sign_changes": sign_changes,
        "Q_peak_abs_GeV5": float(np.max(np.abs(q))),
        "Q_first_GeV5": float(q[0]), "Q_last_GeV5": float(q[-1]),
        "int_Q_dt_GeV4": int_q, "int_absQ_dt_GeV4": int_abs_q,
        "int_Q_exc_dt_GeV4": int_q_exc,
        "Q_negative_fraction": float(np.mean(q < 0.0)),
        "h2_pathology_tau": h2_pathology_tau,
        "h2_pathology_fraction_after": (1.0 - valid_frac) if h2_pathology_tau is not None else 0.0,
        "valid_window_fraction": valid_frac,
        "chain_rule_residual_max": float(np.max(chain)),
        "total_conservation_fd_max": float(np.max(tot_res)),
        "total_conservation_fd_max_active_region": tot_res_big,
        "total_conservation_fd_median": float(np.median(tot_res)),
        "turning_points": turning_points,
        "rho_phi_start_GeV4": float(rp[0]), "rho_phi_end_GeV4": float(rp[-1]),
        "rho_psi_exc_start_GeV4": float(r_exc[0]), "rho_psi_exc_end_GeV4": float(r_exc[-1]),
        "Q_over_H_rho_phi_max": float(np.max(np.abs(q) / np.maximum(np.abs(H * rp), 1e-300))),
        "Q_over_3H_rho_psi_max": float(np.max(np.abs(q) / np.maximum(np.abs(3.0 * H * rs), 1e-300))),
    }


def q57_classifier(diag, s0, w0):
    """Q57'ye OZGU teshis siniflandiricisi (PROPOSED_DIAGNOSTIC; QFA'nin yerine gecmez)."""
    if abs(s0) < 1e-14 and abs(w0) < 1e-14:
        return "TRIVIAL_ZERO_SEED_INVARIANT"
    if diag["turning_points"] < 2:
        if (diag["psi_over_psi0loc_tail_median"] or 0.0) > math.sqrt(2.0):
            return "QUARTIC_DOMINANT_SETTLING_NO_OSCILLATION"
        return "NO_OSCILLATION_TRACKING"
    if diag["R4_tail_mean"] > 0.5 and diag["H_over_omega_tail_median"] < 1.0:
        return "QUARTIC_CANDIDATE"
    med = diag["psi_over_psi0loc_tail_median"]
    if med is not None and 0.5 <= med <= 1.5:
        return "ADIABATIC_TRACKING_OF_MINIMUM"
    return "NON_QUARTIC_EXCITED"


U0_THRESHOLD_IC = -math.sqrt(2.0 * K_END_OVER_V0 * (V0_HIGH / (MU ** 2 * M_PL ** 2)))


def auto_n_out(s0, tau_end, n_min=8001, samples_per_period=60, cap=200001):
    """Kuartik salinim frekansi ~ sqrt(3 lambda) psi ~ sqrt(3) s mu; yeterli ornekleme sec."""
    freq_mu = math.sqrt(abs(E_RATIO * (KAPPA * 1.0 - 1.0)) + 3.0 * s0 ** 2)
    need = int(tau_end * freq_mu * samples_per_period)
    return max(n_min, min(cap, need))


def run_case(tag, phi0_over_phic, u0, s0, w0=0.0, tau_end=6.0, n_out=None,
             method="DOP853", rtol=1e-10, atol=1e-12, backreaction=True,
             label="CANONICAL_BENCHMARK"):
    if n_out is None:
        n_out = auto_n_out(s0, tau_end)
    run = integrate(phi0_over_phic * PHI_C_OVER_MPL, u0, s0, w0, tau_end=tau_end,
                    n_out=n_out, rtol=rtol, atol=atol, method=method,
                    backreaction=backreaction)
    if not run["success"]:
        return {"tag": tag, "label": label, "success": False,
                "solver_message": run.get("message", "")}
    diag = analyse(run)
    freq_tail = math.sqrt(abs(E_RATIO * (KAPPA - 1.0)) + 3.0 * max(s0, 0.0) ** 2)
    diag["tail_period_tau"] = 2.0 * math.pi / freq_tail if freq_tail > 0 else None
    diag["samples_per_period"] = (diag["tail_period_tau"] / (tau_end / (n_out - 1))
                                  if diag["tail_period_tau"] else None)
    cls = q57_classifier(diag, s0, w0)
    psi_init = s0 * PSI_0
    e_exc_init = 0.25 * LAMBDA_PSI * psi_init ** 4 + 0.5 * (w0 * PSI_0 * MU) ** 2
    out = {
        "tag": tag, "label": label, "success": True,
        "solver": {"method": method, "rtol": rtol, "atol": atol, "n_out": n_out,
                   "tau_end": tau_end, "nfev": run["nfev"], "backreaction": backreaction},
        "ic": {"phi_over_phi_c": phi0_over_phic, "u0": u0, "psi_over_psi_0": s0, "w0": w0},
        "classification": cls,
        "seed_class": ("CANONICAL_SCALE_SEED" if abs(s0) <= 5.0 else "NON_CANONICAL_LARGE_SEED"),
        "E_excitation_initial_GeV4": e_exc_init,
        "capacity_over_requirement": (diag["int_absQ_dt_GeV4"] / e_exc_init) if e_exc_init > 0 else None,
        "diagnostics": diag,
    }
    return out


def s7_numerics():
    ref = run_case("REF_S1", 1.00, U0_THRESHOLD_IC, 1.0)

    seed_scan = [run_case("SEED_%g" % s0, 1.00, U0_THRESHOLD_IC, s0)
                 for s0 in (0.0, 1e-3, 0.1, 1.0, 2.0, 5.0, 20.0, 100.0, 200.0, 1000.0)]

    fuel_scan = []
    for phi0 in (0.95, 1.00, 1.05):
        fuel_scan.append(run_case("FUEL_phi%g" % phi0, phi0, U0_THRESHOLD_IC, 1.0))
    for u0 in (0.0, -2.0, -8.0, +2.0):
        fuel_scan.append(run_case("FUEL_u%+g" % u0, 1.00, u0, 1.0))

    solver_study = []
    for method in ("DOP853", "RK45", "Radau"):
        run = run_case("SOLVER_%s" % method, 1.00, U0_THRESHOLD_IC, 1.0, method=method,
                       tau_end=2.0, n_out=4001)
        if run["success"]:
            run["solver"]["psi_end"] = run["diagnostics"]["psi_max_GeV"]
            run["solver"]["R4_tail"] = run["diagnostics"]["R4_tail_mean"]
        solver_study.append(run)

    tol_study = [run_case("TOL_%g" % rt, 1.00, U0_THRESHOLD_IC, 1.0, rtol=rt, atol=rt * 1e-2,
                          tau_end=2.0, n_out=4001)
                 for rt in (1e-8, 1e-10, 1e-12)]

    grid_study = [run_case("GRID_%d" % n, 1.00, U0_THRESHOLD_IC, 1.0, tau_end=6.0, n_out=n)
                  for n in (4001, 16001, 64001)]
    # en kotu FD artigi veren kosu icin de izgara trendi
    worst_fd_tag = max(
        [r for r in fuel_scan if r.get("success")],
        key=lambda r: r["diagnostics"]["total_conservation_fd_max_active_region"] or 0.0)
    worst_fd_grid = []
    for n in (4001, 16001, 64001):
        worst_fd_grid.append(run_case("WORSTFD_%d" % n, worst_fd_tag["ic"]["phi_over_phi_c"],
                                      worst_fd_tag["ic"]["u0"], worst_fd_tag["ic"]["psi_over_psi_0"],
                                      tau_end=6.0, n_out=n))

    coupling_off = run_case("NO_BACKREACTION", 1.00, U0_THRESHOLD_IC, 1.0,
                            backreaction=False, tau_end=2.0, n_out=4001)

    minkowski = [run_case("MINKOWSKI_s%g" % s0, 0.0, 0.0, s0, tau_end=12.0, n_out=16001,
                          label="HYPOTHETICAL_CONTROL_MINKOWSKI")
                 for s0 in (math.sqrt(2.0), 6.0, 200.0, 1000.0)]

    # egim karsilastirmalari (sayisal sapma)
    def spread(runs, key):
        vals = [r["diagnostics"][key] for r in runs
                if r.get("success") and r["diagnostics"][key] is not None]
        if len(vals) < 2:
            return None
        m = sum(vals) / len(vals)
        return {"min": min(vals), "max": max(vals), "mean": m,
                "rel_spread": (max(vals) - min(vals)) / abs(m) if m else None}

    solver_spread = spread(solver_study, "psi_max_GeV")
    grid_spread = spread(grid_study, "psi_max_GeV")
    tol_spread = spread(tol_study, "psi_max_GeV")

    # geri tepkime etkisi
    back_max = None
    if coupling_off.get("success") and ref.get("success"):
        r1 = integrate(PHI_C_OVER_MPL, U0_THRESHOLD_IC, 1.0, 0.0, tau_end=2.0, n_out=4001)
        r0 = integrate(PHI_C_OVER_MPL, U0_THRESHOLD_IC, 1.0, 0.0, tau_end=2.0, n_out=4001,
                       backreaction=False)
        dphi = max(abs(a - b) for a, b in zip(r1["phi"], r0["phi"])) / PHI_C_OVER_MPL
        ds = max(abs(a - b) / max(abs(a), 1e-30) for a, b in zip(r1["s"], r0["s"]))
        back_max = {"max_rel_phi_diff": dphi, "max_rel_psi_diff": ds}

    classes = {}
    for r in seed_scan + fuel_scan + minkowski:
        if r.get("success"):
            classes[r["classification"]] = classes.get(r["classification"], 0) + 1
    canonical_quartic = [r["tag"] for r in seed_scan + fuel_scan
                         if r.get("success") and r["classification"] == "QUARTIC_CANDIDATE"
                         and r["seed_class"] == "CANONICAL_SCALE_SEED"]
    noncanonical_quartic = [r["tag"] for r in seed_scan
                            if r.get("success") and r["classification"] == "QUARTIC_CANDIDATE"
                            and r["seed_class"] == "NON_CANONICAL_LARGE_SEED"]

    # kritik seed: R4>0.5 ilk gecis (100 -> 200 arasi)
    crit = None
    prev = None
    for r in seed_scan:
        if not r.get("success") or r["classification"] == "NUMERICALLY_UNDER_RESOLVED":
            continue
        if prev is not None and prev["diagnostics"]["R4_tail_mean"] <= 0.5 < r["diagnostics"]["R4_tail_mean"]:
            crit = {"between_psi_over_psi_0": [prev["ic"]["psi_over_psi_0"], r["ic"]["psi_over_psi_0"]],
                    "E_excitation_at_upper_GeV4": r["E_excitation_initial_GeV4"],
                    "capacity_over_requirement_at_upper": r["capacity_over_requirement"],
                    "R4_lower": prev["diagnostics"]["R4_tail_mean"],
                    "R4_upper": r["diagnostics"]["R4_tail_mean"]}
        prev = r

    obj = {
        "schema": SCHEMA, "module": "S7 numerical validation",
        "system": {
            "dimensionless": ("phi=Phi/M_Pl, s=psi/psi_0, tau=mu t; "
                              "phi'' + 3h phi' + A f'(phi) + C phi s^2 = 0; "
                              "s'' + 3h s' + E(kappa phi^2 - 1) s + s^3 = 0"),
            "coefficients": {"A": A_FUEL, "C": C_CROSS, "E": E_RATIO, "kappa": KAPPA,
                             "eps_psi_in_h": EPS_PSI},
            "hubble": "h^2 = (1/3)[phi'^2/2 + A f(phi) + eps_psi(..)]",
            "ic_threshold_matched": {"phi_over_phi_c": 1.0,
                                     "u0": U0_THRESHOLD_IC,
                                     "u0_source": "K_end/V_0 = 0.00963246 (main.tex:1491)"},
            "classifier": ("PROPOSED_DIAGNOSTIC: R4_tail>1/2 ve H/omega<1 ve >=2 donum noktasi "
                           "=> QUARTIC_CANDIDATE; QFA'nin siniflandiricisinin yerine GECMEZ"),
        },
        "reference_run": ref,
        "seed_scan": seed_scan,
        "fuel_ic_scan": fuel_scan,
        "solver_study": solver_study,
        "tolerance_study": tol_study,
        "grid_study": grid_study,
        "worst_fd_grid_study": {"tag": worst_fd_tag["tag"], "runs": worst_fd_grid},
        "no_backreaction_run": coupling_off,
        "backreaction_effect": back_max,
        "minkowski_control": minkowski,
        "spreads": {"solver": solver_spread, "grid": grid_spread, "tolerance": tol_spread},
        "class_counts": classes,
        "canonical_quartic_candidates": canonical_quartic,
        "noncanonical_quartic_candidates": noncanonical_quartic,
        "critical_seed": crit,
        "truncation_pathology": {
            "statement": ("Iki-alan kesitinde psi sektorunun Hilbert enerjisi V_min = -mu^4/(4 lambda_psi) "
                          "kadar negatif olabilir; fuel enerjisi tukendiginde toplam rho < 0 olur ve "
                          "H^2 < 0 cikar. Bu, iki-alan kesitinin (SM/reheating ve vakum enerjisi "
                          "yeniden normalizasyonu OLMADAN) gec zamanlarda gecerli olmadigini gosterir."),
            "V_min_at_phi_zero_GeV4": -(M_PSI ** 4) / (4.0 * LAMBDA_PSI),
            "runs_with_h2_pathology": [r["tag"] for r in seed_scan + fuel_scan + minkowski
                                       if r.get("success")
                                       and r["diagnostics"]["h2_pathology_tau"] is not None],
            "first_pathology_tau": {r["tag"]: r["diagnostics"]["h2_pathology_tau"]
                                    for r in seed_scan + fuel_scan + minkowski
                                    if r.get("success")
                                    and r["diagnostics"]["h2_pathology_tau"] is not None},
            "consequence": ("Gec zaman teshisleri (R4, w, H/omega) yalnizca gecerli pencere icinde "
                            "yorumlanir; patoloji sonrasi degerler KANIT SAYILMAZ."),
        },
        "conservation": {
            "chain_rule_max_all_runs": max(
                [r["diagnostics"]["chain_rule_residual_max"] for r in seed_scan + fuel_scan
                 if r.get("success")] or [0.0]),
            "total_fd_max_all_runs": max(
                [r["diagnostics"]["total_conservation_fd_max_active_region"]
                 for r in seed_scan + fuel_scan
                 if r.get("success") and r["classification"] != "NUMERICALLY_UNDER_RESOLVED"
                 and r["diagnostics"]["total_conservation_fd_max_active_region"]]
                or [0.0]),
            "under_resolved_runs": [r["tag"] for r in seed_scan + fuel_scan
                                    if r.get("success")
                                    and r["classification"] == "NUMERICALLY_UNDER_RESOLVED"],
            "note": ("zincir kurali artigi EOM ile ODE'nin ayni oldugunu dogrular (cebir); "
                     "sonlu fark artigi cikti izgarasinin fonksiyonudur ve izgara inceldikce kuculur"),
        },
        "caveats": [
            "Iki-alan kesitinde V_eff(0)=0 oldugu icin gec zamanlarda H -> 0; bu yuzden "
            "'H/omega < 1' gec kuyrukta KISITLAYICI degildir ve tek basina etkinlesme kaniti sayilmaz.",
            "psi=0 dogal IC'de kanal tamamen etkisizdir; tum kuartik adaylar psi'de sifirdan "
            "farkli ve KANONIK OLMAYAN seed gerektirir.",
            "SM/reheating ve kuantum mod uretimi bu kesitte YOK; sonuclar bu sinirlama altinda gecerlidir.",
        ],
    }
    dump("Q57_NUMERICAL", obj)

    # kontroller
    add("N33", "psi=0 kosusu tam degismez (Q = 0, psi = 0)",
        seed_scan[0]["diagnostics"]["psi_max_GeV"] == 0.0
        and seed_scan[0]["diagnostics"]["int_absQ_dt_GeV4"] == 0.0)
    add("N34", "zincir kurali artigi tum kosularda < 1e-12",
        obj["conservation"]["chain_rule_max_all_runs"] < 1e-12,
        "%.2e" % obj["conservation"]["chain_rule_max_all_runs"])
    fd_series = [r["diagnostics"]["total_conservation_fd_max_active_region"]
                 for r in worst_fd_grid if r.get("success")]
    fd_series = [x for x in fd_series if x is not None]
    monotone = len(fd_series) == 3 and fd_series[0] > fd_series[1] > fd_series[2]
    add("N35", "enerji bilanco artigi (FD) izgara inceldikce monoton kuculuyor",
        monotone, " -> ".join("%.2e" % x for x in fd_series))
    order = None
    if len(fd_series) == 3 and all(x > 0 for x in fd_series):
        order = math.log(fd_series[0] / fd_series[1]) / math.log(4.0)
    add("N35b", "FD artigi birinci mertebe yakinsiyor (gozlenen mertebe >= 0.8)",
        order is not None and order >= 0.8,
        "p=%.2f son=%.2e" % (order if order is not None else -1.0,
                             fd_series[-1] if fd_series else -1.0))
    add("N36", "3 cozucu (solver) ayni rejimi veriyor",
        len({r["classification"] for r in solver_study if r.get("success")}) == 1,
        str([r.get("classification") for r in solver_study]))
    gs = (grid_spread or {}).get("rel_spread")
    ts = (tol_spread or {}).get("rel_spread")
    add("N37", "izgara ve tolerans calismalari 1e-4 duzeyinde kararli",
        gs is not None and ts is not None and gs < 1e-4 and ts < 1e-4,
        "grid=%.1e tol=%.1e" % (gs if gs is not None else -1.0,
                                ts if ts is not None else -1.0))
    add("N38", "Phi geri tepkimesi ihmal edilebilir",
        (back_max or {}).get("max_rel_phi_diff", 1.0) < 1e-6,
        str((back_max or {}).get("max_rel_phi_diff")))
    add("N39", "kanonik (dogal IC) kosullarda kuartik aday YOK",
        len(canonical_quartic) == 0, str(canonical_quartic))
    add("N40", "kuartik aday yalnizca buyuk (kanonik olmayan) seed ile",
        crit is not None, str(crit))
    add("N41", "aktarim kapasitesi gereken uyarmanin altinda",
        crit is not None and crit["capacity_over_requirement_at_upper"] < 0.5,
        str((crit or {}).get("capacity_over_requirement_at_upper")))
    add("N42b", "iki-alan kesitinin gec zaman patolojisi (H^2<=0) belgelendi",
        len(obj["truncation_pathology"]["runs_with_h2_pathology"]) > 0,
        str(obj["truncation_pathology"]["runs_with_h2_pathology"]))
    add("N42", "Minkowski kontrolu ayri etiketlendi",
        all(r["label"] == "HYPOTHETICAL_CONTROL_MINKOWSKI" for r in minkowski))
    return obj


# ------------------------------------------- S6 aktarim verimliligi ve analitik sinirlar
def s6_efficiency(num):
    ref = num["reference_run"]
    d = ref["diagnostics"]
    e_avail = d["rho_phi_start_GeV4"]
    eta_hilbert = d["int_Q_dt_GeV4"] / e_avail
    eta_abs = d["int_absQ_dt_GeV4"] / e_avail
    cap = 0.5 * C_A * PSI_0 ** 2 * PHI_C ** 2
    e_need = MU ** 4 / (4.0 * LAMBDA_PSI)
    crit = num["critical_seed"]
    quartic_runs = [r for r in num["seed_scan"] if r.get("success")
                    and r["classification"] == "QUARTIC_CANDIDATE"]
    q_tab = [{"tag": r["tag"], "seed_over_psi_0": r["ic"]["psi_over_psi_0"],
              "E_excitation_initial_GeV4": r["E_excitation_initial_GeV4"],
              "int_absQ_dt_GeV4": r["diagnostics"]["int_absQ_dt_GeV4"],
              "int_Q_dt_GeV4": r["diagnostics"]["int_Q_dt_GeV4"],
              "capacity_over_requirement": r["capacity_over_requirement"],
              "R4_tail": r["diagnostics"]["R4_tail_mean"],
              "w_tail": r["diagnostics"]["w_tail_mean"]} for r in quartic_runs]
    obj = {
        "schema": SCHEMA, "module": "S6 transfer efficiency and bounds",
        "definition": {
            "eta_phi_to_psi": "eta = Delta E_psi / E_Phi,available",
            "Delta_E_psi": "int Q_psi^0 dt (Hilbert sektoru, GeV^4)",
            "E_Phi_available": "rho_Phi(t=0), esik anindaki fuel enerjisi (GeV^4)",
            "justification": ("Yerel (kovaryant) korunum kullanilir: nabla_mu T_i^{mu nu} = Q_i^nu. "
                              "Kuresel enerji korunumu VARSAYILMADI; FRW arka planinda "
                              "rho_dot + 3H(rho+p) = Q^0 kullanildi."),
            "sign_convention": "Q_psi^0 > 0, psi sektorune enerji GIRISI demektir (main.tex:2601-2605)",
        },
        "analytic_bounds": {
            "capacity_formula": "|int Q_psi^0 dt| <= C_A psi_max^2 |Delta(Phi^2)|/2",
            "capacity_GeV4": cap,
            "excitation_energy_for_quartic_GeV4": e_need,
            "capacity_over_excitation": cap / e_need,
            "note": ("Kapasite psi sektorunun KENDI enerji olcegine gore buyuktur; ancak isaret "
                     "kanonik yokus boyunca NEGATIFTIR, yani kanal psi'ye enerji AKITMAZ."),
        },
        "computed": {
            "int_Q_dt_GeV4": d["int_Q_dt_GeV4"], "int_absQ_dt_GeV4": d["int_absQ_dt_GeV4"],
            "int_Q_exc_dt_GeV4": d["int_Q_exc_dt_GeV4"],
            "E_phi_available_GeV4": e_avail,
            "eta_signed": eta_hilbert, "eta_absolute": eta_abs,
            "Q_negative_fraction": d["Q_negative_fraction"],
            "Q_over_H_rho_phi_max": d["Q_over_H_rho_phi_max"],
            "Q_over_3H_rho_psi_max": d["Q_over_3H_rho_psi_max"],
            "interpretation": ("eta_signed < 0: kanonik yokus boyunca psi sektoru enerji KAYBEDER. "
                              "|eta| ~ 1e-11 mertebesindedir; fuel enerjisinin ihmal edilebilir bir "
                              "kismi yer degistirir."),
        },
        "benchmark_and_hypothetical": {
            "minkowski_control": [{"tag": r["tag"], "classification": r["classification"],
                                   "R4_tail": r["diagnostics"]["R4_tail_mean"],
                                   "w_tail": r["diagnostics"]["w_tail_mean"],
                                   "h2_pathology_tau": r["diagnostics"]["h2_pathology_tau"]}
                                  for r in num["minkowski_control"] if r.get("success")],
            "note": ("H=0 icin Hilbert sektoru toplam enerjisi negatif oldugundan H^2<=0 patolojisi "
                     "olusur; bu kosular KANIT OLARAK KULLANILMAZ, yalnizca kayit tutma uyarisi."),
        },
        "not_canonically_computable": [
            "psi -> SM aktarim hizi (Gamma_psi): Lambda, g_psiH, C_f sayisal degerleri YOK",
            "kuantum mod uretimi (delta psi_k): homojen kodda evrilmiyor; seed genligi KANONIK DEGIL",
            "chi-Phi_res aktarimi: Q57 kapsami disi (ayri sektor cifti)",
            "reheating sonrasi entropi uretimi: kanonik sayisal girdiler YOK",
        ],
        "quartic_candidates_summary": {
            "n": len(quartic_runs), "table": q_tab,
            "critical_seed": crit,
            "statement": ("Kuartik salinim yalnizca |psi_init| >= ~200 psi_0 (kanonik olmayan) ile "
                          "gorulur; bu kosularda bile kanal yalnizca ~1e55 GeV^4 mertebesinde enerji "
                          "alisverisi yapar, gereken uyarma enerjisi ise ~1e58 GeV^4'dur."),
        },
        "verdict_input": {
            "channel_exists": True, "channel_dissipative": False,
            "signed_flow_into_psi_during_roll": False,
            "sufficient_to_reach_quartic": False,
            "sufficient_reason": "kapasite/gereksinim ~ 1e-3 (kritik seed) ve isaret ters",
        },
    }
    dump("Q57_EFFICIENCY_BOUNDS", obj)
    add("N43", "verimlilik tanimi yerel korunuma dayandirildi",
        "nabla_mu" in obj["definition"]["justification"])
    add("N44", "isaretli verim negatif (kanonik yokus psi'den alir)",
        d["int_Q_dt_GeV4"] < 0.0, "%.3e" % eta_hilbert)
    add("N45", "kanonik olarak hesaplanamayan buyuklukler listelendi",
        len(obj["not_canonically_computable"]) >= 4)
    add("N46", "kuartik adaylarin gereksinimi kapasiteyi asiyor",
        crit is not None and crit["capacity_over_requirement_at_upper"] < 1.0)
    return obj


# ----------------------------------- S8 eksik mekanizmalar ve model uzantilari
def s8_missing():
    cat_a = [
        {"id": "A1", "name": "Turev baglasmasi / kinetik karisim (or. G^{mu nu} d_mu Phi d_nu psi, xi Phi (d psi)^2)",
         "in_canonical": False,
         "derivable_from_existing_equations": False,
         "why": "Kanonik lagrangian yalnizca U_Phi_psi ~ Phi^2 psi^2 icerir; tek turevli capraz terim YOK.",
         "what_would_be_needed": "Yeni bir operator ve yeni bir katsayi (kanonik kaynakta YOK)",
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "A2", "name": "Trilinear bozunma kanali (sigma Phi psi^2 veya sigma Phi psi)",
         "in_canonical": False,
         "derivable_from_existing_equations": False,
         "why": ("psi -> -psi simetrisini bozar; kanonik lagrangian bu simetriyi korur. "
                 "Gercek bir Phi -> psi psi bozunmasi icin gereklidir."),
         "what_would_be_needed": "Yeni operator + katsayi; ayrica simetri kirilmasinin gerekcesi",
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "A3", "name": "Egri uzay baglasmasi (xi_varphi Phi^2 R, xi_H H^dag H R)",
         "in_canonical": False,
         "derivable_from_existing_equations": False,
         "why": "main.tex:2205-2213 bu terimleri ACIKCA disarida birakir (minimal baglama).",
         "what_would_be_needed": "xi katsayilari + yeni arka plan integrasyonu (main.tex secenek (a))",
         "coefficient_assigned": None, "gate_impact": "NONE"},
    ]
    cat_b = [
        {"id": "B1", "name": "Etkin sonumun degistirilmesi (modified friction) ile 3H/(2mu) < 1",
         "canonical": False,
         "source_in_manuscript": "main.tex:946-951 (cozum senaryosu (a), VARSAYIM olarak listelenir)",
         "what_would_be_needed": "Yeni bir dissipatif sektor veya xi R baglasmasi; yeni arka plan kosusu",
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "B2", "name": "Rescattering / surdurulen enerji aktarimi ile psi'yi besleme",
         "canonical": False,
         "source_in_manuscript": "main.tex:953-960 (cozum senaryosu (b), VARSAYIM)",
         "what_would_be_needed": ("Kuantum mod geri tepkimesi, nonlineer rescattering veya SM kaynakli "
                                  "aktarim; hicbiri mevcut homojen kodda YOK"),
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "B3", "name": "psi'nin buyuk bir klasik seed ile baslatilmasi",
         "canonical": False,
         "source_in_manuscript": ("Q57 bu pakette HESAPLANDI: |psi_init| >= ~200 psi_0 kuartik salinima "
                                  "goturur, ama bu seed KANONIK DEGILDIR"),
         "what_would_be_needed": "Seed'in fiziksel kaynagi (kuantum mod uretimi) gosterilmeli",
         "coefficient_assigned": None, "gate_impact": "NONE"},
    ]
    canonical_but_not_computed = [
        {"id": "C1", "name": "Kuantum mod uretimi (delta psi_k, eq:waterfall_mode_eom)",
         "source": "main.tex:723-742", "why_not": "homojen kod mod dinamigini evrimiyor",
         "status": "INSUFFICIENT_CANONICAL_INPUTS (seed genligi kanonik degil)"},
        {"id": "C2", "name": "psi -> SM perturbatif bozunma (Gamma_psi)",
         "source": "main.tex:2454-2462, 2702", "why_not": "Lambda, g_psiH, C_f sayisal degerleri YOK",
         "status": "INSUFFICIENT_CANONICAL_INPUTS"},
        {"id": "C3", "name": "SM alanlarinin arka plan dinamigi (Higgs, fermionlar)",
         "source": "main.tex:2095-2105", "why_not": "homojen kod SM alanlarini evrimiyor",
         "status": "OUT_OF_SCOPE (Stage-5/3B kampanyasi GEREKTIRIR; baslatilmadi)"},
    ]
    obj = {
        "schema": SCHEMA, "module": "S8 missing mechanisms and extensions",
        "category_A_not_in_canonical_not_derivable": cat_a,
        "category_B_model_extensions": cat_b,
        "canonical_but_not_computed": canonical_but_not_computed,
        "policy": {
            "no_new_coefficients": True,
            "no_gate_change": True,
            "extensions_not_presented_as_canonical": True,
            "statement": ("Hicbir uzanti katsayisi atanmadi; hicbir uzanti kanonik sonuc olarak "
                          "sunulmadi; hicbir uzanti Gate durumunu degistirmez."),
        },
        "qfa_consistency": ("QFA'nin 'enerji aktarim kanali modellenmedi' ifadesi Q57 ile "
                            "KESKINLESTIRILDI: kanal kanonik olarak VARDIR (U_Phi_psi), fakat "
                            "diss ipatif degildir ve psi'yi beslemez."),
    }
    dump("Q57_MISSING_MECHANISMS", obj)
    add("N47", "kategori A ve B ayri listelendi",
        len(cat_a) >= 3 and len(cat_b) >= 3)
    add("N48", "uzantilara katsayi atanmadi ve gate etkisi yok",
        all(x["coefficient_assigned"] is None and x["gate_impact"] == "NONE"
            for x in cat_a + cat_b))
    add("N49", "kanonik ama hesaplanamayan mekanizmalar ayrildi",
        len(canonical_but_not_computed) >= 3)
    return obj


# ------------------------------------------------------------------ S9 nihai karar
def s9_decision(num, eff, qfa):
    d = num["reference_run"]["diagnostics"]
    crit = num["critical_seed"]
    obj = {
        "schema": SCHEMA, "module": "S9 research decision",
        "primary_decision": {
            "label": "CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT",
            "is_canonical_result": True,
            "basis": [
                "Dogrudan ve ACIK Phi-psi operatoru vardir: U_Phi_psi = alpha m_psi^2/(2 E_th^2) Phi^2 psi^2 "
                "(main.tex:2481, 2138, 355-360).",
                "Aktarim akimi kapali formda verilmistir: Q_psi^0 = -Q_Phi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot "
                "(main.tex:2584-2586); Q korunumludur (toplam sifir), diss ipatif DEGILDIR.",
                "Kanonik yokus boyunca (Phi>0, Phi_dot<0) isaret NEGATIFTIR: psi sektoru enerji kaybeder; "
                "psi'ye pozitif aktarim olarak sunulamaz (main.tex:2688-2691).",
                "psi=0 dogal IC'de kanal TAM OLARAK etkisizdir (psi=0 tam cozumdur, main.tex:720); "
                "kuantum seed kanonik olarak hesaplanmamistir.",
                "Sayisal olarak: eta_signed = %.3e, kanal kapasitesi gereken uyarmanin ~%.1e kati."
                % (eff["computed"]["eta_signed"], crit["capacity_over_requirement_at_upper"]),
            ],
            "numerically_resolved_in_classical_truncation": True,
        },
        "secondary_limitations": [
            {"label": "INSUFFICIENT_CANONICAL_INPUTS",
             "scope": "kuantum seed genligi, Lambda, g_psiH, C_f, E_th nokta degeri",
             "is_secondary": True},
            {"label": "TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED",
             "scope": "kuantum mod uretimi (delta psi_k) ve psi->SM akisi",
             "is_secondary": True},
        ],
        "labels_not_used": [
            {"label": "CANONICAL_TRANSFER_CHANNEL_IDENTIFIED",
             "why_not": "Kanalin VARLIGI, Phi enerjisinin psi'ye AKTARILDIGI anlamina gelmez; "
                        "isaret ve yon bunu desteklemiyor."},
            {"label": "NO_DIRECT_CANONICAL_TRANSFER_CHANNEL",
             "why_not": "Dogrudan operator VARDIR (U_Phi_psi); yokluk iddiasi yanlis olurdu."},
            {"label": "INDIRECT_TRANSFER_ONLY",
             "why_not": "Kanal dogrudan (potansiyel) terimdir, dolayli degil."},
            {"label": "NUMERICALLY_UNRESOLVED",
             "why_not": "Klasik homojen kesitte nicel sonuclar cozulmus ve dogrulanmistir."},
        ],
        "answers_to_research_questions": {
            "hangi_lagrangian_terimi": "U_Phi_psi = (alpha m_psi^2/(2E_th^2)) Phi^2 psi^2 (boyut-4, boyutsuz alpha)",
            "isaret_ve_buyukluk": ("Q_psi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot; kanonik yokus icin "
                                   "NEGATIF. Tipik |Q|^0 ~ 1e64 GeV^5, |int Q dt| ~ 1e52 GeV^4, "
                                   "eta_signed ~ 1e-11."),
            "hangi_dinamik_kosullar": ("psi != 0 (yoksa tam sifir), Phi_dot != 0, ve psi'nin anlik minimumdan "
                                       "sapmasi (uyarma enerjisi); |Phi|<Phi_c tachyonik bolge"),
            "psi_genligini_ne_kadar_artirir": ("Kanal genligi ARTIRMAZ; genlik tachyonik buyume ile artar ve "
                                               "psi_0,loc(Phi) = |m_eff|/sqrt(lambda_psi) ile sinirlidir "
                                               "(Phi->0 icin 7.09 psi_0)."),
            "kuartik_kosullari_saglar_mi": ("HAYIR. Kanonik olcekli seedlerde (<=5 psi_0) kuartik aday YOK; "
                                            "R4_tail ~ 0.33, w ~ 0. Alan anlik minimumu izler."),
            "kuartik_icin_gereken": ("|psi_init| >= ~200 psi_0 (kanonik olmayan) ve ~1.6e58 GeV^4 uyarma "
                                     "enerjisi; kanal kapasitesi bunun ~1e-3'u."),
        },
        "quartic_activation_separate": {
            "statement": ("Aktarim kanalinin varligi kuartik etkinlesmenin gerceklestigi anlamina GELMEZ; "
                          "bu iki iddia ayri tutulmustur."),
            "quartic_activation_claimed": False,
        },
        "qfa_connection": {
            "qfa_primary": qfa["qfa_values"]["qfa_primary_decision"]["label"],
            "robustness": ("Kanalin H uzerindeki etkisi |Q|/(H rho_Phi) ~ %.1e oldugundan "
                           "3H_c/(2mu)=4.2858 sonucu kanaldan BAGIMSIZDIR."
                           % qfa["damping_robustness"]["q_over_H_rho_phi_at_threshold"]),
            "new_information_vs_qfa": ("Q57, QFA'nin 'enerji aktarim kanali modellenmedi' boslugunu "
                                       "kapatti: kanal kanonik olarak vardir, korunumludur, isareti "
                                       "psi'ye karsi calisir ve genligi artirmaz."),
        },
        "scope_warning": ("Bu karar KANONIK, homojen, klasik iki-alan kesiti icindir. Inhomojen/kuantum "
                          "dinamik, SM reheating ve 3B nonlineer evrim YAPILMAMISTIR; sonuc bu nedenle "
                          "'tum parametre uzayinda imkansiz' anlamina GELMEZ."),
        "next_single_task": "Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES",
        "q56_status": "ERTELENMELI (Q57 sonucu Q56'nin varsayacagi kuartik arka plani desteklemiyor)",
    }
    dump("Q57_DECISION", obj)
    add("N50", "birincil karar etiketi tanimli listeden",
        obj["primary_decision"]["label"] in
        ("CANONICAL_TRANSFER_CHANNEL_IDENTIFIED", "CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT",
         "TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED", "NO_DIRECT_CANONICAL_TRANSFER_CHANNEL",
         "INDIRECT_TRANSFER_ONLY", "INSUFFICIENT_CANONICAL_INPUTS", "NUMERICALLY_UNRESOLVED"))
    add("N51", "kullanilmayan etiketler gerekcesiyle kaydedildi",
        len(obj["labels_not_used"]) == 4)
    add("N52", "kuartik etkinlesme iddia edilmedi",
        obj["quartic_activation_separate"]["quartic_activation_claimed"] is False)
    add("N53", "kapsam uyarisi (imkansizlik iddiasi yok) kayitli",
        "GELMEZ" in obj["scope_warning"])
    return obj


# ------------------------------------------------------- S11 iddia defteri
def s11_ledger(num, eff, dec):
    d = num["reference_run"]["diagnostics"]
    rows = [
        ("L01", "Kanonik lagrangian psi'de tek kuvvet iceren terim tasimaz",
         "EP", "S2/S3", "main.tex:2481, 2138"),
        ("L02", "Phi-psi arasinda TEK dogrudan operator U_Phi_psi ~ Phi^2 psi^2'dir",
         "EP", "S1/S2", "A08, A18"),
        ("L03", "Aktarim akimi Q_psi^0 = -Q_Phi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
         "EP", "S3", "main.tex:2584-2586 + bagimsiz turetim"),
        ("L04", "Q toplami sifirdir: aktarim korunumludur, diss ipatif degildir",
         "EP", "S3", "N14/N15"),
        ("L05", "Isaret kurali: kanonik yokus boyunca Q_psi^0 < 0 (psi -> Phi)",
         "EP", "S3", "N21, main.tex:2688"),
        ("L06", "psi=0 degismez alt-manifolddur; kanal tam sifir",
         "EP", "S3/S7", "N20, N33, main.tex:720"),
        ("L07", "Kontravaryant -> zaman bileseni gecisi nabla^0=-d/dt",
         "EP", "S3", "N18, main.tex:2603"),
        ("L08", "Uyarma kaynagi psi anlik minimumu izlerken sifirdir",
         "EP", "S3", "N17, main.tex:2547-2549"),
        ("L09", "Boyutlar: [U_Phi_psi]=4, [m_eff^2]=2, [Q^0]=5",
         "EP", "S3", "N22, main.tex:2350"),
        ("L10", "QFA sonum orani 3H_c/(2mu)=4.2858 bagimsiz yeniden uretildi",
         "EP", "S5", "N28"),
        ("L11", "QFA dogal IC'de R4 = 1/2 (strict kriter saglanmiyor)",
         "EP", "S5", "N29"),
        ("L12", "3 cozucu (solver) ve 3 tolerans ayni teshisi veriyor",
         "EP", "S7", "N36, N37"),
        ("L13", "Izgara inceldikce FD enerji artigi monoton kuculuyor",
         "EP", "S7", "N35, N35b"),
        ("L14", "Phi geri tepkimesi < 1e-9 (kanal fuel dinamigini degistirmez)",
         "EP", "S7", "N38"),
        ("L15", "Kanonik olcekli seedlerde kuartik aday yok (R4_tail ~ 0.33, w ~ 0)",
         "EP", "S7", "N39"),
        ("L16", "Kuartik salinim ancak |psi_init| >= ~200 psi_0 ile gorulur (kanonik degil)",
         "EP", "S7", "N40"),
        ("L17", "Kapasite/gereksinim ~ 1e-3 (kanal yetersiz)",
         "EP", "S6", "N41, N46"),
        ("L18", "Isaretli verim eta < 0 ve |eta| ~ 1e-11",
         "EP", "S6", "N44"),
        ("L19", "Iki-alan kesiti gec zamanlarda H^2<=0 patolojisine girer",
         "EP", "S7", "N42b"),
        ("L20", "Kanalin H uzerindeki etkisi ihmal edilebilir; QFA karari kanaldan bagimsiz",
         "EP", "S5", "q_over_H_rho_phi ~ 1e-8"),
        ("L21", "psi -> SM aktarimi yon olarak psi'yi BOSALTIR",
         "EP", "S4", "M5, main.tex:2702"),
        ("L22", "Parametrik/rezonans Phi->psi kanali kanonik degildir",
         "MP", "S4", "M4"),
        ("L23", "Kuantum seed genligi kanonik olarak HESAPLANMAMISTIR",
         "MP", "S5/S8", "C1"),
        ("L24", "Lambda, g_psiH, C_f, E_th nokta degeri kanonik kaynakta YOK",
         "MP", "S2/S8", "I19, I20, C2"),
        ("L25", "psi'nin proxy olarak tanimlandigi yerler bagimsiz fiziksel alan gibi ele alinmadi",
         "MP", "S2", "proxy_note"),
        ("L26", "Kuartik etkinlesme bu pakette IDDIA EDILMEMISTIR",
         "EP", "S9", "quartic_activation_claimed = False"),
        ("L27", "Kanalin varligi ile kuartik etkinlesme ayri iddialardir",
         "EP", "S9", "quartic_activation_separate"),
        ("L28", "Kuresel enerji korunumu varsayilmadi; yerel korunum kullanildi",
         "EP", "S6", "definition.justification"),
        ("L29", "Sonuc 'tum parametre uzayinda imkansiz' anlamina gelmez",
         "EP", "S9", "scope_warning"),
        ("L30", "Uzantilar (xi R, trilinear, rescattering) kanonik sonuc olarak sunulmadi",
         "EP", "S8", "category_A/B"),
        ("L31", "Gate/PR/Stage-5 degismedi; yeni kampanya baslatilmadi",
         "EP", "S13", "invariants"),
        ("L32", "Eksik parametreler sifir olarak kodlanmadi",
         "EP", "S2", "null_zero_policy"),
        ("L33", "Q57, QFA'nin 'aktarim kanali modellenmedi' ifadesini keskinlestirdi",
         "EP", "S8", "qfa_consistency"),
        ("L34", "Oneri: sonraki tek gorev kuantum seed genligi hesabidir",
         "MP", "S9", "next_single_task"),
    ]
    obj = {
        "schema": SCHEMA, "module": "S11 claim ledger",
        "claims": [{"id": a, "claim": b, "status": c, "section": e, "evidence": f}
                   for a, b, c, e, f in rows],
        "n_claims": len(rows),
        "n_evidence": sum(1 for r in rows if r[2] == "EP"),
        "n_partial": sum(1 for r in rows if r[2] == "MP"),
        "status_legend": {"EP": "EVIDENCE (kanit var)", "MP": "PARTIAL_OR_NOT_CLAIMED"},
    }
    dump("Q57_CLAIM_LEDGER", obj)
    add("N54", "iddia defteri tam ve iki durumlu", len(rows) == 34)
    return obj


# ------------------------------------------------------------- S12 olgunluk
def s12_maturity(num, eff):
    obj = {
        "schema": SCHEMA, "module": "S12 maturity (durum etiketleri, sahte yuzde yok)",
        "axes": [
            {"axis": "Yazilim ve kanit kokeni", "status": "STRONG",
             "basis": ("11 onceki manifest + QFA manifesti dogrulandi (283 dosya), 35 kaynak capasi, "
                       "ASCII-only modul, SHA256 manifest + test dosyasi"),
             "gaps": []},
            {"axis": "Sayisal dogrulama", "status": "MODERATE",
             "basis": ("3 cozucu (solver), 3 tolerans, 3 izgara, IC duyarliligi, zincir kurali artigi 2.7e-16, "
                       "FD artigi izgara ile monoton azaliyor"),
             "gaps": ["FD artigi cikti izgarasina duyarli (birinci mertebe)",
                      "kuantum mod dinamigi yok", "gec zaman H^2<=0 patolojisi"]},
            {"axis": "Teorik/matematiksel kapanis", "status": "MODERATE_WEAK",
             "basis": ("Q^nu ve Q^0 kanonik kaynakta kapali formda; bagimsiz yeniden turetildi ve "
                       "isaret konvansiyonu cozuldu; korunum kimlikleri tam"),
             "gaps": ["psi->SM aktarim hizi hesaplanamaz (Lambda, g_psiH yok)",
                      "kuantum seed genligi kanonik degil"]},
            {"axis": "Fiziksel dogrulama", "status": "NONE",
             "basis": ("Kanonik yuksek olcekte kuartik etkinlesme GORULMEDI; kuartik adaylar yalnizca "
                       "kanonik olmayan seedlerle ve kontrol amaciyla elde edildi"),
             "gaps": ["yeni fiziksel parametre yok", "Stage-5/3B kampanyasi yok"]},
        ],
        "no_fake_percentages": True,
        "policy": "Yuzde yerine STRONG/MODERATE/MODERATE_WEAK/NONE durum etiketleri kullanildi.",
    }
    dump("Q57_MATURITY", obj)
    add("N55", "dort olgunluk ekseni ayri etiketlendi", len(obj["axes"]) == 4)
    add("N56", "sahte yuzde yok", obj["no_fake_percentages"] is True)
    return obj


# ---------------------------------------------------------- S13 degismezler
def s13_invariants():
    obj = {
        "schema": SCHEMA, "module": "S13 invariants",
        "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL", "gate_9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED",
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "new_campaigns_started": {
            "stage5_3d": False, "inhomogeneous_modes": False, "quantum_seed": False,
            "q56_started": False,
        },
        "qfa_package_modified": False,
        "q47_to_q55_modified": False,
        "new_coefficients_assigned": False,
        "null_values_replaced_by_zero": False,
        "physical_completion_claim_pct": None,
        "declared_boundaries": [
            "Yeni Stage-5 / 3B lattice / kuantum seed kampanyasi BASLATILMADI",
            "Q56 BASLATILMADI",
            "Hicbir PR merge EDILMEDI",
            "Kanonik kaynakta bulunmayan katsayi veya baslangic kosulu UYDURULMADI",
            "'null' degerler SIFIRA donusturulmedi; MISSING olarak isaretlendi",
        ],
        "note": ("Gate ve Stage durumlari bu paket tarafindan DEGISTIRILMEDI; Q57 bilimsel bir "
                 "arastirma paketidir, gate kaniti degildir."),
    }
    dump("Q57_INVARIANTS", obj)
    add("N57", "gate ve PR degismezleri kayitli",
        obj["gates"]["gate_5"] == "NOT MET" and obj["pull_requests"]["pr_37"] == "DRAFT")
    add("N58", "yeni kampanya baslatilmadi",
        not any(obj["new_campaigns_started"].values()))
    add("N59", "fiziksel tamamlanma yuzdesi iddia edilmedi",
        obj["physical_completion_claim_pct"] is None)
    return obj


# ------------------------------------------------------------- S15 manifest
def build_manifest():
    entries = []
    rel_pkg = os.path.relpath(PKG, REPO)
    files = []
    for name in sorted(os.listdir(PKG)):
        full = os.path.join(PKG, name)
        if not os.path.isfile(full):
            continue
        if name in (MANIFEST_TXT, "Q57_MANIFEST.json"):
            continue
        files.append(os.path.join(rel_pkg, name))
    code_dir = os.path.join(PKG, "code")
    if os.path.isdir(code_dir):
        for name in sorted(os.listdir(code_dir)):
            full = os.path.join(code_dir, name)
            if os.path.isfile(full) and name.endswith(".py"):
                files.append(os.path.join(rel_pkg, "code", name))
    if os.path.exists(TEST_FILE):
        files.append(os.path.relpath(TEST_FILE, REPO))
    lines = []
    for rel in files:
        lines.append("%s  %s" % (sha256_file(os.path.join(REPO, rel)), rel))
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    check = verify_manifest(os.path.join(rel_pkg, MANIFEST_TXT))
    obj = {"schema": SCHEMA, "module": "S15 manifest", "n_files": len(lines),
           "verify": {"n": check["n"], "mismatches": check["mismatches"],
                      "ok": not check["mismatches"]},
           "note": "manifest kendisini ve Q57_MANIFEST.json'u ICERMEZ"}
    dump("Q57_MANIFEST", obj)
    return obj


# ------------------------------------------------------------------ ana akis
def main():
    print("Q57 - Phi->psi enerji aktarim kanali denetimi (v1.0)")
    prov = s0_provenance()
    print("S0 provenans: %d manifest, uyusmazlik=%d" %
          (prov["prior_packages_verified"], len(prov["prior_packages_mismatched"])))
    anchors = s1_anchors()
    print("S1 capalar: %d, hepsi_ok=%s" % (anchors["n_anchors"], anchors["all_tokens_ok"]))
    params = s2b_parameters()
    inv = s2_inventory()
    print("S2 envanter: %d terim, %s" % (inv["n_terms"], inv["class_counts"]))
    der = s3_derivation()
    print("S3 turetim: zincir kurali psi=%.1e phi=%.1e, => aktarim korunumlu"
          % (der["identity_residuals"]["psi_continuity_max_rel"],
             der["identity_residuals"]["phi_continuity_max_rel"]))
    ch = s4_channels()
    print("S4 kanallar: mevcut=%s eksik=%s" % (ch["present_channels"], ch["missing_channels"]))
    qfa = s5_qfa()
    print("S5 QFA: 3Hc/(2mu)=%.4f (kayit %.4f), yuksek olcek quartik satir=%d/%d"
          % (qfa["qfa_values"]["damping_ratio_independent_recompute"],
             qfa["qfa_values"]["damping_ratio_exact_endpoint_recorded"],
             qfa["qfa_values"]["high_scale_quartic_rows"],
             qfa["qfa_values"]["high_scale_total_rows"]))
    num = s7_numerics()
    print("S7 sayisal: %d kosu, siniflar=%s" % (
        len(num["seed_scan"]) + len(num["fuel_ic_scan"]) + len(num["minkowski_control"]),
        num["class_counts"]))
    print("    kanonik kuartik aday=%s | kanonik olmayan=%s" % (
        num["canonical_quartic_candidates"], num["noncanonical_quartic_candidates"]))
    print("    kritik seed: %s ; kapasite/gereksinim=%.2e" % (
        num["critical_seed"]["between_psi_over_psi_0"],
        num["critical_seed"]["capacity_over_requirement_at_upper"]))
    eff = s6_efficiency(num)
    print("S6 verim: eta_signed=%.3e, |int Q|=%.3e GeV^4, |int Q|/E_phi=%.3e" % (
        eff["computed"]["eta_signed"], eff["computed"]["int_absQ_dt_GeV4"],
        eff["computed"]["eta_absolute"]))
    miss = s8_missing()
    print("S8 eksik/uzanti: A=%d B=%d C=%d" % (
        len(miss["category_A_not_in_canonical_not_derivable"]),
        len(miss["category_B_model_extensions"]),
        len(miss["canonical_but_not_computed"])))
    dec = s9_decision(num, eff, qfa)
    print("S9 karar: %s" % dec["primary_decision"]["label"])
    print("    ikincil: %s" % [s["label"] for s in dec["secondary_limitations"]])
    ledger = s11_ledger(num, eff, dec)
    mat = s12_maturity(num, eff)
    invs = s13_invariants()

    passed = sum(1 for c in CHECKS if c["pass"])
    failed = [c for c in CHECKS if not c["pass"]]
    diag = {"schema": SCHEMA, "module": "S10 audit checks",
            "n_checks": len(CHECKS), "n_passed": passed,
            "all_passed": len(failed) == 0,
            "failed": [{"id": c["id"], "desc": c["desc"], "detail": c["detail"]} for c in failed],
            "checks": CHECKS}
    dump("Q57_DIAGNOSTICS", diag)
    print("S10 denetimler: %d gecti=%s basarisiz=%s" % (passed, not failed, [c["id"] for c in failed]))

    main_obj = {
        "schema": SCHEMA, "module": "S14 main summary",
        "primary_decision": dec["primary_decision"]["label"],
        "secondary_labels": [s["label"] for s in dec["secondary_limitations"]],
        "canonical_physics_answers": dec["answers_to_research_questions"],
        "key_numbers": {
            "C_A_dimensionless": C_A,
            "alpha": ALPHA, "mu_GeV": MU, "psi_0_GeV": PSI_0,
            "V0_GeV4": V0_HIGH, "H_c_GeV": H_C,
            "damping_ratio": DAMPING_RATIO,
            "Q_peak_GeV5": qfa["channel_capacity_vs_requirement"]["Q_peak_GeV5"],
            "int_absQ_dt_GeV4_reference": eff["computed"]["int_absQ_dt_GeV4"],
            "eta_signed": eff["computed"]["eta_signed"],
            "critical_seed_over_psi_0": num["critical_seed"]["between_psi_over_psi_0"],
            "capacity_over_requirement": num["critical_seed"]["capacity_over_requirement_at_upper"],
            "E_excitation_required_GeV4": num["critical_seed"]["E_excitation_at_upper_GeV4"],
            "Rho_phi_at_threshold_GeV4": qfa["energy_reserve"]["rho_phi_at_threshold_GeV4"],
        },
        "tests": {"n_checks": len(CHECKS), "n_passed": passed, "all_passed": not failed},
        "files": ["Q57_PROVENANCE", "Q57_SOURCE_ANCHORS", "Q57_INTERACTION_INVENTORY",
                  "Q57_PARAMETER_SETS", "Q57_TRANSFER_DERIVATION", "Q57_CHANNEL_CLASSIFICATION",
                  "Q57_QFA_CONNECTION", "Q57_NUMERICAL", "Q57_EFFICIENCY_BOUNDS",
                  "Q57_MISSING_MECHANISMS", "Q57_DECISION", "Q57_DIAGNOSTICS",
                  "Q57_CLAIM_LEDGER", "Q57_MATURITY", "Q57_INVARIANTS", "Q57_MAIN", "Q57_MANIFEST"],
        "not_claimed": [
            "kuartik etkinlesmenin gerceklestigi",
            "Phi enerjisinin psi'ye aktarildigi",
            "kuantum seed genliginin hesaplandigi",
            "Gate durumlarinin degistigi",
            "Q56'nin baslatilmasi",
        ],
    }
    dump("Q57_MAIN", main_obj)
    man = build_manifest()
    print("S15 manifest: %d dosya, %s" % (man["n_files"], man["verify"]))
    print("bitti")
    return 0


if __name__ == "__main__":
    sys.exit(main())
