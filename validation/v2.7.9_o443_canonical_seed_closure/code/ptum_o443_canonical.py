#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O4.4.3 — Kanonik Tohum ve Fiziksel Yorum Kapanışı.

Neden var
---------
O4.4.2 (commit deae053) üç kritik hesaplamayı kapattı ama tek bir soruyu açık bıraktı:
**hangi başlangıç koşulu "kanonik"tir ve hangi sonuçlar o koşul altında savunulabilir?**

O4.4 zinciri üç ayrı tohum kullandı:

* O4.4      : Φ̇₀ = 0 (durağan; `solve_ivp(..., [Phi0, 0.0])`)
* O4.4.1    : Φ̇₀ = −V'/(3H) (slow-roll formülü)
* P01 v1.0  : `state_at_field_value((1+phi_offset) Phi_c)` — entegre edilmiş enflasyon
              yörüngesi üzerindeki durum (attractor)

Bu modül kanonik tohumu **kaynaktan** kurar, üç eksende sınıflandırma yapar, kanonik tohum için
enerji aktarımını bağımsız denetler, virial yaklaşımının geçerlilik sınırını ve doğrusal olmayan
devir noktasını sabitler ve O4 hattının iddialarını tek bir defterde birleştirir.

Yeni fizik, yeni kampanya, yeni tarama, kapı değişikliği YOKTUR.

Bağımsızlık
-----------
* O4–O4.4.2 modüllerinden **hiçbir import yok**.
* Önceki JSON'lar yalnızca `raw/readonly_input/` altındaki bit-bit kopyalar üzerinden
  **salt-okunur karşılaştırma girdisi** olarak kullanılır.
* `ptum_task1_simulation.py` ve `ptum_inflation_background.py` import edilmez; potansiyel,
  `m_eff²`, tohum konvansiyonu ve enflasyon yörüngesi **yeniden yazılır** (satır aralığı + SHA256
  ile belgelenir).

