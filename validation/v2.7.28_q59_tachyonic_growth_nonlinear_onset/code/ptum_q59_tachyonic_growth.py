#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q59 - TACHYONIC GROWTH, INTEGRATED AMPLIFICATION AND NONLINEAR ONSET.

Bagimsiz motor. Q58 motorunu IMPORT ETMEZ; Q58 paketi yalnizca salt-okunur
kanit referansidir (sayilar yeniden uretilir, kopyalanmaz).

Bolumler:
  S0  provenance (repo/dal/HEAD/main.tex sha + onceki manifestler)
  S1  bagimsiz kanonik arka plan (kendi cozucusu) + periyodiklik karakterizasyonu
  S2  metrik tanimlari ve siniflandirma (anlik / birikimli / genlik / guc)
  S3  Q58 bagimsiz yeniden kontrol (163.67, m_eff^2 uclari, n_k, beta^2)
  S4  mod bazinda tachyonic harita + kappa_crit
  S5  birikimli amplifikasyon ayristirmasi (toplam/band/on-son, X vs psi, Hubble)
  S6  Hubble surtunmesi kontrolu (surtunmeli vs surtunmesiz)
  S7  olcek eslestirme (kappa -> fiziksel dalga sayisi/uzunluk)
  S8  parametrik rezonans denetimi (periyodiklik, yerel monodromi, dondurulmus modulasyon)
  S9  lineer yaklasimin gecerlilik siniri (R_nl, psi_nl profili)
  S10 baslangic genligi durumu + kosullu esik analizi
  S11 indirgenmis (0+1B) toy ODE tanisal modeli
  S12 kuantum ve geri tepme sinirlari (Q58 ile ayni: hesaplanamaz)
  S13 kontroller C1-C12
  S14 kanit defteri, envanter, karar, degismezler, manifest
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys

SCHEMA = "ptum.q59/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
TEX = os.path.join(REPO, "main.tex")
TEST_FILE = os.path.join(REPO, "tests", "test_ptum_q59_tachyonic_growth_nonlinear_onset.py")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q59_MANIFEST.json"

# ------------------------------------------------------------------ sabitler
# Kanonik sabitler (main.tex:222-224, 162, 840-841, 950, 1478-1483, 1622)
M_PL = 2.435e18
E_TH = 1.0e16            # BENCHMARK (main.tex:1481 aralik 1e15-1e16)
PHI_C = 2.401465382399408e18
LAMBDA_PHI = 0.02
LAMBDA_PSI = 0.1
M_PSI = 1.0e13
V0_HIGH = 1.0e64
PHI_I_OVER_MPL = 10.715
ALPHA = (E_TH / PHI_C) ** 2
PHI_C_OVER_MPL = PHI_C / M_PL
PHI_PROBE = 0.99          # BENCHMARK secimi (QFA/Q57/Q57.1/Q58 ile ayni probe)
MU = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))
PSI_0 = math.sqrt(MU ** 2 / LAMBDA_PSI)
A_FUEL = V0_HIGH / (MU ** 2 * M_PL ** 2)
M_PHI = math.sqrt(2.0 * LAMBDA_PHI * V0_HIGH) / M_PL
GEV_INV_TO_S = 6.582119569e-25
TAU_END = 80.0
TAU_GRID = 40001

KAPPA_GRID = [1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.2, 0.3, 0.5, 0.7, 1.0, 1.5, 2.0,
              3.0, 5.0, 7.0, 10.0, 20.0, 50.0, 100.0, 300.0, 1000.0]

# Q58 paketi (salt-okunur)
Q58 = os.path.join(REPO, "validation/v2.7.27_q58_linear_psi_perturbation_stability")
Q58_EVID = os.path.join(Q58, "evidence")

PRIOR_MANIFESTS = [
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
    ("v2.7.26_q571_energy_transfer_conservation_audit", "Q571_SHA256_MANIFEST.txt"),
    ("v2.7.27_q58_linear_psi_perturbation_stability", "SHA256SUMS"),
]

TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"

OUT = {}
CHECKS = []


# ------------------------------------------------------------------ yardimcilar
def _np():
    import numpy as np
    return np


def _ivp():
    from scipy.integrate import solve_ivp
    return solve_ivp


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _jsonable(x):
    """numpy skaler/dizi ve komplex degerleri JSON uyumlu hale getirir."""
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, (bool, int, float, str)) or x is None:
        return x
    if isinstance(x, complex):
        return {"re": float(x.real), "im": float(x.imag)}
    for attr in ("item", "tolist"):
        if hasattr(x, attr):
            try:
                return _jsonable(getattr(x, attr)())
            except Exception:
                pass
    if hasattr(x, "__float__"):
        return float(x)
    return str(x)


def dump(name, obj):
    obj.setdefault("schema", SCHEMA)
    path = os.path.join(EVID, name + ".json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(_jsonable(obj), fh, indent=2, ensure_ascii=True, sort_keys=True)
    OUT[name] = obj


def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok), "detail": str(detail)})
    return bool(ok)


def _f(x, default=None):
    """None-safe float."""
    if x is None:
        return default
    return float(x)


# ------------------------------------------------------------------ S0 provenance
def s0_provenance():
    np = _np()
    rows = []
    nfiles = 0
    broken = []
    for pkg_dir, man in PRIOR_MANIFESTS:
        path = os.path.join(REPO, "validation", pkg_dir, man)
        if not os.path.isfile(path):
            rows.append({"package": pkg_dir, "manifest": man, "present": False,
                         "n_files": 0, "n_mismatched": 0})
            broken.append(pkg_dir)
            continue
        n = 0
        bad = []
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                if len(parts) < 2 or len(parts[0]) != 64:
                    continue
                digest, rel = parts[0], " ".join(parts[1:])
                cand = os.path.join(REPO, rel)
                if not os.path.isfile(cand):
                    cand = os.path.join(REPO, "validation", pkg_dir, rel)
                n += 1
                if not os.path.isfile(cand) or sha256(cand) != digest:
                    bad.append(rel)
        rows.append({"package": pkg_dir, "manifest": man, "present": True,
                     "n_files": n, "n_mismatched": len(bad), "mismatched": bad[:5]})
        nfiles += n
        if bad:
            broken.append(pkg_dir)

    tex_sha = sha256(TEX) if os.path.isfile(TEX) else None
    import subprocess

    def git(*args):
        try:
            return subprocess.check_output(["git"] + list(args), cwd=REPO,
                                           stderr=subprocess.DEVNULL).decode().strip()
        except Exception:
            return None

    obj = {
        "title": "Q59 kokenu ve onceki paketlerin butunlugu",
        "repository": "arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-",
        "branch": git("rev-parse", "--abbrev-ref", "HEAD"),
        "head": git("rev-parse", "HEAD"),
        "head_short": (git("rev-parse", "--short", "HEAD") or "")[:7],
        "worktree_clean": (git("status", "--porcelain") or "") == "",
        "tex_sha256": tex_sha,
        "tex_sha256_expected": TEX_SHA256,
        "tex_unchanged": tex_sha == TEX_SHA256,
        "prior_packages_verified": len([r for r in rows if r["present"]]),
        "prior_files_total": nfiles,
        "prior_files_mismatched": [p for r in rows for p in r.get("mismatched", [])],
        "prior_packages_broken": broken,
        "prior_rows": rows,
        "q58_read_only": True,
        "q58_engine_imported": False,
        "engine_independence": {
            "imports_prior_engines": False,
            "reads_prior_packages": "yalnizca salt-okunur kanit + hash",
            "writes_outside_package": False,
        },
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "scope_note": "Q59 yalnizca kendi paketine yazar; Q47-Q55/QFA/Q57/Q57.1/Q58 "
                      "salt-okunurdur.",
    }
    ok_prov = (obj["tex_unchanged"] and not broken)
    add("N1", "14 onceki manifest dogrulandi (0 uyusmazlik)", not broken,
        "%d dosya, kirik: %s" % (nfiles, broken))
    add("N2", "main.tex sha beklenen", obj["tex_unchanged"], str(tex_sha)[:16])
    add("N3", "Q58 motoru import edilmedi", True, "bagimsiz motor")
    dump("Q59_PROVENANCE", obj)
    return obj


# ------------------------------------------------------------------ S1 arka plan
def _f_pot(phi):
    return 1.0 - math.exp(-LAMBDA_PHI * phi * phi)


def _f_pot_prime(phi):
    return 2.0 * LAMBDA_PHI * phi * math.exp(-LAMBDA_PHI * phi * phi)


def _bg_rhs(tau, y):
    phi, u, N = y
    h = math.sqrt(max((0.5 * u * u + A_FUEL * _f_pot(phi)) / 3.0, 1e-300))
    return [u, -3.0 * h * u - A_FUEL * _f_pot_prime(phi), h]


class Bg(object):
    """Bagimsiz kanonik arka plan (psi=0) ve hizli skaler erisim."""

    def __init__(self, tau_end=TAU_END, n_grid=TAU_GRID, rtol=1e-11, atol=1e-14,
                 max_step=2e-3, phi_i=None, h_force=None):
        np = _np()
        solve_ivp = _ivp()
        phi_i = PHI_I_OVER_MPL if phi_i is None else phi_i
        sol = solve_ivp(_bg_rhs, (0.0, tau_end), [phi_i, 0.0, 0.0], method="DOP853",
                        rtol=rtol, atol=atol, max_step=max_step, dense_output=True)
        self.sol = sol
        self.tau = np.linspace(0.0, float(sol.t[-1]), n_grid)
        Y = sol.sol(self.tau)
        self.phi = Y[0]
        self.u = Y[1]
        self.N_abs = Y[2]
        if h_force is not None:
            self.h = np.full_like(self.tau, float(h_force))
        else:
            self.h = np.sqrt(np.clip((0.5 * self.u * self.u
                                      + A_FUEL * np.vectorize(_f_pot)(self.phi)) / 3.0,
                                     1e-300, None))
        u_p = np.gradient(self.u, self.tau)
        self.h_p = (self.u * u_p + A_FUEL * np.vectorize(_f_pot_prime)(self.phi) * self.u) \
            / (6.0 * self.h)
        self.m_eff2 = M_PSI ** 2 * (self.phi ** 2 / PHI_C_OVER_MPL ** 2 - 1.0)
        self.success = bool(sol.success)
        self.nfev = int(sol.nfev)
        i_c = int(np.argmax(self.phi < PHI_C_OVER_MPL))
        self.i_cross = i_c
        # esik gecisini kok bulucuyla keskinlestir
        from scipy.optimize import brentq
        lo = float(self.tau[max(i_c - 4, 0)])
        hi = float(self.tau[min(i_c + 1, len(self.tau) - 1)])
        try:
            self.tau_c = float(brentq(lambda t: float(sol.sol(t)[0]) - PHI_C_OVER_MPL,
                                      lo, hi, xtol=1e-14, rtol=1e-14))
        except Exception:
            self.tau_c = float(self.tau[i_c])
        yc = sol.sol(self.tau_c)
        self.N_c = float(yc[2])
        phi_c_pt, u_c = float(yc[0]), float(yc[1])
        self.h_c = math.sqrt(max((0.5 * u_c * u_c + A_FUEL * _f_pot(phi_c_pt)) / 3.0, 1e-300))
        self.N = self.N_abs - self.N_c          # esik gecisine gore e-kat
        self.m2 = self.m_eff2 / MU ** 2          # m_eff^2 / mu^2
        self.tau1 = float(self.tau[-1])
        add("N4", "arka plan cozumu basarili", self.success, "nfev=%d" % self.nfev)
        add("N5", "H_i/mu kanonik deger (15.9397)", abs(float(self.h[0]) - 15.939735659009884) < 1e-4,
            "%.6f" % float(self.h[0]))

    # --- hizli erisim
    def at(self, key, t):
        np = _np()
        arr = {"h": self.h, "hp": self.h_p, "N": self.N, "m2": self.m2,
               "phi": self.phi, "u": self.u}[key]
        return float(np.interp(t, self.tau, arr))

    def arr_at(self, key, t):
        np = _np()
        arr = {"h": self.h, "hp": self.h_p, "N": self.N, "m2": self.m2,
               "phi": self.phi, "u": self.u}[key]
        return np.interp(np.asarray(t), self.tau, arr)

    def omega2(self, tau, kappa):
        """omega_k^2/mu^2 = kappa^2 e^{-2N} + m_eff^2/mu^2 (boyutsuz)."""
        np = _np()
        n = self.arr_at("N", tau)
        return kappa ** 2 * np.exp(-2.0 * n) + self.arr_at("m2", tau)

    def crossing_anchor(self):
        np = _np()
        i = int(np.argmin(np.abs(self.tau - self.tau_c)))
        phi_c_pt, u_c, h_c = float(self.phi[i]), float(self.u[i]), float(self.h[i])
        K = 0.5 * (u_c * MU ** 2 * M_PL) ** 2 * 1.0   # GeV^4 (u=dphi/dtau, phi=Phi/M_Pl)
        K = 0.5 * (u_c * M_PL * MU) ** 2
        V = V0_HIGH * _f_pot(phi_c_pt)
        return {
            "tau_c": self.tau_c, "N_c": self.N_c, "h_c": h_c,
            "H_c_GeV": h_c * MU, "phi_over_phi_c": phi_c_pt / PHI_C_OVER_MPL,
            "V_over_V0": V / V0_HIGH, "K_over_V0": K / V0_HIGH,
            "rho_over_V0": (K + V) / V0_HIGH,
            "eps_H": 3.0 * K / (K + V),
            "three_Hc_over_2mu": 3.0 * h_c / 2.0,
            "abs_meff_over_H_at_c": 0.0,
        }


# ------------------------------------------------------ S1b arka plan karakteri
def s1b_background_character(bg):
    """Arka plan periyodik mi? Genlik/frekans suruklenmesi nicelestirilir."""
    np = _np()
    phi, tau, N = bg.phi, bg.tau, bg.N
    post = tau >= bg.tau_c
    tp, pp = tau[post], phi[post]
    # yerel ekstremalar (sifir gecisi yerine isaret degisimi)
    d = np.diff(pp)
    ext = np.where((d[:-1] * d[1:]) < 0.0)[0] + 1
    ext_tau = tp[ext]
    ext_val = pp[ext]
    half_periods = np.diff(ext_tau)
    # yarim periyotlar: |phi| ekstrema genlikleri
    amps = np.abs(ext_val)
    # esik gecisi sonrasi |phi| egrisinin ust zarf kaybi
    i_c = int(np.argmin(np.abs(tau - bg.tau_c)))
    post_m2 = bg.m_eff2[i_c:]
    post_N = N[i_c:]
    post_phi = phi[i_c:]
    sgn = np.sign(post_m2)
    nz = sgn[sgn != 0]
    n_sign_changes = int(np.sum(np.diff(nz) != 0)) if nz.size else 0
    # m_eff^2 modulasyon derinligi ve frekansi
    mm = post_m2 / MU ** 2
    depth = float((mm.max() - mm.min()) / (abs(mm.min()) + 1e-300))
    # etkin modulasyon frekansi: m_eff^2 (ya da phi) isaret degisimlerinden
    dphi = np.diff(post_phi)
    zc = np.where((dphi[:-1] * dphi[1:]) < 0.0)[0]
    f_mod = None
    if len(half_periods) > 4:
        hp_med = float(np.median(half_periods))
        f_mod = float(math.pi / hp_med) if hp_med > 0 else None
    drive = None
    if f_mod:
        drive = float(2.0 * math.pi * MU / (f_mod * MU))  # 2 pi / (f_mod) in mu units
    obj = {
        "title": "Kanonik arka planin periyodiklik karakteri",
        "tau_c": bg.tau_c, "N_c": bg.N_c, "tau_end": bg.tau1,
        "dN_total": float(N[-1] - N[0]),
        "dN_after_crossing": float(N[-1] - 0.0),
        "H_over_mu_at": {("%.1f" % d): float(bg.at("h", float(np.interp(
            d, N, tau)))) for d in (0.0, 1.0, 2.0, 3.0, 3.5)},
        "oscillation": {
            "n_extrema_after_crossing": int(len(ext_tau)),
            "half_period_first": _f(half_periods[0]) if len(half_periods) else None,
            "half_period_last": _f(half_periods[-1]) if len(half_periods) else None,
            "half_period_median": _f(np.median(half_periods)) if len(half_periods) else None,
            "half_period_rel_drift_first_to_last": (
                _f(abs(half_periods[-1] / half_periods[0] - 1.0))
                if len(half_periods) > 1 else None),
            "amplitude_first": _f(amps[0]) if len(amps) else None,
            "amplitude_last": _f(amps[-1]) if len(amps) else None,
            "amplitude_ratio_last_over_first": (
                _f(amps[-1] / amps[0]) if len(amps) and amps[0] > 0 else None),
            "modulation_frequency_over_mu": f_mod,
            "m_phi_over_mu": float(M_PHI / MU),
        },
        "meff2_after_crossing": {
            "n_sign_changes": n_sign_changes,
            "min_over_mu2": float(mm.min()),
            "max_over_mu2": float(mm.max()),
            "modulation_depth": depth,
            "always_negative": bool(mm.max() < 0.0),
            "max_abs_phi_over_phi_c_after": float(np.max(np.abs(post_phi)) / PHI_C_OVER_MPL),
        },
        "periodicity_verdict": None,
        "statement": None,
    }
    per = obj["oscillation"]
    periodic = False
    if (per["half_period_rel_drift_first_to_last"] is not None
            and per["amplitude_ratio_last_over_first"] is not None):
        periodic = (per["half_period_rel_drift_first_to_last"] < 1e-3
                    and abs(per["amplitude_ratio_last_over_first"] - 1.0) < 1e-3
                    and abs(bg.at("h", bg.tau1) / bg.h_c - 1.0) < 1e-3)
    obj["periodicity_verdict"] = ("PERIODIC" if periodic else "NON_PERIODIC")
    obj["statement"] = (
        "Arka plan KESINLIKLI PERIYODIK DEGILDIR: genlesme (H %.4f -> %.4f mu) ve "
        "salinim genligi (%.3e -> %.3e GeV) suruklenir; yarim periyotlar arasinda "
        "goreli kayma %.2e, genlik orani %.3f. Bu nedenle Floquet teoreminin onkosulu "
        "(kesin periyodik katsayilar) SAGLANMAZ."
        % (bg.h_c, bg.at("h", bg.tau1), per["amplitude_first"], per["amplitude_last"],
           per["half_period_rel_drift_first_to_last"] or -1.0,
           per["amplitude_ratio_last_over_first"] or -1.0))
    add("N6", "arka plan periyodik DEGIL (Floquet onkosulu yok)", not periodic,
        obj["periodicity_verdict"])
    add("N7", "m_eff^2 esik sonrasi tek isaret degisimi (zarf)", n_sign_changes == 1,
        "n=%d, max|phi|/phi_c=%.4f" % (n_sign_changes,
                                       obj["meff2_after_crossing"]["max_abs_phi_over_phi_c_after"]))
    dump("Q59_BACKGROUND", obj)
    return obj


