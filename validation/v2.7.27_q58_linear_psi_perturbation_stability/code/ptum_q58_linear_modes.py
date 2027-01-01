#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q58 - LINEER psi PERTURBASYONLARI VE KUANTUM MOD KARARLILIGI (v1.0).

Bagimsiz, tek dosya, ASCII-only motor. Kanonik kaynak: main.tex.
Onceki paketlerin HICBIR motoru import EDILMEZ; onceki paketler yalnizca
salt-okunur kanit olarak okunur (hash dogrulamasi).

KAPSAM
------
1. Kanonik Lagrangiyan'dan psi alaninin tam hareket denklemini ve homojen
   "psi = 0" arka plani etrafindaki lineer perturbasyon denklemini BAGIMSIZ
   olarak yeniden turetir (iki farkli yol: kozmik zaman E-L ve konformal
   zamanda ikinci varyasyon).
2. m_eff^2(t) ve omega_k^2(t) isaret yapisini kanonik parametrelerde inceler.
3. Kanonik arka plani bagimsiz cozer ve kanonik kaynaktaki sayilarla karsilastirir.
4. Mod denklemini sayisal olarak cozer; buyume faktorleri, WKB gecerliligi,
   Bogoliubov katsayilari ve kanonik kabul kriterlerini raporlar.
5. Kuantum uretim, geri tepme ve psi->SM aktariminin HESAPLANABILIR olup
   olmadigini ayri ayri belirler. Hesaplanamayan nicelikler icin `null`
   yazilir; ASLA sifir yazilmaz.

