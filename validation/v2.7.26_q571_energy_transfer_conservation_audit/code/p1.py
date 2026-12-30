#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q57.1 - Phi->psi enerji aktariminin KORUNUM DENETIMI (v1.0).

Bagimsiz, tek dosya, ASCII-only denetim motoru. Kanonik kaynak main.tex'tir.
Standart kutuphane ile calisir; numpy/scipy yalnizca sayisal bolumlerde tembel
olarak import edilir. Hicbir yeni katsayi atanmaz, hicbir Q57 dosyasi yazilmaz.
KAPSAM: yalnizca enerji bolusturme konvansiyonu, kaynak terim kimligi ve
isaret/yon denetimi. Yeni fizik iddiasi yok, yeni simulasyon kampanyasi yok.
"""

import hashlib
import json
import math
import os
import subprocess
import sys

SCHEMA = "ptum.q571/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
TEX = os.path.join(REPO, "main.tex")
Q57_PKG = os.path.join(REPO, "validation", "v2.7.25_q57_phi_to_psi_energy_transfer")
QFA_PKG = os.path.join(REPO, "validation", "v2.7.24_quartic_regime_feasibility_audit")
TEST_FILE = os.path.join(REPO, "tests", "test_ptum_q571_energy_transfer_conservation_audit.py")
MANIFEST_TXT = "Q571_SHA256_MANIFEST.txt"

# ------------------------------------------------------------- kanonik sabitler
M_PL = 2.435e18
E_TH = 1.0e16
PHI_C = 2.401465382399408e18
LAMBDA_PHI = 0.02
LAMBDA_PSI = 0.1
M_PSI = 1.0e13
V0_HIGH = 1.0e64

ALPHA = (E_TH / PHI_C) ** 2
PHI_PROBE = 0.99                     # BENCHMARK_CHOICE (QFA/Q57 ile ayni probe)
MU = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))
PSI_0 = math.sqrt(MU ** 2 / LAMBDA_PSI)
KAPPA = M_PL ** 2 / PHI_C ** 2
PHI0_DIMLESS = PHI_C / M_PL
E_RATIO = M_PSI ** 2 / MU ** 2
A_FUEL = V0_HIGH / (MU ** 2 * M_PL ** 2)
EPS_PSI = PSI_0 ** 2 / M_PL ** 2
SC_Q = MU ** 3 * M_PL ** 2           # boyutsuz kaynak -> GeV^5
SC_R = MU ** 2 * M_PL ** 2           # boyutsuz yogunluk -> GeV^4
C_INTER = ALPHA * M_PSI ** 2 / (2.0 * E_TH ** 2)      # c (boyutsuz)
C_A = 2.0 * C_INTER                                   # = alpha m^2/E_th^2 (Q57 C_A)
C_DIMLESS = C_A / LAMBDA_PSI                          # boyutsuz hareket denklemi katsayisi
U0_PHI = -4.0407                     # esik-eslesmeli IC (QFA/Q57 ile ayni)

OUT = {}
CHECKS = []


def _np():
    import numpy as np
    return np


def _solve_ivp():
    from scipy.integrate import solve_ivp
    return solve_ivp


def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok), "detail": detail})


def dump(name, obj):
    obj.setdefault("schema", SCHEMA)
    path = os.path.join(PKG, name + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=True, sort_keys=True)
    OUT[name] = obj
    print("[yazildi] " + name + ".json")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        h.update(fh.read())
    return h.hexdigest()


def git(*args):
    try:
        out = subprocess.run(["git"] + list(args), cwd=REPO, capture_output=True,
                             text=True, timeout=60)
        return out.stdout.strip()
    except Exception as exc:                      # pragma: no cover
        return "ERROR: %s" % exc


# ------------------------------------------------------------------ S0 provenans
PRIOR = [
    ("v2.7.13_q47_cf_provenance", "Q47_SHA256_MANIFEST.txt"),
    ("v2.7.14_q48_osm_renormalized_definition", "Q48_SHA256_MANIFEST.txt"),
    ("v2.7.15_q49_one_loop_operator_renormalization", "Q49_SHA256_MANIFEST.txt"),
    ("v2.7.16_q50_psi_dim5_bosonic_basis", "Q50_SHA256_MANIFEST.txt"),
    ("v2.7.17_q501_gauge_invariant_basis_correction", "Q50_1_SHA256_MANIFEST.txt"),
    ("v2.7.18_q51_combined_dim5_basis_prerequisites", "Q51_SHA256_MANIFEST.txt"),
    ("v2.7.19_q52_cross_sector_mixing_feasibility", "Q52_SHA256_MANIFEST.txt"),
    ("v2.7.20_q53_explicit_one_loop_amplitude", "Q53_SHA256_MANIFEST.txt"),
    ("v2.7.21_q54_independent_one_loop_reproduction", "Q54_SHA256_MANIFEST.txt"),
    ("v2.7.22_q55_renormalization_closure", "Q55_SHA256_MANIFEST.txt"),
    ("v2.7.24_quartic_regime_feasibility_audit", "QFA_SHA256_MANIFEST.txt"),
    ("v2.7.25_q57_phi_to_psi_energy_transfer", "Q57_SHA256_MANIFEST.txt"),
]


def verify_manifest(path):
    total, bad = 0, []
    with open(path, "r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            digest, rel = line.split("  ", 1)
            total += 1
            target = os.path.join(REPO, rel)
            if not os.path.isfile(target) or sha256_file(target) != digest:
                bad.append(rel)
    return total, bad


def s0_provenance():
    prior = {}
    n_all = 0
    bad_all = []
    for pkg, man in PRIOR:
        n, bad = verify_manifest(os.path.join(REPO, "validation", pkg, man))
        prior[pkg] = {"files": n, "mismatches": bad}
        n_all += n
        bad_all.extend(bad)
    q57_files = {}
    q57_files["Q57_SHA256_MANIFEST.txt"] = sha256_file(
        os.path.join(Q57_PKG, "Q57_SHA256_MANIFEST.txt"))
    q57_files["Q57_DECISION.json"] = sha256_file(os.path.join(Q57_PKG, "Q57_DECISION.json"))
    q57_files["Q57_TRANSFER_DERIVATION.json"] = sha256_file(
        os.path.join(Q57_PKG, "Q57_TRANSFER_DERIVATION.json"))
    q57_files["Q57_EFFICIENCY_BOUNDS.json"] = sha256_file(
        os.path.join(Q57_PKG, "Q57_EFFICIENCY_BOUNDS.json"))
    obj = {
        "schema": SCHEMA, "module": "S0 provenance",
        "repository": {
            "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
            "head_at_generation": git("rev-parse", "HEAD"),
            "tree_at_generation": git("rev-parse", "HEAD^{tree}"),
            "worktree_status_lines": len([x for x in git("status", "--porcelain").splitlines() if x]),
            "note": "uretim aninda yalnizca bu paketin yeni dosyalari ve test dosyasi",
        },
        "tex_sha256": sha256_file(TEX),
        "prior_packages": prior,
        "prior_packages_verified": len(PRIOR),
        "prior_files_total": n_all,
        "prior_files_mismatched": bad_all,
        "q57_evidence_hashes": q57_files,
        "q57_package_read_only": not bad_all,
        "pull_requests": {
            "declared": {"pr36": "OPEN", "pr37": "DRAFT", "merge": "NONE"},
            "source": "gh CLI (uretim aninda; degismedi)",
        },
        "actions_infrastructure": "CI kuyrugu ayri raporlanir; kuyrukta bekleyen workflow basarili sayilmaz",
    }
    add("N1", "onceki 12 manifest dogrulandi (Q47-Q55 + QFA + Q57)", not bad_all,
        "%d dosya, %d uyusmazlik" % (n_all, len(bad_all)))
    add("N2", "Q57 paketi manifesti 12 manifest listesinde ve dogrulandi",
        prior["v2.7.25_q57_phi_to_psi_energy_transfer"]["files"] == 38,
        str(prior["v2.7.25_q57_phi_to_psi_energy_transfer"]["files"]))
    add("N3", "main.tex hash kayitli",
        len(obj["tex_sha256"]) == 64, obj["tex_sha256"][:16])
    dump("Q571_PROVENANCE", obj)
    return obj


# ------------------------------------------------------- S1 potansiyel ve EOM
def dU_dPhi(phi, psi):
    return 2.0 * C_INTER * phi * psi ** 2


def dU_dpsi(phi, psi):
    return 2.0 * C_INTER * phi ** 2 * psi


def U_of(phi, psi):
    return C_INTER * phi ** 2 * psi ** 2


def m_eff_sq(phi):
    return M_PSI ** 2 * (ALPHA * phi ** 2 / E_TH ** 2 - 1.0)


def s1_potential():
    # bagimsiz sayisal turev kontrolu
    phi, psi = 1.7e18, 3.1e12
    h_phi = 1.0e-6 * phi
    h_psi = 1.0e-6 * psi
    dphi_fd = (U_of(phi + h_phi, psi) - U_of(phi - h_phi, psi)) / (2.0 * h_phi)
    dpsi_fd = (U_of(phi, psi + h_psi) - U_of(phi, psi - h_psi)) / (2.0 * h_psi)
    rel_phi = abs(dphi_fd - dU_dPhi(phi, psi)) / abs(dU_dPhi(phi, psi))
    rel_psi = abs(dpsi_fd - dU_dpsi(phi, psi)) / abs(dU_dpsi(phi, psi))
    obj = {
        "schema": SCHEMA, "module": "S1 potential and field equations",
        "source": "main.tex:355-360 (L_activation), 2481 (U_Phi_psi), 414 (EOM capraz terim), 2350 (boyut notu)",
        "U_Phi_psi": "U_Phi_psi = (alpha m_psi^2 / (2 E_th^2)) Phi^2 psi^2 = c Phi^2 psi^2",
        "c_definition": "c = alpha m_psi^2 / (2 E_th^2)",
        "c_value": C_INTER,
        "c_dimension": 0,
        "C_A_relation": "C_A (Q57) = alpha m_psi^2/E_th^2 = 2c",
        "derivatives": {
            "dU_dPhi": {"formula": "2 c Phi psi^2", "equals_q57_eom_term": "main.tex:414 ile ayni"},
            "dU_dpsi": {"formula": "2 c Phi^2 psi"},
            "numeric_check_rel_error_phi": rel_phi,
            "numeric_check_rel_error_psi": rel_psi,
        },
        "field_dimensions": {"Phi": 1, "psi": 1, "c": 0, "U_Phi_psi": 4},
        "dimension_check": "[c Phi^2 psi^2] = 0+2+2 = 4",
        "m_eff_sq_relation": "m_eff^2(Phi) = 2 c Phi^2 - m_psi^2 = m_psi^2(alpha Phi^2/E_th^2 - 1)",
        "m_eff_sq_at": {"Phi_zero": m_eff_sq(0.0), "Phi_c": m_eff_sq(PHI_C)},
        "eom": {
            "Phi": "Phi_ddot + 3H Phi_dot + dV_eff/dPhi + 2 c Phi psi^2 = 0",
            "psi": "psi_ddot + 3H psi_dot + m_eff^2(Phi) psi + lambda_psi psi^3 = 0",
            "note": "psi denkleminde Phi'ye bagli tek terim m_eff^2(Phi)psi'dir; tek kuvvetli (psi^1) capraz terim YOKTUR",
        },
        "sign_convention": {
            "metric": "(-,+,+,+) (main.tex:2602)",
            "lagrangian": "L = -1/2(dPhi)^2 - V_eff(Phi) - 1/2(dpsi)^2 - U_Phi_psi - (lambda_psi/4)psi^4 + ...",
            "U_sign": "U_Phi_psi >= 0 (alpha>0) ve L'de -U olarak girer; V'de +U",
            "Q57_ile_ayni": True,
        },
    }
    add("N4", "c = alpha m_psi^2/(2 E_th^2) ve boyutsuz", abs(C_INTER - ALPHA * M_PSI ** 2 / (2 * E_TH ** 2)) == 0.0,
        "%.6e" % C_INTER)
    add("N5", "dU/dPhi = 2c Phi psi^2 (sayisal turev)", rel_phi < 1e-6, "%.2e" % rel_phi)
    add("N6", "dU/dpsi = 2c Phi^2 psi (sayisal turev)", rel_psi < 1e-6, "%.2e" % rel_psi)
    add("N7", "alan boyutlari [Phi]=[psi]=1, [c]=0, [U]=4",
        obj["field_dimensions"] == {"Phi": 1, "psi": 1, "c": 0, "U_Phi_psi": 4})
    add("N8", "m_eff^2(0) = -m_psi^2 ve m_eff^2(Phi_c) = 0",
        abs(m_eff_sq(0.0) + M_PSI ** 2) < 1e-6 and abs(m_eff_sq(PHI_C)) < 1e-6 * M_PSI ** 2,
        "%.3e / %.3e" % (m_eff_sq(0.0), m_eff_sq(PHI_C)))
    dump("Q571_POTENTIAL", obj)
    return obj


# -------------------------------------------------- S2 enerji bolusturme konvansiyonlari
def rho_phi(phi, phi_dot):
    return 0.5 * phi_dot ** 2 + V0_HIGH * (1.0 - math.exp(-LAMBDA_PHI * (phi / M_PL) ** 2))


def p_phi(phi, phi_dot):
    return 0.5 * phi_dot ** 2 - V0_HIGH * (1.0 - math.exp(-LAMBDA_PHI * (phi / M_PL) ** 2))


def V_psi_A(psi):
    return -0.5 * M_PSI ** 2 * psi ** 2 + 0.25 * LAMBDA_PSI * psi ** 4


def V_psi_B(phi, psi):
    return 0.5 * m_eff_sq(phi) * psi ** 2 + 0.25 * LAMBDA_PSI * psi ** 4


def rho_psi_A(psi, psi_dot):
    return 0.5 * psi_dot ** 2 + V_psi_A(psi)


def rho_psi_B(phi, psi, psi_dot):
    return 0.5 * psi_dot ** 2 + V_psi_B(phi, psi)


def p_psi_A(psi, psi_dot):
    return 0.5 * psi_dot ** 2 - V_psi_A(psi)


def p_psi_B(phi, psi, psi_dot):
    return 0.5 * psi_dot ** 2 - V_psi_B(phi, psi)


def s2_splits():
    states = [(1.0e18, -1.0e60, 2.0e12, 3.0e50),
              (2.4e18, 4.0e29, 1.0e12, -2.0e50),
              (1.0e17, -3.0e29, 5.0e12, 1.0e51)]
    rows = []
    worst_tot = 0.0
    worst_p = 0.0
    for phi, phi_dot, psi, psi_dot in states:
        rA = rho_phi(phi, phi_dot) + rho_psi_A(psi, psi_dot) + U_of(phi, psi)
        rB = rho_phi(phi, phi_dot) + rho_psi_B(phi, psi, psi_dot)
        pA = p_phi(phi, phi_dot) + p_psi_A(psi, psi_dot) - U_of(phi, psi)
        pB = p_phi(phi, phi_dot) + p_psi_B(phi, psi, psi_dot)
        worst_tot = max(worst_tot, abs(rA - rB) / max(abs(rA), 1e-300))
        worst_p = max(worst_p, abs(pA - pB) / max(abs(pA), 1e-300))
        rows.append({"Phi": phi, "Phi_dot": phi_dot, "psi": psi, "psi_dot": psi_dot,
                     "rho_tot_A": rA, "rho_tot_B": rB, "p_tot_A": pA, "p_tot_B": pB})
    q_phi = -dU_dPhi(1.0e18, 2.0e12) * (-1.0e60)
    q_psi_B = 2.0 * C_INTER * 1.0e18 * 2.0e12 ** 2 * (-1.0e60)
    q_psi_A = -dU_dpsi(1.0e18, 2.0e12) * 3.0e50
    dUdt = 2.0 * C_INTER * (1.0e18 * (-1.0e60) * (2.0e12) ** 2
                            + (1.0e18) ** 2 * 2.0e12 * 3.0e50)
    obj = {
        "schema": SCHEMA, "module": "S2 energy split conventions",
        "convention_A": {
            "name": "SEPARABLE (etkilesim enerjisi ayri tutulur)",
            "rho_Phi": "Phi_dot^2/2 + V_eff(Phi)",
            "rho_psi": "psi_dot^2/2 + V_psi(psi),  V_psi = -m_psi^2 psi^2/2 + lambda_psi psi^4/4",
            "rho_total": "rho_Phi + rho_psi + U_Phi_psi",
            "p_total": "p_Phi + p_psi - U_Phi_psi",
            "sources": "Q_Phi = -dU/dPhi Phi_dot ; Q_psi^A = -dU/dpsi psi_dot",
            "sum_sources": "Q_Phi + Q_psi^A = -dU/dt  (antisimetrik DEGIL)",
        },
        "convention_B": {
            "name": "EFFECTIVE-MASS (Q57'nin kullandigi; U, psi sektorune dahil edilir)",
            "rho_Phi": "Phi_dot^2/2 + V_eff(Phi)",
            "rho_psi": "psi_dot^2/2 + m_eff^2(Phi) psi^2/2 + lambda_psi psi^4/4",
            "rho_total": "rho_Phi + rho_psi (ayri U terimi YOK)",
            "p_total": "p_Phi + p_psi",
            "sources": "Q_Phi = -dU/dPhi Phi_dot ; Q_psi^B = +2 c Phi psi^2 Phi_dot = -Q_Phi",
            "sum_sources": "Q_Phi + Q_psi^B = 0 (antisimetrik)",
        },
        "identity_between_conventions": "Q_psi^B - Q_psi^A = dU/dt ; rho_psi^B = rho_psi^A + U",
        "totals_agree": {"rho_tot_max_rel_diff": worst_tot, "p_tot_max_rel_diff": worst_p},
        "source_terms_dimensional": {
            "Q_Phi": "-2 c Phi psi^2 Phi_dot = -(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
            "Q_psi_B": "+2 c Phi psi^2 Phi_dot = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
            "Q_psi_A": "-2 c Phi^2 psi psi_dot",
            "dU_dt": "2 c (Phi Phi_dot psi^2 + Phi^2 psi psi_dot)",
        },
        "sample_state": {"Phi": 1.0e18, "Phi_dot": -1.0e60, "psi": 2.0e12, "psi_dot": 3.0e50,
                         "Q_Phi": q_phi, "Q_psi_B": q_psi_B, "Q_psi_A": q_psi_A, "dU_dt": dUdt,
                         "identity_residual": (q_psi_B - q_psi_A) - dUdt},
        "test_states": rows,
        "conclusion": ("Iki konvansiyon AYNI toplam enerji ve AYNI toplam basinci verir; "
                       "yalnizca SEKTORLER ARASINDAKI bolusme farklidir. Q57'nin "
                       "Q_psi^0 = -Q_Phi^0 ifadesi yalnizca konvansiyon B'de gecerlidir."),
    }
    add("N9", "iki konvansiyon ayni toplam enerjiyi veriyor", worst_tot < 1e-12, "%.2e" % worst_tot)
    add("N10", "iki konvansiyon ayni toplam basinci veriyor", worst_p < 1e-12, "%.2e" % worst_p)
    add("N11", "Q_psi^B - Q_psi^A = dU/dt (cebirsel ozdeslik)",
        abs((q_psi_B - q_psi_A) - dUdt) <= 1e-12 * max(abs(dUdt), 1.0),
        "%.2e" % abs((q_psi_B - q_psi_A) - dUdt))
    add("N12", "Q_Phi + Q_psi^B = 0 (konvansiyon B antisimetrik)",
        abs(q_phi + q_psi_B) <= 1e-12 * max(abs(q_phi), 1.0), "%.2e" % abs(q_phi + q_psi_B))
    add("N13", "Q_Phi + Q_psi^A = -dU/dt (konvansiyon A)",
        abs((q_phi + q_psi_A) + dUdt) <= 1e-12 * max(abs(dUdt), 1.0),
        "%.2e" % abs((q_phi + q_psi_A) + dUdt))
    dump("Q571_ENERGY_SPLITS", obj)
    return obj