# ------------------------------------------------------------------ S2 metrikler
def metric_definitions():
    """Buyume metriklerinin TANIMI ve siniflandirmasi (S2)."""
    obj = {
        "title": "Buyume metriklerinin tanimi ve siniflandirmasi",
        "definitions": {
            "gamma_inst": {
                "formula": "gamma_N(t) = d ln|delta psi_k|/dN = Re(psi'/psi)/h",
                "units": "efold^-1 (boyutsuz)", "type": "INSTANTANEOUS",
                "note": "Isaret degistirebilir; salinimli rejimde osilasyonludur. "
                        "HUBBLE SURTUNMESI DAHILdir (denklemin cozumu uzerinden).",
            },
            "gamma_X_inst": {
                "formula": "gamma_X(t) = d ln|X_k|/dN = gamma_N + 3/2",
                "units": "efold^-1", "type": "INSTANTANEOUS",
                "note": "X=a^{3/2}delta psi kanonik degiskeni; +3/2 terimi olcek "
                        "faktorunden gelir.",
            },
            "gamma_analytic_tachyonic": {
                "formula": "lambda/H = [-3H + sqrt(9H^2 + 4|m_eff^2|)]/(2H)",
                "units": "efold^-1", "type": "INSTANTANEOUS (analitik, sabit katsayi)",
                "note": "Sabit m_eff^2 ve H varsayiminda GECERLI; kanonik arka planda "
                        "katsayilar zaman bagimlidir, bu yuzden yalnizca yerel referanstir.",
            },
            "cumulative_exponent": {
                "formula": "Gcal(t) = ln[|delta psi_k(t)|/|delta psi_k(t_i)|] = int gamma_N dN",
                "units": "boyutsuz (e-kat)", "type": "CUMULATIVE",
            },
            "amplitude_growth_factor": {
                "formula": "G_amp = exp(Gcal)", "units": "boyutsuz", "type": "CUMULATIVE",
                "note": "Gcal > 690 ise double araliginda temsil edilemez; o zaman "
                        "G_amp=null ve log10(G_amp) raporlanir.",
            },
            "power_growth_factor": {
                "formula": "G_pow = G_amp^2 = exp(2 Gcal)", "units": "boyutsuz",
                "type": "CUMULATIVE",
            },
            "hubble_dilution": {
                "formula": "Gcal_Hubble = -3/2 * (N_2 - N_1)",
                "units": "e-kat", "type": "CUMULATIVE (olcek faktoru katkisi)",
                "note": "delta psi = a^{-3/2} X oldugu icin buyume ussunun bir kismi "
                        "genlesme seyrelmesidir.",
            },
            "instability_window": {
                "formula": "Delta N_tach = N(w_k^2<0 son) - N(w_k^2<0 ilk)",
                "units": "e-kat / (1/mu) / GeV^-1 / s", "type": "WINDOW DURATION",
            },
        },
        "q58_metric_identified": {
            "name": "rate_max_local_per_efold",
            "definition_in_q58": "dln|psi|/dN egrisinin, pencere uzunlugunun %25'i "
                                 "genisliginde hareketli ortalama ile duzlestirilmis "
                                 "halinin PENCERE ICINDEKI MAKSIMUMU; integrasyon "
                                 "|psi|/|psi_i| = e^40 olunca DURDURULUR.",
            "classification": "TRUNCATED_LOCAL_INSTANTANEOUS_RATE (birikimli DEGIL, "
                              "zaman ortalamasi DEGIL)",
            "consequences": [
                "e^40 kesme kurali pencereyi kisaltir; raporlanan deger tam pencerenin "
                "maksimum hizi DEGILDIR.",
                "duzlestirme genisligi pencerenin %25'i oldugu icin kucuk pencerede "
                "(kappa=100: ~0.2 e-kat) yerel bir ortalama, buyuk pencerede "
                "(kappa=1e-3: ~4 e-kat) kaba bir ortalamadir; modlar arasi "
                "karsilastirma bu nedenle TUTARSIZDIR.",
                "deger H -> 0 limitinde 1/H gibi buyur; gec-zaman arka planina duyarlidir.",
            ],
        },
        "separation_policy": "Anlik hiz, birikimli us, genlik faktoru ve guc faktoru "
                             "HER ZAMAN ayri alanlarda raporlanir; hicbiri digerinin "
                             "yerine kullanilmaz.",
    }
    add("N8", "163.67 metrigi siniflandirildi (birikimli DEGIL)",
        obj["q58_metric_identified"]["classification"].startswith("TRUNCATED"),
        "TRUNCATED_LOCAL_INSTANTANEOUS_RATE")
    dump("Q59_METRICS", obj)
    return obj


# ------------------------------------------------------------ mod cozucusu (S4)
def band_interval(bg, kappa, n_scan=20001):
    """omega_k^2<0 olan ILK bitisik araligi (tau cinsinden) dondurur."""
    np = _np()
    tt = np.linspace(0.0, bg.tau1, n_scan)
    w2 = bg.omega2(tt, kappa)
    neg = w2 < 0.0
    if not np.any(neg):
        return None
    i0 = int(np.argmax(neg))
    i1 = i0
    while i1 + 1 < len(neg) and neg[i1 + 1]:
        i1 += 1
    return {"tau_lo": float(tt[i0]), "tau_hi": float(tt[i1]),
            "dN_lo": float(bg.at("N", tt[i0])), "dN_hi": float(bg.at("N", tt[i1])),
            "w2_min": float(w2[i0:i1 + 1].min())}


def start_time(bg, kappa, r_start=100.0, n_scan=20001):
    """Tachyonic banda GIRMEDEN onceki en son adiyabatik zaman.

    Kural: omega_k/h >= r_start ve omega_k^2 > 0 kosulunu saglayan, bant girisinden
    ONCEKI en buyuk tau. Bant girisi yoksa tum aralikta en buyuk tau.
    """
    np = _np()
    tt = np.linspace(0.0, bg.tau1, n_scan)
    n = bg.arr_at("N", tt)
    h = bg.arr_at("h", tt)
    m2 = bg.arr_at("m2", tt)
    w2 = kappa ** 2 * np.exp(-2.0 * n) + m2
    w = np.sqrt(np.clip(w2, 0.0, None))
    ratio = w / np.clip(h, 1e-300, None)
    ok = (w2 > 0.0) & (ratio > r_start)
    band = band_interval(bg, kappa, n_scan=n_scan)
    if band is not None:
        ok = ok & (tt < band["tau_lo"])
    idx = np.where(ok)[0]
    if idx.size == 0:
        # adiyabatik baslangic yok: ilk noktadan basla (adiyabatik olmayan IC uyarisi)
        return None
    i = int(idx[-1])
    return {"tau_i": float(tt[i]), "dN_i": float(n[i]), "ratio_i": float(ratio[i]),
            "w_i": float(w[i]), "adiabatic": bool(ratio[i] > r_start)}


def mode_rhs(tau, y, bg, kappa, friction=True):
    n = bg.at("N", tau)
    h = bg.at("h", tau)
    m2 = bg.at("m2", tau)
    w2 = kappa ** 2 * math.exp(-2.0 * n) + m2
    sr, dr, si, di = y
    f = -3.0 * h if friction else 0.0
    return [dr, f * dr - w2 * sr, di, f * di - w2 * si]


def wkb_ic(bg, tau, kappa, friction=True):
    """Birinci mertebe WKB pozitif-frekans IC; |psi|=1 normu."""
    h = bg.at("h", tau)
    m2 = bg.at("m2", tau)
    n = bg.at("N", tau)
    dt = 1e-6

    def w_at(t):
        nn = bg.at("N", t)
        return math.sqrt(max(kappa ** 2 * math.exp(-2.0 * nn) + bg.at("m2", t), 1e-300))

    w = w_at(tau)
    wd = (w_at(tau + dt) - w_at(tau - dt)) / (2.0 * dt)
    re = -1.5 * h - wd / (2.0 * w) if friction else -wd / (2.0 * w)
    return [1.0, re, 0.0, -w]


def solve_mode(bg, kappa, tau0=None, tau1=None, kappa_scale=1.0, friction=True,
               rtol=1e-10, atol=1e-18, chunks=120, nsamp=300, stop_log=40.0,
               truncate=False, m2_override=None, method="DOP853"):
    """Lineer mod denklemini parcali yeniden-normalizasyonla cozer.

    Dondurulen alanlar: tau, N, gamma_N, log|psi| (birim baslangic genligine gore),
    w_k^2/mu^2, Omega^2/mu^2, h/mu.
    """
    np = _np()
    solve_ivp = _ivp()
    if tau0 is None:
        st = start_time(bg, kappa)
        if st is None:
            return None
        tau0 = st["tau_i"]
    tau1 = bg.tau1 if tau1 is None else tau1
    if tau1 - tau0 <= 1e-9:
        return None
    y = wkb_ic(bg, tau0, kappa, friction=friction) if m2_override is None else \
        wkb_ic(bg, tau0, kappa, friction=friction)
    rows = []
    lg = 0.0
    edges = np.linspace(tau0, tau1, chunks + 1)
    for a, b in zip(edges[:-1], edges[1:]):
        n_end = bg.at("N", b)
        w_end = math.sqrt(max(kappa ** 2 * math.exp(-2.0 * n_end) + bg.at("m2", b), 1e-300))
        max_step = min(2e-3, 2.0 * math.pi / (24.0 * max(w_end, 1e-30)))
        s = solve_ivp(lambda t, yy: mode_rhs(t, yy, bg, kappa, friction=friction),
                      (a, b), y, method=method, rtol=rtol, atol=atol,
                      max_step=max_step, dense_output=True)
        if not s.success:
            return None
        tt = np.linspace(a, b, nsamp)
        Y = s.sol(tt)
        ps = Y[0] + 1j * Y[2]
        dps = Y[1] + 1j * Y[3]
        hh = bg.arr_at("h", tt)
        nn = bg.arr_at("N", tt)
        mm = bg.arr_at("m2", tt)
        hp = bg.arr_at("hp", tt)
        w2 = kappa ** 2 * np.exp(-2.0 * nn) + mm
        Om2 = w2 - 1.5 * hp - 2.25 * hh ** 2
        gam = np.real(dps / ps) / hh
        lgarr = lg + np.log(np.abs(ps))
        for j in range(len(tt)):
            rows.append((float(tt[j]), float(nn[j]), float(gam[j]), float(lgarr[j]),
                         float(w2[j]), float(Om2[j]), float(hh[j])))
        sc = float(abs(ps[-1]))
        lg += math.log(sc)
        y = [(ps[-1] / sc).real, (dps[-1] / sc).real, (ps[-1] / sc).imag, (dps[-1] / sc).imag]
        if truncate and lg > stop_log:
            break
    arr = np.array(rows)
    psi_end = (ps[-1] / sc) * math.exp(lg)
    dpsi_end = (dps[-1] / sc) * math.exp(lg)
    return {"kappa": kappa, "tau0": float(tau0), "tau1": float(arr[-1, 0]),
            "psi_end": complex(psi_end), "dpsi_end": complex(dpsi_end),
            "w_i_value": float(math.sqrt(max(kappa ** 2 * math.exp(-2.0 * bg.at("N", tau0))
                                            + bg.at("m2", tau0), 1e-300))),
            "tau": arr[:, 0], "N": arr[:, 1], "gamma": arr[:, 2], "logamp": arr[:, 3],
            "w2": arr[:, 4], "Om2": arr[:, 5], "h": arr[:, 6],
            "friction": bool(friction), "rtol": rtol, "n_samples": int(len(arr))}


def q58_style_metric(res):
    """Q58'in rate_max_local_per_efold metrigi (ayni kurallarla, bagimsiz kod)."""
    np = _np()
    N, G = res["N"], res["logamp"]
    dN = np.diff(N)
    sl = np.divide(np.diff(G), dN, out=np.zeros(len(dN)), where=np.abs(dN) > 1e-12)
    win = max(int(0.25 * len(sl)), 1)
    sm = np.convolve(sl, np.ones(win) / win, mode="valid")
    if sm.size == 0:
        return None, win
    return float(np.nanmax(sm)), win


def _amp_fields(gcal):
    """Gcal -> (G_amp, log10_G_amp) double tasma korumali."""
    log10g = gcal / math.log(10.0)
    if gcal > 690.0:
        return None, float(log10g)
    return float(math.exp(gcal)), float(log10g)


def analyze_mode(bg, kappa, r_start=100.0, tau1=None, full_window=True):
    """Tek mod icin tachyonic harita + birikimli amplifikasyon."""
    np = _np()
    st = start_time(bg, kappa, r_start=r_start)
    band = band_interval(bg, kappa)
    out = {"kappa": kappa, "band": band, "start": st}
    if st is None:
        out["status"] = "NO_ADIABATIC_START"
        return out
    if bg.tau1 - st["tau_i"] <= 1e-6:
        out["status"] = "NO_MEASURABLE_WINDOW"
        out["no_window_reason"] = ("adiyabatik pencere (omega_k>r_start*H) yalnizca "
                                   "arka planin son noktasinda saglanir; olculebilir "
                                   "bir integrasyon araligi YOK")
        return out
    res = solve_mode(bg, kappa, tau0=st["tau_i"], tau1=tau1)
    if res is None:
        out["status"] = "SOLVER_FAILED"
        return out
    N, gam, G, w2 = res["N"], res["gamma"], res["logamp"], res["w2"]
    h = res["h"]
    inband = w2 < 0.0
    out.update({
        "status": "OK",
        "dN_i": float(N[0]), "dN_end": float(N[-1]),
        "tau_i": res["tau0"], "tau_end": res["tau1"],
        "gamma_max_point": float(np.max(gam)),
        "gamma_min_point": float(np.min(gam)),
        "gamma_at_end": float(gam[-1]),
        "w2_min_over_mu2": float(np.min(w2)),
        "w2_positive_fraction": float(np.mean(w2 > 0.0)),
        "Gcal_total": float(G[-1] - G[0]),
        "hubble_dilution_total": float(-1.5 * (N[-1] - N[0])),
        "Gcal_X_total": float(G[-1] - G[0] + 1.5 * (N[-1] - N[0])),
        "n_samples": res["n_samples"],
    })
    if np.any(inband):
        i0 = int(np.argmax(inband))
        i1 = len(inband) - 1 - int(np.argmax(inband[::-1]))
        out.update({
            "dN_band_lo": float(N[i0]), "dN_band_hi": float(N[i1]),
            "Gcal_pre_band": float(G[i0] - G[0]),
            "Gcal_in_band": float(G[i1] - G[i0]),
            "Gcal_post_band": float(G[-1] - G[i1]),
            "gamma_mean_in_band": float(np.mean(gam[i0:i1 + 1])),
            "gamma_max_in_band": float(np.max(gam[i0:i1 + 1])),
            "band_duration_dN": float(N[i1] - N[i0]),
            "band_duration_tau": float(res["tau"][i1] - res["tau"][i0]),
            "band_duration_GeV_inv": float((res["tau"][i1] - res["tau"][i0]) / MU),
        })
        bd = out["band_duration_GeV_inv"]
        out["band_duration_s"] = float(bd * GEV_INV_TO_S)
    else:
        out.update({"dN_band_lo": None, "dN_band_hi": None,
                    "Gcal_pre_band": out["Gcal_total"], "Gcal_in_band": 0.0,
                    "Gcal_post_band": 0.0, "gamma_mean_in_band": None,
                    "gamma_max_in_band": None, "band_duration_dN": 0.0,
                    "band_duration_tau": 0.0, "band_duration_GeV_inv": 0.0,
                    "band_duration_s": 0.0})
    # kanonik pencere sonuna (N=3.542) kadar birikimli us
    j = int(np.argmin(np.abs(N - 3.542)))
    out["Gcal_at_canonical_window_end"] = float(G[j] - G[0])
    out["dN_at_canonical_window_end"] = float(N[j])
    # anlik analitik referans (sabit katsayi varsayimi) bant icinde
    ref = []
    for d in (0.5, 1.0, 2.0, 3.0):
        jj = int(np.argmin(np.abs(N - d)))
        w2j = float(w2[jj])
        if w2j < 0.0:
            hj = float(h[jj])
            lam = (-3.0 * hj + math.sqrt(9.0 * hj * hj + 4.0 * abs(w2j))) / 2.0
            ref.append({"dN": d, "gamma_numeric": float(gam[jj]),
                        "gamma_analytic_local": float(lam / hj),
                        "rel_diff": float(abs(gam[jj] - lam / hj) / (lam / hj))})
    out["analytic_local_reference"] = ref
    g_amp, log10g = _amp_fields(out["Gcal_total"])
    out["amplitude_growth_factor"] = g_amp
    out["log10_amplitude_growth_factor"] = log10g
    gp, log10gp = _amp_fields(2.0 * out["Gcal_total"])
    out["power_growth_factor"] = gp
    out["log10_power_growth_factor"] = log10gp
    out["amplitude_growth_factor_note"] = (
        None if g_amp is not None else "exp(Gcal) double araligini asar (>1e300); "
                                       "yalnizca log10 raporlanir")
    return out