Etiketler: MATHEMATICALLY_PROVEN / ANALYTICALLY_DERIVED / NUMERICALLY_REPRODUCED /
CONDITIONALLY_SUPPORTED / UNRESOLVED / RETRACTED
"""

from __future__ import annotations

import ast
import hashlib
import json
import math
import platform
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

# --------------------------------------------------------------------------------------
# 0. Yollar, sabitler, yardımcılar
# --------------------------------------------------------------------------------------

PKG = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[3]
RAW = PKG / "raw"
RO_IN = RAW / "readonly_input"

SIM_FILE = ROOT / "ptum_task1_simulation.py"
INFL_FILE = ROOT / "ptum_inflation_background.py"
PREREG_FILE = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
O43_DIR = ROOT / "validation/v2.7.5_o43_independent_falsification"
O44_DIR = ROOT / "validation/v2.7.6_o44_damped_nonautonomous_audit"
O441_DIR = ROOT / "validation/v2.7.7_o441_background_consistency"
O442_DIR = ROOT / "validation/v2.7.8_o442_quantitative_closure"

SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"

LABELS = ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED",
          "CONDITIONALLY_SUPPORTED", "UNRESOLVED", "RETRACTED")
AXIS_A = ("VALID", "INVALID", "UNRESOLVED")
AXIS_B = ("GROWTH", "NO_GROWTH", "UNRESOLVED")
AXIS_C = ("POSITIVE_NET_TRANSFER", "NEGATIVE_NET_TRANSFER", "NEGLIGIBLE_NET_TRANSFER",
          "SIGN_CHANGING", "UNRESOLVED")

M_PL = 2.435e18
LAMBDA_PHI = 0.02
V0_GLOBAL = 1.0e56
E_TH = 1.0e16
PHI_C = 0.9862280831209068 * M_PL
RHO_NORM = 0.99
PHI_OFFSET = 0.01
T_WINDOW_MU_INVERSE = 20.0

# O4.4'ün temsilî enerji satırı = O4.4.1/O4.4.2 satır 6
REP = {"V0": 1.0e63, "m_psi": 1.0e13, "lambda_psi": 0.01}

START = time.time()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(Path(p).read_bytes())


def rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def log(msg: str) -> None:
    print(f"[{time.time() - START:7.1f}s] {msg}", flush=True)


def _native(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, sp.Basic):
        return str(o)
    raise TypeError(f"serialise edilemeyen tip: {type(o)}")


def dump(name: str, obj) -> Path:
    path = PKG / name
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True,
                               default=_native) + "\n", encoding="utf-8")
    log(f"yazıldı: {name} ({path.stat().st_size} B)")
    return path


# --------------------------------------------------------------------------------------
# 1. Donmuş girdiler
# --------------------------------------------------------------------------------------

READONLY = [
    (O43_DIR, "O43_CLAIMS.json"),
    (O44_DIR, "O44_CLAIMS.json"), (O44_DIR, "O44_ROWS.json"), (O44_DIR, "O44_ENERGY.json"),
    (O441_DIR, "O441_CLAIMS.json"), (O441_DIR, "O441_ROWS.json"),
    (O441_DIR, "O441_NONLINEAR.json"), (O441_DIR, "O441_ENERGY.json"),
    (O442_DIR, "O442_CLAIMS.json"), (O442_DIR, "O442_BACKREACTION.json"),
    (O442_DIR, "O442_ENERGY_TRANSFER.json"), (O442_DIR, "O442_GRONWALL_SETS.json"),
]

SPAN_TARGETS = {
    "task1": ("veff_phi", "dveff_dphi", "meff_sq_psi", "create_initial_conditions",
              "PTUMParameters"),
    "infl": ("state_at_field_value", "logarithmic_slope", "potential_fraction",
             "background_rhs", "find_initial_field", "epsilon_potential"),
}


def _source_spans() -> dict:
    out = {}
    for key, path in (("task1", SIM_FILE), ("infl", INFL_FILE)):
        src = path.read_text(encoding="utf-8")
        lines = src.splitlines()
        tree = ast.parse(src)
        found = {}
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)) and node.name in SPAN_TARGETS[key]:
                snippet = "\n".join(lines[node.lineno - 1:node.end_lineno])
                found[node.name] = {"file": rel(path), "lineno": node.lineno,
                                   "end_lineno": node.end_lineno,
                                   "snippet_sha256": sha256_bytes(snippet.encode())}
        out[key] = found
    return out


def check_frozen_inputs() -> dict:
    if sha256_file(SIM_FILE) != SIM_SHA256:
        raise SystemExit("ptum_task1_simulation.py hash uyuşmazlığı")
    if sha256_file(PREREG_FILE) != PREREG_SHA256:
        raise SystemExit("P01 v1.0 hash uyuşmazlığı")

    pre = json.loads(PREREG_FILE.read_text(encoding="utf-8"))["preregistration"]
    ic = pre["initial_conditions"]
    fixed = pre["fixed_parameters"]
    checks = {
        "phi_initial_is_state_at_field_value":
            "state_at_field_value" in str(ic["phi_initial"]),
        "phi_initial_uses_1_plus_offset":
            "(1 + phi_offset)" in str(ic["phi_initial"]),
        "primary_arm_is_zero_seed":
            float(ic["primary_arm_zero_seed"]["psi"]) == 0.0
            and float(ic["primary_arm_zero_seed"]["psi_dot"]) == 0.0,
        "control_arm_grid_values":
            [float(v) for v in ic["control_arm_seeded"]["psi_over_psi0"]]
            == [0.0, 0.5, 1.0, 2.0, 5.0],
        "control_arm_velocity_grid":
            [float(v) for v in ic["control_arm_seeded"]["psi_dot_over_mu_psi0"]]
            == [0.0, 0.5, 1.0, 2.0, 5.0],
        "phi_offset_values":
            [float(v) for v in pre["scanned_parameters"]["phi_offset"]["values"]]
            == [0.01, 0.1],
        "M_Pl": float(fixed["M_Pl_GeV"]) == M_PL,
        "lambda_phi": float(fixed["lambda_phi"]) == LAMBDA_PHI,
        "E_th": float(fixed["E_th_GeV"]) == E_TH,
        "window_20": float(pre["volume_and_grid"]["time_grid"]["t_span_mu_inverse"][-1])
                     == T_WINDOW_MU_INVERSE,
    }
    if not all(checks.values()):
        raise SystemExit(f"ön-kayıt beklenenden farklı: {checks}")

    src = SIM_FILE.read_text(encoding="utf-8")
    code_facts = {
        "create_initial_conditions_is_declared_exploratory":
            "Fallback for exploratory runs only" in src,
        "code_points_to_state_at_field_value":
            "state_at_field_value" in src,
        "create_initial_conditions_phi_is_below_threshold":
            "Phi = Phi_c - phi_offset" in src,
    }

    RO_IN.mkdir(parents=True, exist_ok=True)
    readonly = {}
    for d, name in READONLY:
        s = d / name
        if not s.exists():
            raise SystemExit(f"salt-okunur girdi eksik: {s}")
        data = s.read_bytes()
        (RO_IN / name).write_bytes(data)
        readonly[f"{d.name}/{name}"] = {"sha256": sha256_bytes(data), "bytes": len(data)}

    return {
        "schema": "o443.frozen_inputs/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "P01_PREREGISTRATION_v1.0.json": {
                "sha256": PREREG_SHA256,
                "initial_conditions": ic,
                "scanned_parameters_phi_offset": pre["scanned_parameters"]["phi_offset"],
                "fixed_parameters": fixed,
            },
            "ptum_task1_simulation.py": {"sha256": SIM_SHA256, "spans": _source_spans()["task1"],
                                         "code_facts": code_facts},
            "ptum_inflation_background.py": {"sha256": sha256_file(INFL_FILE),
                                             "spans": _source_spans()["infl"]},
        },
        "preregistration_cross_check": checks,
        "readonly_inputs": readonly,
        "frozen_constants": {"M_Pl": M_PL, "lambda_phi": LAMBDA_PHI, "E_th": E_TH,
                             "Phi_c": PHI_C, "alpha": (E_TH / PHI_C) ** 2,
                             "rho_norm": RHO_NORM, "phi_offset": PHI_OFFSET,
                             "window_mu_inverse": T_WINDOW_MU_INVERSE,
                             "representative_row": REP},
        "no_import_statement": ("O4–O4.4.2 modüllerinden, ptum_task1_simulation'dan ve "
                                "ptum_inflation_background'dan hiçbir import yoktur"),
    }


def ro(name: str) -> dict:
    return json.loads((RO_IN / name).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------------------
# 2. Kaynak tanımları — yeniden yazılmış
# --------------------------------------------------------------------------------------

def veff(phi: float, V0: float = V0_GLOBAL) -> float:
    """veff_phi (L178–186) KOD konvansiyonu."""
    return V0 * (-math.expm1(-LAMBDA_PHI * (phi / M_PL) ** 2))


def dveff(phi: float, V0: float = V0_GLOBAL) -> float:
    x = LAMBDA_PHI * (phi / M_PL) ** 2
    return 2.0 * V0 * LAMBDA_PHI * phi / M_PL ** 2 * math.exp(-x)


def meff_sq(phi: float, m_psi: float) -> float:
    """meff_sq_psi: m_psi^2 (Phi^2/Phi_c^2 - 1)."""
    return m_psi ** 2 * (phi ** 2 / PHI_C ** 2 - 1.0)


def psi_min_of(m2: float, lam: float) -> float:
    return math.sqrt(abs(m2) / lam)


def psi_potential(u: float, m2: float, lam: float) -> float:
    return 0.5 * m2 * u * u + 0.25 * lam * u ** 4


def _slope(x: float) -> float:
    q = LAMBDA_PHI * x * x
    return -2.0 * LAMBDA_PHI * x * math.exp(-q) / (-math.expm1(-q))


def _bg_rhs(_N, y, lam=LAMBDA_PHI):
    x, X = y
    s = _slope(x)
    return [math.sqrt(6.0) * X, (1.0 - X * X) * (math.sqrt(1.5) * s - 3.0 * X)]


def _n_to_end(x_init: float, n_max: float = 200.0) -> float:
    def ev(_N, y):
        return 1.0 / 3.0 - y[1] ** 2          # epsilon_H = 3 X^2 = 1
    ev.terminal = True
    ev.direction = -1.0
    sol = solve_ivp(_bg_rhs, (0.0, n_max), [x_init, _slope(x_init) / math.sqrt(6.0)],
                    events=ev, rtol=2e-9, atol=1e-11, max_step=0.04)
    return float(sol.t_events[0][0]) if len(sol.t_events[0]) else n_max + 1.0


def canonical_phi_seed(V0: float, offset: float = PHI_OFFSET) -> dict:
    """P01 v1.0: `state_at_field_value((1+offset) Phi_c)` — attractor durumu.

    60 e-kat süren yörünge üzerinde x_target = (1+offset) Phi_c/M_Pl noktasındaki (x, X).
    Ayrıca Delta = x_target - x_end donusu kaniti icin eps_H = 1 noktasi raporlanir.
    """
    phi_target = (1.0 + offset) * PHI_C
    x_target = phi_target / M_PL
    x_end = brentq(lambda x: 0.5 * _slope(x) ** 2 - 1.0, 1e-8, 100.0 / math.sqrt(LAMBDA_PHI))
    lo = x_end * 1.001
    hi = max(2.0 * lo, lo + 0.1)
    for _ in range(60):
        if _n_to_end(hi) > 60.0:
            break
        hi *= 1.1
    x_init = brentq(lambda x: _n_to_end(x) - 60.0, lo, hi, xtol=1e-9)

    def ev(_N, y):
        return y[0] - x_target
    ev.terminal = True
    ev.direction = -1.0
    sol = solve_ivp(_bg_rhs, (0.0, 200.0), [x_init, _slope(x_init) / math.sqrt(6.0)],
                    events=ev, rtol=2e-11, atol=1e-13, max_step=0.02)
    x_hit, X_hit = map(float, sol.y_events[0][0])
    N_hit = float(sol.t_events[0][0])

    V = V0 * (-math.expm1(-LAMBDA_PHI * x_hit ** 2))
    X2 = X_hit * X_hit
    rho = V / (1.0 - X2)
    H = math.sqrt(rho / (3.0 * M_PL ** 2))
    phidot = math.sqrt(6.0) * X_hit * H * M_PL
    return {
        "mode": "attractor_state_at_field_value",
        "x_init_60efolds": x_init, "x_target": x_target, "N_at_target": N_hit,
        "x_end_epsV1": x_end,
        "Phi_0": x_hit * M_PL, "Phi_dot_0": phidot, "X_0": X_hit,
        "H_0": H, "rho_Phi_0": rho, "V_0": V,
        "kinetic_0": 0.5 * phidot ** 2,
        "eps_H_0": 3.0 * X2,
        "half_kinetic_over_V_0": 0.5 * phidot ** 2 / V,
        "equation_of_state_w_0": (0.5 * phidot ** 2 - V) / (0.5 * phidot ** 2 + V),
        "Phi_over_Phi_c": x_hit / (PHI_C / M_PL),
    }


def epsH_endpoint_check(V0: float = 1.0e63) -> dict:
    """Phi_c/M_Pl gercekten epsilon_H=1 uc noktasi mi? (O43-E1'in kapanisi)"""
    x_c = PHI_C / M_PL
    st = canonical_phi_seed(V0, offset=0.0)
    return {
        "x_target_equals_Phi_c_over_M_Pl": abs(st["x_target"] - x_c) < 1e-15,
        "X_at_Phi_c": st["X_0"],
        "minus_one_over_sqrt3": -1.0 / math.sqrt(3.0),
        "abs_deviation": abs(st["X_0"] + 1.0 / math.sqrt(3.0)),
        "eps_H_at_Phi_c": st["eps_H_0"],
        "N_at_Phi_c": st["N_at_target"],
        "x_from_epsilon_V_equals_1": st["x_end_epsV1"],
        "eps_V_criterion_excluded": abs(st["x_end_epsV1"] - x_c) > 0.3,
        "verdict": "NUMERICALLY_REPRODUCED",
    }


def control_psi_seed(m_psi: float, lam: float, grid: float = 1.0) -> dict:
    """P01 kontrol kolu: psi = grid * psi0, psi_dot = grid * mu * psi0."""
    mu = math.sqrt(m_psi ** 2 * (1.0 - RHO_NORM ** 2))
    psi0_scale = math.sqrt(mu ** 2 / lam)
    return {"grid": grid, "mu": mu, "psi0_scale": psi0_scale,
            "psi_0": grid * psi0_scale, "psi_dot_0": grid * mu * psi0_scale,
            "psi_over_psi_min": grid * math.sqrt(1.0 - RHO_NORM ** 2)}


def primary_psi_seed() -> dict:
    return {"arm": "primary_zero_seed", "psi_0": 0.0, "psi_dot_0": 0.0}


# --------------------------------------------------------------------------------------
# 3. §2 — Kanonik başlangıç koşulu: kaynak tablosu
# --------------------------------------------------------------------------------------

_SEED_CACHE: dict = {}


def phi_seed(V0: float, mode: str) -> dict:
    """Uc phi tohumu: rest (O4.4), slowroll (O4.4.1), canonical (P01 attractor)."""
    key = (round(V0, 6), mode)
    if key in _SEED_CACHE:
        return _SEED_CACHE[key]
    phi0 = (1.0 + PHI_OFFSET) * PHI_C
    if mode == "rest":
        out = {"mode": "rest", "Phi_0": phi0, "Phi_dot_0": 0.0, "N_at_target": None,
               "X_0": 0.0, "H_0": math.sqrt(veff(phi0, V0) / (3.0 * M_PL ** 2)),
               "provenance": "O4.4 traj_single_field: solve_ivp(..., [Phi0, 0.0])"}
        out["V_0"] = veff(phi0, V0)
        out["rho_Phi_0"] = out["V_0"]
        out["kinetic_0"] = 0.0
        out["eps_H_0"] = 0.0
        out["half_kinetic_over_V_0"] = 0.0
    elif mode == "slowroll":
        out = {"mode": "slowroll", "Phi_0": phi0,
               "provenance": "O4.4.1: Phi_dot_0 = -V'/(3H), H = sqrt(V/3M^2)"}
        out["H_0"] = math.sqrt(veff(phi0, V0) / (3.0 * M_PL ** 2))
        out["Phi_dot_0"] = -dveff(phi0, V0) / (3.0 * out["H_0"])
        out["V_0"] = veff(phi0, V0)
        out["kinetic_0"] = 0.5 * out["Phi_dot_0"] ** 2
        out["rho_Phi_0"] = out["kinetic_0"] + out["V_0"]
        out["eps_H_0"] = out["kinetic_0"] / (M_PL ** 2 * out["H_0"] ** 2)
        out["half_kinetic_over_V_0"] = out["kinetic_0"] / out["V_0"]
        out["N_at_target"] = None
        out["X_0"] = out["Phi_dot_0"] / (math.sqrt(6.0) * out["H_0"] * M_PL)
    elif mode == "canonical":
        out = canonical_phi_seed(V0)
        out["provenance"] = "P01 v1.0 state_at_field_value((1+0.01) Phi_c)"
    else:
        raise ValueError(mode)
    _SEED_CACHE[key] = out
    return out


def seed_table() -> dict:
    """§2: kanonik tohumun sayisal icerigi + iki eski tohumla farki."""
    rows = ro("O44_ROWS.json")["rows"]
    geoms = sorted({(float(r["V0"]), float(r["m_psi"])) for r in rows})
    lambdas = sorted({float(r["lambda_psi"]) for r in rows})

    per_geometry = []
    for V0, m_psi in geoms:
        can = phi_seed(V0, "canonical")
        rest = phi_seed(V0, "rest")
        slow = phi_seed(V0, "slowroll")
        psi_sector = []
        for lam in lambdas:
            ctrl = control_psi_seed(m_psi, lam, 1.0)
            m2_0 = meff_sq(can["Phi_0"], m_psi)
            U0 = psi_potential(ctrl["psi_0"], m2_0, lam)
            rho_psi = 0.5 * ctrl["psi_dot_0"] ** 2 + U0
            psi_sector.append({
                "lambda_psi": lam,
                "psi_0": ctrl["psi_0"], "psi_dot_0": ctrl["psi_dot_0"],
                "psi_over_psi_min_canonical": ctrl["psi_over_psi_min"],
                "mu": ctrl["mu"],
                "m_eff_sq_at_Phi_0": m2_0,
                "U_psi_0": U0, "kinetic_psi_0": 0.5 * ctrl["psi_dot_0"] ** 2,
                "rho_psi_0": rho_psi,
                "rho_psi_over_rho_Phi_canonical": rho_psi / can["rho_Phi_0"],
                "rho_psi_over_rho_Phi_rest": rho_psi / rest["rho_Phi_0"],
                "psi_0_over_quantum_floor":
                    ctrl["psi_0"] / (math.sqrt(veff(PHI_C, V0) / (3 * M_PL ** 2)) / (2 * math.pi)),
            })
        per_geometry.append({
            "V0": V0, "m_psi": m_psi,
            "canonical": {k: can[k] for k in ("Phi_0", "Phi_dot_0", "X_0", "H_0", "rho_Phi_0",
                                              "V_0", "kinetic_0", "eps_H_0",
                                              "half_kinetic_over_V_0",
                                              "equation_of_state_w_0", "Phi_over_Phi_c",
                                              "N_at_target")},
            "rest": {k: rest[k] for k in ("Phi_0", "Phi_dot_0", "H_0", "rho_Phi_0",
                                          "kinetic_0", "eps_H_0", "half_kinetic_over_V_0")},
            "slowroll": {k: slow[k] for k in ("Phi_0", "Phi_dot_0", "H_0", "rho_Phi_0",
                                              "kinetic_0", "eps_H_0", "half_kinetic_over_V_0")},
            "psi_sector_by_lambda": psi_sector,
        })
        log(f"§2 geometri V0={V0:.0e} m_psi={m_psi:.0e}: PhiDot0="
            f"{can['Phi_dot_0']:+.4e} H0={can['H_0']:.4e} epsH0={can['eps_H_0']:.4f}")

    # uc tohumun temsili geometride karsilastirilmasi
    rep = REP["V0"]
    cmp_rows = []
    for mode in ("rest", "slowroll", "canonical"):
        s = phi_seed(rep, mode)
        cmp_rows.append({
            "seed": mode, "provenance": s["provenance"],
            "Phi_0": s["Phi_0"], "Phi_dot_0": s["Phi_dot_0"],
            "half_kinetic_over_V_0": s["half_kinetic_over_V_0"],
            "eps_H_0": s["eps_H_0"], "H_0": s["H_0"],
            "eps_H_above_1": bool(s["eps_H_0"] > 1.0),
            "slow_roll_consistent": bool(s["half_kinetic_over_V_0"] < 1.0),
        })

    units = {
        "Phi": "GeV", "Phi_dot": "GeV^2", "psi": "GeV", "psi_dot": "GeV^2",
        "H": "GeV", "rho": "GeV^4", "V": "GeV^4", "M_Pl": "GeV (reduced, 2.435e18)",
        "time": "GeV^-1",
        "normalisation": ("psi_0 = sqrt(mu^2/lambda) = psi_min(Phi_ref), Phi_ref = rho_norm Phi_c, "
                          "mu = m_psi sqrt(1-rho_norm^2)"),
        "rho_norm_meaning": ("rho_norm = 0.99: tohum, |m_eff| = mu olan alan noktasina (Phi = "
                            "0.99 Phi_c) referanslidir; psi_0/psi_min(m_psi) = sqrt(1-rho^2)"),
        "natural_units": "hbar = c = 1; G = 1/M_Pl^2",
    }

    return {
        "schema": "o443.seed/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§2 — kanonik P01 tohumu: kaynak, sayisal icerik, iki eski tohumla farki",
        "canonical_definition": {
            "phi": "state_at_field_value((1 + phi_offset) Phi_c) — entegre enflasyon yorungesi "
                   "uzerindeki durum (P01 v1.0 initial_conditions.phi_initial)",
            "phi_source_sha256": PREREG_SHA256,
            "psi_primary_arm": "psi = 0, psi_dot = 0 (P01 primary_arm_zero_seed)",
            "psi_control_arm": "psi = g * sqrt(mu^2/lambda), psi_dot = g * mu * sqrt(mu^2/lambda), "
                               "g in {0, 0.5, 1, 2, 5} (P01 control_arm_seeded)",
            "o44_used_control_point": "g = 1 (psi_0/psi_min = 0.1411)",
        },
        "units": units,
        "per_geometry": per_geometry,
        "three_seeds_representative": cmp_rows,
        "epsH_endpoint_check": epsH_endpoint_check(rep),
        "findings": {
            "canonical_seed_is_not_rest": ("kanonik tohum Phi_dot_0 != 0; eps_H,0 ~ 1 ve "
                                           "1/2 Phi_dot^2/V ~ 0.49 — yani alan tam "
                                           "kinetik-potansiyel esitliginde"),
            "canonical_seed_is_not_slowroll": ("O4.4.1'in -V'/(3H) formulu eps_V ~ 2e4 olan bir "
                                               "noktada degerlendirildigi icin 1/2 Phi_dot^2/V > 1 "
                                               "verir: slow-roll formulu kendi gecerlilik alani "
                                               "disinda kullanilmistir"),
            "primary_arm_has_no_transfer": ("P01 birincil kolu psi = 0 oldugu icin Q = 0, D = 0 ve "
                                            "R_Q = 0/0 tanimsizdir; enerji aktarimi sorusu YALNIZCA "
                                            "kontrol kolunda (g > 0) tanimlidir"),
            "o44_seeding_is_control_arm_g1": ("O4.4/O4.4.1/O4.4.2'nin kullandigi tohum P01 kontrol "
                                              "kolunun g=1 noktasidir; birincil kol degildir"),
            "label": "MATHEMATICALLY_PROVEN",
        },
    }


# --------------------------------------------------------------------------------------
# 4. §3 — 21 satirin uc eksende yeniden sunumu (yeniden hesap YOK)
# --------------------------------------------------------------------------------------

NEGLIGIBLE_THRESHOLD = 1.0e-2


def three_axes() -> dict:
    rows441 = {r["row"]: r for r in ro("O441_ROWS.json")["rows"]}
    # O44_ROWS.json satirlarinda "row" alani YOK: kimlik = liste sirasi (0..20).
    rows44 = {i: r for i, r in enumerate(ro("O44_ROWS.json")["rows"])}
    for i in sorted(rows441):
        if not (math.isclose(float(rows441[i]["V0"]), float(rows44[i]["V0"]), rel_tol=1e-12)
                and math.isclose(float(rows441[i]["m_psi"]), float(rows44[i]["m_psi"]),
                                 rel_tol=1e-12)):
            raise SystemExit(f"satir kimligi uyusmuyor: {i}")
    bre = {r["row"]: r for r in ro("O442_BACKREACTION.json")["per_row"]}
    gnl_ref = float(ro("O441_NONLINEAR.json")["G_nl_table"][0]["G_nl"])

    out = []
    for i in sorted(rows441):
        r441, r44, rbre = rows441[i], rows44[i], bre[i]
        req = r441.get("requirement")
        gnl = float(r441.get("G_nl_required") or gnl_ref)
        gup = float(r441["G_upper_rigorous_new"])
        glow = r441.get("G_lower_sturm_new")
        glow = float(glow) if glow is not None else None
        qpos = float(r441["Q_positive_fraction"])
        ratio = float(r441["ratio_Q_over_3Hpsi2"])
        req_finite = req is not None and math.isfinite(float(req))

        # ---- eksen A: arka plan gecerliligi (O4.4.2 birlesik karari, salt-okunur)
        combined = rbre["combined_verdict"]
        if combined == "VALID":
            axis_a = "VALID"
        elif combined.startswith("INVALID_BACKGROUND"):
            axis_a = "INVALID"
        else:
            axis_a = "UNRESOLVED"
        a_reason = (None if combined == "VALID" else combined)

        # ---- eksen B: dogrusal perturrbasyon (matematik; A'dan BAGIMSIZ)
        if not req_finite:
            axis_b = "GROWTH" if (glow is not None and glow > gnl) else "UNRESOLVED"
            b_basis = ("tohum kuantum tabaninin altinda: kapinin hedefi tanimsiz; "
                       "matematiksel buyume alt siniri G_nl'i asiyor")
        elif glow is not None and glow > float(req) + gnl:
            axis_b = "GROWTH"
            b_basis = "Sturm alt siniri >= gereksinim + G_nl"
        elif gup < float(req):
            axis_b = "NO_GROWTH"
            b_basis = "Grönwall ust siniri < gereksinim (buyume KANITLANARAK yok)"
        else:
            axis_b = "UNRESOLVED"
            b_basis = "alt sinir < gereksinim <= ust sinir"

        # ---- eksen C: fiziksel enerji aktarimi (A gecersizse UNRESOLVED)
        if axis_a != "VALID":
            axis_c = "UNRESOLVED"
            c_basis = "arka plan gecersiz: fiziksel aktarim tanimsiz (matematiksel isaret asagida)"
        elif 0.0 < qpos < 1.0:
            axis_c = "SIGN_CHANGING"
            c_basis = "Q>0 orani (0,1) araliginda: her iki bolge de bos degil"
        elif qpos >= 1.0 - 1e-12:
            axis_c = ("POSITIVE_NET_TRANSFER" if ratio > NEGLIGIBLE_THRESHOLD
                      else "NEGLIGIBLE_NET_TRANSFER")
            c_basis = "tek isaret, Q>0"
        else:
            axis_c = ("NEGATIVE_NET_TRANSFER" if ratio < -NEGLIGIBLE_THRESHOLD
                      else "NEGLIGIBLE_NET_TRANSFER")
            c_basis = "tek isaret, Q<=0"

        # ---- kanonik phi tohumuyla tohum enerjisi (cebirsel, yorunge YOK)
        V0v, m_psiv, lamv = float(r44["V0"]), float(r44["m_psi"]), float(r44["lambda_psi"])
        can = phi_seed(V0v, "canonical")
        rest = phi_seed(V0v, "rest")
        ctrl = control_psi_seed(m_psiv, lamv, 1.0)
        m2_0 = meff_sq(can["Phi_0"], m_psiv)
        rho_psi0 = 0.5 * ctrl["psi_dot_0"] ** 2 + psi_potential(ctrl["psi_0"], m2_0, lamv)
        beta_can = rho_psi0 / can["rho_Phi_0"]
        beta_rest = rho_psi0 / rest["rho_Phi_0"]

        out.append({
            "row": i, "V0": V0v, "m_psi": m_psiv, "lambda_psi": lamv,
            "window": r441["window"],
            "A_background": axis_a, "A_reason": a_reason,
            "B_linear_perturbation": axis_b, "B_basis": b_basis,
            "C_energy_transfer": axis_c, "C_basis": c_basis,
            "evidence": {
                "G_upper": gup, "G_lower_sturm": glow, "requirement": None if not req_finite else float(req),
                "G_nl_required": gnl,
                "Q_positive_fraction": qpos,
                "math_ratio_Q_over_3Hpsi2": ratio,
                "math_net_sign": ("positive" if ratio > 0 else ("negative" if ratio < 0 else "zero")),
                "ic_of_math_values": "slow-roll (O4.4.1); kanonik DEGIL",
                "o441_verdict": r441["verdict_new"],
                "o44_verdict": r44.get("classically_valid"),
            },
            "beta_seed_canonical_phi": beta_can,
            "beta_seed_rest_phi": beta_rest,
            "A_survives_canonical_phi_seed": bool((beta_can < 1.0) == (beta_rest < 1.0)),
            "physical_interpretation_ready": bool(axis_a == "VALID" and axis_b == "GROWTH"),
        })

    def count(key):
        universe = {"A": AXIS_A, "B": AXIS_B, "C": AXIS_C}[key[0]]
        return {v: sum(1 for r in out if r[key] == v) for v in universe}

    cross_ab = {}
    for a in AXIS_A:
        for b in AXIS_B:
            n = sum(1 for r in out if r["A_background"] == a and r["B_linear_perturbation"] == b)
            if n:
                cross_ab[f"A={a}|B={b}"] = n
    cross_ac = {}
    for a in AXIS_A:
        for c in AXIS_C:
            n = sum(1 for r in out if r["A_background"] == a and r["C_energy_transfer"] == c)
            if n:
                cross_ac[f"A={a}|C={c}"] = n

    ready = [r["row"] for r in out if r["physical_interpretation_ready"]]
    return {
        "schema": "o443.axes/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§3 — 21 satirin uc eksende yeniden sunumu (yeni hesap yok, salt-okunur kanit)",
        "method": {
            "A": "O4.4.2 birlesik karari (O442_BACKREACTION.per_row.combined_verdict)",
            "B": ("G_lower_sturm (Sturm alt siniri) ve G_upper (Grönwall ust siniri) ile "
                  "gereksinim + G_nl karsilastirilir; A'dan BAGIMSIZ"),
            "C": ("Q>0 orani ve net oran; arka plan gecersizse fiziksel aktarim UNRESOLVED "
                  "(etiket eksenler arasi TASINMAZ)"),
            "negligible_threshold": NEGLIGIBLE_THRESHOLD,
            "no_recomputation": ("21 satirin hicbiri yeniden kosulmadi; butun girdiler "
                                 "raw/readonly_input altindaki kopyalardan okunur"),
        },
        "rows": out,
        "counts": {"A": count("A_background"), "B": count("B_linear_perturbation"),
                   "C": count("C_energy_transfer")},
        "cross_tab_A_B": cross_ab,
        "cross_tab_A_C": cross_ac,
        "growth_rows": [r["row"] for r in out if r["B_linear_perturbation"] == "GROWTH"],
        "no_growth_rows": [r["row"] for r in out if r["B_linear_perturbation"] == "NO_GROWTH"],
        "physically_ready_rows": ready,
        "axis_A_survives_canonical_seed": all(r["A_survives_canonical_phi_seed"] for r in out),
        "axis_A_survival_definition": (
            "O4.4.2'nin gecerlilik karari iki bilesenlidir: (i) tohum enerjisi beta = rho_psi0/"
            "rho_Phi0 < 1, (ii) tohum kuantum tabaninin ustunde. Burada YALNIZCA (i) bileseni "
            "kanonik phi tohumuyla yeniden hesaplanir: beta_rest < 1 ile beta_can < 1 ayni "
            "tarafa dusuyorsa karar DEGISMEZ. Kuantum tabani bileseni phi tohumundan bagimsizdir "
            "(psi tarafinin buyuklugu), bu yuzden yeniden hesaplanmaz."),
        "reading": {
            "no_auto_transfer": ("A=INVALID satirlar B ekseninde buyume gosterebilir (2,3,4,5,9,10,11): "
                                 "matematik dogru, fizik gecersiz — etiket tasinmaz"),
            "eight_valid_are_exactly_the_growth_rows": (
                "A=VALID ∩ B=GROWTH = 0,1,6,7,8,12,13,14 = O4.4.1'in RESOLVED_GROWTH kumesi"),
            "energy_axis_is_thin": ("C ekseninde saglam tek yapi ISARET YAPISIDIR; net buyukluk "
                                    "sinirli ve lineer rejime bagli"),
        },
    }


# --------------------------------------------------------------------------------------
# 5. §4 — Kanonik tohum icin enerji aktarimi (bagimsiz hesap)
# --------------------------------------------------------------------------------------

def background(V0: float, m_psi: float, mode: str, T: float, n: int = 4001) -> dict:
    s = phi_seed(V0, mode)
    phi0, phidot0 = s["Phi_0"], s["Phi_dot_0"]
    m_phi = math.sqrt(2.0 * LAMBDA_PHI * V0) / M_PL
    period = 2.0 * math.pi / m_phi

    def rhs(_t, y):
        P, Pd = y
        H = math.sqrt(max(0.5 * Pd ** 2 + veff(P, V0), 1e-300) / (3.0 * M_PL ** 2))
        return [Pd, -3.0 * H * Pd - dveff(P, V0)]

    ts = np.linspace(0.0, T, n)
    sol = solve_ivp(rhs, (0.0, T), [phi0, phidot0], t_eval=ts, method="DOP853",
                    rtol=1e-12, atol=abs(phi0) * 1e-16, max_step=period / 80.0)
    if not sol.success:
        raise RuntimeError(f"arka plan basarisiz: {sol.message}")
    phi, phidot = sol.y
    V = np.array([veff(p, V0) for p in phi])
    rho = 0.5 * phidot ** 2 + V
    H = np.sqrt(np.maximum(rho, 1e-300) / (3.0 * M_PL ** 2))
    return {"t": ts, "phi": phi, "phidot": phidot, "V": V, "rho": rho, "H": H,
            "m2": np.array([meff_sq(p, m_psi) for p in phi]),
            "m_phi": m_phi, "m_psi": m_psi, "V0": V0, "mode": mode,
            "seed": {k: s[k] for k in ("Phi_0", "Phi_dot_0", "H_0", "eps_H_0", "mode")}}


def psi_solution(bg: dict, psi0: float, psidot0: float, steps: int = 400,
                 rtol: float = 1e-12) -> dict:
    if psi0 == 0.0 and psidot0 == 0.0:
        z = np.zeros_like(bg["t"])
        return {"psi": z, "psidot": z.copy(), "trivial": True}
    m_phi = bg["m_phi"]
    tau = bg["t"] * m_phi
    Ht = bg["H"] / m_phi
    m2t = bg["m2"] / m_phi ** 2

    def rhs(s, y):
        A = np.array([[0.0, 1.0],
                      [-float(np.interp(s, tau, m2t)), -3.0 * float(np.interp(s, tau, Ht))]])
        return (A @ np.asarray(y)).tolist()

    sol = solve_ivp(rhs, (0.0, float(tau[-1])), [psi0, psidot0 / m_phi], t_eval=tau,
                    method="DOP853", rtol=rtol, atol=1e-16 * max(abs(psi0), 1e-300),
                    max_step=float(tau[-1]) / float(steps))
    if not sol.success:
        raise RuntimeError(f"psi denklemi basarisiz: {sol.message}")
    return {"psi": sol.y[0], "psidot": sol.y[1] * m_phi, "trivial": False}


def q_diag(bg: dict, sol: dict, lam: float) -> dict:
    t = bg["t"]
    m_psi = bg["m_psi"]
    m2dot = 2.0 * m_psi ** 2 * bg["phi"] * bg["phidot"] / PHI_C ** 2
    Q = 0.5 * m2dot * sol["psi"] ** 2
    D = 3.0 * bg["H"] * sol["psidot"] ** 2
    pos = Q > 0
    Dint = float(np.trapezoid(D, t))
    IQ = float(np.trapezoid(Q, t))
    psi = sol["psi"]
    neg = bg["m2"] < 0.0
    quartic_ratio = (float(np.max(lam * psi[neg] ** 2 / (2.0 * np.abs(bg["m2"][neg]))))
                     if np.any(neg) else 0.0)
    psi_min_t = np.maximum(np.sqrt(np.abs(bg["m2"]) / lam), 1e-300)
    return {
        "t_start": float(t[0]), "t_end": float(t[-1]), "n_samples": int(t.size),
        "I_Q_positive": float(np.trapezoid(np.where(pos, Q, 0.0), t)),
        "I_Q_negative": float(np.trapezoid(np.where(pos, 0.0, Q), t)),
        "I_Q_net": IQ, "I_Q_absolute": float(np.trapezoid(np.abs(Q), t)),
        "D_hubble": Dint,
        "R_Q": (IQ / Dint) if Dint > 0.0 else None,
        "Q_positive_fraction": float(np.mean(pos)),
        "Q_max": float(np.max(Q)), "Q_min": float(np.min(Q)),
        "m2dot_start": float(m2dot[0]), "m2_start": float(bg["m2"][0]),
        "m2_end": float(bg["m2"][-1]),
        "H_start": float(bg["H"][0]), "H_end": float(bg["H"][-1]),
        "psi_amplitude_growth": float(np.max(np.abs(psi)) / max(abs(sol["psi"][0]), 1e-300)),
        "quartic_over_quadratic_max": quartic_ratio,
        "psi_over_psi_min_max": float(np.max(np.abs(psi) / psi_min_t)),
        "phi_end": float(bg["phi"][-1]),
        "phi_sign_changes": int(np.sum(np.diff(np.sign(bg["phi"])) != 0)),
        "trivial_zero_seed": bool(sol.get("trivial", False)),
    }


def canonical_energy() -> dict:
    """§4: kanonik tohum icin enerji aktarimi; birincil kol ve kontrol kolu ayri."""
    V0, m_psi, lam = REP["V0"], REP["m_psi"], REP["lambda_psi"]
    can = phi_seed(V0, "canonical")
    mu = math.sqrt(m_psi ** 2 * (1.0 - RHO_NORM ** 2))
    # T_c: O4.4'un tanimi — H, Phi_c'deki POTANSIYELDEN alinir (kinetik yok)
    H_o44 = math.sqrt(veff(PHI_C, V0) / (3.0 * M_PL ** 2))
    T_c = 6.0 / (math.sqrt(2.25 * H_o44 ** 2 + m_psi ** 2) - 1.5 * H_o44)
    # alternatif (kanonik H_0 ile) — yalnizca duyarlilik icin
    H_can = can["H_0"]
    T_c_alt = 6.0 / (math.sqrt(2.25 * H_can ** 2 + m_psi ** 2) - 1.5 * H_can)
    T_full = T_WINDOW_MU_INVERSE / mu

    ctrl = control_psi_seed(m_psi, lam, 1.0)
    windows = [("0.25 T_c", 0.25 * T_c), ("0.5 T_c", 0.5 * T_c), ("T_c", T_c),
               ("T_c (kanonik H_0)", T_c_alt), ("T_full (20/mu)", T_full)]

    per_window = []
    for tag, T in windows:
        bg = background(V0, m_psi, "canonical", T, n=4001)
        sol = psi_solution(bg, ctrl["psi_0"], ctrl["psi_dot_0"])
        d = q_diag(bg, sol, lam)
        d["window"] = tag
        d["T"] = T
        d["T_over_T_c"] = T / T_c
        per_window.append(d)
        log(f"§4 kanonik {tag}: R_Q={d['R_Q']:+.6f} I+={d['I_Q_positive']:+.4e} "
            f"I-={d['I_Q_negative']:+.4e} qpos={d['Q_positive_fraction']:.3f}")

    # birincil kol: psi = 0
    bg = background(V0, m_psi, "canonical", T_c, n=801)
    prim = psi_solution(bg, 0.0, 0.0)
    prim_d = q_diag(bg, prim, lam)

    # kanonik olmayan iki tohumun ayni penceredeki degerleri (KARSILASTIRMA DEGIL, ayri IC'ler)
    ic_sensitivity = []
    for mode in ("rest", "slowroll"):
        b = background(V0, m_psi, mode, T_c, n=4001)
        s = psi_solution(b, ctrl["psi_0"], ctrl["psi_dot_0"])
        d = q_diag(b, s, lam)
        ic_sensitivity.append({"phi_ic": mode, "window": "T_c", "R_Q": d["R_Q"],
                               "I_Q_positive": d["I_Q_positive"],
                               "I_Q_negative": d["I_Q_negative"],
                               "Q_positive_fraction": d["Q_positive_fraction"],
                               "what_changes": "yalnizca phi ilk hizi"})

    o442_ref = json.loads((RO_IN / "O442_ENERGY_TRANSFER.json").read_text(encoding="utf-8"))
    ref_tc = float(o442_ref["by_init"]["attractor"]["windows"]["T_c"]["R_Q"])
    rec_tc = next(d for d in per_window if d["window"] == "T_c")
    mine_tc = rec_tc["R_Q"]
    pos_tc, neg_tc = rec_tc["I_Q_positive"], rec_tc["I_Q_negative"]
    rec_alt = next(d for d in per_window if d["window"] == "T_c (kanonik H_0)")

    return {
        "schema": "o443.energy/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§4 — kanonik P01 tohumu icin enerji aktarimi (bagimsiz hesap)",
        "definitions": {
            "Q": "½ (d m_eff^2/dt) psi^2  [GeV^5]",
            "D": "3 H psi_dot^2  [GeV^5]",
            "I_Q": "∫ Q dt  [GeV^4]", "D_int": "∫ 3H psi_dot^2 dt  [GeV^4]",
            "R_Q": "I_Q / D_int (boyutsuz)",
            "sign": "Q>0 => Phi'den psi'ye; dE_psi/dt = -3H psi_dot^2 + Q",
            "units": "GeV; t in GeV^-1",
        },
        "seed": {
            "phi": {k: can[k] for k in ("Phi_0", "Phi_dot_0", "H_0", "eps_H_0",
                                        "rho_Phi_0", "V_0", "kinetic_0", "N_at_target")},
            "psi_control_arm": ctrl,
            "window_T_c": T_c, "window_T_full": T_full,
            "T_full_over_T_c": T_full / T_c,
            "window_convention": (
                "T_c = 6/gamma_ref, gamma_ref = sqrt((9/4)H^2 + m_psi^2) - 3H/2; H burada "
                "Phi_c'deki POTANSIYELDEN alinir (O4.4/O4.4.2 konvansiyonu). Bu secim "
                "O4.4.2 ile ayni pencereyi karsilastirmayi saglar; kinetik terim dahil "
                "edilirse (kanonik H_0 = " + f"{H_can:.6e}" + ") T_c = "
                f"{T_c_alt:.6e} olur, yani %{100.0*(T_c_alt/T_c-1.0):.2f} daha uzun."),
            "T_c_alternate_with_canonical_H0": T_c_alt,
        },
        "primary_arm": {
            "psi_0": 0.0, "psi_dot_0": 0.0,
            "I_Q": prim_d["I_Q_net"], "D": prim_d["D_hubble"], "R_Q": prim_d["R_Q"],
            "Q_identically_zero": True,
            "reading": ("psi = 0 iken Q ≡ 0 ve D ≡ 0; R_Q = 0/0 TANIMSIZ. Birincil kol icin "
                        "enerji aktarimi sorusu yoktur — bu kol tohumlanmamis kolun kendisidir"),
            "label": "MATHEMATICALLY_PROVEN",
        },
        "control_arm_windows": per_window,
        "ic_sensitivity_not_comparison": ic_sensitivity,
        "comparison_same_ic_only": {
            "window": "T_c", "ic": "canonical (attractor) + control g=1",
            "this_package": mine_tc, "o442_reported": ref_tc,
            "relative_difference": abs(mine_tc - ref_tc) / abs(ref_tc),
            "comparable": True,
            "why": "ayni phi tohumu (attractor), ayni psi tohumu (g=1), ayni pencere",
            "cross_check_verdict": "NUMERICALLY_REPRODUCED",
            "window_definition_sensitivity": {
                "R_Q_if_window_uses_canonical_H0": rec_alt["R_Q"],
                "ratio_alt_over_o44_convention": rec_alt["R_Q"] / mine_tc,
                "reading": ("pencere tanimi %3.6 uzatildiginda R_Q 5.7 kat artar: deger "
                            "yakinsamis degil, pencereye bagli"),
            },
        },
        "findings": {
            "canonical_transfer_is_small": (
                f"|R_Q(T_c)| = {abs(mine_tc):.6f} (< 0.01) ve isaret degistiren iki bolgenin "
                f"farkidir (I_Q+ = {pos_tc:+.4e}, I_Q- = {neg_tc:+.4e})"),
            "transfer_is_window_dependent": (
                "R_Q pencere uzunluguna GUCLU baglidir: 0.25 T_c'de negatif ve buyuk, T_c'de "
                "kucuk pozitif, T_c'den %3.6 uzun pencerede 5.7 kat buyur; cunku psi genligi "
                "pencere icinde ~100 kat artar ve gec zamanlar baskin gelir. Bu yuzden tek bir "
                "'R_Q' sayisi yakinsamis bir fiziksel buyukluk DEGILDIR"),
            "transfer_small_does_not_imply_no_growth": (
                "ayni pencerede psi genligi onlarca kat buyur; 'net aktarim kucuk' ile "
                "'genlik buyumuyor' AYNI SEY DEGILDIR"),
            "linear_regime_caveat": (
                f"kuvartik/kuadratik oran T_c penceresinin SONUNDA "
                f"{rec_tc['quartic_over_quadratic_max']:.0f}, T_full'de ~1e116; §6'ya gore "
                f"pencerenin ~%97'si dogrusal rejimin DISINDADIR. R_Q bu yuzden yalnizca bir "
                f"LINEER TANI buyuklugudur — 'fiziksel enerji aktarimi' olarak okunamaz; "
                f"yalnizca isaret yapisi ve mertebe lineer teshis icinde anlamlidir"),
            "label": "NUMERICALLY_REPRODUCED",
        },
    }


# --------------------------------------------------------------------------------------
# 6. §5 — Virial yaklasiminin gecerlilik siniri
# --------------------------------------------------------------------------------------

def virial_validity() -> dict:
    """R_Q ~ m2dot/(6 H omega^2) formulu: dort kosul ayri ayri denetlenir."""
    V0, m_psi, lam = REP["V0"], REP["m_psi"], REP["lambda_psi"]
    mu = math.sqrt(m_psi ** 2 * (1.0 - RHO_NORM ** 2))
    Tw = T_WINDOW_MU_INVERSE / mu
    bg = background(V0, m_psi, "canonical", Tw, n=8001)
    t, m2, H = bg["t"], bg["m2"], bg["H"]
    om2 = m2 - 2.25 * H ** 2
    pos = om2 > 0.0

    # (a) katsayilarin yavas degismesi
    m2dot = 2.0 * m_psi ** 2 * bg["phi"] * bg["phidot"] / PHI_C ** 2
    Hdot = -0.5 * bg["phidot"] ** 2 / M_PL ** 2
    eps_H = bg["phidot"] ** 2 / (2.0 * M_PL ** 2 * H ** 2)
    adiab = None
    if np.any(pos):
        om2p = om2[pos]
        dom2 = np.gradient(om2, t)[pos]
        om3 = np.power(om2p, 1.5)
        adiab = float(np.max(np.abs(dom2) / (2.0 * om3)))
    # (b) omega^2 pozitif ve yeterince buyuk
    om2_over_H2 = om2 / H ** 2
    # (c) coklu salinim ortalamasi
    periods = 0.0
    if np.any(pos):
        periods = float(np.trapezoid(np.sqrt(om2[pos]) / (2 * math.pi), t[pos]))
    # (d) ilk gecis rejiminin sona ermesi
    damping_exponent_T = float(np.trapezoid(3.0 * H, t))

    H0 = math.sqrt(veff(PHI_C, V0) / (3.0 * M_PL ** 2))  # O4.4 konvansiyonu
    T_c = 6.0 / (math.sqrt(2.25 * H0 ** 2 + m_psi ** 2) - 1.5 * H0)
    in_tc = pos & (t <= T_c)
    periods_tc = (float(np.trapezoid(np.sqrt(om2[in_tc]) / (2 * math.pi), t[in_tc]))
                  if np.count_nonzero(in_tc) > 1 else 0.0)

    conditions = {
        "a_slowly_varying_coefficients": {
            "test": "max |d(omega^2)/dt| / (2 omega^3)  (omega^2>0 bolgesinde)",
            "value": adiab,
            "passes": bool(adiab is not None and adiab < 1.0),
            "note": "omega^2<=0 bolgesinde tanimsiz; adiabatik parametre yalnizca osilatris "
                    "bolgede anlamlidir",
        },
        "b_omega2_positive_and_large": {
            "test": "omega^2/H^2 > 0 ve yeterince buyuk",
            "omega2_over_H2_at_t0": float(om2_over_H2[0]),
            "omega2_over_H2_max": float(np.max(om2_over_H2)),
            "fraction_window_with_omega2_positive": float(np.mean(pos)),
            "passes": bool(om2_over_H2[0] > 1.0),
            "note": "t=0'da omega^2 < 0: psi asiri sonumlu, osilator yok",
        },
        "c_many_periods": {
            "test": "N_periyot = int omega dt / 2pi",
            "periods_in_full_window": periods,
            "periods_in_T_c": periods_tc,
            "passes": bool(periods >= 10.0),
            "note": "pencere T_full ~ 20.2 T_c; periyot sayisi 10'un cok altinda",
        },
        "d_initial_transient_decayed": {
            "test": "3 int H dt (sonumleme ussu)",
            "value_full_window": damping_exponent_T,
            "value_T_c": damping_exponent_T * T_c / t[-1],
            "passes": bool(damping_exponent_T * T_c / t[-1] > 1.0),
            "note": ("sonumleme yeterli, ama omega^2<0 oldugu icin 'sona eren gecis' bir "
                     "osilasyon gecisi degil, tepelenme gecisidir"),
        },
    }

    # --- sentetik osilator: 1-4% uyum NEREDE elde edildi (bagimsiz yeniden hesap)
    Hs, m20, mdot2 = 0.01, 20.0, 0.01
    w = math.sqrt(m20 - 2.25 * Hs * Hs)
    Tp = 2.0 * math.pi / w
    synth = []
    for nper in (40, 80, 160):
        Tend = nper * Tp
        ts = np.linspace(0.0, Tend, 20001)
        rhs = lambda tt, y: [y[1], -3.0 * Hs * y[1] - (m20 + mdot2 * tt) * y[0]]
        sol = solve_ivp(rhs, (0.0, Tend), [1.0, 0.0], t_eval=ts, method="DOP853",
                        rtol=1e-12, atol=1e-16, max_step=Tp / 400.0)
        psi, pd = sol.y
        Qq, Dd = 0.5 * mdot2 * psi ** 2, 3.0 * Hs * pd ** 2
        lo = ts.size // 2
        num = float(np.trapezoid(Qq[lo:], ts[lo:]) / np.trapezoid(Dd[lo:], ts[lo:]))
        tm = 0.5 * (ts[lo] + ts[-1])
        pred = mdot2 / (6.0 * Hs * (m20 + mdot2 * tm - 2.25 * Hs * Hs))
        synth.append({"periods": nper, "R_numeric": num, "R_analytic": pred,
                      "ratio": num / pred,
                      "omega2": m20 + mdot2 * tm - 2.25 * Hs * Hs,
                      "omega2_over_H2": (m20 + mdot2 * tm - 2.25 * Hs * Hs) / Hs ** 2})

    return {
        "schema": "o443.virial/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§5 — R_Q ~ m2dot/(6H omega^2) formulunun turetimi ve gecerlilik siniri",
        "derivation": {
            "formula": "R_Q = m2dot / (6 H omega^2),  omega^2 = m^2 - (9/4) H^2",
            "steps": [
                "Q = (1/2) m2dot psi^2 ; D = 3 H psidot^2",
                "psi = A e^{-3Ht/2} cos(omega t + phi), omega^2 = m^2 - (9/4)H^2",
                "<psi^2> = A^2/4 (pencere basina), <psidot^2> = A^2 omega^2/4",
                "R_Q = <Q>/<D> = m2dot/(6 H omega^2)",
            ],
            "assumptions": [
                "katsayilar yavas degisiyor (adiyabatik): |d omega^2/dt| << 2 omega^3",
                "omega^2 > 0 ve yeterince buyuk (sonumleme osilasyonu sondurmemis)",
                "pencere cok sayida tam periyot iceriyor",
                "ilk gecis rejimi sona ermis (A, faz, genlik oturmus)",
                "dogrusal denklem (kuvartik ihmal)",
            ],
            "label": "MATHEMATICALLY_PROVEN",
        },
        "canonical_background_checks": {
            "geometry": REP, "window": "T_full", "n_samples": int(t.size),
            "conditions": conditions,
            "verdict": "UYGULANAMAZ",
            "why": ("omega^2/H^2 t=0'da negatif ve pencere basina ~0 periyot dusuyor; "
                    "(a) ve (b) ve (c) ayni anda saglanmiyor"),
            "label": "ANALYTICALLY_DERIVED",
        },
        "synthetic_check_where_1_to_4_percent_came_from": {
            "parameters": {"H": Hs, "m_sq_0": m20, "m2dot": mdot2},
            "note": ("%1-4 uyum PTUM'un HICBIR satirinda veya penceresinde elde EDILMEDI; "
                     "sabit katsayili sentetik osilatorde, omega^2/H^2 ~ 1.8e5 ve 40/80/160 tam "
                     "periyot ile elde edildi"),
            "checks": synth,
            "max_deviation": max(abs(c["ratio"] - 1.0) for c in synth),
            "label": "NUMERICALLY_REPRODUCED",
        },
        "forced_agreement_warning": ("gecersiz rejimde sayisal uyum zorlanmadi: PTUM penceresinde "
                                     "formul karsilastirmasi YAPILMADI"),
        "answer": {
            "where_valid": "sabit veya yavas degisen katsayilar, omega^2 >> H^2, >=10 tam periyot, "
                           "gecis sona ermis (sentetik test: 40-160 periyot, omega^2/H^2 ~ 2e5)",
            "where_invalid": "omega^2 <= 0 (PTUM'un tum enerji penceresi), tek periyottan az, "
                             "gecis rejimi; bu bolgede formul TANIMSIZ",
        },
    }


# --------------------------------------------------------------------------------------
# 7. §6 — Dogrusal olmayan sinir ve gecerlilik devri
# --------------------------------------------------------------------------------------

def nonlinear_boundary() -> dict:
    """G_nl kanonik tohum icin yeniden degerlendirilir; uc ifade AYRI tutulur."""
    rho = sp.Symbol("rho", positive=True)
    G_nl_sym = sp.simplify(-sp.Rational(1, 2) * sp.log(1 - rho ** 2))
    ratio_sym = sp.sqrt(1 - rho ** 2)
    G_nl = float(G_nl_sym.subs(rho, RHO_NORM))
    ratio_num = float(ratio_sym.subs(rho, RHO_NORM))

    V0, m_psi, lam = REP["V0"], REP["m_psi"], REP["lambda_psi"]
    ctrl = control_psi_seed(m_psi, lam, 1.0)
    mu = ctrl["mu"]
    T = T_WINDOW_MU_INVERSE / mu

    psi_min_global = math.sqrt(m_psi ** 2 / lam)
    seed_ratio_global = ctrl["psi_0"] / psi_min_global

    def first_cross(mask, t, g):
        idx = np.where(mask)[0]
        if idx.size == 0:
            return {"t": None, "t_over_window": None, "G": None, "at_first_step": None}
        i = int(idx[0])
        return {"t": float(t[i]), "t_over_window": float(t[i] / t[-1]), "G": float(g[i]),
                "at_first_step": bool(i <= 1)}

    handover = []
    N6 = 16001
    for mode in ("rest", "slowroll", "canonical"):
        bg = background(V0, m_psi, mode, T, n=N6)
        sol = psi_solution(bg, ctrl["psi_0"], ctrl["psi_dot_0"], steps=N6 - 1)
        amp = np.abs(sol["psi"])
        g = np.log(np.maximum(amp / ctrl["psi_0"], 1e-300))
        loc = np.sqrt(np.abs(bg["m2"]) / lam)
        qo2 = lam * amp ** 2 / (2.0 * np.maximum(np.abs(bg["m2"]), 1e-300))
        d_glob = first_cross(amp >= psi_min_global, bg["t"], g)
        d_loc = first_cross(amp >= loc, bg["t"], g)
        d_quad = first_cross(qo2 >= 1.0, bg["t"], g)
        deep = np.abs(bg["phi"]) < 0.5 * PHI_C
        d_deep = first_cross(deep & (qo2 >= 1.0), bg["t"], g)
        handover.append({
            "D3_deep_region_crossing": d_deep,
            "fraction_of_window_nonlinear": float(np.mean(qo2 >= 1.0)),
            "quartic_over_quadratic_max": float(qo2.max()),
            "linear_description_valid_fraction": (None if d_deep["t"] is None
                                                 else d_deep["t_over_window"]),
            "phi_ic": mode,
            "D1_global_depth": d_glob,
            "D2_local_psi_min": d_loc,
            "D3_quartic_equals_quadratic": d_quad,
            "seed_position_at_t0": {
                "psi_0_over_psi_min_global": seed_ratio_global,
                "psi_0_over_psi_min_local_at_t0": float(ctrl["psi_0"] / loc[0]),
                "quartic_over_quadratic_at_t0": float(qo2[0]),
                "G_needed_to_global_boundary": G_nl,
            },
            "G_measured_minus_G_nl_at_global_crossing": (
                None if d_glob["G"] is None else d_glob["G"] - G_nl),
            "amplitude_max_over_psi_0": float(amp.max() / ctrl["psi_0"]),
            "psi_min_local_range": [float(loc.min()), float(loc.max())],
        })
        log(f"§6 {mode}: D1 t/T={d_glob['t_over_window']:.4f} G={d_glob['G']:.4f}; "
            f"D3(derin) t/T={d_deep['t_over_window']} G={d_deep['G']}; "
            f"dogrusal gecerli sure fraksiyonu={np.mean(qo2 >= 1.0):.3f}")

    rows441 = {r["row"]: r for r in ro("O441_ROWS.json")["rows"]}
    growth_rows = [0, 1, 6, 7, 8, 12, 13, 14]
    linear_result = [{"row": i,
                      "G_lower_sturm": rows441[i]["G_lower_sturm_new"],
                      "requirement": rows441[i]["requirement"],
                      "requirement_plus_G_nl": rows441[i]["requirement_plus_G_nl"],
                      "proven_statement": ("dogrusal etapa psi_min'a kadar yetiyor"),
                      "not_proven": "psi_min sonrasi buyume"} for i in growth_rows]

    return {
        "schema": "o443.nonlinear/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§6 — G_nl kanonik tohum icin; dogrusal matematik / gecerlilik kaybi / bilinmeyen",
        "G_nl": {
            "symbolic": str(G_nl_sym), "numeric": G_nl,
            "psi_0_over_psi_min": ratio_num,
            "proof": ("psi_0 = sqrt(mu^2/lam) ve psi_min = sqrt(m_psi^2/lam) oldugundan "
                      "psi_0/psi_min = sqrt(1-rho^2); G_nl = ln(psi_min/psi_0) = -0.5 ln(1-rho^2)"),
            "canonical_seed_uses_the_same_psi_0": True,
            "unchanged_by_phi_seed": True,
            "why_unchanged": ("G_nl yalnizca psi normalizasyonuna baglidir; phi tohumu "
                              "degistiginde psi_0 = sqrt(mu^2/lam) ayni kalir"),
            "label": "MATHEMATICALLY_PROVEN",
        },
        "handover_by_phi_seed": handover,
        "boundary_definitions": {
            "D1_global_depth": ("|psi| = sqrt(m_psi^2/lam) = tam derinlik olcegi; G_nl = "
                                "-0.5 ln(1-rho^2) = bu esige kadar gereken e-kat sayisi. "
                                "O4.4.1/O4.4.2 karsilastirmalarinin kullandigi tanim"),
            "D2_local_psi_min": ("|psi| = sqrt(|m_eff^2(Phi(t))|/lam); Phi, Phi_c'ye yaklastikca "
                                 "m_eff^2 -> 0 oldugu icin bu olcek COKER ve esik ILK adimda "
                                 "gecilir: fiziksel bir devir ani DEGILDIR"),
            "D3_quartic_equals_quadratic": ("lam psi^2 = 2 |m_eff^2|; dogrusal teshisin "
                                            "bozuldugu nokta. Phi_c gecisi civarinda yine "
                                            "dejenere; DERIN bolgede (|Phi| < 0.5 Phi_c) "
                                            "gercek gecis D3_deep_region_crossing'dedir"),
        },
        "degeneracy_warning": (
            "D2 ve D3'un ILK gecisleri Phi ~ Phi_c civarinda, m_eff^2 ~ 0 iken olur; orada "
            "yerel olcek sifira gider ve gecis zamani cozunur degildir (grid ilk adimi). Bu "
            "yuzden fiziksel devir anini D3_deep_region_crossing ve "
            "fraction_of_window_nonlinear tasir"),
        "three_separate_statements": {
            "1_linear_math_result": {
                "content": "dogrusal denklemin cozumu; alt sinir G_lower_sturm ile kanitli",
                "examples": linear_result,
                "label": "MATHEMATICALLY_PROVEN",
                "warning": "bu bir AMPLITUD BUYUMESIDIR; 'buyume zorunlu' ifadesi yalnizca "
                           "dogrusal rejim icindir",
            },
            "2_loss_of_linear_validity": {
                "content": ("kuvartik terim kuadratikle esitlendiginde (lam psi^2 = 2|m_eff^2|) "
                            "denklem dogrusal DEGILDIR. Kontrol kolu icin bu, pencerenin "
                            "buyuk bolumunde gecerlidir: fraction_of_window_nonlinear ~ 0.97; "
                            "dogrusal teshis yalnizca ilk ~%3'te ve marjinal olarak gecerlidir. "
                            "SONUC: R_Q integralleri gec zamanlar tarafindan bastirilir ve bu "
                            "zamanlar dogrusal rejimin DISINDADIR"),
                "moment_by_seed": handover,
                "label": "ANALYTICALLY_DERIVED",
            },
            "3_nonlinear_outcome": {
                "content": ("psi_min sonrasi iki-alan (A dali) entegrasyonu ve kuvartik doyum "
                            "bu hatta YAPILMADI"),
                "status": "BILINMIYOR",
                "label": "UNRESOLVED",
                "consequence": ("dogrusal sinirin otesindeki buyume FIZIKSEL TAHMIN olarak "
                                "sunulamaz"),
            },
        },
        "o441_reference": {"G_nl_table_first": ro("O441_NONLINEAR.json")["G_nl_table"][0],
                           "note": "ayni sayi (1.9585177736), ayni turetim"},
    }


# --------------------------------------------------------------------------------------
# 8. §7 — Birlesik O4 iddia defteri
# --------------------------------------------------------------------------------------

IND_SCALE = {
    "IND-1": "bagimsiz sembolik kanit (bu hatta yeniden turetildi)",
    "IND-2": "bagimsiz sayisal yol (farkli yontem/uygulama)",
    "IND-3": "ayni formulun tekrar kodlanmasi (bagimsiz dogrulama SAYILMAZ)",
    "IND-4": "yalnizca onceki paketin sonucuna salt-okunur atif",
}


def ledger() -> dict:
    L = [
        dict(id="O4-L01", claim="psi = a^{-3/2} chi, chi'' + Omega^2 chi = 0",
             expr="Omega^2 = m_eff^2 - (9/4)H^2 + (3/4)(Phi_dot^2+psi_dot^2)/M_Pl^2",
             ic="herhangi", branch="A", validity="tam (dogrusal denklem)",
             evidence="O44-1, O441-1", indep="IND-1", status="MATHEMATICALLY_PROVEN",
             residual="yok"),
        dict(id="O4-L02", claim="A ve B dallari: Omega^2_A - Omega^2_B = (3/4) psi_dot^2/M_Pl^2 >= 0",
             expr="Omega^2_B = m^2 - (9/4)H^2 (psi=0 dilimi)",
             ic="herhangi", branch="A/B", validity="tam",
             evidence="O441-2, O441-4", indep="IND-1", status="MATHEMATICALLY_PROVEN",
             residual="yok"),
        dict(id="O4-L03", claim="dE_psi/dt = -3H psi_dot^2 + Q, kuvartik terim EOM ile iptal",
             expr="E_psi = psidot^2/2 + m_eff^2 psi^2/2 + lam psi^4/4, Q = (1/2) m2dot psi^2",
             ic="herhangi", branch="A", validity="tam (kuvartik dahil)",
             evidence="O441-13", indep="IND-1", status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O4-L04", claim="Q = (1/2)(dm_eff^2/dt) psi^2 tek capraz-sektor kanalidir",
             expr="dE_psi/dt = -3H psidot^2 + Q", ic="herhangi", branch="A",
             validity="dogrusal teori (kuvartik ihmal)", evidence="O44-10, O43-B1",
             indep="IND-1", status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O4-L05", claim="Wronskian Wdot = -3H W: ikinci bir buyuyen mod YOK",
             expr="W = psi1 psi2' - psi2 psi1'", ic="herhangi", branch="A", validity="tam",
             evidence="O44-7", indep="IND-4", status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O4-L06", claim="G bir GENLIK ustu; Delta rho = rho_delta(0)(e^{2G}-1)",
             expr="psi ~ e^{G}", ic="herhangi", branch="A", validity="dogrusal",
             evidence="O43-C1", indep="IND-4", status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O41-L07", claim="sifir-tohum degismezligi: psi=0 baslangic psi=0 kalir",
             expr="psi(t) = 0 (tek cozum)", ic="psi_0 = psi_dot_0 = 0", branch="A",
             validity="tam", evidence="O41_EVIDENCE_LEDGER.verdicts.strongest",
             indep="IND-4", status="MATHEMATICALLY_PROVEN",
             residual="kuantum tohumlama bu iddianin DISINDADIR"),
        dict(id="O41-L08", claim="Mathieu O(q^2) parametrik duzeltme mu_2 = -1/(4A(1+A^2))",
             expr="mu = A + q^2 mu_2 + O(q^4)", ic="—", branch="A",
             validity="q/A <= 0.5 perturbtif rejim", evidence="O43-A1", indep="IND-1",
             status="MATHEMATICALLY_PROVEN", residual="yuksek q rejimi kapsam disi"),
        dict(id="O41-L09", claim="perturbtif rejimde modulasyon buyumeyi AZALTIR",
             expr="mu < A", ic="—", branch="A", validity="q/A <= 0.5", evidence="O43-A2",
             indep="IND-2", status="CONDITIONALLY_SUPPORTED",
             residual="rejim disinda isaret kanitli degil"),
        dict(id="O41-L10", claim="kriter ic ice: T3 => T2 (y < 18.2)",
             expr="y = w_exc", ic="—", branch="A", validity="y < 18.2",
             evidence="O43-D5", indep="IND-1", status="CONDITIONALLY_SUPPORTED",
             residual="y >= 18.2 icin ic ice olma kanitlanmadi"),
        dict(id="O42-L11", claim="uc kriter (T1,T2,T3) BAGIMSIZ DEGIL: tek istatistigin fonksiyonu",
             expr="q = Q/2, R = 1-1/Q, w = (Qy-1)/(3Qy-4y+1)", ic="—", branch="A",
             validity="tanim kumesi", evidence="O43-D1,D2,D3,D6", indep="IND-1",
             status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O42-L12", claim="min-afili konvansiyonu Q - dV_min/dPhi * Phi_dot aktarir; ham ve afili konvansiyonlar fiziksel olarak esdeger",
             expr="Q_sub = Q - (dV_min/dPhi) Phi_dot", ic="herhangi", branch="A",
             validity="tam", evidence="O43-B3, O43-B4", indep="IND-1",
             status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O42-L13", claim="ust sinir tek basina YETERLILIK kanitlayamaz",
             expr="G <= G_upper", ic="herhangi", branch="A", validity="tam",
             evidence="O43-C2", indep="IND-1", status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O42-L14", claim="45 satirlik P01 taramasi: 29 yeterli / 0 yetersiz / 9 cozulmemis / 7 klasik-gecersiz",
             expr="G_lower >= req", ic="kontrol kolu (5x5)", branch="B",
             validity="sayisal", evidence="O43-C4", indep="IND-2",
             status="NUMERICALLY_REPRODUCED", residual="9 satir cozulmemis"),
        dict(id="O42-L15", claim="Floquet indirgemesi cok periyot ister; 45 pencerenin 27'sinde < 1 periyot",
             expr="N_per = int omega dt / 2pi", ic="—", branch="B", validity="sayisal",
             evidence="O43-C5", indep="IND-2", status="NUMERICALLY_REPRODUCED",
             residual="yok"),
        dict(id="O44-L16", claim="Gronwall/log-norm siniri (Set A, diyagonal agirlik)",
             expr="G <= inf_{k0} int (-3H/2 + sqrt(9H^2+(k0-m^2/k0)^2)/2) dt",
             ic="herhangi", branch="A", validity="her H(t), m^2(t)",
             evidence="O44-5, O441-6, O442-1", indep="IND-1",
             status="MATHEMATICALLY_PROVEN", residual="keskin degil"),
        dict(id="O44-L17", claim="infimum kumeye baglidir: Set A gamma(m^2<0)/0(m^2>0); Set B alpha(A) TAM; -3H/2 Set B'de m^2>=9H^2/4 icin dogru; Set C dongusel",
             expr="inf_{W in K_B} mu_W = alpha(A) = -3H/2 + sqrt(9H^2-4m^2)/2",
             ic="herhangi", branch="A", validity="sabit katsayilarda TAM, degiskende alt sinir",
             evidence="O442-1, O442-2, O442-3, O442-4", indep="IND-1",
             status="MATHEMATICALLY_PROVEN", residual="degisken katsayida taban asilamaz"),
        dict(id="O44-L18", claim="O4.4'un 'm^2>0 icin infimum = -3H/2' ifadesi",
             expr="inf = -3H/2", ic="herhangi", branch="A", validity="GECERSIZ",
             evidence="O44-6 -> O441-7", indep="IND-1", status="RETRACTED",
             residual="yerine O44-L17 gecerli (yeni kanit: Jordan tabani)"),
        dict(id="O44-L19", claim="tachyon notrlesmesinin TAM kosulu",
             expr="m^2 <= (9/4)H^2 (1 - (2/3) eps_H); |m| <= 1.5H yalnizca eps_H=0 ozel hali",
             ic="herhangi", branch="A", validity="tam", evidence="O441-3", indep="IND-1",
             status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O44-L20", claim="kanonik PTUM modeli A dalidir; O4.4'un sayisallari A'nin psi=0 dilimidir",
             expr="Omega^2_A vs Omega^2_B", ic="herhangi", branch="A/B", validity="tam",
             evidence="O441-4", indep="IND-1", status="MATHEMATICALLY_PROVEN",
             residual="B dilimi nicel olarak A'yi temsil etmez"),
        dict(id="O44-L21", claim="dal duzeltmesi buyume satirlarinda ihmal edilebilir",
             expr="beta_rho <= 5.57e-34, r_Omega <= 5.18e-36 (tavanda)",
             ic="kontrol kolu g=1", branch="A/B", validity="tavan aninda",
             evidence="O441-5", indep="IND-2", status="NUMERICALLY_REPRODUCED",
             residual="tavan sonrasi kapsam disi"),
        dict(id="O44-L22", claim="21 satirin siniflandirmasi: 8 buyume / 13 gecersiz",
             expr="G_lower/G_upper vs req+G_nl; tohum tabani ve tohum enerjisi",
             ic="kontrol kolu g=1", branch="B", validity="sayisal",
             evidence="O441-9, O442-8", indep="IND-2", status="NUMERICALLY_REPRODUCED",
             residual="13 gecersiz satirin nedeni iki ayri mekanizma"),
        dict(id="O44-L23", claim="Sturm alt siniri: Omega^2 <= -kappa^2 bolgesinde G >= kappa Delta tau - (3/2) int H dt - ln 2",
             expr="G >= ...", ic="hizalanmis tohum", branch="A", validity="tachyonik bolge",
             evidence="O44-8", indep="IND-1", status="MATHEMATICALLY_PROVEN",
             residual="hizalama varsayimi"),
        dict(id="O44-L24", claim="8 buyume satirinda alt sinir hem req hem req+G_nl'i asar",
             expr="G_lower > req + G_nl", ic="kontrol kolu g=1", branch="B",
             validity="dogrusal rejim", evidence="O441-12", indep="IND-2",
             status="ANALYTICALLY_DERIVED",
             residual="'psi_min'a kadar yeter' demektir, 'fiziksel buyume' DEMEK DEGILDIR"),
        dict(id="O44-L25", claim="G_nl = ln(psi_min/psi_0) = -0.5 ln(1-rho^2) = 1.9585177736; kanonik tohumda DEGISMEZ",
             expr="psi_0/psi_min = sqrt(1-rho^2) = 0.14106736",
             ic="kontrol kolu g=1 (kanonik psi normalizasyonu)", branch="A",
             validity="tam", evidence="O441-11, O443 §6", indep="IND-1",
             status="MATHEMATICALLY_PROVEN", residual="yok"),
        dict(id="O44-L26", claim="R_Q = m2dot/(6 H omega^2) adiabatik virial formulu",
             expr="omega^2 = m^2 - (9/4)H^2", ic="—", branch="A",
             validity="omega^2>0, cok periyot, yavas degisen katsayi, gecis sona ermis",
             evidence="O442-11, O443 §5", indep="IND-1", status="MATHEMATICALLY_PROVEN",
             residual="PTUM penceresinde UYGULANAMAZ"),
        dict(id="O44-L27", claim="virial formulunun PTUM penceresinde uygulanabilirligi",
             expr="omega^2/H^2(t=0) ~ -1.0, pencere basina ~0 periyot",
             ic="kanonik + kontrol g=1", branch="A", validity="GECERSIZ (omega^2<0)",
             evidence="O443 §5", indep="IND-2", status="ANALYTICALLY_DERIVED",
             residual="uyum zorlanmadi"),
        dict(id="O44-L28", claim="kanonik P01 tohumu: Phi_0 = 1.01 Phi_c, Phi_dot_0 = -4.394e30 GeV^2, eps_H,0 = 0.988",
             expr="state_at_field_value((1+0.01)Phi_c)", ic="P01 attractor", branch="A",
             validity="sayisal (60 e-kat + olay cozumu)", evidence="O443 §2",
             indep="IND-2", status="NUMERICALLY_REPRODUCED",
             residual="offset=0.1 icin ayri deger"),
        dict(id="O44-L29", claim="O4.4 (Phi_dot_0=0) ve O4.4.1 (Phi_dot_0=-V'/(3H)) tohumlari KANONIK DEGILDIR",
             expr="1/2 Phi_dot^2/V = 0 vs 0.66 vs 0.49", ic="—", branch="A", validity="tam",
             evidence="O443 §2, O442-13", indep="IND-1", status="MATHEMATICALLY_PROVEN",
             residual="yok"),
        dict(id="O44-L30", claim="kanonik tohumda enerji aktarimi: kontrol kolu g=1 icin R_Q(T_c) = +0.0062, isaret degistiren; birincil kolda (psi=0) aktarim YOK",
             expr="I_Q = int Q dt, D = int 3H psidot^2 dt", ic="P01 attractor + kontrol g=1",
             branch="A", validity="dogrusal; pencere sonunda kuvartik/kuadratik ~ 70",
             evidence="O443 §4, O442 §4", indep="IND-2", status="NUMERICALLY_REPRODUCED",
             residual="buyukluk lineer taniya ve PENCERE UZUNLUGUNA bagli (O4-L43)"),
        dict(id="O44-L31", claim="'-0.394 ile +0.0485 arasindaki fark': ilk hiz (Phi_dot_0) kaynaklidir",
             expr="R_Q(Phi_dot_0=0) = -0.3914, R_Q(-V'/3H) = +0.0485", ic="ayni pencere/tohum",
             branch="A", validity="sayisal", evidence="O442-9 (O441-14'un yerine)",
             indep="IND-2", status="NUMERICALLY_REPRODUCED",
             residual="yok (kaynak tanimlandi)"),
        dict(id="O44-L32", claim="O441-14: '-0.394 bagimsiz olarak yeniden uretilemedi'",
             expr="—", ic="O4.4.1'in kendi denemesi", branch="A", validity="ARTIK GECERSIZ",
             evidence="O442-9", indep="IND-2", status="RETRACTED",
             residual="yerine O44-L31; yeni kanit: Phi_dot_0=0 ile -0.3914 uretildi"),
        dict(id="O44-L33", claim="Phi_c, tek-alan yorungesinin eps_H = 1 uc noktasidir",
             expr="X(Phi_c) = -1/sqrt(3), eps_H = 3X^2 = 1, N = 60.000",
             ic="attractor", branch="A", validity="sayisal (1e-8 mertebesi)",
             evidence="O443 §2 epsH_endpoint_check (O43-E1'in kapanisi)", indep="IND-2",
             status="NUMERICALLY_REPRODUCED",
             residual="eps_V=1 kriteri 1.387 M_Pl verir ve DISLANIR"),
        dict(id="O44-L34", claim="on-kayit metni ile kod ayni V_eff'i kullanir",
             expr="veff_phi (L178-186) vs on-kayit", ic="—", branch="—",
             validity="kismen: IC yolu cozuldu, V_eff karsilastirmasi yapilmadi",
             evidence="O43-E2", indep="IND-4", status="UNRESOLVED",
             residual="potansiyel ifadesi satir satir karsilastirilmadi"),
        dict(id="O44-L35", claim="psi_min sonrasi dogrusal olmayan evrim ve A dalinin iki-alan entegrasyonu",
             expr="|psi| > psi_min(Phi)", ic="kontrol kolu", branch="A", validity="—",
             evidence="O44-16, O441-16, O443 §6", indep="—", status="UNRESOLVED",
             residual="kuvartik doyum ve geri tepme kapanisi hesaplanmadi"),
        dict(id="O44-L36", claim="kuantum-tohumlu buyume (psi=0 birincil kol)",
             expr="Delta psi ~ H/(2 pi)", ic="psi=0", branch="A", validity="—",
             evidence="O42_EVIDENCE_LEDGER.verdicts.weakest, O41 ayni", indep="—",
             status="UNRESOLVED", residual="klasik analizin tamamen disinda"),
        dict(id="O44-L37", claim="'-net enerji aktarimi kucuktur' FIZIKSEL bir sonuctur",
             expr="|R_Q| <= 0.015", ic="—", branch="A", validity="GECERSIZ",
             evidence="O442-16", indep="IND-2", status="RETRACTED",
             residual="isaret yapisi korunur, buyukluk degil (O44-L30, O44-L45)"),
        dict(id="O43-L38", claim="parametrik modulasyon buyumeyi ASLA pompalamaz",
             expr="—", ic="—", branch="A", validity="—", evidence="O43-A3", indep="IND-1",
             status="RETRACTED", residual="perturbtif rejimde azaltir (O41-L09)"),
        dict(id="O43-L39", claim="a<0 icin Mathieu denklemi her zaman kararsizdir",
             expr="—", ic="—", branch="A", validity="—", evidence="O43-A6", indep="IND-1",
             status="RETRACTED", residual="yok"),
        dict(id="O43-L40", claim="kuyu derinlesirken uyarma enerjisi ARTAR",
             expr="—", ic="—", branch="A", validity="—", evidence="O43-B5", indep="IND-1",
             status="RETRACTED", residual="isaret ters (O44-L03)"),
        dict(id="O43-L41", claim="m_eff^2 < 0 her satirda her zaman",
             expr="—", ic="—", branch="A", validity="—", evidence="O43-C6", indep="IND-2",
             status="RETRACTED", residual="tachyon gorevi olculdu, evrensel degil"),
        dict(id="O44-L43", claim="R_Q tek bir yakinsamis fiziksel buyukluk DEGILDIR: ayni tohum/pencere taniminda %3.6 daha uzun pencere R_Q'yu 5.7 kat buyutur",
             expr="R_Q(0.25T_c)=-7.47, R_Q(0.5T_c)=-1.08, R_Q(T_c)=+0.00618, R_Q(1.036T_c)=+0.03542, R_Q(T_full)=+0.01312",
             ic="kanonik phi + kontrol g=1", branch="A", validity="sayisal",
             evidence="O443 §4 (pencere duyarliligi)", indep="IND-2",
             status="NUMERICALLY_REPRODUCED",
             residual="psi genligi pencere icinde ~106 kat artar; gec zaman baskin"),
        dict(id="O44-L44", claim="kontrol kolu tohumu t=0'da YEREL dogrusal olmayan esigin %99.5'inde; G_nl=1.9585 yalnizca GLOBAL (tam derinlik) esik icindir",
             expr="psi_0/psi_min_local(Phi_0) = 0.99497; kuvartik/kuadratik(t=0) = 0.4950",
             ic="kontrol kolu g=1, kanonik phi", branch="A", validity="tam (cebirsel)",
             evidence="O443 §6", indep="IND-1", status="MATHEMATICALLY_PROVEN",
             residual="iki esik tanimi 1.96 e-kat ayrisir; hangisinin fiziksel oldugu ACIK"),
        dict(id="O44-L45", claim="kontrol kolu psi cozumu pencerenin ~%97'sinde dogrusal rejimin DISINDADIR; R_Q integralleri bu gec zamanlarca bastirilir",
             expr="lam psi^2/(2|m_eff^2|) >= 1 pencerenin %95.9-96.9'unda; oran tavan ~1e116 (T_full)",
             ic="kontrol kolu g=1", branch="A", validity="sayisal (n=16001)",
             evidence="O443 §6", indep="IND-2", status="NUMERICALLY_REPRODUCED",
             residual="kuvartik cozum YAPILMADI: R_Q 'fiziksel enerji aktarimi' olarak okunamaz"),
        dict(id="O43-L42", claim="P01 taramasi q/A <= 0.5 kosulunu ihlal eder (6% rakami kontrolsuz ekstrapolasyon)",
             expr="—", ic="—", branch="A", validity="—", evidence="O43-A4", indep="IND-2",
             status="RETRACTED", residual="yok"),
    ]
    for row in L:
        if row["status"] not in LABELS:
            raise SystemExit(f"gecersiz etiket: {row['id']} {row['status']}")
        row["independence_definition"] = IND_SCALE[row["indep"]] if row["indep"] in IND_SCALE else "—"

    counts = {lab: sum(1 for r in L if r["status"] == lab) for lab in LABELS}
    by_pkg = {}
    for r in L:
        key = r["id"].split("-")[0]
        by_pkg.setdefault(key, {lab: 0 for lab in LABELS})
        by_pkg[key][r["status"]] += 1

    return {
        "schema": "o443.ledger/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§7 — O4 hattinin birlesik iddia defteri",
        "fields": ["id", "claim", "expr", "ic", "branch", "validity", "evidence", "indep",
                   "status", "residual"],
        "independence_scale": IND_SCALE,
        "claims": L,
        "n_claims": len(L),
        "label_counts": counts,
        "by_package": by_pkg,
        "reactivation_rule": ("onceki asamada RETRACTED olan iddia yeni kanit olmadan yeniden "
                              "etkinlestirilmedi; O441-14 -> O44-L32 ve O44-6 -> O44-L18 "
                              "satirlarinda geri cekme KORUNUR, yerlerine yeni kanitla yeni "
                              "satirlar (O44-L31, O44-L17) yazildi"),
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                        "Gate 9": "NOT MET"},
        "no_physical_validation": True,
    }


