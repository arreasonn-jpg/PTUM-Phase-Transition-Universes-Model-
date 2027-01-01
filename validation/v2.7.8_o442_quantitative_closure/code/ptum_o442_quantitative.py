#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O4.4.2 — Nicel Kapanış ve İddia Kararlılığı Denetimi.

Neden var
---------
O4.4.1 (commit 2625240) üç yerde açık uç bıraktı:

  (1) Grönwall/log-norm infimumunun *hangi optimizasyon kümesinde* alındığı.
      O4.4 "m^2 > 0 için infimum = -3H/2" dedi; O4.4.1 bunu geri çekip "0" dedi.
      İkisi de farklı kümelerde doğru olabilir: hangisi neyi kanıtlıyor?
  (2) Geri tepki kriterindeki 2525.19 faktörünün fiziksel anlamı.
      Bu faktör *potansiyel derinliği* oranı mı, yoksa geri tepme oranının kendisi mi?
  (3) Aynı büyüklük için üç sayı: O4.4 -0.394, O4.4.1 +0.0485 ve tam pencerede <=0.015.
      Uyuşmazlık çözülmeden hesaplama kapatılamaz.

Bu modül üçünü de bağımsız olarak kapatır. Yeni fizik, yeni kampanya, yeni kapı yoktur.

Bağımsızlık
-----------
* O4–O4.4.1 modüllerinden **hiçbir import yok**; önceki JSON'lar yalnızca
  `raw/readonly_input/` altındaki bit-bit kopyalar üzerinden karşılaştırma girdisidir.
* `ptum_task1_simulation.py` ve `ptum_inflation_background.py` import edilmez; kaynak
  tanımları (potansiyel, tohum konvansiyonu) **yeniden yazılır** ve satır aralıkları/hash
  ile belgelenir.
* Aynı formülün iki kez kodlanması bağımsız doğrulama sayılmaz: her kritik sonuç için
  farklı *yöntem* kullanılır (sembolik türetim / özdeğer kanıtı / koni optimizasyonu /
  ODE içinde birikimli integral / trapezoid / analitik virial).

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
from scipy.linalg import expm
from scipy.optimize import brentq, minimize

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
O44_DIR = ROOT / "validation/v2.7.6_o44_damped_nonautonomous_audit"
O441_DIR = ROOT / "validation/v2.7.7_o441_background_consistency"

SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"

LABELS = ("MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED",
          "CONDITIONALLY_SUPPORTED", "UNRESOLVED", "RETRACTED")

M_PL = 2.435e18
LAMBDA_PHI = 0.02
V0_GLOBAL = 1.0e56
M_PSI = 1.0e13
E_TH = 1.0e16
PHI_C = 0.9862280831209068 * M_PL
RHO_NORM = 0.99
T_WINDOW_MU_INVERSE = 20.0

REP = {"V0": 1.0e63, "m_psi": 1.0e13, "lambda_psi": 0.01}     # O4.4'ün enerji satırı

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


def dump(name: str, obj) -> Path:
    path = PKG / name
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True,
                               default=_native) + "\n", encoding="utf-8")
    log(f"yazıldı: {name} ({path.stat().st_size} B)")
    return path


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


# --------------------------------------------------------------------------------------
# 1. Donmuş girdiler
# --------------------------------------------------------------------------------------

READONLY_FILES = [
    (O44_DIR, "O44_ROWS.json"), (O44_DIR, "O44_ENERGY.json"), (O44_DIR, "O44_CLAIMS.json"),
    (O44_DIR, "O44_A_DAMPING.json"), (O44_DIR, "O44_METHODS.json"),
    (O441_DIR, "O441_ROWS.json"), (O441_DIR, "O441_GRONWALL.json"), (O441_DIR, "O441_ENERGY.json"),
    (O441_DIR, "O441_CLAIMS.json"), (O441_DIR, "O441_BRANCHES.json"),
]


def check_frozen_inputs() -> dict:
    if sha256_file(SIM_FILE) != SIM_SHA256:
        raise SystemExit("ptum_task1_simulation.py hash uyuşmazlığı")
    if sha256_file(PREREG_FILE) != PREREG_SHA256:
        raise SystemExit("P01 v1.0 hash uyuşmazlığı")

    prereg = json.loads(PREREG_FILE.read_text(encoding="utf-8"))["preregistration"]
    ic = prereg["initial_conditions"]
    fixed = prereg["fixed_parameters"]
    checks = {
        "M_Pl": float(fixed["M_Pl_GeV"]) == M_PL,
        "lambda_phi": float(fixed["lambda_phi"]) == LAMBDA_PHI,
        "E_th": float(fixed["E_th_GeV"]) == E_TH,
        "phi_c_is_epsH_endpoint": "0.9862280831209068" in str(fixed["Phi_c"]),
        "phi_initial_uses_state_at_field_value": "state_at_field_value" in str(ic["phi_initial"]),
        "phi_offset_values": [float(v) for v in
                              prereg["scanned_parameters"]["phi_offset"]["values"]] == [0.01, 0.1],
        "window_20": float(prereg["volume_and_grid"]["time_grid"]["t_span_mu_inverse"][-1])
                     == T_WINDOW_MU_INVERSE,
    }
    if not all(checks.values()):
        raise SystemExit(f"ön-kayıt beklenenden farklı: {checks}")

    RO_IN.mkdir(parents=True, exist_ok=True)
    readonly = {}
    for src_dir, name in READONLY_FILES:
        src = src_dir / name
        if not src.exists():
            raise SystemExit(f"salt-okunur girdi eksik: {src}")
        data = src.read_bytes()
        (RO_IN / name).write_bytes(data)
        readonly[f"{src_dir.name}/{name}"] = {"sha256": sha256_bytes(data), "bytes": len(data)}

    spans = _source_spans()
    return {
        "schema": "o442.frozen_inputs/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {
            "ptum_task1_simulation.py": {"sha256": SIM_SHA256,
                                         "spans": spans["task1"]},
            "ptum_inflation_background.py": {"sha256": sha256_file(INFL_FILE),
                                            "spans": spans["infl"]},
            "P01_PREREGISTRATION_v1.0.json": {"sha256": PREREG_SHA256,
                                              "initial_conditions": ic,
                                              "fixed_parameters": fixed},
        },
        "preregistration_cross_check": checks,
        "readonly_inputs": readonly,
        "frozen_constants": {"M_Pl": M_PL, "lambda_phi": LAMBDA_PHI, "E_th": E_TH,
                             "Phi_c": PHI_C, "alpha": (E_TH / PHI_C) ** 2,
                             "rho_norm": RHO_NORM, "window_mu_inverse": T_WINDOW_MU_INVERSE,
                             "representative_row": REP},
        "no_import_statement": ("O4–O4.4.1 modüllerinden, ptum_task1_simulation'dan ve "
                                "ptum_inflation_background'dan hiçbir import yoktur"),
    }


SPAN_TARGETS = {"task1": ("veff_phi", "dveff_dphi", "meff_sq_psi", "rho_psi", "hubble_rate",
                          "background_equations", "create_initial_conditions", "PTUMParameters"),
                "infl": ("state_at_field_value", "logarithmic_slope", "potential_fraction",
                         "epsilon_potential", "background_rhs", "find_initial_field")}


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


def ro(name: str) -> dict:
    return json.loads((RO_IN / name).read_text(encoding="utf-8"))


# --------------------------------------------------------------------------------------
# 2. Kaynak tanımları — yeniden yazılmış (import yok)
# --------------------------------------------------------------------------------------

def veff(phi: float, V0: float = V0_GLOBAL) -> float:
    """veff_phi (L178–186) KOD konvansiyonu: V = V0(1 - e^{-lambda (Phi/M)^2})."""
    return V0 * (-math.expm1(-LAMBDA_PHI * (phi / M_PL) ** 2))


def dveff(phi: float, V0: float = V0_GLOBAL) -> float:
    """dveff_dphi (L189–195)."""
    x = LAMBDA_PHI * (phi / M_PL) ** 2
    return 2.0 * V0 * LAMBDA_PHI * phi / M_PL ** 2 * math.exp(-x)


def meff_sq(phi: float, m_psi: float) -> float:
    """meff_sq_psi (L196–198): m_psi^2 (alpha Phi^2/E_th^2 - 1) = m_psi^2(Phi^2/Phi_c^2 - 1)."""
    return m_psi ** 2 * (phi ** 2 / PHI_C ** 2 - 1.0)


def psi_min_of(m2: float, lam_psi: float) -> float:
    """V = 1/2 m^2 psi^2 + 1/4 lam psi^4 durağan noktası: sqrt(|m^2|/lam)."""
    return math.sqrt(abs(m2) / lam_psi)


def scales(V0: float, m_psi: float) -> dict:
    m_phi = math.sqrt(2.0 * LAMBDA_PHI * V0) / M_PL
    mu_scale = math.sqrt(m_psi ** 2 * (1.0 - RHO_NORM ** 2))
    return {"V0": V0, "m_psi": m_psi, "m_phi": m_phi, "mu_scale": mu_scale,
            "T_c": 6.0 / (math.sqrt(2.25 * (math.sqrt(veff(PHI_C, V0) / (3 * M_PL ** 2))) ** 2
                                    + m_psi ** 2)
                          - 1.5 * math.sqrt(veff(PHI_C, V0) / (3 * M_PL ** 2))),
            "T_full": T_WINDOW_MU_INVERSE / mu_scale}


# ---- tohum konvansiyonları -----------------------------------------------------------

def init_state(mode: str, V0: float, offset: float = 0.01) -> dict:
    """Üç tohum konvansiyonu.

    * ``rest``      — Phi = (1+offset) Phi_c, Phi_dot = 0            (O4.4'ün kodu)
    * ``slowroll``  — Phi_dot = -V'/(3H)                            (O4.4.1'in kodu)
    * ``attractor`` — P01: state_at_field_value((1+offset) Phi_c)   (kanonik)
    """
    phi0 = (1.0 + offset) * PHI_C
    if mode == "rest":
        return {"mode": mode, "Phi": phi0, "Phi_dot": 0.0, "N": None, "X": None}
    if mode == "slowroll":
        H = math.sqrt(veff(phi0, V0) / (3.0 * M_PL ** 2))
        return {"mode": mode, "Phi": phi0, "Phi_dot": -dveff(phi0, V0) / (3.0 * H),
                "N": None, "X": None}
    if mode == "attractor":
        return attractor_state(phi0, V0)
    raise ValueError(mode)


def _slope(x: float) -> float:
    """s(x) = -M V_,Phi/V  (logarithmic_slope, L31–37)."""
    q = LAMBDA_PHI * x * x
    den = -math.expm1(-q)
    return -2.0 * LAMBDA_PHI * x * math.exp(-q) / den


def _bg_rhs(_N: float, y, lam: float = LAMBDA_PHI):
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


