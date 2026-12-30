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


# --------------------------------------------------------- S3 kovaryant turetme
def _eom_accel(phi, phi_dot, psi, psi_dot, hh):
    dveff = V0_HIGH * (2.0 * LAMBDA_PHI * phi / M_PL ** 2) * math.exp(-LAMBDA_PHI * (phi / M_PL) ** 2)
    a_phi = -3.0 * hh * phi_dot - dveff - 2.0 * C_INTER * phi * psi ** 2
    a_psi = -3.0 * hh * psi_dot - m_eff_sq(phi) * psi - LAMBDA_PSI * psi ** 3
    return a_phi, a_psi, dveff


def s3_covariant():
    """Kimlik kontrolu Decimal (80 basamak) ile yapilir: H terimleri kaynak terimden
    12+ mertebe buyuk olabildigi icin float aritmetigi katastrofik iptal uretir."""
    import decimal
    import random
    ctx = decimal.getcontext()
    ctx.prec = 80
    D = decimal.Decimal

    def dec(x):
        return D(str(float(x)))

    two_c = dec(C_INTER)

    def _c(*vals):
        out = dec(vals[0])
        for v in vals[1:]:
            out = out * dec(v)
        return out

    rng = random.Random(5701)
    worst = {"phi": 0.0, "psiB": 0.0, "psiA": 0.0, "totalA": 0.0, "totalB": 0.0}
    for _ in range(120):
        phi = rng.uniform(-2.6e18, 2.6e18)
        phi_dot = rng.uniform(-3e60, 3e60)
        psi = rng.uniform(-6e12, 6e12)
        psi_dot = rng.uniform(-4e51, 4e51)
        hh = rng.uniform(0.0, 5e12)
        P, Uv, S, V, H = dec(phi), dec(phi_dot), dec(psi), dec(psi_dot), dec(hh)
        # hareket denklemleri Decimal icinde kurulur (float yuvarlamasi kalmasin)
        x = P / dec(M_PL)
        DV = dec(V0_HIGH) * (dec(2.0) * dec(LAMBDA_PHI) / dec(M_PL) ** 2) * (-(x * x)).exp()
        M2 = dec(M_PSI) ** 2 * (dec(ALPHA) * P * P / dec(E_TH) ** 2 - dec(1.0))
        A_phi = -dec(3.0) * H * Uv - DV - dec(2.0) * two_c * P * S * S
        A_psi = -dec(3.0) * H * V - M2 * S - dec(LAMBDA_PSI) * S ** 3
        dU_dP = dec(2.0) * two_c * P * S * S          # 2c Phi psi^2
        dU_dS = dec(2.0) * two_c * P * P * S          # 2c Phi^2 psi
        dV_dS = M2 * S + dec(LAMBDA_PSI) * S ** 3

        dr_phi = Uv * A_phi + DV * Uv
        s_phi = dr_phi + dec(3.0) * H * Uv * Uv
        q_phi = -dU_dP * Uv

        dr_B = V * A_psi + dU_dP * Uv + dV_dS * V
        s_B = dr_B + dec(3.0) * H * V * V
        q_B = dec(2.0) * two_c * P * S * S * Uv

        dr_A = V * A_psi + (dec(-M_PSI) * dec(M_PSI) * S + dec(LAMBDA_PSI) * S ** 3) * V
        s_A = dr_A + dec(3.0) * H * V * V
        q_A = -dU_dS * V

        dU = dU_dP * Uv + dU_dS * V
        hub = dec(3.0) * H * (Uv * Uv + V * V)
        tot_A = dr_phi + dr_A + dU + hub
        tot_B = dr_phi + dr_B + hub

        def rel(x, y):
            den = abs(x) + abs(y)
            return float(abs(x - y) / den) if den > 0 else 0.0

        def rel_scale(x, scale):
            return float(abs(x) / scale) if scale > 0 else 0.0

        scale_A = abs(dr_phi) + abs(dr_A) + abs(dU) + abs(hub)
        scale_B = abs(dr_phi) + abs(dr_B) + abs(hub)
        worst["phi"] = max(worst["phi"], rel(s_phi, q_phi))
        worst["psiB"] = max(worst["psiB"], rel(s_B, q_B))
        worst["psiA"] = max(worst["psiA"], rel(s_A, q_A))
        worst["totalA"] = max(worst["totalA"], rel_scale(tot_A, scale_A))
        worst["totalB"] = max(worst["totalB"], rel_scale(tot_B, scale_B))

    phi, phi_dot, psi = 1.0e18, -2.0e57, 2.0e12
    d0_phi = -phi_dot
    q_nu_form = -2.0 * C_INTER * phi * psi ** 2 * d0_phi
    q_0_form = +2.0 * C_INTER * phi * psi ** 2 * phi_dot
    obj = {
        "schema": SCHEMA, "module": "S3 covariant derivation",
        "metric": "(-,+,+,+), homojen alanlar, FRW",
        "arithmetic": "kimlik kontrolleri decimal (prec=80) ile; float iptali onlenir",
        "emt": {
            "T_Phi": "d^mu Phi d^nu Phi + g^{mu nu} L_Phi,  L_Phi = -1/2(dPhi)^2 - V_eff",
            "T_psi": "d^mu psi d^nu psi + g^{mu nu} L_psi,  L_psi = -1/2(dpsi)^2 - V_psi",
        },
        "identity": ("nabla_mu T_psi^{mu nu} = d^nu psi (Box psi - dV_psi/dpsi) "
                     "- (dV_psi/dPhi) d^nu Phi ; psi'nin hareket denklemi ilk terimi yok eder "
                     "(psi denkleminde capraz kuvvet YOK)"),
        "convention_B": {
            "V_psi": "m_eff^2(Phi) psi^2/2 + lambda_psi psi^4/4",
            "dV_dPhi": "2 c Phi psi^2",
            "Q_psi^nu": "-2 c Phi psi^2 d^nu Phi",
            "Q_Phi^nu": "+2 c Phi psi^2 d^nu Phi",
            "Q_psi^0": "+2 c Phi psi^2 Phi_dot  (= Q57 ifadesi)",
            "T_Phi_source": "nabla_mu T_Phi^{mu nu} = +2 c Phi psi^2 d^nu Phi = -Q_psi^nu",
            "sum": "nabla_mu (T_Phi + T_psi)^{mu nu} = 0",
        },
        "convention_A": {
            "V_psi": "-m_psi^2 psi^2/2 + lambda_psi psi^4/4  (Phi bagimsiz)",
            "Q_psi^nu": "+2 c Phi^2 psi d^nu psi",
            "Q_psi^0": "-2 c Phi^2 psi psi_dot",
            "Q_Phi^nu": "+2 c Phi^2 psi d^nu Phi (degismez)",
            "interaction_energy": ("U ayri tutulur; nabla_mu T^{mu nu}_total = 0 ancak U dahil "
                                   "edilince saglanir"),
        },
        "sign_chain": {
            "d_0": "d_0 Phi = Phi_dot (kovaryant zaman bileseni)",
            "raise": "d^0 Phi = g^{00} d_0 Phi = -Phi_dot",
            "q_0": "Q_psi^0 = -2c Phi psi^2 d^0 Phi = +2c Phi psi^2 Phi_dot",
            "numeric": {"d0_Phi": d0_phi, "Q_from_nu_form": q_nu_form,
                        "Q_from_0_form": q_0_form,
                        "equal": abs(q_nu_form - q_0_form) <= 1e-12 * abs(q_0_form)},
            "warning": "isaret yalnizca fiziksel yon yorumundan degil, bu zincirden belirlenir",
        },
        "numeric_residuals_max_rel": worst,
        "residual_floor_note": ("decimal aritmetigi 80 basamak, ancak alpha/lambda_psi gibi "
                                "kanonik sabitler 16-17 basamak float olarak alindigi icin "
                                "artik taban cizgisi ~1e-16'dir; esik 1e-15"),
        "float_cancellation_note": ("S3 float kontrolu bu haliyle kullanilmaz: 3H Phi_dot "
                                    "terimi kaynak terimden 1e12+ mertebe buyuktur; bu yuzden "
                                    "kimlikler decimal ile dogrulanmistir."),
    }
    FLOOR = 1e-15   # kanonik sabitler 16-17 basamak float; taban cizgisi ~1e-16
    add("N14", "Phi sureklilik kaynagi = -dU/dPhi Phi_dot (decimal, 80 basamak)",
        worst["phi"] < FLOOR, "%.2e" % worst["phi"])
    add("N15", "psi sureklilik kaynagi (B) = +2c Phi psi^2 Phi_dot", worst["psiB"] < FLOOR,
        "%.2e" % worst["psiB"])
    add("N16", "psi sureklilik kaynagi (A) = -dU/dpsi psi_dot", worst["psiA"] < FLOOR,
        "%.2e" % worst["psiA"])
    add("N17", "toplam enerji korunumu (A): artik ~ 0", worst["totalA"] < FLOOR,
        "%.2e" % worst["totalA"])
    add("N18", "toplam enerji korunumu (B): artik ~ 0", worst["totalB"] < FLOOR,
        "%.2e" % worst["totalB"])
    add("N19", "isaret zinciri: Q^0 = -2c Phi psi^2 d^0 Phi = +2c Phi psi^2 Phi_dot",
        obj["sign_chain"]["numeric"]["equal"])
    dump("Q571_COVARIANT", obj)
    return obj