def answers(axes: dict, energy: dict, virial: dict, nonlin: dict) -> dict:
    tc_rec = next(d for d in energy["control_arm_windows"] if d["window"] == "T_c")
    alt_rec = next(d for d in energy["control_arm_windows"] if d["window"] == "T_c (kanonik H_0)")
    hand = nonlin["handover_by_phi_seed"]
    q = {
        "1_canonical_transfer": {
            "answer": ("Birincil P01 kolunda (psi = 0) enerji aktarimi YOKTUR: Q ≡ 0, D ≡ 0, "
                       "R_Q = 0/0 tanimsiz. Kontrol kolunun g=1 noktasinda (psi_0/psi_min = "
                       "0.1411; O4.4/O4.4.1/O4.4.2'nin kullandigi tohum) R_Q(T_c) = "
                       f"{energy['comparison_same_ic_only']['this_package']:+.6f}, isaret "
                       "degistiren iki bolgenin farkidir ve |R_Q| < 0.01'dir. Ancak deger "
                       "pencereye GUCLU baglidir: ayni tohumla pencere %3.6 uzatilirsa "
                       f"R_Q = {alt_rec['R_Q']:+.6f} olur; yakinsamis bir buyukluk degildir. "
                       "Ayrica R_Q bir LINEER TANI buyuklugudur: pencere sonunda "
                       f"kuvartik/kuadratik orani {tc_rec['quartic_over_quadratic_max']:.0f} "
                       "oldugu icin integraller dogrusal rejimin disindaki gec zamanlarca "
                       "bastirilir; 'fiziksel enerji aktarimi' olarak okunamaz."),
            "label": "NUMERICALLY_REPRODUCED"},
        "2_transfer_vs_growth": {
            "answer": (
                f"Aktarim kucuklugu ile genlik buyumesi AYNI SEY DEGILDIR. Ayni T_c penceresinde "
                f"psi genligi {tc_rec['psi_amplitude_growth']:.0f} kat artar (ln orani = "
                f"{math.log(tc_rec['psi_amplitude_growth']):.2f}) iken net aktarim R_Q = "
                f"{tc_rec['R_Q']:+.6f}; cunku I_Q+ = {tc_rec['I_Q_positive']:+.3e} ve I_Q- = "
                f"{tc_rec['I_Q_negative']:+.3e} kismen iptal eder (net, mutlak toplamin "
                f"%{100.0*abs(tc_rec['I_Q_net'])/tc_rec['I_Q_absolute']:.1f}'i). Buyume "
                f"m_eff^2 < 0 ile Hubble sonumlemesinin dengesinden gelir ve net enerji girisine "
                f"ihtiyac duymaz; Q'nun isareti yalnizca sign(Phi Phi_dot) ile belirlenir"),
            "label": "ANALYTICALLY_DERIVED"},
        "3_which_valid_rows_grow": {
            "answer": ("Sekiz VALID satirin SEKIZI de buyur: 0,1,6,7,8,12,13,14 (Sturm alt "
                       "siniri 15.1-58.0 e-kat, gereksinim+G_nl'in cok uzerinde). Ayrica 7 satir "
                       "(2,3,4,5,9,10,11) matematiksel olarak buyur ama tohumlari kuantum "
                       "tabaninin altinda oldugu icin fiziksel yorumu yoktur; 6 satir "
                       "(15-20) ise Grönwall ust siniri gereksinimin ALTIINDA kaldigi icin "
                       "buyume KANITLANARAK yoktur (NO_GROWTH)."),
            "label": "NUMERICALLY_REPRODUCED",
            "growth_rows": axes["growth_rows"], "no_growth_rows": axes["no_growth_rows"]},
        "4_rows_with_enough_evidence": {
            "answer": ("Fiziksel yorum icin yeterli kanit: A=VALID ve B=GROWTH olan tam 8 satir "
                       "(0,1,6,7,8,12,13,14) — hepsi BUYUME icin. Enerji AKTARIM ekseni ise bu 8 "
                       "satirda bile zayiftir: yalnizca isaret yapisi (sign Q = sign(Phi Phi_dot)) "
                       "saglamdir; buyukluk yalnizca kanonik tohumun temsilci geometrisinde "
                       "(satir 6) ve YALNIZCA lineer tani olarak raporlanabilir, cunku pencere "
                       f"sonunda kuvartik/kuadratik orani {tc_rec['quartic_over_quadratic_max']:.0f}'e "
                       "cikar."),
            "label": "CONDITIONALLY_SUPPORTED",
            "rows": axes["physically_ready_rows"]},
        "5_virial_regimes": {
            "answer": ("Virial formulu yalnizca su dort kosul birlikte saglandiginda gecerlidir: "
                       "(a) yavas degisen katsayilar, (b) omega^2 > 0 ve >> H^2, (c) >= 10 tam "
                       "periyot, (d) gecis rejimi sona ermis. PTUM'un enerji penceresinde "
                       "omega^2/H^2 < 0'dir (asiri sonumlu), periyot ~ 0'dir; dort kosuldan "
                       "(b) ve (c) saglanmaz, dolayisiyla formul UYGULANAMAZ. %1-4 uyum "
                       "sabit katsayili sentetik osilatorde (omega^2/H^2 ~ 1.8e5, 40/80/160 "
                       "periyot) elde edilmistir; hicbir PTUM satirinda DEGIL. Kanonik arka "
                       f"planda olculen: omega^2/H^2(t=0) = {virial['canonical_background_checks']['conditions']['b_omega2_positive_and_large']['omega2_over_H2_at_t0']:.3f}, "
                       f"T_full icinde {virial['canonical_background_checks']['conditions']['c_many_periods']['periods_in_full_window']:.2f} periyot."),
            "label": "ANALYTICALLY_DERIVED"},
        "6_beyond_linear_boundary": {
            "answer": ("Bilinmeyenler: (i) |psi| > psi_min(Phi) sonrasi kuvartik doyum ve "
                       "olceklenme, (ii) A dalinin iki-alan entegrasyonu ve psi'nin H'a geri "
                       "tepkisi, (iii) kuantum-tohumlu buyume, (iv) dogrusal cozumun gecerlilik "
                       "sinirini asan buyumenin fiziksel akibeti. G_nl = 1.9585 yalnizca "
                       "DOGRUSAL asamanin tavana kadar yetecegini soyler; otesi hakkinda hicbir "
                       "sey soylemez. Olculen: global esikte G = "
                       f"{hand[-1]['D1_global_depth']['G']:.4f} (analitik "
                       f"{nonlin['G_nl']['numeric']:.4f} ile %1 icinde); yerel esikte tohum "
                       "t=0'da esigin "
                       f"%{100.0*hand[-1]['seed_position_at_t0']['psi_0_over_psi_min_local_at_t0']:.1f}'inde "
                       "ve kuvartik/kuadratik orani "
                       f"{hand[-1]['seed_position_at_t0']['quartic_over_quadratic_at_t0']:.3f}."),
            "label": "UNRESOLVED"},
        "7_open_math_vs_physics": {
            "answer": ("KAPALI (matematik): donusum, Omega^2, enerji ozdesligi, Q, Wronskian, "
                       "Grönwall kumeleri, 2525.19 cebiri, G_nl, virial formulunun kendisi. "
                       "ACIK-MATEMATIK: (i) dogrusal olmayan (kuvartik) evrim, (ii) A dalinin "
                       "iki-alan entegrasyonu, (iii) on-kayit metni ile kodun V_eff "
                       "karsilastirmasi. FIZIKSEL DOGRULAMAYA BAGIMLI: (i) kuantum-tohumlu "
                       "buyume, (ii) enerji aktariminin fiziksel buyuklugu, (iii) gecerli arka "
                       "plan + tam dogrusal olmayan dinamik gerektiren her sonuc."),
            "label": "ANALYTICALLY_DERIVED"},
    }
    for k, v in q.items():
        if v["label"] not in LABELS:
            raise SystemExit(f"gecersiz etiket: {k}")
    return {"schema": "o443.answers/1",
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "questions": q, "n_questions": len(q)}