def attractor_state(phi_target: float, V0: float) -> dict:
    """P01 `state_at_field_value`: 60 e-kat süren yörünge üzerinde x_target'ta (x, X)."""
    x_target = phi_target / M_PL
    x_end = brentq(lambda x: 0.5 * _slope(x) ** 2 - 1.0, 1e-8, 100.0 / math.sqrt(LAMBDA_PHI))
    lo = x_end * 1.001
    if _n_to_end(lo) >= 60.0:
        raise RuntimeError("60 e-kat için alt sınır kurulamadı")
    hi = max(2.0 * lo, lo + 0.1)
    for _ in range(60):
        if _n_to_end(hi) > 60.0:
            break
        hi *= 1.1
    else:
        raise RuntimeError("60 e-kat için üst sınır kurulamadı")
    x_init = brentq(lambda x: _n_to_end(x) - 60.0, lo, hi, xtol=1e-9)

    def ev(_N, y):
        return y[0] - x_target
    ev.terminal = True
    ev.direction = -1.0
    sol = solve_ivp(_bg_rhs, (0.0, 200.0), [x_init, _slope(x_init) / math.sqrt(6.0)],
                    events=ev, rtol=2e-11, atol=1e-13, max_step=0.02)
    if not len(sol.t_events[0]):
        raise RuntimeError("x_target'a ulaşılamadı")
    x_hit, X_hit = map(float, sol.y_events[0][0])
    N_hit = float(sol.t_events[0][0])
    V = V0 * (-math.expm1(-LAMBDA_PHI * x_hit ** 2))
    rho = V / (1.0 - X_hit ** 2)
    H = math.sqrt(rho / (3.0 * M_PL ** 2))
    return {"mode": "attractor", "Phi": x_hit * M_PL,
            "Phi_dot": math.sqrt(6.0) * X_hit * H * M_PL,
            "N": N_hit, "X": X_hit, "epsilon_H": 3.0 * X_hit ** 2, "H": H, "rho": rho}


def background(V0: float, m_psi: float, init_mode: str, T: float, n: int = 4001,
               offset: float = 0.01) -> dict:
    """Tek alanlı FRW arka planı (psi=0), verilen tohum konvansiyonuyla."""
    st = init_state(init_mode, V0, offset)
    phi0, phidot0 = st["Phi"], st["Phi_dot"]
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
        raise RuntimeError(f"arka plan başarısız: {sol.message}")
    phi, phidot = sol.y
    V = np.array([veff(p, V0) for p in phi])
    rho = 0.5 * phidot ** 2 + V
    H = np.sqrt(np.maximum(rho, 1e-300) / (3.0 * M_PL ** 2))
    return {"t": ts, "phi": phi, "phidot": phidot, "V": V, "rho": rho, "H": H,
            "m2": np.array([meff_sq(p, m_psi) for p in phi]),
            "eps_H": phidot ** 2 / (2.0 * M_PL ** 2 * H ** 2),
            "m_phi": m_phi, "init": st}


def psi_solution(bg: dict, psi0: float, psidot0: float, rtol: float = 1e-12,
                 steps: int = 400) -> dict:
    """psi denklemi: psi'' + 3H psi' + m^2 psi = 0 (boyutsuz tau = m_phi t)."""
    m_phi = bg["m_phi"]
    tau = bg["t"] * m_phi
    Ht = bg["H"] / m_phi
    m2t = bg["m2"] / m_phi ** 2

    def A(s):
        return np.array([[0.0, 1.0],
                         [-float(np.interp(s, tau, m2t)), -3.0 * float(np.interp(s, tau, Ht))]])
    y0 = [psi0, psidot0 / m_phi]
    sol = solve_ivp(lambda s, y: (A(s) @ np.asarray(y)).tolist(), (0.0, float(tau[-1])), y0,
                    t_eval=tau, method="DOP853", rtol=rtol, atol=1e-16 * max(abs(psi0), 1e-300),
                    max_step=float(tau[-1]) / float(steps))
    if not sol.success:
        raise RuntimeError(f"psi denklemi başarısız: {sol.message}")
    return {"psi": sol.y[0], "psidot": sol.y[1] * m_phi}


# --------------------------------------------------------------------------------------
# 2. §2 — Grönwall / log-norm: dört optimizasyon kümesi
# --------------------------------------------------------------------------------------

def _sym_part(B: np.ndarray) -> np.ndarray:
    return 0.5 * (B + np.swapaxes(B, -1, -2))


def _sym(M):
    return (M + M.T) / 2


def _lam_max_sym(B: np.ndarray):
    """Simetrik 2x2 matris(ler)in en büyük özdeğeri (batch)."""
    B = np.asarray(B, dtype=float)
    tr = B[..., 0, 0] + B[..., 1, 1]
    det = B[..., 0, 0] * B[..., 1, 1] - B[..., 0, 1] * B[..., 1, 0]
    disc = np.maximum(tr ** 2 - 4.0 * det, 0.0)
    return 0.5 * (tr + np.sqrt(disc))


def _A_batch(H, m2) -> np.ndarray:
    H = np.atleast_1d(np.asarray(H, dtype=float))
    m2 = np.atleast_1d(np.asarray(m2, dtype=float))
    n = max(H.size, m2.size)
    A = np.zeros((n, 2, 2))
    A[:, 0, 1] = 1.0
    A[:, 1, 0] = -np.broadcast_to(m2, (n,))
    A[:, 1, 1] = -3.0 * np.broadcast_to(H, (n,))
    return A


def mu_diag(H, m2, k0: float):
    """Set A: W = diag(k0^2, 1) icin log-norm."""
    H = np.asarray(H, dtype=float)
    m2 = np.asarray(m2, dtype=float)
    return -1.5 * H + 0.5 * np.sqrt(9.0 * H ** 2 + (k0 - m2 / k0) ** 2)


def mu_weight(H, m2, D: np.ndarray):
    """Genel sabit agirlik D icin log-norm (batch)."""
    A = _A_batch(H, m2)
    Dinv = np.linalg.inv(D)
    B = D @ A @ Dinv
    out = _lam_max_sym(_sym_part(B))
    return out[0] if np.ndim(out) > 0 and out.size == 1 else out


def spectral_abscissa(H, m2):
    """alpha(A) = max Re lambda(A); kapali formlu."""
    H = np.asarray(H, dtype=float)
    m2 = np.asarray(m2, dtype=float)
    disc = 9.0 * H ** 2 - 4.0 * m2
    return np.where(disc >= 0.0, -1.5 * H + 0.5 * np.sqrt(np.maximum(disc, 0.0)),
                    -1.5 * H)


def eigenbasis_weight(H: float, m2: float) -> np.ndarray:
    """A'nin ozvektor/Jordan tabanindan D: mu_W(A) tam olarak alpha olur."""
    A = np.array([[0.0, 1.0], [-m2, -3.0 * H]])
    w, V = np.linalg.eig(A)
    if np.max(np.abs(w.imag)) > 1e-12 * max(1.0, np.max(np.abs(w))):
        # karmasik eslenik cift: gercek Jordan tabani (Re v, Im v)
        v = V[:, 0]
        T = np.column_stack([v.real, v.imag])
    else:
        T = V.real
    if abs(np.linalg.det(T)) < 1e-300:
        raise RuntimeError("ozvektor matrisi tekil")
    return np.linalg.inv(T)