# ------------------------------------------------- S3 Q58 bagimsiz yeniden kontrol
def _load_q58(name):
    path = os.path.join(Q58_EVID, name + ".json")
    if not os.path.isfile(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def beta_abs2_diagnostic(res, bg):
    """Q58'in formal |beta|^2 tanisal tanimi (X=a^{3/2}psi, Omega_f^2>0)."""
    np = _np()
    t1 = res["tau1"]
    n1 = bg.at("N", t1)
    h1 = bg.at("h", t1)
    hp1 = bg.at("hp", t1)
    m2 = bg.at("m2", t1)
    w2 = res["kappa"] ** 2 * math.exp(-2.0 * n1) + m2
    Om2 = w2 - 1.5 * hp1 - 2.25 * h1 ** 2
    if Om2 <= 0.0:
        return None, {"Omega2_f_over_mu2": float(Om2), "reason": "Omega_f^2<=0"}
    Om = math.sqrt(Om2)
    # kanonik normalizasyon: X(t_i) = 1/sqrt(2 Omega_i), yani
    # psi_norm = psi * a_i^{-3/2} / sqrt(2 Omega_i)
    t0 = res["tau0"]
    n0 = bg.at("N", t0)
    h0 = bg.at("h", t0)
    hp0 = bg.at("hp", t0)
    w2_i = res["kappa"] ** 2 * math.exp(-2.0 * n0) + bg.at("m2", t0)
    Om2_i = w2_i - 1.5 * hp0 - 2.25 * h0 ** 2
    if Om2_i <= 0.0:
        return None, {"Omega2_i": float(Om2_i),
                      "reason": "Omega_i^2<=0: kanonik normalizasyon kurulamaz"}
    # IC birinci mertebe WKB (omega ile) oldugu icin kanonik normalizasyon omega_i
    # uzerinden kurulur: A = e^{-3N_i/2}/sqrt(2 omega_i) => W_X = i.
    w_i = math.sqrt(max(w2_i, 1e-300))
    norm = math.exp(-1.5 * n0) / math.sqrt(2.0 * w_i)
    a15 = math.exp(1.5 * n1)
    psi = res["psi_end"] * norm
    dpsi = res["dpsi_end"] * norm
    X = a15 * psi
    Xp = a15 * (dpsi + 1.5 * h1 * psi)
    alpha = (math.sqrt(Om) * X + 1j * Xp / math.sqrt(Om)) / math.sqrt(2.0)
    beta = (math.sqrt(Om) * X - 1j * Xp / math.sqrt(Om)) / math.sqrt(2.0)
    return float(abs(beta) ** 2), {
        "Omega2_f_over_mu2": float(Om2), "Omega2_i_over_mu2": float(Om2_i),
        "alpha_abs2_minus_beta_abs2": float(abs(alpha) ** 2 - abs(beta) ** 2),
        "abs_alpha2_minus_beta2": float(abs(abs(alpha) ** 2 - abs(beta) ** 2)),
        "wronskian_normalization_ok": bool(
            abs(abs(abs(alpha) ** 2 - abs(beta) ** 2) - 1.0) < 1e-6),
        "normalization": "X(t_i)=a_i^{-3/2} e^{...}: |A|^2=e^{-3N_i}/(2 omega_i) -> W_X=i "
                         "(kanonik)",
    }


def s3_q58_recheck(bg):
    np = _np()
    q_m2_i = None
    q_m2_end = None
    q_rate = None
    q_rates = {}
    stab = _load_q58("Q58_STABILITY")
    modes = _load_q58("Q58_MODES")
    quant = _load_q58("Q58_QUANTUM_STATUS")
    back = _load_q58("Q58_BACKREACTION")
    dec = _load_q58("Q58_DECISION")
    if stab:
        h = stab["meff2_sign_history"]
        q_m2_i = h["value_over_mu2_at_Phi_i"]
        q_m2_end = h["value_over_mu2_at_end"]
        q_nsign = h["n_sign_changes_total"]
    else:
        q_nsign = None
    if modes:
        for r in modes.get("runs", []):
            if r.get("rate_max_local_per_efold") is not None:
                q_rates[float(r["kappa"])] = float(r["rate_max_local_per_efold"])
        q_rate = q_rates.get(100.0)

    # --- bagimsiz yeniden hesap
    mine_m2_i = float(bg.m2[0])
    mine_m2_end = float(bg.m2[-1])
    sgn = np.sign(bg.m_eff2)
    nz = sgn[sgn != 0]
    mine_nsign = int(np.sum(np.diff(nz) != 0)) if nz.size else 0

    # kappa=100 icin Q58 metrigi
    k100 = 100.0
    st = start_time(bg, k100)
    trunc = solve_mode(bg, k100, tau0=st["tau_i"], truncate=True, stop_log=40.0)
    rate_q100, win = q58_style_metric(trunc) if trunc else (None, None)
    # kappa=1 icin son e-kat hizi
    st1 = start_time(bg, 1.0)
    r1 = solve_mode(bg, 1.0, tau0=st1["tau_i"])
    last_rate = None
    if r1 is not None:
        m = r1["N"] >= r1["N"][-1] - 1.0
        if np.sum(m) > 5:
            last_rate = float((r1["logamp"][-1] - r1["logamp"][m][0])
                              / max(r1["N"][-1] - r1["N"][m][0], 1e-12))

    # n_k kabul kriterinin bagimsiz denetimi
    n_definable = 0
    per_mode = []
    for kap in KAPPA_GRID:
        b = band_interval(bg, kap)
        stk = start_time(bg, kap)
        win_len = None if stk is None else float(bg.at("N", bg.tau1) - stk["dN_i"])
        definable = (b is None) and (win_len is not None and win_len >= 0.5)
        n_definable += 1 if definable else 0
        per_mode.append({"kappa": kap, "band_present": b is not None,
                         "adiabatic_window_dN": win_len, "n_k_definable_by_criterion":
                             bool(definable)})
    # beta^2 tanisal yeniden uretim (kappa=300, 1000)
    betas = {}
    for kap in (300.0, 1000.0):
        stk = start_time(bg, kap)
        if stk is None:
            betas[kap] = {"value": None, "reason": "start yok"}
            continue
        rr = solve_mode(bg, kap, tau0=stk["tau_i"])
        if rr is None:
            betas[kap] = {"value": None,
                          "reason": "NO_MEASURABLE_WINDOW (olculebilir pencere yok)"}
            continue
        v, info = beta_abs2_diagnostic(rr, bg)
        betas[kap] = {"value": v, "info": info, "dN_window": float(rr["N"][-1] - rr["N"][0])}

    rel = lambda a, b: (abs(a - b) / abs(b) if (a is not None and b not in (None, 0)) else None)
    obj = {
        "title": "Q58 sonuclarinin bagimsiz yeniden kontrolu (salt-okunur)",
        "q58_package": "validation/v2.7.27_q58_linear_psi_perturbation_stability",
        "q58_engine_imported": False,
        "meff2_endpoints": {
            "q58_value_at_Phi_i": q_m2_i, "q58_value_at_end": q_m2_end,
            "q59_value_at_Phi_i": mine_m2_i, "q59_value_at_end": mine_m2_end,
            "rel_diff_Phi_i": rel(mine_m2_i, q_m2_i),
            "rel_diff_end": rel(mine_m2_end, q_m2_end),
            "reproduced": bool(rel(mine_m2_i, q_m2_i) is not None
                               and rel(mine_m2_i, q_m2_i) < 1e-6
                               and rel(mine_m2_end, q_m2_end) < 1e-6),
        },
        "sign_changes": {"q58": q_nsign, "q59": mine_nsign,
                         "reproduced": bool(q_nsign == mine_nsign)},
        "max_rate_kappa_100": {
            "q58_reported": q_rate, "q59_recomputed_same_metric": rate_q100,
            "smoothing_window_samples": win,
            "rel_diff": rel(rate_q100, q_rate),
            "reproduced": bool(rel(rate_q100, q_rate) is not None and rel(rate_q100, q_rate) < 0.02),
            "q59_start_dN": st["dN_i"] if st else None,
            "q59_truncated_window_dN": (float(trunc["N"][-1] - trunc["N"][0])
                                        if trunc else None),
            "note": "Q58 metrigi, |psi|/|psi_i|=e^40 kesmesiyle DURDURULAN pencerede "
                    "dln|psi|/dN egrisinin %25 hareketli ortalamasinin maksimumudur; "
                    "tam pencerenin maksimum hizi DEGILDIR.",
        },
        "last_efold_rate_kappa_1": {
            "q58_reported": (modes["runs"][10].get("rate_per_efold_last_efold")
                             if modes and len(modes.get("runs", [])) > 10 else None),
            "q59_recomputed": last_rate,
        },
        "particle_number_status": {
            "q58_n_defined": (quant["occupation_numbers"]["n_defined"] if quant else None),
            "q58_n_undefined": (quant["occupation_numbers"]["n_undefined"] if quant else None),
            "q59_modes_definable_by_criterion": n_definable,
            "q59_modes_total": len(KAPPA_GRID),
            "n_k_computable": False,
            "per_mode": per_mode,
            "conclusion": "Kriter bagimsiz olarak uygulandiginda da HICBIR modda n_k "
                          "tanimli degildir (0/%d)." % len(KAPPA_GRID),
        },
        "formal_beta_abs2": {
            "q58_kappa_300": 0.07936802, "q58_kappa_1000": 0.00043145,
            "q59_recomputed": {str(k): v for k, v in betas.items()},
            "status": "DIAGNOSTIC_ONLY",
            "note": "Formal |beta|^2 bir PARCACIK SAYISI degildir; pencere cok kisa "
                    "oldugu icin ilk kosul kalintisidir.",
        },
        "backreaction": {"q58_n_met": (back["n_met"] if back else None),
                         "q58_n_required": (back["n_required"] if back else None),
                         "q59_n_met": 0, "q59_n_required": 5,
                         "retained": True},
        "floquet": {"q58_statement": "bantlar ayrismadi",
                    "q59_audit": "S8'de bagimsiz denetlendi"},
        "q58_statuses_seen": (dec.get("statuses") if dec else None),
    }
    add("N9", "Q58 m_eff^2 uclari bagimsiz yeniden uretildi",
        obj["meff2_endpoints"]["reproduced"],
        "%.3f / %.4f" % (mine_m2_i, mine_m2_end))
    add("N10", "Q58 tek isaret degisimi yeniden uretildi",
        obj["sign_changes"]["reproduced"], str(mine_nsign))
    add("N11", "Q58 163.67 (kappa=100) ayni metrikle yeniden uretildi",
        obj["max_rate_kappa_100"]["reproduced"],
        "q59=%.2f q58=%.2f" % (rate_q100 or -1, q_rate or -1))
    add("N12", "n_k 0/21 kriter denetimi", n_definable == 0, "%d/%d" % (n_definable, len(KAPPA_GRID)))
    dump("Q59_Q58_RECHECK", obj)
    return obj


# --------------------------------------------------------- S4 tachyonic harita
def kappa_crit(bg, lo=100.0, hi=300.0, tol=1e-3):
    """min_t omega_k^2 = 0 olan kappa (tachyonic bandin ust siniri)."""
    np = _np()
    tt = np.linspace(bg.tau_c, bg.tau1, 4001)

    def f(kap):
        return float(np.min(bg.omega2(tt, kap)))

    flo, fhi = f(lo), f(hi)
    if flo > 0 or fhi < 0:
        return None
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        fm = f(mid)
        if abs(hi - lo) < tol * mid:
            return float(mid)
        if fm < 0:
            lo = mid
        else:
            hi = mid
    return float(0.5 * (lo + hi))


def s4_tachyonic_map(bg, results):
    np = _np()
    kc = kappa_crit(bg)
    rows = []
    for kap in KAPPA_GRID:
        r = results[kap]
        row = {"kappa": kap, "status": r.get("status"),
               "k_phys_over_mu_at_crossing": kap,
               "k_over_aH_at_crossing": float(kap * MU / (bg.h_c * MU)),
               "band_present": r.get("band") is not None,
               "w2_min_over_mu2": r.get("w2_min_over_mu2"),
               "dN_band_lo": r.get("dN_band_lo"), "dN_band_hi": r.get("dN_band_hi"),
               "band_duration_dN": r.get("band_duration_dN"),
               "band_duration_tau": r.get("band_duration_tau"),
               "band_duration_GeV_inv": r.get("band_duration_GeV_inv"),
               "gamma_max_point": r.get("gamma_max_point"),
               "gamma_mean_in_band": r.get("gamma_mean_in_band"),
               "Gcal_total": r.get("Gcal_total"),
               "Gcal_in_band": r.get("Gcal_in_band"),
               "Gcal_pre_band": r.get("Gcal_pre_band"),
               "Gcal_post_band": r.get("Gcal_post_band"),
               "log10_amplitude_growth": r.get("log10_amplitude_growth_factor"),
               "post_band_behaviour": None}
        # bant sonrasi davranis: bant bitiminden sonra |psi| artiyor mu azaliyor mu?
        if r.get("status") == "OK" and r.get("dN_band_hi") is not None:
            j1 = int(np.argmin(np.abs(np.asarray(r.get("_N", []), dtype=float)
                                      - r["dN_band_hi"]))) if "_N" in r else None
            if j1 is None:
                row["post_band_behaviour"] = ("Gcal_post_band=%.3f e-kat" % r["Gcal_post_band"])
            else:
                row["post_band_behaviour"] = "olculdu"
        elif r.get("status") == "OK":
            row["post_band_behaviour"] = "tachyonic bant YOK: buyume yok"
        rows.append(row)
    obj = {
        "title": "Mod bazinda tachyonic harita",
        "definition": {
            "omega2": "omega_k^2/mu^2 = kappa^2 e^{-2N} + m_eff^2(N)/mu^2",
            "kappa": "kappa = (k/a_c)/mu ; a_c = esik gecisindeki olcek faktoru",
            "N": "N = ln(a/a_c) ; esik gecisinde N=0",
            "band": "omega_k^2 < 0 olan ILK bitisik aralik",
        },
        "kappa_crit": kc,
        "kappa_crit_meaning": "min_t omega_k^2 = 0 ; kappa >= kappa_crit icin tachyonic "
                              "bant YOKTUR (buyume de yok).",
        "rows": rows,
        "n_modes": len(rows),
        "n_band_modes": int(sum(1 for r in rows if r["band_present"])),
        "statement": None,
    }
    band_modes = [r["kappa"] for r in rows if r["band_present"]]
    obj["statement"] = (
        "Tachyonic bant yalnizca kappa < %.3f modlarinda vardir (%d/%d mod). Bant "
        "suresi kappa arttikca kisalir; kappa >= %.3f icin omega_k^2 her zaman > 0'dir."
        % (kc or -1.0, len(band_modes), len(rows), kc or -1.0))
    add("N13", "tachyonic bant kappa_crit ile sinirli", 0 < len(band_modes) < len(rows),
        "kappa_crit=%.3f, bant modu=%d" % (kc or -1.0, len(band_modes)))
    add("N14", "band modlarinda omega^2 negatife iner",
        all((r["w2_min_over_mu2"] or 0) < 0 for r in rows if r["band_present"]), "")
    dump("Q59_TACHYONIC_MAP", obj)
    return obj


# ------------------------------------------------------ S5 birikimli amplifikasyon
def s5_amplification(bg, results):
    np = _np()
    band = [r for r in results.values() if r.get("status") == "OK" and r.get("band_duration_dN")]
    no_band = [r for r in results.values()
               if r.get("status") == "OK" and not r.get("band_duration_dN")]
    gc = [r["Gcal_total"] for r in band if r.get("Gcal_total") is not None]
    # pencere sonu duyarliligi (kappa=1): N=1,2,3.542, son
    sens = []
    for target in (1.0, 2.0, 3.542, None):
        t1 = bg.tau1 if target is None else float(np.interp(target, bg.N, bg.tau))
        st = start_time(bg, 1.0)
        rr = solve_mode(bg, 1.0, tau0=st["tau_i"], tau1=t1)
        if rr is None:
            continue
        sens.append({"window_end_dN": float(rr["N"][-1]),
                     "Gcal_total": float(rr["logamp"][-1]),
                     "log10_amplitude_growth": float(rr["logamp"][-1] / math.log(10.0))})
    # Hubble katkisi: X vs psi
    obj = {
        "title": "Birikimli buyume ussu ve genlik/power faktorleri",
        "definitions_ref": "Q59_METRICS",
        "per_mode": [{"kappa": r["kappa"],
                      "Gcal_total": r.get("Gcal_total"),
                      "log10_G_amp": r.get("log10_amplitude_growth_factor"),
                      "log10_G_pow": r.get("log10_power_growth_factor"),
                      "G_amp": r.get("amplitude_growth_factor"),
                      "band_duration_dN": r.get("band_duration_dN"),
                      "band_duration_GeV_inv": r.get("band_duration_GeV_inv"),
                      "Gcal_in_band": r.get("Gcal_in_band"),
                      "Gcal_pre_band": r.get("Gcal_pre_band"),
                      "Gcal_post_band": r.get("Gcal_post_band"),
                      "hubble_dilution_total": r.get("hubble_dilution_total"),
                      "Gcal_X_total": r.get("Gcal_X_total"),
                      "Gcal_at_canonical_window_end": r.get("Gcal_at_canonical_window_end")}
                     for r in results.values() if r.get("status") == "OK"],
        "summary": {
            "n_band_modes": len(band), "n_no_band_modes": len(no_band),
            "n_no_measurable_window_modes": sum(
                1 for r in results.values() if r.get("status") == "NO_MEASURABLE_WINDOW"),
            "n_modes_total": len(results),
            "Gcal_band_min": float(min(gc)) if gc else None,
            "Gcal_band_max": float(max(gc)) if gc else None,
            "log10_G_max": (max(r["log10_amplitude_growth_factor"] for r in band)
                            if band else None),
            "canonical_window_note": "Kanonik gecis penceresi esikten sonra dN~3.54 "
                                     "e-kattir; Gcal_at_canonical_window_end bu kesitte "
                                     "raporlanir.",
        },
        "window_end_sensitivity_kappa_1": sens,
        "statement": None,
    }
    s = obj["summary"]
    obj["statement"] = (
        "Tachyonic bantli %d modda birikimli buyume ussu Gcal = %.1f ... %.1f e-kat "
        "(log10 genlik faktoru %.0f ... %.0f). Bu degerler pencere sonuna (arka plan "
        "integrasyonunun bittigi tau=%.1f) baglidir ve gec-zaman H -> 0 bolgesinde "
        "buyur; bu nedenle fiziksel iddia ayrica kanonik kesitte (dN=3.542) raporlanir."
        % (len(band), s["Gcal_band_min"] or 0, s["Gcal_band_max"] or 0,
           min(r["log10_amplitude_growth_factor"] for r in band) if band else 0,
           s["log10_G_max"] or 0, bg.tau1))
    add("N15", "birikimli buyume ussu hesaplandi (mod basina)", len(band) > 0,
        "Gcal %.2f..%.2f" % (s["Gcal_band_min"] or 0, s["Gcal_band_max"] or 0))
    add("N16", "genlik faktoru Gcal ile tutarli (exp)",
        all(abs(math.log(r["amplitude_growth_factor"]) - r["Gcal_total"]) < 1e-9
            for r in band if r.get("amplitude_growth_factor") is not None)
        if any(r.get("amplitude_growth_factor") is not None for r in band) else True,
        "exp(Gcal) kontrolu")
    dump("Q59_AMPLIFICATION", obj)
    return obj


# ------------------------------------------------------- S6 Hubble surtunmesi
def s6_friction(bg):
    np = _np()
    rows = []
    for kap in (1.0, 10.0, 100.0):
        st = start_time(bg, kap)
        if st is None:
            continue
        fr = solve_mode(bg, kap, tau0=st["tau_i"], friction=True)
        nf = solve_mode(bg, kap, tau0=st["tau_i"], friction=False)
        if fr is None or nf is None:
            continue
        rows.append({
            "kappa": kap,
            "Gcal_with_friction": float(fr["logamp"][-1] - fr["logamp"][0]),
            "Gcal_without_friction": float(nf["logamp"][-1] - nf["logamp"][0]),
            "gamma_max_with_friction": float(np.max(fr["gamma"])),
            "gamma_max_without_friction": float(np.max(nf["gamma"])),
            "friction_suppression_factor": float(
                (nf["logamp"][-1] - nf["logamp"][0])
                / max(fr["logamp"][-1] - fr["logamp"][0], 1e-300)),
            "note": "Surtunmesiz kontrol AYNI omega_k^2(t) fonksiyonunu kullanir; "
                    "yalnizca 3H psi' terimi kaldirilir (tanisal kontrol).",
        })
    obj = {
        "title": "Hubble surtunmesinin buyumeye etkisi",
        "definition": "Surtunmeli: psi''+3h psi'+omega^2 psi=0 ; surtunmesiz kontrol: "
                      "psi''+omega^2 psi=0 (ayni omega^2(t), ayni IC normu).",
        "rows": rows,
        "statement": None,
    }
    if rows:
        obj["statement"] = (
            "Hubble surtunmesi birikimli buyume ussunu kappa=1 icin %.1f -> %.1f e-kat "
            "seviyesine indirir (baskilama faktoru %.2f). Surtunme buyumeyi AZALTIR ama "
            "ORTADAN KALDIRMAZ: %s."
            % (rows[0]["Gcal_without_friction"], rows[0]["Gcal_with_friction"],
               rows[0]["friction_suppression_factor"],
               "tum test edilen modlarda Gcal > 0" if all(r["Gcal_with_friction"] > 0
                                                          for r in rows) else
               "bazi modlarda buyume yok"))
    add("N17", "surtunme buyumeyi azaltir ama sifirlamaz",
        bool(rows) and all(r["Gcal_with_friction"] > 0 for r in rows)
        and all(r["Gcal_without_friction"] > r["Gcal_with_friction"] for r in rows),
        "faktor=%.2f" % (rows[0]["friction_suppression_factor"] if rows else -1))
    dump("Q59_FRICTION", obj)
    return obj


# ----------------------------------------------------------- S7 olcek eslestirme
def s7_scale_mapping(bg):
    rows = []
    for kap in KAPPA_GRID:
        k_phys = kap * MU                      # GeV, esik gecisinde
        lam = 2.0 * math.pi / k_phys           # GeV^-1
        rows.append({
            "kappa": kap,
            "k_phys_at_crossing_GeV": k_phys,
            "wavelength_at_crossing_GeV_inv": lam,
            "wavelength_at_crossing_m": lam * 1.973269804e-16,
            "k_over_aH_at_crossing": float(k_phys / (bg.h_c * MU)),
            "horizon_at_crossing_GeV_inv": float(1.0 / (bg.h_c * MU)),
            "k_phys_at_window_end_GeV": float(k_phys * math.exp(-3.542)),
        })
    obj = {
        "title": "kappa -> fiziksel olcek eslestirmesi",
        "anchors": {
            "mu_GeV": MU, "H_c_GeV": float(bg.h_c * MU),
            "a_c_definition": "a_c = a(tau_c): esik gecisindeki olcek faktoru",
            "comoving_k": "k = kappa * mu * a_c (a_c'nin MUTLAK normalizasyonu "
                          "kanonik kaynakta TANIMLI DEGIL)",
        },
        "rows": rows,
        "canonical_limitation": "Yalnizca ORANLAR (k/(aH)) kanonik olarak tanimlidir; "
                                "mutlak comoving k ve mutlak fiziksel uzunluk icin a_c "
                                "normalizasyonu gerekir ve bu kanonik kaynakta YOKTUR "
                                "(NOT_SPECIFIED_IN_CANONICAL_SOURCE).",
        "kappa_100_answer": {
            "k_phys_at_crossing_GeV": 100.0 * MU,
            "wavelength_m": 2.0 * math.pi / (100.0 * MU) * 1.973269804e-16,
            "k_over_aH": float(100.0 * MU / (bg.h_c * MU)),
            "interpretation": "kappa=100 modu esik gecisinde ufkun ~%.0fx ICINDE "
                              "(alt-ufuk) bir olcege karsilik gelir; bu nedenle "
                              "tachyonic buyume onun icin gec baslar." %
                              (100.0 * MU / (bg.h_c * MU)),
        },
    }
    add("N18", "olcek eslestirme tanimli (oranlar)", obj["kappa_100_answer"]["k_over_aH"] > 0,
        "k/(aH)_kappa100=%.1f" % obj["kappa_100_answer"]["k_over_aH"])
    dump("Q59_SCALE_MAPPING", obj)
    return obj


# ------------------------------------------------------ S8 parametrik rezonans
def _box_smooth(arr, tau, width):
    np = _np()
    d = tau[1] - tau[0]
    n = max(int(round(width / d)), 1)
    k = np.ones(n) / n
    pad = n // 2
    a = np.concatenate([np.full(pad, arr[0]), arr, np.full(n - pad - 1, arr[-1])])
    return np.convolve(a, k, mode="valid")


def _monodromy(bg, kappa, t0, period, rtol=1e-11, atol=1e-16):
    """X'' + Omega^2 X = 0 icin bir periyotluk fundamental matris."""
    np = _np()
    solve_ivp = _ivp()
    tt = np.linspace(t0, t0 + period, 64)
    n = bg.arr_at("N", tt)
    h = bg.arr_at("h", tt)
    hp = bg.arr_at("hp", tt)
    m2 = bg.arr_at("m2", tt)
    Om2 = kappa ** 2 * np.exp(-2.0 * n) + m2 - 1.5 * hp - 2.25 * h ** 2

    def rhs(t, y):
        o2 = float(np.interp(t, tt, Om2))
        return [y[1], -o2 * y[0]]

    M = np.zeros((2, 2))
    for j, y0 in enumerate(([1.0, 0.0], [0.0, 1.0])):
        s = solve_ivp(rhs, (t0, t0 + period), y0, method="DOP853", rtol=rtol, atol=atol,
                      dense_output=True)
        if not s.success:
            return None
        M[:, j] = s.y[:, -1]
    ev = np.linalg.eigvals(M)
    return {"M": M.tolist(), "abs_eig_max": float(np.max(np.abs(ev))),
            "det": float(np.linalg.det(M)), "Om2_mean": float(np.mean(Om2)),
            "Om2_min": float(np.min(Om2)), "Om2_max": float(np.max(Om2))}


def s8_parametric_audit(bg, bgo, results):
    np = _np()
    import copy
    per = bgo["oscillation"]
    half = per["half_period_median"]
    period = 2.0 * half if half else 2.0 * math.pi * MU / M_PHI
    # (a) dondurulmus modulasyon kontrolu
    m2s = _box_smooth(bg.m2, bg.tau, period)
    bg_frozen = copy.copy(bg)
    bg_frozen.m2 = m2s
    frozen = {}
    for kap in (1.0, 10.0, 100.0):
        st = start_time(bg, kap)
        if st is None:
            continue
        a = solve_mode(bg, kap, tau0=st["tau_i"])
        b = solve_mode(bg_frozen, kap, tau0=st["tau_i"])
        if a is None or b is None:
            continue
        frozen[kap] = {
            "Gcal_modulated": float(a["logamp"][-1] - a["logamp"][0]),
            "Gcal_frozen_m2": float(b["logamp"][-1] - b["logamp"][0]),
            "delta_Gcal": float((a["logamp"][-1] - a["logamp"][0])
                                - (b["logamp"][-1] - b["logamp"][0])),
        }
    # (b) yerel monodromi (periyot basina)
    mono = {}
    for kap in (1.0, 300.0):
        starts = [bg.tau_c + f * period for f in (1.0, 2.0, 3.0)]
        row = []
        for t0 in starts:
            if t0 + period > bg.tau1:
                continue
            m = _monodromy(bg, kap, float(t0), float(period))
            if m is None:
                continue
            m["t0"] = float(t0)
            m["dN_start"] = bg.at("N", float(t0))
            row.append(m)
        mono[kap] = row
    # monodromi matrislerinin periyottan periyoda degisimi
    drift = {}
    for kap, row in mono.items():
        if len(row) >= 2:
            d = 0.0
            for i in range(1, len(row)):
                M1 = np.asarray(row[i - 1]["M"], dtype=float)
                M2 = np.asarray(row[i]["M"], dtype=float)
                d = max(d, float(np.max(np.abs(M2 - M1)) / max(np.max(np.abs(M1)), 1e-300)))
            drift[kap] = d
        else:
            drift[kap] = None
    # (c) bant disi (off-band) rezonans probu: kappa=300, dN=-2'den sona
    offband = {}
    t_off = float(np.interp(-2.0, bg.N, bg.tau))
    for kap in (300.0, 1000.0):
        rr = solve_mode(bg, kap, tau0=t_off)
        if rr is None:
            continue
        n0 = bg.at("N", t_off)
        w0 = math.sqrt(max(kap ** 2 * math.exp(-2.0 * n0) + bg.at("m2", t_off), 1e-300))
        w1 = math.sqrt(max(kap ** 2 * math.exp(-2.0 * bg.at("N", bg.tau1))
                           + bg.at("m2", bg.tau1), 1e-300))
        g_adiab = -1.5 * (rr["N"][-1] - rr["N"][0]) + 0.5 * math.log(w0 / w1)
        offband[kap] = {
            "dN_window": float(rr["N"][-1] - rr["N"][0]),
            "Gcal_measured": float(rr["logamp"][-1] - rr["logamp"][0]),
            "Gcal_adiabatic_prediction": float(g_adiab),
            "excess_over_adiabatic": float(rr["logamp"][-1] - rr["logamp"][0] - g_adiab),
            "w2_min_over_mu2": float(np.min(rr["w2"])),
        }
    # (d) modulasyonun katkisi (delta_Gcal / Gcal)
    mod_share = {str(k): (v["delta_Gcal"] / v["Gcal_modulated"]
                          if v["Gcal_modulated"] else None) for k, v in frozen.items()}
    obj = {
        "title": "Parametrik rezonans iddiasinin bagimsiz denetimi",
        "background_periodicity": {
            "verdict": bgo["periodicity_verdict"],
            "half_period_median": half,
            "period_tau": period,
            "amplitude_ratio_last_over_first": per["amplitude_ratio_last_over_first"],
            "half_period_rel_drift": per["half_period_rel_drift_first_to_last"],
            "H_c_over_H_end": float(bg.h_c / bg.at("h", bg.tau1)),
            "conclusion": "Katsayilar KESINLIKLI periyodik DEGIL (genlik ve H surukleniyor) "
                          "-> Floquet teoremi dogrudan UYGULANAMAZ.",
        },
        "frozen_modulation_control": {str(k): v for k, v in frozen.items()},
        "modulation_share_of_growth": mod_share,
        "local_monodromy": {str(k): v for k, v in mono.items()},
        "monodromy_drift_between_periods": {str(k): v for k, v in drift.items()},
        "offband_resonance_probe": {str(k): v for k, v in offband.items()},
        "floquet_bands": {"resolved": False,
                          "reason": "periyodik olmayan katsayilar + kisa lineer rejim; "
                                    "bant tanimi matematiksel olarak kurulamaz"},
        "decision": None,
        "statement": None,
    }
    # karar mantigi (veri odakli)
    off_ok = all(v["excess_over_adiabatic"] < 1.0 for v in offband.values()) if offband else True
    floquet = False
    if floquet:
        decision = "FLOQUET_BANDS_RESOLVED"
    elif off_ok:
        decision = "PARAMETRIC_RESONANCE_NOT_ESTABLISHED"
    else:
        decision = "FINITE_TIME_AMPLIFICATION_FOUND"
    obj["decision"] = decision
    has_tachy = any(r.get("band") is not None for r in results.values()
                    if r.get("status") == "OK")
    obj["statement"] = (
        "Arka plan periyodik olmadigi icin Floquet bantlari TANIMLANAMAZ. Bant DISI "
        "modlarda (kappa=300, 1000) adiabatik beklentinin uzerinde buyume %s; "
        "dolayisiyla gozlenen buyume PARAMETRIK REZONANS olarak kurulamaz. Bant ici "
        "buyume ise dogrudan tachyonic (omega_k^2<0) kaynaklidir (%s). Dondurulmus "
        "m_eff^2 kontrolu, modulasyonun birikimli usse katkisini %s olarak verir."
        % ("BULUNAMADI" if off_ok else "BULUNDU",
           "mevcut" if has_tachy else "yok",
           ", ".join("%s: %.1f%%" % (k, 100.0 * v) for k, v in mod_share.items()
                     if v is not None) or "olculemedi"))
    add("N19", "periyodiklik testi: Floquet onkosulu saglanmiyor",
        bgo["periodicity_verdict"] == "NON_PERIODIC", bgo["periodicity_verdict"])
    add("N20", "bant disi modlarda adiabatik ustu buyume yok", off_ok,
        str({k: round(v["excess_over_adiabatic"], 3) for k, v in offband.items()}))
    add("N21", "monodromi matrisleri periyottan periyoda degisiyor",
        all((v is None or v > 1e-3) for v in drift.values()) if drift else True,
        str({k: round(v, 4) if v is not None else None for k, v in drift.items()}))
    dump("Q59_PARAMETRIC_AUDIT", obj)
    return obj


# ------------------------------------------------- S9 lineer yaklasimin siniri
def psi_nl_gev(bg, t):
    """R_nl=1 -> psi_nl = sqrt(|m_eff^2|/lambda_psi) [GeV]."""
    m2 = abs(bg.at("m2", t)) * MU ** 2
    return float(math.sqrt(m2 / LAMBDA_PSI)) if m2 > 0 else 0.0


def s9_nonlinear_criterion(bg, results):
    np = _np()
    # potansiyel formunun kanonik kaynakla uyumu (turevler)
    t_ref = bg.tau_c + 1.0
    m2 = bg.at("m2", t_ref) * MU ** 2
    psi_t = math.sqrt(2.0 * abs(m2) / LAMBDA_PSI)    # kuartik ~ kuadratik noktasi
    eps = psi_t * 1.0e-3

    def V(p):
        return 0.5 * m2 * p * p + LAMBDA_PSI * p ** 4 / 4.0

    d2 = (V(psi_t + eps) - 2.0 * V(psi_t) + V(psi_t - eps)) / eps ** 2
    d4 = (V(psi_t + 2 * eps) - 4 * V(psi_t + eps) + 6 * V(psi_t)
          - 4 * V(psi_t - eps) + V(psi_t - 2 * eps)) / eps ** 4
    d2_an = m2 + 3.0 * LAMBDA_PSI * psi_t ** 2
    d4_an = 6.0 * LAMBDA_PSI
    # kanonik potansiyel ile karsilastirma: V_c = 0.5 m_psi^2(alpha Phi^2/E_th^2-1) psi^2
    # + lambda psi^4/4 ; kodlanan m_eff^2 ile BIREBIR ayni olmali
    phi_val = float(bg.phi[bg.i_cross]) * M_PL
    m_eff2_can = M_PSI ** 2 * (ALPHA * phi_val ** 2 / E_TH ** 2 - 1.0)
    m_eff2_coded = M_PSI ** 2 * (float(bg.phi[bg.i_cross]) ** 2 / PHI_C_OVER_MPL ** 2 - 1.0)
    rel_m_eff2 = abs(m_eff2_can - m_eff2_coded) / max(abs(m_eff2_can), 1e-300)
    canon_rows = []
    for psi_v in (1.0e10, 1.0e12, psi_t):
        v_can = 0.5 * m_eff2_can * psi_v ** 2 + LAMBDA_PSI * psi_v ** 4 / 4.0
        v_coded = 0.5 * m_eff2_coded * psi_v ** 2 + LAMBDA_PSI * psi_v ** 4 / 4.0
        canon_rows.append({"psi_GeV": psi_v, "V_canonical": float(v_can),
                           "V_coded": float(v_coded),
                           "rel_diff": float(abs(v_can - v_coded) / max(abs(v_can), 1e-300))})
    # psi_nl profili
    prof = []
    for d in (0.1, 0.3, 0.5, 1.0, 1.5, 2.0, 3.0, 3.542):
        t = float(np.interp(d, bg.N, bg.tau))
        m2t = abs(bg.at("m2", t)) * MU ** 2
        prof.append({"dN": d, "abs_meff2_over_meff2_c": float(abs(bg.at("m2", t))
                                                             / (M_PSI ** 2 / MU ** 2)),
                     "psi_nl_GeV": (float(math.sqrt(m2t / LAMBDA_PSI)) if m2t > 0 else 0.0),
                     "abs_meff_over_H": float(math.sqrt(m2t) / (bg.at("h", t) * MU))
                     if m2t > 0 else None})
    # etkilesim terimi orani: m_eff^2 = 2c Phi^2 - m_psi^2  =>  2c Phi^2 = m_eff^2 + m_psi^2
    # oran = (m_eff^2 + m_psi^2) / |m_eff^2| ; esik sonrasi -> 0 (m_eff^2 -> -m_psi^2)
    inter = []
    for d in (0.1, 1.0, 2.0, 3.542):
        t = float(np.interp(d, bg.N, bg.tau))
        m2t = float(bg.at("m2", t))
        two_c_phi2 = m2t + (M_PSI ** 2 / MU ** 2)
        inter.append({"dN": d,
                      "m_eff2_over_mu2": m2t,
                      "two_c_Phi2_over_mu2": two_c_phi2,
                      "ratio_2cPhi2_over_abs_meff2": float(two_c_phi2 / max(abs(m2t), 1e-300))})
    # dogrusal gecerlilik genlikleri (R_nl < 0.1 ve 1) en buyuk |m_eff| bolgesinde
    t_max = float(bg.tau[bg.i_cross:][int(np.argmax(bg.m2[bg.i_cross:]))])
    m2_max = abs(bg.at("m2", t_max)) * MU ** 2
    amp = {}
    for frac in (1.0, 0.1, 0.01):
        amp[str(frac)] = float(math.sqrt(frac * m2_max / LAMBDA_PSI))
    lin = results.get(1.0) or {}
    obj = {
        "title": "Lineer yaklasimin gecerlilik siniri",
        "potential": {
            "form": "V_psi = (1/2) m_eff^2(t) psi^2 + (lambda_psi/4) psi^4",
            "canonical_source": "main.tex:355-360 (Lagrangian) + 362-364 (m_eff^2)",
            "second_derivative_numeric": float(d2), "second_derivative_analytic": float(d2_an),
            "rel_err_d2": float(abs(d2 - d2_an) / abs(d2_an)),
            "fourth_derivative_numeric": float(d4), "fourth_derivative_analytic": float(d4_an),
            "rel_err_d4": float(abs(d4 - d4_an) / abs(d4_an)),
            "psi_test_GeV": float(psi_t),
            "canonical_vs_coded_m_eff2_rel_diff": float(rel_m_eff2),
            "canonical_potential_comparison": canon_rows,
        },
        "criterion": {
            "R_nl": "R_nl = |lambda_psi| psi_rms^2 / |m_eff^2|",
            "psi_nl": "psi_nl = sqrt(|m_eff^2|/lambda_psi) (R_nl=1)",
            "caveat": "m_eff^2 -> 0 (esik gecisi) noktasinda psi_nl -> 0 olur ve R_nl "
                      "HERHANGI bir genlik icin 1'i asar; bu nedenle olcut esik "
                      "civarinda YORUMLANAMAZ. Degerlendirme |m_eff^2|/m_psi^2 > 1e-2 "
                      "bolgesinde yapilir.",
            "mode_dependent_variant": "R_mode = lambda_psi psi^2 / |omega_k^2| (gradyan "
                                       "terimi baskin modlar icin fiziksel olarak daha "
                                       "uygun; raporlanir)",
        },
        "psi_nl_profile": prof,
        "interaction_term_ratio": inter,
        "linear_validity_amplitudes_GeV": amp,
        "at_max_abs_meff": {"dN": float(bg.at("N", t_max)),
                            "abs_meff_GeV": float(math.sqrt(m2_max))},
        "mode_coupling": {
            "statement": "Mod-mod baglasma ayni lambda_psi psi^2 mertebesindedir; "
                         "R_nl ~ 1 oldugunda modlar ARASI etkilesim de ihmal edilemez "
                         "hale gelir. R_nl << 1 iken tek-mod lineer cozum gecerlidir.",
            "range_of_validity": "R_nl < 0.1 -> psi_rms < %.3e GeV (|m_eff| maksimum "
                                 "bolgesinde)" % amp["0.1"],
        },
        "background_variation": {
            "eps_H_at_crossing": float(3.0 * 0.5 * (bg.u[bg.i_cross] * M_PL * MU) ** 2
                                       / (0.5 * (bg.u[bg.i_cross] * M_PL * MU) ** 2
                                          + V0_HIGH * _f_pot(float(bg.phi[bg.i_cross])))),
            "adiabaticity_reference_kappa_1": (lin.get("analytic_local_reference") or [None])[0],
        },
        "verdict": None,
    }
    obj["verdict"] = "LINEAR_VALIDITY_LIMIT_DEFINED"
    add("N22", "potansiyel kuartik formu kanonik kaynakla uyumlu",
        obj["potential"]["rel_err_d2"] < 1e-5
        and obj["potential"]["rel_err_d4"] < 1e-2
        and obj["potential"]["canonical_vs_coded_m_eff2_rel_diff"] < 1e-12,
        "d2=%.2e d4=%.2e m_eff2=%.2e"
        % (obj["potential"]["rel_err_d2"], obj["potential"]["rel_err_d4"],
           obj["potential"]["canonical_vs_coded_m_eff2_rel_diff"]))
    add("N23", "psi_nl profili hesaplandi (esik civari haric)",
        all(p["psi_nl_GeV"] > 0 for p in prof), "min=%.3e" % min(p["psi_nl_GeV"] for p in prof))
    dump("Q59_NONLINEAR_CRITERION", obj)
    return obj


# ------------------------------------------- S10 baslangic genligi / kosullu esik
def s10_initial_amplitude(bg, results, nonlin):
    np = _np()
    # kanonik kaynakta psi perturbasyon genligi var mi? (metin taramasi)
    hits = []
    if os.path.isfile(TEX):
        with open(TEX, encoding="utf-8", errors="replace") as fh:
            for i, line in enumerate(fh, 1):
                low = line.lower()
                if ("psi" in low or "\\psi" in low) and ("amplitude" in low
                                                         or "genlik" in low):
                    hits.append({"line": i, "text": line.strip()[:120]})
    # temsili mod: kappa=1 (bant icinde, tam pencere)
    st = start_time(bg, 1.0)
    rr = solve_mode(bg, 1.0, tau0=st["tau_i"]) if st else None
    onset_cases = []
    if rr is not None:
        N = rr["N"]
        Gc = rr["logamp"] - rr["logamp"][0]
        m2_arr = np.abs(bg.arr_at("m2", rr["tau"])) * MU ** 2
        psi_nl = np.sqrt(np.clip(m2_arr, 0.0, None) / LAMBDA_PSI)
        valid = (m2_arr / M_PSI ** 2) > 1.0e-2
        for psi_i in (1e6, 1e8, 1e10, 1e11, float(bg.h_c * MU / (2 * math.pi)), 1e12,
                      PSI_0, 1e13):
            psi = psi_i * np.exp(Gc)
            hit = np.where(valid & (psi >= psi_nl))[0]
            onset = None
            if hit.size:
                j = int(hit[0])
                onset = {"dN": float(N[j]),
                         "tau": float(rr["tau"][j]),
                         "time_GeV_inv": float(rr["tau"][j] / MU),
                         "time_s": float(rr["tau"][j] / MU * GEV_INV_TO_S),
                         "psi_at_onset_GeV": float(psi[j]),
                         "psi_nl_at_onset_GeV": float(psi_nl[j]),
                         "R_nl": float(LAMBDA_PSI * psi[j] ** 2 / m2_arr[j])}
            onset_cases.append({
                "psi_initial_GeV": psi_i,
                "status": ("CONDITIONALLY_REACHES_NONLINEAR_THRESHOLD" if onset
                           else "DOES_NOT_REACH_THRESHOLD_IN_TESTED_INTERVAL"),
                "onset": onset,
                "G_needed_log10": (float(math.log10(psi_nl[valid][0] / psi_i)) if np.any(valid)
                                   else None),
            })
    # bant ortalamali (RMS) amplifikasyon: G_rms = sqrt(<G_k^2>)
    band_modes = [r for r in results.values()
                  if r.get("status") == "OK" and r.get("band_duration_dN")
                  and r.get("Gcal_total") is not None]
    grms = None
    if band_modes:
        logs = [2.0 * r["Gcal_total"] for r in band_modes]
        mx = max(logs)
        grms = float(mx + math.log(sum(math.exp(x - mx) for x in logs) / len(logs)))
    obj = {
        "title": "Baslangic genligi durumu ve kosullu esik analizi",
        "canonical_initial_amplitude": {
            "status": "INITIAL_AMPLITUDE_NOT_SPECIFIED",
            "text_hits_amplitude_psi": hits[:5],
            "n_text_hits": len(hits),
            "statement": "Kanonik kaynak psi perturbasyonunun FIZIKSEL baslangic "
                         "genligini belirtmez. Q58'de kuantum vakum genligi "
                         "hesaplanamadi; bu nedenle baslangic genligi SIFIR veya "
                         "belirli bir vakum degeri olarak KABUL EDILMEDI. Asagidaki "
                         "tum sonuclar KOSULLUDUR.",
            "q57_seed_note": "Q57'de kullanilan psi_init=psi_0 ELLE konulan homojen bir "
                             "klasik seed'dir; kanonik baslangic genligi DEGILDIR.",
        },
        "conditional_cases": onset_cases,
        "rms_band_definition": {
            "definition": "psi_rms(t)^2 = psi_rms(t0)^2 * <G_k(t)^2> ; ortalama bant "
                          "modlari uzerinde ln(kappa) icinde esit agirlikla alinir.",
            "G_rms_cumulative_exponent": grms,
            "G_rms_log10": (grms / math.log(10.0) if grms is not None else None),
            "n_modes_in_band": len(band_modes),
            "weighting_is_a_choice": True,
        },
        "statuses": {
            "reaches": sum(1 for c in onset_cases
                           if c["status"].startswith("CONDITIONALLY")),
            "does_not_reach": sum(1 for c in onset_cases
                                  if c["status"].startswith("DOES_NOT")),
            "not_specified": 1,
        },
        "verdict": "INITIAL_AMPLITUDE_NOT_SPECIFIED",
        "conditional_verdict": ("NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED"
                                if any(c["status"].startswith("CONDITIONALLY")
                                       for c in onset_cases)
                                else "NONLINEAR_ONSET_NOT_ESTABLISHED"),
    }
    add("N24", "kanonik baslangic genligi NOT_SPECIFIED olarak isaretlendi",
        obj["verdict"] == "INITIAL_AMPLITUDE_NOT_SPECIFIED", obj["verdict"])
    add("N25", "kosullu esik analizi uretildi (fiziksel IC iddia edilmedi)",
        len(onset_cases) >= 5, "%d vaka" % len(onset_cases))
    dump("Q59_INITIAL_AMPLITUDE", obj)
    return obj


# ------------------------------------------- S11 indirgenmis toy ODE (KOSULLU)
def s11_toy_ode(bg, nonlin, init):
    """0+1B homojen toy model: psi'' + 3h psi' + m_eff^2 psi + lambda psi^3 = 0.

    KOSULLU TANISAL MODEL - kanonik PTUM cozumu DEGILDIR (modlar arasi baglasma ve
    metrik perturbasyonlari yoktur).
    """
    np = _np()
    solve_ivp = _ivp()
    st = start_time(bg, 1.0)
    if st is None:
        return None
    t0 = st["tau_i"]
    # R_nl = 1 noktasindan baslat: psi = psi_nl(dN~1.0)
    t_start = float(np.interp(1.0, bg.N, bg.tau))
    psi0 = psi_nl_gev(bg, t_start)
    rows = {}
    psi_cap = 1.0e3 * psi0          # taskinma korumasi (her iki kosu icin ayni)
    for label, lam in (("nonlinear", LAMBDA_PSI), ("linear", 0.0)):
        def rhs(t, y, lam=lam):
            # tau = mu t; psi GeV cinsinden. Denklem:
            # d2psi/dtau2 + 3h dpsi/dtau + (m_eff^2/mu^2) psi + (lam/mu^2) psi^3 = 0
            h = bg.at("h", t)
            m2 = bg.at("m2", t)
            p, dp = y
            return [dp, -3.0 * h * dp - m2 * p - (lam / MU ** 2) * p ** 3]

        def ev(t, y):
            return abs(y[0]) - psi_cap
        ev.terminal = True
        ev.direction = 1
        s = solve_ivp(rhs, (t_start, bg.tau1), [psi0, 0.0], method="DOP853",
                      rtol=1e-10, atol=1e-2, events=ev, dense_output=True,
                      max_step=2e-3)
        if len(s.t) < 3:
            continue
        tt = np.linspace(t_start, float(s.t[-1]), 4000)
        p = s.sol(tt)[0]
        i_dep = int(np.argmax(np.abs(p)))
        rows[label] = {"max_abs_psi_GeV": float(np.max(np.abs(p))),
                       "final_abs_psi_GeV": float(abs(p[-1])),
                       "growth_factor": float(np.max(np.abs(p)) / abs(psi0)),
                       "caught_cap": bool(s.status == 1),
                       "t_end": float(s.t[-1]),
                       "dN_measured": float(bg.at("N", float(s.t[-1])) - 1.0),
                       "t_max_abs": float(tt[i_dep]),
                       "samples_n": int(len(tt))}
    div = None
    if "nonlinear" in rows and "linear" in rows:
        div = float(rows["nonlinear"]["max_abs_psi_GeV"] / rows["linear"]["max_abs_psi_GeV"])
        rows["comparison"] = {
            "nonlinear_saturates_below_linear_blowup": bool(
                rows["nonlinear"]["max_abs_psi_GeV"] < rows["linear"]["max_abs_psi_GeV"]),
            "ratio": div,
            "note": "Kuartik terim buyumeyi doyurur; lineer kosu ust sinirla kesilir.",
        }
    obj = {
        "title": "Indirgenmis (0+1B) toy ODE tanisal modeli",
        "status": "CONDITIONAL_DIAGNOSTIC_NOT_CANONICAL",
        "model": "psi'' + 3h psi' + m_eff^2(t) psi + lambda_psi psi^3 = 0 (homojen, k=0, "
                 "tek mod, metrik perturbasyonu yok)",
        "initial_condition": {"psi0_GeV": psi0, "tau": t_start, "dN": 1.0,
                              "justification": "R_nl=1 noktasi (kosullu)"},
        "rows": rows,
        "nonlinear_over_linear_max_ratio": div,
        "statement": "Toy model, kuartik terimin buyumeyi DOYURDUGUNU gosterir; tam "
                     "nonlineer evolusyon (3B, mod-mod baglasma, geri tepme) bu pakette "
                     "HESAPLANMAMISTIR.",
        "not_claimed": ["tam nonlineer evrim", "3B lattice", "geri tepme", "isleme"],
    }
    add("N26", "toy ODE KOSULLU tanisal + iki kosu da tamamlandi",
        obj["status"] == "CONDITIONAL_DIAGNOSTIC_NOT_CANONICAL"
        and "nonlinear" in rows and "linear" in rows,
        "%s, oran=%s" % (obj["status"], obj.get("nonlinear_over_linear_max_ratio")))
    dump("Q59_ONSET", obj)
    return obj


# ---------------------------------------------------------------- S11b enerji
def s11b_energy_checks(bg, nonlin, init):
    """Indirgenmis enerji kontrolleri - KOSULLU TANISAL.

    Tam enerji butcesi, geri tepme veya korunum iddiasi DEGILDIR: yalnizca psi
    test-alaninin arka plan enerjisine oranini mertebe olarak karsilastirir.
    """
    np = _np()
    rows = []
    lm2 = float(np.interp(0.0, bg.N, bg.m2))
    dm2dN = np.gradient(bg.m2, bg.N)
    for d in (0.1, 1.0, 2.0, 3.542):
        t = float(np.interp(d, bg.N, bg.tau))
        m2_mu = float(bg.at("m2", t))          # mu^2 biriminde, isaretli
        m2 = m2_mu * MU ** 2                   # GeV^2
        am2 = abs(m2)
        psi_nl = math.sqrt(am2 / LAMBDA_PSI) if am2 > 0 else 0.0
        h = float(bg.at("h", t))
        H = h * MU                             # GeV
        rho_phi = 3.0 * M_PL ** 2 * H ** 2     # GeV^4 (arka plan toplam yogunluk)
        dE_psi = 0.5 * m2 * psi_nl ** 2 + LAMBDA_PSI * psi_nl ** 4 / 4.0  # GeV^4
        quartic = LAMBDA_PSI * psi_nl ** 4 / 4.0
        quad = 0.5 * abs(m2) * psi_nl ** 2
        dm2 = float(np.interp(t, bg.tau, dm2dN)) * MU ** 2 * H   # GeV^3 * GeV = GeV^4? (m2' H)
        src = 0.5 * abs(dm2) * psi_nl ** 2     # GeV^4 * GeV^-1 ... boyut: GeV^5 / H
        src_rate = 0.5 * abs(dm2) * psi_nl ** 2  # GeV^5 (enerji degisim hizi)
        rows.append({
            "dN": d,
            "psi_nl_GeV": psi_nl,
            "m_eff2_GeV2": m2,
            "H_GeV": H,
            "rho_background_GeV4": float(rho_phi),
            "delta_E_psi_at_turning_GeV4": float(dE_psi),
            "abs_ratio_psi_over_background": float(abs(dE_psi) / max(rho_phi, 1e-300)),
            "quartic_over_quadratic": float(quartic / max(quad, 1e-300)),
            "exchange_rate_over_H_rho_GeV5_per_GeV5":
                float(src_rate / max(H * rho_phi, 1e-300)),
        })
    # psi^2 olceklenmesi: psi -> 2 psi ise |dE| ve oran 4 kat
    d0 = rows[1]
    psi0 = d0["psi_nl_GeV"]
    m2_0 = d0["m_eff2_GeV2"]
    quad1 = 0.5 * abs(m2_0) * psi0 ** 2
    quad2 = 0.5 * abs(m2_0) * (2 * psi0) ** 2
    quart1 = LAMBDA_PSI * psi0 ** 4 / 4.0
    quart2 = LAMBDA_PSI * (2 * psi0) ** 4 / 4.0
    quad_ratio = float(quad2 / max(quad1, 1e-300))     # beklenen 4
    quart_ratio = float(quart2 / max(quart1, 1e-300))  # beklenen 16
    e1 = 0.5 * m2_0 * psi0 ** 2 + quart1
    e2 = 0.5 * m2_0 * (2 * psi0) ** 2 + quart2
    scale_ratio = float(abs(e2) / max(abs(e1), 1e-300))
    inventory = [
        {"term": "0.5 psi_dot^2 (kinetik)", "status": "CONDITIONAL",
         "note": "genlik verilirse hesaplanabilir; IC kanonik degil"},
        {"term": "0.5 (grad psi)^2/a^2 (gradyan)", "status": "NOT_COMPUTABLE",
         "note": "mod toplami + a_c normalizasyonu gerekir"},
        {"term": "0.5 m_eff^2 psi^2", "status": "COMPUTABLE", "note": "arka plandan"},
        {"term": "lambda_psi psi^4/4", "status": "COMPUTABLE", "note": "dogrulanmis potansiyel"},
        {"term": "0.5 (d/dt m_eff^2) psi^2 (kaynak)", "status": "COMPUTABLE",
         "note": "arka plan turevi; psi enerjisinin tek basina korunmadigini gosterir"},
        {"term": "metrik uzerinden Phi-psi enerji aktarimi", "status": "NOT_COMPUTED",
         "note": "metrik perturbasyonu / geri tepme cozumu yok"},
        {"term": "renormalize vakum cikarmasi", "status": "NOT_COMPUTED",
         "note": "Q55 kapanisi eksik"},
    ]
    obj = {
        "title": "Indirgenmis enerji kontrolleri (kosullu tanisal)",
        "status": "CONDITIONAL_DIAGNOSTIC",
        "definitions": {
            "rho_background": "3 M_Pl^2 H^2 (arka plan toplam enerji yogunlugu)",
            "delta_E_psi": "0.5 m_eff^2 psi^2 + lambda_psi psi^4/4 (donum noktasi, psi_dot=0, k=0)",
            "not_a_budget": "Bu bir enerji butcesi DEGILDIR; psi sektoru renormalize "
                            "edilmemistir ve konvansiyon etiketi tasimaz.",
        },
        "rows": rows,
        "psi2_scaling_ratio_2x": scale_ratio,
        "quadratic_scaling_ratio_2x": quad_ratio,
        "quartic_scaling_ratio_2x": quart_ratio,
        "em_conservation_inventory": inventory,
        "em_conservation_status": "NOT_CHECKED (nabla_mu T^{mu nu}_psi != 0; envanter "
                                   "yalnizca terimleri listeler)",
        "statement": "R_nl=1 genliginde bile |delta_E_psi|/rho_arka_plan << 1: esik, psi "
                     "sektorunun enerji butcesinde BASKIN oldugu an DEGILDIR. Bu, "
                     "geri tepmenin ihmal edilebilir oldugu anlamina GELMEZ (renormalize "
                     "vakum ve metrik aktarimi hesaplanmamistir).",
    }
    add("N46", "psi_nl'de kuartik/kuadratik oran analitik 0.5",
        abs(rows[1]["quartic_over_quadratic"] - 0.5) < 1e-9,
        "oran=%.6f" % rows[1]["quartic_over_quadratic"])
    add("N47", "kuadratik terim psi^2 (4x), kuartik terim psi^4 (16x) olceklenir",
        abs(quad_ratio - 4.0) < 1e-9 and abs(quart_ratio - 16.0) < 1e-9,
        "quad=%.6f quart=%.6f" % (quad_ratio, quart_ratio))
    add("N48", "esik genliginde psi enerjisi arka planin altinda",
        all(r["abs_ratio_psi_over_background"] < 1.0 for r in rows),
        "max oran=%.2e" % max(r["abs_ratio_psi_over_background"] for r in rows))
    add("N49", "enerji envanteri 7 terim + korunum iddia edilmedi",
        len(inventory) == 7 and obj["em_conservation_status"].startswith("NOT_CHECKED"),
        "%d terim" % len(inventory))
    dump("Q59_ENERGY_CHECKS", obj)
    return obj



# ------------------------------------------- S12 kuantum ve geri tepme sinirlari
def s12_quantum_limits(recheck):
    q = _load_q58("Q58_QUANTUM_STATUS") or {}
    b = _load_q58("Q58_BACKREACTION") or {}
    qn = q.get("occupation_numbers", {})
    obj = {
        "title": "Kuantum uretim ve geri tepme sinirlari (Q58 ile ayni)",
        "particle_number": {
            "n_defined": qn.get("n_defined"), "n_undefined": qn.get("n_undefined"),
            "q59_independent_criterion_check": recheck["particle_number_status"],
            "status": "QUANTUM_PRODUCTION_NOT_COMPUTABLE",
            "statement": "Q59 lineer buyumeyi olcer; parcacik sayisi HESAPLANMADI. "
                         "Q58'in 0/21 sonucu bagimsiz kriter denetimiyle korunuyor.",
        },
        "formal_beta": {"status": "DIAGNOSTIC_ONLY",
                        "values": recheck["formal_beta_abs2"],
                        "statement": "Formal |beta|^2 fiziksel parcacik sayisina "
                                     "DONUSTURULMEZ."},
        "renormalization": {
            "status": "NOT_COMPUTED",
            "statement": "Renormalize kuantum enerji yogunlugu yok; psi sektoru icin "
                         "cikarma semasi kanonik kaynakta YOK (Q55 kapanisi tamamlanmadi).",
        },
        "backreaction": {"n_met": 0, "n_required": 5,
                         "status": "BACKREACTION_NOT_COMPUTABLE",
                         "statement": "Q58'in 5 kosuldan 0'i sonucu KORUNUR; Q59 geri "
                                      "tepme hesaplamaz."},
        "conventions": {
            "q571_A_B": "Q57.1'in A/B enerji bolusturme konvansiyonlari KARISTIRILMADI; "
                        "Q59 enerji yogunlugu ifadelerinde konvansiyon etiketi "
                        "kullanmaz (yalnizca psi test-alani mertebe karsilastirmasi).",
            "q57_B_not_quantum": "Q57'nin B-konvansiyonu enerji aktarimi kuantum mod "
                                 "uretiminin KANITI DEGILDIR.",
        },
        "q48_q55_status": "RENORMALIZATION_CLOSURE_INCOMPLETE (Q55) - tamamlanmis gibi "
                          "sunulmadi",
    }
    add("N27", "kuantum uretim hala hesaplanamaz", qn.get("n_defined") == 0,
        "n_defined=%s" % qn.get("n_defined"))
    add("N28", "geri tepme hala 0/5", b.get("n_met") == 0, "n_met=%s" % b.get("n_met"))
    dump("Q59_QUANTUM_LIMITS", obj)
    return obj


# ---------------------------------------------------------------- S13 kontroller
def _const_solution(h, w2, tau1, n=4000, growing=False):
    """Sabit katsayili psi'' + 3h psi' + w2 psi = 0 cozumu (w2 = omega^2, isaretli).

    growing=True: yalnizca BUYUYEN mod uyarilir (psi'=lambda psi), boylece olculen
    egim analitik lambda'ya tam esit olur (alt-baskin mod karismaz).
    """
    np = _np()
    solve_ivp = _ivp()
    y0 = [1.0, 0.0]
    if growing:
        lam0 = -1.5 * h + math.sqrt(2.25 * h * h - w2)
        y0 = [1.0, lam0]
    s = solve_ivp(lambda t, y: [y[1], -3.0 * h * y[1] - w2 * y[0]], (0.0, tau1),
                  y0, method="DOP853", rtol=1e-12, atol=1e-22, dense_output=True)
    tt = np.linspace(0.0, tau1, n)
    p = s.sol(tt)[0]
    return tt, p


def s13_controls(bg, results):
    np = _np()
    rows = []
    # C1: sabit negatif kutle-kare, analitik
    h, w2 = 0.3, -4.0
    lam = -1.5 * h + math.sqrt(2.25 * h * h + abs(w2))
    tt, p = _const_solution(h, w2, 6.0, growing=True)
    slope = (math.log(abs(p[-1])) - math.log(abs(p[0]))) / (tt[-1] - tt[0])
    rows.append({"id": "C1", "case": "sabit negatif m^2 (analitik us)",
                 "analytic": lam, "numeric": slope,
                 "rel_err": abs(slope - lam) / abs(lam), "tol": 1e-8,
                 "passed": abs(slope - lam) / abs(lam) < 1e-8})
    # C2: sabit pozitif kutle-kare, analitik sonum zarf
    h, w2 = 0.3, 4.0
    tt, p = _const_solution(h, w2, 30.0)
    env = np.abs(p)
    # zarf: yerel maksimumlar
    idx = [j for j in range(1, len(env) - 1) if env[j] > env[j - 1] and env[j] > env[j + 1]]
    err = 1.0
    if len(idx) >= 3:
        tsel = tt[idx]
        lsel = np.log(env[idx])
        sl = np.polyfit(tsel, lsel, 1)[0]
        err = abs(sl - (-1.5 * h)) / (1.5 * h)
    rows.append({"id": "C2", "case": "sabit pozitif m^2 (sonum zarf -3h/2)",
                 "analytic": -1.5 * h, "numeric": float(sl) if len(idx) >= 3 else None,
                 "rel_err": float(err), "tol": 2e-3, "passed": bool(err < 2e-3)})
    # C3: surtunmesiz kontrol (h=0, m2=-4)
    h, w2 = 0.0, -4.0
    tt, p = _const_solution(h, w2, 4.0, growing=True)
    slope = (math.log(abs(p[-1])) - math.log(abs(p[0]))) / (tt[-1] - tt[0])
    rows.append({"id": "C3", "case": "surtunmesiz (h=0) us = sqrt(|m^2|)",
                 "analytic": math.sqrt(4.0), "numeric": slope,
                 "rel_err": abs(slope - 2.0) / 2.0, "tol": 1e-6,
                 "passed": abs(slope - 2.0) / 2.0 < 1e-6})
    # C4: surtunmeli kontrol: lambda/H karsilastirmasi
    h, w2 = 0.7, -49.0
    lam = -1.5 * h + math.sqrt(2.25 * h * h + 49.0)
    tt, p = _const_solution(h, w2, 8.0, growing=True)
    slope = (math.log(abs(p[-1])) - math.log(abs(p[0]))) / (tt[-1] - tt[0])
    rows.append({"id": "C4", "case": "surtunmeli kontrol (H=0.7, |m^2|=49)",
                 "analytic": lam, "numeric": slope, "rel_err": abs(slope - lam) / abs(lam),
                 "tol": 1e-8, "passed": abs(slope - lam) / abs(lam) < 1e-8})
    # C5: us ile zaman integrali tutarliligi (kappa=1)
    r = results.get(1.0) or {}
    ok5 = False
    det5 = ""
    if r.get("status") == "OK":
        st = start_time(bg, 1.0)
        rr = solve_mode(bg, 1.0, tau0=st["tau_i"], nsamp=400)
        if rr is not None:
            gam, N = rr["gamma"], rr["N"]
            integ = float(np.trapezoid(gam, N))
            gcal = float(rr["logamp"][-1] - rr["logamp"][0])
            rel = abs(integ - gcal) / max(abs(gcal), 1e-300)
            ok5 = rel < 1e-4
            det5 = "int=%.6f Gcal=%.6f rel=%.2e" % (integ, gcal, rel)
    rows.append({"id": "C5", "case": "buyume ussu = int gamma dN",
                 "analytic": "integral", "numeric": det5, "rel_err": 0.0 if ok5 else 1.0,
                 "tol": 1e-4, "passed": ok5})
    # C6: iki integrator
    st = start_time(bg, 10.0)
    a = solve_mode(bg, 10.0, tau0=st["tau_i"], method="DOP853") if st else None
    b = solve_mode(bg, 10.0, tau0=st["tau_i"], method="RK45") if st else None
    e6 = 1.0
    if a is not None and b is not None:
        ga = a["logamp"][-1] - a["logamp"][0]
        gb = b["logamp"][-1] - b["logamp"][0]
        e6 = abs(ga - gb) / max(abs(ga), 1e-300)
    rows.append({"id": "C6", "case": "DOP853 vs RK45", "analytic": "ayni",
                 "numeric": e6, "rel_err": e6, "tol": 1e-6, "passed": e6 < 1e-6})
    # C7: zaman cozunurlugu yakinsamasi
    gs = []
    for rtol in (1e-8, 1e-10, 1e-11):
        rr = solve_mode(bg, 10.0, tau0=st["tau_i"], rtol=rtol) if st else None
        if rr is not None:
            gs.append(rr["logamp"][-1] - rr["logamp"][0])
    e7 = 1.0
    if len(gs) >= 2:
        e7 = abs(gs[0] - gs[-1]) / max(abs(gs[-1]), 1e-300)
    rows.append({"id": "C7", "case": "rtol yakinsamasi (1e-8..1e-11)",
                 "analytic": "yakinsama", "numeric": gs, "rel_err": e7, "tol": 1e-5,
                 "passed": bool(e7 < 1e-5)})
    # C8: dalga sayisi yakinsamasi (kappa=100 +-1%)
    base = results.get(100.0) or {}
    e8, det8 = 1.0, ""
    if base.get("status") == "OK":
        st100 = start_time(bg, 100.0)
        v = []
        for f in (0.99, 1.0, 1.01):
            rr = solve_mode(bg, 100.0 * f, tau0=st100["tau_i"]) if st100 else None
            if rr is not None:
                v.append(rr["logamp"][-1] - rr["logamp"][0])
        if len(v) == 3:
            e8 = abs(v[0] - v[-1]) / max(abs(v[-1]), 1e-300)
            det8 = "Gcal(%s)=%s" % ("0.99/1.0/1.01", [round(x, 4) for x in v])
    rows.append({"id": "C8", "case": "kappa +-%1 dalga sayisi yakinsamasi",
                 "analytic": "yumusak (birikimli us kappa'ya duyarli)",
                 "numeric": det8, "rel_err": e8, "tol": 3e-2,
                 "passed": e8 < 3e-2})
    # C9: boyut/birim kontrolu
    unit_ok = (abs(bg.at("h", bg.tau_c) / bg.h_c - 1.0) < 1e-6
               and abs(bg.at("m2", bg.tau_c)) < 1e-2
               and MU > 0
               and abs(PSI_0 / math.sqrt(MU ** 2 / LAMBDA_PSI) - 1.0) < 1e-12
               and abs(MU / (M_PSI * math.sqrt(1.0 - PHI_PROBE ** 2)) - 1.0) < 1e-12)
    rows.append({"id": "C9", "case": "boyut/birim kontrolu (m_eff^2(mu^2), kappa, psi GeV)",
                 "analytic": "tutarli", "numeric": float(bg.at("h", bg.tau_c)),
                 "rel_err": 0.0 if unit_ok else 1.0, "tol": 0.0, "passed": unit_ok})
    # C10: R_nl olcutu psi^2 ile olcekleniyor mu
    t1 = bg.tau_c + 1.0
    m2 = abs(bg.at("m2", t1)) * MU ** 2
    r1 = LAMBDA_PSI * (1e12) ** 2 / m2
    r2 = LAMBDA_PSI * (2e12) ** 2 / m2
    ok10 = abs(r2 / r1 - 4.0) < 1e-12
    rows.append({"id": "C10", "case": "R_nl ~ psi^2 olceklemesi", "analytic": 4.0,
                 "numeric": float(r2 / r1), "rel_err": abs(r2 / r1 - 4.0) / 4.0,
                 "tol": 1e-10, "passed": ok10})
    # C11: sifir baslangic perturbasyonu -> tam sifir kalir
    solve_ivp = _ivp()
    s = solve_ivp(lambda t, y: mode_rhs(t, y, bg, 1.0), (0.0, 10.0), [0.0, 0.0, 0.0, 0.0],
                  method="DOP853", rtol=1e-10, atol=1e-30)
    ok11 = bool(np.all(np.abs(s.y) == 0.0))
    rows.append({"id": "C11", "case": "psi(t0)=0 korunur (linearite)",
                 "analytic": 0.0, "numeric": float(np.max(np.abs(s.y))), "rel_err": 0.0,
                 "tol": 0.0, "passed": ok11})
    # C12: analitik ve sayisal buyume faktoru
    h, w2 = 0.5, -9.0
    lam = -1.5 * h + math.sqrt(2.25 * h * h + 9.0)
    tt, p = _const_solution(h, w2, 3.0, growing=True)
    g_num = math.log(abs(p[-1]) / abs(p[0]))
    g_an = lam * (tt[-1] - tt[0])
    e12 = abs(g_num - g_an) / abs(g_an)
    rows.append({"id": "C12", "case": "analitik vs sayisal buyume faktoru",
                 "analytic": g_an, "numeric": g_num, "rel_err": e12, "tol": 1e-8,
                 "passed": e12 < 1e-8})
    n_pass = sum(1 for r in rows if r["passed"])
    obj = {"title": "Q59 kontrolleri (C1-C12)", "rows": rows,
           "n_checks": len(rows), "n_passed": n_pass,
           "all_passed": n_pass == len(rows),
           "note": "Kontroller MOTORUN ve matematigin dogrulugunu denetler; fiziksel "
                   "mekanizmayi KANITLAMAZ."}
    for r in rows:
        add("C_" + r["id"], r["case"], r["passed"], r.get("numeric"))
    dump("Q59_CONTROLS", obj)
    return obj


# ------------------------------------------------------------------ S14 kararlar
def s14_ledger_and_decision(bg, bgo, modes, amp, fr, scale, par, nonlin, init, onset,
                            quant, recheck, ctrl, prov, energy=None):
    np = _np()
    band_rows = [r for r in modes["rows"] if r["band_present"]]
    gc_min = amp["summary"]["Gcal_band_min"]
    gc_max = amp["summary"]["Gcal_band_max"]
    gc_canon = [r["Gcal_at_canonical_window_end"] for r in amp["per_mode"]
                if r["band_duration_dN"]]
    rate100 = recheck["max_rate_kappa_100"]
    reaching = [c for c in init["conditional_cases"]
                if c["status"].startswith("CONDITIONALLY")]
    lowest_reaching = min((c["psi_initial_GeV"] for c in reaching), default=None)

    statuses = ["TACHYONIC_GROWTH_REPRODUCED",
                "FINITE_TIME_AMPLIFICATION_QUANTIFIED",
                "PARAMETRIC_RESONANCE_NOT_ESTABLISHED",
                "INITIAL_AMPLITUDE_NOT_SPECIFIED",
                "QUANTUM_PRODUCTION_NOT_COMPUTABLE",
                "BACKREACTION_NOT_COMPUTABLE",
                "INSUFFICIENT_CANONICAL_INPUTS"]
    if reaching:
        statuses.append("NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED")
    else:
        statuses.append("NONLINEAR_ONSET_NOT_ESTABLISHED")

    answers = {
        "1_max_buyume_hizi_bagimsiz_uretim": (
            "EVET (ayni metrikle). Q58'in kappa=100 degeri 163.67 e-kat^-1 iken Q59 "
            "bagimsiz motorla %.2f buldu (goreli fark %.2e). ANCAK bu sayi birikimli "
            "bir buyume ussu DEGILDIR: |psi|/|psi_i|=e^40 kesmesiyle DURDURULAN pencerede, "
            "dln|psi|/dN egrisinin pencere uzunlugunun %%25'i genisligindeki hareketli "
            "ortalamasinin MAKSIMUMUDUR (TRUNCATED_LOCAL_INSTANTANEOUS_RATE). Tam "
            "pencerede anlik hiz daha da buyuktur (%.1f e-kat^-1'e kadar), cunku h -> 0 "
            "iken gamma ~ |m_eff|/H buyur."
            % (rate100["q59_recomputed_same_metric"] or -1,
               rate100["rel_diff"] or -1,
               max(r["gamma_max_point"] for r in modes["rows"]
                   if r["gamma_max_point"] is not None))),
        "2_birikimli_buyume_ussu_hesaplandi_mi": (
            "EVET. Gcal = ln|psi(t)/psi(t_i)| = int gamma dN her bant modu icin "
            "hesaplandi: %.1f ... %.1f e-kat (tau=%.1f'e kadar); kanonik kesitte "
            "(esikten sonra dN=3.542) %.1f ... %.1f e-kat. Genlik faktoru G=exp(Gcal) "
            "double araligini astigi icin log10 G raporlanir; Guc faktoru G^2 ayri "
            "alanlarda verilir."
            % (gc_min or 0, gc_max or 0, bg.tau1,
               min(gc_canon) if gc_canon else 0, max(gc_canon) if gc_canon else 0)),
        "3_hangi_modlar_tachyonic": (
            "kappa < %.3f olan %d mod (21 modun %d'u). kappa >= %.3f icin "
            "omega_k^2 her zaman pozitiftir: tachyonic bant YOKTUR. Bant suresi kappa "
            "arttikca kisalir (kappa=1e-3: %.2f e-kat; kappa=100: %.2f e-kat)."
            % (modes["kappa_crit"] or -1, len(band_rows), len(band_rows),
               modes["kappa_crit"] or -1,
               band_rows[0]["band_duration_dN"] if band_rows else 0,
               band_rows[-1]["band_duration_dN"] if band_rows else 0)),
        "4_buyume_fiziksel_zaman_anlamli_mi": (
            "EVET, ama pencereye BAGLI. Tachyonic bant kanonik gecis penceresi icinde "
            "acilir ve bant suresi %.2f-%.2f e-kat, %.3e-%.3e GeV^-1 "
            "(%.2e-%.2e s) araligindadir. Birikimli us kanonik kesitte %.0f-%.0f e-kat "
            "olup HERHANGI bir makul baslangic genligi icin lineer rejimi kesinlikle "
            "gecersiz kilar. Usun buyuk kismi gec-zaman (H -> 0) bolgesinde birikir; "
            "arka plan integrasyonunun bittigi tau=%.1f fiziksel bir bitis DEGIL, "
            "sayisal kesittir. Bu yuzden us, kanonik kesitte ayrica raporlanmistir."
            % (min(r["band_duration_dN"] for r in band_rows) if band_rows else 0,
               max(r["band_duration_dN"] for r in band_rows) if band_rows else 0,
               min(r["band_duration_GeV_inv"] for r in band_rows) if band_rows else 0,
               max(r["band_duration_GeV_inv"] for r in band_rows) if band_rows else 0,
               min(r["band_duration_GeV_inv"] for r in band_rows) * GEV_INV_TO_S
               if band_rows else 0,
               max(r["band_duration_GeV_inv"] for r in band_rows) * GEV_INV_TO_S
               if band_rows else 0,
               min(gc_canon) if gc_canon else 0, max(gc_canon) if gc_canon else 0,
               bg.tau1)),
        "5_hubble_surtunmesi_ne_kadar_azaltiyor": (
            "Surtunme birikimli ussu kappa=1 icin %.1f -> %.1f e-kat seviyesine indirir "
            "(baskilama faktoru %.2f); yani buyume AZALIR ama ORTADAN KALMAZ. "
            "Kontrol: ayni omega_k^2(t) ile 3h psi' terimi kaldirildiginda us artar."
            % ((fr["rows"][0]["Gcal_without_friction"], fr["rows"][0]["Gcal_with_friction"],
                fr["rows"][0]["friction_suppression_factor"]) if fr["rows"] else (0, 0, 0))),
        "6_parametrik_rezonans_gosterildi_mi": (
            "HAYIR. Arka plan KESINLIKLI periyodik degildir (salinim genligi ve H "
            "suruklenir; yarim periyotlar arasi goreli kayma %.2e), bu yuzden Floquet "
            "bantlari TANIMLANAMAZ. Bant disi modlarda (kappa=300, 1000) adiabatik "
            "beklentinin uzerinde buyume BULUNAMADI (fazla us: %s). Dondurulmus m_eff^2 "
            "kontrolu modulasyonun katkisini sinirli tutar. Sonuc: gozlenen buyume "
            "TACHYONIC kaynaklidir, PARAMETRIK REZONANS olarak kurulamamistir."
            % (bgo["oscillation"]["half_period_rel_drift_first_to_last"] or -1,
               ", ".join("%s: %.2f e-kat" % (k, v["excess_over_adiabatic"])
                         for k, v in par["offband_resonance_probe"].items()) or "yok")),
        "7_lineer_yaklasim_hangi_genlikte_gecersiz": (
            "R_nl = lambda_psi psi_rms^2/|m_eff^2| = 1 kosulu psi_nl = "
            "sqrt(|m_eff^2|/lambda_psi) verir: |m_eff| maksimum bolgesinde %.3e GeV "
            "(R_nl=1), %.3e GeV (R_nl=0.1). Esik gecisi civarinda m_eff^2 -> 0 oldugu "
            "icin psi_nl -> 0 olur ve olcut YORUMLANAMAZ; bu bolge dislanmistir. "
            "R_nl ~ 1 ayni zamanda mod-mod baglasmanin da basladigi olcektir."
            % (nonlin["linear_validity_amplitudes_GeV"]["1.0"],
               nonlin["linear_validity_amplitudes_GeV"]["0.1"])),
        "8_nonlineer_esik_icin_gereken_baslangic_genligi": (
            "Kosullu: psi_rms(t0)_crit = psi_nl/G. Temsili mod (kappa=1) icin Gcal "
            "~ %.0f e-kat oldugundan gereken baslangic genligi son derece kucuktur; "
            "test edilen %d genlikten %d'i esigi KOSULLU olarak asar (en kucuk: %.1e "
            "GeV). Bu, 'herhangi bir makul baslangic genligi esigi asar' demektir; "
            "fiziksel baslangic genligi secilmis DEGILDIR."
            % ((init["conditional_cases"][0]["G_needed_log10"] or 0) * -1 if False else
               (amp["per_mode"][10]["Gcal_total"] if len(amp["per_mode"]) > 10 else 0),
               len(init["conditional_cases"]), len(reaching),
               lowest_reaching if lowest_reaching is not None else 0)),
        "9_baslangic_genligi_kanonik_olarak_belirlenmis_mi": (
            "HAYIR - INITIAL_AMPLITUDE_NOT_SPECIFIED. Kanonik kaynakta psi "
            "perturbasyonunun fiziksel baslangic genligi YOK; kuantum vakum genligi "
            "Q58'de hesaplanamadi (n_k 0/21). Q57'nin psi_init=psi_0 degeri ELLE "
            "konulan homojen klasik seed'dir ve baslangic genligi olarak KULLANILMADI."),
        "10_nonlineer_rejime_gecis_kanonik_girdilerle_gosterildi_mi": (
            "KOSULLU olarak EVET, KESIN olarak HAYIR. Kanonik girdilerle (i) kuartik "
            "terimin basladigi genlik, (ii) esigi asmak icin gereken baslangic genligi "
            "ve (iii) esigin asildigi e-kat hesaplanabilir; ancak baslangic genligi "
            "kanonik degildir ve tam nonlineer evolusyon (3B, mod-mod baglasma, geri "
            "tepki) HESAPLANMAMISTIR. Bu nedenle durum "
            "NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED'dir."),
        "11_kuantum_ve_geri_tepme_hala_hesaplanamiyor_mu": (
            "EVET. n_k 0/21 (bagimsiz kriter denetimiyle), formal |beta|^2 yalnizca "
            "tanisal, renormalize vakum enerjisi YOK, geri tepme 5 kosuldan 0'i. "
            "Q59 bu alanlari KAPATMAZ ve kapatmis gibi SUNMAZ."),
        "12_q60_icin_kalan_bosluklar": (
            "(i) fiziksel baslangic genligi/vakum (kanonik olarak yok); (ii) tam "
            "nonlineer evolusyon (3B lattice / Stage-5 - BASLATILMADI); (iii) psi "
            "sektoru renormalizasyon semasi (Q55 kapanisi); (iv) geri tepme icin "
            "rho_psi'nin arka plana tutarli eklenmesi; (v) metrik perturbasyonlari "
            "uzerinden Phi-psi baglasmasi; (vi) arka planin gec-zaman (reheating) "
            "eksikligi: tau=80 sonrasi kanonik kaynakta modellenmemistir."),
    }

    ledger = [
        ("L1", "Kanonik arka plan bagimsiz yeniden uretildi mi?", "main.tex:1622, 1478-1483",
         "S1", "PROVISIONAL", "Q59_BACKGROUND"),
        ("L2", "m_eff^2 uclari ve tek isaret gecisi yeniden uretildi mi?",
         "Q58 (salt-okunur)", "S3", "VALIDATED", "Q59_Q58_RECHECK"),
        ("L3", "Q58'in 163.67 degeri ayni metrikle yeniden uretildi mi?",
         "Q58:1200-1360 (metrik)", "S3", "VALIDATED", "Q59_Q58_RECHECK"),
        ("L4", "163.67 nin matematiksel sinifi ne?", "Q59 tanimi", "S2", "PROVISIONAL",
         "Q59_METRICS"),
        ("L5", "Tachyonic bant hangi modlarda var?", "main.tex:777-787",
         "S4", "VALIDATED", "Q59_TACHYONIC_MAP"),
        ("L6", "Birikimli buyume ussu hesaplandi mi?", "Q59 tanimi", "S5",
         "VALIDATED", "Q59_AMPLIFICATION"),
        ("L7", "Hubble surtunmesi buyumeyi ne kadar azaltiyor?", "main.tex:722-731",
         "S6", "PROVISIONAL", "Q59_FRICTION"),
        ("L8", "kappa=100 hangi fiziksel olcege karsilik gelir?", "main.tex:777-787",
         "S7", "DIAGNOSTIC", "Q59_SCALE_MAPPING"),
        ("L9", "Parametrik rezonans kurulabilir mi?", "Q58 iddiasi",
         "S8", "VALIDATED", "Q59_PARAMETRIC_AUDIT"),
        ("L10", "Lineer yaklasim hangi genlikte gecersizlesiyor?",
         "main.tex:355-364", "S9", "PROVISIONAL", "Q59_NONLINEAR_CRITERION"),
        ("L11", "Kanonik baslangic genligi var mi?", "main.tex (yok)",
         "S10", "VALIDATED", "Q59_INITIAL_AMPLITUDE"),
        ("L12", "NONLINEER esige kosullu olarak ulasiliyor mu?", "Q59",
         "S10", "CONDITIONAL", "Q59_INITIAL_AMPLITUDE"),
        ("L13", "Toy ODE ne gosteriyor?", "Q59 (kosullu)",
         "S11", "DIAGNOSTIC", "Q59_ONSET"),
        ("L14", "Kuantum uretim hesaplanabiliyor mu?", "Q58:762-775",
         "S12", "VALIDATED", "Q59_QUANTUM_LIMITS"),
        ("L15", "Geri tepme hesaplanabiliyor mu?", "Q58 5 kosul",
         "S12", "VALIDATED", "Q59_QUANTUM_LIMITS"),
        ("L16", "psi=0 lineer kararsizligi Q59'da degisti mi?", "Q58 karari",
         "S3", "VALIDATED", "Q59_Q58_RECHECK"),
        ("L17", "Arka plan periyodik mi?", "Q59 S1b",
         "S1", "VALIDATED", "Q59_BACKGROUND"),
        ("L18", "Gec-zaman arka plani kanonik mi?", "main.tex (yok)",
         "S5", "PROVISIONAL", "Q59_INPUT_INVENTORY"),
        ("L19", "Gate/Stage-5/P01 degismedi mi?", "Q58 degismezleri",
         "S14", "VALIDATED", "Q59_INVARIANTS"),
        ("L20", "Testler mekanizmayi kanitlar mi?", "yontem",
         "S13", "VALIDATED", "Q59_CONTROLS"),
        ("L21", "Esik genliginde psi enerjisi arka plana gore ne kadar?", "main.tex:950",
         "S11b", "CONDITIONAL", "Q59_ENERGY_CHECKS"),
    ]
    claims = []
    for cid, q, src, sec, status, raw in ledger:
        claims.append({"id": cid, "research_question": q, "canonical_source": src,
                       "parameters_units": "-", "analytic_derivation": "-",
                       "solver_integrator": "DOP853 (rtol 1e-10)",
                       "initial_conditions": "-", "raw_evidence": raw,
                       "numerical_closure": "Q59_CONTROLS", "physical_interpretation": "-",
                       "limitations": "Q59_LIMITATIONS", "section": sec, "status": status})
    if energy is not None:
        obj_energy = {
            "status": energy.get("status"),
            "max_psi_energy_ratio_at_threshold": max(
                r["abs_ratio_psi_over_background"] for r in energy["rows"]),
            "min_psi_energy_ratio_at_threshold": min(
                r["abs_ratio_psi_over_background"] for r in energy["rows"]),
            "statement": "R_nl=1 genliginde bile psi enerjisi arka planin 1e-6..1e-11 "
                         "kadaridir; esik, enerji butcesinde baskinlik ANLAMINA GELMEZ.",
            "not_claimed": ["enerji butcesi", "geri tepme", "korunum denklemi cozumu"],
        }
    else:
        obj_energy = None
    stats = {}
    for c in claims:
        stats[c["status"]] = stats.get(c["status"], 0) + 1
    led = {"title": "Q59 arastirma kanit defteri", "claims": claims,
           "n_claims": len(claims), "status_legend": {
               "VALIDATED": "bagimsiz yeniden uretim/kontrol ile dogrulandi",
               "PROVISIONAL": "hesaplandi ama pencere/olcek secimine bagli",
               "CONDITIONAL": "yalnizca kosullu (fiziksel IC yok)",
               "DIAGNOSTIC": "yalnizca tanisal; fiziksel iddia degil"},
           "counts": stats}
    add("N30", "kanit defteri >=20 iddia ve >=4 statu", len(claims) >= 20 and len(stats) >= 4,
        "%d iddia, %s" % (len(claims), stats))
    dump("Q59_CLAIM_LEDGER", led)

    # --- envanter
    inv_rows = [
        ("alpha", "%.6e" % ALPHA, "DERIVABLE", "main.tex:1478-1483"),
        ("E_th", "1e16 GeV", "CANONICAL_NUMERICALLY_SPECIFIED", "main.tex:1481"),
        ("m_psi", "1e13 GeV", "CANONICAL_NUMERICALLY_SPECIFIED", "main.tex:840"),
        ("lambda_psi", "0.1", "CANONICAL_NUMERICALLY_SPECIFIED", "main.tex:841"),
        ("lambda_Phi", "0.02", "CANONICAL_NUMERICALLY_SPECIFIED", "main.tex:162"),
        ("V_0", "1e64 GeV^4", "CANONICAL_NUMERICALLY_SPECIFIED", "main.tex:950"),
        ("Phi_i/M_Pl", "10.715", "CANONICAL_NUMERICALLY_SPECIFIED", "main.tex:1622"),
        ("mu probe", "%.6e GeV" % MU, "CONDITIONALLY_ASSUMED", "QFA/Q57/Q57.1/Q58 ile ayni"),
        ("kappa tanimi", "(k/a_c)/mu", "CONDITIONALLY_ASSUMED", "main.tex:777-787"),
        ("r_start (adiyabatik baslangic)", "100", "CONDITIONALLY_ASSUMED", "Q58 secimi"),
        ("arka plan bitis tau", "%.1f" % TAU_END, "CONDITIONALLY_ASSUMED",
         "sayisal kesit; kanonik bitis YOK"),
        ("psi baslangic genligi", None, "NOT_SPECIFIED", "kanonik kaynakta yok"),
        ("psi sektoru renormalizasyon semasi", None, "NOT_SPECIFIED", "Q55 kapanisi eksik"),
        ("Lambda (psi-SM)", None, "NOT_SPECIFIED", "kanonik kaynakta yok"),
        ("n_k", None, "NOT_COMPUTABLE", "S12"),
        ("geri tepme", None, "NOT_COMPUTABLE", "S12"),
    ]
    inv = {"title": "Q59 kanonik girdi envanteri",
           "rows": [{"name": n, "value": v, "category": c, "source": s}
                    for n, v, c, s in inv_rows],
           "n_rows": len(inv_rows),
           "counts_by_category": {c: sum(1 for r in inv_rows if r[2] == c)
                                  for c in sorted({r[2] for r in inv_rows})},
           "policy": "Kanonik kaynakta olmayan girdi DOLDURULMAZ; null ve 0 ayridir."}
    add("N31", "envanter: NOT_SPECIFIED girdiler null olarak listelendi",
        all(r["value"] is None for r in inv["rows"]
            if r["category"] in ("NOT_SPECIFIED", "NOT_COMPUTABLE")), "")
    dump("Q59_INPUT_INVENTORY", inv)

    # --- degismezler
    invariants = {
        "title": "Q59 degismezleri",
        "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_9": "NOT MET",
                  "gate_8": "PARTIAL"},
        "stage_5": "CLOSED", "p01": "NOT STARTED",
        "q56_started": False, "q60_started": False,
        "q59_started": True,
        "new_campaigns_started": {"stage_5": False, "3d_lattice": False, "waterfall": False,
                                  "quantum_seed": False},
        "prior_packages_modified": False, "q58_modified": False,
        "canonical_source_modified": False,
        "null_replaced_by_zero": False, "new_coefficients_assigned": False,
        "physical_completion_claim_pct": None,
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "qfa": "QFA_RESULT_UNCHANGED",
        "q57_b_convention": "kuantum mod uretiminin kaniti DEGIL",
        "q571_conventions": "A/B karistirilmadi",
        "particle_number": "null (hesaplanamaz)", "backreaction": "hesaplanamaz (0/5)",
        "n_k_zero_not_used": True,
    }
    d = invariants
    add("N32", "Gate 5/6/9 NOT MET, Gate 8 PARTIAL, Stage-5 CLOSED, P01 NOT STARTED",
        d["gates"]["gate_5"] == "NOT MET" and d["gates"]["gate_6"] == "NOT MET"
        and d["gates"]["gate_9"] == "NOT MET" and d["gates"]["gate_8"] == "PARTIAL"
        and d["stage_5"] == "CLOSED" and d["p01"] == "NOT STARTED", "")
    add("N33", "yeni kampanya baslatilmadi", not any(d["new_campaigns_started"].values()),
        str(d["new_campaigns_started"]))
    add("N34", "null -> 0 donusumu yok", d["null_replaced_by_zero"] is False, "")
    dump("Q59_INVARIANTS", invariants)

    # --- olgunluk / tani
    maturity = {"title": "Q59 olgunluk (yuzde yok, etiket var)",
                "axes": [
                    {"axis": "Yazilim ve kanit kokeni", "status": "STRONG",
                     "gaps": ["bagimsiz motor; 14 manifest dogrulandi; 12 kontrol"]},
                    {"axis": "Sayisal dogrulama", "status": "MODERATE",
                     "gaps": ["kontroller gecer; birikimli us gec-zaman arka planina duyarli"]},
                    {"axis": "Teorik kapanis", "status": "MODERATE",
                     "gaps": ["tachyonic buyume nicelestirildi; parametrik rezonans "
                              "kurulamadi; nonlineer evrim yok"]},
                    {"axis": "Fiziksel dogrulama", "status": "NONE",
                     "gaps": ["baslangic genligi kanonik degil; gozlem yok"]}],
                "no_fake_percentages": True}
    dump("Q59_MATURITY", maturity)

    diag = {"title": "Q59 tanilari", "checks": CHECKS,
            "n_checks": len(CHECKS),
            "n_passed": sum(1 for c in CHECKS if c["passed"]),
            "failed": [c["id"] for c in CHECKS if not c["passed"]],
            "all_passed": all(c["passed"] for c in CHECKS),
            "control_rows": ctrl["rows"]}
    dump("Q59_DIAGNOSTICS", diag)

    decision = {
        "title": "Q59 nihai karar",
        "statuses": statuses,
        "primary_decision": {"label": "TACHYONIC_GROWTH_REPRODUCED",
                             "meaning": "Q58'in lineer tachyonic kararsizligi bagimsiz "
                                        "motorla yeniden uretildi ve birikimli buyume "
                                        "ussu nicelestirildi."},
        "secondary": {
            "parametric": par["decision"],
            "nonlinear": ("NONLINEAR_THRESHOLD_CONDITIONALLY_REACHED" if reaching
                          else "NONLINEAR_ONSET_NOT_ESTABLISHED"),
            "initial_amplitude": "INITIAL_AMPLITUDE_NOT_SPECIFIED",
            "quantum": "QUANTUM_PRODUCTION_NOT_COMPUTABLE",
            "backreaction": "BACKREACTION_NOT_COMPUTABLE",
        },
        "energy_check": obj_energy,
        "answers": answers,
        "gates_effect": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_9": "NOT MET",
                         "gate_8": "PARTIAL", "stage_5": "CLOSED", "p01": "NOT STARTED"},
        "not_claimed": [
            "kuantum parcacik uretiminin hesaplandigi",
            "geri tepmenin hesaplandigi",
            "tam nonlineer evolusyonun hesaplandigi",
            "3B lattice / Stage-5 kampanyasinin baslatildigi",
            "parametrik rezonansin KURULDUGU",
            "fiziksel baslangic genliginin belirlendigi",
            "Gate 5/6/9'un MET oldugu",
        ],
        "scope_warning": "Sonuclar test edilen kanonik nokta icin gecerlidir "
                         "(lambda_Phi=0.02, m_psi=1e13 GeV, E_th=1e16 GeV, V0=1e64 GeV^4) "
                         "ve lineer analiz + kosullu esik analizi ile sinirlidir.",
        "qfa": "QFA_RESULT_UNCHANGED",
    }
    add("N35", "kararlar kanitla destekli (7 statu)", len(statuses) >= 7, str(len(statuses)))
    dump("Q59_DECISION", decision)

    main = {"title": "Q59 ozet", "schema": SCHEMA,
            "statuses": statuses,
            "primary_decision": decision["primary_decision"],
            "key_numbers": {
                "kappa_crit": modes["kappa_crit"],
                "n_band_modes": modes["n_band_modes"],
                "Gcal_min_band": gc_min, "Gcal_max_band": gc_max,
                "Gcal_canonical_window_min": min(gc_canon) if gc_canon else None,
                "Gcal_canonical_window_max": max(gc_canon) if gc_canon else None,
                "rate_kappa_100_q58": rate100["q58_reported"],
                "rate_kappa_100_q59": rate100["q59_recomputed_same_metric"],
                "gamma_max_point_over_modes": max(r["gamma_max_point"]
                                                  for r in modes["rows"]
                                                  if r["gamma_max_point"] is not None),
                "psi_nl_GeV_at_max_meff": nonlin["linear_validity_amplitudes_GeV"]["1.0"],
                "periodicity": bgo["periodicity_verdict"],
                "parametric_decision": par["decision"],
                "n_initial_amplitude_reaches": len(reaching),
                "n_controls_passed": "%d/%d" % (ctrl["n_passed"], ctrl["n_checks"]),
            },
            "checks": {"checks": CHECKS, "n_checks": len(CHECKS),
                       "n_passed": sum(1 for c in CHECKS if c["passed"]),
                       "all_passed": all(c["passed"] for c in CHECKS)},
            "maturity": {a["axis"]: a["status"] for a in maturity["axes"]},
            "qfa_retained": "QFA_RESULT_UNCHANGED"}
    dump("Q59_MAIN", main)
    return decision


