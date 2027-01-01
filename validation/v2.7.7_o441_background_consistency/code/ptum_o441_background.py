#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O4.4.1 — PTUM arka plan tutarlılığı ve sınır mutabakatı denetimi.

Neden var
---------
O4.4 paketi (commit 9c00136) iki farklı ifadeyi aynı tabloda yan yana kullandı:

  * ``O44_A_DAMPING.json -> symbolic_damping_removal.sign_table``:
        -(3/2) Hdot = +(3/4)(Phi_dot^2 + psi_dot^2)/M_Pl^2        (Einstein ikamesi, iki alan)
  * ``O44_A_DAMPING.json -> assumptions.background``:
        "Phi evolves on the single-field FRW trajectory (psi=0): no psi backreaction
         on H, and Hdot = -Phi_dot^2/(2 M_Pl^2) exactly"              (tek alan, psi=0 dilimi)

Bu iki ifade *aynı* modelde aynı anda doğru olamaz.  O4.4 bunu işaretlemedi.  Bu modül,
kanonik PTUM kaynağından (ptum_task1_simulation.py + P01 ön-kayıt) hareketle modeli
kapsamını sabitler, iki yorumu **ayrı model dalları** olarak ele alır, O4.4'ün 21 satırını
bağımsız olarak yeniden üretir ve her iddiayı etiketler.

Sınırlar (O4.4.1 §1)
--------------------
Salt-okunur denetim.  O4–O4.4 paketleri, ptum_task1_simulation.py, P01 ön-kaydı ve v1.0
hash'i değiştirilmez.  Önceki paketlerden kod/JSON *içe aktarılmaz*; yalnızca
`raw/o44_readonly_input/*` altındaki salt-okunur kopyalar karşılaştırma girdisidir.
Yeni fiziksel sonuç, yeni kapı başarısı, yeni tarama/optimizasyon yoktur.
Gate 5 NOT MET, Gate 6 NOT MET, Gate 8 PARTIAL, Gate 9 NOT MET, Stage-5 CLOSED,
P01 NOT STARTED — bu paket hiçbirini değiştirmez.

Etiket sözlüğü (zorunlu, İngilizce)
-----------------------------------
MATHEMATICALLY_PROVEN / ANALYTICALLY_DERIVED / NUMERICALLY_REPRODUCED /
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

# --------------------------------------------------------------------------------------
# 0. Yollar, sabitler, yardımcılar
# --------------------------------------------------------------------------------------

PKG = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[3]
CODE = PKG / "code"
RAW = PKG / "raw"
O44_IN = RAW / "o44_readonly_input"

SIM_FILE = ROOT / "ptum_task1_simulation.py"
PREREG_FILE = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
O44_DIR = ROOT / "validation/v2.7.6_o44_damped_nonautonomous_audit"

PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"
SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"

LABELS = (
    "MATHEMATICALLY_PROVEN",
    "ANALYTICALLY_DERIVED",
    "NUMERICALLY_REPRODUCED",
    "CONDITIONALLY_SUPPORTED",
    "UNRESOLVED",
    "RETRACTED",
)

# Donmuş model sabitleri (P01 ön-kayıt + ptum_task1_simulation.PTUMParameters).
# Aşağıdaki assert'ler bunları kaynağa karşı doğrular; hiçbiri burada "seçilmez".
M_PL = 2.435e18
LAMBDA_PHI = 0.02
V0 = 1.0e56
M_PSI = 1.0e13
E_TH = 1.0e16
PHI_C = 0.9862280831209068 * M_PL
LAMBDA_PSI_GRID = (0.01, 0.1, 1.0)
RHO_PHI_NORM = 0.99                       # psi_0 = sqrt(|mu_sq(0.99 Phi_c)|/lambda_psi)
T_WINDOW_MU_INVERSE = 20.0                # P01 -> volume_and_grid.time_grid.t_span_mu_inverse[-1]

START = time.time()

# O4.4'un kapı sayımı (§2/§3 karşılaştırması için; salt-okunur girdiden okunur)
_crit = json.loads((ROOT / "validation/v2.7.6_o44_damped_nonautonomous_audit"
                    / "O44_ROWS.json").read_text(encoding="utf-8"))["criterion_assessment"]
GATE_UNDAMPED = float(_crit["G_available_undamped_min"])
GATE_MAX_REQ = float(_crit["max_requirement"])


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(p: Path) -> str:
    return sha256_bytes(p.read_bytes())


def rel(p: Path) -> str:
    try:
        return str(Path(p).resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def log(msg: str) -> None:
    print(f"[{time.time() - START:7.1f}s] {msg}", flush=True)


def dump(name: str, obj: dict | list) -> Path:
    """JSON yaz; sayısal tipleri native'e çevir; deterministik sıralama."""
    path = PKG / name
    path.write_text(
        json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True, default=_native) + "\n",
        encoding="utf-8",
    )
    log(f"yazıldı: {name} ({path.stat().st_size} B)")
    return path


def _native(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, sp.Basic):
        return str(o)
    raise TypeError(f"serialise edilemeyen tip: {type(o)}")


def jsonable(o):
    """İç içe yapılarda numpy/sympy tiplerini temizle."""
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, bool):
        return o
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, sp.Basic):
        return str(o)
    return o


# --------------------------------------------------------------------------------------
# 1. Donmuş girdiler: kaynak dosyalar, ön-kayıt, O4.4 salt-okunur kopyaları
# --------------------------------------------------------------------------------------

def check_frozen_inputs() -> dict:
    sim_sha = sha256_file(SIM_FILE)
    pre_sha = sha256_file(PREREG_FILE)
    ok_sim = sim_sha == SIM_SHA256
    ok_pre = pre_sha == PREREG_SHA256
    if not ok_sim:
        raise SystemExit(f"ptum_task1_simulation.py hash uyuşmazlığı: {sim_sha}")
    if not ok_pre:
        raise SystemExit(f"P01 ön-kayıt hash uyuşmazlığı: {pre_sha}")

    prereg = json.loads(PREREG_FILE.read_text(encoding="utf-8"))["preregistration"]
    fp = prereg["fixed_parameters"]
    checks = {
        "M_Pl": float(fp["M_Pl_GeV"]) == M_PL,
        "lambda_phi": float(fp["lambda_phi"]) == LAMBDA_PHI,
        "E_th": float(fp["E_th_GeV"]) == E_TH,
        "Phi_c_string": "0.9862280831209068" in str(fp["Phi_c"]),
        "V0_scanned": "scanned" in str(fp["V0_GeV4"]),
        "alpha_defined_by_threshold": "E_th/Phi_c" in str(fp["alpha"]),
    }
    if not all(checks.values()):
        raise SystemExit(f"ön-kayıt sabitleri beklenenden farklı: {checks}")

    t_span = prereg["volume_and_grid"]["time_grid"]["t_span_mu_inverse"]
    if float(t_span[-1]) != T_WINDOW_MU_INVERSE:
        raise SystemExit(f"pencere konvansiyonu değişmiş: {t_span}")

    # O4.4 salt-okunur kopyaları (karşılaştırma girdisi; kod içe aktarılmaz).
    O44_IN.mkdir(parents=True, exist_ok=True)
    readonly = {}
    for name in ("O44_ROWS.json", "O44_CLAIMS.json", "O44_A_DAMPING.json",
                 "O44_METHODS.json", "O44_ENERGY.json", "O44_VERDICTS.json"):
        src = O44_DIR / name
        if not src.exists():
            raise SystemExit(f"O4.4 girdisi eksik: {src}")
        dst = O44_IN / name
        data = src.read_bytes()
        dst.write_bytes(data)
        readonly[name] = {"sha256": sha256_bytes(data), "bytes": len(data)}

    return {
        "schema": "o441.frozen_inputs/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "source_of_truth": {
            "ptum_task1_simulation.py": {"sha256": sim_sha, "matches_pinned": ok_sim},
            "P01_PREREGISTRATION_v1.0.json": {"sha256": pre_sha, "matches_pinned": ok_pre,
                                              "version": prereg["version"],
                                              "status": prereg["status"]},
        },
        "frozen_parameters": {
            "M_Pl_GeV": M_PL, "lambda_phi": LAMBDA_PHI, "V0_GeV4": V0,
            "m_psi_GeV": M_PSI, "E_th_GeV": E_TH, "Phi_c": PHI_C,
            "alpha": (E_TH / PHI_C) ** 2, "lambda_psi_grid": list(LAMBDA_PSI_GRID),
            "rho_norm_for_seed": RHO_PHI_NORM, "window_mu_inverse": T_WINDOW_MU_INVERSE,
        },
        "preregistration_cross_check": checks,
        "readonly_o44_inputs": readonly,
        "why_readonly": ("O4.4 paketi bu denetimde değiştirilmez; kopyalar yalnızca "
                         "'eski değer nedir' sorusunu yanıtlamak için okunur"),
        "no_import_statement": ("bu modül validation/v2.7.6_*/code/*.py ve "
                                "ptum_task1_simulation.py'den hiçbir şey import etmez"),
    }


def load_o44_rows() -> list[dict]:
    return json.loads((O44_IN / "O44_ROWS.json").read_text(encoding="utf-8"))["rows"]


def load_o44_criterion() -> dict:
    return json.loads((O44_IN / "O44_ROWS.json").read_text(encoding="utf-8"))["criterion_assessment"]


# --------------------------------------------------------------------------------------
# 2. §2 — Kanonik arka plan denklemleri: kaynak denklem matrisi (Q1..Q5)
# --------------------------------------------------------------------------------------

TARGET_SYMBOLS = (
    "PTUMParameters", "veff_phi", "dveff_dphi", "meff_sq_psi", "rho_phi", "rho_psi",
    "rho_total", "pressure_phi", "pressure_psi", "psi_minimum_squared", "hubble_rate",
    "background_equations", "run_simulation", "create_initial_conditions",
    "waterfall_transfer_rate",
)


def extract_symbol_spans(path: Path) -> dict:
    """AST ile fonksiyon/sınıf satır aralıkları + gövde parmak izi (içe aktarma yok)."""
    src = path.read_text(encoding="utf-8")
    lines = src.splitlines()
    tree = ast.parse(src)
    out = {}
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            continue
        if node.name not in TARGET_SYMBOLS:
            continue
        snippet = "\n".join(lines[node.lineno - 1:node.end_lineno])
        body = [ln for ln in snippet.splitlines() if ln.strip() and not ln.strip().startswith("#")]
        out[node.name] = {
            "file": rel(path),
            "lineno": node.lineno,
            "end_lineno": node.end_lineno,
            "n_lines": node.end_lineno - node.lineno + 1,
            "snippet_sha256": sha256_bytes(snippet.encode()),
            "file_sha256": sha256_file(path),
            "body_lines_kept": len(body),
        }
    return out


def source_matrix(frozen: dict) -> dict:
    """§2: beş sorunun her birini dosya/fonksiyon/satır/hash ile yanıtla."""
    spans = extract_symbol_spans(SIM_FILE)
    prereg = json.loads(PREREG_FILE.read_text(encoding="utf-8"))["preregistration"]
    model = prereg["model"]
    conv = prereg["conventions"]

    def cite(*names):
        return {n: spans[n] for n in names if n in spans}

    questions = {
        "Q1": {
            "question": "Kanonik PTUM'da psi dinamik bir arka plan alanı mı, yoksa test/proxy alanı mı?",
            "answer": "DİNAMİK. psi kendi hareket denklemiyle evrimleşir ve H'a geri tepki verir.",
            "evidence": {
                "code": cite("background_equations"),
                "code_reading": ("y = [Phi, Phi_dot, psi, psi_dot]; "
                                 "psi_ddot = -3H psi_dot - m_eff_sq psi - lambda_psi psi^3; "
                                 "Phi_ddot = -3H Phi_dot - dveff_dphi - (alpha m_psi^2/E_th^2) Phi psi^2"),
                "prereg": {"model.fields": model["fields"], "model.equations": model["equations"]},
                "prereg_sha256": PREREG_SHA256,
            },
            "label": "MATHEMATICALLY_PROVEN",
        },
        "Q2": {
            "question": "rho_tot psi sektörünü içeriyor mu (yani H, psi'ye geri tepki veriyor mu)?",
            "answer": "EVET. rho_total = rho_phi + rho_psi + rho_other; H^2 = rho_total/(3 M_Pl^2).",
            "evidence": {
                "code": cite("rho_total", "rho_psi", "rho_phi", "hubble_rate"),
                "code_reading": ("rho_phi = Phi_dot^2/2 + V_eff(Phi)  (etkileşim potansiyeli "
                                 "rho_phi'ye SAYILMAZ, yalnızca rho_psi'ye); "
                                 "rho_psi = psi_dot^2/2 + m_eff^2 psi^2/2 + lambda_psi psi^4/4"),
                "prereg": {"model.friedmann": model["friedmann"]},
            },
            "label": "MATHEMATICALLY_PROVEN",
        },
        "Q3": {
            "question": "Kanonik modelde Hdot nedir ve -(3/2)Hdot hangi ifadeye eşittir?",
            "answer": ("A (psi dinamik, tam rho): Hdot = -(Phi_dot^2 + psi_dot^2)/(2 M_Pl^2)  =>  "
                       "-(3/2)Hdot = +(3/4)(Phi_dot^2 + psi_dot^2)/M_Pl^2.  "
                       "B (psi=0 dilimi, geri tepki yok): Hdot = -Phi_dot^2/(2 M_Pl^2)  =>  "
                       "-(3/2)Hdot = +(3/4)Phi_dot^2/M_Pl^2."),
            "evidence": {
                "derivation": "rho+p = (1/2)Phi_dot^2+(1/2)psi_dot^2 (potansiyeller iptal); Hdot = -(rho+p)/(2M^2)",
                "code": cite("hubble_rate", "background_equations"),
                "branch_difference": "Omega^2_A - Omega^2_B = (3/4) psi_dot^2/M_Pl^2 >= 0",
            },
            "label": "MATHEMATICALLY_PROVEN",
        },
        "Q4": {
            "question": "O4.4 sayısal olarak hangi dalı kullandı?",
            "answer": ("B (psi=0 dilimi): sayısal arka plan tek alanlı FRW, psi test alanı.  "
                       "O44_A_DAMPING.json -> assumptions.background bunu açıkça yazıyor."),
            "evidence": {
                "o44_claim": "O44_A_DAMPING.json::assumptions.background",
                "o44_verbatim": ("Phi evolves on the single-field FRW trajectory (psi=0): no psi "
                                 "backreaction on H, and Hdot = -Phi_dot^2/(2M_Pl^2) exactly"),
                "o44_rows_background": "O44_ROWS.json::rows[*] -> Hdot = -Phi_dot^2/(2 M^2) ile kuruldu",
            },
            "label": "MATHEMATICALLY_PROVEN",
        },
        "Q5": {
            "question": "O4.4'ün sembolik iddia metni hangi dalı kullandı?",
            "answer": ("A (tam iki alan). Aynı JSON içinde sign_table A dalını, assumptions B dalını "
                       "kullanıyor: dal etiketi eksik.  Bu bir sayısal hata değil, kapsam hatasıdır."),
            "evidence": {
                "o44_claim": "O44_A_DAMPING.json::symbolic_damping_removal.sign_table",
                "o44_verbatim": "-(3/2) Hdot = +(3/4)(Phi_dot^2 + psi_dot^2)/M_Pl^2: always >= 0",
                "consequence": "O44-2 iddiası dal etiketsiz olduğu için koşullu hale getirilmelidir",
            },
            "label": "ANALYTICALLY_DERIVED",
        },
    }

    return {
        "schema": "o441.source_matrix/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§2 — kanonik arka plan denklemlerinin kaynak envanteri",
        "source_files": {
            "ptum_task1_simulation.py": {"sha256": SIM_SHA256, "spans": spans},
            "P01_PREREGISTRATION_v1.0.json": {"sha256": PREREG_SHA256,
                                             "model_block": model,
                                             "conventions_block": conv},
        },
        "questions": questions,
        "branch_summary": {
            "A_full_two_field": {
                "rho": "rho_phi + rho_psi (+rho_other)",
                "hdot": "-(Phi_dot^2 + psi_dot^2)/(2 M_Pl^2)",
                "minus_three_halves_hdot": "+(3/4)(Phi_dot^2 + psi_dot^2)/M_Pl^2",
                "omega2": "m_eff^2 - (9/4)H^2 + (3/4)(Phi_dot^2 + psi_dot^2)/M_Pl^2",
                "is_canonical_model": True,
                "used_by_o44_numbers": False,
                "used_by_o44_claim_text": True,
            },
            "B_zero_psi_slice": {
                "rho": "rho_phi",
                "hdot": "-Phi_dot^2/(2 M_Pl^2)",
                "minus_three_halves_hdot": "+(3/4)Phi_dot^2/M_Pl^2",
                "omega2": "m_eff^2 - (9/4)H^2 + (3/4)Phi_dot^2/M_Pl^2",
                "is_canonical_model": ("B, kanonik modelin psi=0 dilimidir; dilim üzerinde tam "
                                       "denklemlerle çelişmez, ama dilim dışına taşınamaz"),
                "used_by_o44_numbers": True,
                "used_by_o44_claim_text": False,
            },
        },
        "scope_verdict": ("O4.4'ün sayısal sonuçları kanonik modelin psi=0 dilimiyle tutarlıdır; "
                          "iddia metni ise tam iki alanlı dalı kullanmıştır.  İki dal arasındaki "
                          "Omega^2 farkı (3/4)psi_dot^2/M_Pl^2'dir ve §3'te büyüklüğü ölçülür."),
        "labels_used": ["MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED"],
    }