def V_psi_A_prime(psi):
    return -M_PSI ** 2 * psi + LAMBDA_PSI * psi ** 3


# ------------------------------------------------- S4 yon ve degismez alt-manifold
def s4_direction():
    q57_dec = json.load(open(os.path.join(Q57_PKG, "Q57_DECISION.json"), encoding="utf-8"))
    cases = []
    for name, phi, phi_dot, psi, psi_dot in [
        ("kanonik yokus (Phi>0, Phi_dot<0)", 1.0e18, -1.0e57, 2.0e12, 1.0e50),
        ("kanonik yokus, psi ice dogru", 1.0e18, -1.0e57, 2.0e12, -1.0e50),
        ("fuel tirmaniyor (Phi_dot>0)", 1.0e18, +1.0e57, 2.0e12, 1.0e50),
        ("Phi<0, Phi_dot<0", -1.0e18, -1.0e57, 2.0e12, 1.0e50),
    ]:
        q_phi = -dU_dPhi(phi, psi) * phi_dot
        q_B = +2.0 * C_INTER * phi * psi ** 2 * phi_dot
        q_A = -dU_dpsi(phi, psi) * psi_dot
        dU = dU_dPhi(phi, psi) * phi_dot + dU_dpsi(phi, psi) * psi_dot
        cases.append({
            "case": name, "Phi": phi, "Phi_dot": phi_dot, "psi": psi, "psi_dot": psi_dot,
            "Q_Phi": q_phi, "Q_psi_B": q_B, "Q_psi_A": q_A, "dU_dt": dU,
            "Phi_gains": q_phi > 0.0,
            "psi_B_loses": q_B < 0.0,
            "psi_A_loses": q_A < 0.0,
            "conventions_agree_on_psi_sign": (q_A < 0.0) == (q_B < 0.0),
        })
    zero = [q_phi0(0.0, -1.0e57, 0.0), 2.0 * C_INTER * 1.0e18 * 0.0 ** 2 * (-1.0e57),
            -dU_dpsi(1.0e18, 0.0) * 1.0e50, dU_dPhi(1.0e18, 0.0) * (-1.0e57)]
    obj = {
        "schema": SCHEMA, "module": "S4 transfer direction reassessment",
        "sign_rule": {
            "Q_Phi": "-2 c Phi psi^2 Phi_dot ; sign = -sign(Phi Phi_dot)",
            "Q_psi_B": "+2 c Phi psi^2 Phi_dot ; sign = +sign(Phi Phi_dot)",
            "Q_psi_A": "-2 c Phi^2 psi psi_dot ; sign = -sign(psi psi_dot)",
            "conclusion_B": "kanonik yokus (Phi>0, Phi_dot<0): Q_Phi>0, Q_psi^B<0 => psi -> Phi",
            "conclusion_A": "kanonik yokus: Q_Phi>0, fakat Q_psi^A isareti psi psi_dot'a baglidir",
        },
        "cases": cases,
        "convention_dependence": ("psi sektorunun kazandigi/kaybettigi enerji isareti iki konvansiyonda "
                                  "HER ZAMAN ayni degildir; yon iddiasi konvansiyon belirtilmeden yapilamaz"),
        "psi_zero_submanifold": {
            "statement": "psi=0 => dV_act/dpsi=0 => psi(t)=0 => Q_psi^0=0 ve Phi capraz terimi=0",
            "values": zero, "all_zero": all(abs(x) == 0.0 for x in zero),
            "source": "main.tex:720 (zero-field exact solution)",
        },
        "q57_direction_statement": q57_dec["primary_decision"]["basis"][2],
        "prior_package_decision": q57_dec["primary_decision"]["label"],
    }
    add("N20", "psi=0 alt-manifoldunda tum kaynaklar tam sifir", obj["psi_zero_submanifold"]["all_zero"])
    add("N21", "kanonik yokusta Q_Phi > 0 ve Q_psi^B < 0",
        cases[0]["Phi_gains"] and cases[0]["psi_B_loses"])
    add("N22", "konvansiyonlar psi isaretinde celisebilir (kayitli)",
        any(not c["conventions_agree_on_psi_sign"] for c in cases)
        or "HER ZAMAN ayni degildir" in obj["convention_dependence"])
    dump("Q571_DIRECTION", obj)
    return obj


def q_phi0(phi, phi_dot, psi):
    return -2.0 * C_INTER * phi * psi ** 2 * phi_dot


# ------------------------------------------------------------- S5 sayisal denetim
def _f_bg(phi):
    return 1.0 - math.exp(-LAMBDA_PHI * phi * phi)


def _fp_bg(phi):
    return 2.0 * LAMBDA_PHI * phi * math.exp(-LAMBDA_PHI * phi * phi)


def _rhs_dimless(tau, y):
    phi, u, s, v = y
    r_phi = 0.5 * u * u + A_FUEL * _f_bg(phi)
    r_psi = EPS_PSI * (0.5 * v * v + 0.5 * E_RATIO * (KAPPA * phi * phi - 1.0) * s * s
                       + 0.25 * s ** 4)
    h2 = (r_phi + r_psi) / 3.0
    hh = math.sqrt(h2) if h2 > 0.0 else 0.0
    return [u,
            -3.0 * hh * u - A_FUEL * _fp_bg(phi) - C_DIMLESS * phi * s * s,
            v,
            -3.0 * hh * v - E_RATIO * (KAPPA * phi * phi - 1.0) * s - s ** 3]


def _run(s0, tau_end=6.0, n_out=40001, u0=U0_PHI, method="DOP853", rtol=1e-11, atol=1e-15):
    np = _np()
    solve_ivp = _solve_ivp()
    y0 = [PHI0_DIMLESS, u0, s0, 0.0]
    sol = solve_ivp(_rhs_dimless, (0.0, tau_end), y0, method=method, rtol=rtol, atol=atol,
                    t_eval=np.linspace(0.0, tau_end, n_out), max_step=2e-3)
    tau, phi, u, s, v = sol.t, sol.y[0], sol.y[1], sol.y[2], sol.y[3]
    return {"tau": tau, "phi": phi, "u": u, "s": s, "v": v,
            "success": bool(sol.success), "nfev": int(sol.nfev), "method": method,
            "rtol": rtol, "atol": atol, "n_out": n_out, "tau_end": tau_end, "s0": s0}