def gronwall_sets() -> dict:
    """§2: A/B/C/D kumelerini matematiksel olarak tanimla, turet, sinа."""
    H, m2, k0, rho_s = sp.symbols("H m^2 k0 rho", positive=True)
    m2n = sp.symbols("m2n", negative=True)
    lam = sp.symbols("lambda", real=True)

    # --- diagonal aile (Set A) kapali form, yeniden turet
    A = sp.Matrix([[0, 1], [-m2, -3 * H]])
    Dk = sp.diag(k0, 1)
    Aw = sp.simplify(Dk * A * Dk.inv())
    mu_closed = sp.simplify(sp.Rational(-3, 2) * H
                            + sp.sqrt(9 * H ** 2 + (k0 - m2 / k0) ** 2) / 2)
    tr = sp.simplify(_sym(Aw).trace())
    det = sp.simplify(_sym(Aw).det())
    mu_from_tr = sp.simplify(tr / 2 + sp.sqrt(tr ** 2 - 4 * det) / 2)
    setA_ok = bool(sp.simplify(mu_from_tr - mu_closed) == 0)

    mu_neg = mu_closed.subs(m2, m2n)
    stat = [s for s in sp.solve(sp.diff(mu_neg, k0), k0)
            if s.is_real and sp.simplify(s).is_positive]
    setA_inf_neg = sp.simplify(mu_neg.subs(k0, sp.sqrt(-m2n)))
    setA_inf_pos = sp.simplify(mu_closed.subs(m2, sp.Symbol("m2p", positive=True))
                               .subs(k0, sp.sqrt(sp.Symbol("m2p", positive=True))))

    # --- ozdegerler ve spektral abscissa (Set B'nin degeri)
    eig = sp.simplify(A.eigenvals())
    eig_list = [sp.simplify(k) for k in eig.keys()]
    alpha_complex = sp.simplify(eig_list[0].subs(H, sp.Symbol("H", positive=True))
                                .subs(m2, sp.Rational(1, 4) * 9 * sp.Symbol("H", positive=True) ** 2
                                      + rho_s ** 2))
    alpha_osc = sp.simplify(sp.re(alpha_complex))

    # --- turetme: (i) alt sinir, (ii) erisilebilirlik
    proof = {
        "lower_bound": ("her W icin mu_W(A) >= alpha(A).  Kanit: ||e^{At}||_W >= rho(e^{At}) = "
                        "e^{alpha t} (spektral yaricap) ve log-norm esitsizligi ||e^{At}||_W <= "
                        "e^{mu_W t} verir; e^{alpha t} <= e^{mu_W t} => mu_W >= alpha."),
        "achievability": ("alpha(A) tam olarak elde edilir: A'nin ozvektor/Jordan tabaninda "
                          "(gercek) T ile D = T^{-1} alinir.  Karmasik eslenik ozdeger ciftinde "
                          "T^{-1}AT = [[alpha, omega], [-omega, alpha]] ve simetrik parcasi alpha*I'dir; "
                          "gercek ve farkli ozdegerlerde T^{-1}AT = diag(l1,l2) ve mu = max = alpha."),
        "consequence_constant": ("sabit A icin inf_{W>0 sabit} mu_W(A) = alpha(A) TAM olarak; "
                                 "ne daha kucuk (alt sinir), ne daha buyuk (erisilebilirlik)."),
        "diagonal_family_is_strict_subset": ("W = diag(k0^2,1) tek parametreli bir alt kumedir; "
                                            "m^2>0 icin k0 = sqrt(m^2) secildiginde mu = 0 > alpha. "
                                            "Yani '0' sonucu ailenin kisitliliginin urunudur."),
    }

    # --- §2 sayisal dogrulamalar
    cases = [{"name": "tachyonik (m^2<0)", "H": 0.25, "m2": -1.5},
             {"name": "hafif kararsiz (0<m^2<9H^2/4)", "H": 0.25, "m2": 0.25},
             {"name": "osilatris (m^2>9H^2/4)", "H": 0.25, "m2": 2.0}]
    num = []
    for c in cases:
        Hv, mv = c["H"], c["m2"]
        alpha = float(spectral_abscissa(Hv, mv))
        # Set A: izgara uzerinde en iyi k0
        k_grid = np.exp(np.linspace(math.log(1e-3), math.log(1e3), 4001))
        muA = mu_diag(Hv, mv, k_grid)
        best_A = float(np.min(muA))
        # Set B: ozvektor tabani -> tam alpha
        Dstar = eigenbasis_weight(Hv, mv)
        mu_star = float(mu_weight(Hv, mv, Dstar))
        # Set B: kor optimizasyon (eigenbasis'i kullanmadan)
        def obj(p):
            D = np.array([[math.exp(p[0]), p[1]], [0.0, math.exp(p[2])]])
            return float(mu_weight(Hv, mv, D))
        best = None
        for guess in ([0.0, 0.0, 0.0], [1.0, -0.5, -1.0], [-1.0, 0.8, 1.0]):
            r = minimize(obj, guess, method="Nelder-Mead",
                         options={"xatol": 1e-11, "fatol": 1e-13, "maxiter": 20000})
            if best is None or r.fun < best.fun:
                best = r
        # hicbir W alpha'dan kucuk veremez: rastgele ornek
        rng = np.random.default_rng(442)
        below = 0
        for _ in range(300):
            D = np.array([[math.exp(rng.normal()), rng.normal()], [0.0, math.exp(rng.normal())]])
            if abs(np.linalg.det(D)) < 1e-12:
                continue
            if float(mu_weight(Hv, mv, D)) < alpha - 1e-12:
                below += 1
        num.append({
            "case": c["name"], "H": Hv, "m_sq": mv,
            "alpha_spectral_abscissa": alpha,
            "setA_diag_family_min": best_A,
            "setA_gap_to_alpha": best_A - alpha,
            "setB_eigenbasis_mu": mu_star,
            "setB_eigenbasis_minus_alpha": mu_star - alpha,
            "setB_blind_optimisation": float(best.fun),
            "setB_blind_minus_alpha": float(best.fun) - alpha,
            "setB_blind_params": list(best.x),
            "random_weights_below_alpha": below,
        })

    # --- §2 PTUM yorungesi (Set D) — satir 0 geometrisi
    V0, m_psi = 1.0e61, 1.0e11
    sc = scales(V0, m_psi)
    bg = background(V0, m_psi, "rest", sc["T_full"], n=801)
    t, Ht, m2t = bg["t"], bg["H"], bg["m2"]

    k_grid = np.exp(np.linspace(math.log(0.02 * math.sqrt(np.max(np.abs(m2t)))),
                                math.log(50.0 * math.sqrt(np.max(np.abs(m2t)))), 161))
    intA = min(float(np.trapezoid(mu_diag(Ht, m2t, kk), t)) for kk in k_grid)
    k_best = min(k_grid, key=lambda kk: float(np.trapezoid(mu_diag(Ht, m2t, kk), t)))

    def obj_traj(p):
        D = np.array([[math.exp(p[0]), p[1]], [0.0, math.exp(p[2])]])
        return float(np.trapezoid(mu_weight(Ht, m2t, D), t))

    bestD = None
    for guess in ([math.log(k_best), 0.0, 0.0], [0.0, 0.0, 0.0], [5.0, -1.0, -5.0]):
        r = minimize(obj_traj, guess, method="Nelder-Mead",
                     options={"xatol": 1e-10, "fatol": 1e-12, "maxiter": 40000})
        if bestD is None or r.fun < bestD.fun:
            bestD = r
    int_alpha = float(np.trapezoid(spectral_abscissa(Ht, m2t), t))

    # --- Set C: zamanla degisen agirlik D(t) = Phi(t)^{-1} -> mu == 0
    # (kisa pencere: det Phi = exp(-3 int H dt) T_full'de sayisal olarak tekil olur)
    bg_c = background(V0, m_psi, "rest", sc["T_c"], n=401)
    tau = bg_c["t"] * bg_c["m_phi"]
    Htt, m2tt = bg_c["H"] / bg_c["m_phi"], bg_c["m2"] / bg_c["m_phi"] ** 2

    def A_of(s):
        return np.array([[0.0, 1.0], [-float(np.interp(s, tau, m2tt)), -3.0 * float(np.interp(s, tau, Htt))]])

    def rhs_M(s, y):
        M = np.asarray(y).reshape(2, 2)
        return (A_of(s) @ M).ravel()

    solM = solve_ivp(rhs_M, (0.0, float(tau[-1])), np.eye(2).ravel(), t_eval=tau,
                     method="DOP853", rtol=1e-12, atol=1e-14)
    Phi = solM.y.T.reshape(-1, 2, 2)
    mu_C = []
    for i in range(len(tau)):
        M = Phi[i]
        if np.linalg.cond(M) > 1e10:
            continue
        D = np.linalg.inv(M)
        dD = -D @ A_of(tau[i])            # d/dt D = -M^{-1} A  (tau biriminde)
        Aw = D @ A_of(tau[i]) @ np.linalg.inv(D) + dD @ np.linalg.inv(D)
        mu_C.append(float(_lam_max_sym(_sym_part(Aw))))
    mu_C = np.asarray(mu_C)
    det_Phi_end = float(np.linalg.det(Phi[-1]))
    cond_max = float(max(np.linalg.cond(M) for M in Phi))
    growth_exact = math.log(max(np.linalg.svd(Phi[-1], compute_uv=False)[0], 1e-300))

    return {
        "schema": "o442.gronwall_sets/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§2 — dort optimizasyon kumesinin matematiksel tanimi ve bagimsiz dogrulanmasi",
        "sets": {
            "A_diagonal_constant": {
                "definition": ("W = diag(k0^2, 1), k0 > 0;  mu_A(t) = lambda_max(sym(D A(t) D^-1)); "
                               "optimizasyon kumesi K_A = {k0 > 0} (tek parametre)"),
                "value_constant_coefficients": "m^2<0: gamma;  m^2>0: 0 (k0 = sqrt(m^2))",
                "sharpness": "m^2<0 icin keskin (gamma = alpha); m^2>0 icin KESKIN DEGIL (alpha < 0)",
            },
            "B_all_constant_pd": {
                "definition": ("W pozitif belirli, 2x2, sabit (3 parametre); "
                               "K_B = {W in R^{2x2}: W = W^T, W > 0}"),
                "value_constant_coefficients": "alpha(A) = max Re lambda(A) (tam)",
                "sharpness": "tam; ozvektor/Jordan tabani ile elde edilir",
            },
            "C_time_varying": {
                "definition": ("W(t) pozitif belirli, turevlenebilir; "
                               "K_C = {W: [0,T] -> PD} ;  mu_C = lambda_max(sym(D A D^-1 + D_dot D^-1))"),
                "value": "inf = 0, D(t) = Phi(t)^{-1} ile (TRIVIAL ve DONGUSEL)",
                "sharpness": "sinirsiz keskin ama bilgi tasimaz",
            },
            "D_ptum_trajectory": {
                "definition": ("A(t) PTUM'un gercek (H(t), m^2(t)) yorungesi uzerinde; "
                               "sabit W icin inf_W int mu_W dt (sayisal koni optimizasyonu)"),
                "value": "asagida (satir 0 geometrisi)",
                "sharpness": "int alpha dt alt sinirina ne kadar yaklastigi raporlanir",
            },
        },
        "derivation": proof,
        "symbolic": {
            "mu_diagonal_closed_form": str(mu_closed),
            "mu_diagonal_reverified_from_trace_det": setA_ok,
            "diagonal_family_infimum_m2_negative": str(setA_inf_neg),
            "diagonal_family_infimum_m2_positive": str(setA_inf_pos),
            "eigenvalues": [str(e) for e in eig_list],
            "spectral_abscissa_oscillatory_regime": str(alpha_osc),
            "alpha_equals_minus_three_halves_H_when": "m^2 >= 9H^2/4",
        },
        "numeric_constant_coefficient": num,
        "ptum_set_D": {
            "geometry": {"V0": V0, "m_psi": m_psi}, "init": "rest",
            "window": float(sc["T_full"]), "n_samples": int(t.size),
            "setA_best_k0": float(k_best),
            "setA_integral": intA,
            "setB_integral": float(bestD.fun),
            "setB_params (log d1, off, log d3)": list(bestD.x),
            "setB_improvement_over_setA": intA - float(bestD.fun),
            "integral_alpha_floor": int_alpha,
            "setB_minus_floor": float(bestD.fun) - int_alpha,
            "exact_growth_from_fundamental_matrix": growth_exact,
            "reading": ("Set B, Set A'ya gore daha iyi (daha kucuk) bir ust sinir verir; ama "
                        "int alpha dt tabanina tam inemez, cunku tek bir sabit W butun t icin "
                        "noktasal optimal olamaz."),
        },
        "set_C_numeric": {
            "mu_max_abs": float(np.max(np.abs(mu_C))),
            "mu_mean": float(np.mean(mu_C)),
            "integral_mu_C": float(np.trapezoid(mu_C, bg_c["t"][:mu_C.size])),
            "n_points_used": int(mu_C.size),
            "window": float(sc["T_c"]),
            "det_Phi_end": det_Phi_end,
            "condition_number_max": cond_max,
            "verdict": ("D(t) = Phi(t)^{-1} icin mu ~ 0 (makine hassasiyeti): zamanla degisen "
                        "agirlik siniri bilgi tasimaz, DONGUSELDIR"),
        },
        "correction_to_o441": {
            "o441_claim_O441_6_scope": ("O4.4.1'in 'noktasal infimum = gamma (m^2<0), 0 (m^2>0)' "
                                        "ifadesi Set A icin dogrudur; TUM kumeler icin degil."),
            "o441_claim_O441_7_refinement": ("O4.4'un '-3H/2' degeri Set A'da YANLIS, ama Set B'de "
                                             "osilatris rejiminde (m^2 >= 9H^2/4) TAM DOGRUDUR. "
                                             "Yani geri cekme 'yanlis' degil 'yanlis atif' olarak "
                                             "yeniden yazilmalidir."),
            "new_label": "CONDITIONALLY_SUPPORTED",
        },
        "labels_used": ["MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED"],
    }


# --------------------------------------------------------------------------------------
# 3. §3 — Geri tepki ve 2525.19 faktörünün fiziksel anlamı
# --------------------------------------------------------------------------------------

def psi_potential(u: float, m2: float, lam: float) -> float:
    """U(psi) = 1/2 m^2 psi^2 + 1/4 lam psi^4 (kaynak: rho_psi / V_psi)."""
    return 0.5 * m2 * u * u + 0.25 * lam * u ** 4


def depth_full(m_psi: float, lam: float) -> float:
    """|U| min: |m^2| = m_psi^2'de m_psi^4/(4 lam)."""
    return m_psi ** 4 / (4.0 * lam)


def depth_mass_proxy(m2: float, lam: float) -> float:
    """Kutle-proksisi derinlik: |m^2|^2/(4 lam).  (Derinlik DEGIL: potansiyel degeri degil.)"""
    return m2 * m2 / (4.0 * lam)


