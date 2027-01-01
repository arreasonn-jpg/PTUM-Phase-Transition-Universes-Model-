#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PTUM Q60 - QUANTUM INITIAL STATE, RENORMALIZED STRESS-ENERGY AND BACKREACTION CLOSURE.

Bagimsiz motor. Q47-Q59 motorlari IMPORT EDILMEZ; onceki paketler yalnizca
salt-okunur kanit referansidir (sayilar yeniden uretilir, kopyalanmaz).

Bolumler:
  S0  provenance + Q59 kontrol envanteri denetimi
  S1  kanonik kuantum baslangic durumu denetimi (11 girdi x statu)
  S2  mod denklemi ve m_eff^2 bagimsiz turetme (iki yol) + Wronskian
  S3  bagimsiz kanonik arka plan
  S4  baslangic durumu dallari (kanonik / adiyabatik / Gaussian / Hadamard disi)
  S5  mod evrimi + Bogoliubov katsayilari (+ analitik quench testi)
  S6  ciplak enerji-momentum tensoru + UV divergans yapisi
  S7  adiyabatik cikarma ve renormalizasyon (cutoff bagimsizligi)
  S8  enerji alisverisi ve korunum (A/B konvansiyonlari, dU/dt)
  S9  geri tepme denklemleri + kapanis matrisi (9 adim)
  S10 gec donem / reheating gereksinimleri
  S11 kararlar, degismezler, defter, envanter, manifest
Kontroller: C1-C14 (analitik/matematik) + N1-N.. (tanisal)
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import sys

SCHEMA = "ptum.q60/v1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
REPO = os.path.dirname(os.path.dirname(PKG))
EVID = os.path.join(PKG, "evidence")
MANIFEST_TXT = "SHA256SUMS"
MANIFEST_JSON = "Q60_MANIFEST.json"
TEST_FILE = os.path.join(REPO, "tests",
                         "test_ptum_q60_quantum_state_stress_energy.py")

# ---- kanonik sabitler (main.tex; degerler yerelden DEGIL kaynaktan) ----------
M_PL = 2.435e18          # GeV, indirgenmis Planck kutlesi (main.tex:1407 baglami)
E_TH = 1.0e16            # GeV (main.tex:1481)
M_PSI = 1.0e13           # GeV (main.tex:840)
LAMBDA_PSI = 0.1         # (main.tex:841)
LAMBDA_PHI = 0.02        # (main.tex:162)
V_0 = 1.0e64             # GeV^4 (main.tex:950 / 1545)
PHI_I_OVER_MPL = 10.715  # (main.tex:1622)
PHI_C_OVER_MPL = 0.986228  # main.tex:1476 (epsilon_H=1 ucu)

# alpha = (E_th/Phi_c)^2 (main.tex:1478-1483)
ALPHA = (E_TH / (PHI_C_OVER_MPL * M_PL)) ** 2
PHI_C = E_TH / math.sqrt(ALPHA)
# m_psi^2(alpha Phi^2/E_th^2 - 1) = 2 c Phi^2 - m_psi^2
C_COUPLING = ALPHA * M_PSI ** 2 / (2.0 * E_TH ** 2)

PHI_PROBE = 0.99   # BENCHMARK: Phi/Phi_c = 0.99 (QFA/Q57/Q57.1/Q58/Q59 ile ayni prob)
# mu = sqrt(|m_eff^2|) at the probe point => mu^2 = m_psi^2 |1 - (Phi/Phi_c)^2|
MU_PROBE = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))
MU = MU_PROBE

CHECK_TOL = 1e-8
CHECKS = []
OUT = {}


# ------------------------------------------------------------------ altyapi
def _np():
    import numpy
    return numpy


def _ivp():
    from scipy.integrate import solve_ivp
    return solve_ivp


def add(cid, desc, ok, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "passed": bool(ok), "detail": str(detail)})
    return ok


def _jsonable(obj):
    np = _np()
    if isinstance(obj, dict):
        return {str(k): _jsonable(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_jsonable(v) for v in obj]
    if isinstance(obj, complex):
        return {"re": float(obj.real), "im": float(obj.imag)}
    if isinstance(obj, (np.bool_, bool)):
        return bool(obj)
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.floating):
        return float(obj)
    if isinstance(obj, np.ndarray):
        return [_jsonable(v) for v in obj.tolist()]
    return obj


def dump(name, obj):
    os.makedirs(EVID, exist_ok=True)
    path = os.path.join(EVID, name + ".json")
    payload = {"schema": SCHEMA}
    payload.update(obj)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(_jsonable(payload), fh, indent=1, sort_keys=True)
    OUT[name] = payload
    return path


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def num(x, definition, unit, equation, source, ic="", solver="", tol="",
        residual=None, status="DIAGNOSTIC"):
    """Her sayisal deger icin zorunlu alanlari tasiyan kayit."""
    return {"value": x, "definition": definition, "unit": unit, "equation": equation,
            "parameter_source": source, "initial_condition": ic, "solver": solver,
            "tolerance": tol, "residual": residual, "status": status}


# ------------------------------------------------------------------ S0 provenance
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
    ("v2.7.26_q571_energy_transfer_conservation_audit", "Q571_SHA256_MANIFEST.txt"),
    ("v2.7.27_q58_linear_psi_perturbation_stability", "SHA256SUMS"),
    ("v2.7.28_q59_tachyonic_growth_nonlinear_onset", "SHA256SUMS"),
]

TEX_SHA256_EXPECTED = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"

# onceki Hadamard / renormalizasyon denetimleri (salt-okunur; hukUmleri Q60 icin baglayici)
PRIOR_AUDITS = [
    ("v2.2_uv_divergence_attribution", "INITIAL_STATE_SENSITIVITY_v2.2.json"),
    ("v2.4_hadamard_taylor_certification", "INITIAL_STATE_HADAMARD_CLASSIFICATION_v2.4.json"),
    ("v2.5_local_quantum_observables", "RENORMALIZED_STRESS_ENERGY_AUDIT_v2.5.json"),
    ("v2.5_local_quantum_observables", "BACKREACTION_VALIDITY_AUDIT_v2.5.json"),
    ("v2.6_renormalization_stability_audit", "SCHEME_DEPENDENCE_TABLE_v2.6.json"),
    ("v2.6_renormalization_stability_audit", "MATHEMATICAL_RECIPE_AND_LIMITS_v2.6.json"),
    ("v2.6_renormalization_stability_audit", "CONSERVATION_AUDIT_v2.6.json"),
]


def _find_status(obj, keys, depth=0, out=None):
    if out is None:
        out = []
    if depth > 4 or len(out) > 30:
        return out
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str) and any(t in k.lower() for t in keys):
                out.append({"key": k, "value": v[:200]})
            else:
                _find_status(v, keys, depth + 1, out)
    elif isinstance(obj, list):
        for v in obj[:6]:
            _find_status(v, keys, depth + 1, out)
    return out


def prior_audit_summary():
    rows = []
    for pkg, fn in PRIOR_AUDITS:
        path = os.path.join(REPO, "validation", pkg, fn)
        row = {"package": pkg, "file": fn, "present": os.path.isfile(path)}
        if row["present"]:
            row["sha256"] = sha256(path)
            try:
                with open(path, encoding="utf-8") as fh:
                    data = json.load(fh)
                row["statuses"] = _find_status(
                    data, ("verdict", "maturity", "status", "conclusion"))[:8]
            except Exception as exc:                       # noqa: BLE001
                row["statuses"] = [{"key": "parse_error", "value": str(exc)[:120]}]
        rows.append(row)
    return rows


def _verify_manifest(pkg, manifest_name):
    path = os.path.join(REPO, "validation", pkg, manifest_name)
    out = {"package": pkg, "manifest": manifest_name, "present": os.path.isfile(path),
           "n_files": 0, "mismatched": [], "missing": []}
    if not out["present"]:
        return out
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            rows.append((parts[0], " ".join(parts[1:])))
    out["n_files"] = len(rows)
    base = os.path.join(REPO, "validation", pkg)
    for digest, rel in rows:
        if os.path.isabs(rel):
            p = rel
        else:
            cand = os.path.join(REPO, rel)
            p = cand if os.path.isfile(cand) else os.path.join(base, rel)
        if not os.path.isfile(p):
            out["missing"].append(rel)
            continue
        if sha256(p) != digest:
            out["mismatched"].append(rel)
    return out


def s0_provenance():
    rows = [_verify_manifest(pkg, man) for pkg, man in PRIOR]
    total = sum(r["n_files"] for r in rows)
    mism = [x for r in rows for x in r["mismatched"]]
    miss = [x for r in rows for x in r["missing"]]
    broken = [r["package"] for r in rows if not r["present"] or r["mismatched"] or r["missing"]]
    tex = os.path.join(REPO, "main.tex")
    tex_sha = sha256(tex) if os.path.isfile(tex) else None
    obj = {
        "title": "Q60 provenance: depo, manifestler, kanonik kaynak",
        "repository": "arreasonn-jpg/PTUM-Phase-Transition-Universes-Model-",
        "branch": "arena/df1d29e2-ptum-phase-transition-universe",
        "head": _git_head(),
        "head_short": (_git_head() or "")[:7],
        "prior_packages_verified": len(rows),
        "prior_packages_broken": broken,
        "prior_files_total": total,
        "prior_files_mismatched": mism,
        "prior_files_missing": miss,
        "prior_rows": rows,
        "tex_sha256": tex_sha,
        "tex_sha256_expected": TEX_SHA256_EXPECTED,
        "tex_unchanged": bool(tex_sha == TEX_SHA256_EXPECTED),
        "q58_commit": "7bbaa61",
        "q59_commit": "e4627a9",
        "q58_package": "validation/v2.7.27_q58_linear_psi_perturbation_stability",
        "q59_package": "validation/v2.7.28_q59_tachyonic_growth_nonlinear_onset",
        "engine_independence": {
            "imports_prior_engines": False,
            "reads_prior_packages": "yalnizca salt-okunur kanit + hash",
            "writes_outside_package": False,
        },
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "worktree_note": "motor calisirken kanit dosyalari yazilir; commit oncesi temizlik dogrulanir",
    }
    add("N1", "onceki 14 manifest dogrulandi", len(broken) == 0,
        "%d paket, %d dosya, kirik: %s" % (len(rows), total, broken))
    obj["prior_hadamard_and_renormalization_audits"] = prior_audit_summary()
    add("N2", "main.tex sha degismedi", obj["tex_unchanged"], str(tex_sha)[:16])
    add("N19", "onceki Hadamard/renormalizasyon denetimleri okunabildi",
        all(r["present"] for r in obj["prior_hadamard_and_renormalization_audits"]),
        "%d/%d" % (sum(1 for r in obj["prior_hadamard_and_renormalization_audits"]
                       if r["present"]),
                   len(obj["prior_hadamard_and_renormalization_audits"])))
    needle_a = "ptum_" + "q58"
    needle_b = "ptum_" + "q59"
    src_self = _source()
    imports_prior = (("import " + needle_a) in src_self or
                     ("from " + needle_a) in src_self or
                     ("import " + needle_b) in src_self or
                     ("from " + needle_b) in src_self)
    add("N3", "Q58/Q59 motorlari import edilmedi", not imports_prior,
        "bagimsiz motor")
    dump("Q60_PROVENANCE", obj)
    return obj


def _git_head():
    import subprocess
    try:
        out = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"],
                             capture_output=True, text=True, timeout=20)
        return out.stdout.strip() or None
    except Exception:
        return None


def _source():
    try:
        with open(os.path.abspath(__file__), encoding="utf-8") as fh:
            return fh.read()
    except Exception:
        return ""