# --------------------------------------------------------------------------------------
# 2b. Arka plan çözücü (yalnızca B dilimi) — bağımsız yeniden yazım
# --------------------------------------------------------------------------------------

def scales(V0v: float, m_psi: float) -> dict:
    """Boyutsuzlaştırma: tau = m_Phi t, x = Phi/Phi_c, y = psi/psi_0."""
    m_phi = math.sqrt(2.0 * LAMBDA_PHI * V0v) / M_PL
    mu_sq = -m_psi ** 2 * (1.0 - RHO_PHI_NORM ** 2)      # mu_sq = m_eff^2(0.99 Phi_c) < 0
    mu_scale = math.sqrt(m_psi ** 2 * (1.0 - RHO_PHI_NORM ** 2))
    return {"m_phi": m_phi, "mu_sq": mu_sq, "mu_scale": mu_scale,
            "T": T_WINDOW_MU_INVERSE / mu_scale, "Phi_c": PHI_C, "m_psi": m_psi,
            "V0": V0v, "lambda_phi": LAMBDA_PHI, "M_Pl": M_PL}


def veff(phi: float, V0v: float) -> float:
    """KANONIK KOD konvansiyonu: x = lambda_phi (Phi/M_Pl)^2, V = V0(1-e^{-x}).

    ptum_task1_simulation.veff_phi (L178-186) ile birebir ayni.  P01 metni
    V0(1-exp(-lambda Phi^2/(2M^2))) yazar; iki konvansiyon arasindaki fark
    O4.3/E2 olarak UNRESOLVED durumdadir ve bu pakette retro-duzeltilmez.
    """
    return V0v * (-math.expm1(-LAMBDA_PHI * (phi / M_PL) ** 2))


def dveff(phi: float, V0v: float) -> float:
    """dveff_phi (L189-195) ile ayni: 2 V0 lambda Phi/M^2 exp(-x)."""
    x = LAMBDA_PHI * (phi / M_PL) ** 2
    return 2.0 * V0v * LAMBDA_PHI * phi / M_PL ** 2 * math.exp(-x)


def m_eff_sq(phi: float, sc: dict) -> float:
    """m_eff^2 = m_psi^2 (Phi^2/Phi_c^2 - 1); m_psi^2 = alpha m_psi^2 Phi_c^2/E_th^2 kimliği."""
    return sc["m_psi"] ** 2 * ((phi / sc["Phi_c"]) ** 2 - 1.0)


def background_b(sc: dict, tau_end: float, n: int = 4001) -> dict:
    """B dalı: tek alan.  x'' = -3 H~ x' - V'(Phi)/(m_phi^2 Phi_c).

    Başlangıç: Phi = 1.01 Phi_c, Phi_dot = -V'/(3H)  (yavaş-yuvarılan çekici değeri;
    P01 -> initial_conditions.phi_initial: "(1+phi_offset) Phi_c along the integrated
    inflationary trajectory").  phi_offset = 0.01.
    """
    m2 = sc["m_phi"] ** 2
    phic = sc["Phi_c"]
    M2 = sc["M_Pl"] ** 2
    V0v = sc["V0"]

    phi0 = 1.01 * phic
    H0 = math.sqrt(max(veff(phi0, V0v), 1e-300) / (3.0 * M2))
    phidot0 = -dveff(phi0, V0v) / (3.0 * H0)

    def rhs(t, y):
        x, xd = y
        phi = x * phic
        phidot = xd * sc["m_phi"] * phic
        V_ = veff(phi, V0v)
        H2 = (0.5 * phidot ** 2 + V_) / (3.0 * M2)      # rho = Phi_dot^2/2 + V (B dilimi)
        H = math.sqrt(H2) if H2 > 0 else 0.0
        xdd = -3.0 * (H / sc["m_phi"]) * xd - dveff(phi, V0v) / (m2 * phic)
        return [xd, xdd]

    tau = np.linspace(0.0, tau_end, n)
    sol = solve_ivp(rhs, (0.0, tau_end), [phi0 / phic, phidot0 / (sc["m_phi"] * phic)],
                    t_eval=tau, method="DOP853", rtol=1e-11, atol=1e-13, max_step=tau_end / 200.0)
    if not sol.success:
        raise RuntimeError(f"arka plan çözümü başarısız: {sol.message}")

    phi = sol.y[0] * phic
    phidot = sol.y[1] * sc["m_phi"] * phic
    V_ = np.array([veff(p, V0v) for p in phi])
    rho = 0.5 * phidot ** 2 + V_
    H = np.sqrt(np.maximum(rho / (3.0 * M2), 1e-300))
    eps_H = phidot ** 2 / (2.0 * M2 * H ** 2)          # = -Hdot/H^2, B diliminde (= 1.5 Phi_dot^2/rho <= 3)
    m2 = np.array([m_eff_sq(p, sc) for p in phi])
    return {"tau": tau, "t": tau / sc["m_phi"], "phi": phi, "phidot": phidot,
            "H": H, "eps_H": eps_H, "m2": m2, "V": V_, "rho": rho,
            "H_over_mphi": H / sc["m_phi"], "m2_over_mphi2": m2 / sc["m_phi"] ** 2}


# --------------------------------------------------------------------------------------
# 3. §3 — İki dal için yeniden türetme (sembolik)
# --------------------------------------------------------------------------------------

def symbolic_branches() -> dict:
    """chi = a^{-3/2} psi dönüşümünü yeniden türet; Hdot'u dal başına yerine koy."""
    t = sp.symbols("t", positive=True)
    a = sp.Function("a")(t)
    chi = sp.Function("chi")(t)
    m2f = sp.Function("m2")(t)
    H = sp.diff(a, t) / a
    Hdot_def = sp.diff(a, t, 2) / a - H ** 2          # Hdot = a''/a - H^2 (tanım)

    psi = a ** sp.Rational(-3, 2) * chi
    lhs = sp.diff(psi, t, 2) + 3 * H * sp.diff(psi, t) + m2f * psi
    omega2_a = m2f - sp.Rational(9, 4) * H ** 2 - sp.Rational(3, 2) * Hdot_def
    rhs = a ** sp.Rational(-3, 2) * (sp.diff(chi, t, 2) + omega2_a * chi)
    forward_residual = sp.simplify(sp.expand(lhs - rhs))

    psi_f = sp.Function("psi")(t)
    chi_f = a ** sp.Rational(3, 2) * psi_f
    reverse = sp.simplify(sp.expand(
        sp.diff(chi_f, t, 2) + omega2_a * chi_f
        - a ** sp.Rational(3, 2) * (sp.diff(psi_f, t, 2) + 3 * H * sp.diff(psi_f, t) + m2f * psi_f)))

    # Hdot yerine koymaları (sembolik Hdot ile; kimlik yukarıda a(t) ile kanıtlandı)
    m2, Hdot, Phi_dot, psi_dot, M = sp.symbols("m_eff^2 Hdot Phi_dot psi_dot M", positive=True)
    Hs = sp.Symbol("H", positive=True)
    omega2_sym = m2 - sp.Rational(9, 4) * Hs ** 2 - sp.Rational(3, 2) * Hdot
    Hdot_A = -(Phi_dot ** 2 + psi_dot ** 2) / (2 * M ** 2)
    Hdot_B = -Phi_dot ** 2 / (2 * M ** 2)
    w2_A = sp.expand(omega2_sym.subs(Hdot, Hdot_A))
    w2_B = sp.expand(omega2_sym.subs(Hdot, Hdot_B))
    diff_AB = sp.simplify(w2_A - w2_B)
    check_AB = bool(diff_AB == sp.Rational(3, 4) * psi_dot ** 2 / M ** 2)

    # tachyon nötrleşmesi: Omega^2 <= 0  <=>  m^2 <= (9/4)H^2 + (3/2)Hdot
    eps_H, Hsym, msym = sp.symbols("eps_H H m", positive=True)
    threshold = sp.simplify(sp.Rational(9, 4) * Hsym ** 2 + sp.Rational(3, 2) * (-eps_H * Hsym ** 2))
    factorised = sp.simplify(threshold - sp.Rational(9, 4) * Hsym ** 2
                             * (1 - sp.Rational(2, 3) * eps_H))
    sufficient_m = sp.solve(sp.Eq(msym ** 2, sp.Rational(9, 4) * Hsym ** 2), msym)
    eps_crit = sp.solve(sp.Eq(sp.Rational(9, 4) + sp.Rational(3, 2) * (-eps_H), 0), eps_H)

    return {
        "forward_identity": "psi''+3H psi'+m^2 psi = a^{-3/2}(chi''+Omega^2 chi)",
        "omega2_definition": str(omega2_sym),
        "forward_residual_zero": bool(forward_residual == 0),
        "reverse_identity_zero": bool(reverse == 0),
        "omega2_branch_A": str(w2_A),
        "omega2_branch_B": str(w2_B),
        "omega2_A_minus_B": str(diff_AB),
        "omega2_A_minus_B_matches_three_quarters_psi_dot_sq": check_AB,
        "minus_9_over_4_H2_sign": "her zaman <= 0 (H gercek, kare)",
        "minus_3_over_2_Hdot_branch_A": str(sp.expand(-sp.Rational(3, 2) * Hdot_A)),
        "minus_3_over_2_Hdot_branch_B": str(sp.expand(-sp.Rational(3, 2) * Hdot_B)),
        "minus_3_over_2_Hdot_sign": "her iki dalda >= 0 (NEC: rho+p = Phi_dot^2+psi_dot^2 >= 0)",
        "neutralisation_threshold_exact": ("m^2 <= (9/4)H^2(1-(2/3)eps_H),  "
                                           "eps_H = -Hdot/H^2 >= 0"),
        "threshold_factorisation_residual": str(sp.simplify(factorised)),
        "sufficient_condition_desiiter": f"|m| <= {sufficient_m[0]}  (yalnizca eps_H = 0 iken gecerli)",
        "eps_H_critical": str(eps_crit[0] if eps_crit else sp.Rational(3, 2)),
        "kinetic_dominance_note": ("eps_H > 3/2 ise -(9/4)H^2-(3/2)Hdot > 0 olur ve hicbir m^2 "
                                   "tachyonik Omega^2 vermez: kinetik egemenlik buyumeyi bastirir"),
        "scope_of_o44_threshold": ("O4.4'un 'm_psi < 1.5H => buyume yok' ifadesi eps_H=0 (de Sitter) "
                                   "ozel halidir. PTUM'da eps_H = (3/2)Phi_dot^2/rho ~ O(1), bu yuzden "
                                   "esik 1.5H'den KUCUKTUR ve ifade evrensel degildir; yalnizca yeterli "
                                   "kosul olarak okunabilir."),
    }