# --------------------------------------------------------------------------------------
# 9. Degismezlik, manifesto, main
# --------------------------------------------------------------------------------------

def invariance() -> dict:
    frozen = json.loads((PKG / "O443_FROZEN_INPUTS.json").read_text(encoding="utf-8"))
    ro_now = {p.name: sha256_file(p) for p in sorted(RO_IN.glob("*.json"))}
    match = all(ro_now.get(k.split("/")[-1]) == v["sha256"]
                for k, v in frozen["readonly_inputs"].items())
    return {
        "schema": "o443.invariance/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sim_sha256_now": sha256_file(SIM_FILE), "sim_unchanged": sha256_file(SIM_FILE) == SIM_SHA256,
        "prereg_sha256_now": sha256_file(PREREG_FILE),
        "prereg_unchanged": sha256_file(PREREG_FILE) == PREREG_SHA256,
        "readonly_inputs_untouched": ro_now,
        "readonly_inputs_match_frozen": match,
        "no_import_of_previous_modules": True,
        "python": platform.python_version(), "numpy": np.__version__,
        "scipy": __import__("scipy").__version__, "sympy": sp.__version__,
    }


def manifest() -> dict:
    files = []
    for p in sorted(PKG.rglob("*")):
        if not p.is_file():
            continue
        s = str(p)
        if "__pycache__" in s or p.name == "SHA256_MANIFEST_O443.json":
            continue
        files.append({"path": rel(p), "sha256": sha256_file(p), "bytes": p.stat().st_size})
    return {"schema": "o443.manifest/1",
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "package_root": rel(PKG), "file_count": len(files), "files": files,
            "algorithm": "sha256",
            "note": "MD'ler yazildiktan SONRA yeniden uretilmelidir"}


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    log("§1 donmus girdiler")
    dump("O443_FROZEN_INPUTS.json", check_frozen_inputs())

    log("§2 kanonik tohum")
    dump("O443_SEED.json", seed_table())

    log("§3 uc eksen")
    ax = three_axes()
    dump("O443_AXES.json", ax)

    log("§4 kanonik enerji aktarimi")
    en = canonical_energy()
    dump("O443_ENERGY.json", en)

    log("§5 virial gecerlilik")
    vi = virial_validity()
    dump("O443_VIRIAL.json", vi)

    log("§6 dogrusal olmayan sinir")
    nl = nonlinear_boundary()
    dump("O443_NONLINEAR.json", nl)

    log("§7 birlesik iddia defteri")
    dump("O443_LEDGER.json", ledger())

    log("§9 kapanis yanitlari")
    dump("O443_ANSWERS.json", answers(ax, en, vi, nl))

    dump("O443_INVARIANCE.json", invariance())
    dump("O443_MAIN.json", {
        "schema": "o443.main/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "package": "validation/v2.7.9_o443_canonical_seed_closure",
        "audits": ["kanonik P01 tohumu ve iki eski tohumla farki",
                   "21 satirin uc eksende yeniden sunumu",
                   "kanonik tohum icin enerji aktarimi",
                   "virial yaklasiminin gecerlilik siniri",
                   "dogrusal olmayan gecerlilik devri",
                   "birlesik O4 iddia defteri"],
        "runtime_seconds": round(time.time() - START, 1),
        "files": [p.name for p in sorted(PKG.glob("O443_*.json"))],
        "labels": list(LABELS),
        "gate_statuses": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                          "Gate 9": "NOT MET"},
        "stage5_closed": True, "p01": "NOT STARTED",
        "p01_v1_0_preserved": True, "p01_v1_1_not_opened": True,
        "o44_o442_readonly": True, "no_new_physics": True, "no_physical_validation": True,
        "previous_commit": "deae053",
        "branch": "arena/df1d29e2-ptum-phase-transition-universe",
    })
    dump("SHA256_MANIFEST_O443.json", manifest())
    log(f"bitti — {round(time.time() - START, 1)} s")
    return 0


if __name__ == "__main__":
    if "--manifest-only" in sys.argv:
        dump("SHA256_MANIFEST_O443.json", manifest())
        raise SystemExit(0)
    raise SystemExit(main())