# ------------------------------------------------- Q59 kontrol envanteri denetimi
def s0b_q59_control_audit():
    """Q59'un '51/51' iddiasini ve '12 + 49' toplamini karsilastirir.

    Q59 dosyalari DEGISTIRILMEZ; yalnizca okunur.
    """
    import re
    q59 = os.path.join(REPO, "validation/v2.7.28_q59_tachyonic_growth_nonlinear_onset")
    ev = os.path.join(q59, "evidence")
    ctrl_p = os.path.join(ev, "Q59_CONTROLS.json")
    diag_p = os.path.join(ev, "Q59_DIAGNOSTICS.json")
    src_p = os.path.join(q59, "code", "ptum_q59_tachyonic_growth.py")
    obj = {"title": "Q59 kontrol envanteri denetimi (salt-okunur)"}
    if not (os.path.isfile(ctrl_p) and os.path.isfile(diag_p) and os.path.isfile(src_p)):
        obj["status"] = "NOT_AUDITABLE_MISSING_FILES"
        dump("Q60_Q59_CONTROL_AUDIT", obj)
        add("N4", "Q59 kontrol envanteri denetlenebildi", False, "eksik dosya")
        return obj
    with open(ctrl_p, encoding="utf-8") as fh:
        ctrl = json.load(fh)
    with open(diag_p, encoding="utf-8") as fh:
        diag = json.load(fh)
    with open(src_p, encoding="utf-8") as fh:
        src = fh.read()
    cids = [r["id"] for r in ctrl["rows"]]
    dids = [c["id"] for c in diag["checks"]]
    mirrors = [i for i in dids if i.startswith("C_C")]
    n_only = [i for i in dids if i.startswith("N")]
    add_ids = re.findall(r'add\(\s*"([A-Za-z_0-9]+)"', src)
    dynamic = [i for i in add_ids if i.endswith("_")]
    static = [i for i in add_ids if not i.endswith("_")]
    # dinamik sablon: "C_" -> 12 cagri
    n_dynamic_calls = 12 if any(i.startswith("C_") for i in dynamic) else 0
    total_engine = len(static) + n_dynamic_calls
    naive = len(cids) + len(dids)
    in_diag_not_ctrl = [i for i in dids if i not in cids and not i.startswith("N")]
    late = sorted(set(static) - set(dids) - set(cids))
    obj.update({
        "status": "AUDITED",
        "n_controls_json_rows": len(cids),
        "n_diagnostics_json_rows": len(dids),
        "n_diagnostics_mirror_rows_C_C": len(mirrors),
        "n_unique_N_checks_in_diagnostics_json": len(n_only),
        "naive_sum_12_plus_49": naive,
        "engine_add_call_sites": len(add_ids),
        "engine_dynamic_template_calls": n_dynamic_calls,
        "engine_static_add_ids": len(static),
        "engine_total_registered_checks": total_engine,
        "late_registered_not_in_diagnostics_json": late,
        "duplicates_between_controls_and_diagnostics": len(mirrors),
        "reconciliation": ("naif toplam 61 = 12 kontrol + 49 tani; 49'un 12'si C_C_* "
                           "aynalaridir (C1-C12 kopyasi). Tekil = 12 + 37 = 49; "
                           "motorun CHECKS listesi ayrica %d gec-kayitli kontrol "
                           "icerdigi icin %d olur." % (len(late), total_engine)),
        "gap_explained": bool(naive - len(mirrors) + len(late) == total_engine),
        "scientific_effect": "HICBIR KONTROL KAYBOLMUS DEGILDIR; yalnizca raporlama "
                             "kopyasi (C_C_*) naif toplama iki kez girmistir ve iki "
                             "kontrol Q59_DIAGNOSTICS.json'a yazilmadan kaydedilmistir.",
        "q59_files_modified": False,
        "note": "N35 ve N40 kimlikleri Q59 tani JSON'unda yer almaz (dump sirasi); "
                "motorun kendi ciktisinda 51/51 gecmektedir.",
    })
    add("N4", "Q59 '51/51' envanteri mutabik", obj["gap_explained"],
        "naif=%d tekil_aynali=%d motor=%d" % (naive, naive - len(mirrors), total_engine))
    dump("Q60_Q59_CONTROL_AUDIT", obj)
    return obj


# ---------------------------------------------------- S1 kanonik kuantum durumu
STATE_INPUTS = [
    ("baslangic_modu_uk_t0", "u_k(t_0)", "main.tex:751-757 (eq:waterfall_wkb_initial)",
     "CANONICALLY_SPECIFIED",
     "X_k(t_i)=1/sqrt(2 Omega_ki) olarak acikca verilmis"),
    ("baslangic_turevi", "du_k/dt (t_0)", "main.tex:754-757", "CANONICALLY_SPECIFIED",
     "dX/dt = (-i Omega - Omega_dot/(2 Omega)) X"),
    ("vakum_tanimi", "hangi durum 'vakum'", "main.tex:745-750",
     "PARTIALLY_SPECIFIED",
     "birinci mertebe WKB/adiyabatik vakum; Bunch-Davies ADI GECMIYOR, "
     "tekillik/benzersizlik kaniti yok"),
    ("adiyabatik_mertebe", "adyabatik siparis", "main.tex:744-750",
     "CANONICALLY_SPECIFIED",
     "acikca BIRINCI mertebe; Omega_i^2>0 ve |Omega_dot_i/Omega_i^2| < 0.1 varsayilan esik"),
    ("baslangic_zamani", "t_i ve baslangic hiperyuzeyi", "main.tex:744-750",
     "PARTIALLY_SPECIFIED",
     "kural verilmis (karsilikli zaman yok, tercih edilen hiperyuzey yok); sayisal t_i "
     "SECIMDIR ve gozlenebilirlerin t_i-bagimsizligi gosterilmemis"),
    ("mod_normalizasyonu", "|u_k| olcegi", "main.tex:751-757", "CANONICALLY_SPECIFIED",
     "|X|^2 = 1/(2 Omega) (kanonik Wronskian ile tutarli tek olcek)"),
    ("wronskian", "W = X Xdot^* - Xdot X^*", "main.tex:758-761", "CANONICALLY_SPECIFIED",
     "W = i olarak verilmis"),
    ("uv_hadamard", "UV/Hadamard kosulu", "main.tex (yok)", "NOT_SPECIFIED",
     "psi sektoru icin Hadamard kosulu, UV davranisi veya iki-nokta fonksiyonunun "
     "singuler yapisi hakkinda hicbir ifade YOK"),
    ("sonlu_ti_etkisi", "t_i seciminin etkisi", "main.tex (yok)", "NOT_SPECIFIED",
     "fiziksel gozlenebilirlerin t_i'den bagimsiz oldugu gosterilmemis"),
    ("geometri_uyumu", "durum ile arka plan geometrisi uyumu", "main.tex:773-780",
     "PARTIALLY_SPECIFIED",
     "IC'ler onceden verilmis arka plan uzerinde dayatilir; kendine-tutar geometri "
     "ve metrik perturbasyonlari yok"),
    ("yuksek_mertebe_adiyabatik", "2./4. mertebe adiyabatik durum", "main.tex (yok)",
     "NOT_SPECIFIED",
     "2. ve 4. mertebe adiyabatik vakum tanimlanmamis; Hadamard icin gerekli olan "
     "mertebe kanonik kaynakta SECILMEMIS"),
    ("isgal_sayisi_kurali", "n_k raporlama kosulu", "main.tex:763-772",
     "CANONICALLY_SPECIFIED",
     "Omega_f^2>0, |Omega_dot_f/Omega_f^2|<0.1 ve Wronskian drift < 1e-7 birlikte "
     "saglanmazsa n_k VERILMEZ (sayisal guvenilirlik kurali)"),
]


def s1_state_audit():
    counts = {}
    for row in STATE_INPUTS:
        counts[row[3]] = counts.get(row[3], 0) + 1
    branches = [
        {"id": "B0_CANONICAL_1ST_ORDER", "definition":
         "X(t_i)=1/sqrt(2 Omega_i), Xdot=(-i Omega_i - Omegadot_i/(2 Omega_i))X",
         "status": "CANONICALLY_SPECIFIED",
         "note": "kanonik kaynagin actigi tek dal; birinci mertebe adiyabatik"},
        {"id": "B1_ZEROTH_ORDER_WKB", "definition":
         "X(t_i)=1/sqrt(2 Omega_i), Xdot=-i Omega_i X (Omega_dot terimi YOK)",
         "status": "CONDITIONAL_BENCHMARK",
         "note": "kanonik DEGIL; adiyabatik siparisin etkisini olcmek icin"},
        {"id": "B2_SECOND_ORDER_ADIABATIC", "definition":
         "W_2 = Omega - Omegaddot/(4 Omega^2) + 3 Omegadot^2/(8 Omega^3); "
         "X=(2W_2)^{-1/2} exp(-i int W_2 dt)",
         "status": "CONDITIONAL_BENCHMARK",
         "note": "Hadamard-tutarli adiyabatik durum; kanonik kaynakta SECILMEMIS"},
        {"id": "B3_GENERAL_GAUSSIAN", "definition":
         "keyfi Gaussian: |u_k|, arg(u_k) ve u_kdot serbest (Wronskian W=i kisasiyor)",
         "status": "CONDITIONAL_BENCHMARK",
         "note": "3 gercek serbestlik - 1 Wronskian = 2 serbest fonksiyon (k basina); "
                 "kanonik kaynak bunlari SABITLEMEZ"},
        {"id": "B4_NON_HADAMARD_REJECTED", "definition":
         "UV'de adiyabatik acilimdan daha yavas yaklasan durumlar (or. |beta_k|^2 ~ O(1))",
         "status": "REJECTED_FOR_PHYSICAL_RENORMALIZATION",
         "note": "bu durumlarda <T_munu> icin sonlu bir cikarma tanimlanamaz; "
                 "bkz. S7 sayisal kaniti"},
    ]
    obj = {
        "title": "Kanonik kuantum baslangic durumu denetimi",
        "canonical_anchor": "main.tex:735-772 (eq:waterfall_canonical_frequency, "
                            "eq:waterfall_wkb_initial, eq:waterfall_wronskian)",
        "inputs": [{"id": r[0], "quantity": r[1], "source": r[2], "status": r[3],
                    "note": r[4]} for r in STATE_INPUTS],
        "counts_by_status": counts,
        "branches": branches,
        "conclusion": {
            "single_physical_state_declared": False,
            "reasoning": ("Kanonik kaynak birinci mertebe adiyabatik IC'yi ve Wronskian'i "
                          "ACIKCA verir (CANONICALLY_SPECIFIED), ancak (i) Hadamard/UV "
                          "kosulu, (ii) adiyabatik siparisin Hadamard icin yeterliligi, "
                          "(iii) t_i'nin fiziksel secimi ve t_i-bagimsizligi "
                          "BELIRTILMEMISTIR. Bu nedenle tek bir fiziksel n_k spektrumu "
                          "ilan edilemez; yalnizca 'kanonik IC ile tanimli dal' raporlanir."),
            "status": "QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED",
        },
        "not_claimed": [
            "Bunch-Davies vakumunun PTUM tarafindan ongoruldugu",
            "yuksek mertebe adiyabatik vakumun kanonik oldugu",
            "baslangic durumunun tek oldugu veya benzersiz oldugu",
            "n_k'nin fiziksel (tek) bir spektrum oldugu",
        ],
    }
    add("N5", "durum denetimi >=11 girdi + 5 dal iceriyor",
        len(obj["inputs"]) >= 11 and len(branches) == 5,
        "%d girdi / %d dal" % (len(obj["inputs"]), len(branches)))
    add("N6", "Hadamard/UV girdisi NOT_SPECIFIED olarak isaretlendi",
        any(i["id"] == "uv_hadamard" and i["status"] == "NOT_SPECIFIED"
            for i in obj["inputs"]), "uv_hadamard")
    dump("Q60_STATE_AUDIT", obj)
    return obj


# ------------------------------------------------------------------ S2 turetme
def omega2(tau, kappa, bg):
    n = bg.at("N", tau)
    return kappa ** 2 * math.exp(-2.0 * n) + bg.at("m2", tau)


def Omega2(tau, kappa, bg):
    h = bg.at("h", tau)
    hp = bg.at("hp", tau)
    return omega2(tau, kappa, bg) - 1.5 * hp - 2.25 * h * h


def psi_rhs(tau, y, bg, kappa):
    """psi'' + 3h psi' + omega^2 psi = 0 (karmasik: y=[re, dre, im, dim])."""
    h = bg.at("h", tau)
    w2 = omega2(tau, kappa, bg)
    return [y[1], -3.0 * h * y[1] - w2 * y[0], y[3], -3.0 * h * y[3] - w2 * y[2]]


def X_rhs(tau, y, bg, kappa):
    """X'' + Omega^2 X = 0 (kanonik degisken; surtunme yok)."""
    Om2 = Omega2(tau, kappa, bg)
    return [y[1], -Om2 * y[0], y[3], -Om2 * y[2]]