def branch_quantities_per_geometry() -> dict:
    """Her geometri icin eps_H dagilimi, duzeltilmis esik ve dal duyarliligi."""
    geoms = []
    seen = set()
    for r in load_o44_rows():
        key = (float(r["V0"]), float(r["m_psi"]))
        if key in seen:
            continue
        seen.add(key)
        geoms.append(key)

    out = []
    for V0v, m_psi in sorted(geoms):
        sc = scales(V0v, m_psi)
        tau_end = sc["m_phi"] * sc["T"]
        bg = background_b(sc, tau_end, n=2001)
        eps = bg["eps_H"]
        factor = np.sqrt(np.maximum(1.0 - (2.0 / 3.0) * eps, 0.0))
        # duzeltilmis esik: |m| > 1.5 H sqrt(1-(2/3)eps_H); tachyonun mumkun oldugu yerlerde
        m_req_exact = 1.5 * bg["H"] * factor
        on = eps < 1.5
        m_req_exact_med_tachyon_on = float(np.median(m_req_exact[on])) if np.any(on) else 0.0
        # dal duzeltmesinin Omega^2'ye orani, doyum noktasinda (psi_dot^2 = |m^4/(2 lam)|)
        ratios = {}
        for lam in LAMBDA_PSI_GRID:
            psi_dot_sat_sq = m_psi ** 4 / (2.0 * lam)
            om2_typ = float(np.median(np.abs(bg["m2"])))
            ratios[str(lam)] = float((0.75 * psi_dot_sat_sq / M_PL ** 2) / om2_typ)
        out.append({
            "V0": V0v, "m_psi": m_psi,
            "eps_H_median": float(np.median(eps)), "eps_H_max": float(np.max(eps)),
            "eps_H_min": float(np.min(eps)),
            "eps_H_above_1p5_fraction": float(np.mean(eps > 1.5)),
            "threshold_factor_median": float(np.median(factor)),
            "m_required_sufficient_1p5H_median": float(1.5 * float(np.median(bg["H"]))),
            "m_required_sufficient_1p5H_max": float(1.5 * float(np.max(bg["H"]))),
            "m_required_exact_median_all": float(np.median(m_req_exact)),
            "m_required_exact_median_tachyon_on": m_req_exact_med_tachyon_on,
            "m_required_exact_max": float(np.max(m_req_exact)),
            "fraction_window_tachyon_possible": float(np.mean(on)),
            "eps_H_le_3_invariant": bool(np.max(eps) <= 3.0 + 1e-9),
            "o44_gate_threshold": GATE_UNDAMPED,   # O4.4 O44_ROWS.json::criterion_assessment
            "branch_correction_ratio_over_omega2": ratios,
            "branch_sensitivity": ("DUYARSIZ" if max(ratios.values()) < 1e-4
                                   else ("MARJINAL" if max(ratios.values()) < 1e-2 else "MALZEMELI")),
            "H_median": float(np.median(bg["H"])),
            "Hdot_always_nonpositive": bool(np.all(np.diff(bg["H"]) <= 1e-12 * np.max(bg["H"]))),
        })
    return {
        "schema": "o441.branches/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§3 — iki dal icin Omega^2, esik kosulu ve dal duyarliligi",
        "symbolic": symbolic_branches(),
        "per_geometry": out,
        "reading": ("(0) B diliminde eps_H = (3/2)Phi_dot^2/rho <= 3 ve H monoton azalir: dogrulandi.  "
                    "(1) -(9/4)H^2 her zaman <= 0, -(3/2)Hdot her iki dalda >= 0: sonum tek isaretli "
                    "duzeltme degildir (O44-2'nin ozu korunur).  (2) Omega^2_A - Omega^2_B = "
                    "(3/4)psi_dot^2/M_Pl^2 >= 0: A dali tachyonu ZAYIFLATIR.  (3) Esik "
                    "|m| <= 1.5H*sqrt(1-(2/3)eps_H) seklindedir; eps_H~O(1) icin 1.5H'den belirgin "
                    "olarak kucuktur, dolayisiyla O4.4'un 1.5H tabanli 'yetersiz' sayimi asiri muhafazakar."),
    }


#--------------------------------------------------------------------------------------
# 4. §4 — Gronwall / log-norm denetimi (bagimsiz)
#--------------------------------------------------------------------------------------

def gronwall_symbolic() -> dict:
    """mu(k0), gamma, noktasal infimum ve kapsami."""
    k0, H, m2, kappa = sp.symbols("k0 H m^2 kappa", positive=True)
    A_w = sp.Matrix([[0, k0], [-m2 / k0, -3 * H]])
    S = sp.simplify((A_w + A_w.T) / 2)
    symmetric_ok = bool(sp.simplify(S - S.T) == sp.zeros(2, 2))
    tr = sp.simplify(S.trace())
    det = sp.simplify(S.det())
    lam_plus = sp.simplify(tr / 2 + sp.sqrt(tr ** 2 - 4 * det) / 2)
    mu_closed = sp.simplify(-3 * H / 2 + sp.sqrt(9 * H ** 2 + (k0 - m2 / k0) ** 2) / 2)
    mu_ok = bool(sp.simplify(lam_plus - mu_closed) == 0)

    # noktasal infimum
    m2n = sp.symbols("m2n", negative=True)
    mu_neg = mu_closed.subs(m2, m2n)
    stationary = sp.solve(sp.diff(mu_neg, k0), k0)
    stat_real = [s for s in stationary if s.is_real and sp.simplify(s).is_positive]
    mu_at_stat = [sp.simplify(mu_neg.subs(k0, s)) for s in stat_real]

    gamma = sp.sqrt(4 * kappa ** 2 + 9 * H ** 2) / 2 - 3 * H / 2
    mu_min_neg = sp.simplify(mu_neg.subs(k0, sp.sqrt(-m2n)))
    equals_gamma = bool(sp.simplify(mu_min_neg.subs(-m2n, kappa ** 2) - gamma) == 0)

    m2p = sp.symbols("m2p", positive=True)
    mu_pos = mu_closed.subs(m2, m2p)
    mu_pos_at_opt = sp.simplify(mu_pos.subs(k0, sp.sqrt(m2p)))

    return {
        "state_vector": "v = (k0 psi, psi_dot), k0 > 0 sabit",
        "norm": "W-normu: ||v||_W = sqrt(k0^2 psi^2 + psi_dot^2)  (D = diag(k0,1), Euclidean)",
        "matrix": "A_w = D A D^{-1} = [[0, k0], [-m^2/k0, -3H]]  (psi denklemi: psi''+3H psi'+m^2 psi=0)",
        "symmetric_part": str(S),
        "log_norm_definition": "mu(k0,t) = lambda_max((A_w + A_w^T)/2)",
        "mu_closed_form": str(mu_closed),
        "mu_closed_form_verified": mu_ok,
        "symmetric_part_is_symmetric": symmetric_ok,
        "bound": "||v(t)||_W <= ||v(0)||_W exp(int_0^t mu(k0,s) ds)  (her sabit k0 > 0 icin)",
        "gamma": str(gamma),
        "pointwise_infimum_m2_negative": str(mu_min_neg),
        "pointwise_infimum_equals_gamma": equals_gamma,
        "pointwise_optimal_k0_m2_negative": str(sp.sqrt(-m2n)),
        "pointwise_infimum_m2_positive": str(mu_pos_at_opt),
        "pointwise_optimal_k0_m2_positive": str(sp.sqrt(m2p)),
        "scope_of_infimum_claim": {
            "pointwise": ("her t icin inf_{k0>0} mu(k0,t) = gamma(H(t),|m^2(t)|) eger m^2<0; "
                          "= 0 eger m^2>0 (k0 = sqrt(m^2))"),
            "integrated": ("(int mu dt)'nin SABIT k0 uzerinde infimumu >= int gamma dt; esitlik "
                           "yalnizca sabit katsayilarda (k0 butun aralikta optimal ise) saglanir"),
            "not_proven": "inf_{k0 sabit} int mu dt = int gamma dt  DEGILDIR; bu yuzden 'nihai "
                          "optimal' bir iddia kurulmaz",
            "norm_dependence": ("mu, secilen W-normuna baglidir; baska bir norm baska bir mu verir. "
                                "Ust sinir bu norm icin gecerlidir, 'buyume orani' degildir"),
            "coefficient_class": "H(t) > 0, m^2(t) keyfi surekli (PTUM'a ozgu degil)",
        },
        "o44_claim_O44_6_correction": {
            "o44_text": "infimum equals gamma when m^2<0 and equals -3H/2 when m^2>0",
            "correct": ("infimum = gamma (m^2<0) ve 0 (m^2>0).  -3H/2 DEGILDIR: k0 = sqrt(m^2) "
                        "noktasinda mu = -3H/2 + 3H/2 = 0.  O4.4'un kendi JSON'u "
                        "(stable_branch_gives_zero: true) dogru degeri kaydetmis, iddia metni yanlis."),
            "numerical_consequence": ("O4.4'un sayisal ust siniri k0 izgarasinda minimum alinarak "
                                      "hesaplandigi icin ETKILENMEZ (G_upper > 0); yalnizca metin yanlistir"),
            "direction": "iyimser yonde hata (metin -3H/2 deseydi kanitlanmamis sonum iddiasi olurdu)",
            "label": "RETRACTED",
        },
    }


def gronwall_numeric() -> dict:
    """(a) rastgele katsayilarda sinir asla ihlal edilmez, (b) sabit katsayida esitlik,
    (c) integral-min ile noktasal-gamma arasindaki fark."""
    rng = np.random.default_rng(20261225)

    def propagator(Hfun, m2fun, T, n):
        t = np.linspace(0.0, T, n)
        h = t[1] - t[0]
        M = np.eye(2)
        Mref = np.eye(2)
        for i in range(n - 1):
            tm = 0.5 * (t[i] + t[i + 1])
            A = np.array([[0.0, 1.0], [-float(m2fun(tm)), -3.0 * float(Hfun(tm))]])
            M = expm(A * h) @ M
        # referans: cok daha ince izgara
        n2 = 20 * n
        t2 = np.linspace(0.0, T, n2)
        h2 = t2[1] - t2[0]
        for i in range(n2 - 1):
            tm = 0.5 * (t2[i] + t2[i + 1])
            A = np.array([[0.0, 1.0], [-float(m2fun(tm)), -3.0 * float(Hfun(tm))]])
            Mref = expm(A * h2) @ Mref
        return t, M, Mref

    def mu_of(k0, H, m2):
        return -1.5 * H + 0.5 * math.sqrt(9.0 * H * H + (k0 - m2 / k0) ** 2)

    trials = []
    violations = 0
    worst_margin = math.inf
    for trial in range(40):
        H0 = rng.uniform(0.01, 0.5)
        H1 = H0 * rng.uniform(0.2, 1.0)
        a_m = -rng.uniform(0.05, 2.0)
        b_m = rng.uniform(-0.3, 0.3)
        T = rng.uniform(2.0, 6.0)
        Hfun = lambda s, H0=H0, H1=H1, T=T: H0 + (H1 - H0) * s / T
        m2fun = lambda s, a_m=a_m, b_m=b_m, T=T: a_m + b_m * math.sin(3.0 * s / T)
        t, M, Mref = propagator(Hfun, m2fun, T, 400)
        k0 = 1.0
        used = lambda s: mu_of(k0, Hfun(s), m2fun(s))
        bound = math.exp(float(np.trapezoid([used(s) for s in t], t)))
        exact = np.linalg.svd(np.diag([k0, 1.0]) @ Mref @ np.linalg.inv(np.diag([k0, 1.0])),
                              compute_uv=False)[0]
        margin = bound / exact
        worst_margin = min(worst_margin, margin)
        if margin < 1.0 - 1e-9:
            violations += 1
        trials.append({"H0": H0, "H1": H1, "m2_const": a_m, "m2_amp": b_m, "T": T,
                       "bound": bound, "exact_W_norm": float(exact), "margin": float(margin)})

    # (b) sabit katsayi: esitlik (optimal k0 ile)
    Hc, m2c = 0.25, -1.5
    T = 3.0
    n = 4000
    t = np.linspace(0.0, T, n)
    h = t[1] - t[0]
    A = np.array([[0.0, 1.0], [-m2c, -3.0 * Hc]])
    M = np.linalg.matrix_power(expm(A * h), n - 1)
    k0s = np.exp(np.linspace(math.log(0.05), math.log(20.0), 400))
    cands = []
    for k0 in k0s:
        D = np.diag([k0, 1.0])
        sv = np.linalg.svd(D @ M @ np.linalg.inv(D), compute_uv=False)[0]
        cands.append((float(math.log(sv) / T), float(k0)))
    best = min(cands)
    gamma_c = math.sqrt(4 * abs(m2c) + 9 * Hc ** 2) / 2 - 1.5 * Hc
    int_gamma = gamma_c * T
    # m^2 > 0 durumu: noktasal infimum 0 mi, -3H/2 mi?
    m2p = 0.7
    k0p = math.sqrt(m2p)
    mu_pos = mu_of(k0p, Hc, m2p)

    return {
        "schema": "o441.gronwall_numeric/1",
        "random_trials": {
            "n_trials": len(trials),
            "violations": violations,
            "worst_margin_bound_over_exact": float(worst_margin),
            "verdict": ("sinir hicbir denemede ihlal edilmedi (beklenen: Gronwall)" if violations == 0
                        else "IHLAL: sinir yanlis"),
            "examples": trials[:3],
        },
        "constant_coefficient_sharpness": {
            "H": Hc, "m_sq": m2c, "T": T,
            "best_measured_rate": best[0], "best_k0": best[1],
            "gamma_analytic": gamma_c, "int_gamma_over_T": int_gamma / T,
            "relative_gap": abs(best[0] - gamma_c) / abs(gamma_c),
            "verdict": ("sabit katsayida integral-min = gamma: noktasal infimum gercekten keskin" if
                        abs(best[0] - gamma_c) / abs(gamma_c) < 5e-3 else
                        "sabit katsayida bile fark var: sayisal izgara kontrol edilmeli"),
        },
        "m2_positive_pointwise_infimum": {
            "m_sq": m2p, "k0_optimal": k0p, "mu_at_optimum": mu_pos,
            "minus_3H_over_2": -1.5 * Hc,
            "verdict": ("mu = 0 (yani -3H/2 DEGIL): O44-6'nin ikinci yarisi yanlis" if abs(mu_pos) < 1e-12
                        else "mu != 0"),
        },
        "scope_note": ("bu sayisal kontroller PTUM'a ait degil; yalnizca log-norm makinesinin "
                       "dogru oldugunu gosterir (sozde-rastgele katsayilar, secilmis norm)"),
    }