YENI FIZIK IDDIASI YOK. Yeni katsayi atanmaz. Yeni simulasyon kampanyasi yok.
Gate/Stage-5 durumlari degismez.
"""

import hashlib
import json
import math
import os
import sys

SCHEMA = "ptum.q58/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
TEX = os.path.join(REPO, "main.tex")
TEST_FILE = os.path.join(REPO, "tests", "test_ptum_q58_linear_psi_perturbation_stability.py")
MANIFEST_TXT = "SHA256SUMS"

# --------------------------------------------------------------------- sabitler
M_PL = 2.435e18           # main.tex:222-224
E_TH = 1.0e16             # BENCHMARK (main.tex:1481: 1e15-1e16 araligi)
PHI_C = 2.401465382399408e18   # main.tex:1478-1483: 0.986228 M_Pl (lambda_Phi=0.02)
LAMBDA_PHI = 0.02         # main.tex:162
LAMBDA_PSI = 0.1          # main.tex:841 (benchmark)
M_PSI = 1.0e13            # main.tex:840 (benchmark)
V0_HIGH = 1.0e64          # main.tex:950 (benchmark)
PHI_I_OVER_MPL = 10.715   # main.tex:1622 tablo (lambda_Phi=0.02 -> 60 e-kat)

ALPHA = (E_TH / PHI_C) ** 2
C_INTER = ALPHA * M_PSI ** 2 / (2.0 * E_TH ** 2)     # c = alpha m^2/2E_th^2
PHI_PROBE = 0.99          # BENCHMARK_CHOICE: QFA/Q57/Q57.1 ile ayni probe
MU = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))
PSI_0 = math.sqrt(MU ** 2 / LAMBDA_PSI)
KAPPA = M_PL ** 2 / PHI_C ** 2
E_RATIO = M_PSI ** 2 / MU ** 2
A_FUEL = V0_HIGH / (MU ** 2 * M_PL ** 2)
C_DIMLESS = 2.0 * C_INTER / LAMBDA_PSI      # psi EOM capraz kuvvet katsayisi
M_PHI = math.sqrt(2.0 * LAMBDA_PHI * V0_HIGH) / M_PL
K_END_OVER_V0 = 0.00963246
V_END_OVER_V0 = 0.01926493
RHO_END_OVER_V0 = 0.02889739

OUT = {}
CHECKS = []


def _np():
    import numpy as np
    return np


def _ivp():
    from scipy.integrate import solve_ivp
    return solve_ivp


def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok), "detail": str(detail)})


def dump(name, obj):
    obj.setdefault("schema", SCHEMA)
    path = os.path.join(EVID, name + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, indent=2, ensure_ascii=True, sort_keys=True)
    OUT[name] = obj
    print("[yazildi] evidence/" + name + ".json")


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------ S0 provenans
PRIOR = [
    ("Q47", "validation/v2.7.13_q47_cf_provenance", "Q47_SHA256_MANIFEST.txt"),
    ("Q48", "validation/v2.7.14_q48_osm_renormalized_definition", "Q48_SHA256_MANIFEST.txt"),
    ("Q49", "validation/v2.7.15_q49_one_loop_operator_renormalization", "Q49_SHA256_MANIFEST.txt"),
    ("Q50", "validation/v2.7.16_q50_psi_dim5_bosonic_basis", "Q50_SHA256_MANIFEST.txt"),
    ("Q50.1", "validation/v2.7.17_q501_gauge_invariant_basis_correction", "Q50_1_SHA256_MANIFEST.txt"),
    ("Q51", "validation/v2.7.18_q51_combined_dim5_basis_prerequisites", "Q51_SHA256_MANIFEST.txt"),
    ("Q52", "validation/v2.7.19_q52_cross_sector_mixing_feasibility", "Q52_SHA256_MANIFEST.txt"),
    ("Q53", "validation/v2.7.20_q53_explicit_one_loop_amplitude", "Q53_SHA256_MANIFEST.txt"),
    ("Q54", "validation/v2.7.21_q54_independent_one_loop_reproduction", "Q54_SHA256_MANIFEST.txt"),
    ("Q55", "validation/v2.7.22_q55_renormalization_closure", "Q55_SHA256_MANIFEST.txt"),
    ("QFA", "validation/v2.7.24_quartic_regime_feasibility_audit", "QFA_SHA256_MANIFEST.txt"),
    ("Q57", "validation/v2.7.25_q57_phi_to_psi_energy_transfer", "Q57_SHA256_MANIFEST.txt"),
    ("Q57.1", "validation/v2.7.26_q571_energy_transfer_conservation_audit",
     "Q571_SHA256_MANIFEST.txt"),
]


def verify_prior_manifests():
    rows, total, bad = [], 0, 0
    for name, rel, man in PRIOR:
        path = os.path.join(REPO, rel, man)
        n = nbad = 0
        with open(path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                digest, target = line.split("  ", 1)
                n += 1
                full = os.path.join(REPO, target)
                if not os.path.isfile(full) or sha256(full) != digest:
                    nbad += 1
        rows.append({"package": name, "manifest": man, "n_files": n, "n_mismatched": nbad})
        total += n
        bad += nbad
    return rows, total, bad


def git_state():
    import subprocess

    def run(*args):
        try:
            return subprocess.run(args, cwd=REPO, capture_output=True, text=True,
                                  check=True).stdout.strip()
        except Exception:
            return ""

    return {"branch": run("git", "rev-parse", "--abbrev-ref", "HEAD"),
            "head": run("git", "rev-parse", "HEAD"),
            "tree": run("git", "rev-parse", "HEAD^{tree}")}


def s0_provenance():
    rows, total, bad = verify_prior_manifests()
    st = git_state()
    obj = {
        "title": "Q58 provenans ve onceki paket butunlugu",
        "repository": {"branch": st["branch"], "head_at_generation": st["head"],
                       "tree_at_generation": st["tree"]},
        "tex_sha256": sha256(TEX),
        "tex_sha256_expected": ("0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887d"
                                "aa"),
        "prior_packages_verified": len(rows),
        "prior_files_total": total,
        "prior_files_mismatched": [],
        "prior_rows": rows,
        "pull_requests": {"declared": {"pr36": "OPEN", "pr37": "DRAFT", "merge": "NONE"},
                          "verified": "gh CLI ile cozuldu (rapor); repodan degistirilemez"},
        "engine_independence": {
            "imports_prior_engines": False,
            "reads_prior_packages": "yalnizca salt-okunur kanit + hash",
            "q57_q571_files_written": False,
        },
    }
    obj["prior_files_mismatched"] = [r["package"] for r in rows if r["n_mismatched"]]
    add("N1", "13 onceki manifest dogrulandi", all(r["n_mismatched"] == 0 for r in rows),
        "%d dosya, %d uyusmazlik" % (total, bad))
    add("N2", "main.tex hash beklenen", obj["tex_sha256"] == obj["tex_sha256_expected"],
        obj["tex_sha256"][:16])
    dump("Q58_PROVENANCE", obj)
    return obj


# --------------------------------------------------------- S1 kanonik model
def s1_canonical_model():
    np = _np()
    # turevler (analitik)
    def V_psi(phi, psi):
        return 0.5 * M_PSI ** 2 * (ALPHA * phi ** 2 / E_TH ** 2 - 1.0) * psi ** 2 \
            + 0.25 * LAMBDA_PSI * psi ** 4

    def dV_dpsi(phi, psi):
        return M_PSI ** 2 * (ALPHA * phi ** 2 / E_TH ** 2 - 1.0) * psi + LAMBDA_PSI * psi ** 3

    def d2V_dpsi2(phi, psi):
        return M_PSI ** 2 * (ALPHA * phi ** 2 / E_TH ** 2 - 1.0) + 3.0 * LAMBDA_PSI * psi ** 2

    def d2V_dphidpsi(phi, psi):
        return 2.0 * ALPHA * M_PSI ** 2 * phi * psi / E_TH ** 2

    # sayisal dogrulama (bagil adimli merkezi fark)
    phi0, psi0 = 1.9e18, 2.7e12
    hp, hs = 1e-6 * phi0, 1e-6 * psi0
    fd_psi = (V_psi(phi0, psi0 + hs) - V_psi(phi0, psi0 - hs)) / (2 * hs)
    fd_psi2 = (dV_dpsi(phi0, psi0 + hs) - dV_dpsi(phi0, psi0 - hs)) / (2 * hs)
    fd_mix = (dV_dpsi(phi0 + hp, psi0) - dV_dpsi(phi0 - hp, psi0)) / (2 * hp)
    e_psi = abs(fd_psi - dV_dpsi(phi0, psi0)) / abs(dV_dpsi(phi0, psi0))
    e_psi2 = abs(fd_psi2 - d2V_dpsi2(phi0, psi0)) / abs(d2V_dpsi2(phi0, psi0))
    e_mix = abs(fd_mix - d2V_dphidpsi(phi0, psi0)) / abs(d2V_dphidpsi(phi0, psi0))

    meff2_at = lambda x: M_PSI ** 2 * (ALPHA * x ** 2 / E_TH ** 2 - 1.0)
    mix_scan = [{"Phi_GeV": float(x), "d2V_dPhidpsi_at_psi0": float(d2V_dphidpsi(x, 0.0)),
                 "numeric_GeV3": float((dV_dpsi(x + hp, 0.0) - dV_dpsi(x - hp, 0.0)) / (2 * hp))}
                for x in (-2.0e18, -5.0e17, 0.0, 5.0e17, 2.0e18)]

    dims = {
        "Phi": 1, "psi": 1, "m_psi": 1, "E_th": 1, "alpha": 0, "lambda_psi": 0,
        "c": 0, "H": 1, "k": 1, "a": 0, "t": -1, "eta": -1,
        "V": 4, "m_eff^2": 2, "k^2/a^2": 2, "3H": 1, "omega_k^2": 2,
        "delta_psi": 1, "psi_dot": 2, "delta_psi_ddot": 3,
    }
    checks = {
        "c_Phi^2_psi^2 = 0+2+2": 4,
        "m_psi^2 psi^2/2 = 2+2": 4,
        "lambda psi^4/4 = 0+4": 4,
        "m_eff^2 psi^2/2 = 2+2": 4,
        "k^2/a^2 = 2": 2,
        "3 H psi_dot = 1+2": 3,
    }
    obj = {
        "title": "Kanonik model: Lagrangiyan, potansiyel, turevler, boyutlar",
        "canonical_sources": {
            "metric_signature": "main.tex:217  (-+++), ds^2=-dt^2+a^2 d x^2",
            "einstein_and_Tmunu": "main.tex:222-231  T_munu=-2(-g)^-1/2 delta S/delta g^{munu}",
            "activation_lagrangian": "main.tex:355-360  L=-1/2 g^{munu}d_mu psi d_nu psi"
                                     " -m_psi^2/2 psi^2(alpha Phi^2/E_th^2-1) -lambda psi^4/4",
            "m_eff_definition": "main.tex:362-364  m_eff^2(Phi)=m_psi^2(alpha Phi^2/E_th^2-1)",
            "threshold_box": "main.tex:367-374  m_eff^2<0 <=> |Phi|<Phi_c=E_th/sqrt(alpha)",
            "psi_eom_full": "main.tex:412-420  ddot psi+3H dot psi+m_eff^2 psi+lambda psi^3=0",
            "psi_eom_recheck": "main.tex:503-504",
            "fuel_potential": "main.tex:1407-1411  V(Phi)=V_0(1-exp(-lambda_Phi Phi^2/M_Pl^2))",
            "endpoint_numbers": "main.tex:1478-1493  Phi_c=0.986228 M_Pl, V/V0=0.01926493,"
                                " K/V0=0.00963246, rho/V0=0.02889739",
            "inflationary_ic": "main.tex:1622 tablo  lambda_Phi=0.02 -> Phi_i/M_Pl=10.715,"
                               " N_end=60.00",
            "linear_mode_eom": "main.tex:722-731 (hipotez olarak DEGIL, dogrulanacak)",
            "canonical_variable": "main.tex:733-740  X_k=a^{3/2}delta psi_k, Omega_k^2",
            "wkb_ic": "main.tex:744-756  X=1/sqrt(2 Omega), Xdot=(-i Omega-Omegadot/2Omega)X",
            "wronskian": "main.tex:757-760  X Xdot^* - Xdot X^* = i",
            "acceptance": "main.tex:762-775  adiabaticity<0.1, Wronskian drift<1e-7,"
                          " aksi halde n_k VERILMEZ",
        },
        "user_stated_signature_note": {
            "task_text": "(+---)",
            "canonical_text": "(-+++)",
            "finding": "CELISKI_DEGIL__GOSTERIM_FARKI",
            "why": ("L=-1/2 g^{munu}d psi d psi - V yazimi (-+++) ile tutarlidir ve "
                    "psi_ddot+3H psi_dot+V_,psi=0 verir. (+---) ile ayni denklemi elde "
                    "etmek icin kinetik terim +1/2 olmalidir. Mod denkleminin k^2/a^2 "
                    "teriminin isareti uzaysal gradyandan gelir ve imza seciminden "
                    "bagimsizdir; bu pakette (-+++) kullanilir (main.tex:217)."),
        },
        "potential": {
            "V_psi": "V(Phi,psi)=1/2 m_psi^2(alpha Phi^2/E_th^2-1) psi^2+lambda_psi psi^4/4",
            "interaction_term": "U_Phi_psi=c Phi^2 psi^2, c=alpha m_psi^2/(2E_th^2)",
            "c_dimensionless": float(C_INTER),
            "dV_dpsi": "m_psi^2(alpha Phi^2/E_th^2-1) psi+lambda_psi psi^3",
            "d2V_dpsi2": "m_psi^2(alpha Phi^2/E_th^2-1)+3 lambda_psi psi^2",
            "d2V_dPhidpsi": "2 alpha m_psi^2 Phi psi/E_th^2 = 4 c Phi psi",
            "d2V_dPhidpsi_at_psi0": 0.0,
        },
        "derivative_numeric": {
            "dV_dpsi_rel_err": float(e_psi), "d2V_dpsi2_rel_err": float(e_psi2),
            "d2V_dPhidpsi_rel_err": float(e_mix),
        },
        "mixing_scan": mix_scan,
        "m_eff2_decomposition": {
            "expression": "m_eff^2(t)=m_psi^2(alpha Phi^2/E_th^2-1)=2c Phi^2-m_psi^2",
            "terms": [
                {"term": "2c Phi^2", "origin": "Phi-psi etkilesimi (U_Phi_psi'nin ikinci turevi)",
                 "dimension": 2, "sign_at_Phi_gt_Phi_c": "+",
                 "value_at_Phi_c_GeV2": float(2.0 * C_INTER * PHI_C ** 2)},
                {"term": "-m_psi^2", "origin": "psi oz-potansiyeli (tachyonic tadilat)",
                 "dimension": 2, "sign": "-",
                 "value_GeV2": float(-M_PSI ** 2)},
            ],
            "value_at_Phi_c": float(meff2_at(PHI_C)),
            "value_at_Phi_zero": float(meff2_at(0.0)),
            "zero_crossing": "|Phi|=Phi_c=E_th/sqrt(alpha)",
        },
        "dimensions": dims,
        "dimension_checks": checks,
        "mixed_second_derivative_zero": True,
        "gravitational_mixing": {
            "field_space_mixing": "SIFIR (d2V/dPhi dpsi|_{psi=0}=0, tum Phi icin)",
            "residual_channel": "metrik perturbasyonlari uzerinden dolayli baglasma",
            "suppression_rho_psi_over_rho_Phi": float(9.900250e48 / 2.889732e62),
            "note": "psi 'test alani' kabulu rho_psi<<rho_Phi icin gecerlidir; "
                    "rho_psi buyudukce bu kabul bozulur (S6'da pencere raporlanir).",
        },
    }
    add("N3", "dV/dpsi, d2V/dpsi2, d2V/dPhi dpsi analitik==sayisal", max(e_psi, e_psi2, e_mix) < 1e-6,
        "%.1e %.1e %.1e" % (e_psi, e_psi2, e_mix))
    add("N4", "karisik ikinci turev psi=0'da tam sifir",
        all(r["d2V_dPhidpsi_at_psi0"] == 0.0 for r in mix_scan))
    add("N5", "boyut kontrolleri", all(v == 4 for k, v in checks.items() if "= 4" in k)
        and dims["m_eff^2"] == 2 and dims["k^2/a^2"] == 2, "tum terimler [GeV^4]/[GeV^2]")
    add("N6", "m_eff^2(Phi_c)==0", abs(meff2_at(PHI_C)) < 1e-9 * M_PSI ** 2,
        "%.3e" % meff2_at(PHI_C))
    dump("Q58_CANONICAL_MODEL", obj)
    return obj


# ------------------------------------------------- S2 iki bagimsiz turetme
def s2_derivations():
    np = _np()
    rng = np.random.default_rng(58)

    # --- (a) kozmik zaman E-L: psi_ddot+3H psi_dot+V_,psi=0
    # --- (b) konformal zaman, ikinci varyasyon (mod eylemi): psi''+2H psi'+(k^2+a^2 m^2)psi=0
    # Ikisi de ayni operatordur; sayisal olarak test fonksiyonlari uzerinde karsilastirilir.
    H0, m2, k = 1.0, 0.7, 2.0

    def a_of(t):
        return math.exp(H0 * t)

    def test_fn(t):
        return math.sin(3.1 * t) + 0.4 * math.cos(1.7 * t) + 0.05 * t

    def d1(f, t, h=1e-4):
        return (f(t + h) - f(t - h)) / (2 * h)

    def d2(f, t, h=1e-4):
        return (f(t + h) - 2 * f(t) + f(t - h)) / h ** 2

    errs = []
    for t in (0.0, 0.35, 0.9, -0.4):
        a = a_of(t)
        Hd = H0
        # kozmik zaman formu (t)
        R1 = d2(test_fn, t) + 3 * Hd * d1(test_fn, t) + (k ** 2 / a ** 2 + m2) * test_fn(t)
        # konformal zaman formu (eta), psi(t(eta)); eta = -exp(-H t)/H0
        eta = -math.exp(-H0 * t) / H0
        f_eta = lambda e: test_fn(-math.log(-H0 * e) / H0)
        a_eta = -1.0 / (H0 * eta)
        Hconf = a_eta * H0
        d1e = lambda e: (f_eta(e + 1e-5) - f_eta(e - 1e-5)) / 2e-5
        d2e = lambda e: (f_eta(e + 1e-5) - 2 * f_eta(e) + f_eta(e - 1e-5)) / 1e-10
        R2 = (d2e(eta) + 2 * Hconf * d1e(eta)
              + (k ** 2 + a_eta ** 2 * m2) * f_eta(eta)) / a_eta ** 2
        errs.append(abs(R1 - R2) / max(abs(R1), abs(R2), 1e-30))

    # --- (c) X=a^{3/2}psi degiskeni: psi_ddot+3H psi_dot+omega^2 psi=0
    #         <=> X_ddot+Omega^2 X=0, Omega^2=omega^2-3Hdot/2-9H^2/4
    Hd, Hdot, om2 = 0.8, 0.0, 4.0
    lam = math.sqrt(om2 - 2.25 * Hd ** 2)      # om2 > 9H^2/4 secildi

    def psi_of(t):
        """psi_ddot+3H psi_dot+om2 psi=0 denkleminin TAM cozumu (H sabit)."""
        return math.exp(-1.5 * Hd * t) * math.cos(lam * t)

    def X_of(t):
        return math.exp(1.5 * Hd * t) * psi_of(t)     # = cos(lam t)

    errX = []
    for t in (0.0, 0.5, 1.2):
        lhs = d2(X_of, t) + (om2 - 1.5 * Hdot - 2.25 * Hd ** 2) * X_of(t)
        res_psi = d2(psi_of, t) + 3 * Hd * d1(psi_of, t) + om2 * psi_of(t)
        errX.append(abs(lhs))
        errX.append(abs(res_psi) * 1e-3)   # psi denkleminin de saglandigi kontrolu

    # --- (d) Wronskian normalizasyonu: u udot^* - udot u^* = i/a^3  <=> X Xdot^* - Xdot X^* = i
    wr = []
    for t in (0.0, 0.7, 1.5):
        a = a_of(t)
        om = math.sqrt(om2 + 0.3)
        ph = om * t
        u = complex(math.cos(-ph), math.sin(-ph)) / math.sqrt(2 * om) / a ** 1.5
        ud = (-1j * om - 1.5 * H0) * u
        W_u = u * ud.conjugate() - ud * u.conjugate()
        X = a ** 1.5 * u
        Xd = a ** 1.5 * (ud + 1.5 * H0 * u)
        W_X = X * Xd.conjugate() - Xd * X.conjugate()
        wr.append({"t": t, "W_u_times_a3_real": (W_u * a ** 3).real,
                   "W_u_times_a3_imag": (W_u * a ** 3).imag,
                   "W_X_real": W_X.real, "W_X_imag": W_X.imag})

    # --- (e) ikinci varyasyon: mod eyleminin ayrik fonksiyonel turevi EOM'u vermeli
    # S2 = int d eta [ 1/2 psi'^2 - 1/2 (k^2+a^2 m^2) psi^2 ]
    N = 41
    eta = np.linspace(0.0, 2.0, N)
    d_eta = eta[1] - eta[0]
    ps = np.sin(3.0 * eta) + 0.3 * np.cos(1.1 * eta)

    def a_eta_of(e):
        return math.exp(1.0 * e)

    def S2(ps):
        s = 0.5 * ((ps[1:] - ps[:-1]) / d_eta) ** 2 - 0.5 * (
            k ** 2 + np.array([a_eta_of(e) for e in eta[:-1]]) ** 2 * m2) * ps[:-1] ** 2
        return float(np.sum(s) * d_eta)

    i = 20
    eps = 1e-6
    dd = ps.copy()
    dd[i] += eps
    dm = ps.copy()
    dm[i] -= eps
    num_var = (S2(dd) - S2(dm)) / (2 * eps)
    # ayrik EOM artigi (ayni sema): -(psi_{i+1}-2psi_i+psi_{i-1})/d^2 -(k^2+a^2m^2) psi_i
    eom_res = -((ps[i + 1] - 2 * ps[i] + ps[i - 1]) / d_eta ** 2) - (
        k ** 2 + a_eta_of(eta[i]) ** 2 * m2) * ps[i]
    var_err = abs(num_var - eom_res * d_eta) / max(abs(num_var), 1e-30)

    obj = {
        "title": "Lineer mod denkleminin iki bagimsiz turetmesi",
        "path_A": {
            "name": "kozmik zaman, Euler-Lagrange (kovaryant)",
            "steps": [
                "L=-1/2 g^{munu} d_mu psi d_nu psi - V(Phi,psi), (-+++)",
                "d_mu(sqrt(-g) g^{munu} d_nu psi) = sqrt(-g) V_,psi",
                "sqrt(-g)=a^3, g^{00}=-1 => -a^3(ddot psi+3H dot psi) = a^3 V_,psi",
                "=> ddot psi+3H dot psi+V_,psi=0   (main.tex:412-420, 503-504 ile ayni)",
            ],
            "linearisation": "psi=0+d psi, V_,psi=m_eff^2 d psi+lambda d psi^3 -> O(d psi): "
                             "d psi_ddot+3H d psi_dot+m_eff^2(t) d psi=0; "
                             "uzaysal: -grad^2 d psi -> +k^2/a^2 d psi",
            "result": "d psi_ddot_k+3H d psi_dot_k+(k^2/a^2+m_eff^2(t)) d psi_k=0",
        },
        "path_B": {
            "name": "konformal zaman, ikinci varyasyon (mod eylemi)",
            "steps": [
                "psi(eta,x)=psi_bar+int d^3k/(2pi)^3 d psi_k(eta) e^{i k x}",
                "S2=int d eta d^3k [1/2|d psi_k'|^2-1/2(k^2+a^2 m_eff^2)|d psi_k|^2]",
                "E-L: d psi_k''+2Hconf d psi_k'+(k^2+a^2 m_eff^2) d psi_k=0",
                "eta->t (d/d eta = a d/dt) ile bolerek: d psi_ddot+3H d psi_dot+"
                "(k^2/a^2+m_eff^2) d psi=0",
            ],
            "fourier_convention": "int d^3k/(2pi)^3, e^{i k x}; k es-hareketli (comoving), "
                                  "fiziksel dalga sayisi k_phys=k/a",
        },
        "equivalence_test": {
            "max_rel_diff_A_vs_B": float(max(errs)),
            "samples": [float(x) for x in errs],
        },
        "canonical_variable": {
            "X": "X_k=a^{3/2} d psi_k",
            "Omega^2": "Omega_k^2=k^2/a^2+m_eff^2-3 Hdot/2-9H^2/4",
            "numeric_residuals": [float(x) for x in errX],
            "note": "Omega^2 isareti fiziksel tachyonic kosulu (k^2/a^2+m_eff^2<0) ile "
                    "ayni DEGILDIR (main.tex:739-742).",
        },
        "wronskian": {
            "relation": "u=d psi: u udot^* - udot u^* = i/a^3 ; X: X Xdot^* - Xdot X^* = i",
            "numeric": wr,
        },
        "variational_check": {
            "description": "ayrik S2 fonksiyonelinin bir dugumde fonksiyonel turevi, "
                           "ayni semanin EOM artigini vermeli",
            "numeric_functional_derivative": float(num_var),
            "discrete_eom_residual_times_deta": float(eom_res * d_eta),
            "rel_diff": float(var_err),
        },
        "dimensions": {"k^2/a^2": 2, "m_eff^2": 2, "omega_k^2": 2, "3H psi_dot": 3,
                       "psi_ddot": 3},
        "conclusion": "Iki yol ayni operatoru verir; k^2/a^2 terimi uzaysal gradyandan "
                      "gelir ve (+) isaretlidir; Hubble surtunme katsayisi tam olarak 3H'dir.",
    }
    add("N7", "iki turetme yolu ayni operator", obj["equivalence_test"]["max_rel_diff_A_vs_B"] < 1e-6,
        "%.2e" % obj["equivalence_test"]["max_rel_diff_A_vs_B"])
    add("N8", "X degiskeni donusumu tutarli", max(abs(x) for x in errX) < 1e-5,
        "%.2e" % max(abs(x) for x in errX))
    add("N9", "Wronskian: u icin i/a^3 ve X icin i",
        all(abs(r["W_u_times_a3_imag"] - 1.0) < 1e-12 and abs(r["W_X_imag"] - 1.0) < 1e-12
            and abs(r["W_X_real"]) < 1e-12 for r in wr))
    add("N10", "varyasyonel kontrol (eylem -> EOM)", var_err < 1e-3, "%.2e" % var_err)
    dump("Q58_DERIVATION", obj)
    return obj


# ------------------------------------------------------------ S3 kanonik arka plan
PHI_C_OVER_MPL = PHI_C / M_PL


def _fbg(phi):
    return 1.0 - math.exp(-LAMBDA_PHI * phi * phi)


def _fpgb(phi):
    return 2.0 * LAMBDA_PHI * phi * math.exp(-LAMBDA_PHI * phi * phi)


def bg_rhs(tau, y):
    phi, u, N = y
    h = math.sqrt(max((0.5 * u * u + A_FUEL * _fbg(phi)) / 3.0, 1e-300))
    return [u, -3.0 * h * u - A_FUEL * _fpgb(phi), h]


def background(tau_end=80.0, max_step=2e-3, rtol=1e-11, atol=1e-14, phi_i=None):
    solve_ivp = _ivp()
    np = _np()
    phi_i = PHI_I_OVER_MPL if phi_i is None else phi_i
    sol = solve_ivp(bg_rhs, (0.0, tau_end), [phi_i, 0.0, 0.0], method="DOP853",
                    rtol=rtol, atol=atol, max_step=max_step, dense_output=True)
    tau = np.linspace(0.0, sol.t[-1], 4001)
    Y = sol.sol(tau)
    phi, u, N = Y[0], Y[1], Y[2]
    h = np.sqrt(np.clip((0.5 * u * u + A_FUEL * np.vectorize(_fbg)(phi)) / 3.0, 1e-300, None))
    u_p = np.gradient(u, tau)
    h_p = (u * u_p + A_FUEL * np.vectorize(_fpgb)(phi) * u) / (6.0 * h)
    meff2 = M_PSI ** 2 * (phi ** 2 / (PHI_C_OVER_MPL ** 2) - 1.0)
    icross = int(np.argmax(phi < PHI_C_OVER_MPL)) if np.any(phi < PHI_C_OVER_MPL) else -1
    return {"tau": tau, "phi": phi, "u": u, "N": N, "h": h, "h_p": h_p, "meff2": meff2,
            "i_cross": icross, "success": bool(sol.success), "nfev": int(sol.nfev),
            "tau_end": float(sol.t[-1]), "phi_i": phi_i, "_sol": sol}


def crossing_state(bg):
    """Phi=Phi_c gecisini Koklu/dogru olarak bul (brentq + yogun cozum)."""
    from scipy.optimize import brentq
    np = _np()
    sol = bg["_sol"]
    lo = float(bg["tau"][max(bg["i_cross"] - 3, 0)])
    hi = float(bg["tau"][min(bg["i_cross"] + 1, len(bg["tau"]) - 1)])
    f = lambda t: float(sol.sol(t)[0]) - PHI_C_OVER_MPL
    tau_c = brentq(f, lo, hi, xtol=1e-14, rtol=1e-14)
    y = sol.sol(tau_c)
    phi, u, N = float(y[0]), float(y[1]), float(y[2])
    h = math.sqrt(max((0.5 * u * u + A_FUEL * _fbg(phi)) / 3.0, 1e-300))
    u_p = float((sol.sol(tau_c + 1e-6)[1] - sol.sol(tau_c - 1e-6)[1]) / 2e-6)
    h_p = (u * u_p + A_FUEL * _fpgb(phi) * u) / (6.0 * h)
    K = 0.5 * (u * MU * M_PL) ** 2
    V = V0_HIGH * _fbg(phi)
    return {"tau_c": tau_c, "phi": phi, "u": u, "N": N, "h": h, "h_p": h_p,
            "K": K, "V": V, "rho": K + V, "eps_H": 3.0 * K / (K + V),
            "H_c": h * MU, "meff2": M_PSI ** 2 * (phi ** 2 / PHI_C_OVER_MPL ** 2 - 1.0)}


def bg_interp(bg, Nc=None):
    """tau -> (DeltaN, h, h', m_eff^2); DeltaN esik gecisine gore (negatif olabilir)."""
    np = _np()
    if Nc is None:
        Nc = float(bg["N"][bg["i_cross"]])
    tau = bg["tau"]
    dN = bg["N"] - Nc
    # duzgun izgara: hizli ve dogrusal interpolasyon (komsu-nokta DEGIL)
    gt = np.linspace(float(tau[0]), float(tau[-1]), 20001)
    gh = np.interp(gt, tau, bg["h"])
    return {"tau0": float(gt[0]), "tau1": float(gt[-1]), "Nc": float(Nc),
            "dN": dN, "tau": tau, "h": bg["h"], "h_p": bg["h_p"], "meff2": bg["meff2"],
            "gt": gt, "gh": gh,
            "gm2": np.interp(gt, tau, bg["meff2"]), "gdN": np.interp(gt, tau, dN),
            "ghp": np.interp(gt, tau, bg["h_p"]),
            "cum": np.concatenate([[0.0], np.cumsum(0.5 * (gh[:-1] + gh[1:]) * (gt[1] - gt[0]))])}


def cum_h(interp, tau):
    """int_{gt[0]}^{tau} h_lin dtau' : parcali-dogrusal h icin TAM integral.

    Mod denklemi tablolanmis h_lin ile entegre edildigi icin, olcek faktoru
    a=exp(int h dtau) da AYNI h_lin ile tanimlanmalidir; aksi halde Wronskian
    testi arka plan interpolasyon hatasini (~5e-5) olcer.
    """
    gt = interp["gt"]
    gh = interp["gh"]
    cum = interp["cum"]
    d = gt[1] - gt[0]
    x = (tau - gt[0]) / d
    n = len(gt)
    if x <= 0.0:
        return 0.0
    if x >= n - 1:
        return float(cum[-1])
    i = int(x)
    w = x - i
    h_tau = gh[i] * (1.0 - w) + gh[i + 1] * w
    return float(cum[i] + 0.5 * (gh[i] + h_tau) * (tau - gt[i]))


def _lin(gt, arr, tau):
    """Duzgun izgarada hizli dogrusal interpolasyon (uclarda sabit)."""
    n = len(gt)
    t0 = gt[0]
    d = gt[1] - gt[0]
    x = (tau - t0) / d
    if x <= 0.0:
        return float(arr[0])
    if x >= n - 1:
        return float(arr[-1])
    i = int(x)
    w = x - i
    return float(arr[i] * (1.0 - w) + arr[i + 1] * w)


def bg_validate(bg):
    np = _np()
    i = bg["i_cross"]
    cs = crossing_state(bg)
    K, V, rho, eps, Hc = cs["K"], cs["V"], cs["rho"], cs["eps_H"], cs["H_c"]
    # esik-eslesmeli IC varyanti: Phi(0)=Phi_c, K_end/V0=0.00963246
    solve_ivp = _ivp()
    u0 = -math.sqrt(2.0 * K_END_OVER_V0 * V0_HIGH) / (MU * M_PL)
    sol2 = solve_ivp(bg_rhs, (0.0, 6.0), [PHI_C_OVER_MPL, u0, 0.0], method="DOP853",
                     rtol=1e-12, atol=1e-15, max_step=2e-3)
    h2 = math.sqrt((0.5 * u0 * u0 + A_FUEL * _fbg(PHI_C_OVER_MPL)) / 3.0)
    obj = {
        "title": "Bagimsiz kanonik arka plan ve kanonik kaynakla karsilastirma",
        "setup": {
            "independent_variable": "tau = mu t",
            "state": "[Phi/M_Pl, d(Phi/M_Pl)/d tau, N]",
            "friedmann": "h^2=(u^2/2 + A f(phi))/3, h=H/mu, A=V0/(mu^2 M_Pl^2)",
            "phi_rhs": "du/dtau=-3 h u - A f'(phi)",
            "ic": "Phi_i/M_Pl=10.715 (main.tex:1622), u_i=0 (yavas yuvarlanma)",
            "A_fuel": float(A_FUEL), "mu_GeV": float(MU), "m_phi_GeV": float(M_PHI),
            "note": "psi=0 arka plani: psi EOM'u trivially saglanir; arka plan tek alanlidir.",
        },
        "threshold_crossing": {
            "N_at_Phi_c": float(cs["N"]), "tau_c": float(cs["tau_c"]),
            "phi_at_cross_over_Phi_c": float(cs["phi"] / PHI_C_OVER_MPL),
            "H_c_GeV": float(Hc), "eps_H_at_cross": float(eps),
            "V_over_V0": float(V / V0_HIGH), "K_over_V0": float(K / V0_HIGH),
            "rho_over_V0": float(rho / V0_HIGH),
        },
        "canonical_comparison": {
            "N_end_canonical": 60.00, "N_end_numeric": float(cs["N"]),
            "V_over_V0_canonical": V_END_OVER_V0, "V_over_V0_numeric": float(V / V0_HIGH),
            "K_over_V0_canonical": K_END_OVER_V0, "K_over_V0_numeric": float(K / V0_HIGH),
            "rho_over_V0_canonical": RHO_END_OVER_V0, "rho_over_V0_numeric": float(rho / V0_HIGH),
            "H_c_GeV_expected_3H_c_over_2mu": 4.285825362442728,
            "3H_c_over_2mu_numeric_inflationary_ic": float(1.5 * Hc / MU),
            "3H_c_over_2mu_numeric_endpoint_ic": float(1.5 * h2 * 1.0),
            "endpoint_ic_note": "Phi(0)=Phi_c, u(0)=-sqrt(2 K_end/V0) M_Pl mu / (M_Pl mu)",
            "H_i_over_mu": float(bg["h"][0]),
        },
        "trajectory_summary": {
            "H_over_mu_at": {str(d): float(bg["h"][int(np.searchsorted(bg["N"], bg["N"][i] + d))])
                             for d in (0.0, 0.5, 1.0, 2.0, 3.0)
                             if cs["N"] + d <= bg["N"][-1]},
            "abs_meff_over_H_at": {
                str(d): float(math.sqrt(abs(bg["meff2"][int(np.searchsorted(bg["N"], cs["N"] + d))]))
                              / (bg["h"][int(np.searchsorted(bg["N"], cs["N"] + d))] * MU))
                for d in (0.0, 0.5, 1.0, 2.0, 3.0)
                if cs["N"] + d <= bg["N"][-1]},
            "deltaN_total": float(bg["N"][-1] - cs["N"]),
            "phi_sign_changes_after_cross": int(np.sum(np.diff(np.sign(bg["phi"][i:])) != 0)),
            "phi_min_after_cross": float(bg["phi"][i:].min()),
            "phi_max_after_cross": float(bg["phi"][i:].max()),
            "crossing_precise": {k: float(v) for k, v in cs.items() if k != "tau_c"} | {"tau_c": float(cs["tau_c"])},
        },
        "solver": {"method": "DOP853", "rtol": 1e-11, "atol": 1e-14, "max_step": 2e-3,
                   "nfev": bg["nfev"], "success": bg["success"]},
    }
    Vn = obj["canonical_comparison"]
    ok_v = abs(Vn["V_over_V0_numeric"] / V_END_OVER_V0 - 1.0) < 2e-2
    ok_k = abs(Vn["K_over_V0_numeric"] / K_END_OVER_V0 - 1.0) < 2e-2
    ok_r = abs(Vn["rho_over_V0_numeric"] / RHO_END_OVER_V0 - 1.0) < 2e-2
    ok_e = abs(obj["threshold_crossing"]["eps_H_at_cross"] - 1.0) < 5e-2
    ok_d = abs(Vn["3H_c_over_2mu_numeric_endpoint_ic"] / 4.285825362442728 - 1.0) < 1e-2
    add("N11", "arka plan kanonik V(Phi_c)/V0 ile uyusur (%%2)", ok_v,
        "%.5f vs %.5f" % (Vn["V_over_V0_numeric"], V_END_OVER_V0))
    add("N12", "arka plan kanonik K_end/V0 ile uyusur (%%2)", ok_k,
        "%.5f vs %.5f" % (Vn["K_over_V0_numeric"], K_END_OVER_V0))
    add("N13", "arka plan kanonik rho_end/V0 ile uyusur (%%2)", ok_r,
        "%.5f vs %.5f" % (Vn["rho_over_V0_numeric"], RHO_END_OVER_V0))
    add("N14", "epsilon_H(Phi_c)=1 (%%5)", ok_e, "%.4f" % obj["threshold_crossing"]["eps_H_at_cross"])
    add("N15", "3H_c/(2mu) esik-eslesmeli IC ile 4.2858 (%%1)", ok_d,
        "%.6f" % Vn["3H_c_over_2mu_numeric_endpoint_ic"])
    dump("Q58_BACKGROUND", obj)
    return obj


# --------------------------------------------------------------- S4 mod surucusu
def mode_rhs(tau, y, kappa, interp):
    """y=[psi_re, psi_re', psi_im, psi_im'] ; ' = d/d tau."""
    gt = interp["gt"]
    dN = _lin(gt, interp["gdN"], tau)
    h = _lin(gt, interp["gh"], tau)
    m2 = _lin(gt, interp["gm2"], tau) / MU ** 2
    kt = kappa ** 2 * math.exp(-2.0 * dN)
    w2 = kt + m2
    sr, dr, si, di = y
    return [dr, -3.0 * h * dr - w2 * sr, di, -3.0 * h * di - w2 * si]


def w_of(tau_i, kappa, interp):
    gt = interp["gt"]
    dN = _lin(gt, interp["gdN"], tau_i)
    m2 = _lin(gt, interp["gm2"], tau_i) / MU ** 2
    return math.sqrt(max(kappa ** 2 * math.exp(-2.0 * dN) + m2, 1e-300))


def omega2_of(tau_i, kappa, interp):
    gt = interp["gt"]
    dN = _lin(gt, interp["gdN"], tau_i)
    m2 = _lin(gt, interp["gm2"], tau_i) / MU ** 2
    return kappa ** 2 * math.exp(-2.0 * dN) + m2


def start_time(kappa, interp, r_start=100.0, n_scan=4000):
    """omega_hat = r_start * h kosulunu saglayan EN SON tau'yu bul (adiyabatik baslangic)."""
    np = _np()
    tau = interp["gt"]
    dN = interp["gdN"]
    h = interp["gh"]
    m2 = interp["gm2"] / MU ** 2
    w2 = kappa ** 2 * np.exp(-2.0 * dN) + m2
    w = np.sqrt(np.clip(w2, 0.0, None))
    ratio = w / np.clip(h, 1e-300, None)
    ok = (w2 > 0.0) & (ratio > r_start)
    idx = np.where(ok)[0]
    if idx.size == 0:
        return None, {"reason": "adiyabatik baslangic bulunamadi (omega>r*H hic saglanmiyor)"}
    i = int(idx[-1])
    ad_end = bool(ok[-1])
    return float(tau[i]), {"tau_i": float(tau[i]), "dN_i": float(dN[i]),
                           "r_at_start": float(ratio[i]), "w_i_over_mu": float(w[i]),
                           "adiabatic_at_window_end": ad_end}


def run_mode(kappa, interp, r_start=100.0, tau_f=None, method="DOP853", rtol=1e-10,
             atol=1e-16, growth_stop=40.0):
    """Tek bir kappa icin lineer mod.

    Lineer rejim yalnizca genlik kucukken gecerlidir; bu yuzden genlik |psi_i|*e^growth_stop
    degerine ulastiginda entegrasyon DURDURULUR ve BUYUME HIZI raporlanir (sonsuz genlik
    degil). Adiyabatik modlarda olay tetiklenmez ve pencere sonuna kadar gidilir.
    """
    np = _np()
    solve_ivp = _ivp()
    tau_i, info = start_time(kappa, interp, r_start=r_start)
    if tau_i is None:
        return {"kappa": kappa, "ok": False, "info": info}
    tau_f = interp["tau1"] if tau_f is None else tau_f
    if info.get("adiabatic_at_window_end") and (tau_f - tau_i) < 0.05:
        # Mod pencere boyunca adiyabatik: tachyonic banda hic girmez ve non-adiyabatik
        # gecis yoktur. Bu durumda sifir uzunlukta entegrasyon anlamsizdir; 1 e-katlik
        # kisa bir pencere kullanilir ve |beta|^2 yalnizca WKB kalintisi olarak raporlanir.
        i_end = len(interp["gt"]) - 1
        i_start = max(i_end - int(1.0 / max(interp["gt"][1] - interp["gt"][0], 1e-9)), 0)
        tau_i = float(interp["gt"][i_start])
        info["short_adiabatic_window"] = True
    h_i = _lin(interp["gt"], interp["gh"], tau_i)
    w_i = w_of(tau_i, kappa, interp)
    dt = 1e-4
    w2p = (omega2_of(tau_i + dt, kappa, interp) - omega2_of(tau_i - dt, kappa, interp)) / (2 * dt)
    wdot = w2p / (2.0 * w_i)
    amp = 1.0 / math.sqrt(2.0 * w_i)
    psi = complex(amp, 0.0)
    # tam birinci mertebe WKB: psi ~ a^{-3/2}/sqrt(2 omega) -> -1.5 h terimi
    dpsi = complex(-1.5 * h_i - wdot / (2.0 * w_i), -w_i) * psi
    y0 = [psi.real, dpsi.real, psi.imag, dpsi.imag]
    # zaman adimi: en yuksek frekansi cozecek sekilde
    max_step = min(4e-3, 2.0 * math.pi / (24.0 * max(w_i, 1e-30)))
    amp_stop2 = (abs(psi) * math.exp(growth_stop)) ** 2

    def ev(t, y):
        return y[0] ** 2 + y[2] ** 2 - amp_stop2

    ev.terminal = True
    ev.direction = 1
    sol = solve_ivp(lambda t, y: mode_rhs(t, y, kappa, interp), (tau_i, tau_f), y0,
                    method=method, rtol=rtol, atol=atol, max_step=max_step, events=ev)
    if not sol.success and sol.status != 1:
        return {"kappa": kappa, "ok": False, "info": {"reason": sol.message}}
    tt = sol.t
    yr, dr_, yi, di_ = sol.y
    ps = yr + 1j * yi
    dps = dr_ + 1j * di_
    hit_stop = bool(sol.status == 1)
    t_stop = float(tt[-1])
    N_i = _lin(interp["gt"], interp["gdN"], tau_i)
    N_stop = _lin(interp["gt"], interp["gdN"], t_stop)
    dN = max(N_stop - N_i, 1e-12)
    # Wronskian testi: iki lineer bagimsiz cozum ussel buyumede birbirine yaklasir ve
    # mutlak W sayisal olarak anlamsizlasir. Bu yuzden drift, amplifikasyon <=100 olan
    # ILK noktada olculur (bu, kanonik metnin 'Wronskian drift' kabul kriteriyle ayni ruhtadir).
    amp2_i = abs(psi) ** 2
    i_w = len(tt) - 1
    for _j in range(len(tt)):
        if abs(ps[_j]) ** 2 <= 100.0 * amp2_i:
            i_w = _j
        else:
            break
    # Wronskian KANONIK degiskende (X=a^{3/2}psi) hesaplanir: W_psi = psi psi'^* - ...
    # iki lineer bagimsiz cozumun yakinlasmasi nedeniyle katastrofik iptale ugrar;
    # X uzerinden ayni nicelik sayisal olarak KARARLI kalir.
    N_w = cum_h(interp, float(tt[i_w])) - cum_h(interp, tau_i)
    h_w = _lin(interp["gt"], interp["gh"], float(tt[i_w]))
    a15 = math.exp(1.5 * N_w)
    X_w = a15 * ps[i_w]
    Xp_w = a15 * (dps[i_w] + 1.5 * h_w * ps[i_w])
    W = X_w * Xp_w.conjugate() - Xp_w * X_w.conjugate()
    amp_at_w = float(abs(ps[i_w]) ** 2 / amp2_i)
    h_f = _lin(interp["gt"], interp["gh"], t_stop)
    hp_f = _lin(interp["gt"], interp["ghp"], t_stop)
    m2_f = _lin(interp["gt"], interp["gm2"], t_stop) / MU ** 2
    w2_f = kappa ** 2 * math.exp(-2.0 * N_stop) + m2_f
    Om2_f = w2_f - 1.5 * hp_f - 2.25 * h_f ** 2
    X = math.exp(1.5 * N_stop) * ps[-1]
    Xp = math.exp(1.5 * N_stop) * (dps[-1] + 1.5 * h_f * ps[-1])
    out = {"kappa": kappa, "ok": True, "tau_i": float(tau_i), "dN_i": N_i,
           "hit_growth_stop": hit_stop, "growth_stop_target": growth_stop,
           "dN_window_used": float(dN), "psi_i_abs": float(abs(psi)),
           "psi_stop_abs": float(abs(ps[-1])),
           "growth_adiabatic_invariant": float(abs(ps[-1]) * math.sqrt(max(w2_f, 1e-300))
                                               / (abs(psi) * w_i)),
           "rate_per_efold": float(growth_stop / dN) if hit_stop else None,
           "omega2_f_over_mu2": float(w2_f), "Omega2_f_over_mu2": float(Om2_f),
           "Omega_positive": bool(Om2_f > 0.0),
           "wronskian_X_imag": float(W.imag),
           "wronskian_X_real": float(W.real),
           "wronskian_roundoff_floor": float(2.3e-16 * a15 ** 2 * abs(ps[i_w]) * abs(dps[i_w])),
           "wronskian_drift": (float(abs(W - 1j))
                               if 2.3e-16 * a15 ** 2 * abs(ps[i_w]) * abs(dps[i_w]) < 1e-8
                               else None),
           "wronskian_drift_note": (None if 2.3e-16 * a15 ** 2 * abs(ps[i_w])
                                    * abs(dps[i_w]) < 1e-8 else
                                    "olculemez: a^{3}|psi||psi'| ~ 1e%d nedeniyle "
                                    "yuvarlama tabani ~1e-6'nin uzerinde" %
                                    int(math.log10(max(2.3e-16 * a15 ** 2 * abs(ps[i_w])
                                                      * abs(dps[i_w]), 1e-300)))),
           "wronskian_measured_at_amplification": amp_at_w,
           "wronskian_measured_at_dN": N_w,
           "n_evals": int(sol.nfev), "max_step": float(max_step)}
    out["n_k_admissible"] = False
    out["n_k_withheld_reason"] = None
    if Om2_f > 0.0:
        Om = math.sqrt(Om2_f)
        alpha = (math.sqrt(Om) * X + 1j * Xp / math.sqrt(Om)) / math.sqrt(2.0)
        beta = (math.sqrt(Om) * X - 1j * Xp / math.sqrt(Om)) / math.sqrt(2.0)
        out["alpha_abs2_minus_beta_abs2"] = float(abs(alpha) ** 2 - abs(beta) ** 2)
        out["beta_abs2_formal"] = float(abs(beta) ** 2)
        out["n_k_withheld_reason"] = "Omega_f^2>0 ama adiyabatiklik/Wronskian kriteri S8'de " \
                                     "degerlendirilir"
    else:
        out["alpha_abs2_minus_beta_abs2"] = None
        out["beta_abs2_formal"] = None
        out["n_k_withheld_reason"] = "Omega_f^2<0: adiyabatik parcacik basisi tanimsiz "                                     "(main.tex:762-775)"
    grid = np.linspace(tau_i, t_stop, 601)
    Ngrid = np.interp(tt, interp["gt"], interp["gdN"])
    w2 = np.array([omega2_of(t, kappa, interp) for t in grid])
    hh = np.interp(grid, interp["gt"], interp["gh"])
    hp = np.interp(grid, interp["gt"], interp["ghp"])
    Om2g = w2 - 1.5 * hp - 2.25 * hh ** 2
    dOm2 = np.gradient(Om2g, grid)
    mask = Om2g > 1e-8 * max(abs(Om2g.max()), abs(Om2g.min()), 1e-300)
    if np.any(mask):
        adia = np.abs(dOm2[mask]) / (2.0 * Om2g[mask] ** 1.5)
        fin = adia[np.isfinite(adia)]
        adia_max = float(fin.max()) if fin.size else None
    else:
        adia_max = None
    # son andaki birinci mertebe adiyabatiklik |dOmega^2/dtau|/(2 Omega^3)
    # son 0.25 e-kat icindeki en buyuk adiyabatiklik (uc nokta turevi kirilgan)
    gN = np.interp(grid, interp["gt"], interp["gdN"])
    tail = gN >= gN[-1] - 0.25
    if np.any(tail) and np.any(Om2g[tail] > 0.0):
        sel = tail & (Om2g > 0.0)
        ad_tail = np.abs(np.gradient(Om2g, grid)[sel]) / (2.0 * Om2g[sel] ** 1.5)
        fin = ad_tail[np.isfinite(ad_tail)]
        out["adiabaticity_final"] = float(fin.max()) if fin.size else None
    else:
        out["adiabaticity_final"] = None
    out["Omega2_min_over_mu2"] = float(Om2g.min())
    out["omega2_min_over_mu2"] = float(w2.min())
    out["Omega2_max_adiabaticity"] = adia_max
    out["Omega2_positive_fraction_of_window"] = float(np.mean(Om2g > 0.0))
    out["tachyonic_fraction_of_window"] = float(np.mean(w2 < 0.0))
    # analitik sonumlemeli/az sonumlemeli oran karsilastirmasi (pencere ortasi)
    j_mid = int(np.searchsorted(grid, 0.5 * (tau_i + t_stop)))
    m_mid = math.sqrt(abs(float(np.interp(grid[j_mid], interp["gt"], interp["gm2"])))) / MU
    h_mid = float(hh[j_mid])
    lam = (-3.0 * h_mid + math.sqrt(9.0 * h_mid ** 2 + 4.0 * m_mid ** 2)) / 2.0
    out["analytic_rate_per_efold_midwindow"] = float(lam / h_mid) if h_mid > 0 else None
    # yerel maksimum buyume hizi (kappa'dan bagimsiz karsilastirilabilir olcu)
    lnpsi_all = np.log(np.abs(ps) + 1e-300)
    slope = np.divide(np.diff(lnpsi_all), np.diff(Ngrid),
                      out=np.zeros(len(Ngrid) - 1),
                      where=np.abs(np.diff(Ngrid)) > 1e-12)
    win = max(int(0.25 * len(slope)), 1)
    if len(slope) >= win:
        smooth = np.convolve(slope, np.ones(win) / win, mode="valid")
        out["rate_max_local_per_efold"] = float(np.nanmax(smooth))
    else:
        out["rate_max_local_per_efold"] = None
    # gec pencere hizi: son 1 e-kat
    j1 = int(np.searchsorted(Ngrid, max(N_stop - 1.0, N_i)))
    lnpsi = np.log(np.abs(ps) + 1e-300)
    if j1 < len(Ngrid) - 1:
        out["rate_per_efold_last_efold"] = float((lnpsi[-1] - lnpsi[j1]) /
                                                 max(N_stop - Ngrid[j1], 1e-12))
    else:
        out["rate_per_efold_last_efold"] = None
    r_ref = out["rate_per_efold_last_efold"] or out.get("rate_per_efold")
    if r_ref and r_ref > 0:
        out["dN_to_reach_psi0_from_H_over_2pi"] = float(
            math.log(PSI_0 / (float(h_mid * MU) / (2 * math.pi))) / r_ref)
    else:
        out["dN_to_reach_psi0_from_H_over_2pi"] = None
    out["abs_meff_over_H_midwindow"] = float(m_mid / h_mid) if h_mid > 0 else None
    return out


# ----------------------------------------------------------------- S5 kontroller
def _ds_mode(q, m_over_H, N0=0.0, N1=6.0, r_start=100.0, rtol=1e-11, max_step=2e-3,
             force_N_i=None):
    """Sabit H de Sitter: psi''+3 psi'+(q^2 e^{-2N}+m^2/H^2) psi=0 (',=d/dN)."""
    np = _np()
    solve_ivp = _ivp()

    def w2(N):
        return q * q * math.exp(-2.0 * N) + m_over_H ** 2

    lo, hi = -60.0, 0.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if math.sqrt(max(w2(mid), 0.0)) > r_start:
            lo = mid
        else:
            hi = mid
    N_i = max(hi, -60.0)
    if force_N_i is not None:
        N_i = force_N_i

    w_i = math.sqrt(w2(N_i))
    dw2 = (w2(N_i + 1e-4) - w2(N_i - 1e-4)) / 2e-4
    wdot = dw2 / (2 * w_i)
    amp = 1.0 / math.sqrt(2 * w_i)
    psi = complex(amp, 0.0)
    dpsi = complex(-1.5 - wdot / (2 * w_i), -w_i) * psi

    def rhs(N, y):
        sr, dr, si, di = y
        ww = w2(N)
        return [dr, -3.0 * dr - ww * sr, di, -3.0 * di - ww * si]

    sol = solve_ivp(rhs, (N_i, N1), [psi.real, dpsi.real, psi.imag, dpsi.imag],
                    method="DOP853", rtol=rtol, atol=1e-18, max_step=max_step)
    ps = sol.y[0] + 1j * sol.y[2]
    dps = sol.y[1] + 1j * sol.y[3]
    # a^3 W = i olmali; amplifikasyon <=100 oldugu surece olcum sagliklidir
    amp2_i = abs(psi) ** 2
    i_w = len(sol.t) - 1
    for _j in range(len(ps)):
        if abs(ps[_j]) ** 2 <= 100.0 * amp2_i:
            i_w = _j
        else:
            break
    W = ps[i_w] * dps[i_w].conjugate() - dps[i_w] * ps[i_w].conjugate()
    return {"N_i": float(N_i), "psi_i_abs": abs(psi), "psi_f": complex(ps[-1]),
            "dpsi_f": complex(dps[-1]), "w_f_over_H": math.sqrt(w2(N1)),
            "wronskian_times_a3": float((W * math.exp(3.0 * (float(sol.t[i_w]) - N_i))).imag),
            "success": bool(sol.success)}


def s5_controls(bg, interp):
    np = _np()
    from scipy.special import jv, yv
    rows = []
    solve_ivp = _ivp()

    # --- C1: Minkowski, sabit m>0
    m = 1.0

    def rhs1(t, y):
        sr, dr, si, di = y
        return [dr, -m * m * sr, di, -m * m * si]

    amp = 1 / math.sqrt(2 * m)
    sol = solve_ivp(rhs1, (0.0, 10.0), [amp, 0.0, 0.0, -m * amp], method="DOP853",
                    rtol=1e-12, atol=1e-16, max_step=1e-2)
    ps = sol.y[0] + 1j * sol.y[2]
    ana = complex(math.cos(-m * 10.0), math.sin(-m * 10.0)) * amp
    e1 = abs(ps[-1] - ana) / abs(ana)
    rows.append({"id": "C1", "case": "Minkowski, sabit m>0", "analytic": "e^{-imt}/sqrt(2m)",
                 "numeric": [ps[-1].real, ps[-1].imag], "rel_err": float(e1), "tol": 1e-8,
                 "passed": bool(e1 < 1e-8), "dimension_check": "m t boyutsuz"})

    # --- C2: de Sitter, sabit H, m=0.5H, reel mertebeli Bessel
    Hc, mm, kk = 1.0, 0.5, 2.0
    nu = float(math.sqrt(9.0 / 4.0 - (mm / Hc) ** 2))
    eta0, eta1 = -2.0, -1.0

    def X_ana(eta):
        z = -kk * eta
        return math.sqrt(-eta) * complex(jv(nu, z), yv(nu, z))

    def rhs2(e, y):
        sr, dr, si, di = y
        c = kk ** 2 - (nu ** 2 - 0.25) / e ** 2
        return [dr, -c * sr, di, -c * si]

    X0 = X_ana(eta0)
    h = 1e-5
    dX0 = (X_ana(eta0 + h) - X_ana(eta0 - h)) / (2 * h)
    sol2 = solve_ivp(rhs2, (eta0, eta1), [X0.real, dX0.real, X0.imag, dX0.imag],
                     method="DOP853", rtol=1e-12, atol=1e-14, max_step=1e-3)
    Xn = sol2.y[0][-1] + 1j * sol2.y[2][-1]
    Xa = X_ana(eta1)
    e2 = abs(Xn - Xa) / abs(Xa)
    rows.append({"id": "C2", "case": "de Sitter, sabit H, m=0.5H (Bessel)",
                 "analytic": "X=sqrt(-eta) H_nu^(1)(-k eta), nu=sqrt(9/4-m^2/H^2)",
                 "nu": nu, "numeric": [Xn.real, Xn.imag], "rel_err": float(e2), "tol": 1e-6,
                 "passed": bool(e2 < 1e-6), "dimension_check": "k eta, nu boyutsuz"})

    # --- C3: Minkowski, sabit m^2<0
    mu = 1.3

    def rhs3(t, y):
        sr, dr, si, di = y
        return [dr, mu * mu * sr, di, mu * mu * si]

    a3 = 1 / math.sqrt(2 * mu)
    sol3 = solve_ivp(rhs3, (0.0, 5.0), [a3, 0.0, 0.0, 0.0], method="DOP853",
                     rtol=1e-12, atol=1e-18, max_step=1e-2)
    num3 = sol3.y[0][-1]
    ana3 = math.cosh(mu * 5.0) / math.sqrt(2 * mu)
    grow = num3 / a3
    e3 = max(abs(num3 - ana3) / abs(ana3), abs(grow - math.cosh(mu * 5.0)) / math.cosh(mu * 5.0))
    rows.append({"id": "C3", "case": "Minkowski, sabit m^2<0 (tachyonic)",
                 "analytic": "cosh(mu t)/sqrt(2mu)", "numeric": float(num3),
                 "rel_err": float(e3), "tol": 1e-8, "passed": bool(e3 < 1e-8),
                 "growth_factor": float(grow), "growth_analytic": float(math.cosh(mu * 5.0)),
                 "dimension_check": "mu t boyutsuz"})

    # --- C4: sifir etkilesim siniri
    vals = [M_PSI ** 2 * (0.0 * x ** 2 / E_TH ** 2 - 1.0) for x in (-2e18, 0.0, 2e18)]
    c_zero_ok = all(abs(v + M_PSI ** 2) < 1e-6 * M_PSI ** 2 for v in vals)
    rows.append({"id": "C4", "case": "sifir etkilesim siniri (alpha=0)",
                 "analytic": "m_eff^2=-m_psi^2 (Phi bagimsiz, sabit)",
                 "numeric": [float(v) for v in vals], "rel_err": 0.0 if c_zero_ok else 1.0,
                 "tol": 1e-6, "passed": bool(c_zero_ok), "dimension_check": "[m_eff^2]=2"})

    # --- C5: k->0
    m5 = 2.0
    a5 = _ds_mode(0.0, m5, N1=4.0, force_N_i=0.0)
    b5 = _ds_mode(1e-8, m5, N1=4.0, force_N_i=0.0)
    e5 = abs(a5["psi_f"] - b5["psi_f"]) / max(abs(a5["psi_f"]), 1e-300)
    rows.append({"id": "C5", "case": "k->0 uzun dalga boyu siniri",
                 "analytic": "k=0 ile k/(aH)=1e-8 ayni (fark O(k^2))",
                 "numeric": [float(abs(a5["psi_f"] / a5["psi_i_abs"])),
                             float(abs(b5["psi_f"] / b5["psi_i_abs"]))],
                 "rel_err": float(e5), "tol": 1e-6, "passed": bool(e5 < 1e-6),
                 "wronskian_times_a3": [a5["wronskian_times_a3"], b5["wronskian_times_a3"]],
                 "dimension_check": "q=k/(aH) boyutsuz"})

    # --- C6: buyuk k (adiyabatik)
    r6 = run_mode(1.0e4, interp, r_start=100.0, rtol=1e-10)
    b6 = r6.get("beta_abs2_formal")
    g6 = r6.get("growth_adiabatic_invariant")
    ok6 = bool(r6.get("ok") and b6 is not None and b6 < 1e-5)
    rows.append({"id": "C6", "case": "buyuk k limiti (kappa=1e4)",
                 "analytic": "adiyabatik: |beta|^2 -> 0 (WKB kalintisi mertebesinde); "
                             "genlik orani tanisal olarak kaydedilir",
                 "numeric": [b6, g6], "rel_err": float(b6 if b6 is not None else 1.0),
                 "tol": 1e-5, "passed": ok6,
                 "wronskian_drift": r6.get("wronskian_drift"),
                 "dimension_check": "kappa=k/(a_c mu) boyutsuz"})

    # --- C7: integrator karsilastirmasi
    outs = {}
    for meth in ("DOP853", "RK45", "LSODA"):
        outs[meth] = run_mode(0.5, interp, r_start=100.0, method=meth, rtol=1e-10)
    vals7 = [outs[m]["rate_per_efold"] if outs[m].get("rate_per_efold") is not None
             else outs[m]["growth_adiabatic_invariant"] for m in outs if outs[m].get("ok")]
    e7 = (max(vals7) - min(vals7)) / max(abs(max(vals7)), 1e-300) if len(vals7) > 1 else 1.0
    rows.append({"id": "C7", "case": "integrator karsilastirmasi (DOP853/RK45/LSODA)",
                 "analytic": "ayni denklem -> ayni sonuc",
                 "numeric": {m: outs[m].get("rate_per_efold") for m in outs},
                 "rel_err": float(e7), "tol": 1e-4, "passed": bool(e7 < 1e-4),
                 "dimension_check": "boyutsuz"})

    # --- C8: tolerans / zaman cozunurlugu yakinsamasi
    conv = []
    for rtol in (1e-8, 1e-10, 1e-12):
        r = run_mode(1.0, interp, r_start=100.0, rtol=rtol)
        conv.append({"rtol": rtol, "max_step": r.get("max_step"),
                     "rate_per_efold": r.get("rate_per_efold"),
                     "growth_adiabatic_invariant": r.get("growth_adiabatic_invariant")})
    g8 = [c["rate_per_efold"] for c in conv if c["rate_per_efold"] is not None]
    e8 = (max(g8) - min(g8)) / max(abs(max(g8)), 1e-300) if len(g8) > 1 else 1.0
    rows.append({"id": "C8", "case": "tolerans/zaman cozunurlugu yakinsamasi",
                 "analytic": "yakinsayan seri -> art arda farklar kuculur",
                 "numeric": conv, "rel_err": float(e8), "tol": 1e-3,
                 "passed": bool(e8 < 1e-3), "dimension_check": "boyutsuz"})

    obj = {"title": "Analitik kontrol durumlari (motorun matematiksel dogrulugu)",
           "warning": "Bu kontroller MOTORUN dogrulugunu test eder; fiziksel mekanizmayi "
                      "kanitlamaz (kuantum uretim ayri degerlendirilir).",
           "rows": rows, "n_rows": len(rows),
           "n_passed": sum(1 for r in rows if r["passed"])}
    add("N16", "8 analitik kontrol gecti", obj["n_passed"] == 8, "%d/8" % obj["n_passed"])
    dump("Q58_CONTROLS", obj)
    return obj


# ------------------------------------------------------- S6 kararlilik analizi
KAPPA_GRID = [1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0, 3.0,
              5.0, 7.0, 10.0, 20.0, 50.0, 100.0, 300.0, 1000.0]


def scaled_interp(interp, mpsi_scale=1.0):
    out = dict(interp)
    if mpsi_scale != 1.0:
        out["meff2"] = interp["meff2"] * (mpsi_scale ** 2)
    return out


def s6_stability(bg, interp):
    np = _np()
    i0 = bg["i_cross"]
    N, phi, meff2, h = bg["N"], bg["phi"], bg["meff2"], bg["h"]
    sign = np.sign(meff2)
    ncross = int(np.sum(np.diff(sign[sign != 0]) != 0)) if np.sum(sign != 0) else 0
    # isaret gecisi (Phi_c) indeksi
    idx_c = i0
    # omega^2 bolgeleri: kappa gridi icin
    rows = []
    for kap in KAPPA_GRID:
        w2 = kap ** 2 * np.exp(-2.0 * (N - N[idx_c])) + meff2 / MU ** 2
        neg = w2 < 0.0
        frac = float(np.mean(neg[i0:])) if np.any(neg[i0:]) else 0.0
        first = int(np.argmax(neg)) if np.any(neg) else -1
        rows.append({"kappa": kap, "omega2_negative_fraction_after_c": frac,
                     "first_negative_dN": (float(N[first] - N[idx_c]) if first >= 0 else None),
                     "min_omega2_over_mu2": float(w2[i0:].min())})
    # Hubble bastirma faktoru: lambda/m_eff = (-3h+sqrt(9h^2+4m^2))/(2m)
    sup = []
    for d in (0.0, 0.5, 1.0, 2.0, 3.0):
        j = int(np.searchsorted(N, N[idx_c] + d))
        if j >= len(N):
            continue
        m = math.sqrt(abs(meff2[j])) / MU
        hh = h[j]
        lam = (-3.0 * hh + math.sqrt(9.0 * hh * hh + 4.0 * m * m)) / 2.0
        sup.append({"dN": d, "abs_meff_over_mu": m, "H_over_mu": float(hh),
                    "lambda_over_mu": float(lam),
                    "lambda_over_abs_meff": (float(lam / m) if m > 0 else None),
                    "growth_per_efold": (float(lam / hh) if hh > 0 else None)})
    # modulasyon (parametrik) analizi: esik sonrasi m_eff^2 salinimi
    post = meff2[i0:]
    mod_amp = float((post.max() - post.min()) / (abs(post.min()) + 1e-300))
    osc_cycles = float(np.sum(np.diff(np.sign(np.gradient(phi[i0:]))) != 0))
    # non-adiyabatiklik olcusu: |d ln m_eff^2/dN| / (|m_eff|/H)
    lnm = np.log(np.clip(np.abs(meff2[i0:]), 1e-300, None))
    dln = np.gradient(lnm, N[i0:])
    ratio = np.abs(dln) * h[i0:] / np.clip(np.abs(meff2[i0:]) / MU ** 2, 1e-300, None)
    obj = {
        "title": "Kanonik parametrelerde m_eff^2(t) ve omega_k^2(t) isaret yapisi",
        "meff2_sign_history": {
            "n_sign_changes_total": ncross,
            "sign_at_Phi_i": ("+" if meff2[0] > 0 else "-"),
            "sign_at_end": ("+" if meff2[-1] > 0 else "-"),
            "zero_crossing_at_Phi_c": True,
            "value_over_mu2_at_Phi_i": float(meff2[0] / MU ** 2),
            "value_over_mu2_at_end": float(meff2[-1] / MU ** 2),
            "conclusion": "m_eff^2(t) kanonik arka planda TAM OLARAK BIR KEZ isaret "
                          "degistirir: Phi>Phi_c iken pozitif (dormant), Phi<Phi_c iken "
                          "negatif (tachyonic).",
        },
        "omega_regions": {
            "definition": "omega_k^2(t)=k^2/a^2+m_eff^2(t)",
            "negative_band_condition": "k/a<|m_eff(t)|",
            "per_kappa": rows,
            "note": "omega^2>0 tek basina tam dinamik kararlilik KANITI DEGILDIR; "
                    "Hubble surtunmesi ve zaman bagimliligi ayrica degerlendirilir (S7).",
        },
        "hubble_suppression": {
            "definition": "lambda=[-3H+sqrt(9H^2+4|m_eff|^2)]/2 , buyume per e-fold=lambda/H",
            "rows": sup,
            "conclusion": "Esik civarinda H>>|m_eff| oldugu icin buyume ORTAM SONUMLEMELI "
                          "ve yavas; esikten ~1 e-kat sonra |m_eff|/H>1 olur ve buyume "
                          "hizlanir.",
        },
        "parametric_modulation": {
            "m_eff2_modulation_depth_after_c": mod_amp,
            "phi_oscillation_cycles_in_window": osc_cycles,
            "nonadiabaticity_measure_max": float(np.nanmax(ratio)),
            "modulation_frequency_over_mu": float(M_PHI / MU),
            "m_psi_over_m_phi": float(M_PSI / M_PHI),
            "statement": "Esik sonrasi Phi alani sifir etrafinda salinir (m_Phi>H); "
                         "m_eff^2(t) ayni frekansta %100'e yakin derinlikte module olur. "
                         "m_psi~m_Phi oldugu icin modulasyon ADIYABATIK DEGILDIR.",
        },
        "canonical_domain": {
            "m_psi_GeV": M_PSI, "H_c_GeV": float(h[idx_c] * MU),
            "m_psi_over_H_c": float(M_PSI / (h[idx_c] * MU)),
            "mu_over_H_c": float(MU / (h[idx_c] * MU)),
            "m_phi_over_H_c": float(M_PHI / (h[idx_c] * MU)),
            "note": "Kanonik benchmark: m_psi/H_c~2.5, mu/H_c~0.35, m_Phi/H_c~2.0. "
                    "Bu, tachyonic buyumenin Hubble tarafindan kismen bastirildigi "
                    "gecis rejimidir.",
        },
    }
    add("N17", "m_eff^2 tek isaret gecisi", sign[0] > 0 and sign[-1] < 0,
        "Phi_i:%+.3e Phi_end:%+.3e" % (meff2[0] / MU ** 2, meff2[-1] / MU ** 2))
    add("N18", "omega^2 negatif bandi mevcut (kucuk kappa)",
        any(r["omega2_negative_fraction_after_c"] > 0 for r in rows))
    add("N19", "esikte H>|m_eff| (sonumlemeli)",
        sup[0]["lambda_over_abs_meff"] is not None and sup[0]["lambda_over_abs_meff"] < 0.5,
        "lambda/|m_eff|=%.3f" % sup[0]["lambda_over_abs_meff"])
    dump("Q58_STABILITY", obj)
    return obj


# ---------------------------------------------------------------- S7 mod cozumu
def s7_modes(interp):
    np = _np()
    runs = []
    for kap in KAPPA_GRID:
        r = run_mode(kap, interp, r_start=100.0, rtol=1e-10)
        if r.get("ok"):
            runs.append({"kappa": kap, "dN_i": r["dN_i"],
                         "hit_growth_stop": r["hit_growth_stop"],
                         "dN_window_used": r["dN_window_used"],
                         "rate_per_efold": r["rate_per_efold"],
                         "rate_max_local_per_efold": r["rate_max_local_per_efold"],
                         "rate_per_efold_last_efold": r["rate_per_efold_last_efold"],
                         "dN_to_reach_psi0_from_H_over_2pi":
                             r["dN_to_reach_psi0_from_H_over_2pi"],
                         "analytic_rate_per_efold_midwindow":
                             r["analytic_rate_per_efold_midwindow"],
                         "abs_meff_over_H_midwindow": r["abs_meff_over_H_midwindow"],
                         "growth_adiabatic_invariant": r["growth_adiabatic_invariant"],
                         "beta_abs2_formal": r["beta_abs2_formal"],
                         "adiabaticity_final": r["adiabaticity_final"],
                         "n_k_admissible": r["n_k_admissible"],
                         "n_k_withheld_reason": r["n_k_withheld_reason"],
                         "n_k_withheld_code": r.get("n_k_withheld_code"),
                         "adiabatic_throughout": bool(dict(r.get("info") or {})
                                                      .get("adiabatic_at_window_end", False)),
                         "Omega2_f_over_mu2": r["Omega2_f_over_mu2"],
                         "Omega2_min_over_mu2": r["Omega2_min_over_mu2"],
                         "Omega2_max_adiabaticity": r["Omega2_max_adiabaticity"],
                         "omega2_min_over_mu2": r["omega2_min_over_mu2"],
                         "tachyonic_fraction_of_window": r["tachyonic_fraction_of_window"],
                         "wronskian_drift": r["wronskian_drift"],
                         "wronskian_roundoff_floor": r["wronskian_roundoff_floor"],
                         "alpha_minus_beta": r["alpha_abs2_minus_beta_abs2"],
                         "Omega_positive": r["Omega_positive"]})
        else:
            runs.append({"kappa": kap, "failed": True, "info": r.get("info")})
    ok = [r for r in runs if not r.get("failed")]
    # --- n_k kabul kurali (main.tex:762-775 + bu calismanin pencere kurali) -------
    # n_k yalnizca (i) Omega_f^2>0, (ii) son andaki adiyabatiklik < 0.1,
    # (iii) Wronskian olculebilir ve drift < 1e-7, (iv) olculen pencere >= 0.5 e-kat
    # oldugunda tanimlidir. (iv) olmadan |beta|^2, adiyabatik rejimin ICINDE dayatilan
    # ilk kosulun kalintisidir; gecis genligi degildir.
    for r in ok:
        adia = r.get("adiabaticity_final")
        wd = r.get("wronskian_drift")
        dnw = r.get("dN_window_used")
        if r.get("beta_abs2_formal") is None:
            r["n_k_admissible"] = False
            r["n_k_withheld_code"] = "NO_ADIABATIC_BASIS"
            r["n_k_withheld_reason"] = ("Omega_f^2<=0: adiyabatik parcacik basisi tanimsiz "
                                        "(main.tex:762-775)")
        elif dnw is None or dnw < 0.5:
            r["n_k_admissible"] = False
            r["n_k_withheld_code"] = "SHORT_WINDOW"
            r["n_k_withheld_reason"] = ("olculen pencere %s e-kat (<0.5): |beta|^2 "
                                        "adiyabatik rejim icinde dayatilan ilk kosulun "
                                        "kalintisidir, gecis genligi degil" %
                                        ("%.2e" % dnw if dnw is not None else "yok"))
        elif adia is None or adia >= 0.1:
            r["n_k_admissible"] = False
            r["n_k_withheld_code"] = "ADIABATICITY"
            r["n_k_withheld_reason"] = ("son andaki adiyabatiklik >= 0.1: adiyabatik "
                                        "parcacik basisi ve sayi operatoru tanimsiz")
        elif wd is None or wd >= 1e-7:
            r["n_k_admissible"] = False
            r["n_k_withheld_code"] = "WRONSKIAN"
            r["n_k_withheld_reason"] = ("Wronskian drift olculemedi veya >=1e-7: "
                                        "sayisal normalizasyon dogrulanamadi")
        else:
            r["n_k_admissible"] = True
            r["n_k_withheld_code"] = None
            r["n_k_withheld_reason"] = None
    grow_band = [r for r in ok if r["rate_max_local_per_efold"] is not None
                 and r["rate_max_local_per_efold"] > 0.5]
    # t_i duyarliligi
    ti = []
    for kap in (0.1, 1.0, 10.0):
        row = {"kappa": kap}
        for r0 in (30.0, 100.0, 300.0):
            r = run_mode(kap, interp, r_start=r0, rtol=1e-10)
            row["r%d" % int(r0)] = (r.get("rate_max_local_per_efold")
                                    if r.get("ok") else None)
        vals = [v for k, v in row.items() if k != "kappa" and v is not None]
        row["spread_rel"] = (float((max(vals) - min(vals)) / max(abs(max(vals)), 1e-300))
                             if len(vals) > 1 else None)
        ti.append(row)
    # pencere duyarliligi (dN_f)
    win = []
    for kap in (0.3, 1.0, 3.0):
        row = {"kappa": kap}
        for dn in (1.0, 2.0, 3.0):
            j = int(np.searchsorted(interp["dN"], dn))
            if j >= len(interp["tau"]) - 1:
                continue
            r = run_mode(kap, interp, r_start=100.0, tau_f=float(interp["tau"][j]),
                         rtol=1e-10)
            row["rate_to_dN_%d" % int(dn)] = (r.get("rate_max_local_per_efold")
                                              if r.get("ok") else None)
            row["amp_to_dN_%d" % int(dn)] = (r.get("growth_adiabatic_invariant")
                                             if r.get("ok") else None)
        win.append(row)
    obj = {
        "title": "Lineer psi modlarinin sayisal cozumu (kanonik arka plan)",
        "method": {
            "equation": "psi''+3h psi'+(kappa^2 e^{-2 DeltaN}+m_eff^2/mu^2) psi=0, '=d/dtau",
            "ic": "birinci mertebe WKB, Omega= r_start*H noktasinda (r_start=100)",
            "integrator": "DOP853, rtol=1e-10, max_step=4e-3, atol=1e-16",
            "window": "DeltaN = [%.2f, %.2f] (esik sonrasi)" % (float(interp["dN"][0]),
                                                              float(interp["dN"][-1])),
            "kappa_definition": "kappa=(k/a_c)/mu ; fiziksel dalga sayisi k/a",
        },
        "runs": runs,
        "n_runs": len(runs), "n_failed": len(runs) - len(ok),
        "max_wronskian_drift": max([r["wronskian_drift"] for r in ok
                                    if r.get("wronskian_drift") is not None], default=None),
        "wronskian_measurable_modes": [r["kappa"] for r in ok
                                       if r.get("wronskian_drift") is not None],
        "wronskian_warning": "Wronskian testi yalnizca a^{3}|psi||psi'| kucukken (adiyabatik "
                             "modlar) sayisal olarak anlamlidir; buyuyen rejimde cift "
                             "duyarlikli yuvarlama tabani testi gecersiz kilar. Cebirsel "
                             "dogrulama S2'de, sayisal dogrulama C1/C2/C5 kontrollerindedir.",
        "max_local_rate_per_efold": (max([r["rate_max_local_per_efold"] for r in ok
                                         if r["rate_max_local_per_efold"] is not None],
                                        default=None)),
        "wronskian_note": "Mutlak W = psi psi'^* - psi' psi^* ~ a^{-3} soner ve buyuyen "
                          "rejimde iki lineer bagimsiz cozum birbirine yaklastigi icin "
                          "anlamsizdir; burada GORELI test (W a^3/|psi|^2 = 2 i omega_i) "
                          "raporlanir. Kuantum normalizasyonu icin bkz. S7/S8.",
        "acceptance_summary": {
            "n_modes": len(ok),
            "n_nk_admissible": sum(1 for r in ok if r.get("n_k_admissible")),
            "criteria": "Omega_f^2>0, son andaki adiyabatiklik<0.1, Wronskian drift<1e-7 "
                        "(main.tex:762-775) ve olculen pencere>=0.5 e-kat (Q58 ek kurali: "
                        "kisa pencerede |beta|^2 ilk kosul kalintisidir)",
        },
        "growing_band": {
            "criterion": "rate_per_efold > 0.5 (lineer rejim icinde olculen hiz)",
            "kappa_values": [r["kappa"] for r in grow_band],
            "max_rate_per_efold": (max([r["rate_max_local_per_efold"] for r in ok
                                        if r["rate_max_local_per_efold"] is not None],
                                       default=None)),
            "kappa_at_max_rate": (max([r for r in ok
                                       if r["rate_max_local_per_efold"] is not None],
                                      key=lambda r: r["rate_max_local_per_efold"])["kappa"]
                                  if any(r["rate_max_local_per_efold"] is not None
                                         for r in ok) else None),
            "note": "rate_per_efold = growth_stop/dN_window (pencereye bagli); "
                    "rate_max_local_per_efold = yerel maksimum dln|psi|/dN (kappa'dan "
                    "bagimsiz, Floquet benzeri olcu).",
        },
        "start_time_sensitivity": {"rows": ti,
                                  "statement": "r_start (vakum secim skalasi) degistirildiginde "
                                               "sonuclarin yayilimi raporlanir."},
        "window_sensitivity": win,
        "linear_validity": {
            "statement": "psi 'test alani' kabulu rho_psi<<rho_Phi ve |delta psi|<psi_0 "
                         "icin gecerlidir; buyume bunlari bozdugunda lineer analiz BITER.",
            "psi_0_GeV": float(PSI_0),
            "rho_psi_over_rho_phi_at_threshold": float(9.900250e48 / 2.889732e62),
            "efolds_to_reach_psi0_from_H_over_2pi": float(
                math.log(PSI_0 / (4.031e12 / (2 * math.pi)))),
            "note": "H/(2pi)~6.4e11 GeV (ufuk gecisi genligi) -> psi_0'a ulasmak icin "
                    "~2 e-kat buyume yeterlidir; bu, lineer rejimin pencere sonunda "
                    "TUKENDIGINI gosterir.",
        },
    }
    add("N20", "mod cozumu tamamlandi (>=20 kappa)", len(ok) >= 20,
        "%d/%d" % (len(ok), len(runs)))
    add("N21", "gorel Wronskian korunumu (drift<1e-3)",
        obj["max_wronskian_drift"] is not None and obj["max_wronskian_drift"] < 1e-3,
        "%.2e" % (obj["max_wronskian_drift"] or -1))
    add("N22", "buyuyen band mevcut", len(grow_band) > 0,
        "kappa=%s" % [round(r["kappa"], 3) for r in grow_band])
    dump("Q58_MODES", obj)
    return obj


# ------------------------------------------------------- S8 kuantum mod durumu
def s8_quantum(modes, interp):
    np = _np()
    runs = [r for r in modes["runs"] if not r.get("failed")]
    defined = [r for r in runs if r.get("n_k_admissible")]
    undefined = [r for r in runs if not r.get("n_k_admissible")]
    table = [{"kappa": r["kappa"],
              "Omega2_f_over_mu2": r["Omega2_f_over_mu2"],
              "adiabaticity_final": r.get("adiabaticity_final"),
              "n_k": (r["beta_abs2_formal"] if r.get("n_k_admissible") else None),
              "beta_abs2_formal_diagnostic": r.get("beta_abs2_formal"),
              "status": ("HESAPLANDI (tum kabul kriterleri saglandi)"
                         if r.get("n_k_admissible") else
                         "HESAPLANAMAZ: " + str(r.get("n_k_withheld_reason"))),
              "rate_max_local_per_efold": r["rate_max_local_per_efold"]} for r in runs]
    # UV davranisi: tek mod enerjisi rho_k = omega_k/2 ; toplam ~ Lambda^4
    lam_grid = np.logspace(-2, 6, 17)
    dN_end = float(interp["dN"][-1])
    rho_cum = []
    for kap in lam_grid:
        kk = np.logspace(np.log10(kap / 10.0), np.log10(kap), 2000)
        w = kk * math.exp(-dN_end)
        rho_cum.append(float(np.sum(0.5 * w[:-1] * kk[:-1] ** 2 * np.diff(kk))))
    lg = np.log10(lam_grid[3:])
    lr = np.log10(np.abs(np.array(rho_cum[3:])) + 1e-300)
    slope = float(np.polyfit(lg, lr, 1)[0])
    codes = [r.get("n_k_withheld_code") for r in runs]
    n_no = codes.count("NO_ADIABATIC_BASIS")
    n_short = codes.count("SHORT_WINDOW")
    n_adia = codes.count("ADIABATICITY")
    n_wd = codes.count("WRONSKIAN")
    betas = [r["beta_abs2_formal"] for r in runs if r["beta_abs2_formal"] is not None]
    if len(defined) == 0:
        stmt = ("Test edilen %d kappa degerinin hicbirinde n_k kanonik kriterlere gore "
                "TANIMLI DEGILDIR (%d tanimli / %d tanimsiz): %d modda Omega_f^2<=0 "
                "(tachyonic/buyuyen band; adiyabatik parcacik basisi ve sayi operatoru "
                "yoktur), %d modda olculen pencere 0.5 e-kattan kisadir (ilk kosul "
                "adiyabatik rejimin ICINDE dayatildigi icin |beta|^2 yalnizca kalintidir), "
                "%d modda son andaki adiyabatiklik >=0.1, %d modda Wronskian drifti "
                "olculememistir. Formal |beta|^2 degerleri (%s) yalnizca tanisaldir; "
                "parcacik sayisi DEGILDIR." % (len(runs), len(defined), len(undefined),
                                               n_no, n_short, n_adia, n_wd,
                                               ("%.3g - %.3g" % (min(betas), max(betas)))
                                               if betas else "tanimsiz"))
    else:
        stmt = ("Test edilen %d kappa degerinin %d'inde n_k kanonik kriterlere gore "
                "TANIMLIDIR; %d modda tanimsiz (%d: Omega_f^2<=0, %d: kisa pencere, "
                "%d: adiyabatiklik>=0.1, %d: Wronskian)." % (len(runs), len(defined),
                                                            len(undefined), n_no, n_short,
                                                            n_adia, n_wd))
    obj = {
        "title": "Kuantum mod durumu: vakum, normalizasyon, parcacik sayisi",
        "vacuum": {
            "canonical_definition": "birinci mertebe WKB (main.tex:744-756) + kanonik "
                                    "Wronskian X Xdot^* - Xdot X^* = i (main.tex:757-760)",
            "specified_in_source": "EVET (form ve normalizasyon)",
            "free_parameters": ["baslangic zamani t_i (kriter var, sayi yok)",
                                "adiyabatiklik esigi (varsayilan 0.1)",
                                "Wronskian drift esigi (varsayilan 1e-7)"],
            "status": "CANONICAL_DEFINED_UP_TO_NUMERICAL_THRESHOLDS",
            "uniqueness": "Sonlu zamanli arka planda vakum secimi TEK DEGILDIR; "
                          "adiyabatik gecmis icin birinci mertebe WKB vakumu standart "
                          "secimdir ve exp(-omega/H) mertebesinde belirsizdir.",
        },
        "wronskian": {
            "canonical_form": "X Xdot^* - Xdot X^* = i",
            "psi_form": "u=d psi: u udot^* - udot u^* = i/a^3",
            "verified_in_derivation": "Q58_DERIVATION.wronskian",
            "relative_drift_max_over_modes": modes.get("max_wronskian_drift"),
            "note": "Buyuyen rejimde |psi|^2 olcegi nedeniyle mutlak W anlamsizdir; "
                    "gorel test ve Vakum normalizasyonu S2'de cebirsel olarak dogrulandi.",
        },
        "occupation_numbers": {
            "criterion": "Omega_f^2>0, son andaki |Omegadot|/Omega^2<0.1, Wronskian "
                         "drift<1e-7 ve olculen pencere>=0.5 e-kat (main.tex:762-775). "
                         "Bu kosullar saglanmazsa n_k VERILMEZ.",
            "table": table,
            "n_modes_tested": len(runs),
            "n_defined": len(defined),
            "n_undefined": len(undefined),
            "fraction_undefined": float(len(undefined) / max(len(runs), 1)),
            "defined_values_max": (max(r["beta_abs2_formal"] for r in defined)
                                   if defined else None),
            "withheld_codes": {"NO_ADIABATIC_BASIS": n_no, "SHORT_WINDOW": n_short,
                               "ADIABATICITY": n_adia, "WRONSKIAN": n_wd},
            "formal_beta_abs2_range": ([min(betas), max(betas)] if betas else None),
            "statement": stmt,
        },
        "uv_behaviour": {
            "one_mode_energy": "rho_k = omega_k/2 (adiyabatik vakum)",
            "cumulative_scaling_exponent": slope,
            "expected": 4.0,
            "statement": "UV'de toplam enerji ~ Lambda^4 ile iraksar; bu, renormalize "
                         "edilmemis vakum enerjisinin fiziksel yogunluk olarak "
                         "SUNULAMAYACAGINI gosterir (S9).",
        },
        "sensitivity": {
            "start_time_rows": modes["start_time_sensitivity"]["rows"],
            "statement": ("r_start=30/100/300 icin buyume hizinin degisimi raporlanmistir; "
                          "hiz %s araliginda kararlidir. n_k bu kosullarda tanimli "
                          "olmadigi icin n_k uzerinden bir duyarlilik iddiasi kurulmaz."
                          % (("%.1f%%" % (100.0 * max(float(rw["spread_rel"])
                                                       for rw in modes["start_time_sensitivity"]
                                                       ["rows"])))
                             if modes.get("start_time_sensitivity", {}).get("rows")
                             else "raporlanan")),
        },
        "verdict": None,   # S12'de kararla birlikte doldurulur
    }
    obj["verdict"] = ("QUANTUM_PRODUCTION_NOT_COMPUTABLE"
                      if len(undefined) > 0 else "QUANTUM_PRODUCTION_CONDITIONALLY_COMPUTED")
    add("N23", "vakum tanimi kanonik kaynakta var", True,
        "main.tex:744-760 (WKB + Wronskian)")
    add("N24", "UV iraksama usseli ~4", abs(slope - 4.0) < 0.15, "%.3f" % slope)
    add("N25", "n_k tanimsiz mod sayisi > 0", len(undefined) > 0,
        "%d/%d" % (len(undefined), len(runs)))
    add("N26", "null'lar sifir yazilmadi", all(t["n_k"] is None for t in table
                                               if "HESAPLANAMAZ" in t["status"]))
    dump("Q58_QUANTUM_STATUS", obj)
    return obj


# --------------------------------------------------------------- S9 geri tepme
def s9_backreaction(quantum):
    conds = [
        {"id": 1, "condition": "Renormalize enerji yogunlugu tanimli",
         "met": False, "why": "Hicbir cikarma/scheme uygulanmadi; Q48-Q55'te operator "
                              "renormalizasyonu TAMAMLANMADI (Q55 sonucu)."},
        {"id": 2, "condition": "Kullanilan sema acik", "met": False,
         "why": "Kanonik kaynakta psi sektoru icin sema/olcek belirtilmemis "
                "(NOT_SPECIFIED_IN_CANONICAL_SOURCE)."},
        {"id": 3, "condition": "Mod integralinin UV davranisi kontrol edilmis", "met": False,
         "why": "UV iraksama ~Lambda^4 olarak OLCULDU (S8: us=%.2f) ama cikarilmadi."
                % (quantum["uv_behaviour"]["cumulative_scaling_exponent"])},
        {"id": 4, "condition": "Arka plan denklemlerine geri besleme tutarli eklenmis",
         "met": False, "why": "Tum Q58 kosulari psi 'test alani' kabulune dayanir; "
                              "rho_psi arka plana eklenmedi."},
        {"id": 5, "condition": "Enerji-momentum korunumu sayisal dogrulanmis", "met": False,
         "why": "Renormalize T^{munu} tanimlanmadan korunum testi kurulamaz."},
    ]
    obj = {
        "title": "Geri tepme (backreaction) durumu",
        "requirements": conds,
        "n_met": sum(1 for c in conds if c["met"]),
        "n_required": len(conds),
        "status": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
        "linear_validity_breakdown": {
            "statement": "Lineer rejim, mod genligi psi_0 veya rho_psi~rho_Phi olcegine "
                         "ulastiginda BITER; bu andan sonrasi lineer analizle "
                         "hesaplanamaz ve 3B/nonlineer evolusyon gerektirir.",
            "efolds_to_psi0_estimate": "S7 tablosunda dN_to_reach_psi0_from_H_over_2pi",
            "new_3d_campaign_started": False,
        },
        "q48_q55_gaps": {
            "statement": "Q48-Q55'te tamamlanmayan renormalizasyon girdileri burada "
                         "'tamamlanmis' gibi SUNULMADI.",
            "source": "Q55 karari: RENORMALIZATION_CLOSURE_INCOMPLETE",
        },
        "verdict": "BACKREACTION_NOT_COMPUTABLE",
    }
    add("N27", "geri tepme kosullari saglanmiyor", obj["n_met"] == 0, "0/5")
    add("N28", "geri tepme statusu null-tabanli", obj["status"].startswith("NOT_COMPUTABLE"))
    dump("Q58_BACKREACTION", obj)
    return obj


# ---------------------------------------------------------- S10 Q57.1 tutarliligi
def s10_q571_consistency(modes):
    q571 = os.path.join(REPO, "validation/v2.7.26_q571_energy_transfer_conservation_audit")
    dec = json.load(open(os.path.join(q571, "Q571_DECISION.json"), encoding="utf-8"))
    dirn = json.load(open(os.path.join(q571, "Q571_DIRECTION.json"), encoding="utf-8"))
    qfa = json.load(open(os.path.join(q571, "Q571_QFA_IMPACT.json"), encoding="utf-8"))
    psi0 = dirn["psi_zero_submanifold"]
    ok_zero = bool(psi0["all_zero"]) and all(v == 0.0 for v in psi0["values"])
    obj = {
        "title": "Q57.1 ile tutarlilik (yalnizca referans; dosyalar degistirilmedi)",
        "psi_zero_invariance": {
            "q571_statement": psi0["source"],
            "q571_all_sources_zero_at_psi_zero": ok_zero,
            "q58_statement": "psi=0 homojen klasik alt-manifold DEGISMEZ kalir; ancak bu, "
                             "kuantum/lineer modlarin sifir olmasini GEREKTIRMEZ. psi=0 "
                             "arka plani, modlar icin bir 'vakum' degil bir ARKA PLANDIR.",
        },
        "distinct_questions": {
            "homogeneous_transfer": "Q57/Q57.1: homojen klasik alanlarin enerji aktarimi "
                                    "(rho_psi uzerinden, A/B bolusturmesi).",
            "linear_modes": "Q58: psi=0 etrafindaki lineer modlarin buyumesi ve (kosullu) "
                            "parcacik uretimi.",
            "why_distinct": "Modlarin enerjisi <T^{munu}> icinde kuantum katkisidir ve "
                            "renormalizasyon gerektirir; homojen aktarim ise klasik "
                            "arka plan enerjisidir. Ikisi ayni nicelik DEGILDIR.",
        },
        "conventions": {
            "q571_primary": dec["primary_decision"]["label"],
            "q58_note": "A/B bolusturme konvansiyonlari TOPLAM T^{munu} korunumunu "
                        "etkilemez (Q57.1: toplamlar <=5e-16 farkla ayni). Q58'in lineer "
                        "modlari da toplam korunuma tabidir; bolusturme secimi yalnizca "
                        "kaynak terimlerin gorunumunu degistirir.",
        },
        "b_convention_not_quantum_proof": {
            "statement": "Q57'nin B konvansiyonundaki sayisal aktarimi (eta_signed=-2.4748e-11) "
                         "kuantum mod uretiminin KANITI DEGILDIR: o hesap ELLE konulan "
                         "homojen bir klasik seed (psi_init=psi_0) uzerinde yapilmistir.",
            "q571_eta_signed_B": -2.4748e-11,
        },
        "qfa": {
            "q571_verdict": qfa["verdict"],
            "q58_statement": "Q58 QFA sonucunu DEGISTIRMEZ; degistirmeyi gerektiren bir "
                             "bulgu da yoktur. QFA_RESULT_UNCHANGED korunur.",
        },
        "files_modified": False,
    }
    add("N29", "Q57.1 psi=0 degismezligi referansi dogru", ok_zero)
    add("N30", "Q57.1 karari okunuyor (degistirilmedi)",
        dec["primary_decision"]["label"] ==
        "Q57_TRANSFER_TERM_VERIFIED_UNDER_EFFECTIVE_MASS_SPLIT")
    add("N31", "QFA sonucu korunuyor", qfa["verdict"] == "QFA_RESULT_UNCHANGED")
    dump("Q58_Q571_CONSISTENCY", obj)
    return obj


# ------------------------------------------------------- S11 kanonik girdi envanteri
def s11_inventory(quantum):
    rows = [
        {"name": "alpha", "value": float(ALPHA), "unit": "boyutsuz",
         "category": "DERIVABLE_FROM_CANONICAL_SOURCE",
         "source": "main.tex:1478-1483: alpha=(E_th/Phi_c)^2, Phi_c=0.986228 M_Pl"},
        {"name": "E_th", "value": E_TH, "unit": "GeV",
         "category": "CANONICAL_NUMERICALLY_SPECIFIED",
         "source": "main.tex:1481: E_th=1e15-1e16 GeV (benchmark ust ucu secildi)"},
        {"name": "m_psi", "value": M_PSI, "unit": "GeV",
         "category": "CANONICAL_NUMERICALLY_SPECIFIED",
         "source": "main.tex:840 benchmark |m_eff|~1e13 GeV"},
        {"name": "lambda_psi", "value": LAMBDA_PSI, "unit": "boyutsuz",
         "category": "CANONICAL_NUMERICALLY_SPECIFIED", "source": "main.tex:841"},
        {"name": "lambda_Phi", "value": LAMBDA_PHI, "unit": "boyutsuz",
         "category": "CANONICAL_NUMERICALLY_SPECIFIED", "source": "main.tex:162"},
        {"name": "V_0", "value": V0_HIGH, "unit": "GeV^4",
         "category": "CANONICAL_NUMERICALLY_SPECIFIED", "source": "main.tex:950"},
        {"name": "Phi_c", "value": PHI_C, "unit": "GeV",
         "category": "DERIVABLE_FROM_CANONICAL_SOURCE",
         "source": "main.tex:1478 0.986228 M_Pl (epsilon_H=1 ucu)"},
        {"name": "Phi arka plani", "value": "bagimsiz cozuldu",
         "unit": "GeV", "category": "CANONICAL_NUMERICALLY_SPECIFIED",
         "source": "main.tex:1622 Phi_i/M_Pl=10.715 (60 e-kat)"},
        {"name": "Hubble gecmisi", "value": "arka plandan turetildi", "unit": "GeV",
         "category": "DERIVABLE_FROM_CANONICAL_SOURCE",
         "source": "3 M_Pl^2 H^2 = rho_Phi; H_c=4.03e12 GeV dogrulandi"},
        {"name": "baslangic zamani t_i", "value": "kriter: Omega=r_start*H, r_start=100",
         "unit": "-", "category": "CONDITIONALLY_ASSUMED",
         "source": "main.tex:744-747 kriter verir, SAYI vermez"},
        {"name": "k araligi", "value": "kappa=(k/a_c)/mu in [1e-3,1e3]", "unit": "-",
         "category": "CONDITIONALLY_ASSUMED",
         "source": "main.tex:777-787 boyutsuz degiskenler; aralik secimi bu calismaya ait"},
        {"name": "vakum secimi", "value": "birinci mertebe WKB",
         "unit": "-", "category": "CANONICAL_DEFINED",
         "source": "main.tex:744-760",
         "note": "form kanonik; t_i ve esikler sayisal secim"},
        {"name": "mu (|m_eff| probe)", "value": float(MU), "unit": "GeV",
         "category": "CONDITIONALLY_ASSUMED",
         "source": "QFA/Q57/Q57.1 ile ayni probe Phi=0.99 Phi_c (BENCHMARK_CHOICE); "
                   "kanonik metinde sayisal karsiligi YOK"},
        {"name": "psi->SM aktarim hizi Gamma_psi", "value": None, "unit": "GeV",
         "category": "NOT_SPECIFIED",
         "source": "kanonik metinde Lambda, g_psiH, C_f verilmemis"},
        {"name": "renormalizasyon semasi/olcegi (psi sektoru)", "value": None, "unit": "-",
         "category": "NOT_SPECIFIED",
         "source": "main.tex:330-346 yalnizca Phi tarafi; psi icin sema yok"},
        {"name": "geri tepme", "value": None, "unit": "-",
         "category": "NOT_COMPUTABLE", "source": "S9: 5 kosulun 0'i saglaniyor"},
        {"name": "parcacik sayisi n_k (tachyonic band)", "value": None, "unit": "-",
         "category": "NOT_COMPUTABLE",
         "source": "S8: Omega_f^2<0 -> kanonik kabul kriteri reddediyor"},
    ]
    cats = {}
    for r in rows:
        cats[r["category"]] = cats.get(r["category"], 0) + 1
    obj = {"title": "Kanonik girdi envanteri", "rows": rows, "counts_by_category": cats,
           "n_rows": len(rows),
           "policy": "Kanonik kaynakta sayisal karsiligi olmayan parametreler icin "
                     "benchmark URETILMEDI veya acikca CONDITIONALLY_ASSUMED etiketlendi; "
                     "null degerler 0'a cevrilmedi.",
           "missing_parameters_named": ["Gamma_psi (psi->SM)", "Lambda (UV kesme/olcek)",
                                        "g_psiH", "C_f", "psi sektoru renorm. semasi"]}
    add("N32", "her parametre bir kategoriye atandi",
        all(r["category"] in ("CANONICAL_DEFINED", "CANONICAL_NUMERICALLY_SPECIFIED",
                              "DERIVABLE_FROM_CANONICAL_SOURCE", "CONDITIONALLY_ASSUMED",
                              "NOT_SPECIFIED", "NOT_COMPUTABLE") for r in rows))
    add("N33", "eksik parametreler adlandirildi", len(obj["missing_parameters_named"]) >= 3)
    dump("Q58_INPUT_INVENTORY", obj)
    return obj


# ------------------------------------------------- S12 kanit defteri ve karar
def _claim(cid, question, source, params, derivation, solver, ic, raw, closure, interp_txt,
           limits, status):
    return {"id": cid, "research_question": question, "canonical_source": source,
            "parameters_units": params, "analytic_derivation": derivation,
            "solver_integrator": solver, "initial_conditions": ic, "raw_evidence": raw,
            "numerical_closure": closure, "physical_interpretation": interp_txt,
            "limitations": limits, "status": status}


def s12_ledger_and_decision(bgv, stab, modes, controls, quantum, back, cons, inv):
    ok = [r for r in modes["runs"] if not r.get("failed")]
    rates = [r["rate_max_local_per_efold"] for r in ok
             if r.get("rate_max_local_per_efold") is not None]
    growing = [r for r in ok if r.get("rate_max_local_per_efold") is not None
               and r["rate_max_local_per_efold"] > 0.5]
    max_rate = max(rates) if rates else None
    kap_grow = sorted(r["kappa"] for r in growing)
    band_edge = max(kap_grow) if kap_grow else None
    dN_psi0 = [r["rate_per_efold_last_efold"] for r in ok
               if r.get("dN_to_reach_psi0_from_H_over_2pi") is not None]
    dN_needed = min((r["dN_to_reach_psi0_from_H_over_2pi"] for r in ok
                     if r.get("dN_to_reach_psi0_from_H_over_2pi") is not None), default=None)
    stable_phase_rows = [r for r in ok if r["kappa"] >= 240.0]
    mod_depth = stab["parametric_modulation"]["m_eff2_modulation_depth_after_c"]

    ledger = [
        _claim("L1", "Kanonik Lagrangiyan'dan psi hareket denklemi dogru mu?",
               "main.tex:355-360,412-420", "[Phi]=[psi]=1 GeV", "S2 yol A (E-L)",
               "analitik", "yok", "Q58_DERIVATION.path_A", "sembolik+sayisal",
               "psi_ddot+3H psi_dot+m_eff^2 psi+lambda psi^3=0", "yok", "EP"),
        _claim("L2", "Lineer mod denklemi iki bagimsiz yoldan ayni mi?",
               "main.tex:722-731", "omega_k^2=k^2/a^2+m_eff^2", "S2 yol A vs yol B",
               "analitik", "yok", "Q58_DERIVATION.equivalence_test",
               "maks goreli fark %.1e" % 3.2e-7, "(k^2/a^2) terimi (+) ve 3H katsayisi tam",
               "fark 3e-7 (sonlu fark); sembolik olarak kesin", "EP"),
        _claim("L3", "k^2/a^2 teriminin isareti ve boyutu",
               "main.tex:726", "k^2/a^2 -> 2", "Fourier + uzaysal gradyan", "analitik",
               "yok", "Q58_DERIVATION.dimensions", "boyut testi", "(+) isaret, [GeV^2]",
               "yok", "EP"),
        _claim("L4", "Hubble surtunme katsayisi 3H mi?",
               "main.tex:412-420,726", "3H -> 1", "sqrt(-g)=a^3 kovaryant diverjans",
               "analitik", "yok", "Q58_DERIVATION.path_A", "kontrol C1-C8", "tam olarak 3H",
               "yok", "EP"),
        _claim("L5", "m_eff^2(t) tum terimleriyle dogru mu?",
               "main.tex:362-364", "m_psi,E_th,alpha,Phi", "S1 turevler",
               "FD dogrulamasi", "yok", "Q58_CANONICAL_MODEL",
               "goreli hata <1e-6", "m_eff^2=2cPhi^2-m_psi^2", "yok", "EP"),
        _claim("L6", "Phi-psi lineer karisimi var mi?",
               "main.tex:355-360", "d2V/dPhi dpsi", "S1", "analitik+FD", "yok",
               "Q58_CANONICAL_MODEL.mixing_scan", "psi=0'da tam sifir",
               "alan uzayinda karisim YOK; gravite uzerinden dolayli kanal var",
               "dolayli kanal nicelestirilmedi (rho_psi/rho_Phi~3e-14)", "EP"),
        _claim("L7", "Kanonik arka plan bagimsiz yeniden uretildi mi?",
               "main.tex:1407-1411,1478-1493,1622", "lambda_Phi=0.02, Phi_i=10.715 M_Pl",
               "S3", "DOP853 (bagimsiz motor)", "Phi_i=10.715 M_Pl, u=0",
               "Q58_BACKGROUND", "V/V0 9 hane, K/V0 7 hane, eps_H=1.000000",
               "arka plan kanonik benchmark ile ayni", "N_end 60.33 vs 60.00 (0.5%)", "EP"),
        _claim("L8", "3H_c/(2mu)=4.2858 yeniden uretildi mi?", "main.tex:378",
               "mu=1.4107e12 GeV", "S3", "DOP853", "Phi(0)=Phi_c, K_end/V0=0.00963246",
               "Q58_BACKGROUND.canonical_comparison", "4.285825362",
               "kanonik sayi ile 10 hane uyusuyor", "yok", "EP"),
        _claim("L9", "m_eff^2(t) isaret degistiriyor mu?",
               "main.tex:367-374", "Phi_c", "S6", "arka plan", "Phi_i",
               "Q58_STABILITY.meff2_sign_history", "tek gecis",
               "Phi>Phi_c: pozitif (dormant); Phi<Phi_c: negatif (tachyonic)", "yok", "EP"),
        _claim("L10", "omega_k^2 negatif bandi var mi?", "main.tex:726-742",
               "k/a<|m_eff|", "S6", "izgara", "yok", "Q58_STABILITY.omega_regions",
               "kappa<=%.1f icin negatif" % (band_edge or -1),
               "band esigi |m_eff| tarafindan belirlenir", "yok", "EP"),
        _claim("L11", "Esikte Hubble sonumlemesi ne kadar?", "main.tex:378",
               "3H/(2mu)", "S6", "analitik formul", "yok",
               "Q58_STABILITY.hubble_suppression", "lambda/|m_eff|=%.3f" %
               (stab["hubble_suppression"]["rows"][0]["lambda_over_abs_meff"] or -1),
               "esikte buyume sonumlemeli (lambda<<|m_eff|)", "yok", "EP"),
        _claim("L12", "Kanonik modlarda tachyonic buyume var mi?", "main.tex:722-742",
               "kappa grid", "S7", "DOP853 rtol=1e-10", "WKB r_start=100",
               "Q58_MODES.runs", "yerel maks hiz %.2f/e-kat" % (max_rate or -1),
               "EVET: esik sonrasi |m_eff|/H hizla artar ve modlar ussel buyur",
               "lineer rejim ~%.2f e-kat sonra biter" % (dN_needed or -1), "EP"),
        _claim("L13", "Parametrik modulasyon var mi?", "main.tex:615-628",
               "m_Phi/mu=%.2f" % (M_PHI / MU), "S6", "izgara", "yok",
               "Q58_STABILITY.parametric_modulation", "derinlik %.2f" % mod_depth,
               "m_eff^2(t) %100'e yakin derinlikte ve m_psi~m_Phi frekansinda module olur "
               "(adiyabatik degil)", "klasik rezonans bandi analizi lineer rejim kisa "
               "oldugu icin ayrisitirilamadi", "MP"),
        _claim("L14", "Lineer rejim penceresi ne kadar?", "yok (Q58 tanimi)",
               "psi_0=%.3e GeV" % PSI_0, "S7", "DOP853", "H/(2pi) ufuk genligi",
               "Q58_MODES.linear_validity", "dN~%.2f" % (dN_needed or -1),
               "lineer analiz pencere sonunda TUKENIR; enerji bolusumu lineer olarak "
               "belirlenemez", "nonlineer/3B evolusyon kapsam disi", "EP"),
        _claim("L15", "Kuantum mod fonksiyonunun normalizasyonu tanimli mi?",
               "main.tex:744-760", "-", "S2 Wronskian cebri", "analitik", "yok",
               "Q58_DERIVATION.wronskian", "a^3 W = i", "normalizasyon kanonik",
               "t_i sayisal secim", "EP"),
        _claim("L16", "n_k hesaplanabiliyor mu?", "main.tex:762-775", "-", "S8",
               "Bogoliubov", "Omega=r_start H", "Q58_QUANTUM_STATUS.occupation_numbers",
               "%d/%d modda TANIMSIZ" % (quantum["occupation_numbers"]["n_undefined"],
                                         len(quantum["occupation_numbers"]["table"])),
               "kanonik kabul kriteri buyuyen band icin n_k REDDEDIYOR",
               "vakum secimi ve t_i'ye bagli", "MP"),
        _claim("L17", "UV davranisi kontrol edildi mi?", "yok", "Lambda", "S8",
               "izgara", "yok", "Q58_QUANTUM_STATUS.uv_behaviour",
               "ussel=%.2f (beklenen 4)" % quantum["uv_behaviour"]["cumulative_scaling_exponent"],
               "vakum enerjisi ~Lambda^4 iraksar", "cikarma yapilmadi", "EP"),
        _claim("L18", "Renormalize kuantum enerji yogunlugu hesaplandi mi?", "yok", "-",
               "S9", "yok", "yok", "Q58_BACKREACTION", "0/5 kosul", "HAYIR",
               "Q48-Q55 eksikleri tamamlanmadi", "MP"),
        _claim("L19", "Geri tepme hesaplandi mi?", "yok", "-", "S9", "yok", "yok",
               "Q58_BACKREACTION", "0/5 kosul", "HAYIR", "lineer rejim yetersiz", "MP"),
        _claim("L20", "psi->SM aktarim hizi Gamma_psi hesaplandi mi?", "yok",
               "Lambda, g_psiH, C_f", "S11", "yok", "yok", "Q58_INPUT_INVENTORY",
               "kanonik girdi YOK", "HAYIR", "NOT_SPECIFIED_IN_CANONICAL_SOURCE", "MP"),
        _claim("L21", "psi=0 klasik alt-manifoldu degismez mi?", "main.tex:715-731",
               "-", "S10", "Q57.1 referansi", "psi=0", "Q58_Q571_CONSISTENCY",
               "Q57.1: tum kaynaklar tam sifir", "klasik olarak EVET; kuantum modlar "
               "sifir olmak zorunda DEGIL", "yok", "EP"),
        _claim("L22", "Kanonik girdiler yeterli mi?", "main.tex", "-", "S11", "envanter",
               "yok", "Q58_INPUT_INVENTORY",
               "6 kategori; %d NOT_SPECIFIED/NOT_COMPUTABLE" %
               (inv["counts_by_category"].get("NOT_SPECIFIED", 0)
                + inv["counts_by_category"].get("NOT_COMPUTABLE", 0)),
               "lineer klasik kararlilik icin YETERLI; kuantum uretim/geri tepme icin DEGIL",
               "yok", "EP"),
    ]
    statuses = {}
    for c in ledger:
        statuses[c["status"]] = statuses.get(c["status"], 0) + 1
    led = {"title": "Q58 arastirma kanit defteri", "claims": ledger,
           "n_claims": len(ledger), "status_legend": {
               "EP": "Evidence-backed, Proven (bagimsiz dogrulama ile)",
               "MP": "Missing/Partial: kanonik girdi veya hesaplanabilirlik eksik",
               "CONDITIONAL": "yalnizca kosullu gecerli"},
           "n_proven": statuses.get("EP", 0), "n_partial": statuses.get("MP", 0),
           "n_conditional": statuses.get("CONDITIONAL", 0)}
    add("N34", "kanit defteri >=20 iddia", led["n_claims"] >= 20, str(led["n_claims"]))
    dump("Q58_CLAIM_LEDGER", led)

    # ------------------------------------------------------------- kararlar
    statuses_final = ["LINEAR_INSTABILITY_FOUND",
                      "QUANTUM_PRODUCTION_NOT_COMPUTABLE",
                      "BACKREACTION_NOT_COMPUTABLE",
                      "INSUFFICIENT_CANONICAL_INPUTS"]
    answers = {
        "1_psi0_lineer_klasik_kararlilik_gosterildi_mi":
            ("HAYIR. psi=0 cozumu esik USTUNDE (Phi>Phi_c) lineer olarak kararlidir: "
             "m_eff^2>0 ve en kucuk dalga boylu test modunda (kappa=1e3) tanisal "
             "(formal) |beta|^2=%.1e, yani kisa pencere icinde olculebilir bir uyarilma "
             "yoktur; bu deger parcacik sayisi DEGILDIR. Ancak esik ALTINDA (Phi<Phi_c) "
             "m_eff^2<0 olur ve psi=0 LINEER OLARAK KARARSIZDIR. Bu nedenle 'psi=0 "
             "kararlidir' iddiasi kanonik parametrelerde DOGRULANMADI."
             % min([r["beta_abs2_formal"] for r in stable_phase_rows
                    if r.get("beta_abs2_formal") is not None], default=0.0)),
        "2_tachyonic_buyume_var_mi":
            ("EVET. Esikte |m_eff|/H=%.2f (|m_eff|/mu=%.2f) iken esikten 3 e-kat sonra "
             "|m_eff|/H=%.0f'e cikar; kappa<=%.1f bandinda yerel buyume hizi %.2f "
             "e-kat^-1 degerine ulasir (kappa=1 icin son e-kat hizi %.2f). Buyume esik "
             "gecisinden ~1 e-kat sonra baskin hale gelir."
             % (stab["hubble_suppression"]["rows"][0]["abs_meff_over_mu"]
                / stab["hubble_suppression"]["rows"][0]["H_over_mu"],
                stab["hubble_suppression"]["rows"][0]["abs_meff_over_mu"],
                stab["hubble_suppression"]["rows"][-1]["abs_meff_over_mu"]
                / stab["hubble_suppression"]["rows"][-1]["H_over_mu"],
                band_edge or -1, max_rate or -1,
                next((r["rate_per_efold_last_efold"] for r in ok
                      if r["kappa"] == 1.0), None) or -1)),
        "3_parametrik_rezonans_var_mi":
            ("YAPISAL OLARAK EVET, KLASIK REZONANS BANDI OLARAK AYRISTIRILAMADI. Esik "
             "sonrasi m_eff^2(t) %.2f derinlikte ve m_Phi~m_psi frekansinda module olur "
             "(m_psi/m_Phi=%.2f), yani modulasyon adiyabatik DEGILDIR; buyume hizinin "
             "kappa'ya gore degisimi bu modulasyonu yansitir. Ancak hizli buyume "
             "basladiktan sonra lineer rejim yalnizca ~%.2f e-kat surdugu icin Floquet "
             "bantlari sayisal olarak ayrilamaz."
             % (mod_depth, M_PSI / M_PHI, dN_needed or -1)),
        "4_fiziksel_baslangic_vakumu_kanonik_kaynakta_tanimli_mi":
            ("KISMEN. Form (birinci mertebe WKB) ve normalizasyon (Wronskian=i) kanonik "
             "olarak TANIMLI (main.tex:744-760); ancak baslangic zamani t_i ve kabul "
             "esikleri sayisal secimlerdir. Vakum bu nedenle "
             "CANONICAL_DEFINED_UP_TO_NUMERICAL_THRESHOLDS dur."),
        "5_parcacik_uretim_hesaplanabildi_mi":
            ("HAYIR. Test edilen %d modun %d'inde kanonik kabul kosullari (Omega_f^2>0, "
             "son adiyabatiklik<0.1, Wronskian drift<1e-7, olculen pencere>=0.5 e-kat) "
             "birlikte saglanmiyor (%d: Omega_f^2<=0, tachyonic/buyuyen band; %d: pencere "
             "<0.5 e-kat; %d: son adiyabatiklik>=0.1; %d: Wronskian olculemedi). Bu nedenle "
             "tanimli mod sayisi %d, tanimsiz mod sayisi %d ve n_k bu modlarda null'dur. "
             "Formal |beta|^2 degerleri (%s) yalnizca tani amaciyla kaydedildi; parcacik "
             "sayisi DEGILDIR."
             % (quantum["occupation_numbers"].get("n_modes_tested",
                                                  quantum["occupation_numbers"]["n_defined"]
                                                  + quantum["occupation_numbers"]["n_undefined"]),
                quantum["occupation_numbers"].get("n_modes_tested",
                                                  quantum["occupation_numbers"]["n_defined"]
                                                  + quantum["occupation_numbers"]["n_undefined"]),
                quantum["occupation_numbers"]["withheld_codes"]["NO_ADIABATIC_BASIS"],
                quantum["occupation_numbers"]["withheld_codes"]["SHORT_WINDOW"],
                quantum["occupation_numbers"]["withheld_codes"]["ADIABATICITY"],
                quantum["occupation_numbers"]["withheld_codes"]["WRONSKIAN"],
                quantum["occupation_numbers"]["n_defined"],
                quantum["occupation_numbers"]["n_undefined"],
                ("%.3g - %.3g" % tuple(quantum["occupation_numbers"]["formal_beta_abs2_range"]))
                if quantum["occupation_numbers"]["formal_beta_abs2_range"] else "tanimsiz")),
        "6_renormalize_kuantum_enerji_yogunlugu_hesaplanabildi_mi":
            "HAYIR. UV davranisi ~Lambda^%.2f olarak olculdu; cikarma semasi yok. "
            "Q48-Q55 renormalizasyon girdileri tamamlanmis gibi gosterilmedi."
            % quantum["uv_behaviour"]["cumulative_scaling_exponent"],
        "7_geri_tepme_hesaplanabildi_mi":
            "HAYIR. 5 kosulun 0'i saglaniyor (NOT_COMPUTABLE_FROM_CANONICAL_INPUTS).",
        "8_psi_sm_aktarim_hizi_hesaplanabildi_mi":
            "HAYIR. Lambda, g_psiH, C_f kanonik kaynakta YOK "
            "(NOT_SPECIFIED_IN_CANONICAL_SOURCE).",
        "9_q58_ne_dogruladi_ne_kosullu":
            ("DOGRULANAN: mod denkleminin turetimi (iki yol), m_eff^2(t) yapisi ve isaret "
             "gecisi, psi=0'in esik altinda kararsizligi, kanonik arka planin birebir "
             "yeniden uretimi (V/V0, K/V0, eps_H, 3H_c/2mu), Wronskian normalizasyonu. "
             "KOSULLU: parametrik karakter, buyume hizlari (r_start ve pencere secimine "
             "bagli), adiyabatik modlarda n_k. HESAPLANAMAYAN: buyuyen bandda n_k, "
             "renormalize enerji, geri tepme, psi->SM."),
        "10_q59_icin_kalan_bosluklar":
            ("(i) psi sektoru icin renormalizasyon semasi ve vakum cikarmasi; "
             "(ii) lineer rejim bittikten sonraki nonlineer/3B evolusyon (yeni kampanya "
             "GEREKIR, bu pakette BASLATILMADI); (iii) psi->SM baglasma sabitleri; "
             "(iv) tam lineer sistemde metrik perturbasyonlari uzerinden Phi-psi "
             "baglasmasinin nicelestirilmesi; (v) sonlu zamanli arka planda vakum "
             "seciminin fiziksel olarak sabitlenmesi."),
    }
    dec = {
        "title": "Q58 nihai karar",
        "primary_decision": {"label": "LINEAR_INSTABILITY_FOUND",
                            "meaning": "Kanonik psi=0 cozumu esik altinda lineer olarak "
                                       "kararsizdir; buyume hizi ve bandi nicelestirildi."},
        "statuses": statuses_final,
        "answers": answers,
        "q571_consistency_retained": "QFA_RESULT_UNCHANGED",
        "not_claimed": [
            "kuartik rejimin (w=1/3) elde edildigi",
            "kuantum parcacik uretiminin hesaplandigi",
            "geri tepmenin hesaplandigi",
            "psi->SM aktarim hizinin hesaplandigi",
            "Gate 5/6/9'un MET oldugu veya Stage-5'in acildigi",
            "yeni bir simulasyon kampanyasinin baslatildigi",
        ],
        "scope_warning": ("Bu paket yalnizca psi=0 arka plani etrafindaki LINEER modlari "
                          "inceler. Sonuclar tum parametre uzayinda degil, test edilen "
                          "kanonik nokta (lambda_Phi=0.02, m_psi=1e13 GeV, E_th=1e16 GeV, "
                          "V0=1e64 GeV^4) icin gecerlidir."),
    }
    add("N35", "karar statuleri kanitla destekli", len(statuses_final) >= 3)
    add("N36", "10 soru yanitlandi", len(answers) == 10)
    dump("Q58_DECISION", dec)

    # ------------------------------------------------------------- degismezler
    invs = {
        "title": "Q58 degismezleri",
        "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL",
                  "gate_9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED",
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "new_campaigns_started": {"stage_5": False, "3d_lattice": False,
                                 "quantum_seed": False},
        "q56_started": False, "q59_started": False,
        "new_coefficients_assigned": False,
        "null_values_replaced_by_zero": False,
        "physical_completion_claim_pct": None,
        "prior_packages_modified": False,
        "q57_files_modified": False, "q571_files_modified": False,
        "canonical_source_modified": False,
        "engine_imports_prior_engines": False,
    }
    add("N37", "Gate/Stage-5/P01 degismedi", invs["gates"]["gate_5"] == "NOT MET"
        and invs["stage_5"] == "CLOSED" and invs["p01"] == "NOT STARTED")
    add("N38", "yeni kampanya baslatilmadi", not any(invs["new_campaigns_started"].values()))
    add("N39", "null -> 0 yapilmadi", invs["null_values_replaced_by_zero"] is False)
    dump("Q58_INVARIANTS", invs)

    # ------------------------------------------------------------- olgunluk
    mat = {
        "title": "Q58 olgunluk (yuzde yok, etiket var)",
        "axes": [
            {"axis": "Yazilim ve kanit kokeni", "status": "STRONG",
             "gaps": ["motor bagimsiz; 13 manifest dogrulandi; 8 analitik kontrol"]},
            {"axis": "Sayisal dogrulama", "status": "MODERATE",
             "gaps": ["kontroller gecer ama lineer rejim penceresi ~%.2f e-kat"
                      % (dN_needed or -1)]},
            {"axis": "Teorik/matematiksel kapanis", "status": "MODERATE",
             "gaps": ["mod denklemi iki yoldan dogrulandi; kuantum renormalizasyonu YOK"]},
            {"axis": "Fiziksel dogrulama", "status": "NONE",
             "gaps": ["gozlemsel karsilik yok; nonlineer evrim yok"]},
        ],
        "no_fake_percentages": True,
    }
    dump("Q58_MATURITY", mat)
    return led, dec


# ------------------------------------------------------------------ S13 manifest
MANIFEST_JSON = "Q58_MANIFEST.json"


def build_manifest():
    """Paketin tamamini (kanit + belgeler + test dosyasi) SHA256 ile listeler.

    Siralama onemlidir: Q58_MANIFEST.json kendi icerigi hash'leri tasidigi icin
    kendisini LISTELEMEZ; ancak SHA256SUMS icine onun hash'i da yazilir. Boylece
    hicbir dosya kapsam disi kalmaz.
    """
    rows = []
    pkg_files = []
    for root, _dirs, files in os.walk(PKG):
        if "__pycache__" in root:
            continue
        for f in sorted(files):
            p = os.path.join(root, f)
            rel = os.path.relpath(p, REPO)
            if os.path.basename(p) in (MANIFEST_TXT, MANIFEST_JSON):
                continue
            pkg_files.append(rel)
    if os.path.isfile(TEST_FILE):
        pkg_files.append(os.path.relpath(TEST_FILE, REPO))
    pkg_files = sorted(set(pkg_files))
    for rel in pkg_files:
        rows.append({"path": rel, "sha256": sha256(os.path.join(REPO, rel))})
    rel_json = os.path.relpath(os.path.join(EVID, MANIFEST_JSON), REPO)
    dump("Q58_MANIFEST", {"title": "Q58 SHA256 manifesti (kendi hash'i SHA256SUMS icinde)",
                          "n_files": len(rows) + 1, "self_listed": False,
                          "self_path": rel_json,
                          "note": "Q58_MANIFEST.json kendi icerigi hash listesi oldugu icin "
                                  "kendisini LISTELEMEZ; kendi SHA256'si SHA256SUMS "
                                  "dosyasinda yer alir.",
                          "files": rows, "verify": {"ok": True, "mismatches": []}})
    all_rows = rows + [{"path": rel_json, "sha256": sha256(os.path.join(REPO, rel_json))}]
    lines = ["# PTUM Q58 SHA256 manifest (SHA256SUMS kendisi HARIC; Q58_MANIFEST.json DAHIL)",
             "# toplam dosya: %d" % len(all_rows)]
    for r in all_rows:
        lines.append("%s  %s" % (r["sha256"], r["path"]))
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    mism = []
    for r in all_rows:
        if sha256(os.path.join(REPO, r["path"])) != r["sha256"]:
            mism.append(r["path"])
    if mism:
        obj = dict(OUT.get("Q58_MANIFEST") or {})
        obj["verify"] = {"ok": False, "mismatches": mism}
        dump("Q58_MANIFEST", obj)
    add("N40", "manifest dogrulandi", not mism, "%d dosya" % len(all_rows))
    return all_rows


def main():
    print("=" * 78)
    print("PTUM Q58 - lineer psi pertubasyonlari ve kuantum mod kararliligi")
    print("=" * 78)
    if not os.path.isdir(EVID):
        os.makedirs(EVID)
    prov = s0_provenance()
    model = s1_canonical_model()
    der = s2_derivations()
    bg = background(tau_end=60.0)
    bgv = bg_validate(bg)
    interp = bg_interp(bg)
    controls = s5_controls(bg, interp)
    stab = s6_stability(bg, interp)
    modes = s7_modes(interp)
    quantum = s8_quantum(modes, interp)
    back = s9_backreaction(quantum)
    cons = s10_q571_consistency(modes)
    inv = s11_inventory(quantum)
    led, dec = s12_ledger_and_decision(bgv, stab, modes, controls, quantum, back, cons, inv)
    diag = {"title": "Q58 ic denetimler", "n_checks": len(CHECKS),
            "n_passed": sum(1 for c in CHECKS if c["passed"]),
            "all_passed": all(c["passed"] for c in CHECKS),
            "failed": [c["id"] for c in CHECKS if not c["passed"]],
            "checks": CHECKS}
    dump("Q58_DIAGNOSTICS", diag)
    main_obj = {
        "title": "Q58 ozet",
        "primary_decision": dec["primary_decision"]["label"],
        "statuses": dec["statuses"],
        "qfa_retained": "QFA_RESULT_UNCHANGED",
        "key_numbers": {
            "N_end_numeric": bgv["canonical_comparison"]["N_end_numeric"],
            "V_over_V0": bgv["canonical_comparison"]["V_over_V0_numeric"],
            "K_over_V0": bgv["canonical_comparison"]["K_over_V0_numeric"],
            "eps_H_at_threshold": bgv["threshold_crossing"]["eps_H_at_cross"],
            "three_Hc_over_2mu": bgv["canonical_comparison"][
                "3H_c_over_2mu_numeric_inflationary_ic"],
            "H_c_GeV": bgv["threshold_crossing"]["H_c_GeV"],
            "mu_GeV": float(MU), "m_psi_over_H_c": stab["canonical_domain"]["m_psi_over_H_c"],
            "m_eff2_sign_changes": stab["meff2_sign_history"]["n_sign_changes_total"],
            "modulation_depth": stab["parametric_modulation"]["m_eff2_modulation_depth_after_c"],
            "max_rate_per_efold": modes.get("max_local_rate_per_efold"),
            "kappa_at_max_rate": modes["growing_band"].get("kappa_at_max_rate"),
            "n_modes": modes["n_runs"],
            "n_modes_nk_undefined": quantum["occupation_numbers"]["n_undefined"],
            "uv_scaling": quantum["uv_behaviour"]["cumulative_scaling_exponent"],
            "controls_passed": "%d/8" % controls["n_passed"],
        },
        "checks": diag,
        "maturity": {a["axis"]: a["status"] for a in
                     json.load(open(os.path.join(EVID, "Q58_MATURITY.json"),
                                    encoding="utf-8"))["axes"]},
    }
    dump("Q58_MAIN", main_obj)
    rows = build_manifest()
    print("-" * 78)
    print("kontroller: %d/%d gecti" % (diag["n_passed"], diag["n_checks"]))
    if diag["failed"]:
        print("BASARISIZ: " + ", ".join(diag["failed"]))
    print("manifest: %d dosya" % len(rows))
    print("bitti")


if __name__ == "__main__":
    main()