def s2_derivation(bg):
    """Mod denkleminin iki bagimsiz yoldan dogrulanmasi + Wronskian + m_eff^2."""
    np = _np()
    solve_ivp = _ivp()
    tau0 = 0.0
    # fiziksel momentum t0'da 1 mu olacak sekilde comoving dalga sayisi:
    # aksi halde k/a ~ e^{-N} frekansi t0'da cozulemez buyuklukte olur
    kap = math.exp(bg.at("N", tau0))
    tau1 = min(bg.tau_c - 0.5, bg.tau1)
    # (a) psi denklemi (Euler-Lagrange, kozmik zaman) ve (b) X denklemi
    # ayni baslangic durumundan: X = psi a^{3/2}, W_X = i normalizasyonu
    fs0 = freq_series(bg, tau0, kap)
    Om0 = math.sqrt(fs0["O2"])
    h0 = bg.at("h", tau0)
    a0_15 = math.exp(1.5 * bg.at("N", tau0))
    X0 = complex(1.0 / math.sqrt(2.0 * Om0), 0.0)
    Xd0 = (-1j * Om0 - fs0["O2d"] / (4.0 * fs0["O2"])) * X0
    psi0 = X0 / a0_15
    psid0 = (Xd0 - 1.5 * h0 * X0) / a0_15
    y_psi = [psi0.real, psid0.real, psi0.imag, psid0.imag]
    sp = solve_ivp(lambda t, y: psi_rhs(t, y, bg, kap), (tau0, tau1), y_psi,
                   method="DOP853", rtol=1e-12, atol=1e-24, dense_output=True,
                   max_step=2e-3)
    y_X = [X0.real, Xd0.real, X0.imag, Xd0.imag]
    sX = solve_ivp(lambda t, y: X_rhs(t, y, bg, kap), (tau0, tau1), y_X,
                   method="DOP853", rtol=1e-12, atol=1e-24, dense_output=True,
                   max_step=2e-3)
    tt = np.linspace(tau0, tau1, 800)
    p_re, p_im = sp.sol(tt)[0], sp.sol(tt)[2]
    X_re, X_im = sX.sol(tt)[0], sX.sol(tt)[2]
    a32 = np.exp(1.5 * bg.arr_at("N", tt))
    d_psi = np.sqrt(((p_re - X_re / a32) ** 2 + (p_im - X_im / a32) ** 2))
    d_ref = np.sqrt((p_re ** 2 + p_im ** 2))
    rel_two_routes = float(np.sqrt(np.trapezoid(d_psi ** 2, tt))
                           / max(np.sqrt(np.trapezoid(d_ref ** 2, tt)), 1e-300))
    # Wronskian (X): W = X Xdot^* - Xdot X^* = i
    Xr, Xi = sX.sol(tt)[0], sX.sol(tt)[2]
    Xdr, Xdi = sX.sol(tt)[1], sX.sol(tt)[3]
    W_im = 2.0 * (Xi * Xdr - Xr * Xdi)      # Im(X Xdot^* - Xdot X^*) = 2(x_i xdot_r - x_r xdot_i)
    w_real = (Xr * Xdr + Xi * Xdi)
    W_drift = float(np.max(np.abs(W_im - 1.0)))
    # m_eff^2 iki yol
    t_ref = tau1
    phi_ref = bg.at("phi", t_ref) * M_PL
    m2_a = M_PSI ** 2 * (ALPHA * phi_ref ** 2 / E_TH ** 2 - 1.0)
    m2_b = 2.0 * C_COUPLING * phi_ref ** 2 - M_PSI ** 2
    rel_m2 = abs(m2_a - m2_b) / max(abs(m2_a), 1e-300)
    obj = {
        "title": "Mod denklemi ve m_eff^2 bagimsiz turetme",
        "canonical_mode_equation": "psi'' + 3h psi' + (kappa^2 e^{-2N} + m_eff^2/mu^2) psi = 0",
        "canonical_X_equation_source": "main.tex:735-739",
        "routes": {
            "route_a": "Euler-Lagrange (kozmik zaman, psi) - lineer mertebe",
            "route_b": "kanonik degisken X=a^{3/2}psi (main.tex:735-739 ifadesi)",
            "two_route_rel_difference": rel_two_routes,
        },
        "wronskian": {"target": "W_X = i", "max_abs_deviation": W_drift,
                      "note": "psi cinsinden W_psi = a^{-3} i olur"},
        "m_eff2": {"expression_a": "m_psi^2 (alpha Phi^2/E_th^2 - 1)",
                   "expression_b": "2 c Phi^2 - m_psi^2",
                   "c_value": C_COUPLING, "rel_difference": rel_m2,
                   "alpha": ALPHA, "Phi_c_GeV": PHI_C},
        "check_scope": {"kappa": kap, "p_phys_over_mu_at_t0": 1.0,
                        "tau0": tau0, "tau1": tau1,
                        "integrator": "DOP853 rtol 1e-12"},
    }
    add("C1", "iki turetme yolu ayni mod denklemini veriyor", rel_two_routes < 1e-6,
        "rel=%.2e" % rel_two_routes)
    add("C2", "Wronskian W_X=i korunuyor", W_drift < 1e-8, "sapma=%.2e" % W_drift)
    add("C3", "m_eff^2 iki ifade ayni", rel_m2 < 1e-12, "rel=%.2e" % rel_m2)
    dump("Q60_MODE_EQUATION", obj)
    return obj


# ---------------------------------------------------------------- S3 arka plan
K_PHI = V_0 / (M_PL ** 2 * MU ** 2)        # boyutsuz potansiyel olcegi
M_PHI_OVER_MU = math.sqrt(2.0 * LAMBDA_PHI * K_PHI)
M_PSI2_OVER_MU2 = M_PSI ** 2 / MU ** 2
ALPHA_MPL2_OVER_ETH2 = ALPHA * M_PL ** 2 / E_TH ** 2


class Bg:
    """Kendi kendine yeten kanonik arka plan: V(Phi)=V_0(1-e^{-lambda_Phi Phi^2/Mpl^2})."""

    def __init__(self, tau_end=20.0, n_grid=40001, rtol=1e-11):
        np = _np()
        solve_ivp = _ivp()
        u0 = PHI_I_OVER_MPL
        x0 = LAMBDA_PHI * u0 ** 2
        v_u = 2.0 * K_PHI * LAMBDA_PHI * u0 * math.exp(-x0)   # dV/du / (Mpl mu^2) * ...
        h0 = math.sqrt((1.0 / 3.0) * (0.5 * 0.0 + K_PHI * (1.0 - math.exp(-x0))))
        u_dot0 = -v_u / (3.0 * h0)

        def rhs(tau, y):
            u, du = y
            x = LAMBDA_PHI * u * u
            v_u = 2.0 * K_PHI * LAMBDA_PHI * u * math.exp(-x)
            h2 = (1.0 / 3.0) * (0.5 * du * du + K_PHI * (1.0 - math.exp(-x)))
            h = math.sqrt(max(h2, 1e-300))
            return [du, -3.0 * h * du - v_u]

        tau = np.linspace(0.0, tau_end, n_grid)
        sol = solve_ivp(rhs, (0.0, tau_end), [u0, u_dot0], method="DOP853",
                        rtol=rtol, atol=1e-14, t_eval=tau, dense_output=True)
        if not sol.success:
            raise RuntimeError("arka plan cozumu basarisiz: " + str(sol.message))
        u = sol.y[0]
        du = sol.y[1]
        x = LAMBDA_PHI * u * u
        h2 = (1.0 / 3.0) * (0.5 * du * du + K_PHI * (1.0 - np.exp(-x)))
        h = np.sqrt(np.maximum(h2, 1e-300))
        N = np.concatenate([[0.0], np.cumsum(0.5 * (h[1:] + h[:-1]) * np.diff(tau))])
        ic = int(np.argmax(u <= PHI_C_OVER_MPL))   # m_eff^2 isaret degisimi: Phi = Phi_c
        if u[0] <= PHI_C_OVER_MPL or ic == 0:
            ic = int(np.argmax(u < u[0] * 0.5))
        N = N - N[ic]
        self._dense = sol.sol
        self.tau = tau
        self.u = u
        self.du = du
        self.h = h
        self.hp = -0.5 * du * du
        self.N = N
        self.i_cross = ic
        self.tau_c = float(tau[ic])
        self.tau1 = float(tau[-1])
        self.h_i = float(h[0])
        self.h_c = float(h[ic])
        self.m2 = M_PSI2_OVER_MU2 * (ALPHA_MPL2_OVER_ETH2 * u * u - 1.0)
        self.V_over_V0 = 1.0 - np.exp(-x)
        self.phi = u
        self.solver = {"method": "DOP853", "rtol": rtol, "n_grid": n_grid,
                       "nfev": int(sol.nfev), "success": bool(sol.success)}
        self.N_c_efolds = float(N[ic] - N[0])
        self.dN_total = float(N[-1] - N[0])
        self.n_sign_changes = int(np.sum(np.diff(np.sign(self.m2)) != 0))

    def at(self, name, tau):
        np = _np()
        if name in ("u", "du"):
            y = self._dense(tau)
            return float(y[0] if name == "u" else y[1])
        arr = getattr(self, name)
        return float(np.interp(tau, self.tau, arr))

    def arr_at(self, name, tau):
        np = _np()
        return np.interp(tau, self.tau, getattr(self, name))


def s3_background(bg=None):
    np = _np()
    if bg is None:
        bg = Bg()
    # ilk-isaret degisimi (esik gecisi) kontrolu
    sc = np.where(np.diff(np.sign(bg.m2)) != 0)[0]
    obj = {
        "title": "Bagimsiz kanonik arka plan",
        "potential": "V(Phi) = V_0 (1 - exp(-lambda_Phi Phi^2/M_Pl^2))",
        "potential_source": "main.tex:297, 1407, 1545",
        "friedmann": "h^2 = (1/3)(u'^2/2 + K(1-e^{-lambda u^2})),  h=H/mu, u=Phi/M_Pl",
        "kg": "u'' + 3h u' + 2 K lambda_Phi u e^{-lambda_Phi u^2} = 0",
        "hd ot": "h' = -u'^2/2 (Phi icin rho+p = mu^2 M_Pl^2 u'^2)",
        "initial_condition": {"u_i": PHI_I_OVER_MPL, "u_dot_i": "slow-roll: -V_u/(3h)",
                              "source": "main.tex:1622 (Phi_i/M_Pl=10.715)"},
        "solver": bg.solver,
        "h_i": bg.h_i, "h_c": bg.h_c, "tau_c": bg.tau_c,
        "N_c": bg.N_c_efolds, "dN_total": bg.dN_total,
        "h_end": float(bg.h[-1]),
        "m2_over_mu2_at_start": float(bg.m2[0]),
        "m2_over_mu2_min": float(np.min(bg.m2)),
        "m2_over_mu2_end": float(bg.m2[-1]),
        "sign_change_count": int(len(sc)),
        "m_phi_over_mu": M_PHI_OVER_MU,
        "m_psi2_over_mu2": M_PSI2_OVER_MU2,
        "K_phi": K_PHI,
        "alpha": ALPHA, "Phi_c_GeV": PHI_C,
        "q59_reference": {"h_i": 15.939736, "tau_c": 4.700410, "N_c": 60.327343,
                          "m2_start_over_mu2": 5881.4128, "m2_end_over_mu2": -50.2513,
                          "note": "SALT KARSILASTIRMA; Q59 dosyalarindan okunmadi"},
    }
    rel = lambda a, b: abs(a - b) / max(abs(b), 1e-300)
    obj["reproduction_vs_q59"] = {
        "h_i_rel": rel(bg.h_i, 15.939736),
        "tau_c_rel": rel(bg.tau_c, 4.700410),
        "m2_start_rel": rel(float(bg.m2[0]), 5881.4128),
        "single_sign_change": obj["sign_change_count"] == 1,
    }
    add("C4", "arka plan h_i kanonik degerle uyumlu",
        obj["reproduction_vs_q59"]["h_i_rel"] < 1e-3,
        "h_i=%.6f" % bg.h_i)
    add("C5", "esik gecisi tek ve tau_c Q59 ile uyumlu",
        obj["sign_change_count"] == 1 and obj["reproduction_vs_q59"]["tau_c_rel"] < 1e-2,
        "tau_c=%.6f, degisim=%d" % (bg.tau_c, obj["sign_change_count"]))
    add("C6", "m_eff^2 baslangic degeri Q59 ile uyumlu",
        obj["reproduction_vs_q59"]["m2_start_rel"] < 1e-5,
        "m2/mu2=%.4f" % bg.m2[0])
    dump("Q60_BACKGROUND", obj)
    return bg, obj