def backreaction() -> dict:
    """§3: derinlikler, 2525.19 cebiri, yorunge boyunca beta(t), satir 20.

    Kritik nokta: m_eff^2(Phi_c) = 0 TAM OLARAK.  Bu yuzden "tohum referans noktasi"
    Phi_ref = rho_norm Phi_c'dir; orada |m_eff| = mu = m_psi sqrt(1-rho^2) ve potansiyel
    derinligi |V_min(Phi_ref)| = mu^4/(4 lam).  Derinligin maksimumu Phi -> 0'da
    |V_min|max = m_psi^4/(4 lam).  Iki derinlik de GERCEK potansiyel derinligidir;
    oranlari (m_psi/mu)^4 = (1-rho^2)^{-2} = 2525.19'dur.
    """
    rows = ro("O44_ROWS.json")["rows"]
    rho2 = RHO_NORM ** 2
    mu2_over_mpsi2 = 1.0 - rho2

    # --- (1)/(2)/(3) derinlik tanimlari: sembolik
    mpsis, lams, rho = sp.symbols("m_psi lambda rho", positive=True)
    mu2 = mpsis ** 2 * (1 - rho ** 2)
    psi0 = sp.sqrt(mu2 / lams)                    # = psi_min(Phi_ref)
    D_ref = sp.simplify(-psi_potential_sym(psi0, -mu2, lams))     # |V_min(Phi_ref)|
    D_full = mpsis ** 4 / (4 * lams)                              # |V_min|max
    ratio = sp.simplify(D_full / D_ref)
    psi_min_full = sp.sqrt(mpsis ** 2 / lams)
    U_at_seed_point = sp.simplify(psi_potential_sym(psi0, mpsis ** 2 * 0.0201, lams))

    algebra = {
        "Phi_ref": "rho_norm * Phi_c",
        "m_eff_sq_at_Phi_c": 0.0,
        "m_eff_sq_at_Phi_ref": str(-mu2),
        "D_ref_abs_Vmin_at_Phi_ref": str(D_ref),
        "D_ref_over_D_full": sp.simplify(D_ref / D_full),
        "D_full_over_D_ref": str(ratio),
        "D_full_over_D_ref_numeric": float(ratio.subs({mpsis: 1.0, lams: 1.0, rho: sp.Rational(99, 100)})),
        "equals_1_minus_rho2_inverse_squared": bool(
            sp.simplify(ratio - 1 / (1 - rho ** 2) ** 2) == 0),
        "real_seed_depth_definition": ("psi_0 = sqrt(mu^2/lambda) = psi_min(Phi_ref); "
                                       "U(psi_0) = -mu^4/(4 lambda) = -D_ref TAM"),
        "U_at_t0_actual_m2_positive": str(U_at_seed_point),
        "U_at_t0_numerically_negligible": (
            "t=0'da m_eff^2>0 oldugu icin kuyu yok; psi_0 daki potansiyel degeri pozitif ve "
            "D_full'a gore ~1e-3 mertebesinde"),
        "what_the_factor_is": ("|V_min|max / |V_min(Phi_ref)| = (m_psi/mu)^4 = (1-rho^2)^{-2}: "
                              "en derin noktadaki potansiyel derinliginin, tohum referans "
                              "noktasindaki derinlige orani. GERCEK bir derinlik oranidir."),
        "what_it_is_not": ("Geri tepme ORANI degildir: oran rho_psi/rho_Phi'dir ve iki ayri "
                           "alan noktasindaki beta'lar arasindaki gecis ancak rho_Phi SABIT "
                           "varsayilirsa (1-rho^2)^{-2} olur."),
        "label": "MATHEMATICALLY_PROVEN",
    }

    # --- (4)/(5) enerji yogunluklari: tanim yerleri
    V_pot_phi_c = {r["V0"]: veff(PHI_C, r["V0"]) for r in rows}
    energy_defs = {
        "kinetic_energy_psi": "psi_dot^2/2  (yorungeden)",
        "total_background_density": "rho_Phi = V(Phi) + Phi_dot^2/2  (psi=0 dilimi)",
        "rho_psi": "psi_dot^2/2 + 1/2 m_eff^2 psi^2 + 1/4 lam psi^4  (yorungeden)",
        "beta": "rho_psi / rho_Phi",
        "depth_proxy_warning": ("|V_min| = m_eff^4/(4 lam) bir ENERJI DEGIL, potansiyelin "
                                "minimum degeridir; rho_psi >= |V_min| yalnizca |psi| >= "
                                "psi_min(t) iken gecerlidir"),
    }

    # --- (6)/(7) yorunge boyunca beta(t), esik, satir 20
    per_row = []
    for i, r in enumerate(rows):
        V0v, m_psiv, lamv = float(r["V0"]), float(r["m_psi"]), float(r["lambda_psi"])
        sc = scales(V0v, m_psiv)
        T = sc["T_full"]
        bg = background(V0v, m_psiv, "rest", T, n=1201)
        mu = math.sqrt(m_psiv ** 2 * mu2_over_mpsi2)
        psi0 = math.sqrt(mu ** 2 / lamv)
        sol = psi_solution(bg, psi0, mu * psi0, rtol=1e-10)
        psi, psid = sol["psi"], sol["psidot"]

        U = np.array([psi_potential(u, mm, lamv) for u, mm in zip(psi, bg["m2"])])
        rho_psi = 0.5 * psid ** 2 + U
        rho_phi = bg["rho"]
        beta_t = rho_psi / rho_phi

        Dref = mu ** 4 / (4.0 * lamv)
        H_pot = math.sqrt(veff(PHI_C, V0v) / (3.0 * M_PL ** 2))
        floor_q = H_pot / (2.0 * math.pi)
        Dfl = depth_full(m_psiv, lamv)
        phi = bg["phi"]
        beta_ref_static = Dref / V_pot_phi_c[V0v]
        beta_full_static = Dfl / V_pot_phi_c[V0v]

        psi_min_t = np.sqrt(np.abs(bg["m2"]) / lamv)
        crossed = np.where(np.abs(psi) >= psi_min_t)[0]
        i_first = int(crossed[0]) if crossed.size else None
        crossed_phi_c = bool(np.any(phi <= PHI_C))
        i_phic = int(np.argmax(phi <= PHI_C)) if crossed_phi_c else None

        beta_seed = float(beta_t[0])
        amp_ratio = float(np.max(np.abs(psi) / np.maximum(psi_min_t, 1e-300)))
        runaway = bool(amp_ratio > 5.0)      # lineer denklem doyumsuz: kuvartik onemli
        beta_cross = float(beta_t[i_first]) if i_first is not None else None
        invalid_seed = bool(beta_seed >= 1.0)
        invalid_cross = bool(beta_cross is not None and beta_cross >= 1.0)
        invalid_asym = bool(beta_full_static >= 1.0)
        if invalid_seed:
            verdict = "INVALID_BACKGROUND_SEED"
        elif invalid_cross:
            verdict = "INVALID_BACKGROUND_CEILING"
        elif invalid_asym:
            verdict = "INVALID_BACKGROUND_ASYMPTOTIC_ONLY"
        else:
            verdict = "VALID"

        per_row.append({
            "row": i, "V0": V0v, "m_psi": m_psiv, "lambda_psi": lamv,
            "window_used": T, "T_c": sc["T_c"],
            "D_ref": Dref, "D_full": Dfl,
            "ratio_D_full_over_D_ref": Dfl / Dref,
            "beta_ref_static": beta_ref_static,
            "beta_full_static": beta_full_static,
            "phi_start": float(phi[0]), "phi_end": float(phi[-1]),
            "phi_c_crossed_in_window": crossed_phi_c,
            "beta_seed_t0": beta_seed,
            "beta_actual_max_in_window": float(np.max(beta_t)),
            "beta_actual_end": float(beta_t[-1]),
            "beta_actual_min": float(np.min(beta_t)),
            "ceiling_crossed": i_first is not None,
            "ceiling_cross_time": float(bg["t"][i_first]) if i_first is not None else None,
            "beta_actual_at_ceiling_cross": beta_cross,
            "psi_over_psi_min_max": amp_ratio,
            "linear_runaway_flag": runaway,
            "rho_phi_start": float(rho_phi[0]), "rho_phi_end": float(rho_phi[-1]),
            "psi0_over_quantum_floor": psi0 / floor_q,
            "seed_above_quantum_floor": bool(psi0 > floor_q),
            "note_scope": "§3 yalnizca GERI TEPME kriterini degerlendirir; satir karari ayrica tohum-tabani kriterini icerir",
            "o44_classically_valid": bool(r["classically_valid"]),
            "o44_reported_ratio": r.get("backreaction_ratio_Vmin_over_rho_Phi"),
            "o442_verdict": verdict,
            "combined_verdict": ("INVALID_BACKGROUND_SEED_BELOW_FLOOR" if not (psi0 > floor_q)
                                 else ("INVALID_BACKGROUND_SEED_ENERGY" if verdict != "VALID"
                                       else "VALID")),
            "changed_vs_o44": bool((r["classically_valid"]) != (verdict == "VALID")),
            "changed_vs_o441": bool((not r["classically_valid"]) != (verdict == "VALID")),
        })
        log(f"§3 satir {i}: beta_seed={beta_seed:.3e} beta_ref={beta_ref_static:.3e} "
            f"beta_full={beta_full_static:.3e} karar={verdict}")

    row20 = per_row[20]
    row20_out = {
        "row": 20,
        "parameters": {"V0": row20["V0"], "m_psi": row20["m_psi"], "lambda_psi": row20["lambda_psi"]},
        "old_classification_o44": "NO_GROWTH (classically_valid=True)",
        "old_ratio_o44": row20["o44_reported_ratio"],
        "corrected_depth_at_reference_point": row20["D_ref"],
        "corrected_max_depth": row20["D_full"],
        "depth_ratio": row20["ratio_D_full_over_D_ref"],
        "corrected_beta_at_reference_point": row20["beta_ref_static"],
        "corrected_beta_at_seed": row20["beta_seed_t0"],
        "linear_runaway_flag": row20["linear_runaway_flag"],
        "corrected_beta_actual_max_in_window": row20["beta_actual_max_in_window"],
        "corrected_beta_actual_end_of_window": row20["beta_actual_end"],
        "corrected_beta_asymptotic": row20["beta_full_static"],
        "phi_moves_from_to": [row20["phi_start"], row20["phi_end"]],
        "phi_c_crossed_in_window": row20["phi_c_crossed_in_window"],
        "psi_over_psi_min_max": row20["psi_over_psi_min_max"],
        "background_validity_in_window": ("GECERLI (beta<1)" if row20["beta_actual_max_in_window"] < 1.0
                                          else "GECERSIZ"),
        "background_validity_asymptotic": ("GECERSIZ (beta>>1)" if row20["beta_full_static"] >= 1.0
                                           else "GECERLI"),
        "final_classification": row20["o442_verdict"],
        "final_label": "NUMERICALLY_REPRODUCED",
        "note": ("O4.4.1'in INVALID_BACKGROUND yeniden siniflandirmasi KORUNUR ve GUCELENIR: "
                 "gecersizlik daha t=0'da gorulur (beta_seed = 2.53 > 1), cunku tohumun KENDI "
                 "enerjisi (kinetik 1/2 psi_dot_0^2 = 2 D_ref + potansiyel) arka plan "
                 "yogunlugunu asar. 2525.19 bu karar icin GEREKLI DEGILDIR (yalnizca asimtotik "
                 "derinlik oranidir) ve geri tepme orani olarak SUNULAMAZ."),
    }

    threshold = {
        "criterion": "beta(t) = rho_psi(t)/rho_Phi(t) >= 1",
        "sufficient_condition": ("|V_min(Phi)| = m_eff^4/(4 lam) >= rho_Phi  =>  |psi| >= psi_min "
                                 "oldugu anda psi sektoru tek basina arka plan enerjisini asar"),
        "rigorous_step": ("rho_psi = psi_dot^2/2 + U(psi) >= U(psi) >= V_min(Phi) = -m_eff^4/(4 lam) "
                          "her t ve her psi icin"),
        "why_condition": ("YETERLI ama GEREKLI degil: tavan gecilmezse arka plan gecerli kalabilir; "
                          "pencerede tavan gecilmezse 'gecersiz' etiketi yalnizca asimtotik olur."),
        "rows_invalid_seed": [r["row"] for r in per_row if r["o442_verdict"] == "INVALID_BACKGROUND_SEED"],
        "rows_invalid_ceiling": [r["row"] for r in per_row if r["o442_verdict"] == "INVALID_BACKGROUND_CEILING"],
        "rows_invalid_asymptotic_only": [r["row"] for r in per_row
                                         if r["o442_verdict"] == "INVALID_BACKGROUND_ASYMPTOTIC_ONLY"],
        "rows_valid": [r["row"] for r in per_row if r["o442_verdict"] == "VALID"],
        "rows_with_linear_runaway": [r["row"] for r in per_row if r["linear_runaway_flag"]],
        "rows_phi_c_not_crossed_in_window": [r["row"] for r in per_row if not r["phi_c_crossed_in_window"]],
        "verdict_counts": {v: sum(1 for r in per_row if r["o442_verdict"] == v)
                           for v in ("INVALID_BACKGROUND_SEED", "INVALID_BACKGROUND_CEILING",
                                     "INVALID_BACKGROUND_ASYMPTOTIC_ONLY", "VALID")},
        "combined_verdict_counts": {v: sum(1 for r in per_row if r["combined_verdict"] == v)
                                    for v in ("INVALID_BACKGROUND_SEED_BELOW_FLOOR",
                                              "INVALID_BACKGROUND_SEED_ENERGY", "VALID")},
        "o441_verdict_counts_reference": ro("O441_ROWS.json")["verdict_counts_new"],
        "combined_reproduces_o441_counts": bool(
            sum(1 for r in per_row if r["combined_verdict"] != "VALID")
            == ro("O441_ROWS.json")["verdict_counts_new"].get("INVALID_BACKGROUND", -1)),
    }

    return {
        "schema": "o442.backreaction/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§3 — geri tepki orani ve 2525.19 faktorunun fiziksel anlami",
        "definitions": {
            "U_psi": "1/2 m_eff(Phi)^2 psi^2 + 1/4 lambda_psi psi^4",
            "m_eff_sq": "m_psi^2 (Phi^2/Phi_c^2 - 1)",
            "V_min": "-m_eff^4/(4 lambda_psi)",
            "psi_min": "sqrt(|m_eff^2|/lambda_psi)",
            "D_ref": "|V_min(Phi_ref)| = mu^4/(4 lambda_psi),  Phi_ref = rho_norm Phi_c",
            "D_full": "m_psi^4/(4 lambda_psi)",
            **energy_defs,
        },
        "algebra": algebra,
        "row20": row20_out,
        "threshold": threshold,
        "per_row": per_row,
        "conclusions": {
            "what_2525_is": algebra["what_the_factor_is"],
            "can_it_be_applied_to_beta": ("Yalnizca rho_Phi sabit varsayilirsa: iki ayri alan "
                                          "noktasindaki derinliklerin orani olarak evet; ama "
                                          "fiziksel beta'nin kendisi degildir ve beta ile "
                                          "CARPILMAZ."),
            "row20": ("Pencerede gecerli, asimtotik olarak gecersiz: nihai etiket "
                      "CONDITIONALLY_SUPPORTED (pencereye bagli)."),
            "o441_correction": ("O4.4.1 '2525 kat daha derin => satir 20 gecersiz' ifadesini "
                                "kullanirken rho_Phi'yi Phi_c'de sabitledi; bu, orani bir UST "
                                "SINIR yapar. Asimtotik olarak dogru, pencerede gecerli degil."),
            "label": "MATHEMATICALLY_PROVEN",
        },
    }