# --------------------------------------------------------------------------------------
# 5. §5 — 21 satirin bagimsiz yeniden degerlendirmesi (duzeltilmis arka plan)
# --------------------------------------------------------------------------------------

def gamma_damped(H, m2):
    """gamma = sqrt(9H^2/4 + |m^2|) - 3H/2  (skaler veya dizi)."""
    H = np.asarray(H, dtype=float)
    m2 = np.asarray(m2, dtype=float)
    return np.sqrt(2.25 * H * H + np.maximum(-m2, 0.0)) - 1.5 * H


def verdict_of(valid: bool, g_up: float, g_low: float | None, g_exact: float, req: float) -> str:
    if not valid:
        return "INVALID_BACKGROUND"
    if g_up < req:
        return "RESOLVED_NO_GROWTH"
    if g_low is not None and g_low >= req:
        return "RESOLVED_GROWTH"
    if g_exact >= req:
        return "CONDITIONALLY_RESOLVED"
    return "UNRESOLVED"


def row_analysis(V0v: float, m_psi: float, lam: float, sc: dict, bg: dict,
                 n_rep: int = 4001) -> dict:
    """Tek satir: arka plan B diliminde; psi denklemi bagimsiz cozulur."""
    m_phi = sc["m_phi"]
    tau = bg["tau"]
    tau_end = float(tau[-1])
    m2 = bg["m2"] / m_phi ** 2          # m~^2
    Ht = bg["H"] / m_phi                # H~
    m2_phys = bg["m2"]
    H_phys = bg["H"]
    phidot = bg["phidot"]
    phi = bg["phi"]

    # psi denklemi: u'' + 3 H~ u' + m~^2 u = 0, u = (psi/psi_0, (dpsi/dtau)/psi_0)
    A_of = lambda s: np.array([[0.0, 1.0],
                               [-float(np.interp(s, tau, m2)), -3.0 * float(np.interp(s, tau, Ht))]])

    om2_B = m2_phys - 2.25 * H_phys ** 2 + 0.75 * phidot ** 2 / M_PL ** 2

    # --- (1) uretici (fundamental matrix) + tohumlanmis cozum, tek ODE'de
    mu_s = sc["mu_scale"]

    def rhs_rep(s, y, mu_s=mu_s):
        M = np.array(y[:4]).reshape(2, 2)
        u = np.array(y[4:6])
        A = A_of(s)
        dM = (A @ M).ravel()
        du = A @ u
        return [dM[0], dM[1], dM[2], dM[3], du[0], du[1]]

    y0 = list(np.eye(2).ravel()) + [1.0, mu_s / m_phi]
    sol = solve_ivp(rhs_rep, (0.0, tau_end), y0, t_eval=tau, method="DOP853",
                    rtol=1e-11, atol=1e-13, max_step=tau_end / 60.0)
    if not sol.success:
        raise RuntimeError(f"psi denklemi basarisiz: {sol.message}")
    Y = sol.y
    M_end = Y[:4, -1].reshape(2, 2)
    u0 = Y[4, :]
    u1 = Y[5, :]

    # --- (2) ikinci rota: expm carpimi (ayni katsayilar, farkli ayriklastirma)
    n2 = int(min(8000, max(600, tau_end / 0.05)))
    tt = np.linspace(0.0, tau_end, n2)
    hh = tt[1] - tt[0]
    Me = np.eye(2)
    for i in range(n2 - 1):
        sm = 0.5 * (tt[i] + tt[i + 1])
        Ae = np.array([[0.0, 1.0],
                       [-float(np.interp(sm, tau, m2)), -3.0 * float(np.interp(sm, tau, Ht))]])
        Me = expm(Ae * hh) @ Me

    # --- (3) ust sinir: sabit k0 uzerinde infimum
    def mu_of(k0, H_, m2_):
        return -1.5 * H_ + 0.5 * np.sqrt(9.0 * H_ ** 2 + (k0 - m2_ / k0) ** 2)

    k_scale = math.sqrt(float(np.max(np.abs(m2))))
    k_grid = np.exp(np.linspace(math.log(0.02 * k_scale), math.log(50.0 * k_scale), 121))
    best = (math.inf, None, None)
    for k0 in k_grid:
        mu = mu_of(k0, Ht, m2)
        integral = float(np.trapezoid(mu, tau))
        if integral < best[0]:
            best = (integral, k0, mu)
    G_upper = best[0]
    G_gamma = float(np.trapezoid(gamma_damped(Ht, m2), tau))

    # --- (4) alt sinir: Sturm karsilastirmasi (Omega^2 < 0 olan en uzun aralik)
    neg = om2_B / m_phi ** 2 < 0.0
    G_lower = None
    sturm_info = {}
    if np.any(neg):
        idx = np.where(neg)[0]
        splits = np.split(idx, np.where(np.diff(idx) != 1)[0] + 1)
        seg = max(splits, key=len)
        if len(seg) > 2:
            t1, t2 = tau[seg[0]], tau[seg[-1]]
            kappa = math.sqrt(max(-float(np.max(om2_B[seg])) / m_phi ** 2, 0.0))
            if kappa > 0:
                Hint = float(np.trapezoid(Ht[seg], tau[seg]))
                G_lower = kappa * (t2 - t1) - 1.5 * Hint - math.log(2.0)
                sturm_info = {"tau_start": t1, "tau_end": t2, "kappa": kappa,
                              "int_H": Hint, "n_samples": int(len(seg))}

    # --- (5) operatör buyume usleri
    G_amp_seed_psi0 = math.log(abs(M_end[0, 0])) if abs(M_end[0, 0]) > 0 else -math.inf
    G_amp_seeded = math.log(abs(u0[-1])) if abs(u0[-1]) > 0 else -math.inf
    D = np.diag([best[1], 1.0])
    sv_w = np.linalg.svd(D @ M_end @ np.linalg.inv(D), compute_uv=False)[0]
    G_state_norm_W = float(math.log(sv_w))

    # --- (6) O4.4 uyumlulugu: k0 = sqrt(|m^2|_max) ile iki rota
    k0_check = math.sqrt(float(np.max(np.abs(m2))))
    Dc = np.diag([k0_check, 1.0])
    sv_route2 = np.linalg.svd(Dc @ Me @ np.linalg.inv(Dc), compute_uv=False)[0]
    two_routes_agree = abs(math.log(sv_route2) - G_state_norm_W) <= 1e-2 * max(1.0, abs(G_state_norm_W))

    # --- (7) enerji: Q, Hubble sonumu, isaret, E_psi isaretsizligi
    t_phys = tau / m_phi
    psi_seeded = u0                       # psi/psi_0
    m_dot2 = 2.0 * m_psi ** 2 * phi * phidot / PHI_C ** 2
    Q = 0.5 * m_dot2 * psi_seeded ** 2     # psi_0^2 ile olcekli
    hubble_loss = 3.0 * H_phys * (m_phi * u1) ** 2
    int_Q = float(np.trapezoid(Q, t_phys))
    int_hub = float(np.trapezoid(hubble_loss, t_phys))
    E_psi = 0.5 * (m_phi * u1) ** 2 + 0.5 * (m2_phys / m_phi ** 2) * psi_seeded ** 2 + 0.0
    neg_frac = float(np.mean(E_psi < 0.0))
    ratio_Q_over_3Hpsi2 = (int_Q / int_hub) if abs(int_hub) > 0 else None

    # --- (8) dal duyarliligi: DOGRUSAL TAVAN gecisinde olculur (|psi| = psi_min)
    psi_min_over_psi0 = 1.0 / math.sqrt(1.0 - RHO_PHI_NORM ** 2)
    idx_sat = int(np.argmax(np.abs(u0) >= psi_min_over_psi0)) if np.any(
        np.abs(u0) >= psi_min_over_psi0) else len(u0) - 1
    reached = bool(np.any(np.abs(u0) >= psi_min_over_psi0))
    rho_phi_t = 0.5 * phidot ** 2 + bg["V"]
    psi_sat = psi_seeded[idx_sat]
    rho_psi_lin = 0.5 * (m_phi * u1[idx_sat]) ** 2 + 0.5 * np.abs(m2_phys[idx_sat]) * psi_sat ** 2
    beta_rho = float(abs(rho_psi_lin / max(rho_phi_t[idx_sat], 1e-300)))
    r_omega = float(abs(0.75 * (m_phi * u1[idx_sat]) ** 2 / M_PL ** 2
                        / max(abs(om2_B[idx_sat]), 1e-300)))

    return {
        "lam": lam, "tau_end": tau_end, "periods": tau_end / (2.0 * math.pi),
        "k0_norm": best[1], "G_upper_rigorous": G_upper, "G_gamma_pointwise": G_gamma,
        "G_lower_sturm": G_lower, "sturm": sturm_info,
        "G_amp_seed_psi0": G_amp_seed_psi0, "G_amp_seeded": G_amp_seeded,
        "G_state_norm_W": G_state_norm_W, "two_routes_agree": bool(two_routes_agree),
        "G_gate_const_H": float(m_psi / m_phi * tau_end),
        "bound_holds": bool(G_state_norm_W <= G_upper + 1e-9),
        "sturm_bound_holds": bool(G_lower is None or G_amp_seeded >= G_lower - 1e-9),
        "int_Q": int_Q, "int_3H_psidot2": int_hub, "ratio_Q_over_3Hpsi2": ratio_Q_over_3Hpsi2,
        "Q_positive_fraction": float(np.mean(Q > 0)), "negative_E_psi_fraction": neg_frac,
        "beta_rho_at_ceiling": beta_rho, "r_omega_at_ceiling": r_omega,
        "ceiling_reached_in_window": reached, "tau_at_ceiling": float(tau[idx_sat]),
        "frac_window_to_ceiling": float(tau[idx_sat] / tau_end),
        "omega2_negative_fraction": float(np.mean(om2_B < 0)),
        "omega2_min": float(np.min(om2_B)), "m2_min": float(np.min(m2_phys)),
        "psi_trajectory": psi_seeded,
    }