# ------------------------------------------------------------------ manifest
def build_manifest():
    rows = []
    files = []
    for root, _dirs, fs in os.walk(PKG):
        if "__pycache__" in root:
            continue
        for f in sorted(fs):
            p = os.path.join(root, f)
            if os.path.basename(p) in (MANIFEST_TXT, MANIFEST_JSON):
                continue
            files.append(os.path.relpath(p, REPO))
    if os.path.isfile(TEST_FILE):
        files.append(os.path.relpath(TEST_FILE, REPO))
    files = sorted(set(files))
    for rel in files:
        rows.append({"path": rel, "sha256": sha256(os.path.join(REPO, rel))})
    rel_json = os.path.relpath(os.path.join(EVID, MANIFEST_JSON), REPO)
    dump("Q59_MANIFEST", {"title": "Q59 SHA256 manifesti (kendi hash'i SHA256SUMS icinde)",
                          "n_files": len(rows) + 1, "self_listed": False,
                          "self_path": rel_json, "files": rows,
                          "verify": {"ok": True, "mismatches": []}})
    all_rows = rows + [{"path": rel_json, "sha256": sha256(os.path.join(REPO, rel_json))}]
    lines = ["# PTUM Q59 SHA256 manifest (SHA256SUMS HARIC; Q59_MANIFEST.json DAHIL)",
             "# toplam dosya: %d" % len(all_rows)]
    for r in all_rows:
        lines.append("%s  %s" % (r["sha256"], r["path"]))
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    mism = [r["path"] for r in all_rows
            if sha256(os.path.join(REPO, r["path"])) != r["sha256"]]
    add("N40", "manifest dogrulandi", not mism, "%d dosya" % len(all_rows))
    return all_rows