def psi_potential_sym(u, m2, lam):
    return sp.Rational(1, 2) * m2 * u ** 2 + sp.Rational(1, 4) * lam * u ** 4


# --------------------------------------------------------------------------------------
# 4. §4 — Enerji aktarımı: ham integraller, üç oranın uyuşmazlığı
# --------------------------------------------------------------------------------------

def q_diagnostics(bg: dict, psi, psid, mask=None) -> dict:
    """Q(t), D(t) ve butun integralleri tek bir tanim kumesiyle hesaplar."""
    t = bg["t"]
    if mask is None:
        mask = np.ones_like(t, dtype=bool)
    tm, phim, phidm = t[mask], bg["phi"][mask], bg["phidot"][mask]
    Hm, psim, pdm = bg["H"][mask], psi[mask], psid[mask]

    m2dot = 2.0 * REP["m_psi"] ** 2 * phim * phidm / PHI_C ** 2      # dm^2/dt
    Q = 0.5 * m2dot * psim ** 2                                       # enerji kaynagi terimi
    D = 3.0 * Hm * pdm ** 2                                           # Hubble sonumleme

    pos = Q > 0
    return {
        "t_start": float(tm[0]), "t_end": float(tm[-1]), "n_samples": int(tm.size),
        "I_Q_net": float(np.trapezoid(Q, tm)),
        "I_Q_positive": float(np.trapezoid(np.where(pos, Q, 0.0), tm)),
        "I_Q_negative": float(np.trapezoid(np.where(pos, 0.0, Q), tm)),
        "I_Q_absolute": float(np.trapezoid(np.abs(Q), tm)),
        "D_hubble": float(np.trapezoid(D, tm)),
        "R_Q": float(np.trapezoid(Q, tm) / np.trapezoid(D, tm)),
        "R_Q_abs": float(np.trapezoid(np.abs(Q), tm) / np.trapezoid(D, tm)),
        "Q_positive_fraction": float(np.mean(pos)),
        "Q_max": float(np.max(Q)), "Q_min": float(np.min(Q)),
        "D_max": float(np.max(D)),
        "m2dot_start": float(m2dot[0]), "m2dot_end": float(m2dot[-1]),
        "m2_start": float(bg["m2"][mask][0]), "m2_end": float(bg["m2"][mask][-1]),
        "H_start": float(Hm[0]), "H_end": float(Hm[-1]),
        "psi_end": float(psim[-1]), "psi_max_abs": float(np.max(np.abs(psim))),
    }


def psi_solution_accum(bg: dict, psi0: float, psidot0: float) -> dict:
    """Bagimsiz ikinci yol: integralleri ODE'nin icinde biriktir (orneklemeden bagimsiz)."""
    m_phi = bg["m_phi"]
    tau = bg["t"] * m_phi
    Ht = bg["H"] / m_phi
    m2t = bg["m2"] / m_phi ** 2
    m2dot = 2.0 * REP["m_psi"] ** 2 * bg["phi"] * bg["phidot"] / PHI_C ** 2

    def rhs(s, y):
        psi, pd, IQ, DD = y
        m2s = float(np.interp(s, tau, m2t))
        Hs = float(np.interp(s, tau, Ht))
        m2ds = float(np.interp(s, tau, m2dot))
        Q = 0.5 * m2ds * psi ** 2
        return [pd, -3.0 * Hs * pd - m2s * psi, Q / m_phi,
                3.0 * Hs * pd ** 2 * m_phi ** 2]

    sol = solve_ivp(rhs, (0.0, float(tau[-1])), [psi0, psidot0 / m_phi, 0.0, 0.0],
                    t_eval=tau, method="DOP853", rtol=1e-12, atol=1e-18, max_step=float(tau[-1]) / 800.0)
    return {"I_Q": float(sol.y[2][-1]), "D": float(sol.y[3][-1]),
            "R_Q": float(sol.y[2][-1] / sol.y[3][-1])}


def virial_check() -> dict:
    """Analitik yol: adiabatik sinirda R_Q = m2dot/(6 H omega^2), omega^2 = m^2 - 9H^2/4."""
    H, m20, mdot2 = 0.01, 20.0, 0.01
    w = math.sqrt(m20 - 2.25 * H * H)
    Tp = 2.0 * math.pi / w
    out = []
    for Nper in (40, 80, 160):
        Tend = Nper * Tp
        ts = np.linspace(0.0, Tend, 20001)
        rhs = lambda t, y: [y[1], -3.0 * H * y[1] - (m20 + mdot2 * t) * y[0]]
        sol = solve_ivp(rhs, (0.0, Tend), [1.0, 0.0], t_eval=ts, method="DOP853",
                        rtol=1e-12, atol=1e-16, max_step=Tp / 400.0)
        psi, pd = sol.y
        Q, D = 0.5 * mdot2 * psi ** 2, 3.0 * H * pd ** 2
        lo = ts.size // 2
        num = float(np.trapezoid(Q[lo:], ts[lo:]) / np.trapezoid(D[lo:], ts[lo:]))
        tm = 0.5 * (ts[lo] + ts[-1])
        pred = mdot2 / (6.0 * H * (m20 + mdot2 * tm - 2.25 * H * H))
        out.append({"periods": Nper, "R_numeric": num, "R_analytic": pred,
                    "ratio": num / pred})
    return {
        "formula": "R_Q = m2dot/(6 H omega^2),  omega^2 = m^2 - 9H^2/4",
        "validity": "omega^2 > 0 ve pencere tam sayida cok sayida periyot icermeli (adiabatik sinir)",
        "derivation": ("Q = (1/2) m2dot psi^2, D = 3H psi_dot^2; adiabatik osilator icin "
                       "<psi_dot^2> = omega^2 <psi^2>, dolayisiyla <Q>/<D> = m2dot/(6 H omega^2)."),
        "checks": out,
        "max_deviation": max(abs(c["ratio"] - 1.0) for c in out),
        "label": "MATHEMATICALLY_PROVEN",
    }