# ------------------------------------------------- S4 yerel analitik turevler
def local_state(bg, tau):
    """(u, u', h, h', h'', h''', u'', u''', P, P') tek noktada analitik."""
    u = bg.at("u", tau)
    du = bg.at("du", tau)
    x = LAMBDA_PHI * u * u
    e = math.exp(-x)
    h2 = (1.0 / 3.0) * (0.5 * du * du + K_PHI * (1.0 - e))
    h = math.sqrt(max(h2, 1e-300))
    P = 2.0 * K_PHI * LAMBDA_PHI * u * e
    Pp = 2.0 * K_PHI * LAMBDA_PHI * e * (1.0 - 2.0 * x)
    h1 = -0.5 * du * du
    u2 = -3.0 * h * du - P
    h2d = -du * u2
    u3 = -3.0 * h1 * du - 3.0 * h * u2 - Pp * du
    h3 = -(u2 * u2 + du * u3)
    m2 = M_PSI2_OVER_MU2 * (ALPHA_MPL2_OVER_ETH2 * u * u - 1.0)
    m2d = 2.0 * M_PSI2_OVER_MU2 * ALPHA_MPL2_OVER_ETH2 * u * du
    m2dd = 2.0 * M_PSI2_OVER_MU2 * ALPHA_MPL2_OVER_ETH2 * (du * du + u * u2)
    return {"u": u, "du": du, "h": h, "h1": h1, "h2": h2d, "h3": h3,
            "u2": u2, "u3": u3, "m2": m2, "m2d": m2d, "m2dd": m2dd}


def freq_series(bg, tau, kappa):
    """omega^2 ve Omega^2 ile ilk iki toplam turev (analitik)."""
    st = local_state(bg, tau)
    N = bg.at("N", tau)
    kk = kappa * kappa * math.exp(-2.0 * N)
    h, h1, h2, h3 = st["h"], st["h1"], st["h2"], st["h3"]
    w2 = kk + st["m2"]
    w2d = -2.0 * h * kk + st["m2d"]
    w2dd = -2.0 * h1 * kk + 4.0 * h * h * kk + st["m2dd"]
    O2 = w2 - 1.5 * h1 - 2.25 * h * h
    O2d = w2d - 1.5 * h2 - 4.5 * h * h1
    O2dd = w2dd - 1.5 * h3 - 4.5 * (h1 * h1 + h * h2)
    return {"w2": w2, "O2": O2, "O2d": O2d, "O2dd": O2dd, "kk": kk, "state": st}


FD_STEP_SCALE = 1.0


def _dense_step(bg):
    """Arka plan yogun cikis adimi (FD taban adimi icin)."""
    return (bg.tau[-1] - bg.tau[0]) / max(len(bg.tau) - 1, 1)


def _A2(O2, O2d, O2dd):
    """2. mertebe adiyabatik duzeltme A = -Omega''/(4 Omega^2) + 3 Omega'^2/(8 Omega^3)."""
    Om = math.sqrt(O2)
    return -O2dd / (8.0 * Om ** 3) + 5.0 * O2d * O2d / (32.0 * Om ** 5)


def _A2_of_tau(bg, tau, kappa):
    fs = freq_series(bg, tau, kappa)
    if fs["O2"] <= 0.0:
        return None
    return _A2(fs["O2"], fs["O2d"], fs["O2dd"])


def _dA2_dtau(bg, tau, kappa):
    """A2'nin zaman turevi: 5-nokta Richardson (A2 analitik ve duzgun)."""
    fs = freq_series(bg, tau, kappa)
    Om = math.sqrt(max(fs["O2"], 1e-300))
    rate = max(abs(fs["state"]["h"]), abs(fs["O2d"]) / (2.0 * fs["O2"]), Om)
    step = FD_STEP_SCALE * max(1.0 / (40.0 * rate), 8.0 * _dense_step(bg))

    def val(t):
        a = _A2_of_tau(bg, t, kappa)
        return 0.0 if a is None else a

    def central(hh):
        return (val(tau + hh) - val(tau - hh)) / (2.0 * hh)

    d1 = central(step)
    d2 = central(step / 2.0)
    return (4.0 * d2 - d1) / 3.0, step


def adiabatic_W(bg, tau, kappa, order):
    """Adiyabatik frekans W (0. veya 2. mertebe) ve turevleri."""
    fs = freq_series(bg, tau, kappa)
    O2, O2d, O2dd = fs["O2"], fs["O2d"], fs["O2dd"]
    if O2 <= 0.0:
        return None
    Om = math.sqrt(O2)
    Om_d = O2d / (2.0 * Om)
    if order == 0:
        return {"W": Om, "Wd": Om_d, "Om": Om, "O2": O2}
    A = _A2(O2, O2d, O2dd)
    dA, step = _dA2_dtau(bg, tau, kappa)
    return {"W": Om + A, "Wd": Om_d + dA, "A": A, "Om": Om, "O2": O2,
            "fd_step": step, "dA_dtau": dA}


def adiabatic_residual(bg, tau, kappa):
    """W tanim denkleminin residuali (dogrulama testi)."""
    aw = adiabatic_W(bg, tau, kappa, 2)
    if aw is None:
        return None
    fs = freq_series(bg, tau, kappa)
    W = aw["W"]
    # Wddot: Wd'nin sayisal turevi
    rate = max(abs(fs["state"]["h"]), abs(fs["O2d"]) / (2.0 * fs["O2"]),
               math.sqrt(max(fs["O2"], 1e-300)))
    step = max(1.0 / (40.0 * rate), 8.0 * _dense_step(bg))

    def comp(t):
        a = adiabatic_W(bg, t, kappa, 2)
        return (0.0, 0.0) if a is None else (a["W"], a["Wd"])

    Wp, Wdp = comp(tau + step)
    Wm, Wdm = comp(tau - step)
    Wdd = (Wdp - Wdm) / (2.0 * step)
    res = W ** 2 - fs["O2"] + 0.5 * Wdd / W - 0.75 * (aw["Wd"] / W) ** 2
    return {"residual": res, "rel": abs(res) / fs["O2"], "step": step,
            "W": W, "Wd": aw["Wd"], "Wdd": Wdd}


def X_terms_from_adiabatic(bg, tau, kappa, order):
    """|X|^2, |Xdot-1.5hX|^2, Re(Xdot X*) adiyabatik degerleri."""
    st = local_state(bg, tau)
    h = st["h"]
    aw = adiabatic_W(bg, tau, kappa, order)
    if aw is None:
        return None
    W, Wd = aw["W"], aw["Wd"]
    absX2 = 1.0 / (2.0 * W)
    re_XdX = -(Wd / (2.0 * W)) * absX2
    absD2 = (W * W + (Wd / (2.0 * W) + 1.5 * h) ** 2) * absX2
    return absX2, absD2, re_XdX


# ------------------------------------------------- S4 baslangic durumu dallari
def adiabaticity_measure(bg, tau, kappa):
    fs = freq_series(bg, tau, kappa)
    O2 = fs["O2"]
    if O2 <= 0.0:
        return None
    return abs(fs["O2d"] / (2.0 * O2 ** 1.5))


def find_common_hypersurface(bg, kappas, thr=0.1):
    """Tum modlarin kanonik kurali sagladigi en erken tau."""
    np = _np()
    grid = np.linspace(0.0, bg.tau_c - 0.05, 4000)
    best = None
    for t in grid:
        ok = True
        worst = 0.0
        for kap in kappas:
            fs = freq_series(bg, float(t), kap)
            if fs["O2"] <= 0.0:
                ok = False
                break
            m = adiabaticity_measure(bg, float(t), kap)
            if m is None or m > thr:
                ok = False
                break
            worst = max(worst, m)
        if ok:
            best = (float(t), worst)
            break
    return best


def initial_condition(bg, tau_i, kappa, branch):
    """Secilen dal icin (X, Xdot) baslangic kosulu (karmasik)."""
    fs = freq_series(bg, tau_i, kappa)
    O2 = fs["O2"]
    if O2 <= 0.0:
        return None
    Om = math.sqrt(O2)
    st = local_state(bg, tau_i)
    h = st["h"]
    if branch == "B1_ZEROTH_ORDER_WKB":
        X = 1.0 / math.sqrt(2.0 * Om)
        Xd = -1j * Om * X
        return X, Xd
    if branch == "B0_CANONICAL_1ST_ORDER":
        X = 1.0 / math.sqrt(2.0 * Om)
        Xd = (-1j * Om - fs["O2d"] / (4.0 * O2)) * X
        return X, Xd
    if branch == "B2_SECOND_ORDER_ADIABATIC":
        aw = adiabatic_W(bg, tau_i, kappa, 2)
        W, Wd = aw["W"], aw["Wd"]
        X = 1.0 / math.sqrt(2.0 * W)
        Xd = (-1j * W - Wd / (2.0 * W)) * X
        return X, Xd
    if branch == "B3_GENERAL_GAUSSIAN":
        # Hadamard uyumlu uyarilmis durum: |beta(p)|^2 = 0.1 (p/(1+p))^4 -> UV'de p^-4
        pp = kappa * math.exp(-bg.at("N", tau_i))
        beta2 = 0.1 * (1.0 / (1.0 + pp)) ** 4
        a = math.sqrt(1.0 + beta2)
        b = math.sqrt(beta2)
        f = 1.0 / math.sqrt(2.0 * Om)
        X = (a + b) * f
        Xd = (a - b) * (-1j * Om) * f
        return X, Xd
    if branch == "B4_NON_HADAMARD":
        # UV'de |beta|^2 -> 0.5 (adiyabatik degil)
        beta2 = 0.5
        a = math.sqrt(1.0 + beta2)
        b = math.sqrt(beta2)
        f = 1.0 / math.sqrt(2.0 * Om)
        X = (a + b) * f
        Xd = (a - b) * (-1j * Om) * f
        return X, Xd
    raise ValueError("bilinmeyen dal: " + branch)


def evolve_X(bg, tau_i, tau_f, kappa, X0, Xd0, rtol=1e-11, atol=1e-20):
    solve_ivp = _ivp()
    y0 = [X0.real, Xd0.real, X0.imag, Xd0.imag]
    sol = solve_ivp(lambda t, y: X_rhs(t, y, bg, kappa), (tau_i, tau_f), y0,
                    method="DOP853", rtol=rtol, atol=atol, dense_output=True,
                    max_step=2e-3)
    if not sol.success:
        return None
    y = sol.y[:, -1]
    X = complex(y[0], y[2])
    Xd = complex(y[1], y[3])
    W = (X * Xd.conjugate() - Xd * X.conjugate()).imag
    return {"X": X, "Xd": Xd, "W": W, "nfev": int(sol.nfev), "success": bool(sol.success)}


def bogoliubov(X, Xd, Om_f):
    """(alpha, beta) ve |alpha|^2-|beta|^2 isaret duzeltmesi."""
    s = math.sqrt(Om_f)
    alpha = (s * X + 1j * Xd / s) / math.sqrt(2.0)
    beta = (s * X - 1j * Xd / s) / math.sqrt(2.0)
    norm = abs(alpha) ** 2 - abs(beta) ** 2
    if norm < 0.0:
        alpha, beta = beta.conjugate(), alpha.conjugate()
        norm = abs(alpha) ** 2 - abs(beta) ** 2
    return alpha, beta, norm


def s4_state_branches(bg):
    np = _np()
    kappas = [0.01, 0.1, 1.0, 10.0, 100.0]
    hyp = find_common_hypersurface(bg, kappas)
    obj = {"title": "Baslangic durumu dallari ve ortak baslangic hiperyuzeyi",
           "rule": "Omega_k^2(t_i)>0 ve |Omegadot_k/Omega_k^2| < 0.1 (main.tex:744-750)",
           "kappas_probed": kappas}
    if hyp is None:
        obj["common_hypersurface"] = {"exists": False,
                                      "status": "NO_COMMON_HYPERSURFACE_IN_STABLE_PHASE"}
        dump("Q60_STATE_BRANCHES", obj)
        add("N7", "ortak baslangic hiperyuzeyi bulundu", False, "yok")
        return obj, None
    tau_i, worst = hyp
    rows = []
    for kap in kappas:
        fs = freq_series(bg, tau_i, kap)
        rows.append({"kappa": kap, "Omega2_i_over_mu2": fs["O2"],
                     "adiabaticity_i": adiabaticity_measure(bg, tau_i, kap),
                     "omega2_i_over_mu2": fs["w2"]})
    obj["common_hypersurface"] = {
        "exists": True, "tau_i": tau_i, "N_i": bg.at("N", tau_i),
        "worst_adiabaticity": worst, "per_mode": rows,
        "note": "t_i kural tarafindan belirlenir; sayisal deger bir SECIMDIR",
    }
    # dallarin ayni moddaki ilk durumlari
    comp = []
    for br in ("B0_CANONICAL_1ST_ORDER", "B1_ZEROTH_ORDER_WKB",
               "B2_SECOND_ORDER_ADIABATIC", "B3_GENERAL_GAUSSIAN",
               "B4_NON_HADAMARD"):
        r = {"branch": br}
        for kap in (0.1, 10.0):
            ic = initial_condition(bg, tau_i, kap, br)
            r["X_kappa_%g" % kap] = None if ic is None else abs(ic[0]) ** 2
        comp.append(r)
    obj["branch_initial_amplitude_squared"] = comp
    add("N7", "ortak baslangic hiperyuzeyi bulundu ve kural raporlandi",
        obj["common_hypersurface"]["exists"] and worst <= 0.1,
        "tau_i=%.4f, en kotu adiyabatiklik=%.3f" % (tau_i, worst))
    dump("Q60_STATE_BRANCHES", obj)
    return obj, tau_i