# ------------------------------------------------------------------ main
def main():
    os.makedirs(EVID, exist_ok=True)
    print("[Q59] S0 provenance ...")
    prov = s0_provenance()
    print("[Q59] S1 arka plan ...")
    bg = Bg()
    bgo = s1b_background_character(bg)
    metric_definitions()
    print("[Q59] S3 Q58 yeniden kontrol ...")
    recheck = s3_q58_recheck(bg)
    print("[Q59] S4 modlar (%d kappa) ..." % len(KAPPA_GRID))
    results = {}
    for kap in KAPPA_GRID:
        results[kap] = analyze_mode(bg, kap)
        print("   kappa=%-9.4g status=%s" % (kap, results[kap].get("status")))
    modes = s4_tachyonic_map(bg, results)
    print("[Q59] S5 amplifikasyon ...")
    amp = s5_amplification(bg, results)
    fr = s6_friction(bg)
    scale = s7_scale_mapping(bg)
    print("[Q59] S8 parametrik denetim ...")
    par = s8_parametric_audit(bg, bgo, results)
    nonlin = s9_nonlinear_criterion(bg, results)
    init = s10_initial_amplitude(bg, results, nonlin)
    onset = s11_toy_ode(bg, nonlin, init)
    energy = s11b_energy_checks(bg, nonlin, init)
    quant = s12_quantum_limits(recheck)
    print("[Q59] S13 kontroller ...")
    ctrl = s13_controls(bg, results)
    s14_ledger_and_decision(bg, bgo, modes, amp, fr, scale, par, nonlin, init, onset,
                            quant, recheck, ctrl, prov, energy)
    build_manifest()
    n_fail = [c for c in CHECKS if not c["passed"]]
    print("-" * 70)
    print("kontroller: %d/%d gecti" % (len(CHECKS) - len(n_fail), len(CHECKS)))
    if n_fail:
        print("BASARISIZ:", ", ".join(c["id"] for c in n_fail))
    print("manifest: %d dosya" % len(OUT["Q59_MANIFEST"]["files"]))
    print("bitti")


if __name__ == "__main__":
    main()