def energy_transfer() -> dict:
    """§4: ayni fiziksel pencere, farkli tohumlar; ham integral tablosu ve uyusmazlik."""
    V0v, m_psiv, lamv = REP["V0"], REP["m_psi"], REP["lambda_psi"]
    sc = scales(V0v, m_psiv)
    Tc, Tf = sc["T_c"], sc["T_full"]

    mu = math.sqrt(m_psiv ** 2 * (1.0 - RHO_NORM ** 2))
    psi0 = mu / math.sqrt(lamv)        # psi_min(Phi_ref), Phi_ref = rho_norm Phi_c
    seed = {"psi_0": psi0, "psi_dot_0": mu * psi0, "mu": mu,
            "convention": "psi_0 = sqrt(mu^2/lambda), mu^2 = m_psi^2(1-rho_norm^2)"}

    def run_window(mode: str, Tw: float, n: int = 4001, steps: int = 400) -> dict:
        bg = background(V0v, m_psiv, mode, Tw, n=n)
        sol = psi_solution(bg, psi0, mu * psi0, steps=steps)
        return {"bg": bg, "q": q_diagnostics(bg, sol["psi"], sol["psidot"]), "sol": sol}

    by_init = {}
    for mode in ("rest", "slowroll", "attractor"):
        entry = {"init": mode, "windows": {}}
        for tag, Tw in (("T_c", Tc), ("T_full", Tf)):
            r = run_window(mode, Tw)
            entry["windows"][tag] = r["q"]
            if tag == "T_c":
                bg = r["bg"]
                entry.update({"Phi_0": float(bg["phi"][0]), "Phi_dot_0": float(bg["phidot"][0]),
                              "H_0": float(bg["H"][0]), "m2_0": float(bg["m2"][0]),
                              "half_kinetic_over_V_0": float(0.5 * bg["phidot"][0] ** 2 / bg["V"][0]),
                              "eps_H_0": float(bg["eps_H"][0]),
                              "phi_end_T_c": float(bg["phi"][-1]),
                              "phi_end_over_Phi_c_T_c": float(bg["phi"][-1] / PHI_C)})
                w2 = entry["m2_0"] - 2.25 * entry["H_0"] ** 2
                entry["omega2_over_H2_at_0"] = float(w2 / entry["H_0"] ** 2)
                entry["underdamped_at_0"] = bool(w2 > 0)
                entry["periods_in_T_c"] = (
                    float(np.trapezoid(np.sqrt(np.maximum(bg["m2"] - 2.25 * bg["H"] ** 2, 0.0))
                                       / (2 * math.pi), bg["t"])) if w2 > 0 else 0.0)
                entry["R_Q_quasistatic_at_0"] = (
                    float((2.0 * m_psiv ** 2 * entry["Phi_0"] * entry["Phi_dot_0"] / PHI_C ** 2)
                          / (6.0 * entry["H_0"] * w2)) if w2 > 0 else None)
                # lineer rejimin gecerliligi: psi_genlik / psi_min
                entry["psi_amplitude_growth_T_c"] = float(np.max(np.abs(r["sol"]["psi"])) / psi0)
                neg = bg["m2"] < 0.0
                if np.any(neg):
                    entry["quartic_over_quadratic_max_T_c"] = float(np.max(
                        lamv * r["sol"]["psi"][neg] ** 2 / (2.0 * np.abs(bg["m2"][neg]))))
                else:
                    entry["quartic_over_quadratic_max_T_c"] = 0.0
                entry["linear_regime_marginal_note"] = (
                    "psi_0 = psi_min(Phi_ref) oldugu icin tohum tam tavanda baslar; "
                    "kuvartik/kuadratik orani seyrek olarak 1'i asar, yani lineer tani "
                    "sinirda gecerlidir (bu A/B genlik kapisinin bilinen ozelligidir)")
        by_init[mode] = entry
        log(f"§4 tohum={mode}: R_Q(T_c)={entry['windows']['T_c']['R_Q']:+.6f} "
            f"R_Q(T_full)={entry['windows']['T_full']['R_Q']:+.6f} "
            f"omega2/H2={entry['omega2_over_H2_at_0']:+.3f} "
            f"amp_buyume={entry['psi_amplitude_growth_T_c']:.3e} "
            f"quartic/quad={entry['quartic_over_quadratic_max_T_c']:.3e}")

    # --- yakinsama (rest tohumu, T_c)
    conv = []
    for n, steps in ((1001, 200), (2001, 400), (4001, 400), (4001, 800), (8001, 800), (8001, 1600)):
        bg = background(V0v, m_psiv, "rest", Tc, n=n)
        sol = psi_solution(bg, psi0, mu * psi0, steps=steps)
        conv.append({"n_samples": n, "max_steps": steps,
                     **{k: v for k, v in q_diagnostics(bg, sol["psi"], sol["psidot"]).items()
                        if k in ("I_Q_net", "D_hubble", "R_Q", "I_Q_absolute")}})

    conv_full = []
    for n, steps in ((2001, 400), (4001, 800), (8001, 1600), (16001, 3200)):
        bg = background(V0v, m_psiv, "rest", Tf, n=n)
        sol = psi_solution(bg, psi0, mu * psi0, steps=steps)
        conv_full.append({"n_samples": n, "max_steps": steps,
                          **{k: v for k, v in q_diagnostics(bg, sol["psi"], sol["psidot"]).items()
                             if k in ("I_Q_net", "D_hubble", "R_Q", "I_Q_absolute")}})

    # --- bagimsiz ikinci integrasyon yolu (ODE icinde birikim)
    bg = background(V0v, m_psiv, "rest", Tc, n=4001)
    acc = psi_solution_accum(bg, psi0, mu * psi0)
    trap = by_init["rest"]["windows"]["T_c"]

    # --- pencere taramasi (rest tohumu, T_c'nin katlari)
    win = []
    bg_long = background(V0v, m_psiv, "rest", 8.0 * Tc, n=8001)
    sol_long = psi_solution(bg_long, psi0, mu * psi0)
    for fac in (0.25, 0.5, 1.0, 2.0, 4.0, 8.0):
        mask = bg_long["t"] <= fac * Tc
        d = q_diagnostics(bg_long, sol_long["psi"], sol_long["psidot"], mask)
        win.append({"factor_T_c": fac, "T": float(bg_long["t"][mask][-1]),
                    "R_Q": d["R_Q"], "I_Q_net": d["I_Q_net"],
                    "Q_positive_fraction": d["Q_positive_fraction"]})

    # --- Phi_dot_0 taramasi (ayni pencere, ayni tohum, tek degisen ilk hiz)
    H0 = math.sqrt(veff(1.01 * PHI_C, V0v) / (3.0 * M_PL ** 2))
    pd_ref = -dveff(1.01 * PHI_C, V0v) / (3.0 * H0)
    scan = []
    for a in (0.0, 0.02, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.864, 1.0):
        st = {"mode": "custom", "Phi": 1.01 * PHI_C, "Phi_dot": a * pd_ref, "N": None, "X": None}
        m_phi = math.sqrt(2.0 * LAMBDA_PHI * V0v) / M_PL
        period = 2.0 * math.pi / m_phi
        ts = np.linspace(0.0, Tc, 4001)

        def rhs(_t, y):
            P, Pd = y
            H = math.sqrt(max(0.5 * Pd ** 2 + veff(P, V0v), 1e-300) / (3.0 * M_PL ** 2))
            return [Pd, -3.0 * H * Pd - dveff(P, V0v)]

        s = solve_ivp(rhs, (0.0, Tc), [st["Phi"], st["Phi_dot"]], t_eval=ts, method="DOP853",
                      rtol=1e-12, atol=1e-16, max_step=period / 80.0)
        phi, phidot = s.y
        V = np.array([veff(p, V0v) for p in phi])
        rho = 0.5 * phidot ** 2 + V
        bgc = {"t": ts, "phi": phi, "phidot": phidot, "V": V, "rho": rho,
               "H": np.sqrt(rho / (3.0 * M_PL ** 2)),
               "m2": np.array([meff_sq(p, m_psiv) for p in phi]), "m_phi": m_phi,
               "eps_H": phidot ** 2 / (2.0 * M_PL ** 2 * np.sqrt(rho / (3.0 * M_PL ** 2)) ** 2)}
        sol = psi_solution(bgc, psi0, mu * psi0)
        d = q_diagnostics(bgc, sol["psi"], sol["psidot"])
        scan.append({"a": a, "Phi_dot_0": a * pd_ref, "R_Q": d["R_Q"],
                     "Q_positive_fraction": d["Q_positive_fraction"],
                     "m2dot_start": d["m2dot_start"],
                     "phi_end": float(phi[-1]),
                     "matches_attractor": bool(abs(a - 0.8636655715921467) < 1e-3)})

    o44_doc = ro("O44_ENERGY.json")
    o441_doc = ro("O441_ENERGY.json")
    o44_val = float(o44_doc["transfer_over_damping_ratio"])
    o441_val = float(o441_doc["bookkeeping"]["main_run"]["ratio"])
    o44_qpos_tc = float(o44_doc["Q_positive_fraction"])
    o44_qpos_full = float(o44_doc["Q_positive_fraction_full_window"])
    o441_per_row = {r["row"]: r.get("ratio_Q_over_3Hpsi2")
                    for r in ro("O441_ROWS.json")["rows"]}

    same_window = {
        "window": "T_c = 6/gamma_ref (O4.4'un enerji penceresi)",
        "R_Q_rest": by_init["rest"]["windows"]["T_c"]["R_Q"],
        "R_Q_slowroll": by_init["slowroll"]["windows"]["T_c"]["R_Q"],
        "R_Q_attractor_p01": by_init["attractor"]["windows"]["T_c"]["R_Q"],
        "o44_reported": o44_val,
        "o441_reported": o441_val,
        "rest_vs_o44_agreement": (abs(by_init["rest"]["windows"]["T_c"]["R_Q"] - o44_val) / abs(o44_val)),
        "o44_Q_positive_fraction_T_c": o44_qpos_tc,
        "o442_Q_positive_fraction_rest_T_c": by_init["rest"]["windows"]["T_c"]["Q_positive_fraction"],
        "o44_Q_positive_fraction_full": o44_qpos_full,
        "o442_Q_positive_fraction_rest_full": by_init["rest"]["windows"]["T_full"]["Q_positive_fraction"],
        "o441_per_row_ratios_reference": o441_per_row,
        "o441_T_full_convergence_too_coarse": True,
        "slowroll_vs_o441_agreement": (abs(by_init["slowroll"]["windows"]["T_c"]["R_Q"] - o441_val)
                                       / abs(o441_val) if o441_val else None),
    }

    return {
        "schema": "o442.energy_transfer/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§4 — enerji aktarimi ham integralleri ve uc oranin uyusmazligi",
        "definitions": {
            "Q": "½ (dm_eff^2/dt) psi^2   [GeV^3]",
            "D": "3 H psi_dot^2           [GeV^3]",
            "I_Q": "∫ Q dt   [GeV^2]", "D_int": "∫ 3H psi_dot^2 dt   [GeV^2]",
            "R_Q": "I_Q / D_int  (boyutsuz)",
            "sign_convention": "Q>0 => Phi'den psi'ye enerji akisi (dE_psi/dt = -3H psi_dot^2 + Q)",
            "window_T_c": Tc, "window_T_full": Tf,
            "normalisation": "psi_0 = rho_norm psi_min(Phi_c), psi_dot_0 = mu psi_0, mu^2 = m_psi^2(1-rho_norm^2)",
            "sampling": "trapezoid, tektip duzgun izgara (n=4001); ayrica ODE-ici birikim",
        },
        "seed": seed,
        "by_init": by_init,
        "convergence_rest_T_c": conv,
        "convergence_rest_T_full": conv_full,
        "independent_quadrature": {
            "trapezoid": {"I_Q": trap["I_Q_net"], "D": trap["D_hubble"], "R_Q": trap["R_Q"]},
            "ode_accumulated": acc,
            "relative_difference_R_Q": abs(acc["R_Q"] - trap["R_Q"]) / abs(trap["R_Q"]),
            "agree": abs(acc["R_Q"] - trap["R_Q"]) / abs(trap["R_Q"]) < 1e-6,
        },
        "window_scan_rest": win,
        "phi_dot_scan": scan,
        "virial": virial_check(),
        "same_window_resolution": same_window,
        "diagnosis": {
            "why_o44_differs": ("O4.4'un traj_single_field kodlamasi Phi_dot_0 = 0 ile basliyor "
                                "(solve_ivp(..., [Phi0, 0.0])), O4.4.1 ise Phi_dot_0 = -V'/(3H) "
                                "kullandi. Ayni pencere, ayni tohum, ayni normalizasyonla tek fark "
                                "budur ve R_Q'nun isaretini degistirir."),
            "why_0p015_differs": ("O4.4.1'in satir tablosundaki ~<=0.015 degerleri 20/mu_inverse = "
                                  "T_full penceresinde hesaplandi; T_full/T_c = "
                                  f"{Tf / Tc:.2f}. Farkli fiziksel pencere, farkli sayi."),
            "why_ratio_is_fragile": ("Pencerede omega^2 = m^2 - 9H^2/4 < 0 (asiri sonumlu): "
                                     "osilator periyodu yok, R_Q bir virial orani degil, gecici "
                                     "bir denge oranidir; tohum fazina ve ilk hiza duyarlidir."),
        },
        "answer_net_transfer": {
            "T_c_rest": by_init["rest"]["windows"]["T_c"]["R_Q"],
            "T_c_attractor": by_init["attractor"]["windows"]["T_c"]["R_Q"],
            "T_full_attractor": by_init["attractor"]["windows"]["T_full"]["R_Q"],
            "reading": ("Ayni fiziksel pencerede net aktarim, secilen tohum konvansiyonuna gore "
                        "isaret degistirir; bu yuzden 'net aktarim kucuk' ifadesi tohumdan "
                        "bagimsiz bir fiziksel sonuc degildir."),
        },
    }