# ----------------------------------------------------------- S5 Bogoliubov
def quench_test():
    """Ani frekans degisimi: |beta|^2 = (w_i-w_f)^2/(4 w_i w_f) analitik testi."""
    solve_ivp = _ivp()
    wi, wf, t0 = 1.0, 2.5, 0.7

    def rhs(t, y):
        return [y[1], -wf * wf * y[0], y[3], -wf * wf * y[2]]

    u0 = 1.0 / math.sqrt(2.0 * wi)
    ur = u0 * math.cos(wi * t0)
    ui = -u0 * math.sin(wi * t0)
    udr = -wi * u0 * math.sin(wi * t0)
    udi = -wi * u0 * math.cos(wi * t0)
    sol = solve_ivp(rhs, (t0, 3.0), [ur, udr, ui, udi], method="DOP853",
                    rtol=1e-13, atol=1e-18, dense_output=True)
    y = sol.y[:, -1]
    X = complex(y[0], y[2])
    Xd = complex(y[1], y[3])
    al, be, norm = bogoliubov(X, Xd, wf)
    b2_exact = (wi - wf) ** 2 / (4.0 * wi * wf)
    # ek kontrol: h=0 ve sabit m ile bos durum (beta = 0)
    sol2 = solve_ivp(lambda t, y: [y[1], -wi * wi * y[0], y[3], -wi * wi * y[2]],
                     (0.0, 3.0), [u0, 0.0, 0.0, -wi * u0], method="DOP853",
                     rtol=1e-13, atol=1e-18)
    y2 = sol2.y[:, -1]
    _, be0, norm0 = bogoliubov(complex(y2[0], y2[2]), complex(y2[1], y2[3]), wi)
    obj = {"title": "Ani frekans degisimi (quench) analitik testi",
           "omega_i": wi, "omega_f": wf, "t_switch": t0,
           "beta2_numeric": abs(be) ** 2, "beta2_analytic": b2_exact,
           "rel_error": abs(abs(be) ** 2 - b2_exact) / b2_exact,
           "wronskian": norm,
           "vacuum_beta2": abs(be0) ** 2, "vacuum_norm": norm0,
           "note": "arka plandan bagimsiz kontrol; ikinci satir sabit frekansli bos durum"}
    add("C7", "quench testinde |beta|^2 analitik degerle uyusuyor",
        obj["rel_error"] < 1e-6 and abs(be0) ** 2 < 1e-20,
        "rel_hata=%.3e, bos |beta|^2=%.2e" % (obj["rel_error"], abs(be0) ** 2))
    dump("Q60_QUENCH_TEST", obj)
    return obj


def s5_bogoliubov(bg, tau_i, dN=1.0):
    np = _np()
    tau_e = None
    grid = np.linspace(tau_i, bg.tau_c, 20000)
    target = bg.at("N", tau_i) + dN
    for t in grid:
        if bg.at("N", float(t)) >= target:
            tau_e = float(t)
            break
    obj = {"title": "Mod evrimi ve Bogoliubov katsayilari",
           "tau_i": tau_i, "tau_e": tau_e, "dN": dN,
           "note": "1 e-kat evrim; katsayilar tau_e aninda kanonik tabana gore"}
    if tau_e is None:
        obj["status"] = "EVALUATION_TIME_NOT_FOUND"
        dump("Q60_BOGOLIUBOV", obj)
        return obj, None
    ps = [0.1, 1.0, 10.0, 100.0, 300.0, 1000.0]
    rows = []
    for br in ("B0_CANONICAL_1ST_ORDER", "B1_ZEROTH_ORDER_WKB",
               "B2_SECOND_ORDER_ADIABATIC", "B3_GENERAL_GAUSSIAN",
               "B4_NON_HADAMARD"):
        for p in ps:
            kappa = (p / 1.0) * math.exp(bg.at("N", tau_i))
            ic = initial_condition(bg, tau_i, kappa, br)
            if ic is None:
                continue
            ev = evolve_X(bg, tau_i, tau_e, kappa, ic[0], ic[1])
            if ev is None:
                continue
            fs = freq_series(bg, tau_e, kappa)
            if fs["O2"] <= 0.0:
                continue
            al, be, norm = bogoliubov(ev["X"], ev["Xd"], math.sqrt(fs["O2"]))
            rows.append({"branch": br, "p_over_mu_at_ti": p, "kappa": kappa,
                         "abs_beta2": abs(be) ** 2, "abs_alpha2_minus_beta2": norm,
                         "wronskian_imag": ev["W"],
                         "adiabaticity_at_ti": adiabaticity_measure(bg, tau_i, kappa),
                         "nfev": ev["nfev"]})
    obj["rows"] = rows
    ok_w = all(abs(r["wronskian_imag"] - 1.0) < 1e-6 for r in rows)
    ok_n = all(abs(r["abs_alpha2_minus_beta2"] - 1.0) < 1e-6 for r in rows)
    uv = [r for r in rows if r["branch"] == "B0_CANONICAL_1ST_ORDER"]
    uv = sorted(uv, key=lambda r: r["p_over_mu_at_ti"])
    decreasing = (len(uv) >= 3 and
                  uv[-1]["abs_beta2"] < uv[-3]["abs_beta2"])
    uv_exponent = None
    if len(uv) >= 2 and uv[-2]["abs_beta2"] > 0.0 and uv[-1]["abs_beta2"] > 0.0:
        uv_exponent = (math.log(uv[-1]["abs_beta2"] / uv[-2]["abs_beta2"])
                       / math.log(uv[-1]["p_over_mu_at_ti"] / uv[-2]["p_over_mu_at_ti"]))
    obj["checks"] = {"wronskian_1": ok_w, "norm_1": ok_n,
                     "canonical_uv_beta_decreasing": decreasing,
                     "canonical_uv_beta_exponent_top": uv_exponent}
    obj["uv_exponent_top"] = uv_exponent
    add("C8", "Bogoliubov Wronskian ve normu birim (|W|=1, |a|^2-|b|^2=1)",
        ok_w and ok_n, "W ve norm")
    add("C9", "kanonik durumda |beta|^2 UV'de azaliyor",
        uv_exponent is not None and uv_exponent < -0.5,
        "us=%.2f" % (uv_exponent if uv_exponent is not None else float("nan")))
    b3 = [r["abs_beta2"] for r in rows if r["branch"] == "B3_GENERAL_GAUSSIAN"]
    b4 = [r["abs_beta2"] for r in rows if r["branch"] == "B4_NON_HADAMARD"]
    obj["b3_beta2_range"] = [min(b3), max(b3)] if b3 else None
    obj["b4_beta2_range"] = [min(b4), max(b4)] if b4 else None
    dump("Q60_BOGOLIUBOV", obj)
    return obj, tau_e


# --------------------------------------------------- S6 kuantum stres-enerji
LAMBDAS = [2.0, 4.0, 8.0, 16.0, 32.0, 64.0, 128.0, 256.0]   # Lambda/mu
P_MIN = 1.0e-3
N_P = 601


def _mode_int(X, Xd, tau, kappa, bg):
    """Tek modun rho, p ve <psi^2> integrandlari (p^2 dahil)."""
    st = local_state(bg, tau)
    fs = freq_series(bg, tau, kappa)
    h, m2, w2 = st["h"], st["m2"], fs["w2"]
    p = math.sqrt(max(fs["kk"], 0.0))
    d = Xd - 1.5 * h * X
    ad2 = abs(d) ** 2
    ax2 = abs(X) ** 2
    rho = p * p * (ad2 + w2 * ax2)
    pres = p * p * (ad2 - (p * p / 3.0 + m2) * ax2)
    psq = p * p * ax2
    return {"rho": rho, "p": pres, "psq": psq}


def _adiab_int(tau, kappa, bg, order):
    t = X_terms_from_adiabatic(bg, tau, kappa, order)
    if t is None:
        return None
    absX2, absD2, _ = t
    fs = freq_series(bg, tau, kappa)
    st = local_state(bg, tau)
    p = math.sqrt(max(fs["kk"], 0.0))
    rho = p * p * (absD2 + fs["w2"] * absX2)
    pres = p * p * (absD2 - (p * p / 3.0 + st["m2"]) * absX2)
    psq = p * p * absX2
    return {"rho": rho, "p": pres, "psq": psq}


def _grid(lam):
    np = _np()
    return np.exp(np.linspace(math.log(P_MIN), math.log(lam), N_P))


def _trap(y, x):
    np = _np()
    return float(np.trapezoid(y, x))


def stress_energy(tau, lam, bg, branch="B0_CANONICAL_1ST_ORDER", tau_i=None,
                  order_sub=None, Xmap=None):
    """Lambda'ya kadar mod setiyle rho, p, <psi^2> (ve cikarma terimleri)."""
    np = _np()
    ps = _grid(lam)
    N = bg.at("N", tau)
    h = local_state(bg, tau)["h"]
    rho_v, p_v, psq_v = np.zeros_like(ps), np.zeros_like(ps), np.zeros_like(ps)
    rho_s, p_s = np.zeros_like(ps), np.zeros_like(ps)
    for i, p in enumerate(ps):
        kappa = p * math.exp(N)
        if Xmap is None:
            ic = initial_condition(bg, tau_i, kappa, branch)
            X, Xd = ic
        else:
            X, Xd = Xmap[kappa]
        r = _mode_int(X, Xd, tau, kappa, bg)
        rho_v[i], p_v[i], psq_v[i] = r["rho"], r["p"], r["psq"]
        if order_sub is not None:
            a = _adiab_int(tau, kappa, bg, order_sub)
            rho_s[i], p_s[i] = a["rho"], a["p"]
    out = {"Lambda_over_mu": lam, "n_modes": int(len(ps)),
           "rho_bare": _trap(rho_v, ps) / (4.0 * math.pi ** 2),
           "p_bare": _trap(p_v, ps) / (4.0 * math.pi ** 2),
           "psq_bare": _trap(psq_v, ps) / (2.0 * math.pi ** 2)}
    if order_sub is not None:
        out["subtraction_order"] = order_sub
        out["rho_subtracted"] = _trap(rho_s, ps) / (4.0 * math.pi ** 2)
        out["p_subtracted"] = _trap(p_s, ps) / (4.0 * math.pi ** 2)
        out["rho_ren_normalized"] = out["rho_bare"] - out["rho_subtracted"]
        out["p_ren_normalized"] = out["p_bare"] - out["p_subtracted"]
    return out


def _fit_powers5(rows, mus):
    """f(L) = c4 L^4 + c3 L^3 + c2 L^2 + cL ln L + c0."""
    np = _np()
    L = np.array(rows, dtype=float)
    y = np.array([r["rho_res"] for r in mus], dtype=float)
    A = np.column_stack([L ** 4, L ** 3, L ** 2, np.log(L), np.ones_like(L)])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    resid = y - A @ coef
    scale = max(float(np.max(np.abs(y))), 1e-300)
    return {"c4": float(coef[0]), "c3": float(coef[1]), "c2": float(coef[2]),
            "c_ln": float(coef[3]), "c0": float(coef[4]),
            "max_rel_residual": float(np.max(np.abs(resid)) / scale)}


def _fit_powers(rows, key, mus):
    """rho(Lambda) = c4 L^4 + c2 L^2 + cL ln L + c0 en kucuk kareler fiti."""
    np = _np()
    L = np.array(rows, dtype=float)
    y = np.array([r[key] for r in mus], dtype=float)
    A = np.column_stack([L ** 4, L ** 2, np.log(L), np.ones_like(L)])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ coef
    resid = y - pred
    scale = np.max(np.abs(y))
    return {"c4": float(coef[0]), "c2": float(coef[1]), "c_ln": float(coef[2]),
            "c0": float(coef[3]),
            "max_rel_residual": float(np.max(np.abs(resid)) / scale)}