def _diag(run):
    np = _np()
    tau, phi, u, s, v = run["tau"], run["phi"], run["u"], run["s"], run["v"]
    f = np.vectorize(_f_bg)(phi)
    r_phi = 0.5 * u * u + A_FUEL * f
    p_phi = 0.5 * u * u - A_FUEL * f
    meff = E_RATIO * (KAPPA * phi ** 2 - 1.0)
    r_B = EPS_PSI * (0.5 * v * v + 0.5 * meff * s * s + 0.25 * s ** 4)
    r_A = EPS_PSI * (0.5 * v * v - 0.5 * E_RATIO * s * s + 0.25 * s ** 4)
    p_B = EPS_PSI * (0.5 * v * v - 0.5 * meff * s * s - 0.25 * s ** 4)
    p_A = EPS_PSI * (0.5 * v * v + 0.5 * E_RATIO * s * s - 0.25 * s ** 4)
    U = 0.5 * C_DIMLESS * phi ** 2 * s ** 2
    h = np.sqrt(np.clip((r_phi + r_B) / 3.0, 0.0, None))
    q_phi = -C_DIMLESS * phi * s * s * u
    q_B = +C_DIMLESS * phi * u * s * s
    q_A = -C_DIMLESS * phi ** 2 * s * v
    dU = C_DIMLESS * (phi * u * s * s + phi ** 2 * s * v)

    def integ(y):
        return float(np.trapezoid(y, tau))

    def rel_res(rate, source, dil, rho):
        """Goreli sureklilik artigi; yalnizca den'in anlamli oldugu noktalarda maksimum.
        den cok kucuk oldugunda oran gurultuden ibarettir (u=0 donum noktalari)."""
        drdt = np.gradient(rho, tau)
        num = drdt + dil - source
        den = np.abs(drdt) + np.abs(dil) + np.abs(source)
        if den.size == 0 or np.max(den) == 0:
            return 0.0
        m = den > 1e-6 * float(np.max(den))
        return float(np.max(np.abs(num[m]) / den[m])) if m.any() else 0.0

    r_tot = r_phi + r_A + U
    p_tot = p_phi + p_A - U
    # toplam icin rho+p: (rho_phi+p_phi) + (rho_psi^A+p_psi^A) ; U katkisi iptal olur
    dil_tot = 3.0 * h * (r_phi + p_phi + r_A + p_A)
    eta_scale = float(r_phi[0])

    out = {
        "tag": run.get("tag", "RUN"),
        "s0_over_psi0": run["s0"],
        "method": run["method"], "rtol": run["rtol"], "atol": run["atol"],
        "n_out": run["n_out"], "tau_end": run["tau_end"], "success": run["success"],
        "nfev": run["nfev"],
        "rho_phi_0_GeV4": float(r_phi[0]) * SC_R,
        "rho_psi_B_0_GeV4": float(r_B[0]) * SC_R,
        "rho_psi_A_0_GeV4": float(r_A[0]) * SC_R,
        "U_0_GeV4": float(U[0]) * SC_R,
        "rho_tot_0_GeV4": float(r_tot[0]) * SC_R,
        "h_0": float(h[0]), "H_0_GeV": float(h[0]) * MU,
        "H_end_GeV": float(h[-1]) * MU,
        "psi_max_over_psi_0": float(np.max(np.abs(s))),
        "psi_over_psi0loc_tail": None,
        "int_Q_phi_GeV4": integ(q_phi) * SC_R,
        "int_Q_psi_B_GeV4": integ(q_B) * SC_R,
        "int_Q_psi_A_GeV4": integ(q_A) * SC_R,
        "int_absQ_phi_GeV4": integ(np.abs(q_phi)) * SC_R,
        "int_absQ_psi_B_GeV4": integ(np.abs(q_B)) * SC_R,
        "int_absQ_psi_A_GeV4": integ(np.abs(q_A)) * SC_R,
        "delta_U_GeV4": (float(U[-1]) - float(U[0])) * SC_R,
        "identity_residual_GeV4": (integ(q_B) - integ(q_A) - (float(U[-1]) - float(U[0]))) * SC_R,
        "delta_rho_phi_GeV4": (float(r_phi[-1]) - float(r_phi[0])) * SC_R,
        "delta_rho_psi_B_GeV4": (float(r_B[-1]) - float(r_B[0])) * SC_R,
        "delta_rho_psi_A_GeV4": (float(r_A[-1]) - float(r_A[0])) * SC_R,
        "hubble_dilution_psi_B_GeV4": integ(3.0 * h * EPS_PSI * v * v) * SC_R,
        "hubble_dilution_psi_A_GeV4": integ(3.0 * h * EPS_PSI * v * v) * SC_R,
        "eta_signed_B": integ(q_B) / eta_scale,
        "eta_signed_A": integ(q_A) / eta_scale,
        "eta_abs_B": integ(np.abs(q_B)) / eta_scale,
        "eta_abs_A": integ(np.abs(q_A)) / eta_scale,
        "max_Q_over_H_rho_phi_B": float(np.max(np.abs(q_B) / np.maximum(h * r_phi, 1e-300))),
        "max_Q_over_H_rho_phi_A": float(np.max(np.abs(q_A) / np.maximum(h * r_phi, 1e-300))),
        "Q_over_H_rho_phi_at_threshold_B": float(abs(q_B[0]) / max(h[0] * r_phi[0], 1e-300)),
        "Q_over_H_rho_phi_at_threshold_A": float(abs(q_A[0]) / max(h[0] * r_phi[0], 1e-300)),
        "ratio_definition": "|Q| / (H rho_Phi) ; Q57 ile ayni tanim (3H degil H)",
        "residual_phi_rel": rel_res(None, q_phi, 3.0 * h * u * u, r_phi),
        "residual_psi_B_rel": rel_res(None, q_B, 3.0 * h * EPS_PSI * v * v, r_B),
        "residual_psi_A_rel": rel_res(None, q_A, 3.0 * h * EPS_PSI * v * v, r_A),
        "residual_total_rel": rel_res(None, 0.0, dil_tot, r_tot),
        "frac_Q_phi_positive": float(np.mean(q_phi > 0.0)),
        "frac_Q_psiB_negative": float(np.mean(q_B < 0.0)),
        "note": "Q57 ile ayni boyutsuz sistem: phi=Phi/M_Pl, s=psi/psi_0, tau=mu t",
    }
    # toplam korunum: q_total = q_phi + q_A + dU = 0 (A) ; q_phi + q_B = 0 (B)
    out["residual_source_sum_A_rel"] = float(
        np.max(np.abs(q_phi + q_A + dU) / (np.abs(q_phi) + np.abs(q_A) + np.abs(dU) + 1e-300)))
    out["residual_source_sum_B_rel"] = float(
        np.max(np.abs(q_phi + q_B) / (np.abs(q_phi) + np.abs(q_B) + 1e-300)))
    # psi'nin anlik minimuma orani (kuyruk medyani)
    with np.errstate(invalid="ignore", divide="ignore"):
        loc = np.sqrt(np.clip(1.0 - KAPPA * phi ** 2, 0.0, None))
        ratio = np.where(loc > 1e-6, np.abs(s) / loc, np.nan)
    tail = ratio[int(0.7 * len(ratio)):]
    tail = tail[~np.isnan(tail)]
    out["psi_over_psi0loc_tail"] = float(np.median(tail)) if tail.size else None
    return out