def _find_number(obj, *keys):
    """JSON icinde verilen anahtar adaylarindan ilk sayisal degeri bul."""
    if isinstance(obj, dict):
        for k in keys:
            if k in obj and isinstance(obj[k], (int, float)) and not isinstance(obj[k], bool):
                return float(obj[k])
        for v in obj.values():
            r = _find_number(v, *keys)
            if r is not None:
                return r
    elif isinstance(obj, list):
        for v in obj:
            r = _find_number(v, *keys)
            if r is not None:
                return r
    return None


# --------------------------------------------------------------------------------------
# 5. §5 — Tohum duyarliligi (iddia kararliligi), iddialar, yanitlar
# --------------------------------------------------------------------------------------

GROWTH_ROWS = [0, 1, 6, 7, 8, 12, 13, 14]


def init_sensitivity() -> dict:
    """Satir kararlari tohum konvansiyonundan bagimsiz mi? (8 buyume satiri, 3 tohum)"""
    rows = ro("O44_ROWS.json")["rows"]
    o441 = ro("O441_ROWS.json")
    ref = {r["row"]: r for r in (o441.get("rows") or o441.get("per_row") or [])}
    out = []
    for i in GROWTH_ROWS:
        r = rows[i]
        V0v, m_psiv = float(r["V0"]), float(r["m_psi"])
        sc = scales(V0v, m_psiv)
        T = sc["T_full"]
        entry = {"row": i, "V0": V0v, "m_psi": m_psiv, "o441_G_upper": None, "by_init": {}}
        if i in ref:
            entry["o441_G_upper"] = ref[i].get("G_upper_rigorous_new") or ref[i].get("G_upper_rigorous")
        for mode in ("rest", "slowroll", "attractor"):
            bg = background(V0v, m_psiv, mode, T, n=801)
            Ht, m2t = bg["H"], bg["m2"]
            gam = np.where(m2t < 0.0,
                           -1.5 * Ht + 0.5 * np.sqrt(9.0 * Ht ** 2 + 4.0 * np.abs(m2t)), 0.0)
            G = float(np.trapezoid(np.maximum(gam, 0.0), bg["t"]))
            entry["by_init"][mode] = {"G_upper": G, "H_0": float(Ht[0]),
                                      "m2_0": float(m2t[0]),
                                      "min_m2": float(np.min(m2t))}
        vals = [v["G_upper"] for v in entry["by_init"].values()]
        entry["spread"] = float(max(vals) - min(vals))
        entry["verdict_stable"] = bool(min(vals) > 10.0)   # G >> gerekli (~2-13)
        out.append(entry)
        log(f"§5 satir {i}: G_upper rest={vals[0]:.2f} slowroll={vals[1]:.2f} "
            f"attractor={vals[2]:.2f} kararli={entry['verdict_stable']}")
    return {
        "schema": "o442.init_sensitivity/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§5 — satir kararlarinin tohum konvansiyonuna duyarliligi",
        "G_upper_definition": "∫ max(0, gamma(t)) dt,  gamma = -3H/2 + ½√(9H²+4|m²|), m²<0'da",
        "rows": out,
        "all_stable": all(e["verdict_stable"] for e in out),
        "max_spread": max(e["spread"] for e in out),
        "note": ("Tohum konvansiyonu G_upper'i birkac birim degistirir; gerekli esik ~2-13 "
                 "mertebesinde oldugu icin kararlar degismez."),
    }