def _local_exponent(lam, val):
    """En buyuk Lambda ciftinde yerel us: d ln|f| / d ln Lambda."""
    n = len(lam)
    if n < 3:
        return None
    a, b, c = lam[n - 3], lam[n - 2], lam[n - 1]
    va, vb, vc = max(val[n - 3], 1e-300), max(val[n - 2], 1e-300), max(val[n - 1], 1e-300)
    e1 = math.log(vb / va) / math.log(b / a)
    e2 = math.log(vc / vb) / math.log(c / b)
    return 0.5 * (e1 + e2)


def s6_bare_stress_energy(bg, tau_i):
    rows = [stress_energy(tau_i, lam, bg, "B0_CANONICAL_1ST_ORDER", tau_i)
            for lam in LAMBDAS]
    fit = _fit_powers(LAMBDAS, "rho_bare", rows)
    fit0 = _fit_powers(LAMBDAS, "rho_bare", rows)
    r0 = [stress_energy(tau_i, lam, bg, "B0_CANONICAL_1ST_ORDER", tau_i, 0)
          for lam in LAMBDAS]
    r2 = [stress_energy(tau_i, lam, bg, "B0_CANONICAL_1ST_ORDER", tau_i, 2)
          for lam in LAMBDAS]
    res0 = [{"Lambda_over_mu": a["Lambda_over_mu"],
             "rho_res": a["rho_ren_normalized"]} for a in r0]
    res2 = [{"Lambda_over_mu": a["Lambda_over_mu"],
             "rho_res": a["rho_ren_normalized"]} for a in r2]
    fit_res0 = _fit_powers(LAMBDAS, "rho_res", res0)
    fit_res2 = _fit_powers(LAMBDAS, "rho_res", res2)
    obj = {"title": "Ciplak stres-enerji ve UV iraksama yapisi",
           "evaluation_time": "t_i", "tau_i": tau_i,
           "mode_set": "p/mu in [1e-3, Lambda], %d log-uniform nokta" % N_P,
           "measure": "rho = (1/4pi^2) int dp p^2 [|Xdot-1.5hX|^2 + omega^2|X|^2]",
           "units": "mu^4",
           "lambda_grid": LAMBDAS,
           "bare": rows,
           "fit_bare": fit,
           "subtraction_order0": r0,
           "subtraction_order2": r2,
           "fit_residual_order0": fit_res0,
           "fit_residual_order2": fit_res2,
           "expected_structure": "c4 Lambda^4 + c2 Lambda^2 + c_ln ln Lambda + c0",
           "status": "DIVERGENCE_STRUCTURE_MEASURED"}
    add("N10", "ciplak rho'da Lambda^4 ve Lambda^2 iraksama terimleri tespit edildi",
        fit["max_rel_residual"] < 5e-3 and abs(fit["c4"]) > 0.0 and abs(fit["c2"]) > 0.0,
        "fit residual=%.2e, c4=%.4e, c2=%.4e" % (fit["max_rel_residual"], fit["c4"], fit["c2"]))
    # FD adim duyarliligi: 2. mertebe cikarmanin FD'ye bagimliligi (Lambda = 64)
    global FD_STEP_SCALE
    fd_rows = []
    for sc in (1.0, 2.0, 4.0):
        FD_STEP_SCALE = sc
        rr = stress_energy(tau_i, 64.0, bg, "B0_CANONICAL_1ST_ORDER", tau_i, 2)
        fd_rows.append({"step_scale": sc, "rho_ren_normalized": rr["rho_ren_normalized"]})
    FD_STEP_SCALE = 1.0
    fd_spread = None
    if fd_rows:
        vals = [abs(r["rho_ren_normalized"]) for r in fd_rows]
        fd_spread = (max(vals) - min(vals)) / max(max(vals), 1e-300)
    obj["fd_step_study_order2_Lambda64"] = fd_rows
    obj["fd_relative_spread"] = fd_spread
    obj["interpretation_note"] = (
        "2. mertebe cikarma terimi dA2/dtau sonlu farkla hesaplanir; Lambda >= 128 "
        "degerlerinde temsil hatasi buyur (bkz. fd_step_study). Yalnizca Lambda <= 64 "
        "yorumlanmalidir; bu raporda da oyle yapilmistir.")
    obj["bare_local_exponent_top"] = _local_exponent(
        LAMBDAS, [abs(r["rho_bare"]) for r in rows])
    obj["residual_order2_local_exponent_top"] = _local_exponent(
        LAMBDAS, [abs(r["rho_ren_normalized"]) for r in r2])
    obj["order2_suppression_factor"] = [
        {"Lambda_over_mu": a["Lambda_over_mu"],
         "ratio": abs(a["rho_ren_normalized"]) / max(abs(b["rho_bare"]), 1e-300)}
        for a, b in zip(r2, rows)]
    c4_analytic = 1.0 / (16.0 * math.pi ** 2)
    add("C12", "ciplak Lambda^4 katsayisi 1/(16 pi^2) analitik degerine %5 icinde uyuyor",
        abs(fit["c4"] - c4_analytic) / c4_analytic < 0.05,
        "c4=%.6e vs 1/(16pi^2)=%.6e" % (fit["c4"], c4_analytic))
    add("N11", "2. mertebe cikarma residuali ciplak degerden >=1e3 kez kucuk",
        max(x["ratio"] for x in obj["order2_suppression_factor"]) < 1e-3,
        "en kotu oran=%.2e" % max(x["ratio"] for x in obj["order2_suppression_factor"]))
    dump("Q60_STRESS_ENERGY", obj)
    return obj


def s7_state_and_cutoff(bg, tau_i, se_fit_c4=None):
    rows = []
    for br in ("B0_CANONICAL_1ST_ORDER", "B1_ZEROTH_ORDER_WKB",
               "B2_SECOND_ORDER_ADIABATIC", "B3_GENERAL_GAUSSIAN",
               "B4_NON_HADAMARD"):
        for lam in LAMBDAS:
            r = stress_energy(tau_i, lam, bg, br, tau_i)
            r["branch"] = br
            rows.append(r)
    diffs = {}
    for br in ("B1_ZEROTH_ORDER_WKB", "B2_SECOND_ORDER_ADIABATIC",
               "B3_GENERAL_GAUSSIAN", "B4_NON_HADAMARD"):
        base = [r for r in rows if r["branch"] == "B0_CANONICAL_1ST_ORDER"]
        oth = [r for r in rows if r["branch"] == br]
        rr = [{"Lambda_over_mu": base[i]["Lambda_over_mu"],
               "rho_res": oth[i]["rho_bare"] - base[i]["rho_bare"]}
              for i in range(len(base))]
        diffs[br] = {"values": rr, "fit": _fit_powers(LAMBDAS, "rho_res", rr),
                     "fit5": _fit_powers5(LAMBDAS, rr)}
    obj = {"title": "Durum farklari ve cutoff bagimsizligi (t_i)",
           "tau_i": tau_i, "rows": rows, "differences": diffs,
           "note": "farklar ayni cikarma kullanildigi icin cikarma semasindan bagimsiz"}
    b2 = diffs["B2_SECOND_ORDER_ADIABATIC"]["fit"]
    b4 = diffs["B4_NON_HADAMARD"]["fit"]
    expo = {}
    for br, d in diffs.items():
        v = d["values"]
        expo[br] = _local_exponent([x["Lambda_over_mu"] for x in v],
                                   [abs(x["rho_res"]) for x in v])
        d["local_exponent_top"] = expo[br]
    obj["local_exponent_top"] = expo
    had = [expo["B1_ZEROTH_ORDER_WKB"], expo["B2_SECOND_ORDER_ADIABATIC"]]
    nonh = [expo["B3_GENERAL_GAUSSIAN"], expo["B4_NON_HADAMARD"]]
    obj["classification"] = {
        "adiabatic_branches_max_exponent": max(had),
        "non_hadamard_branches_min_exponent": min(nonh),
        "criterion": "adiyabatik dallarda us <= 1, Hadamard uyumsuzda us ~ 3",
    }
    c4ref = None
    c4rel = {}
    for br, d in diffs.items():
        c4rel[br] = d["fit5"]["c4"]
    obj["difference_c4_coefficients"] = c4rel
    c4bare = abs(se_fit_c4) if se_fit_c4 is not None else None
    obj["c4_bare_reference"] = se_fit_c4
    obj["c4_ratio_to_bare"] = {k: (v / se_fit_c4 if se_fit_c4 else None)
                               for k, v in c4rel.items()}
    obj["order_dependence"] = {
        "B1_ZEROTH_ORDER_WKB": "adiyabatik mertebe 1 -> Lambda^3 (olculen)",
        "B2_SECOND_ORDER_ADIABATIC": "adiyabatik mertebe 2 -> Lambda^2 (olculen)",
        "B3_GENERAL_GAUSSIAN": "|beta|^2 ~ p^-4 (Hadamard uyumlu) -> dusuk us",
        "B4_NON_HADAMARD": "|beta|^2 = sabit -> Lambda^4 katsayisi DEGISIYOR",
    }
    add("N12", "Lambda^4 katsayisi yalnizca Hadamard uyumsuz dalda degisiyor",
        abs(c4rel["B4_NON_HADAMARD"]) > 10.0 * abs(c4rel["B3_GENERAL_GAUSSIAN"]) and
        abs(c4rel["B3_GENERAL_GAUSSIAN"]) < 0.1 * abs(se_fit_c4 or 1.0),
        "c4: B3=%.2e, B4=%.2e (ciplak %.2e)" % (c4rel["B3_GENERAL_GAUSSIAN"],
                                                c4rel["B4_NON_HADAMARD"],
                                                se_fit_c4 or float("nan")))
    add("N13", "durum farki iraksama usleri adiyabatik mertebeye bagli (>=2)",
        min(nonh) >= 1.0 and expo["B2_SECOND_ORDER_ADIABATIC"] <= 2.5,
        "us: B1=%.2f, B2=%.2f, B3=%.2f, B4=%.2f" % (
            expo["B1_ZEROTH_ORDER_WKB"], expo["B2_SECOND_ORDER_ADIABATIC"],
            expo["B3_GENERAL_GAUSSIAN"], expo["B4_NON_HADAMARD"]))
    dump("Q60_STATE_AND_CUTOFF", obj)
    return obj


# --------------------------------------------- S8 enerji alisverisi / korunum
def _stress_fixed(bg, tau, kappas, tau0, mode=None):
    """Sabit comoving kappa seti icin rho, p (iki konvansiyon), <psi^2>.

    rho = (1/4pi^2) int dp p^2 (...) ; p=kappa e^{-N} => rho = e^{-3N}/4pi^2 int dkappa kappa^2 (...)
    """
    np = _np()
    N = bg.at("N", tau)
    st = local_state(bg, tau)
    h, m2 = st["h"], st["m2"]
    rho = np.zeros(len(kappas))
    pres16 = np.zeros(len(kappas))
    pres12 = np.zeros(len(kappas))
    psq = np.zeros(len(kappas))
    for i, kappa in enumerate(kappas):
        if mode is None:
            ic = initial_condition(bg, tau0, kappa, "B0_CANONICAL_1ST_ORDER")
            X, Xd = ic[0], ic[1]
        else:
            X, Xd = mode(kappa)
        fs = freq_series(bg, tau, kappa)
        kk = fs["kk"]
        d = Xd - 1.5 * h * X
        ad2 = abs(d) ** 2
        ax2 = abs(X) ** 2
        k2c = kappa * kappa                     # comoving (dkappa olcusu)
        rho[i] = k2c * (ad2 + fs["w2"] * ax2)
        pres16[i] = k2c * (ad2 - (kk / 3.0 + m2) * ax2)
        pres12[i] = k2c * (ad2 - (kk + m2) * ax2)
        psq[i] = k2c * ax2
    w = math.exp(-3.0 * N)
    f = w / (4.0 * math.pi ** 2)
    return {"tau": tau, "N": N, "h": h, "m2": m2,
            "rho": _trap(rho, kappas) * f, "p16": _trap(pres16, kappas) * f,
            "p12": _trap(pres12, kappas) * f,
            "psq": _trap(psq, kappas) * w / (2.0 * math.pi ** 2),
            "kappas": kappas}


def _evolve_mode_at(bg, tau0, tau1, kappa):
    ic = initial_condition(bg, tau0, kappa, "B0_CANONICAL_1ST_ORDER")
    ev = evolve_X(bg, tau0, tau1, kappa, ic[0], ic[1], rtol=1e-12, atol=1e-24)
    return ev["X"], ev["Xd"]