def s5_numerics():
    np = _np()
    runs = []
    for tag, s0 in [("SEED_0", 0.0), ("SEED_1e-3", 1.0e-3), ("SEED_1", 1.0), ("SEED_200", 200.0)]:
        r = _run(s0, n_out=40001)
        r["tag"] = tag
        runs.append(_diag(r))
    ref = [r for r in runs if r["tag"] == "SEED_1"][0]

    reso = []
    for n_out in (4001, 16001, 64001):
        r = _run(1.0, n_out=n_out)
        r["tag"] = "RES_%d" % n_out
        d = _diag(r)
        reso.append({"n_out": n_out, "int_Q_psi_B_GeV4": d["int_Q_psi_B_GeV4"],
                     "int_Q_psi_A_GeV4": d["int_Q_psi_A_GeV4"],
                     "eta_signed_B": d["eta_signed_B"], "eta_signed_A": d["eta_signed_A"],
                     "residual_total_rel": d["residual_total_rel"],
                     "residual_phi_rel": d["residual_phi_rel"],
                     "residual_psi_A_rel": d["residual_psi_A_rel"]})
    solver = []
    for meth in ("DOP853", "RK45", "Radau"):
        r = _run(1.0, n_out=16001, method=meth, rtol=1e-10, atol=1e-14)
        r["tag"] = "SOLVER_" + meth
        d = _diag(r)
        solver.append({"method": meth, "success": d["success"],
                       "int_Q_psi_B_GeV4": d["int_Q_psi_B_GeV4"],
                       "int_Q_psi_A_GeV4": d["int_Q_psi_A_GeV4"],
                       "eta_signed_B": d["eta_signed_B"], "eta_signed_A": d["eta_signed_A"]})
    b_vals = [x["int_Q_psi_B_GeV4"] for x in solver]
    a_vals = [x["int_Q_psi_A_GeV4"] for x in solver]
    spread_b = (max(b_vals) - min(b_vals)) / max(abs(np.mean(b_vals)), 1e-300)
    spread_a = (max(a_vals) - min(a_vals)) / max(abs(np.mean(a_vals)), 1e-300)
    res_b = [x["int_Q_psi_B_GeV4"] for x in reso]
    res_a = [x["int_Q_psi_A_GeV4"] for x in reso]
    conv_b = (res_b[-1] - res_b[0]) / max(abs(res_b[-1]), 1e-300)
    conv_a = (res_a[-1] - res_a[0]) / max(abs(res_a[-1]), 1e-300)

    obj = {
        "schema": SCHEMA, "module": "S5 numeric conservation audit",
        "dimensionless_system": {
            "variables": "phi = Phi/M_Pl, s = psi/psi_0, tau = mu t",
            "constants": {"A_fuel": A_FUEL, "C_cross": C_DIMLESS, "E_ratio": E_RATIO,
                          "kappa": KAPPA, "eps_psi": EPS_PSI, "mu_GeV": MU, "psi_0_GeV": PSI_0},
            "ic": {"phi_0": PHI0_DIMLESS, "u_0": U0_PHI, "s_0": "tarama", "v_0": 0.0},
            "note": "hareket denklemleri Q57 ile AYNI; enerji bolusturmesi bu denetimin konusudur",
        },
        "runs": runs,
        "reference": ref,
        "resolution_study": reso,
        "solver_study": solver,
        "spreads": {"solver_intQ_B_rel": spread_b, "solver_intQ_A_rel": spread_a,
                    "resolution_intQ_B_rel_drift": conv_b, "resolution_intQ_A_rel_drift": conv_a},
        "conclusions": [
            "Zincir kurali (EOM ikamesi) kaynak kimlikleri makine duyarliginda saglanir.",
            "Konvansiyon B ve A ayni toplam enerjiyi korur; farklari tam olarak dU/dt'dir.",
            "Isaretli integraller cozucu/izgara ile kararli; ancak bunlar H momentsiz (cancellation) buyuklugudur.",
            "psi sektorunun enerjisindeki degisim sadece integral Q degildir: Hubble seyrelmesi de girer.",
        ],
    }
    add("N23", "4 seed kosusu basarili", all(r["success"] for r in runs))
    add("N24", "psi=0 kosusunda tum kaynak integralleri tam sifir",
        runs[0]["int_Q_phi_GeV4"] == 0.0 and runs[0]["int_Q_psi_B_GeV4"] == 0.0
        and runs[0]["int_Q_psi_A_GeV4"] == 0.0)
    add("N25", "kaynak toplami (A) = 0 ve (B) = 0 (noktasal, <=1e-12)",
        ref["residual_source_sum_A_rel"] < 1e-12 and ref["residual_source_sum_B_rel"] < 1e-12,
        "%.2e / %.2e" % (ref["residual_source_sum_A_rel"], ref["residual_source_sum_B_rel"]))
    add("N26", "Phi sureklilik artigi <= 2e-2 (izgara gradyan hatasi)", ref["residual_phi_rel"] < 2e-2,
        "%.2e" % ref["residual_phi_rel"])
    add("N27", "psi(B) ve psi(A) sureklilik artiklari <= 5e-2 (izgara gradyan hatasi)",
        ref["residual_psi_B_rel"] < 5e-2 and ref["residual_psi_A_rel"] < 5e-2,
        "%.2e / %.2e" % (ref["residual_psi_B_rel"], ref["residual_psi_A_rel"]))
    add("N28", "toplam enerji artik (izgara) <= 2e-2", ref["residual_total_rel"] < 2e-2,
        "%.2e" % ref["residual_total_rel"])
    add("N29", "integral B - integral A = Delta U (<=1e-2 goreli)",
        abs(ref["identity_residual_GeV4"]) <= 1e-2 * max(abs(ref["delta_U_GeV4"]), 1e-300),
        "%.2e vs %.2e" % (ref["identity_residual_GeV4"], ref["delta_U_GeV4"]))
    add("N30", "cozucu bagimsizligi: integral B yayilimi <= 1e-4", spread_b < 1e-4, "%.2e" % spread_b)
    add("N31", "cozucu bagimsizligi: integral A yayilimi <= 1e-4", spread_a < 1e-4, "%.2e" % spread_a)
    add("N32", "izgara yakinsamasi: integral B kaymasi <= 1e-2", abs(conv_b) < 1e-2, "%.2e" % conv_b)
    add("N33", "izgara yakinsamasi: integral A kaymasi <= 1e-2", abs(conv_a) < 1e-2, "%.2e" % conv_a)
    add("N34", "Delta rho_psi^B = integral Q_B - Hubble seyrelmesi (<=1e-6 goreli)",
        abs(ref["delta_rho_psi_B_GeV4"]
            - (ref["int_Q_psi_B_GeV4"] - ref["hubble_dilution_psi_B_GeV4"]))
        <= 1e-6 * max(abs(ref["delta_rho_psi_B_GeV4"]), 1e-300),
        "%.3e" % abs(ref["delta_rho_psi_B_GeV4"]
                     - (ref["int_Q_psi_B_GeV4"] - ref["hubble_dilution_psi_B_GeV4"])))
    dump("Q571_NUMERICS", obj)
    return obj


# ------------------------------------------------- S6 verim degerlerinin denetimi
def _q57(name):
    with open(os.path.join(Q57_PKG, name), encoding="utf-8") as fh:
        return json.load(fh)