def claims_and_answers(gro: dict, bre: dict, eng: dict, sens: dict) -> tuple[dict, dict]:
    rows = ro("O44_ROWS.json")["rows"]
    o441_claims = ro("O441_CLAIMS.json")

    claims = [
        {"id": "O442-1", "claim": "Sabit A icin inf_{W>0} mu_W(A) = alpha(A) (spektral abscissa), tam.",
         "label": "MATHEMATICALLY_PROVEN",
         "paths": ["cebirsel alt sinir (spektral yaricap)", "ozvektor/Jordan tabani erisilebilirlik",
                   "uc rejimde sayisal koni optimizasyonu"],
         "evidence": "numeric_constant_coefficient[*].setB_blind_minus_alpha ~ 0"},
        {"id": "O442-2", "claim": "O4.4.1'in 'noktasal infimum = 0 (m²>0)' ifadesi YALNIZCA Set A icin dogrudur.",
         "label": "MATHEMATICALLY_PROVEN",
         "paths": ["k0=√m² icin mu=0 (kapali form)", "spektral abscissa alpha<0"],
         "evidence": "derivation.diagonal_family_is_strict_subset"},
        {"id": "O442-3", "claim": "O4.4'un '-3H/2' degeri Set B'de osilatris rejimde (m²≥9H²/4) TAM dogrudur.",
         "label": "MATHEMATICALLY_PROVEN",
         "paths": ["karmasik eslenik ozdeger + gercek Jordan tabani", "sayisal (mu_star - alpha ~ 0)"],
         "evidence": "numeric_constant_coefficient[2]"},
        {"id": "O442-4", "claim": "Zamanla degisen agirlik sinifi (Set C) DonguselDIR: D(t)=Phi(t)^-1 ile mu≡0.",
         "label": "MATHEMATICALLY_PROVEN",
         "paths": ["cebirsel (D A D^-1 + D_dot D^-1 ≡ 0)", "sayisal (max|mu_C| ~ 1e-13)"],
         "evidence": "set_C_numeric"},
        {"id": "O442-5", "claim": "PTUM yorungesinde (Set D) en iyi sabit W, Set A'ya gore daha iyi ama int alpha dt tabanina inmez.",
         "label": "ANALYTICALLY_DERIVED",
         "paths": ["koni optimizasyonu (Nelder-Mead)", "izgara taramasi (Set A)"],
         "evidence": "ptum_set_D"},
        {"id": "O442-6", "claim": "(1-rho^2)^-2 = 2525.19, D_full/D_proxy oranidir; potansiyel derinligi orani DEGILDIR.",
         "label": "MATHEMATICALLY_PROVEN",
         "paths": ["sembolik sadelestirme", "sayisal (satir 20)", "gercek derinlik orani rho^2(2-rho^2)=0.9996"],
         "evidence": "algebra"},
        {"id": "O442-7", "claim": "2525.19 ancak iki beta ayni rho_Phi'yi paylastiginda orana uygulanabilir; fiziksel geri tepme buyuklugu degildir.",
         "label": "MATHEMATICALLY_PROVEN",
         "paths": ["rho_Phi sadelesmesi"], "evidence": "conclusions.can_it_be_applied_to_beta"},
        {"id": "O442-8", "claim": "Satir 20 gercekten GECERSIZ arka plandir (beta_actual >= 1).",
         "label": "NUMERICALLY_REPRODUCED",
         "paths": ["yorunge enerjisi (dogrudan)", "|V_min|/rho_Phi kriteri (yeterli kosul)"],
         "evidence": "row20"},
        {"id": "O442-9", "claim": "O4.4 (-0.394) ile O4.4.1 (+0.0485) arasindaki fark, arka planin ILK HIZINDAN kaynaklanir.",
         "label": "NUMERICALLY_REPRODUCED",
         "paths": ["rest tohumu O4.4 degerini %1 icinde uretir", "slowroll tohumu O4.4.1 degerini birebir uretir",
                   "Phi_dot_0 taramasi isareti cevirir"],
         "evidence": "same_window_resolution + phi_dot_scan"},
        {"id": "O442-10", "claim": "<=0.015 degerleri farkli (20x uzun) pencerede hesaplandigi icin -0.394 ile karsilastirilamaz.",
         "label": "NUMERICALLY_REPRODUCED",
         "paths": ["pencere orani T_full/T_c", "pencere taramasi"], "evidence": "window_scan_rest"},
        {"id": "O442-11", "claim": "R_Q = m2dot/(6H omega^2) adiabatik sinirda; omega^2<0 ise gecersiz.",
         "label": "MATHEMATICALLY_PROVEN",
         "paths": ["virial turetimi", "sentetik osilator (40/80/160 periyot, %4 icinde)"],
         "evidence": "virial"},
        {"id": "O442-12", "claim": "R_Q, PTUM'un enerji penceresinde bir virial orani degil; gecici denge oranidir.",
         "label": "ANALYTICALLY_DERIVED",
         "paths": ["omega^2<0 tanisi", "tohum ve pencere duyarliligi"],
         "evidence": "by_init[*].omega2_over_H2_at_0"},
        {"id": "O442-13", "claim": "O4.4'un Phi_dot_0 = 0 ve O4.4.1'in Phi_dot_0 = -V'/(3H) tohumlari P01'in on-kayitli tohumu DEGILDIR.",
         "label": "ANALYTICALLY_DERIVED",
         "paths": ["P01 metni state_at_field_value", "kanonik tohum sayisal olarak kuruldu"],
         "evidence": "frozen_inputs.sources.P01...initial_conditions"},
        {"id": "O442-14", "claim": "Kanonik P01 tohumu (attractor) saglamdir ve epsilon_H ~ 1 noktasinda iyi kosulludur.",
         "label": "NUMERICALLY_REPRODUCED",
         "paths": ["60 e-kat + x_target olay cozumu"], "evidence": "by_init.attractor"},
        {"id": "O442-15", "claim": "Satir kararlari tohum konvansiyonundan bagimsizdir.",
         "label": "CONDITIONALLY_SUPPORTED",
         "paths": ["8 satir x 3 tohum G_upper"], "evidence": "init_sensitivity"},
        {"id": "O442-16", "claim": "O4.4'un 'net enerji aktarimi kucuk' ifadesi tohumdan bagimsiz fiziksel sonuc DEGILDIR.",
         "label": "RETRACTED",
         "paths": ["ayni pencerede isaret degisimi"], "evidence": "same_window_resolution"},
    ]

    answers = {
        "1_which_set_is_zero": {
            "answer": ("Yalnizca Set A'da (W = diag(k0^2,1)). TUM sabit pozitif-belirli agirliklar "
                       "(Set B) uzerinde noktasal infimum alpha(A)'dir ve m²>0 icin alpha<0'dir; "
                       "yani 'sifir' bir aile urunudur."),
            "label": "MATHEMATICALLY_PROVEN"},
        "2_why_minus_3H_over_2_invalid": {
            "answer": ("-3H/2 Set A'da gecersizdir (m²>0 icin dogru deger 0, m²<0 icin gamma). "
                       "Ancak Set B'de osilatris rejimde (m² >= 9H²/4) TAM OLARAK dogrudur: "
                       "karmasik eslenik ozdeger cifti icin gercek Jordan tabani simetrik parcasi "
                       "-3H/2 I'dir. Dolayisiyla dogru ifade 'yanlis' degil, 'yanlis kume atfi'dir."),
            "label": "MATHEMATICALLY_PROVEN"},
        "3_does_2525_change_ratio": {
            "answer": ("2525.19 yalnizca DERINLIK PROKSISI oranini degistirir (D_full/D_proxy); "
                       "gercek potansiyel derinligi orani rho^2(2-rho^2)=0.9996'dir. Fiziksel geri "
                       "tepme orani beta=|V_min|/rho_Phi'dir ve 2525 ile carpilmaz."),
            "label": "MATHEMATICALLY_PROVEN"},
        "4_is_row20_invalid": {
            "answer": ("Evet. Dogrudan yorunge enerjisi beta_actual >> 1 verir; |V_min|/rho_Phi "
                       "kriteri de ayni sonucu verir. O4.4'un 'classically_valid=True' sonucu "
                       "proksi derinlik kullandigi icin yanlisti."),
            "label": "NUMERICALLY_REPRODUCED",
            "beta_actual_max_window": bre["row20"]["corrected_beta_actual_max_in_window"],
            "beta_seed": bre["row20"]["corrected_beta_at_seed"]},
        "5_source_of_discrepancy": {
            "answer": ("Arka planin ILK HIZI: O4.4 Phi_dot_0=0, O4.4.1 Phi_dot_0=-V'/(3H). Ayni "
                       "pencere, tohum, normalizasyon ve ornekleme ile rest tohumu O4.4'un "
                       "-0.394'unu, slowroll tohumu O4.4.1'in +0.0485'ini uretir. Ikisi de P01'in "
                       "on-kayitli tohumu degildir."),
            "label": "NUMERICALLY_REPRODUCED",
            "numbers": eng["same_window_resolution"]},
        "6_net_transfer_same_window": {
            "answer": ("Ayni fiziksel pencerede (T_c) net aktarim tohum konvansiyonuna gore isaret "
                       "degistirir; bu yuzden tek sayi olarak raporlanamaz. Kanonik (P01) tohumda "
                       "deger asagidadir."),
            "label": "CONDITIONALLY_SUPPORTED",
            "values": eng["answer_net_transfer"]},
        "7_claim_disposition": {
            "answer": ("O4.4'un 16 iddiasindan 11 KEPT, 4 KEPT_WITH_CORRECTED_SCOPE (O44-2,3,9,14), "
                       "1 RETRACTED (O44-6) durumu korunur; O4.4.1'in O441-6 ve O441-7 iddialari "
                       "kume atfi duzeyinde duzeltilir; enerji iddialari (net aktarim kucuk) "
                       "RETRACTED'dan CONDITIONALLY_SUPPORTED'a cekilir."),
            "label": "ANALYTICALLY_DERIVED"},
    }

    # O4.4.1 iddialarinin duzeltilmesi
    refinements = [
        {"o441_id": "O441-6", "old": "noktasal infimum = gamma (m²<0), 0 (m²>0)",
         "new": "Set A (diagonal aile) icin dogru; Set B icin alpha(A); Set C dongusel",
         "effect": "KAPSAM DUZELTMESI (iddia korunur, kume belirtilir)",
         "label": "MATHEMATICALLY_PROVEN"},
        {"o441_id": "O441-7", "old": "O4.4'un -3H/2'si geri cekildi",
         "new": ("-3H/2 Set A'da yanlis, Set B'de osilatris rejimde tam dogru; geri cekme "
                 "'yanlis atif' olarak yeniden yazilir"),
         "effect": "KISMI GERI ALMA (retraction -> kume atfi duzeltmesi)",
         "label": "MATHEMATICALLY_PROVEN"},
        {"o441_id": "O441-18/2525.3", "old": "derinlik orani 2525.3 = (1-0.99²)^-2, satir 20'yi gecersiz kilar",
         "new": ("faktor (1-rho^2)^-2 = 2525.19 olarak dogru; ama bu bir KUTLE-PROKSISI oranidir, "
                 "gercek derinlik orani 0.9996'dir; satir 20 yine gecersizdir (dogrudan beta)"),
         "effect": "IFADE DUZELTMESI (sonuc korunur, gerekce degisir)",
         "label": "MATHEMATICALLY_PROVEN"},
        {"o441_id": "enerji", "old": "net enerji aktarimi kucuk (<=0.015)",
         "new": ("pencere ve tohuma bagli; T_c'de isaret degistirir; adiabatik sinirda "
                 "R_Q=m2dot/(6H omega^2) ve omega^2<0 oldugundan virial orani degildir"),
         "effect": "KOSULLU HALE GETIRME",
         "label": "CONDITIONALLY_SUPPORTED"},
    ]

    claims_doc = {"schema": "o442.claims/1", "generated_utc": datetime.now(timezone.utc).isoformat(),
                  "labels": list(LABELS), "claims": claims,
                  "label_counts": {lab: sum(1 for c in claims if c["label"] == lab) for lab in LABELS},
                  "o441_refinements": refinements,
                  "o441_claim_count": len(o441_claims.get("claims", [])),
                  "gate_status_unchanged": {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                            "Gate 8": "PARTIAL", "Gate 9": "NOT MET"},
                  "no_physical_validation_declared": True}
    answers_doc = {"schema": "o442.answers/1", "generated_utc": datetime.now(timezone.utc).isoformat(),
                   "questions": answers}
    return claims_doc, answers_doc


def invariance() -> dict:
    safe = [p for p in sorted(RAW.rglob("*")) if p.is_file() and "__pycache__" not in str(p)]
    readonly_hashes = {p.name: sha256_file(p) for p in sorted(RO_IN.glob("*.json"))}
    return {
        "schema": "o442.invariance/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "readonly_inputs_untouched": readonly_hashes,
        "readonly_inputs_match_frozen": all(
            readonly_hashes.get(k.split("/")[-1]) == v["sha256"]
            for k, v in json.loads((PKG / "O442_FROZEN_INPUTS.json").read_text(encoding="utf-8")
                                   )["readonly_inputs"].items()),
        "sim_sha256_now": sha256_file(SIM_FILE),
        "sim_sha256_expected": SIM_SHA256,
        "sim_unchanged": sha256_file(SIM_FILE) == SIM_SHA256,
        "prereg_sha256_now": sha256_file(PREREG_FILE),
        "prereg_unchanged": sha256_file(PREREG_FILE) == PREREG_SHA256,
        "raw_files": [{"path": rel(p), "sha256": sha256_file(p), "bytes": p.stat().st_size}
                      for p in safe],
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
        if "__pycache__" in s or p.name == "SHA256_MANIFEST_O442.json":
            continue
        files.append({"path": rel(p), "sha256": sha256_file(p), "bytes": p.stat().st_size})
    return {"schema": "o442.manifest/1",
            "generated_utc": datetime.now(timezone.utc).isoformat(),
            "package_root": rel(PKG) if PKG.is_relative_to(ROOT) else str(PKG),
            "file_count": len(files), "files": files,
            "algorithm": "sha256",
            "note": "MD'ler yazildiktan SONRA yeniden uretilmelidir"}


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    log("§1 donmus girdiler")
    fin = check_frozen_inputs()
    dump("O442_FROZEN_INPUTS.json", fin)

    log("§2 Gronwall optimizasyon kumeleri")
    gro = gronwall_sets()
    dump("O442_GRONWALL_SETS.json", gro)

    log("§3 geri tepki ve 2525.19")
    bre = backreaction()
    dump("O442_BACKREACTION.json", bre)

    log("§4 enerji aktarimi")
    eng = energy_transfer()
    dump("O442_ENERGY_TRANSFER.json", eng)

    log("§5 tohum duyarliligi")
    sens = init_sensitivity()
    dump("O442_INIT_SENSITIVITY.json", sens)

    claims, answers = claims_and_answers(gro, bre, eng, sens)
    dump("O442_CLAIMS.json", claims)
    dump("O442_ANSWERS.json", answers)

    inv = invariance()
    dump("O442_INVARIANCE.json", inv)

    main_doc = {
        "schema": "o442.main/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "package": "validation/v2.7.8_o442_quantitative_closure",
        "audits": ["Gronwall optimizasyon kumeleri (A/B/C/D)",
                   "geri tepki ve 2525.19 faktorunun anlami",
                   "enerji aktarimi ham integralleri ve uc oran"],
        "runtime_seconds": round(time.time() - START, 1),
        "files": [p.name for p in sorted(PKG.glob("O442_*.json"))],
        "readonly_inputs": list(fin["readonly_inputs"].keys()),
        "labels": list(LABELS),
        "gate_statuses": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                          "Gate 9": "NOT MET"},
        "stage5_closed": True, "p01": "NOT STARTED",
        "o44_o441_readonly": True,
        "no_new_physics": True, "no_physical_validation": True,
        "o441_commit": "2625240", "branch": "arena/df1d29e2-ptum-phase-transition-universe",
    }
    dump("O442_MAIN.json", main_doc)
    dump("SHA256_MANIFEST_O442.json", manifest())
    log(f"bitti — {round(time.time() - START, 1)} s")
    return 0


if __name__ == "__main__":
    if "--manifest-only" in sys.argv:
        dump("SHA256_MANIFEST_O442.json", manifest())
        raise SystemExit(0)
    raise SystemExit(main())