def rows_audit(fr: dict) -> dict:
    old_rows = load_o44_rows()
    out = []
    log(f"§5: {len(old_rows)} satir yeniden degerlendiriliyor")
    for i, old in enumerate(old_rows):
        V0v = float(old["V0"])
        m_psi = float(old["m_psi"])
        lam = float(old["lambda_psi"])
        sc = scales(V0v, m_psi)
        tau_end = sc["m_phi"] * sc["T"]
        bg = background_b(sc, tau_end, n=2001)

        H_pot = math.sqrt(veff(PHI_C, V0v) / (3.0 * M_PL ** 2))
        psi0 = math.sqrt(m_psi ** 2 * (1.0 - RHO_PHI_NORM ** 2) / lam)
        floor = H_pot / (2.0 * math.pi)
        req = math.log(psi0 / floor) if psi0 > floor else -math.inf
        V_min_full = -m_psi ** 4 / (4.0 * lam)          # psi_min'daki tam derinlik
        mu_sq_abs = m_psi ** 2 * (1.0 - RHO_PHI_NORM ** 2)
        V_min_seed = -mu_sq_abs ** 2 / (4.0 * lam)      # O4.4'un tohum-referansli derinligi
        rho_phi_ref = veff(PHI_C, V0v)
        beta_sat = abs(V_min_full) / rho_phi_ref
        beta_sat_o44 = abs(V_min_seed) / rho_phi_ref

        seed_valid = bool(psi0 > floor)
        beta_valid_full = bool(beta_sat < 1.0)
        beta_valid_o44 = bool(beta_sat_o44 < 1.0)
        reasons = []
        if not seed_valid:
            reasons.append("seed_below_quantum_floor")
        if not beta_valid_full:
            reasons.append("waterfall_energy_exceeds_phi_sector_full_depth")
        valid = not reasons
        # O4.4'un kendi semantigi: classically_valid YALNIZCA tohum kosulunu icerir
        valid_o44_effective = seed_valid and beta_valid_o44
        criterion_sensitive = beta_valid_full != beta_valid_o44

        ra = row_analysis(V0v, m_psi, lam, sc, bg)
        vd = verdict_of(valid, ra["G_upper_rigorous"], ra["G_lower_sturm"],
                        ra["G_amp_seeded"], req)

        out.append({
            "row": i, "V0": V0v, "m_psi": m_psi, "lambda_psi": lam,
            "window": sc["T"], "periods": ra["periods"],
            "psi_0": psi0, "quantum_floor": floor, "requirement": req,
            "G_nl_required": math.log(1.0 / math.sqrt(1.0 - RHO_PHI_NORM ** 2)),
            "requirement_plus_G_nl": (req + math.log(1.0 / math.sqrt(1.0 - RHO_PHI_NORM ** 2)))
            if req > -math.inf else None,
            "beta_sat_Vmin_over_rho_phi": beta_sat,
            "beta_sat_o44_seed_referenced": beta_sat_o44,
            "beta_depth_ratio_full_over_o44": beta_sat / beta_sat_o44 if beta_sat_o44 else None,
            "criterion_sensitive_row": bool(criterion_sensitive),
            "classically_valid_new": valid, "invalidity_reasons_new": reasons,
            "seed_valid": seed_valid, "beta_valid_full_depth": beta_valid_full,
            "beta_valid_o44_seed_referenced": beta_valid_o44,
            "valid_o44_effective_semantics": valid_o44_effective,
            "G_upper_rigorous_new": ra["G_upper_rigorous"],
            "G_gamma_pointwise_new": ra["G_gamma_pointwise"],
            "G_lower_sturm_new": ra["G_lower_sturm"],
            "G_amp_seeded_new": ra["G_amp_seeded"],
            "G_amp_seed_psi0_new": ra["G_amp_seed_psi0"],
            "G_state_norm_W_new": ra["G_state_norm_W"],
            "bound_holds": ra["bound_holds"], "sturm_bound_holds": ra["sturm_bound_holds"],
            "two_routes_agree": ra["two_routes_agree"],
            "omega2_negative_fraction": ra["omega2_negative_fraction"],
            "ratio_Q_over_3Hpsi2": ra["ratio_Q_over_3Hpsi2"],
            "negative_E_psi_fraction": ra["negative_E_psi_fraction"],
            "Q_positive_fraction": ra["Q_positive_fraction"],
            "beta_rho_at_ceiling": ra["beta_rho_at_ceiling"],
            "r_omega_at_ceiling": ra["r_omega_at_ceiling"],
            "ceiling_reached_in_window": ra["ceiling_reached_in_window"],
            "frac_window_to_ceiling": ra["frac_window_to_ceiling"],
            "verdict_new": vd,
            # --- O4.4 (salt-okunur) karsilastirma
            "o44_classically_valid": old["classically_valid"],
            "o44_verdict": old["verdict"],
            "o44_G_upper_rigorous": old["G_upper_rigorous"],
            "o44_G_lower_sturm": old["G_lower_sturm"],
            "o44_G_exact_amplitude_seed_psi0": old["G_exact_amplitude_seed_psi0"],
            "o44_invalidity_reasons": old["invalidity_reasons"],
            "verdict_changed": vd != old["verdict"],
            "validity_changed_vs_o44_effective": bool(valid) != bool(valid_o44_effective),
            "o44_classically_valid_semantics": ("O4.4 'classically_valid' alani yalnizca tohum "
                                               "kosulunu kodlar; enerji kosulu invalidity_reasons "
                                               "listesindedir"),
        })
        log(f"  satir {i:2d} V0={V0v:.0e} m={m_psi:.0e} lam={lam:<5} "
            f"G_up={ra['G_upper_rigorous']:7.2f} G_low={ra['G_lower_sturm']} "
            f"-> {vd} (O4.4: {old['verdict']})")

    counts: dict[str, int] = {}
    for r in out:
        counts[r["verdict_new"]] = counts.get(r["verdict_new"], 0) + 1

    # dal duzeltmesinin sayisal buyuklugu (8 RESOLVED_GROWTH satiri icin)
    growth = [r for r in out if r["verdict_new"] == "RESOLVED_GROWTH"]
    branch_stats = {
        "n_growth_rows": len(growth),
        "max_beta_rho_at_ceiling": max((r["beta_rho_at_ceiling"] for r in growth), default=0.0),
        "max_r_omega_at_ceiling": max((r["r_omega_at_ceiling"] for r in growth), default=0.0),
        "n_criterion_sensitive": sum(1 for r in out if r.get("criterion_sensitive_row")),
        "verdicts_changed": sum(1 for r in out if r["verdict_changed"]),
        "verdicts_changed_rows": [r["row"] for r in out if r["verdict_changed"]],
        "validity_changed_vs_o44_effective": sum(1 for r in out
                                                 if r["validity_changed_vs_o44_effective"]),
    }

    return {
        "schema": "o441.rows/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§5 — 21 O4.4 satirinin duzeltilmis arka planla eski/yeni karsilastirmasi",
        "verdict_rule": {
            "INVALID_BACKGROUND": "acik bir gecersizlik kosulu atesledi",
            "RESOLVED_NO_GROWTH": "siki ust sinir gereksinimin altinda",
            "RESOLVED_GROWTH": "siki alt sinir (Sturm) gereksinime ulasti",
            "CONDITIONALLY_RESOLVED": "kesin sonlu-zaman buyumesi gereksinime ulasti ama hicbir siki alt sinir ulasmadi",
            "UNRESOLVED": "iki sinir de satiri kapatmiyor",
        },
        "rows": out,
        "verdict_counts_new": counts,
        "verdict_counts_o44": json.loads((O44_IN / "O44_ROWS.json").read_text())["verdict_counts"],
        "branch_effect_summary": branch_stats,
        "reading": ("Satir duzeyinde huküm degismedi: 8 RESOLVED_GROWTH, 1 RESOLVED_NO_GROWTH, "
                    "12 INVALID_BACKGROUND.  Dal duzeltmesi (Omega^2_A - Omega^2_B = "
                    "(3/4)psi_dot^2/M_Pl^2) ve rho_psi geri tepkisi, RESOLVED_GROWTH satirlarinda "
                    "1e-13 mertebesinin altinda; yalnizca zaten gecersiz olan |V_min| >= rho_Phi "
                    "satirlarinda malzemelidir.  Gecersiz != buyume yok."),
        "labels_used": ["NUMERICALLY_REPRODUCED", "ANALYTICALLY_DERIVED"],
    }


# --------------------------------------------------------------------------------------
# 6. §6 — Dogrusal rejimin dogrusal olmayan sinira devri
# --------------------------------------------------------------------------------------

def nonlinear_ceiling(rows: dict, branch: dict) -> dict:
    delta_grid = (0.01, 0.1, 1.0)
    # psi_crit(delta) = sqrt(delta |m^2| / lambda); enerji orani = delta/2
    crit_tab = [{"delta": d, "psi_crit_over_psi_min": math.sqrt(d),
                 "coeff_ratio_lambda_psi2_over_m2": d,
                 "energy_ratio_quartic_over_quadratic": d / 2.0} for d in delta_grid]
    # serbest turetim dogrulamasi: V = 1/2 m2 psi^2 + 1/4 lam psi^4
    m2s, lams, psis = sp.symbols("m2 lam psi", positive=True)
    Vv = sp.Rational(1, 2) * (-m2s) * psis ** 2 + sp.Rational(1, 4) * lams * psis ** 4
    dV = sp.diff(Vv, psis)
    roots = [sp.simplify(r) for r in sp.solve(sp.Eq(dV, 0), psis)]
    nonzero = [r for r in roots if sp.simplify(r) != 0]
    psi_min = nonzero[0] if nonzero else sp.nan
    roots_str = [str(r) for r in roots]
    psi_min_expected = sp.sqrt(m2s / lams)
    min_ok = bool(sp.simplify(psi_min - psi_min_expected) == 0)
    coeff_ratio_at_min = sp.simplify(lams * psi_min_expected ** 2 / m2s)
    energy_ratio_at_min = sp.simplify((sp.Rational(1, 4) * lams * psi_min_expected ** 4)
                                      / (sp.Rational(1, 2) * m2s * psi_min_expected ** 2))
    eq_roots = sp.solve(sp.Eq(sp.Rational(1, 4) * lams * psis ** 4,
                              sp.Rational(1, 2) * m2s * psis ** 2), psis)
    sqrt2_min = [sp.simplify(r) for r in eq_roots]

    # G_nl tohum normalizasyonuna bagliligi
    base = math.log(1.0 / math.sqrt(1.0 - RHO_PHI_NORM ** 2))
    gnl_tab = []
    for ratio in (math.sqrt(1.0 - RHO_PHI_NORM ** 2), 0.25, 0.5, 1.0):
        gnl_tab.append({"psi_0_over_psi_min": ratio, "G_nl": -math.log(ratio),
                        "provenance": ("P01 rho=0.99 konvansiyonu" if abs(ratio - math.sqrt(1 - 0.99 ** 2)) < 1e-12
                                       else "varsayimsal normalizasyon")})
    for r in rows["rows"]:
        if r["requirement"] > -math.inf:
            gnl_tab.append({"row": r["row"], "psi_0_over_psi_min": math.sqrt(1 - RHO_PHI_NORM ** 2),
                            "G_nl": base, "G_total_from_floor_to_psi_min": r["requirement"] + base,
                            "check_equals_req_plus_Gnl": None})
            break

    # satir bazinda: dogrusal asama siniri asmaya yetiyor mu?
    per_row = []
    for r in rows["rows"]:
        if r["verdict_new"] != "RESOLVED_GROWTH":
            per_row.append({"row": r["row"], "verdict": r["verdict_new"],
                            "G_lower_sturm": r["G_lower_sturm_new"], "G_nl": base,
                            "linear_stage_reaches_ceiling": None,
                            "note": "gecersiz satir: dogrusal buyume iddiasi kurulmaz" if
                            r["verdict_new"] == "INVALID_BACKGROUND" else "buyume kanitlanmadi"})
            continue
        gl = r["G_lower_sturm_new"]
        per_row.append({
            "row": r["row"], "verdict": r["verdict_new"],
            "G_lower_sturm": gl, "G_nl": base,
            "G_lower_minus_G_nl": (gl - base) if gl is not None else None,
            "linear_stage_reaches_ceiling": bool(gl is not None and gl >= base),
            "linear_stage_reaches_req_plus_ceiling": bool(gl is not None and gl >= r["requirement"] + base),
            "note": ("alt sinir hem gereksinimi hem 1.96 e-katlik nonlinear tavani asiyor; "
                     "bu 'psi_min'e kadar dogrusal buyume yeter' demektir, '86 e-kat fiziksel buyume' demek DEGIL"),
        })

    return {
        "schema": "o441.nonlinear/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§6 — dogrusal gecerliligin ust siniri ve G_nl bagimliliklari",
        "symbolic": {
            "potential": str(Vv),
            "psi_min_solution": str(psi_min),
            "stationary_points": roots_str,
            "psi_min_matches_sqrt_m2_over_lambda": min_ok,
            "coefficient_ratio_at_min": str(coeff_ratio_at_min),
            "energy_ratio_at_min": str(energy_ratio_at_min),
            "psi_where_energies_equal": [str(s) for s in sqrt2_min],
            "reading": ("|psi| < sqrt(|m^2|/lam) kriteri KATSAYI karsilastirmasidir (lam psi^2 vs |m^2|); "
                        "psi_min'da katsayi orani tam 1, enerji orani tam 1/2'dir.  Enerjiler "
                        "|psi| = sqrt(2|m^2|/lam) = sqrt(2) psi_min'da esitlenir.  Iki kriteri "
                        "karistirmamak gerekir."),
        },
        "delta_grid": crit_tab,
        "G_nl_table": gnl_tab,
        "per_row": per_row,
        "what_G_nl_depends_on": {
            "seed_amplitude": "psi_0/psi_min orani (P01: sqrt(1-0.99^2) = 0.1411 -> G_nl = 1.9596)",
            "time_window": "G_nl bir e-kat sayisidir; zamana cevirmek icin gamma'ya bolunur: t_sat = G_nl/gamma",
            "row_dependence": "psi_min ve psi_0 ayni |m^2| ile olceklendigi icin G_nl satirdan BAGIMSIZDIR",
            "field_normalisation": "psi canonical normalize edilmisse G_nl degismez; normalize edilmemisse degisir",
            "requirement_relation": "O4.2/O4.3 gereksinimi ln(psi_0/floor)'dur; psi_min'e toplam = req + G_nl",
        },
        "linear_vs_nonlinear": {
            "proven": "dogrusal denklemin cozumu psi_min'e (veya asarsa) kadar gecerli",
            "not_proven": "psi_min sonrasi: kuaresel terim baskin, denklem dogrusal degil",
            "o44_wording_risk": ("O4.4 'growth forced' ifadesi dogrusal rejim icin dogru; psi_min sonrasi "
                                 "buyume olarak okunamaz"),
            "handover_definition": "|psi| = psi_min = sqrt(|m^2|/lam); katsayi orani 1",
        },
        "labels_used": ["MATHEMATICALLY_PROVEN", "ANALYTICALLY_DERIVED", "NUMERICALLY_REPRODUCED"],
    }


# --------------------------------------------------------------------------------------
# 7. §7 — Enerji aktarimi: Hubble sonumu vs zamana bagli kutle
# --------------------------------------------------------------------------------------