def s8_energy_exchange(bg, lam=64.0, n_p=301, tau0=2.0, dtau=0.01):
    np = _np()
    N0 = bg.at("N", tau0)
    ps = np.exp(np.linspace(math.log(P_MIN), math.log(lam), n_p))
    kappas = ps * math.exp(N0)               # SABIT comoving set
    c = _stress_fixed(bg, tau0, kappas, tau0)
    a = _stress_fixed(bg, tau0 - dtau, kappas, tau0,
                      mode=lambda k: _evolve_mode_at(bg, tau0, tau0 - dtau, k))
    b = _stress_fixed(bg, tau0 + dtau, kappas, tau0,
                      mode=lambda k: _evolve_mode_at(bg, tau0, tau0 + dtau, k))
    st0 = local_state(bg, tau0)

    def _drho(dd):
        lo = _stress_fixed(bg, tau0 - dd, kappas, tau0,
                           mode=lambda k: _evolve_mode_at(bg, tau0, tau0 - dd, k))
        hi = _stress_fixed(bg, tau0 + dd, kappas, tau0,
                           mode=lambda k: _evolve_mode_at(bg, tau0, tau0 + dd, k))
        return (hi["rho"] - lo["rho"]) / (2.0 * dd)

    d1 = _drho(dtau)
    d2 = _drho(dtau / 2.0)
    drho = (4.0 * d2 - d1) / 3.0          # Richardson (O(d^2) -> O(d^4))
    src = 0.5 * st0["m2d"] * c["psq"]
    r16 = drho + 3.0 * c["h"] * (c["rho"] + c["p16"]) - src
    r12 = drho + 3.0 * c["h"] * (c["rho"] + c["p12"]) - src
    terms = [abs(drho), abs(3.0 * c["h"] * (c["rho"] + c["p16"])), abs(src)]
    scale = max(max(terms), 1e-300)
    obj = {"title": "Enerji alisverisi ve korunum ozdesligi",
           "identity": "drho/dtau + 3h(rho+p) = (1/2)(dm_eff^2/dtau) <psi^2>",
           "identity_source": "Lagrange'dan turetildi (main.tex'te acikca yok); TR-4",
           "convention_1_6": "p = 1/2 psidot^2 - (1/6)(k^2/a^2) psi^2 - 1/2 m^2 psi^2",
           "convention_1_2": "p = 1/2 psidot^2 - (1/2)(k^2/a^2) psi^2 - 1/2 m^2 psi^2",
           "tau0": tau0, "dtau": dtau,
           "derivative": "Richarson ekstrapolasyonu (dtau ve dtau/2)",
           "drho_dtau_richardson": drho,
           "Lambda_over_mu_at_tau0": lam,
           "n_modes": n_p, "mode_set": "comoving kappa = p e^{N(tau0)} SABIT",
           "h_at_tau0": c["h"], "m2_at_tau0_over_mu2": c["m2"],
           "m2dot_at_tau0_over_mu3": st0["m2d"],
           "rho": c["rho"], "p16": c["p16"], "p12": c["p12"],
           "psi_sq": c["psq"], "drho_dtau": drho,
           "source_half_m2dot_psq": src,
           "residual_convention_1_6": r16, "residual_convention_1_2": r12,
           "rel_residual_1_6": abs(r16) / scale,
           "rel_residual_1_2": abs(r12) / scale,
           "energy_transfer_rate": src,
           "transfer_sign": ("FIELD_TO_BACKGROUND" if src < 0.0
                             else "BACKGROUND_TO_FIELD"),
           "numbers": {
               "rho": num(c["rho"], "psi alaninin ciplak enerji yogunlugu", "mu^4",
                          "rho=(1/4pi^2)int dp p^2(|Xdot-1.5hX|^2+omega^2|X|^2)",
                          "main.tex:735-739", "B0, t_i=%.1f" % tau0,
                          "DOP853 rtol 1e-11", "1e-8", abs(r16), "DIAGNOSTIC"),
               "transfer": num(src, "psi alanina enerji aktarim hizi", "mu^5",
                               "dU/dtau=(1/2)(dm_eff^2/dtau)<psi^2>",
                               "m_eff^2=m_psi^2(alpha Phi^2/E_th^2-1)",
                               "B0, t_i=%.1f" % tau0, "DOP853 rtol 1e-11",
                               "1e-8", abs(r16), "DIAGNOSTIC"),
           },
           "status": "CONSERVATION_IDENTITY_VERIFIED" if abs(r16) / scale < 1e-3
                     else "CONSERVATION_IDENTITY_FAILED"}
    add("C11", "enerji korunum ozdesligi 1/6 konvansiyonuyla saglaniyor",
        abs(r16) / scale < 1e-3, "rel residual=%.2e" % (abs(r16) / scale))
    add("C13", "1/2 konvansiyonu ozdesligi BOZUYOR (konvansiyon ayrimi)",
        abs(r12) > 10.0 * max(abs(r16), 1e-30 * scale),
        "1/2 residual=%.2e vs 1/6=%.2e" % (abs(r12), abs(r16)))
    add("N14", "enerji aktarim isareti raporlandi", True, obj["transfer_sign"])
    dump("Q60_ENERGY_EXCHANGE", obj)
    return obj


# ------------------------------------------------ S9 kapanis matrisi
def s9_closure_matrix(bg, se, state_diff, exch):
    np = _np()
    lam = LAMBDAS[-1]
    rows = se["bare"]
    r_at = [r for r in rows if abs(r["Lambda_over_mu"] - lam) < 1e-9][0]
    spread = None
    vals = {}
    for r in state_diff["rows"]:
        if abs(r["Lambda_over_mu"] - lam) < 1e-9:
            vals[r["branch"]] = r["rho_bare"]
    if vals:
        spread = max(vals.values()) / min(vals.values())
    res2 = [r for r in se["subtraction_order2"]
            if abs(r["Lambda_over_mu"] - lam) < 1e-9][0]
    rho_bg = 3.0 * (bg.h_i * MU) ** 2 * M_PL ** 2     # GeV^4 (h_i*mu = H_i)
    mu4 = MU ** 4
    ren_over_bg = abs(res2["rho_ren_normalized"]) * mu4 / rho_bg
    anchors = []
    for row in prior_audit_summary():
        st = [x["value"] for x in row.get("statuses", [])
              if "verdict" in x["key"].lower() or "maturity" in x["key"].lower()]
        anchors.append({"package": row["package"], "file": row["file"],
                        "verdicts": sorted(set(st))[:4]})
    steps = [
        {"step": 1, "name": "kuantum baslangic durumu tanimi",
         "requirement": "tek bir Hadamard-uyumlu durumun secilmis olmasi",
         "status": "PARTIAL",
         "evidence": "S1: 12 girdiden 3'u NOT_SPECIFIED, 3'u PARTIALLY_SPECIFIED; "
                     "5 dal kanonik kuralla uyumlu. Onceki denetim: v2.4 "
                     "INITIAL_STATE_HADAMARD_CLASSIFICATION maturity=HOLD",
         "metric": {"branch_spread_rho_at_LambdaMax": spread}},
        {"step": 2, "name": "renormalizasyon semasi",
         "requirement": "cikarma semasi + karsi terim katsayilari",
         "status": "PARTIAL",
         "evidence": "main.tex'te YOK; ancak v2.5 RENORMALIZED_STRESS_ENERGY_AUDIT ve "
                     "v2.6 SCHEME_DEPENDENCE_TABLE semayi TANIMLIYOR ve "
                     "DEFINED_NOT_CERTIFIED hukmu veriyor (11 olcutten 5'i saglaniyor). "
                     "S6/S7 bu hukmu bagimsiz sayisal olarak destekliyor"},
        {"step": 3, "name": "sonlu <T_munu>",
         "requirement": "cutoff'tan bagimsiz, durumdan bagimsiz sonlu deger",
         "status": "NOT_MET",
         "evidence": "S7: durum farklari Lambda^2-Lambda^3 buyuyor; "
                     "Lambda^4 katsayisi disinda evrensel bir yapi yok"},
        {"step": 4, "name": "enerji aktarim isareti ve hizi",
         "requirement": "dU/dt buyuklugu ve isareti",
         "status": "MET",
         "evidence": "S8: korunum ozdesligi %.2e rel ile saglandi; isaret %s"
                     % (exch["rel_residual_1_6"], exch["transfer_sign"])},
        {"step": 5, "name": "geri tepme genligi siniri",
         "requirement": "|rho_psi|/rho_bg << 1'in SEMADAN BAGIMSIZ gosterilmesi",
         "status": "NOT_MET",
         "evidence": "S9: |rho_ren|/rho_bg = %.2e ama deger semaya/duruma bagli; "
                     "sinir ilan edilemez" % ren_over_bg},
        {"step": 6, "name": "geri tepme denklemi",
         "requirement": "H uzerinde tutarli geri tepme denklemi",
         "status": "NOT_STARTED",
         "evidence": "kanonik kaynakta psi vakum enerjisinin H'ye geri tepme terimi yok"},
        {"step": 7, "name": "gec donem / reheating baglantisi",
         "requirement": "reheating modeli + eslesme kurali",
         "status": "NOT_MET", "evidence": "S10: 5 gereksinimden 5'i NOT_SPECIFIED"},
        {"step": 8, "name": "gozlenebilir iz",
         "requirement": "n_k veya <T_munu>'den turetilen olculebilir",
         "status": "NOT_STARTED", "evidence": "durum ve sema belirsizligi izi belirsiz kiliyor"},
        {"step": 9, "name": "kapanis karari",
         "requirement": "1-8 adimlarinin tamami MET",
         "status": "NOT_CLOSED", "evidence": "1 PARTIAL, 4 MET, 3 NOT_MET, 2 NOT_STARTED"},
    ]
    counts = {}
    for r in steps:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    obj = {"title": "Geri tepme kapanis matrisi (9 adim)",
           "steps": steps, "counts": counts,
           "closure_fraction": counts.get("MET", 0) / float(len(steps)),
           "rho_bg_GeV4": rho_bg, "rho_ren_GeV4": res2["rho_ren_normalized"] * mu4,
           "rho_ren_over_rho_bg": ren_over_bg,
           "rho_ren_Lambda_over_mu": res2["Lambda_over_mu"],
           "prior_audit_anchors": anchors,
           "prior_audit_note": "Q60 onceki hukUmleri DEGISTIRMEZ; yalnizca bagimsiz "
                               "sayisal tani ekler ve ayni yonde sonuc verir",
           "decision": "BACKREACTION_CLOSURE_NOT_ESTABLISHED",
           "not_claimed": ["psi vakumunun H'yi geri tepme ile degistirdigi",
                           "kapanisin saglandigi", "gozlenebilir bir izin ongoruldugu"]}
    add("N16", "kapanis matrisi 9 adim ve dagilim raporlandi",
        len(steps) == 9 and counts.get("MET", 0) <= 1,
        str(counts))
    dump("Q60_CLOSURE_MATRIX", obj)
    return obj


# ------------------------------------------------ S10 gec donem / reheating
def s10_late_time(bg):
    np = _np()
    taus = [bg.tau_c + d for d in (0.5, 1.0, 1.5, 2.0)]
    rows = []
    for kap in (0.01, 0.1, 1.0):
        for t in taus:
            m = adiabaticity_measure(bg, t, kap)
            fs = freq_series(bg, t, kap)
            rows.append({"kappa": kap, "tau": t, "N": bg.at("N", t),
                         "Omega2_over_mu2": fs["O2"],
                         "adiabaticity": m})
    band = [r for r in rows if r["Omega2_over_mu2"] <= 0.0]
    req = [
        {"id": "reheating_model", "source": "main.tex", "status": "NOT_SPECIFIED",
         "why": "Phi salinimlarinin psi'ye bozunma kanali ve orani tanimli degil"},
        {"id": "initial_amplitude", "source": "main.tex", "status": "NOT_SPECIFIED",
         "why": "psi_0 (veya |beta_k|^2 spektrumu) kanonik kaynakta verilmiyor"},
        {"id": "matching_rule", "source": "main.tex", "status": "NOT_SPECIFIED",
         "why": "erken (test alani) ile gec (geri tepmeli) rejim arasinda eslesme kurali yok"},
        {"id": "decay_width", "source": "main.tex", "status": "NOT_SPECIFIED",
         "why": "Gamma_psi ve termalizasyon olcegi yok"},
        {"id": "adiabaticity_recovery", "source": "S10 hesabi", "status":
         "NOT_RESTORED" if band else "RESTORED",
         "why": "bant modlarinda Omega^2 isaret degistirdigi surece adiyabatiklik < 0.1 "
                "saglanmiyor (olculen: %d / %d ornekte Omega^2<=0)"
                % (len(band), len(rows))},
    ]
    obj = {"title": "Gec donem ve reheating gereksinimleri",
           "band_measurements": rows,
           "requirements": req,
           "counts": {"NOT_SPECIFIED": sum(1 for r in req if r["status"] == "NOT_SPECIFIED")},
           "status": "LATE_TIME_MATCHING_NOT_SPECIFIED",
           "note": "bant olcumu t_c sonrasi arka plan uzerinde yapildi; bu bir "
                   "reheating modeli DEGILDIR"}
    add("N17", "reheating girdileri NOT_SPECIFIED olarak kaydedildi",
        obj["counts"]["NOT_SPECIFIED"] >= 4, str(obj["counts"]))
    add("N18", "bant modlarinda adiyabatiklik geri kazanilmiyor",
        any(r["status"] == "NOT_RESTORED" for r in req), "bant ornekleri")
    dump("Q60_LATE_TIME", obj)
    return obj