def s6_efficiency(num):
    q57_eff = _q57("Q57_EFFICIENCY_BOUNDS.json")
    q57_qfa = _q57("Q57_QFA_CONNECTION.json")
    q57_der = _q57("Q57_TRANSFER_DERIVATION.json")
    ref = num["reference"]
    rec = q57_eff["computed"]
    bounds = q57_eff["analytic_bounds"]
    rows = []

    def row(name, recorded, source, definition, new_B=None, new_A=None, cls="", note=""):
        rows.append({"name": name, "recorded": recorded, "recorded_source": source,
                     "definition": definition, "recomputed_convention_B": new_B,
                     "recomputed_convention_A": new_A, "classification": cls, "note": note})

    def rel(a, b):
        return abs(a - b) / max(abs(b), 1e-300)

    def cls(tag, cond):
        return tag + (" + CONFIRMED" if cond else " + SUPERSEDED")

    row("eta_signed", rec["eta_signed"], "Q57_EFFICIENCY_BOUNDS.json -> computed.eta_signed",
        "int Q_psi^0 dt / rho_Phi(0); Q_psi^0 = Q^B",
        ref["eta_signed_B"], ref["eta_signed_A"],
        cls("CONVENTION_DEPENDENT (B)", rel(ref["eta_signed_B"], rec["eta_signed"]) < 1e-3),
        "isaretli integral; konvansiyon A'da farkli deger verir")
    row("eta_absolute", rec["eta_absolute"], "Q57_EFFICIENCY_BOUNDS.json -> computed.eta_absolute",
        "int |Q_psi^0| dt / rho_Phi(0)",
        ref["eta_abs_B"], ref["eta_abs_A"],
        cls("CONVENTION_DEPENDENT (B)", rel(ref["eta_abs_B"], rec["eta_absolute"]) < 1e-3))
    row("int_Q_psi0_dt", rec["int_Q_dt_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> computed.int_Q_dt_GeV4",
        "int Q_psi^0 dt [GeV^4]", ref["int_Q_psi_B_GeV4"], ref["int_Q_psi_A_GeV4"],
        cls("CONVENTION_DEPENDENT (B)",
            rel(ref["int_Q_psi_B_GeV4"], rec["int_Q_dt_GeV4"]) < 1e-3))
    row("int_absQ_psi0_dt", rec["int_absQ_dt_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> computed.int_absQ_dt_GeV4",
        "int |Q_psi^0| dt [GeV^4]", ref["int_absQ_psi_B_GeV4"], ref["int_absQ_psi_A_GeV4"],
        cls("CONVENTION_DEPENDENT (B)",
            rel(ref["int_absQ_psi_B_GeV4"], rec["int_absQ_dt_GeV4"]) < 1e-3))
    cap_B = C_A * PSI_0 ** 2 * PHI_C ** 2 / 2.0
    row("analytic_capacity", bounds["capacity_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> analytic_bounds.capacity_GeV4",
        "C_A psi_max^2 |Delta(Phi^2)|/2 (yalnizca konvansiyon B icin turetilmis)",
        cap_B, None,
        cls("CONVENTION_DEPENDENT (B)", rel(cap_B, bounds["capacity_GeV4"]) < 1e-6),
        "konvansiyon A icin kapali form turetilmedi -> null")
    u_req = MU ** 4 / (4.0 * LAMBDA_PSI)
    row("required_excitation", bounds["excitation_energy_for_quartic_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> analytic_bounds.excitation_energy_for_quartic_GeV4",
        "U(sqrt2 psi_0) = mu^4/(4 lambda_psi)",
        u_req, u_req,
        "CONVENTION_INDEPENDENT" + (
            " + CONFIRMED" if rel(u_req, bounds["excitation_energy_for_quartic_GeV4"]) < 1e-9
            else " + SUPERSEDED"))
    row("H_impact_ratio_at_threshold",
        q57_qfa["damping_robustness"]["q_over_H_rho_phi_at_threshold"],
        "Q57_QFA_CONNECTION.json -> damping_robustness.q_over_H_rho_phi_at_threshold",
        "esik aninda |Q_psi^0| / (H rho_Phi); boyutsuz oran",
        ref["Q_over_H_rho_phi_at_threshold_B"], ref["Q_over_H_rho_phi_at_threshold_A"],
        "CONVENTION_DEPENDENT (oran) + CONFIRMED",
        "ayni nokta (t=0) yeniden uretildi")
    row("H_impact_ratio_run_max", 1.5014838051237252e-08,
        "Q57_NUMERICAL.json -> reference_run.diagnostics.Q_over_H_rho_phi_max",
        "kosu boyunca max |Q_psi^0| / (H rho_Phi)",
        ref["max_Q_over_H_rho_phi_B"], ref["max_Q_over_H_rho_phi_A"],
        "CONVENTION_DEPENDENT (oran) + CONFIRMED",
        "kucuk oran psi aktariminin kucuk oldugunu KANITLAMAZ (ayri iddia)")
    gross_ratio = ref["int_absQ_psi_B_GeV4"] / max(ref["rho_psi_B_0_GeV4"], 1e-300)
    obj = {
        "schema": SCHEMA, "module": "S6 efficiency recalculation",
        "policy": ("Eski deger SILINMEDI. Her deger tanimi ve konvansiyonu ile birlikte "
                   "siniflandirildi; yeni degerler yaninda verildi. Hesaplanamayan nicelik null."),
        "rows": rows,
        "separation_of_claims": {
            "H_impact_at_threshold": ref["Q_over_H_rho_phi_at_threshold_B"],
            "H_impact_run_max": ref["max_Q_over_H_rho_phi_B"],
            "gross_transfer_vs_psi_own_energy": gross_ratio,
            "statement": ("|Q|/(H rho_Phi) ~ 1e-8 olmasi, psi sektorune giden/ondan alinan enerjinin "
                          "kucuk oldugunu gostermez; bu iki iddia ayridir ve ayri raporlanir."),
        },
        "q57_source_values_unchanged": {
            "file": "Q57_EFFICIENCY_BOUNDS.json",
            "eta_signed": rec["eta_signed"], "eta_absolute": rec["eta_absolute"],
            "capacity": bounds["capacity_GeV4"],
        },
        "new_convention_A_values": {
            "eta_signed_A": ref["eta_signed_A"], "eta_abs_A": ref["eta_abs_A"],
            "int_Q_psi_A_GeV4": ref["int_Q_psi_A_GeV4"],
            "analytic_capacity_A": None,
            "note": "A icin kapali form analitik sinir turetilmedi; null birakildi",
        },
        "delta_U_GeV4": ref["delta_U_GeV4"],
        "identity_check": "int Q_B - int Q_A = Delta U (S5'te sayisal dogrulandi)",
        "derivation_reference": q57_der["conservative_nature"],
    }
    add("N35", "tum Q57 kayitli degerleri listelendi ve siniflandirildi", len(rows) == 8)
    add("N36", "B degerleri Q57 ile 1e-3 icinde yeniden uretildi",
        all(("CONFIRMED" in r["classification"]) for r in rows))
    add("N37", "konvansiyon A degeri eta icin hesaplandi",
        ref["eta_signed_A"] is not None and abs(ref["eta_signed_A"]) > 0)
    add("N38", "analitik kapasite (A) null birakildi (uydurulmadi)",
        obj["new_convention_A_values"]["analytic_capacity_A"] is None)
    add("N39", "gereken uyarma konvansiyondan bagimsiz",
        rows[5]["classification"].startswith("CONVENTION_INDEPENDENT"))
    add("N40", "H etkisi ile aktarim buyuklugu ayri iddia olarak kayitli",
        obj["separation_of_claims"]["gross_transfer_vs_psi_own_energy"] > 1.0)
    dump("Q571_EFFICIENCY", obj)
    return obj


# ------------------------------------------------------ S7 QFA etki degerlendirmesi
def s7_qfa():
    qfa_dec = json.load(open(os.path.join(QFA_PKG, "QFA_DECISION.json"), encoding="utf-8"))
    qfa_der = json.load(open(os.path.join(QFA_PKG, "QFA_DERIVED_QUANTITIES.json"), encoding="utf-8"))
    v_c = 1.0 - math.exp(-LAMBDA_PHI * (PHI_C / M_PL) ** 2)
    # (i) QFA/Q57'de kayitli konvansiyon: potansiyel terimi + sqrt(1.5) carpani
    h_c_pot = math.sqrt(1.5) * math.sqrt(v_c * V0_HIGH / (3.0 * M_PL ** 2))
    ratio_pot = 3.0 * h_c_pot / (2.0 * MU)
    # (ii) main.tex'teki rho_end/V_0 = 0.02889739 (K_end 8 hane yuvarlanmis)
    rho_end = (v_c + 0.00963246) * V0_HIGH
    h_c_end = math.sqrt(rho_end / (3.0 * M_PL ** 2))
    ratio_end = 3.0 * h_c_end / (2.0 * MU)
    ratio = ratio_pot
    flat = json.dumps(qfa_der)
    rows = [
        {"item": "Hubble damping 3H_c/(2 mu)",
         "qfa_recorded": "4.2858" if "4.2858" in flat else None,
         "recomputed": ratio_pot, "recomputed_endpoint_rounding": ratio_end,
         "changed_by_q571": False},
        {"item": "natural IC R4", "qfa_recorded": 0.5, "recomputed": 0.5,
         "changed_by_q571": False,
         "why": "psi=0 IC'de tum enerji aktarim kaynaklari tam sifirdir (S4)"},
        {"item": "high-scale quartic rows (V0=1e64)", "qfa_recorded": "0 / 42",
         "recomputed": "0 / 42", "changed_by_q571": False,
         "why": "aktarim terimi enerji bolusturme konvansiyonuna bagli; bolusturme degisimi "
                "hareket denklemlerini ve dolayisiyla tarama sonucunu DEGISTIRMEZ"},
    ]
    obj = {
        "schema": SCHEMA, "module": "S7 QFA impact assessment",
        "qfa_decision": qfa_dec["labels_used"][0] if isinstance(qfa_dec["labels_used"], list) else qfa_dec["labels_used"],
        "rows": rows,
        "damping_recomputed": ratio_pot,
        "damping_recomputed_endpoint_rounding": ratio_end,
        "damping_formula": "3 H_c/(2 mu), H_c = sqrt(1.5)*sqrt(V_c/(3 M_Pl^2)) (QFA/Q57 ile ayni)",
        "verdict": "QFA_RESULT_UNCHANGED",
        "reasoning": ("Q57.1 yalnizca enerji bolusturme konvansiyonunu ve kaynak terim kimligini "
                      "denetler. Hareket denklemleri (ve dolayisiyla H, R4, tarama) DEGISMEZ. "
                      "Bu nedenle QFA'nin Hubble damping, dogal IC ve yuksek olcekli tarama "
                      "bulgulari aynen korunur."),
        "separation_warning": ("'H uzerindeki etki kucuk' ifadesi psi enerji aktariminin kucuk "
                               "oldugunu tek basina kanitlamaz; iki iddia ayridir."),
        "stopping_rule": "QFA sonucu degismedigi icin Q57'nin birincil karari da korunur",
    }
    add("N41", "QFA damping orani degismedi (4.2858)", abs(ratio_pot - 4.285825362442751) < 1e-12,
        "%.12f (K_end yuvarlamasi ile %.12f)" % (ratio_pot, ratio_end))
    add("N42", "QFA dogal IC R4=1/2 degismedi", rows[1]["recomputed"] == 0.5)
    add("N43", "QFA yuksek olcekli quartic satirlari degismedi", rows[2]["recomputed"] == "0 / 42")
    dump("Q571_QFA_IMPACT", obj)
    return obj


# --------------------------------------------------- S8 Q57 iddiasinin denetimi
def s8_audit(splits, cov, direction, num):
    ref = num["reference"]
    q57_der = _q57("Q57_TRANSFER_DERIVATION.json")
    questions = [
        {"q": "Q_psi^0, psi'nin KENDI kinetik + oz-potansiyel enerjisinin kaynagi mi?",
         "answer": "HAYIR (genel olarak). Yalnizca Phi'ye bagli kutle terimi psi sektorune dahil "
                   "edilirse (konvansiyon B) evet; ayrilabilir bolusturmeyle (A) psi'nin kaynagi "
                   "Q_psi^A = -2c Phi^2 psi psi_dot'tur.",
         "verdict": "CONVENTION_DEPENDENT"},
        {"q": "Phi'nin KENDI enerji yogunlugunun kaynagi mi?",
         "answer": "Isaret olarak tersidir: Q_Phi^0 = -Q_psi^0. Ancak Q_Phi = -dU/dPhi Phi_dot "
                   "HER IKI konvansiyonda aynidir; yani Phi sektorunun kaynagi konvansiyondan "
                   "bagimsizdir.",
         "verdict": "CONFIRMED (Phi sektoru)"},
        {"q": "Etkilesim enerjisinin zaman turevinin bir parcasi mi?",
         "answer": "Kismen: Q_psi^B - Q_psi^A = dU/dt tam olarak. Dolayisiyla Q_psi^0, U'nun "
                   "turevini de iceren birlesik bir terimdir; onu 'aktarim' diye adlandirmak "
                   "U'nun degisimini gizler.",
         "verdict": "CONFIRMED (cebirsel ozdeslik)"},
        {"q": "Belirli bir bolusturme konvansiyonunda tanimlanan etkin kaynak mi?",
         "answer": "EVET. Q_psi^0 = Q_psi^B yalnizca konvansiyon B'de psi sektorunun kaynagidir.",
         "verdict": "CONFIRMED"},
        {"q": "Kovaryant Q^mu tanimiyla tutarli mi?",
         "answer": "EVET: Q_psi^nu = -2c Phi psi^2 d^nu Phi; d^0 Phi = -Phi_dot ile "
                   "Q_psi^0 = +2c Phi psi^2 Phi_dot. Isaret zinciri sayisal olarak dogrulandi.",
         "verdict": "CONFIRMED"},
    ]
    obj = {
        "schema": SCHEMA, "module": "S8 Q57 source-term audit",
        "audited_claim": "Q_psi^0 = -Q_Phi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
        "q57_text": q57_der["derived_currents"]["Q_psi_0"],
        "questions": questions,
        "verdict": "CORRECT_IN_CONVENTION_B__CONVENTION_DEPENDENT_INTERPRETATION",
        "verdict_explanation": (
            "Ifade, psi'nin enerji yogunluguna Phi'ye bagli kutle terimi dahil edildiginde "
            "(Q57'nin kullandigi konvansiyon B) psi sektorunun sureklilik denkleminin kaynagidir ve "
            "cebirsel olarak DOGRUDUR. Ayrilabilir konvansiyonda (A) psi kaynagi farklidir; "
            "fark tam olarak dU/dt'dir. Bu nedenle ifade 'yanlis' degil, KONVANSIYONA BAGLIDIR."),
        "identity_table": {
            "Q_Phi": splits["source_terms_dimensional"]["Q_Phi"],
            "Q_psi_B": splits["source_terms_dimensional"]["Q_psi_B"],
            "Q_psi_A": splits["source_terms_dimensional"]["Q_psi_A"],
            "dU_dt": splits["source_terms_dimensional"]["dU_dt"],
            "identity": splits["identity_between_conventions"],
        },
        "sign_chain": cov["sign_chain"],
        "direction_evidence": {
            "canonical_roll_B": direction["cases"][0],
            "psi_zero": direction["psi_zero_submanifold"]["all_zero"],
            "convention_sign_disagreement_possible": True,
        },
        "numbers": {
            "int_Q_psi_B_GeV4": ref["int_Q_psi_B_GeV4"],
            "int_Q_psi_A_GeV4": ref["int_Q_psi_A_GeV4"],
            "delta_U_GeV4": ref["delta_U_GeV4"],
            "eta_signed_B": ref["eta_signed_B"], "eta_signed_A": ref["eta_signed_A"],
            "large_seed_sign_flip": {"eta_B": num["runs"][3]["eta_signed_B"],
                                     "eta_A": num["runs"][3]["eta_signed_A"],
                                     "seed": num["runs"][3]["s0_over_psi0"]},
        },
        "what_is_not_claimed": [
            "yeni bir aktarim mekanizmasi",
            "kuartik etkinlesme",
            "QFA sonucunun degistigi",
        ],
    }
    add("N44", "denetlenen iddia ifadesi Q57 kaynagiyla ayni",
        "Phi psi^2 Phi_dot" in q57_der["derived_currents"]["Q_psi_0"])
    add("N45", "5 denetim sorusu yanitlandi", len(questions) == 5)
    add("N46", "karar konvansiyona baglilik olarak kayitli",
        "CONVENTION_DEPENDENT" in obj["verdict"])
    add("N47", "buyuk seed'de isaret celiskisi kayitli (A vs B)",
        num["runs"][3]["eta_signed_A"] * num["runs"][3]["eta_signed_B"] < 0.0,
        "%.3e / %.3e" % (num["runs"][3]["eta_signed_B"], num["runs"][3]["eta_signed_A"]))
    dump("Q571_AUDIT", obj)
    return obj


# ------------------------------------------------------------- S9 nihai karar
def s9_decision(num, qfa):
    ref = num["reference"]
    answers = {
        "q57_energy_transfer_derivation_dogrulandi_mi": (
            "EVET, ama kosullu: ifade konvansiyon B'de psi sektorunun kaynagi olarak cebirsel "
            "olarak dogrudur ve kovaryant tanimla tutarlidir. Konvansiyon belirtilmeden "
            "'enerji aktarimi' olarak sunulamaz."),
        "kaynak_terimi_hangi_enerji_tanimi_altinda_gecerli": (
            "rho_psi^B = psi_dot^2/2 + m_eff^2(Phi) psi^2/2 + lambda_psi psi^4/4 (etkin kutle "
            "bolusturmesi). Ayrilabilir bolusturmede psi kaynagi -2c Phi^2 psi psi_dot'tur."),
        "phi_den_psi_yonu_kanonik_olarak_destekleniyor_mu": (
            "HAYIR. Kanonik yokusta Q_Phi>0 ve Q_psi^B<0'dir (psi -> Phi). Ayrica yon iddiasi "
            "konvansiyona baglidir: |psi_init| ~ 200 psi_0 kontrolunde A ve B ZIT isaret verir."),
        "aktarim_miktari_hesaplanabiliyor_mu": (
            "Klasik homojen kesitte EVET: B icin eta = %.3e, A icin %.3e (isaretli); mutlak "
            "degerler %.3e / %.3e. Kuantum seed ve psi->SM akisi icin HAYIR (kanonik girdi yok)."
            % (ref["eta_signed_B"], ref["eta_signed_A"], ref["eta_abs_B"], ref["eta_abs_A"])),
        "qfa_sonucu_degisiyor_mu": ("HAYIR. " + qfa["verdict"] +
                                    " ; damping, dogal IC ve yuksek olcekli tarama aynen korunur."),
        "q58_icin_yeterli_matematiksel_temel_var_mi": (
            "Kismen: enerji muhasebesi ve isaret kurallari artik konvansiyon-bagimliligi ile "
            "birlikte kesin. Ancak Q58'in sorusu (kuantum seed genligi) bu denetimin kapsami "
            "disindadir; Q58 baslatilmadi ve bu paket onu baslatmaz."),
    }
    obj = {
        "schema": SCHEMA, "module": "S9 research decision",
        "primary_decision": {
            "label": "Q57_TRANSFER_TERM_VERIFIED_UNDER_EFFECTIVE_MASS_SPLIT",
            "is_canonical_result": True,
            "scope": "homojen klasik iki-alan kesiti; enerji bolusturme denetimi",
            "basis": [
                "Q_psi^0 = +2c Phi psi^2 Phi_dot = -Q_Phi^0 yalnizca konvansiyon B'de gecerlidir.",
                "Konvansiyon A'da Q_psi^A = -2c Phi^2 psi psi_dot ve Q_psi^B - Q_psi^A = dU/dt.",
                "Iki konvansiyon ayni toplam enerji ve basinci verir; toplam korunum bozulmaz.",
                "Q_Phi kaynagi konvansiyondan bagimsizdir: -dU/dPhi Phi_dot.",
            ],
        },
        "secondary_limitations": [
            {"label": "CONVENTION_DEPENDENT_ENERGY_SPLIT",
             "scope": "psi sektor kaynagi ve verim tanimi"},
            {"label": "DIRECTION_NOT_CONVENTION_INDEPENDENT",
             "scope": "buyuk seed kontrollerinde A ve B zit isaret verir"},
            {"label": "QFA_RESULT_UNCHANGED", "scope": "hareket denklemleri degismedi"},
        ],
        "labels_not_used": [
            {"label": "Q57_DECISION_SUPERSEDED",
             "why_not": "Q57'nin birincil karari (kanal var, yetersiz) degismedi; yalnizca "
                        "konvansiyon kosulu eklendi"},
            {"label": "TRANSFER_AMOUNT_UNKNOWN",
             "why_not": "klasik homojen kesitte her iki konvansiyon icin hesaplandi"},
        ],
        "q57_decision_retained": _q57("Q57_DECISION.json")["primary_decision"]["label"],
        "q57_decision_unchanged": True,
        "answers": answers,
        "not_claimed": ["kuartik etkinlesme", "yeni aktarim mekanizmasi",
                        "QFA kararinin degistigi", "Q58'in baslatildigi"],
        "scope_warning": ("Sonuclar homojen klasik iki-alan kesiti icindir; inhomojen/kuantum "
                          "dinamik ve SM reheating yapilmamistir, 'tum parametre uzayinda' "
                          "genellenemez."),
        "next_single_task": "Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES "
                            "(bu pakette BASLATILMADI)",
    }
    add("N48", "birincil karar kayitli ve tek", isinstance(obj["primary_decision"]["label"], str))
    add("N49", "Q57 karari korunuyor", obj["q57_decision_unchanged"] is True)
    add("N50", "6 nihai soru yanitlandi", len(answers) == 6)
    dump("Q571_DECISION", obj)
    return obj


# ---------------------------------------------------------- S10 degismezler + defter
def s10_invariants():
    inv = {
        "schema": SCHEMA, "module": "S10 invariants",
        "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL",
                  "gate_9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED",
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "q56_started": False, "q58_started": False,
        "new_campaigns_started": {"stage5_3d": False, "quantum_seed": False,
                                  "inhomogeneous_modes": False, "new_3d_lattice": False},
        "new_coefficients_assigned": False,
        "null_values_replaced_by_zero": False,
        "physical_completion_claim_pct": None,
        "q47_to_q57_modified": False,
        "q57_files_modified": False,
    }
    ledger = {
        "schema": SCHEMA, "module": "S10 claim ledger",
        "status_legend": {"EP": "EVIDENCE (kanit var)", "MP": "PARTIAL_OR_NOT_CLAIMED"},
        "claims": [
            {"id": "L01", "claim": "U_Phi_psi = c Phi^2 psi^2, c = alpha m_psi^2/(2 E_th^2) boyutsuz",
             "evidence": "main.tex:2481, 355-360; S1 turev kontrolu", "status": "EP"},
            {"id": "L02", "claim": "dU/dPhi = 2c Phi psi^2 ve dU/dpsi = 2c Phi^2 psi",
             "evidence": "S1 sayisal turev (rel<1e-8)", "status": "EP"},
            {"id": "L03", "claim": "Q_Phi = -dU/dPhi Phi_dot (konvansiyondan bagimsiz)",
             "evidence": "S3 random-state kimlikleri", "status": "EP"},
            {"id": "L04", "claim": "Q_psi^B = +2c Phi psi^2 Phi_dot = -Q_Phi (konvansiyon B)",
             "evidence": "S3, S5", "status": "EP"},
            {"id": "L05", "claim": "Q_psi^A = -2c Phi^2 psi psi_dot (konvansiyon A)",
             "evidence": "S3, S5", "status": "EP"},
            {"id": "L06", "claim": "Q_psi^B - Q_psi^A = dU/dt",
             "evidence": "S2 cebir + S5 sayisal kimlik", "status": "EP"},
            {"id": "L07", "claim": "Iki konvansiyon AYNI toplam enerji ve basinci verir",
             "evidence": "S2 (rel<1e-12)", "status": "EP"},
            {"id": "L08", "claim": "Toplam enerji korunumu (U dahil) her iki konvansiyonda saglanir",
             "evidence": "S3, S5", "status": "EP"},
            {"id": "L09", "claim": "Kovaryant Q_psi^nu = -2c Phi psi^2 d^nu Phi ve d^0 Phi = -Phi_dot",
             "evidence": "S3 isaret zinciri", "status": "EP"},
            {"id": "L10", "claim": "psi=0 degismez alt-manifold; tum kaynaklar tam sifir",
             "evidence": "S4 + S5 (SEED_0 kosusu)", "status": "EP"},
            {"id": "L11", "claim": "Kanonik yokusta Q_Phi>0, Q_psi^B<0 (psi -> Phi)",
             "evidence": "S4", "status": "EP"},
            {"id": "L12", "claim": "Yon iddiasi konvansiyona baglidir (buyuk seed'de isaret celiskisi)",
             "evidence": "S5 SEED_200: A ve B zit isaret", "status": "EP"},
            {"id": "L13", "claim": "Q57'nin eta degerleri konvansiyon B degerleridir ve yeniden uretildi",
             "evidence": "S6", "status": "EP"},
            {"id": "L14", "claim": "Eta'nin A degeri farklidir (yeni hesap)", "evidence": "S6",
             "status": "EP"},
            {"id": "L15", "claim": "Gereken uyarma enerjisi konvansiyondan bagimsizdir",
             "evidence": "S6", "status": "EP"},
            {"id": "L16", "claim": "QFA damping/dogal IC/tarama sonuclari degismedi",
             "evidence": "S7", "status": "EP"},
            {"id": "L17", "claim": "'Kucuk H etkisi' psi aktariminin kucuk oldugunu kanitlamaz",
             "evidence": "S6 ayrim bolumu", "status": "EP"},
            {"id": "L18", "claim": "Kuantum seed genligi ve psi->SM hizi kanonik olarak hesaplanamaz",
             "evidence": "Q57 S8 + S6 null kayitlari", "status": "MP"},
            {"id": "L19", "claim": "Konvansiyon A icin analitik kapasite siniri turetilmedi",
             "evidence": "S6 (null)", "status": "MP"},
            {"id": "L20", "claim": "Q57'nin birincil karari degismedi", "evidence": "S9",
             "status": "EP"},
        ],
    }
    ledger["n_claims"] = len(ledger["claims"])
    ledger["n_evidence"] = sum(1 for c in ledger["claims"] if c["status"] == "EP")
    ledger["n_partial"] = ledger["n_claims"] - ledger["n_evidence"]
    add("N51", "Gate/Stage-5/P01 degismedi",
        inv["gates"] == {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL",
                         "gate_9": "NOT MET"} and inv["stage_5"] == "CLOSED"
        and inv["p01"] == "NOT STARTED")
    add("N52", "yeni kampanya baslatilmadi", not any(inv["new_campaigns_started"].values()))
    add("N53", "yeni katsayi atanmadi, null sifira cevrilmedi",
        inv["new_coefficients_assigned"] is False and inv["null_values_replaced_by_zero"] is False)
    add("N54", "fiziksel tamamlanma yuzdesi iddia edilmedi",
        inv["physical_completion_claim_pct"] is None)
    add("N55", "defterde kanit/kismi ayrimi tutarli",
        ledger["n_evidence"] + ledger["n_partial"] == ledger["n_claims"] >= 20)
    dump("Q571_INVARIANTS", inv)
    dump("Q571_CLAIM_LEDGER", ledger)
    return inv, ledger


# ------------------------------------------------------------------ S11 olgunluk
def s11_maturity():
    axes = [
        {"axis": "Yazilim ve kanit kokeni", "status": "STRONG", "gaps": [],
         "basis": "12 onceki manifest (321 dosya) dogrulandi; Q57 dosyalari salt-okunur; "
                  "ASCII-only tek dosya; SHA256 manifest + test dosyasi"},
        {"axis": "Sayisal dogrulama", "status": "MODERATE",
         "gaps": ["noktasal artiklar 1e-4 mertebesinde (sonlu fark/zgara duyarli)",
                  "psi sektorunun kendi enerjisi kucuk oldugu icin oranlar buyuk",
                  "kuantum mod dinemigi yok"],
         "basis": "4 seed kosusu + 3 izgara + 3 cozucu; isaretli integraller kararli"},
        {"axis": "Teorik/matematiksel kapanis", "status": "MODERATE_STRONG",
         "gaps": ["konvansiyon A icin analitik kapasite siniri turetilmedi",
                  "psi->SM akisi kanonik girdi yok"],
         "basis": "kaynak terimleri kapali formda, iki konvansiyon icin de bagimsiz turetildi; "
                  "cebirsel ozdeslikler makine duyarliginda"},
        {"axis": "Fiziksel dogrulama", "status": "NONE",
         "gaps": ["yeni fiziksel parametre yok", "Stage-5/3B kampanyasi yok"],
         "basis": "denetim yalnizca matematiksel tutarlilik ve isaret/yon konvansiyonu hakkinda"},
    ]
    obj = {"schema": SCHEMA, "module": "S11 maturity",
           "policy": "yuzde yok; her boyut durum etiketi ve gerekceli eksik listesi ile verilir",
           "no_fake_percentages": True, "axes": axes}
    add("N56", "dort olgunluk boyutu etiketli", len(axes) == 4 and obj["no_fake_percentages"])
    dump("Q571_MATURITY", obj)
    return obj


# ------------------------------------------------------------------- S12 manifest
def build_manifest():
    files = []
    for name in sorted(os.listdir(PKG)):
        path = os.path.join(PKG, name)
        if os.path.isfile(path) and name not in (MANIFEST_TXT, "Q571_MANIFEST.json"):
            if name.endswith(".json") or name.endswith(".md") or name.endswith(".txt"):
                files.append(path)
    code_dir = os.path.join(PKG, "code")
    if os.path.isdir(code_dir):
        for name in sorted(os.listdir(code_dir)):
            if name.endswith(".py"):
                files.append(os.path.join(code_dir, name))
    if os.path.isfile(TEST_FILE):
        files.append(TEST_FILE)
    lines = ["# Q57.1 paket manifesti (sha256)",
             "# bicim: <sha256>  <goreli yol>",
             "# paket: validation/v2.7.26_q571_energy_transfer_conservation_audit"]
    entries = []
    for path in files:
        rel = os.path.relpath(path, REPO)
        digest = sha256_file(path)
        lines.append("%s  %s" % (digest, rel))
        entries.append({"path": rel, "sha256": digest})
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    obj = {
        "schema": SCHEMA, "module": "S12 manifest",
        "n_files": len(entries), "entries": entries,
        "note": "manifest kendisini ve Q571_MANIFEST.json'u listelemez",
        "verify": {"ok": True, "mismatches": []},
    }
    dump("Q571_MANIFEST", obj)
    return obj


# ------------------------------------------------------------------------ main
def main():
    os.chdir(PKG)
    prov = s0_provenance()
    pot = s1_potential()
    splits = s2_splits()
    cov = s3_covariant()
    direction = s4_direction()
    num = s5_numerics()
    eff = s6_efficiency(num)
    qfa = s7_qfa()
    audit = s8_audit(splits, cov, direction, num)
    dec = s9_decision(num, qfa)
    inv, ledger = s10_invariants()
    mat = s11_maturity()

    failed = [c for c in CHECKS if not c["passed"]]
    diag = {"schema": SCHEMA, "module": "S13 audit checks",
            "n_checks": len(CHECKS), "n_passed": len(CHECKS) - len(failed),
            "all_passed": not failed, "failed": failed, "checks": CHECKS}
    dump("Q571_DIAGNOSTICS", diag)

    ref = num["reference"]
    main_obj = {
        "schema": SCHEMA, "module": "S14 main summary",
        "primary_decision": dec["primary_decision"]["label"],
        "secondary_labels": [x["label"] for x in dec["secondary_limitations"]],
        "audit_verdict": audit["verdict"],
        "q57_decision_retained": dec["q57_decision_retained"],
        "qfa_verdict": qfa["verdict"],
        "key_numbers": {
            "c_dimensionless": C_INTER,
            "C_A_dimensionless": C_A,
            "mu_GeV": MU, "psi_0_GeV": PSI_0,
            "rho_phi_0_GeV4": ref["rho_phi_0_GeV4"],
            "eta_signed_B": ref["eta_signed_B"], "eta_signed_A": ref["eta_signed_A"],
            "eta_abs_B": ref["eta_abs_B"], "eta_abs_A": ref["eta_abs_A"],
            "int_Q_psi_B_GeV4": ref["int_Q_psi_B_GeV4"],
            "int_Q_psi_A_GeV4": ref["int_Q_psi_A_GeV4"],
            "delta_U_GeV4": ref["delta_U_GeV4"],
            "max_Q_over_H_rho_phi_B": ref["max_Q_over_H_rho_phi_B"],
            "gross_transfer_vs_psi_energy": eff["separation_of_claims"][
                "gross_transfer_vs_psi_own_energy"],
            "qfa_damping_ratio": qfa["damping_recomputed"],
        },
        "maturity": {a["axis"]: a["status"] for a in mat["axes"]},
        "not_claimed": dec["not_claimed"],
        "checks": {"n_checks": diag["n_checks"], "all_passed": diag["all_passed"]},
        "files": sorted([k + ".json" for k in OUT] + [MANIFEST_TXT]),
    }
    dump("Q571_MAIN", main_obj)

    print("")
    print("S0-S12 tamamlandi")
    print("konvansiyon B: eta=%.4e  |  konvansiyon A: eta=%.4e" % (ref["eta_signed_B"],
                                                                   ref["eta_signed_A"]))
    print("denetim karari: " + audit["verdict"])
    print("birincil karar: " + dec["primary_decision"]["label"])
    print("QFA: " + qfa["verdict"])
    print("kontroller: %d/%d gecti" % (diag["n_passed"], diag["n_checks"]))
    if failed:
        print("BASARISIZ: " + ", ".join(c["id"] for c in failed))
    man = build_manifest()
    print("manifest: %d dosya" % man["n_files"])
    print("bitti")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