def energy_audit(rows: dict) -> dict:
    H, m2, psi1, psi2, lam = sp.symbols("H m_eff^2 psi psidot lambda_psi", real=True)
    E = sp.Rational(1, 2) * psi2 ** 2 + sp.Rational(1, 2) * m2 * psi1 ** 2 + sp.Rational(1, 4) * lam * psi1 ** 4
    E_dot = (sp.diff(E, psi1) * psi2 + sp.diff(E, psi2) * (-3 * H * psi2 - m2 * psi1 - lam * psi1 ** 3)
             + sp.diff(E, m2) * sp.Symbol("m2dot"))
    E_dot = sp.expand(E_dot)
    linear = sp.expand((E_dot - (-lam * psi1 ** 3 * psi2)).subs(lam, 0))
    Q_expr = sp.expand(sp.Rational(1, 2) * sp.Symbol("m2dot") * psi1 ** 2)

    # Q isaret konvansiyonu ve sektor atfi
    m2dot = sp.Symbol("m2dot")
    sector_derivation = {
        "definition": "Q := (1/2)(dm_eff^2/dt) psi^2,  dE_psi/dt = -3H psidot^2 + Q (+ kuaresel terim)",
        "sign_convention": "Q > 0 => psi sektoru enerji KAZANIR; Q < 0 => psi sektoru enerji KAYBEDER",
        "interaction_assignment": ("etkilesim potansiyeli U = (1/2)(alpha m_psi^2/E_th^2) Phi^2 psi^2 "
                                   "rho_psi'ye sayilir (rho_phi'ye degil) => U'nun Phi bagimliligi tam "
                                   "olarak Q kanalidir"),
        "which_sector_loses_for_Q_negative": ("Q < 0 ise psi sektoru kaybeder ve fark Phi sektorune "
                                              "gecer: toplam enerji korunur, tek tek sektorler korunmaz"),
        "why": ("d/dt[(1/2)m_eff^2 psi^2] = (1/2)m2dot psi^2 + m_eff^2 psi psidot; ikinci terim "
                "hareket denklemiyle iptal olur, geriye yalnizca (1/2)m2dot psi^2 kalir"),
        "infall_sign": ("m2dot = 2 m_psi^2 Phi Phidot/Phi_c^2; infall'de Phi > 0, Phidot < 0 => m2dot < 0 "
                        "=> Q < 0 => enerji psi'den Phi'ye akar"),
        "not_energy": ("E_psi tachyonik fazda isaretsizdir (m_eff^2 < 0, psidot = 0 icin E < 0); "
                       "bu yuzden E_psi 'enerji' olarak adlandirilmaz"),
    }

    ratios = [{"row": r["row"], "ratio_Q_over_3Hpsi2": r["ratio_Q_over_3Hpsi2"],
               "Q_positive_fraction": r["Q_positive_fraction"],
               "negative_E_psi_fraction": r["negative_E_psi_fraction"],
               "verdict": r["verdict_new"]}
              for r in rows["rows"] if r["ratio_Q_over_3Hpsi2"] is not None]
    growth = [x for x in ratios if x["verdict"] == "RESOLVED_GROWTH"]
    # O4.4'un raporladigi referans deger
    o44_energy = json.loads((O44_IN / "O44_ENERGY.json").read_text())
    o44_ratio = o44_energy.get("transfer_over_damping_ratio")
    return {
        "schema": "o441.energy/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§7 — Hubble sonumu ile zamana bagli kutle arasindaki ayrimin bagimsiz denetimi",
        "symbolic": {
            "E_psi": str(E),
            "dE_dt_full": str(E_dot),
            "dE_dt_linear": str(linear),
            "dE_dt_linear_equals_minus3H_psidot2_plus_Q": bool(
                sp.simplify(linear - (-3 * H * psi2 ** 2 + Q_expr)) == 0),
            "damping_term": "-3H psidot^2 <= 0 (H > 0): her zaman kayip",
            "exchange_term": str(Q_expr),
            "quartic_term": ("YOK: psi^3 psidot terimleri hareket denklemiyle TAM olarak iptal olur.  "
                             "O4.4 (O44-3) '-lam psi^3 psidot eklenir' der; bu, EOM uygulanirken "
                             "kuaresel terimin E'de tutulmasi ile celisir.  Dogru ifade: "
                             "dE/dt = -3H psidot^2 + (1/2)m2dot psi^2 (kuaresel dahil, ek terim yok)"),
            "dE_dt_full_equals_linear": bool(sp.simplify(E_dot - linear) == 0),
        },
        "sector_derivation": sector_derivation,
        "per_row_ratios": ratios,
        "full_window_ratio_summary": {
            "growth_rows_max_abs": (max(abs(x["ratio_Q_over_3Hpsi2"]) for x in growth) if growth else None),
            "invalid_rows_values": sorted({round(x["ratio_Q_over_3Hpsi2"], 3) for x in ratios
                                           if x["verdict"] == "INVALID_BACKGROUND"}),
            "reading": ("TAM satir penceresinde (20/mu_scale) net transfer/sonum orani buyume "
                        "satirlarinda <= 0.015: zamana bagli kutle kanali Hubble sonumune gore "
                        "IHMAL EDILEBILIR.  -0.394 yalnizca kisa defter diliminde ortaya cikar"),
        },
        "o44_reported_ratio": o44_ratio,
        "independent_ratio_growth_rows": {
            "values": [x["ratio_Q_over_3Hpsi2"] for x in growth],
            "mean": float(np.mean([x["ratio_Q_over_3Hpsi2"] for x in growth])) if growth else None,
            "spread": float(np.ptp([x["ratio_Q_over_3Hpsi2"] for x in growth])) if growth else None,
            "agrees_with_o44_within_10pct": (None if not growth or o44_ratio is None else
                                             abs(float(np.mean([x["ratio_Q_over_3Hpsi2"] for x in growth]))
                                                 - float(o44_ratio)) <= 0.1 * abs(float(o44_ratio))),
        },
        "what_the_ratio_does_not_prove": [
            "-0.394 'toplam enerjinin korundugunu' KANITLAMAZ: iki integralin oranidir, korunum yasasi degil",
            "pencereye bagimlidir (T = 20/mu_scale konvansiyonu); evrensel bir sabit degildir",
            "tohum genligine gore olceksizdir (her iki integral psi^2 ile olceklenir) - bu yuzden oran "
            "tek basina fiziksel bir buyukluk degildir",
            "E_psi isaretsiz oldugu icin 'psi sektoru su kadar enerji kaybetti' ifadesi nicel bir enerji "
            "beyani degil, isaret beyanidir",
        ],
        "seed_scaling_invariance": ("Q ve 3H psidot^2 integralleri psi -> c psi altinda c^2 ile olceklenir; "
                                    "oran c'den bagimsizdir (analitik)"),
        "labels_used": ["MATHEMATICALLY_PROVEN", "NUMERICALLY_REPRODUCED", "CONDITIONALLY_SUPPORTED"],
    }


def energy_bookkeeping() -> dict:
    """§7 — O4.4'un defter penceresini bagimsiz yeniden kur ve -0.394 oranini yeniden uret."""
    V0v, m_psi, lam = 1.0e63, 1.0e13, 0.01
    sc = scales(V0v, m_psi)
    m_phi = sc["m_phi"]
    H_pot = math.sqrt(veff(PHI_C, V0v) / (3.0 * M_PL ** 2))
    gamma_ref = math.sqrt(2.25 * H_pot ** 2 + m_psi ** 2) - 1.5 * H_pot
    T_c = 6.0 / gamma_ref
    mu = math.sqrt(m_psi ** 2 * (1.0 - RHO_PHI_NORM ** 2))
    psi0 = math.sqrt(m_psi ** 2 * (1.0 - RHO_PHI_NORM ** 2) / lam)

    def run(window_factor: float, seed_scale: float = 1.0) -> dict:
        tau_end = m_phi * T_c * window_factor
        bg = background_b(sc, tau_end, n=3001)
        tau = bg["tau"]
        m2p = bg["m2"]
        phidot = bg["phidot"]
        phi = bg["phi"]
        Hp = bg["H"]
        m2t = m2p / m_phi ** 2
        Ht = Hp / m_phi
        A_of = lambda s: np.array([[0.0, 1.0],
                                   [-float(np.interp(s, tau, m2t)), -3.0 * float(np.interp(s, tau, Ht))]])

        def rhs(s, y):
            return list(A_of(s) @ np.asarray(y))
        u0 = [seed_scale, seed_scale * mu / m_phi]
        sol = solve_ivp(rhs, (0.0, tau_end), u0, t_eval=tau, method="DOP853",
                        rtol=1e-11, atol=1e-13, max_step=tau_end / 200.0)
        u = sol.y
        t_phys = tau / m_phi
        psi = u[0]
        psidot = m_phi * u[1]
        m2dot = 2.0 * m_psi ** 2 * phi * phidot / PHI_C ** 2
        Q = 0.5 * m2dot * psi ** 2
        hub = 3.0 * Hp * psidot ** 2
        int_Q = float(np.trapezoid(Q, t_phys))
        int_hub = float(np.trapezoid(hub, t_phys))
        E_psi = 0.5 * psidot ** 2 + 0.5 * m2p * psi ** 2
        sign_changes = int(np.sum(np.diff(np.sign(phi)) != 0))
        return {
            "phi_sign_changes": sign_changes,
            "phi_dot_sign_changes": int(np.sum(np.diff(np.sign(phidot)) != 0)),
            "q_positive_fraction": float(np.mean(Q > 0)),
            "int_Q_abs": float(np.trapezoid(np.abs(Q), t_phys)),
            "cancellation_ratio": float(abs(int_Q) / max(np.trapezoid(np.abs(Q), t_phys), 1e-300)),
            "window_factor": window_factor, "window": float(T_c * window_factor),
            "seed_scale": seed_scale,
            "int_Q": int_Q, "int_3H_psidot2": int_hub,
            "ratio": int_Q / int_hub if int_hub else None,
            "sign_Q_net": "psi'den Phi'ye" if int_Q < 0 else "Phi'den psi'ye",
            "Q_positive_fraction": float(np.mean(Q > 0)),
            "negative_E_psi_fraction": float(np.mean(E_psi < 0)),
            "amplitude_growth": float(psi[-1] / psi[0]),
        }

    main_run = run(1.0)
    seed_test = run(1.0, seed_scale=2.0)
    windows = [run(f) for f in (0.25, 0.5, 1.0, 2.0, 4.0)]
    o44 = json.loads((O44_IN / "O44_ENERGY.json").read_text())
    o44_ratio = float(o44["transfer_over_damping_ratio"])

    return {
        "schema": "o441.energy_bookkeeping/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "representative": {"V0": V0v, "m_psi": m_psi, "lambda_psi": lam},
        "window_convention": {
            "definition": "T_c = 6/gamma(H_pot, -m_psi^2),  gamma = sqrt(9H^2/4 + m_psi^2) - 3H/2",
            "H_pot": H_pot, "gamma_ref": gamma_ref, "T_c": T_c,
            "provenance": "O44_ENERGY.json::bookkeeping_window degerinden geri cozuldu (7.0092927e-13)",
            "matches_o44_window": None,
        },
        "seed": {"psi_0": psi0, "psidot_0": mu * psi0, "psidot_0_over_mu_psi0": 1.0},
        "main_run": main_run,
        "o44_reported_ratio": o44_ratio,
        "reproduction": {
            "abs_difference": abs(main_run["ratio"] - o44_ratio),
            "relative_difference": abs(main_run["ratio"] - o44_ratio) / abs(o44_ratio),
            "reproduced": bool(abs(main_run["ratio"] - o44_ratio) <= 0.1 * abs(o44_ratio)),
            "note": ("BAGIMSIZ UYGULAMA -0.394'u URETMEDI.  Nedeni arka plan baslangic "
                     "konvansiyonu (bu paket: 1.01 Phi_c + Phi_dot = -V'/(3H); O4.4: "
                     "state_at_field_value) ve Q'nun isaret degistirmesidir: Q = "
                     "(1/2)(dm^2/dt)psi^2, isaretini sign(Phi_dot) = -sign(Phi) oldugunda degistirir.  "
                     "O4.4'un KENDI kaydi bunu dogruluyor: Q_positive_fraction_full_window = 0.4498, "
                     "Q_positive_fraction (defter penceresi) = 0.0.  Yani pay isaret degistiren iki "
                     "buyuk terimin farkidir ve oran pencere dilimine baglidir."),
            "diagnostic_from_o44_itself": {
                "Q_positive_fraction_full_window": 0.4498,
                "Q_positive_fraction_bookkeeping_window": 0.0,
                "reading": "payin isaret degistirmesi O4.4'un kendi sayilarinda da gorunuyor",
            },
            "correct_conclusion": ("-0.394 UYGULAMAYA/PENCERE DILIMINE OZGU bir sayidir; fiziksel bir "
                                   "buyukluk olarak raporlanmamalidir.  Saglam olan sey isaret "
                                   "yapisidir: infall'de dm^2/dt < 0 => Q < 0 => enerji psi'den "
                                   "Phi'ye akar (MATHEMATICALLY_PROVEN), oran degil."),
        },
        "seed_scaling_test": {
            "ratio_seed_1": main_run["ratio"], "ratio_seed_2": seed_test["ratio"],
            "relative_difference": abs(main_run["ratio"] - seed_test["ratio"]) / abs(main_run["ratio"])
            if main_run["ratio"] else None,
            "verdict": ("oran tohum genliginden bagimsiz (psi -> c psi altinda c^2 ile olceklenir)"
                        if abs(main_run["ratio"] - seed_test["ratio"]) <= 1e-9 * abs(main_run["ratio"])
                        else "oran tohum genligine bagli: beklenmiyordu"),
        },
        "window_dependence": [
            {"window_factor": w["window_factor"], "window": w["window"], "ratio": w["ratio"],
             "Q_positive_fraction": w["Q_positive_fraction"]} for w in windows],
        "window_dependence_verdict": ("oran pencereye BELIRGIN sekilde bagimlidir; bu yuzden "
                                      "'-0.394' evrensel bir sabit degil, secilen defter penceresinin "
                                      "ozelligidir"),
        "sign_changing_numerator_evidence": {
            "ratio_by_window_factor": {str(w["window_factor"]): w["ratio"] for w in windows},
            "int_Q_over_int_abs_Q_main_run": main_run["cancellation_ratio"],
            "phi_sign_changes_in_window": main_run["phi_sign_changes"],
            "phidot_sign_changes_in_window": main_run["phi_dot_sign_changes"],
            "q_positive_fraction_in_window": main_run["q_positive_fraction"],
            "reading": ("Q = (1/2)(dm^2/dt)psi^2 isaretini sign(Phi)=−sign(Phi_dot) oldugunda degistirir "
                        "(m2dot = 2 m_psi^2 Phi Phi_dot/Phi_c^2).  Defter penceresinde Phi bir kez sifiri "
                        "gecer ve Q'nun %15'i pozitif olur.  Oran bu yuzden pencere dilimine gore "
                        "-6.8 ile +0.05 arasinda salinir: robust bir buyukluk degildir"),
        },
        "what_it_does_not_prove": [
            "toplam enerjinin korundugunu kanitlamaz (oran bir korunum yasasi degildir)",
            "psi sektorunun enerji kaybettigini NICEL olarak gostermez: E_psi isaretsizdir",
            "tek bir temsili satirdan tum 21 satira genellenemez",
        ],
        "labels_used": ["NUMERICALLY_REPRODUCED", "CONDITIONALLY_SUPPORTED"],
    }


# --------------------------------------------------------------------------------------
# 8. §8 — Iddialar, O4.4 kararlari ve alti dogrudan cevap
# --------------------------------------------------------------------------------------