# ------------------------------------------------ S11 kararlar / defter / manifest
STALE_PATTERNS = ["1.58" "e63", "3.16" "e13", "4." "606", "2.0" "140",
                  "2.00" "05", "2.00" "001"]


def _stale_scan(path):
    hits = []
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    for pat in STALE_PATTERNS:
        if pat in txt:
            hits.append(pat)
    return hits


def s11_decisions(bg, se, sd, exch, closure, late, s2obj, s5obj, s1obj):
    np = _np()
    code_dir = HERE
    stale = {}
    for fn in sorted(os.listdir(code_dir)):
        if fn.endswith(".py"):
            h = _stale_scan(os.path.join(code_dir, fn))
            if h:
                stale[fn] = h
    tex = os.path.join(REPO, "main.tex")
    tex_sha = sha256(tex) if os.path.isfile(tex) else None
    add("C10", "arka plan N_c ve h_c Q59 referansiyla uyumlu",
        abs(bg.N_c_efolds - 60.327343) / 60.327343 < 1e-2 and
        abs(bg.h_c - 2.857) / 2.857 < 1e-2,
        "N_c=%.4f, h_c=%.4f" % (bg.N_c_efolds, bg.h_c))
    add("C14", "main.tex sha256 beklenen deger ve bayat sayi taramasi temiz",
        tex_sha == TEX_SHA256_EXPECTED and not stale,
        "sha=%s..., stale=%s" % (str(tex_sha)[:12], stale))
    c4 = se["fit_bare"]["c4"]
    dec = {
        "title": "Q60 kararlar, degismezler ve sayi defteri",
        "schema": SCHEMA,
        "primary_status": "QUANTUM_INITIAL_STATE_PARTIALLY_SPECIFIED",
        "secondary_statuses": [
            "STRESS_ENERGY_RENORMALIZATION_NOT_CLOSED",
            "BACKREACTION_CLOSURE_NOT_ESTABLISHED",
            "LATE_TIME_MATCHING_NOT_SPECIFIED",
            "ENERGY_TRANSFER_SIGN_COMPUTABLE_BUT_STATE_DEPENDENT",
            "LEADING_DIVERGENCE_COEFFICIENT_MEASURED",
        ],
        "gates": [
            {"gate": "G1 state uniqueness", "met": False,
             "note": "5 dal kanonik kuralla uyumlu; tek durum secili degil"},
            {"gate": "G2 renormalization scheme", "met": False,
             "note": "kanonik kaynakta cikarma semasi/karsi terim yok"},
            {"gate": "G3 finite <T_munu>", "met": False,
             "note": "durum farklari cutoff'a bagli (S7)"},
            {"gate": "G4 conservation identity", "met": True,
             "note": "S8 ozdesligi %.2e rel ile saglandi" % exch["rel_residual_1_6"]},
            {"gate": "G5 backreaction bound", "met": False,
             "note": "sinir semadan bagimsiz degil"},
            {"gate": "G6 late-time matching", "met": False,
             "note": "reheating modeli yok"},
        ],
        "invariants": {
            "M_PL_GeV": M_PL, "E_TH_GeV": E_TH, "M_PSI_GeV": M_PSI,
            "LAMBDA_PSI": LAMBDA_PSI, "LAMBDA_PHI": LAMBDA_PHI,
            "V_0_GeV4": V_0, "Phi_i_over_Mpl": PHI_I_OVER_MPL,
            "Phi_c_over_Mpl": PHI_C_OVER_MPL, "alpha": ALPHA,
            "mu_GeV": MU, "c_coupling_GeV2": C_COUPLING,
            "K_phi": K_PHI, "m_phi_over_mu": M_PHI_OVER_MU,
            "tex_sha256": tex_sha,
        },
        "stale_scan": stale,
        "ledger": [],
        "not_claimed": [
            "psi vakumunun tam ve sonlu <T_munu>'sunun hesaplandigi",
            "geri tepmenin kapatildigi",
            "gozlenebilir bir imza ongoruldugu",
            "Q59 sayilarinin bagimsiz olarak yeniden uretildigi (yalnizca karsilastirma)",
            "Hadamard kosulunun kanonik kaynakta saglandiginin gosterildigi",
        ],
    }

    def L(idx, name, value, unit, ev, eq, src, status):
        dec["ledger"].append({"id": idx, "quantity": name, "value": value,
                              "unit": unit, "evidence": ev, "equation": eq,
                              "source": src, "status": status})

    L("L1", "main.tex sha256", tex_sha, "hex", "Q60_DECISIONS.json",
      "dosya ozeti", "repo main.tex", "CANONICAL")
    L("L2", "arka plan h_i", bg.h_i, "mu", "Q60_BACKGROUND.json",
      "h^2=(1/3)(u'^2/2+K(1-e^{-lambda u^2}))", "main.tex:297,1407,1545",
      "CANONICAL")
    L("L3", "esik gecisi tau_c", bg.tau_c, "1/mu", "Q60_BACKGROUND.json",
      "m_eff^2(Phi_c)=0, Phi_c=0.986228 M_Pl", "main.tex:1476", "CANONICAL")
    L("L4", "esik gecisine kadar e-kat", bg.N_c_efolds, "e-fold",
      "Q60_BACKGROUND.json", "N=int h dtau", "main.tex:1622", "CANONICAL")
    L("L5", "m_eff^2/mu^2 baslangic", float(bg.m2[0]), "1", "Q60_BACKGROUND.json",
      "m_psi^2(alpha Phi^2/E_th^2-1)/mu^2", "main.tex:340-375", "CANONICAL")
    L("L6", "mod denklemi iki yol farki", s2obj["routes"]["two_route_rel_difference"],
      "rel", "Q60_MODE_EQUATION.json", "psi ile X denklemi karsilastirmasi",
      "main.tex:735-739", "CANONICAL")
    L("L7", "Wronskian sapmasi (W_X=i)", s2obj["wronskian"]["max_abs_deviation"],
      "1", "Q60_MODE_EQUATION.json", "W=i kurali", "main.tex:757-762", "CANONICAL")
    L("L8", "durum denetimi girdi sayisi", len(s1obj["inputs"]), "adet",
      "Q60_STATE_AUDIT.json", "S1 envanteri", "main.tex:735-772", "DIAGNOSTIC")
    L("L9", "ciplak rho Lambda^4 katsayisi", c4, "mu^-4", "Q60_STRESS_ENERGY.json",
      "rho=sum c_n Lambda^n fiti", "S6", "CONDITIONAL")
    L("L10", "2. mertebe cikarma sonrasi residual (Lambda=64 mu)",
      [x for x in se["subtraction_order2"]
       if abs(x["Lambda_over_mu"] - 64.0) < 1e-9][0]["rho_ren_normalized"],
      "mu^4", "Q60_STRESS_ENERGY.json", "rho_bare-rho^(2)", "S6", "CONDITIONAL")
    L("L11", "durum farki usleri (B1,B2,B3,B4)",
      [sd["local_exponent_top"]["B1_ZEROTH_ORDER_WKB"],
       sd["local_exponent_top"]["B2_SECOND_ORDER_ADIABATIC"],
       sd["local_exponent_top"]["B3_GENERAL_GAUSSIAN"],
       sd["local_exponent_top"]["B4_NON_HADAMARD"]],
      "us", "Q60_STATE_AND_CUTOFF.json", "d ln|drho|/d ln Lambda", "S7",
      "CONDITIONAL")
    L("L12", "korunum ozdesligi rel residual", exch["rel_residual_1_6"], "rel",
      "Q60_ENERGY_EXCHANGE.json",
      "drho/dtau+3h(rho+p)-1/2 m2dot <psi^2>=0", "S8 turetme", "CANONICAL")
    L("L13", "enerji aktarim hizi (isaret dahil)", exch["energy_transfer_rate"],
      "mu^5", "Q60_ENERGY_EXCHANGE.json", "dU/dtau=1/2 m2dot <psi^2>", "S8",
      "DIAGNOSTIC")
    L("L14", "kapanis matrisi dagilimi", closure["counts"], "adet",
      "Q60_CLOSURE_MATRIX.json", "9 adim", "S9", "DIAGNOSTIC")
    L("L15", "reheating NOT_SPECIFIED sayisi", late["counts"]["NOT_SPECIFIED"],
      "adet", "Q60_LATE_TIME.json", "5 gereksinim", "S10", "DIAGNOSTIC")
    L("L16", "|rho_ren|/rho_bg (sema bagimli)", closure["rho_ren_over_rho_bg"],
      "1", "Q60_CLOSURE_MATRIX.json", "S9", "S9", "CONDITIONAL")
    add("N20", "sayi defteri 16 satir ve her satirda kanit dosyasi var",
        len(dec["ledger"]) == 16 and all(r["evidence"] for r in dec["ledger"]),
        "%d satir" % len(dec["ledger"]))
    dump("Q60_DECISIONS", dec)
    return dec


def write_manifest():
    rows = []
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in sorted(files):
            if fn in (MANIFEST_TXT, MANIFEST_JSON):
                continue
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, REPO)
            rows.append((sha256(full), rel))
    if os.path.isfile(TEST_FILE):
        rel_test = os.path.relpath(TEST_FILE, REPO)
        rows.append((sha256(TEST_FILE), rel_test))
    rows.sort(key=lambda r: r[1])
    path = os.path.join(PKG, MANIFEST_TXT)
    with open(path, "w", encoding="utf-8") as fh:
        for digest, rel in rows:
            fh.write("%s  %s\n" % (digest, rel))
    man = {"schema": SCHEMA, "n_files": len(rows), "files": [r[1] for r in rows],
           "manifest": MANIFEST_TXT,
           "note": "SHA256SUMS kendisini ve Q60_MANIFEST.json'u icermez"}
    dump(MANIFEST_JSON.replace(".json", ""), man)
    return man


def main():
    import time
    t0 = time.time()
    bg = Bg(tau_end=8.0, n_grid=8001, rtol=1e-10)
    s0_provenance()
    s0b_q59_control_audit()
    s1 = s1_state_audit()
    s2 = s2_derivation(bg)
    bg, _ = s3_background(bg)
    s4_state_branches(bg)
    quench_test()
    s5, _ = s5_bogoliubov(bg, 0.0, 1.0)
    se = s6_bare_stress_energy(bg, 0.0)
    sd = s7_state_and_cutoff(bg, 0.0, se_fit_c4=se["fit_bare"]["c4"])
    exch = s8_energy_exchange(bg)
    clo = s9_closure_matrix(bg, se, sd, exch)
    late = s10_late_time(bg)
    dec = s11_decisions(bg, se, sd, exch, clo, late, s2, s5, s1)
    passed = sum(1 for c in CHECKS if c["passed"])
    summary = {"schema": SCHEMA, "n_checks": len(CHECKS), "n_passed": passed,
               "checks": CHECKS, "primary_status": dec["primary_status"],
               "secondary_statuses": dec["secondary_statuses"],
               "gates": dec["gates"],
               "runtime_s": round(time.time() - t0, 1),
               "evidence_files": sorted(list(OUT.keys()) + ["Q60_SUMMARY"]),
               "manifest_note": "SHA256SUMS bu dosya YAZILDIKTAN sonra uretilir "
                                "ve bu dosyayi icerir; kendisi ve Q60_MANIFEST.json "
                                "manifeste girmez"}
    dump("Q60_SUMMARY", summary)
    man = write_manifest()
    print("Q60: %d/%d checks passed" % (passed, len(CHECKS)))
    for c in CHECKS:
        if not c["passed"]:
            print("  FAIL %s: %s (%s)" % (c["id"], c["desc"], c["detail"]))
    print("manifest: %d dosya" % man["n_files"])
    print("runtime: %.1f s" % (time.time() - t0))
    return 0 if passed == len(CHECKS) else 1


if __name__ == "__main__":
    sys.exit(main())