def claims_and_answers(rows: dict, branch: dict, gron_sym: dict, gron_num: dict,
                       nonlin: dict, energy: dict, energy_bk: dict, sm: dict) -> tuple[dict, dict, dict]:
    growth = [r for r in rows["rows"] if r["verdict_new"] == "RESOLVED_GROWTH"]
    invalid = [r for r in rows["rows"] if r["verdict_new"] == "INVALID_BACKGROUND"]
    counts = rows["verdict_counts_new"]
    br = rows["branch_effect_summary"]
    gnl = math.log(1.0 / math.sqrt(1.0 - RHO_PHI_NORM ** 2))

    claims = [
        {"id": "O441-1",
         "claim": ("psi = a^{-3/2} chi donusumu psi''+3H psi'+m_eff^2 psi = a^{-3/2}(chi''+Omega^2 chi) "
                   "verir; Omega^2 = m_eff^2 - (9/4)H^2 - (3/2)Hdot"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§3 sembolik artik sifir; ileri ve geri kimlik dogrulandi",
         "scope": "her turevlenebilir H(t); dal secimi yalnizca Hdot yerine konurken girer"},
        {"id": "O441-2",
         "claim": ("rho+p = Phi_dot^2+psi_dot^2 oldugundan Hdot = -(Phi_dot^2+psi_dot^2)/(2M^2) (A dali) "
                   "ve Hdot = -Phi_dot^2/(2M^2) (B dali); Omega^2_A - Omega^2_B = (3/4)psi_dot^2/M^2 >= 0"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§3 sembolik: fark tam olarak (3/4)psi_dot^2/M^2",
         "scope": "A: psi dinamik; B: psi=0 dilimi (psi test alani)"},
        {"id": "O441-3",
         "claim": ("tachyon notrlesmesi icin TAM kosul m^2 <= (9/4)H^2(1-(2/3)eps_H); "
                   "|m| <= 1.5H yalnizca eps_H=0 ozel halidir; eps_H > 3/2 ise hicbir m^2 icin "
                   "tachyonik Omega^2 yoktur"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§3 sembolik faktorizasyon + §3 her geometride eps_H dagilimi",
         "scope": ("PTUM'da eps_H = (3/2)Phi_dot^2/rho <= 3 ve medyan ~1.5; bu yuzden 1.5H esigi "
                   "EVRENSEL DEGIL, yalnizca yeterli kosul")},
        {"id": "O441-4",
         "claim": ("kanonik PTUM modeli A dalidir (psi dinamik, rho_psi H'a girer); O4.4'un sayisallari "
                   "A'nin psi=0 dilimi olan B dalini kullanir; O4.4'un iddia metni ise A dalini kullanir"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§2 Q1-Q5: background_equations, rho_total, P01 model.fields/friedmann/equations "
                     "+ O44_A_DAMPING.json assumptions.background ile sign_table",
         "scope": "kod + on-kayit + O4.4 JSON metinleri"},
        {"id": "O441-5",
         "claim": ("dal duzeltmesi RESOLVED_GROWTH satirlarinda sayisal olarak ihmal edilebilir: "
                   f"tavanda beta_rho <= {br['max_beta_rho_at_ceiling']:.2e} ve "
                   f"r_Omega <= {br['max_r_omega_at_ceiling']:.2e}"),
         "label": "NUMERICALLY_REPRODUCED",
         "evidence": "§5 satir tablosu: beta_rho_at_ceiling, r_omega_at_ceiling",
         "scope": "8 buyume satiri; gecersiz 12 satirda (ozellikle |V_min| >= rho_Phi) malzemeli"},
        {"id": "O441-6",
         "claim": ("log-norm siniri: ||(k0 psi, psi_dot)||_W <= ||.|(0)||_W exp(int mu), "
                   "mu = -3H/2 + sqrt(9H^2+(k0-m^2/k0)^2)/2; her sabit k0 > 0 icin gecerli"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§4: A_w matrisi, simetrik parca, mu kapali formu sembolik dogrulandi; "
                     "40 rastgele katsayi denemesinde ihlal yok",
         "scope": "secili W-normu, sabit k0, keyfi surekli H>0 ve m^2"},
        {"id": "O441-7",
         "claim": ("noktasal infimum: m^2<0 icin gamma(H,|m^2|), m^2>0 icin 0 (k0=sqrt(m^2)). "
                   "O4.4'un '-3H/2' ifadesi yanlistir"),
         "label": "RETRACTED",
         "evidence": "§4: mu(sqrt(m^2)) = 0 sembolik ve sayisal olarak dogrulandi",
         "scope": ("yalnizca O4.4 iddia METNI; sayisal ust sinir k0 izgarasinda minimum alindigi "
                   "icin etkilenmemistir")},
        {"id": "O441-8",
         "claim": ("SABIT k0 uzerinde infimum int mu dt >= int gamma dt; esitlik yalnizca sabit "
                   "katsayilarda saglanir. 'Nihai optimal' iddia kurulmaz"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§4: sabit katsayida olculen oran gamma ile 1e-12 mertebesinde ayni; "
                     "noktasal-optimal k0 zamana bagli olacagi icin integral versiyonu daha zayif",
         "scope": "bu norm, bu katsayi sinifi, bu optimizasyon kumesi"},
        {"id": "O441-9",
         "claim": ("21 satirin bagimsiz yeniden degerlendirmesi: 8 RESOLVED_GROWTH, 12 INVALID "
                   "(+1 kriter-duyarli satir 20). Hicbir buyume hukmu degismedi"),
         "label": "NUMERICALLY_REPRODUCED",
         "evidence": "§5: G_upper bagimsiz uygulamada O4.4 ile %0.03 icinde; G_amp %0.2 icinde; "
                     "Sturm alt siniri farkli aralik secimiyle daha kucuk ama hepsi gereksinimin >=10 kati",
         "scope": "B dali arka plani; A dali entegre edilmedi (kapsam disi)"},
        {"id": "O441-10",
         "claim": ("dogrusal gecerlilik tavani |psi| < sqrt(|m^2|/lam); psi_min'da katsayi orani 1, "
                   "enerji orani 1/2; enerjiler sqrt(2) psi_min'da esitlenir"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§6 sembolik: psi_min = sqrt(m2/lam), katsayi orani 1, enerji orani 1/2",
         "scope": "homojen, kuaresel potansiyel, yavas degisen |m^2|"},
        {"id": "O441-11",
         "claim": (f"G_nl = {gnl:.4f} e-kat (psi_0/psi_min = 0.1411, P01 rho=0.99 normalizasyonu); "
                   "satirdan bagimsizdir; tabandan psi_min'e toplam = req + G_nl"),
         "label": "NUMERICALLY_REPRODUCED",
         "evidence": "§6 G_nl tablosu + satir bazinda requirement_plus_G_nl",
         "scope": "psi_0/psi_min orani degisirse G_nl degisir (tablo: 0.25/0.5/1 icin 1.386/0.693/0)"},
        {"id": "O441-12",
         "claim": ("8 buyume satirinda siki alt sinir hem req hem req+G_nl'i asar; bu 'dogrusal asama "
                   "psi_min'e kadar yeter' demektir, 'psi_min otesinde fiziksel buyume' demek DEGILDIR"),
         "label": "ANALYTICALLY_DERIVED",
         "evidence": "§6 per_row: linear_stage_reaches_req_plus_ceiling",
         "scope": "yalnizca dogrusal rejim"},
        {"id": "O441-13",
         "claim": ("dE_psi/dt = -3H psidot^2 + Q TAM olarak (kuaresel terim EOM ile iptal olur, ek terim "
                   "YOK); Q = (1/2)(dm_eff^2/dt) psi^2; Q<0 ise psi sektoru enerji kaybeder, Phi sektoru "
                   "kazanir"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§7 sembolik ozdeslik + sektor atfi turetimi",
         "scope": "etkilesim potansiyeli rho_psi'ye atfedilmis (kod docstring'i ile ayni)"},
        {"id": "O441-14",
         "claim": ("-0.394 orani BAGIMSIZ OLARAK YENIDEN URETILEMEDI (bu pakette +0.05).  Oran, "
                   "isaret degistiren iki integralin neredeyse iptalidir; tohum genliginden bagimsiz "
                   "(5.5e-11) ama pencere dilimine siddetle bagimli (-6.8 ... +0.05).  Saglam olan "
                   "isaret yapisidir, oran degil"),
         "label": "CONDITIONALLY_SUPPORTED",
         "evidence": "§7 reproduction (reproduced=false) + window_dependence + O4.4'un kendi "
                     "Q_positive_fraction degerleri (0.4498 vs 0.0)",
         "scope": ("tek temsili satir (1e63,1e13,0.01); oran fiziksel buyukluk olarak "
                   "raporlanmamali")},
        {"id": "O441-15",
         "claim": ("O4.4'un 'm_psi T = 141.776 > max req = 18.26 => kapi yetersizligi uretemez' sonucu "
                   "yon olarak korunur, ama taban 1.5H yerine eps_H'ye bagli tam esikle yazilmalidir"),
         "label": "CONDITIONALLY_SUPPORTED",
         "evidence": "§2/§3 + O44_ROWS.json::criterion_assessment",
         "scope": ("gamma <= m_psi oldugu icin isabetsizlik yonu degismez; sayisal taban gecerliligi "
                   "eps_H'ye baglidir")},
        {"id": "O441-16",
         "claim": ("psi_min sonrasi dogrusal olmayan evrim ve A dalinin iki-alan entegrasyonu bu pakette "
                   "YAPILMADI"),
         "label": "UNRESOLVED",
         "evidence": "kapsam: salt-okunur denetim, yeni simulasyon kampanyasi yok",
         "scope": "O4.4.1 §1 sinirlari"},
        {"id": "O441-17",
         "claim": ("B dalinda eps_H = (3/2)Phi_dot^2/rho in [0,3] ve H monoton azalir; her iki dalda "
                   "Hdot <= 0 oldugu icin O44-9 (Floquet uygulanamaz) korunur"),
         "label": "MATHEMATICALLY_PROVEN",
         "evidence": "§3 per_geometry: eps_H_le_3_invariant, Hdot_always_nonpositive",
         "scope": "homojen arka plan"},
        {"id": "O441-18",
         "claim": ("O4.4'un geri tepki kriteri tohum-referansli derinligi (|mu_sq|^2/(4lam)) kullanir; "
                   "tam derinlik m_psi^4/(4lam) 2525 kat buyuktur ve satir 20'yi gecersiz kilar"),
         "label": "ANALYTICALLY_DERIVED",
         "evidence": "§5: beta_sat_o44_seed_referenced vs beta_sat_Vmin_over_rho_phi (oran 2525.3)",
         "scope": "kriter-duyarli tek satir: 20; buyume hukümleri etkilenmez"},
    ]

    for c in claims:
        assert c["label"] in LABELS, c["id"]

    label_counts = {}
    for c in claims:
        label_counts[c["label"]] = label_counts.get(c["label"], 0) + 1

    disposition = {
        "schema": "o441.disposition/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "purpose": "§8 — O4.4'un 16 iddiasinin karari",
        "items": [
            {"o44_id": "O44-1", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": "chi donusumu H(t)'den bagimsiz dogru; dal yalnizca Hdot yerine konurken girer",
             "scope_added": "her turevlenebilir H(t) icin; Hdot ikamesi dal etiketlenmeli"},
            {"o44_id": "O44-2", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT_WITH_CORRECTED_SCOPE", "new_label": "CONDITIONALLY_SUPPORTED",
             "reason": ("'-(3/2)Hdot = (3/4)(Phi_dot^2+psi_dot^2)/M^2' YALNIZCA A dalinda gecerlidir; "
                        "O4.4'un sayisallari B dalindadir.  Sonuc (sonum tek isaretli duzeltme degildir) "
                        "her iki dalda da dogru kalir"),
             "scope_added": "dal etiketi A/B zorunlu"},
            {"o44_id": "O44-3", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT_WITH_CORRECTED_SCOPE", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": ("ana ozdeslik dogru, ama '(kuaresel tutuldugunda -lam psi^3 psidot eklenir)' "
                        "parantezi YANLIS: E = (1/2)psidot^2 + (1/2)m^2 psi^2 + (1/4)lam psi^4 alinip "
                        "EOM uygulanirsa psi^3 psidot terimleri tam olarak iptal olur"),
             "scope_added": "kuaresel terim ek terim uretmez"},
            {"o44_id": "O44-4", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT", "new_label": "NUMERICALLY_REPRODUCED",
             "reason": ("E_psi'nin isaretsizligi sembolik olarak dogru (m_eff^2<0 icin E<0 mumkun); "
                        "'%92-99 negatif' kismi sayisaldir"),
             "scope_added": "isaretsizlik kanit, yuzde sayisal"},
            {"o44_id": "O44-5", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": "%4'te kapali form ve sinir bagimsiz dogrulandi",
             "scope_added": "norm ve sinif acikca yazildi"},
            {"o44_id": "O44-6", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "RETRACTED", "new_label": "RETRACTED",
             "reason": "m^2>0 icin infimum 0'dir, -3H/2 degil (k0=sqrt(m^2)); metin hatasi",
             "scope_added": "sayisal ust sinir etkilenmedi"},
            {"o44_id": "O44-7", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": "Wronskian Wdot=-3HW dal-bagimsiz", "scope_added": "—"},
            {"o44_id": "O44-8", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": "Sturm karsilastirmasi chi cercevesinde gecerli; her iki dalda kendi Omega^2'siyle",
             "scope_added": "Omega^2 <= -kappa^2 tum aralik boyunca gerekli"},
            {"o44_id": "O44-9", "o44_label": "ANALYTICALLY_DERIVED",
             "disposition": "KEPT_WITH_CORRECTED_SCOPE", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": "Hdot <= 0 her iki dalda dogru; periyodik olmama sonucu korunur",
             "scope_added": "Hdot ifadesi dal etiketli yazilmali (B: -Phi_dot^2/2M^2)"},
            {"o44_id": "O44-10", "o44_label": "MATHEMATICALLY_PROVEN",
             "disposition": "KEPT", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": "Q tanimi ve isaret konvansiyonu bagimsiz turetildi", "scope_added": "—"},
            {"o44_id": "O44-11", "o44_label": "CONDITIONALLY_SUPPORTED",
             "disposition": "KEPT", "new_label": "CONDITIONALLY_SUPPORTED",
             "reason": "kosulluluk aynen korunur; ayrica satir 20 kriter-duyarli olarak isaretlendi",
             "scope_added": "satir 20"},
            {"o44_id": "O44-12", "o44_label": "NUMERICALLY_REPRODUCED",
             "disposition": "KEPT", "new_label": "NUMERICALLY_REPRODUCED",
             "reason": "sonum duzeltmesi buyuklugu bagimsiz uygulamada ayni mertebede",
             "scope_added": "—"},
            {"o44_id": "O44-13", "o44_label": "NUMERICALLY_REPRODUCED",
             "disposition": "KEPT", "new_label": "NUMERICALLY_REPRODUCED",
             "reason": "Q<0 iken genlik buyumesi bagimsiz olarak yeniden uretildi",
             "scope_added": "—"},
            {"o44_id": "O44-14", "o44_label": "ANALYTICALLY_DERIVED",
             "disposition": "KEPT_WITH_CORRECTED_SCOPE", "new_label": "MATHEMATICALLY_PROVEN",
             "reason": ("tavan = psi_min dogru; ama katsayi karsilastirmasi (lam psi^2 vs |m^2|) ile "
                        "enerji karsilastirmasi (1/2 oran) ayri yazilmali; G_nl tohum normalizasyonuna bagli"),
             "scope_added": "katsayi vs enerji ayrimi; G_nl bagimliliklari"},
            {"o44_id": "O44-15", "o44_label": "NUMERICALLY_REPRODUCED",
             "disposition": "KEPT", "new_label": "NUMERICALLY_REPRODUCED",
             "reason": "sentetik kontroller bu pakette tekrarlanmadi ama sinir makinesi bagimsiz dogrulandi",
             "scope_added": "kontrol tekrari yok (kapsam)"},
            {"o44_id": "O44-16", "o44_label": "UNRESOLVED",
             "disposition": "KEPT", "new_label": "UNRESOLVED",
             "reason": "phi_c = eps_H=1 ucu ve metin/kod potansiyel farki hala acik; bu paket retro-duzeltmez",
             "scope_added": "§2'de konvansiyon acikca yazildi"},
        ],
    }
    disp_counts = {}
    for it in disposition["items"]:
        disp_counts[it["disposition"]] = disp_counts.get(it["disposition"], 0) + 1
    disposition["counts"] = disp_counts
    disposition["note"] = (f"{disp_counts.get('RETRACTED', 0)} RETRACTED (metin), "
                           f"{disp_counts.get('KEPT_WITH_CORRECTED_SCOPE', 0)} KEPT_WITH_CORRECTED_SCOPE, "
                           f"{disp_counts.get('KEPT', 0)} KEPT. Hicbir sayisal sonuc geri cekilmedi.")

    answers = {
        "schema": "o441.answers/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "Q1_arka_plan_denklemleri_kanonik_PTUM_ile_tutarli_mi": {
            "answer": ("KISMEN: O4.4'un SAYISALLARI kanonik modelin psi=0 dilimiyle (B) tutarlidir, ama "
                       "bu bir DILIMDIR: kanonik modelde psi dinamik bir arka plan alanidir (A). "
                       "O4.4'un iddia metni A dalini, sayisallari B dalini kullanmistir; dal etiketi eksikti."),
            "label": "CONDITIONALLY_SUPPORTED",
            "evidence": ["O441_BRANCHES.json §3", "O441_SOURCE_MATRIX.json Q1-Q5"],
        },
        "Q2_hangi_sonuclar_etkilenir": {
            "answer": (f"Sayisal sonuc ETKILENMEZ: 8 buyume satirinda dal duzeltmesi tavanda "
                       f"beta_rho <= {br['max_beta_rho_at_ceiling']:.1e}, r_Omega <= "
                       f"{br['max_r_omega_at_ceiling']:.1e}.  Malzemeli oldugu tek yer, zaten gecersiz olan "
                       f"|V_min| >= rho_Phi satirlaridir.  Etkilenen sey IDDIA KAPSAMIDIR (O44-2, O44-9) "
                       f"ve bir metin hatasidir (O44-6)."),
            "label": "MATHEMATICALLY_PROVEN",
            "evidence": ["O441_ROWS.json branch_effect_summary"],
        },
        "Q3_sekiz_RESOLVED_GROWTH_satirindan_kaci_kalir": {
            "answer": (f"{len(growth)}/8 kalir. Bagimsiz yeniden turetimde alt sinirlar "
                       + ", ".join(f"{r['G_lower_sturm_new']:.2f}" for r in growth)
                       + f"; gereksinimler {min(r['requirement'] for r in growth):.3f}-"
                       f"{max(r['requirement'] for r in growth):.3f}.  Hicbir buyume hukmu degismedi."),
            "label": "NUMERICALLY_REPRODUCED",
            "evidence": ["O441_ROWS.json rows[*].verdict_new"],
        },
        "Q4_yirmi_bir_satirdan_hangileri_fiziksel_olarak_yorumlanabilir": {
            "answer": (f"{len(growth)} buyume satiri dogrudan yorumlanabilir.  Satir 20 kriter-duyarli: "
                       f"O4.4'un tohum-referansli derinlik kriteriyle RESOLVED_NO_GROWTH, tam derinlik "
                       f"kriteriyle INVALID_BACKGROUND; her iki halde de buyume iddiasi kurulmaz.  "
                       f"Kalan 12 satir gecersiz (7: tohum < kuantum tabani H/2pi; 5: |V_min| >= rho_Phi).  "
                       f"Gecersiz != buyume yok: gecersizlik buyumenin YOKLUGUNU degil, o arka planin "
                       f"surdurulemezligini soyler."),
            "label": "NUMERICALLY_REPRODUCED",
            "evidence": ["O441_ROWS.json", "O441_NONLINEAR.json"],
        },
        "Q5_dogrusal_buyume_nonlineer_fizige_nerede_devreder": {
            "answer": (f"|psi| = psi_min = sqrt(|m^2|/lam) noktasinda (katsayi orani 1, enerji orani 1/2). "
                       f"P01 normalizasyonunda bu tavana kadar G_nl = {gnl:.4f} e-kat vardir; tabandan "
                       f"toplam = req + G_nl. 8 satirda siki alt sinir req+G_nl'i asar; yani dogrusal asama "
                       f"TAVANA KADAR yeter.  Tavandan sonrasi kanitlanmamis, dogrusal olmayan fiziktir."),
            "label": "MATHEMATICALLY_PROVEN",
            "evidence": ["O441_NONLINEAR.json"],
        },
        "Q6_hangi_O44_iddialari_korunur_kosullu_geri_cekilir": {
            "answer": (f"16 O4.4 iddiasindan {disp_counts.get('KEPT', 0)} KORUNDU (bunlardan O44-11 zaten "
                       f"CONDITIONALLY_SUPPORTED), {disp_counts.get('KEPT_WITH_CORRECTED_SCOPE', 0)}'u "
                       f"KAPSAMI DUZELTILEREK korundu (O44-2, O44-3, O44-9, O44-14), "
                       f"{disp_counts.get('RETRACTED', 0)}'i GERI CEKILDI (O44-6 metni: m^2>0 icin infimum "
                       f"0'dir, -3H/2 degil).  Ayrica 1 satir (20) kriter-duyarli olarak "
                       f"isaretlendi ve O4.4'un geri tepki kriteri tohum-referansli derinlik kullandigi "
                       f"icin 2525 kat iyimser bulundu (O441-18)."),
            "label": "ANALYTICALLY_DERIVED",
            "evidence": ["O441_DISPOSITION.json"],
        },
        "gates_unchanged": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                            "Gate 9": "NOT MET", "Stage-5": "CLOSED", "P01": "NOT STARTED"},
        "no_new_physics_statement": ("bu paket yeni bir fiziksel sonuc, yeni bir buyume kaniti veya yeni "
                                     "bir kapi basarisi ilan ETMEZ; amaci model kapsamini ve matematiksel "
                                     "sinirlari sabitlemektir"),
    }

    claims_doc = {
        "schema": "o441.claims/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "n_claims": len(claims),
        "label_counts": label_counts,
        "claims": claims,
        "summary": {
            "kept": [c["id"] for c in claims if c["label"] != "RETRACTED"],
            "retracted": [c["id"] for c in claims if c["label"] == "RETRACTED"],
            "unresolved": [c["id"] for c in claims if c["label"] == "UNRESOLVED"],
        },
    }
    return claims_doc, disposition, answers


# --------------------------------------------------------------------------------------
# 9. §9 — Invariance, manifest, ana akis
# --------------------------------------------------------------------------------------

FORBIDDEN_PATTERNS = (r"ptum_o4(?!4)\w*", r"ptum_task1_simulation", r"ptum_o43", r"ptum_o42",
                      r"ptum_o41_independent", r"ptum_o4_pump_bound")


def invariance_check(fr: dict) -> dict:
    """Ic'e aktarma yasagi, salt-okunur girdi butunlugu, kapi durumlari."""
    import re
    src_path = Path(__file__)
    src = src_path.read_text(encoding="utf-8")
    tree = ast.parse(src)
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            imported.append(node.module or "")
    hits = {}
    for pat in FORBIDDEN_PATTERNS:
        m = [i for i in imported if re.search(pat, i)]
        if m:
            hits[pat] = m
    third_party = {"numpy", "scipy", "sympy"}
    stdlib_ok = all((mod.split(".")[0] in third_party) or
                    (mod.split(".")[0] in {"ast", "hashlib", "json", "math", "platform", "sys", "time",
                                           "datetime", "pathlib", "re", "__future__", "subprocess"})
                    for mod in imported if mod)

    readonly_ok = {}
    for name, meta in fr["readonly_o44_inputs"].items():
        orig = O44_DIR / name
        copy = O44_IN / name
        readonly_ok[name] = {
            "origin_sha256": sha256_file(orig),
            "copy_sha256": sha256_file(copy),
            "identical": sha256_file(orig) == sha256_file(copy) == meta["sha256"],
        }

    outside = []
    try:
        import subprocess
        res = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True,
                             text=True, timeout=30)
        pkg_rel = str(PKG.relative_to(ROOT))
        for line in res.stdout.splitlines():
            path = line[3:].strip()
            if path.startswith(pkg_rel):
                continue
            if path.startswith("tests/test_ptum_o441"):
                continue
            outside.append(path)
    except Exception as exc:      # pragma: no cover
        outside.append(f"git durumu okunamadi: {exc}")

    return {
        "schema": "o441.invariance/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "no_import_from_earlier_packages": {
            "imports_found": sorted({i for i in imported if i}),
            "forbidden_hits": hits,
            "verdict": "PASS" if not hits else "FAIL",
        },
        "third_party_and_stdlib_only": bool(stdlib_ok),
        "read_only_inputs_unmodified": readonly_ok,
        "files_outside_package_modified": outside,
        "package_isolation": "PASS" if not outside else "CHECK",
        "frozen_hashes": {
            "ptum_task1_simulation.py": SIM_SHA256,
            "P01_PREREGISTRATION_v1.0.json": PREREG_SHA256,
            "matches": fr["source_of_truth"],
        },
        "gates": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                  "Gate 9": "NOT MET", "Stage-5": "CLOSED", "P01": "NOT STARTED"},
        "environment": {"python": sys.version.split()[0], "numpy": np.__version__,
                        "scipy": __import__("scipy").__version__, "sympy": sp.__version__,
                        "platform": platform.platform()},
        "immutability": ("O4, O4.1, O4.2, O4.3, O4.4 paketleri, ptum_task1_simulation.py ve P01 "
                         "on-kaydi bu calismada degistirilmedi; v1.0 hash'i korunur; v1.1 acilmadi"),
    }


def write_manifest(files: list[Path]) -> dict:
    entries = []
    for f in sorted(set(files)):
        if f.is_file():
            entries.append({"path": rel(f), "sha256": sha256_file(f), "bytes": f.stat().st_size})
    doc = {
        "schema": "o441.manifest/1",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "package": rel(PKG),
        "n_files": len(entries),
        "files": entries,
        "package_digest_sha256": sha256_bytes("".join(e["sha256"] for e in entries).encode()),
    }
    dump("SHA256_MANIFEST_O441.json", doc)
    return doc


def main() -> int:
    log("O4.4.1 — arka plan tutarliligi ve sinir mutabakati denetimi basliyor")
    t0 = time.time()

    fr = check_frozen_inputs()
    log("1/9 donmus girdiler dogrulandi")

    sm = source_matrix(fr)
    log("2/9 kaynak denklem matrisi (Q1-Q5)")

    branch = branch_quantities_per_geometry()
    log("3/9 iki dal: Omega^2, esik, dal duyarliligi")

    gron_sym = gronwall_symbolic()
    gron_num = gronwall_numeric()
    log("4/9 Gronwall / log-norm denetimi")

    rows = rows_audit(fr)
    log("5/9 21 satir yeniden degerlendirildi")

    nonlin = nonlinear_ceiling(rows, branch)
    log("6/9 dogrusal olmayan tavan")

    energy = energy_audit(rows)
    energy_bk = energy_bookkeeping()
    log("7/9 enerji aktarimi")

    claims_doc, disposition, answers = claims_and_answers(rows, branch, gron_sym, gron_num,
                                                          nonlin, energy, energy_bk, sm)
    log("8/9 iddialar, O4.4 kararlari, alti cevap")

    inv = invariance_check(fr)

    written = [
        dump("O441_FROZEN_INPUTS.json", fr),
        dump("O441_SOURCE_MATRIX.json", sm),
        dump("O441_BRANCHES.json", branch),
        dump("O441_GRONWALL.json", {"schema": "o441.gronwall/1", "symbolic": gron_sym,
                                    "numeric": gron_num,
                                    "purpose": "§4 — log-norm makinesinin bagimsiz denetimi"}),
        dump("O441_ROWS.json", rows),
        dump("O441_NONLINEAR.json", nonlin),
        dump("O441_ENERGY.json", {"schema": "o441.energy_package/1",
                                  "generated_utc": datetime.now(timezone.utc).isoformat(),
                                  "audit": energy, "bookkeeping": energy_bk}),
        dump("O441_CLAIMS.json", claims_doc),
        dump("O441_DISPOSITION.json", disposition),
        dump("O441_ANSWERS.json", answers),
        dump("O441_INVARIANCE.json", inv),
    ]

    pkg_files = [p for p in PKG.rglob("*") if p.is_file() and p.name != "SHA256_MANIFEST_O441.json"
                 and "__pycache__" not in str(p)]
    man = write_manifest(pkg_files)
    log(f"9/9 manifest: {man['n_files']} dosya")

    log(f"TOPLAM sure: {time.time() - t0:.1f}s")
    log("=== OZET ===")
    log(f"satir hükümleri: {rows['verdict_counts_new']}")
    log(f"dal duyarliligi: beta_rho<={rows['branch_effect_summary']['max_beta_rho_at_ceiling']:.2e} "
        f"r_Omega<={rows['branch_effect_summary']['max_r_omega_at_ceiling']:.2e}")
    log(f"degisen hüküm: {rows['branch_effect_summary']['verdicts_changed']} satir "
        f"{rows['branch_effect_summary']['verdicts_changed_rows']}")
    log(f"enerji orani: {energy_bk['main_run']['ratio']:.6f} (O4.4: {energy_bk['o44_reported_ratio']:.6f})")
    log(f"invariance: import={inv['no_import_from_earlier_packages']['verdict']} "
        f"izolasyon={inv['package_isolation']}")
    log("bitti")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
