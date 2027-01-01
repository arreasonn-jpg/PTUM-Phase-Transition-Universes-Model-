#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O4.6 — Kanonik psi-tohumu kabul edilebilirligi ve uretim mekanizmasi denetimi.

Bu modul YENI FIZIK URETMEZ ve HICBIR ODE COZMEZ. Yaptigi is:

  * `main.tex` icindeki kanonik eylem, potansiyel, hareket denklemleri ve kapsam
    beyanlarini satir numarasiyla cikarir ve iddia edilen satirlarda gercekten
    bulunduklarini dogrular (kaynak haritasi),
  * bu denklemlerin psi paritesini (tek/cift) metin duzeyinde denetler; "psi = 0"
    noktasinda sifir olmayan bir kaynak terimi olup olmadigini gosterir,
  * psi uretim mekanizmalarini bes etiketten biriyle siniflandirir,
  * O4.5'in birincil/kontrol kol ayrimini salt-okunur olarak yeniden dogrular,
  * S1 onkosulu icin tek bir karar uretir ve sonraki arastirma sorusunu tanimlar.

Bagimliliklar: yalnizca Python standart kutuphanesi (numpy/scipy YOK).
Yeniden uretim:  python3 validation/v2.7.11_o46_psi_seed_admissibility/code/ptum_o46_admissibility.py
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import pathlib
import re
import subprocess
import sys

# --------------------------------------------------------------------------- yollar

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.11_o46_psi_seed_admissibility"
TEX = ROOT / "main.tex"
O45 = ROOT / "validation/v2.7.10_o45_scientific_closure"
P01 = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
SIM = ROOT / "ptum_task1_simulation.py"

SCHEMA = "ptum.o46/v1.0"
MANIFEST_NAME = "O46_SHA256_MANIFEST.txt"

# ------------------------------------------------------------------------- sabitler

# Donmus kaynak kimlikleri (O4.5'te dogrulanan degerler; burada yalnizca sabitlenir)
O45_COMMIT = "909f72e0e2fc7f1cdade7c190acbfe9fdf13e9ed"
O45_COMMIT_SHORT = "909f72e"
O45_PARENT = "a47c49994781ee868eb7697846d84582649a95d9"
A443_COMMIT = "a47c49994781ee868eb7697846d84582649a95d9"
TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"
SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"

# O4.5 paketinin manifest girdi sayisi (salt-okunur dogrulama icin)
O45_MANIFEST_ENTRIES = 34

GATE_STATUS = {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
STAGE_5 = "CLOSED"
P01_STATUS = "NOT STARTED"
PR_STATE = {"#36": "OPEN", "#37": "DRAFT"}

# Karar etiketleri (O4.5 ile ayni alti etiket)
LABELS = {
    "MP": "MATHEMATICALLY_PROVEN",
    "NR": "NUMERICALLY_REPRODUCED",
    "AD": "ANALYTICALLY_DERIVED",
    "CS": "CONDITIONALLY_SUPPORTED",
    "UNRESOLVED": "UNRESOLVED",
    "RETRACTED": "RETRACTED",
}
LABEL_NAMES = tuple(LABELS.values())

# Mekanizma etiketleri (bu paketin ana siniflandirmasi)
MECH_LABELS = (
    "PRESENT_IN_CANONICAL_MODEL",
    "MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED",
    "REQUIRES_MODEL_EXTENSION",
    "NOT_A_SOURCE_MECHANISM",
    "UNRESOLVED",
)
MECH_ROLES = ("SOURCE", "AMPLIFIER", "NONE", "BOTH")

# Kol kapsamlari
ARM_SCOPES = ("PRIMARY", "CONTROL", "BOTH", "DENKLEM_DUZEYI")

# S1 onkosul kararlari
S1_VERDICTS = ("READY", "CONDITIONAL", "NOT_ADMISSIBLE_IN_CURRENT_MODEL")

# O4.5 kontrol kolu (salt-okunur; O45_ARMS.json'dan dogrulanir)
CONTROL_PSI_OVER_PSI_MIN = 0.14106735979665894
CONTROL_R_Q = 0.006184314892897948


# ------------------------------------------------------------------------- yardimci

def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def write_json(name: str, payload: dict) -> pathlib.Path:
    payload.setdefault("schema", SCHEMA)
    payload.setdefault("generated_utc", now())
    p = PKG / name
    p.write_text(json.dumps(payload, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(f"  yazildi: {name} ({p.stat().st_size} B)")
    return p


def read_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def tex_lines() -> list[str]:
    return TEX.read_text(encoding="utf-8").splitlines()


def anchor_line(lines: list[str], needle: str) -> int:
    """Capa alt-dizisini iceren TEK satirin 1-tabanli numarasini dondurur.

    Regex kullanilmaz: kaynak metin LaTeX backslash'leriyle dolu oldugundan
    duz alt-dizi aramasi hem okunabilir hem de kacis hatasina kapalidir.
    """
    hits = [i + 1 for i, ln in enumerate(lines) if needle in ln]
    if len(hits) != 1:
        raise RuntimeError(f"capa {len(hits)} kez bulundu (1 bekleniyordu): {needle!r} -> {hits[:5]}")
    return hits[0]


def git(*args: str) -> str:
    try:
        out = subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True, timeout=120)
    except (OSError, subprocess.SubprocessError) as exc:  # pragma: no cover
        return f"__GIT_ERROR__:{exc}"
    if out.returncode != 0:
        return "__GIT_ERROR__:" + (out.stderr or "").strip()
    return out.stdout


# ------------------------------------------------------------------- §2 kaynak haritasi

# (id, kind, capa alt-dizisi, geriye satir, ileri satir, zorunlu tokenlar, terim denetimi)
# Capa desenleri REGEX DEGIL, duz alt-dizi olarak aranir (main.tex'te tek kez bulunmalidir).
SOURCE_SPECS = [
    ("O46-S01", "action", r"S = \int d^4x", 1, 0,
     [r"S = \int d^4x", r"\mathcal{L}_{\rm PTUM}^{(0)}"], None),
    ("O46-S02", "action_decomposition", r"\mathcal{L}_{\rm PTUM}^{(0)} = \mathcal{L}_{\rm fuel}", 2, 2,
     [r"\mathcal{L}_{\rm PTUM}^{(0)}", r"\mathcal{L}_{\rm fuel}", r"\mathcal{L}_{\rm activation}"], None),
    ("O46-S03", "euler_lagrange_general", r"\partial_\nu\phi\right) - \frac{\partial V}", 1, 0,
     [r"\partial_\nu\phi", r"\frac{\partial V}{\partial\phi}"], None),
    ("O46-S04", "lagrangian_activation", r"\label{eq:lact}", 4, 0,
     [r"\mathcal{L}_{\rm activation}", r"\partial_\mu\psi\partial_\nu\psi", r"\lambda_\psi", r"\psi^4"], None),
    ("O46-S05", "effective_mass", r"=m_\psi^2\!\left(", 1, 0,
     [r"m_{\rm eff}^2(\Phi)", r"\frac{\alpha\Phi^2}{E_{\rm th}^2}"], None),
    ("O46-S06", "eom_Phi_homogeneous", r"\label{eq:frw1}", 4, 0,
     [r"\ddot\Phi", r"\frac{\alpha m_\psi^2}{E_{\rm th}^2}\Phi\psi^2"], "phi_even_in_psi"),
    ("O46-S07", "eom_psi_homogeneous", r"\label{eq:frw2}", 4, 0,
     [r"\ddot\psi", r"3H\dot\psi", r"m_\psi^2", r"\lambda_\psi\psi^3"], "psi_odd"),
    ("O46-S08", "potential_activation", r"\label{eq:V_double_well_corrected}", 4, 0,
     [r"V_{\rm act}(\psi)", r"m_{\rm eff}^2\psi^2", r"\lambda_\psi"], None),
    ("O46-S09", "eom_psi_double_well", r"\label{eq:psi_eom_full}", 2, 0,
     [r"\ddot\psi", r"3H\dot\psi", r"-\mu^2\psi", r"\lambda_\psi\psi^3"], "psi_odd"),
    ("O46-S10", "tachyonic_band", "instability is restricted to physical momenta", 1, 2,
     [r"k/a<\mu", "tachyonic amplification of fluctuations"], None),
    ("O46-S11", "zero_field_exact_solution", "zero-field solution remains an exact classical solution", 2, 2,
     [r"\bar\psi=0", "exact classical solution", "Fourier fluctuations"], None),
    ("O46-S12", "mode_equation", r"\label{eq:waterfall_mode_eom}", 7, 0,
     [r"\delta\ddot\psi_k", r"\frac{k^2}{a^2}", r"m_{\rm eff}^2(\Phi(t))"], None),
    ("O46-S13", "canonical_frequency", r"\label{eq:waterfall_canonical_frequency}", 4, 0,
     ["X_k", r"\Omega_k^2", r"\frac{k^2}{a^2}+m_{\rm eff}^2"], None),
    ("O46-S14", "wkb_vacuum", r"\label{eq:waterfall_wkb_initial}", 10, 0,
     [r"\frac{1}{\sqrt{2\Omega_{k,i}}}", "WKB", r"\dot X_k(t_i)"], None),
    ("O46-S15", "wronskian", r"\label{eq:waterfall_wronskian}", 1, 0,
     [r"X_k\dot X_k^*", "=i"], None),
    ("O46-S16", "Z2_symmetry", r"symmetry \(\psi\to-\psi\)", 2, 0,
     [r"\mathbb{Z}_2", r"\psi\to-\psi"], None),
    ("O46-S17", "Z2_breaking_operator", "explicitly broken when any", 2, 4,
     [r"C_f\ne0", "dimension-five"], None),
    ("O46-S18", "explicit_bias", r"=\frac{2\mu_{\rm eff}^3}", 9, 0,
     [r"V_{\rm bias}=-\epsilon_{\rm bias}\psi", r"\epsilon_{\rm crit}", r"\lambda_\psi\psi^3"], None),
    ("O46-S19", "thermal_fermion_condensate", r"\label{eq:ptum_thermal_fermion_condensate}", 10, 0,
     [r"\Delta_T\langle\bar f f\rangle", r"e^{E_f(x)}"], None),
    ("O46-S20", "thermal_linear_source", r"\Delta V_T(\psi)", 3, 3,
     [r"\Delta V_T(\psi)", r"y_{\psi f}^{\rm eff}", r"\Delta_T\langle\bar f f\rangle\,\psi"], None),
    ("O46-S21", "thermal_bias_not_prediction", "not a prediction of the PTUM bias", 2, 0,
     ["not a prediction of the PTUM bias"], None),
    ("O46-S22", "quantum_fluctuation_scope", "calculate the growth of its quantum fluctuations", 2, 0,
     ["omits $\\psi$", "backreaction"], None),
    ("O46-S23", "lattice_psi_eom", r"\label{eq:ptum_lattice_psi}", 3, 0,
     [r"-\frac{\nabla^2\psi}{a^2}", r"m_{\rm eff}^2(\Phi)\psi", r"\lambda_\psi\psi^3"], "psi_odd"),
    ("O46-S24", "lattice_Phi_eom", r"\label{eq:ptum_lattice_phi}", 3, 0,
     [r"\ddot\Phi", r"\langle\psi^2\rangle_V"], "phi_even_in_psi"),
    ("O46-S25", "bare_wkb_samples", "dependence and is not a physical quantum prediction", 9, 0,
     ["bare first-order adiabatic-WKB", "quantum commutators", "No vacuum subtraction"], None),
    ("O46-S26", "quantum_vacuum_seeded_false", r"quantum\_vacuum\_seeded=false", 3, 2,
     [r"quantum\_vacuum\_seeded=false", "classical invariant controls"], None),
    ("O46-S27", "no_quantum_backreaction_scope", "No quantum mode backreaction", 2, 0,
     ["No quantum mode backreaction", "nonlinear rescattering"], None),
    ("O46-S28", "manual_seed_control", "manually seeded classical control", 2, 3,
     ["narrow manually seeded classical control", "not evidence for a quantum-seeded attractor"], None),
]

SPAN_NOTE = {
    "action": "kanonik eylemin tanimi",
    "action_decomposition": "L_PTUM^(0) sektor ayrisimi",
    "euler_lagrange_general": "genel Euler-Lagrange denklemi",
    "lagrangian_activation": "aktivasyon sektoru Lagranjiyeni",
    "effective_mass": "Phi-bagimli etkin kutle karesi",
    "eom_Phi_homogeneous": "homojen Phi denklemi (capraz terim dahil)",
    "eom_psi_homogeneous": "homojen psi denklemi",
    "potential_activation": "aktivasyon potansiyeli (cift kuyu)",
    "eom_psi_double_well": "homojen psi denklemi (mu cinsinden)",
    "tachyonic_band": "tachyonic bant ve buyume orani",
    "zero_field_exact_solution": "psi=0'in tam klasik cozum oldugu beyani",
    "mode_equation": "lineer perturbasyon modu denklemi (gradyan dahil)",
    "canonical_frequency": "kanonik degisken ve frekans",
    "wkb_vacuum": "birinci mertebe WKB vakum baslangic kosulu",
    "wronskian": "kanonik Wronskian",
    "Z2_symmetry": "psi -> -psi simetrisi",
    "Z2_breaking_operator": "Z2'yi acikca kiran boyut-5 operator",
    "explicit_bias": "acik lineer bias parametrelendirmesi",
    "thermal_fermion_condensate": "termal fermiyon kondensati (kosullu)",
    "thermal_linear_source": "termal lineer psi terimi (kosullu)",
    "thermal_bias_not_prediction": "termal bias'in tahmin olmadigi beyani",
    "quantum_fluctuation_scope": "kuantum dalgalanma kapsam disi beyani",
    "lattice_psi_eom": "uzaysal (lattice) psi denklemi",
    "lattice_Phi_eom": "lattice Phi denklemi (psi^2 geri tepmesi)",
    "bare_wkb_samples": "lattice baslaticisinin kapsam beyani",
    "quantum_vacuum_seeded_false": "artifact bayragi: vakum tohumlamasi yok",
    "no_quantum_backreaction_scope": "kuantum mod geri tepmesi kapsam disi",
    "manual_seed_control": "elle tohumlanmis kontrol satirlari",
}


def _clean_math(lines: list[str]) -> str:
    keep = []
    for ln in lines:
        s = ln.strip()
        if s.startswith(("\\begin{", "\\end{", "\\label", "&", "\\\\")) or s in ("", "\\["):
            continue
        keep.append(s)
    txt = " ".join(keep)
    txt = txt.replace("&=0", "").replace("=0.", "").replace("=0,", "").replace("=0", "")
    return txt.strip().strip(",").strip()


def split_terms(text: str) -> list[str]:
    """Ust duzeydeki toplama/cikarma isaretlerinden boler ( {}, (), [] korunur)."""
    terms, buf = [], []
    depth = 0
    for ch in text:
        if ch in "{([":
            depth += 1
        elif ch in "})]":
            depth -= 1
        if ch in "+-" and depth == 0 and buf:
            terms.append("".join(buf))
            buf = [ch] if ch == "-" else []
            continue
        if ch in "+-" and depth == 0 and not buf:
            continue
        buf.append(ch)
    if buf:
        terms.append("".join(buf))
    return [t.strip() for t in terms if t.strip() not in ("", "+", "-")]


FIELD_RX = re.compile(r"\\psi(?![_A-Za-z])")


COEF_TOKENS = (r"m_{\rm eff}^2", r"m_\psi^2", r"m_\psi", r"\lambda_\psi",
               r"\psi_{\rm min}", r"\psi_{\rm init}", r"\psi_0")


def strip_coefficients(term: str) -> str:
    """m_psi, lambda_psi, psi_0 gibi KATSAYI sembollerini temizler."""
    for c in COEF_TOKENS:
        term = term.replace(c, "")
    return term


def field_exponents(term: str) -> list[int]:
    """Term icindeki psi ALANININ kuvvetlerini dondurur (m_psi gibi katsayilar dislanir)."""
    exps = []
    stripped = strip_coefficients(term)
    for m in FIELD_RX.finditer(stripped):
        tail = stripped[m.end():m.end() + 2]
        if tail.startswith("^") and len(tail) == 2 and tail[1].isdigit():
            exps.append(int(tail[1]))
        elif tail.startswith("^") and tail[1:2] == "{":
            exps.append(1)
        else:
            exps.append(1)
    return exps


def term_audit(text: str) -> dict:
    terms = split_terms(text)
    rows, source_terms, odd_terms, even_terms = [], [], [], []
    for t in terms:
        exps = field_exponents(t)
        if not exps:
            parity = "none"
            source_terms.append(t)
        elif all(e % 2 == 1 for e in exps):
            parity = "odd"
            odd_terms.append(t)
        elif all(e % 2 == 0 for e in exps):
            parity = "even"
            even_terms.append(t)
        else:
            parity = "mixed"
        rows.append({"term": t, "field_exponents": exps, "parity": parity})
    has_odd = bool(odd_terms)
    has_even = bool(even_terms)
    return {
        "n_terms": len(terms),
        "terms": rows,
        "terms_with_field": [r["term"] for r in rows if r["field_exponents"]],
        "n_terms_with_field": len(rows) - len(source_terms),
        "n_terms_without_field": len(source_terms),
        "terms_without_field": source_terms,
        "all_psi_terms_odd": has_odd and not has_even,
        "all_psi_terms_even": has_even and not has_odd,
        "has_mixed_parity_term": any(r["parity"] == "mixed" for r in rows),
        "vanishes_at_psi_zero": all(r["field_exponents"] for r in rows if r["parity"] != "none")
        if rows else False,
    }


def audit_pass(audit: dict, expected: str) -> bool:
    if expected == "psi_odd":
        # psi denklemi: her terim psi icermeli (psi-bagimsiz kaynak YOK) ve hepsi tek kuvvet olmali
        return bool(audit["all_psi_terms_odd"]) and audit["n_terms_without_field"] == 0
    if expected == "phi_even_in_psi":
        # Phi denklemi: psi-bagimli terimler cift kuvvet olmali (psi=0'da kaynak sifir)
        return audit["n_terms_with_field"] == 0 or bool(audit["all_psi_terms_even"])
    return True


def source_map() -> dict:
    lines = tex_lines()
    entries, missing = [], []
    for sid, kind, pattern, back, fwd, tokens, audit in SOURCE_SPECS:
        line = anchor_line(lines, pattern)
        start = max(1, line - back)
        stop = min(len(lines), line + fwd)
        span = lines[start - 1:stop]
        text = "\n".join(span)
        ok = all(tok in text for tok in tokens)
        if not ok:
            missing.append({"id": sid, "anchor_line": line,
                            "missing_tokens": [t for t in tokens if t not in text]})
        entry = {
            "id": sid,
            "kind": kind,
            "file": "main.tex",
            "line": line,
            "span": [start, stop],
            "span_note": SPAN_NOTE.get(kind, kind),
            "text": text,
            "required_tokens": tokens,
            "tokens_ok": ok,
        }
        if audit:
            body = _clean_math(span)
            entry["math_body"] = body
            entry["term_audit"] = term_audit(body)
            entry["term_audit"]["expected"] = audit
            entry["term_audit"]["pass"] = audit_pass(entry["term_audit"], audit)
        entries.append(entry)
    by_kind = {e["kind"]: e for e in entries}
    return {
        "purpose": "kanonik kaynak denklemlerinin satir numarali haritasi (dogrulanmis capalar)",
        "tex_file": "main.tex",
        "tex_sha256": sha256_file(TEX),
        "tex_lines": len(lines),
        "n_entries": len(entries),
        "entries": entries,
        "missing_tokens": missing,
        "all_tokens_ok": not missing,
        "equation_kinds_present": sorted(by_kind),
        "key_lines": {k: by_kind[k]["line"] for k in sorted(by_kind)},
        "note": ("Her giris, capa deseninin main.tex icinde TEK kez bulundugunu ve zorunlu "
                 "tokenlarin iddia edilen satir araliginda gectigini calisma aninda dogrular."),
    }


# ------------------------------------------------- §3 psi=0 degismez altuzayi (cebir)

def parity_probe() -> dict:
    """Denklem yapisinin (ODE cozmeden) parite denetimi.

    f(psi; m2, lam) = m2*psi + lam*psi^3  (homojen psi denkleminin potansiyel kismi)
    g(psi) = -(k^2/a^2)*psi              (gradyan terimi)
    S_Phi(psi) = 0.5*dm2dPhi*psi^2       (Phi denklemindeki geri tepme kaynagi)
    """
    m2_values = (-1.0, -0.25, 0.7)
    lam = 0.1
    psi_grid = (0.0, 1e-18, -1e-18, 0.3, -0.3, 1.7, -1.7, 5.0, -5.0)
    scale = max(abs(m2 * p + lam * p ** 3) for m2 in m2_values for p in psi_grid)
    max_asym = 0.0
    f_at_zero = []
    for m2 in m2_values:
        f_at_zero.append(abs(m2 * 0.0 + lam * 0.0 ** 3))
        for p in psi_grid:
            lhs = m2 * (-p) + lam * (-p) ** 3
            rhs = -(m2 * p + lam * p ** 3)
            max_asym = max(max_asym, abs(lhs - rhs))
    k, a = 3.0, 2.0
    grad_at_zero = abs(-(k ** 2 / a ** 2) * 0.0)
    dm2dphi, phi = 2.0, 1.0
    src_at_zero = abs(0.5 * dm2dphi * 0.0 ** 2)
    cross_at_zero = abs((phi * 0.0 ** 2))
    return {
        "purpose": "psi denkleminin ve geri tepme kaynaginin psi-paritesi (ODE cozumu DEGIL)",
        "definition": {
            "f_psi": "m_eff^2(Phi)*psi + lambda_psi*psi^3",
            "gradient_term": "-k^2/a^2 * psi",
            "phi_backreaction_source": "0.5*d(m_eff^2)/dPhi * psi^2",
            "phi_cross_term": "alpha*m_psi^2/E_th^2 * Phi * psi^2",
        },
        "psi_samples": list(psi_grid),
        "m2_samples": list(m2_values),
        "lambda_psi": lam,
        "max_asymmetry_residual": max_asym,
        "max_asymmetry_relative": max_asym / scale if scale else 0.0,
        "all_psi_terms_odd": max_asym == 0.0,
        "f_at_psi_zero": f_at_zero,
        "f_at_psi_zero_max": max(f_at_zero),
        "gradient_at_psi_zero": grad_at_zero,
        "phi_source_at_psi_zero": src_at_zero,
        "phi_cross_at_psi_zero": cross_at_zero,
        "all_zero_residuals_exact": max(f_at_zero) == 0.0 and grad_at_zero == 0.0
        and src_at_zero == 0.0 and cross_at_zero == 0.0,
        "invariant_subspace_argument": [
            "Homojen denklemde butun terimler psi'nin TEK kuvvetlerini icerir: f(-psi) = -f(psi).",
            "psi = psi_dot = 0 konuldugunda psi_ddot = -(3H*0) - 0 - 0 = 0; tum ust turevler de sifirdir.",
            "Katsayilar (m_eff^2(Phi(t)), H(t)) sonlu ve Lipschitz ise Picard-Lindeloef teklik teoremi psi(t) == 0 verir.",
            "Uzaysal denklemde -grad^2(0) = 0 ve Phi kaynagi <psi^2>_V = 0 oldugundan sonuc uzaysal dinamige de tasinir.",
            "Phi denklemindeki butun psi-bagimli terimler psi^2 (cift) oldugundan psi == 0'da kaynak sifirdir.",
        ],
        "is_special_solution_only": False,
        "verdict": "psi = 0, tam klasik alan dinamiginde KAYNAKSIZ bir DEGISMEZ ALTUZAYDIR",
        "scope_note": ("Bu bir cebirsel/parite sonucudur; ODE cozumu, parametre taramasi veya "
                       "fiziksel simulasyon yapilmamistir."),
    }


# --------------------------------------------------- §4 mekanizma siniflandirmasi

def mechanisms() -> dict:
    m = [
        {
            "id": "A1",
            "presence": "IN_MODEL",
            "presence_note": "denklem yapisi: psi-bagimsiz terim yok",
            "group": "A. Klasik homojen kaynak",
            "name": "Homojen psi denkleminde psi=0'da sifir olmayan kaynak",
            "label": "NOT_A_SOURCE_MECHANISM",
            "role": "NONE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S07", "O46-S09", "parity_probe"],
            "finding": ("Homojen psi denkleminin butun terimleri psi-tek: ddot psi, 3H dot psi, "
                        "m_eff^2 psi, lambda_psi psi^3. psi=0'da her terim sifirdir; psi-bagimsiz "
                        "bir toplama terimi (kaynak) YOKTUR."),
            "limitations": "Denklem metni ve katsayilarin sonlulugu varsayilir.",
        },
        {
            "id": "A2",
            "presence": "IN_MODEL",
            "presence_note": "capraz etkilesim psi^2 ile cift",
            "group": "A. Klasik homojen kaynak",
            "name": "Phi dinamigi tek basina psi=0 cozumunu terk ettirebilir mi?",
            "label": "NOT_A_SOURCE_MECHANISM",
            "role": "NONE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S05", "O46-S06", "O46-S07"],
            "finding": ("Capraz etkilesim -(alpha m_psi^2/E_th^2) Phi^2 psi^2 ve capraz terim "
                        "alpha m_psi^2/E_th^2 Phi psi^2 psi'de CUFTUR; psi=0'da turev ve kaynak "
                        "sifirdir. Phi'nin serbest evrimi psi=0'i kirmaz; yalnizca m_eff^2(Phi(t)) "
                        "katsayisini degistirir."),
            "limitations": "Bant ici/outside ayrimi icin bkz. S10; katsayinin isareti sinyal uretmez.",
        },
        {
            "id": "A3",
            "presence": "IN_MODEL",
            "presence_note": "teklik argumani gecerli",
            "group": "A. Klasik homojen kaynak",
            "name": "psi = psi_dot = 0 baslangicindan klasik deterministik evrim psi != 0 uretebilir mi?",
            "label": "NOT_A_SOURCE_MECHANISM",
            "role": "NONE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S07", "O46-S09", "parity_probe"],
            "finding": ("Hayir. psi=0 tam cozumdur ve Picard-Lindeloef tekligi nedeniyle ayni "
                        "baslangic verisinden baska cozum yoktur; psi(t) == 0."),
            "limitations": "Teklik, katsayilarin sonlu/Lipschitz olmasina baglidir (FRW'de H(t) sonlu).",
        },
        {
            "id": "B1",
            "presence": "IN_MODEL",
            "presence_note": "gradyan terimi psi'de lineer",
            "group": "B. Klasik uzaysal perturbasyonlar",
            "name": "Uzaysal gradyanlar psi=0 arka planinda bagimsiz kaynak olusturur mu?",
            "label": "NOT_A_SOURCE_MECHANISM",
            "role": "NONE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S23", "O46-S24", "parity_probe"],
            "finding": ("-grad^2 psi terimi psi'de lineerdir; psi == 0 icin sifirdir. Lattice "
                        "denkleminde psi'yi sifirdan cikaran psi-bagimsiz bir terim yoktur; "
                        "Phi kaynagi <psi^2>_V de psi == 0'da sifirdir."),
            "limitations": "Yalnizca yazili klasik kesim (truncation) icin gecerlidir.",
        },
        {
            "id": "B2",
            "presence": "IN_MODEL",
            "presence_note": "tachyonic bant yazili; yumsaltec rolunde",
            "group": "B. Klasik uzaysal perturbasyonlar",
            "name": "Sifir baslangicli perturbasyonlar kaynak olmadan gelisebilir mi?",
            "label": "NOT_A_SOURCE_MECHANISM",
            "role": "AMPLIFIER",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S10", "O46-S12", "O46-S13"],
            "finding": ("Tachyonic kararsizlik (k/a < mu) VERILI bir perturbasyonun genligini "
                        "buyutur; sifir perturbasyonu sifirdan cikarmaz. Kararsizlik bir "
                        "YUMSALTEC (amplifier), kaynak degildir."),
            "limitations": "Buyume orani sqrt(mu^2 - k^2/a^2) yaklasik ifadedir (H << mu).",
        },
        {
            "id": "C1",
            "presence": "NOT_IN_MODEL",
            "presence_note": "vakum durumu yalnizca lineer mod duzeyinde tanimli",
            "group": "C. Kuantum vakum dalgalanmalari",
            "name": "<psi> = 0 ile <psi^2> = 0 ifadelerinin ayrilmasi",
            "label": "MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED",
            "role": "NONE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S14", "O46-S15", "parity_probe"],
            "finding": ("Vakum durumunda <psi> = 0 iken <psi^2> = integral |u_k|^2 dk / (2 pi)^3 "
                        "genel olarak SIFIR DEGILDIR. Birinci nicelik klasik homojen alan "
                        "beklentisidir; ikincisi iki-nokta fonksiyonudur. Ikisi ozdes degildir."),
            "limitations": "<psi^2> renormalize edilmeden sonlu degildir.",
        },
        {
            "id": "C2",
            "presence": "NOT_IN_MODEL",
            "presence_note": "klasiklestirme haritasi yok",
            "group": "C. Kuantum vakum dalgalanmalari",
            "name": "Vakum varyansi klasik homojen tohum ile ozdes mi?",
            "label": "MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED",
            "role": "NONE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S14", "O46-S25", "O46-S26"],
            "finding": ("HAYIR. Varyans bir istatistiksel genisliktir; homojen bir klasik alan "
                        "degeri degildir. Esitleme icin ayri bir ortalama-alan/klasiklestirme "
                        "varsayimi gerekir; model bunu tanimlamaz."),
            "limitations": "Kuantum-klasik gecis recetesi modelde yok.",
        },
        {
            "id": "C3",
            "presence": "PARTIAL_IN_MODEL",
            "presence_note": "WKB vakum var; renormalizasyon ve geri tepme yok",
            "group": "C. Kuantum vakum dalgalanmalari",
            "name": "Kuantum modlarin buyumesi icin gerekli durum/renormalizasyon bilgileri",
            "label": "MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED",
            "role": "AMPLIFIER",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S14", "O46-S15", "O46-S25", "O46-S27"],
            "finding": ("Lineer duzeyde bir vakum secimi (birinci mertebe WKB, Wronskian = i) "
                        "yazilmistir; ancak <psi^2>'nin renormalizasyonu, vakum cikarmasi, "
                        "counterterm'ler ve geri tepme dahil edilmemistir. Lattice baslaticisi "
                        "kendi beyaniyla 'bare WKB Gaussian' ornekleri uretir ve 'fiziksel "
                        "kuantum tahmini' degildir."),
            "limitations": "Model kendi icinde bu adimlari kapsam disi birakir.",
        },
        {
            "id": "C4",
            "presence": "NOT_IN_MODEL",
            "presence_note": "gerekli formalizm yazili degil",
            "group": "C. Kuantum vakum dalgalanmalari",
            "name": "Varyanstan klasik alan beklentisine / etkin geri tepmeye gecis formalizmi",
            "label": "UNRESOLVED",
            "role": "SOURCE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S22", "O46-S25", "O46-S27"],
            "finding": ("Gerekli formalizm (stokastik enflasyon / Kadanoff-Baym / in-in ortalama "
                        "alan) ve klasik etkin tohum tanimi modelde YOKTUR. Bu, sonraki arastirma "
                        "sorusunun cekirdegidir."),
            "limitations": "Bu paket bu formalizmi kurmaz (yeni fizik yasagi).",
        },
        {
            "id": "D1",
            "presence": "CONDITIONAL_IN_EFT",
            "presence_note": "boyut-5 operator EFT'de yazili; bias degeri yok",
            "group": "D. Acik simetri kirilmasi / dis kaynak",
            "name": "Potansiyelde psi -> -psi simetrisini kiran terim",
            "label": "MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED",
            "role": "SOURCE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S16", "O46-S17", "O46-S18"],
            "finding": ("Skaler kesimde Z2 tamdir; boyut-5 fermiyon-Higgs operatoru (C_f != 0) "
                        "Z2'yi acikca kirar ve V_bias = -eps_bias psi lineer terimini mumkun kilar. "
                        "Ancak renormalize vakum bias'i, isareti ve buyuklugu BELIRTILMEMISTIR; "
                        "|eps_bias| < eps_crit yalnizca bir ust sinirdir."),
            "limitations": "Operator, kirmis faz Higgs VEV'i ve SM alanlari gerektirir; ayrica "
                           "duyuru zamani (discharge) olceginde gecerli oldugu gosterilmemistir.",
        },
        {
            "id": "D2",
            "presence": "NOT_IN_MODEL",
            "presence_note": "kanonik Lagranjiyende boyle bir terim yok",
            "group": "D. Acik simetri kirilmasi / dis kaynak",
            "name": "Eylemde lineer psi kaynagi veya Phi'ye bagli bagimsiz kaynak terimi",
            "label": "REQUIRES_MODEL_EXTENSION",
            "role": "SOURCE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S02", "O46-S04", "O46-S07"],
            "finding": ("Kanonik L_PTUM^(0) icinde lineer psi terimi veya psi-bagimsiz kaynak "
                        "YOKTUR. Boyle bir terim eklemek modelin dogrulanmasi degil, YENI MODEL "
                        "UZANTISIDIR."),
            "limitations": "Uzanti eklenirse yeni on-kayit ve yeni dogrulama gerekir.",
        },
        {
            "id": "E1",
            "presence": "CONDITIONAL_IN_EFT",
            "presence_note": "kosullu tek-ilmek tahmini var; tahmin degil",
            "group": "E. Isil, stokastik ve cevresel kaynaklar",
            "name": "Termal fermiyon kondensati kaynakli lineer terim",
            "label": "MATHEMATICALLY_ALLOWED_BUT_NOT_SPECIFIED",
            "role": "SOURCE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S19", "O46-S20", "O46-S21"],
            "finding": ("Delta V_T(psi) sup Sum_f y^eff Delta_T<fbar f> psi kosullu bir tek-ilmek "
                        "ideal-gaz tahminidir; kirmis elektrozayif faz, dengede fermiyon banyosu ve "
                        "sabit Higgs VEV'i gerektirir. Kaynak metin bunun 'PTUM bias veya duvar "
                        "omrunun tahmini OLMADIGINI' acikca soyler."),
            "limitations": "Gauge/QCD duzeltmeleri, termal kutleler, kimyasal potansiyel ve "
                           "dengesizlik dislanmistir.",
        },
        {
            "id": "E2",
            "presence": "NOT_IN_MODEL",
            "presence_note": "gurultu/banyo terimi yok",
            "group": "E. Isil, stokastik ve cevresel kaynaklar",
            "name": "Stokastik gurultu / dissipasyon / parcacik banyosu terimi",
            "label": "REQUIRES_MODEL_EXTENSION",
            "role": "SOURCE",
            "arm_scope": "DENKLEM_DUZEYI",
            "evidence": ["O46-S02", "O46-S04", "O46-S27"],
            "finding": ("Kanonik eylemde Langevin/stokastik terim, hafiza cekirdegi veya cevresel "
                        "banyo YOKTUR. Boyle bir terim eklemek model uzantisidir."),
            "limitations": "Bu paket boyle bir terim eklemez.",
        },
    ]
    counts = {lab: sum(1 for x in m if x["label"] == lab) for lab in MECH_LABELS}
    return {
        "purpose": "psi uretim mekanizmalarinin bes etiketle siniflandirilmasi",
        "labels": list(MECH_LABELS),
        "n_mechanisms": len(m),
        "counts": counts,
        "mechanisms": m,
        "aggregate": {
            "label_meaning": "etiket, mekanizmanin KAYNAK rolunu siniflandirir; 'presence' alani mekanizmanin nerede yasadigini soyler",
            "present_in_canonical_model": sum(1 for x in m if x["presence"] == "IN_MODEL"),
            "present_in_canonical_model_as_source": sum(
                1 for x in m if x["presence"] == "IN_MODEL" and x["role"] in ("SOURCE", "BOTH")),
            "present_in_canonical_model_as_amplifier": [x["id"] for x in m if x["presence"] == "IN_MODEL" and x["role"] == "AMPLIFIER"],
            "instability_present_in_model": any(x["id"] == "B2" and x["presence"] == "IN_MODEL" for x in m),
            "conditional_in_eft": [x["id"] for x in m if x["presence"] == "CONDITIONAL_IN_EFT"],
            "not_in_model": [x["id"] for x in m if x["presence"] == "NOT_IN_MODEL"],
            "amplifiers_only": [x["id"] for x in m if x["role"] == "AMPLIFIER"],
            "extension_routes": [x["id"] for x in m if x["label"] == "REQUIRES_MODEL_EXTENSION"],
            "verdict": ("Kanonik modelde psi'yi sifirdan cikaran HICBIR kaynak mekanizmasi yoktur. "
                        "Kararsizlik (B2, C3) yalnizca yumsaltec; kaynak rolundeki tum yollar ya "
                        "belirtilmemis (C4, D1, E1) ya da model uzantisi (D2, E2) gerektirir."),
        },
    }


# --------------------------------------------------------- §5 kol kapsam matrisi

def arm_scope_matrix() -> dict:
    arms = read_json(O45 / "O45_ARMS.json")
    prim, ctrl = arms["primary_arm"], arms["control_arm"]
    checks = {
        "primary_psi_zero": prim["psi_0"] == 0.0 and prim["psi_dot_0"] == 0.0,
        "primary_Q_zero": prim["Q"] == 0.0,
        "primary_D_zero": prim["D"] == 0.0,
        "primary_R_Q_undefined": prim["R_Q"] is None and "TANIMSIZ" in prim["R_Q_status"],
        "primary_no_production": prim["psi_production_proven"] is False,
        "control_g_one": ctrl["grid"] == 1.0,
        "control_ratio_frozen": abs(ctrl["psi_over_psi_min"] - CONTROL_PSI_OVER_PSI_MIN) < 1e-15,
        "control_R_Q_frozen": abs(ctrl["R_Q_T_c"] - CONTROL_R_Q) < 1e-15,
        "control_not_equivalent": ctrl["equivalence_to_primary"] is False,
    }
    rows = [
        {"item": "psi_0", "primary": 0.0, "control": ctrl["psi_0"], "scope": "PRIMARY"},
        {"item": "psi_dot_0", "primary": 0.0, "control": ctrl["psi_dot_0"], "scope": "PRIMARY"},
        {"item": "g", "primary": 0.0, "control": ctrl["grid"], "scope": "CONTROL"},
        {"item": "psi_0/psi_min", "primary": 0.0, "control": ctrl["psi_over_psi_min"], "scope": "CONTROL"},
        {"item": "Q", "primary": prim["Q"], "control": "tanimli (Q_defined=True)", "scope": "PRIMARY"},
        {"item": "D", "primary": prim["D"], "control": "tanimli", "scope": "PRIMARY"},
        {"item": "R_Q(T_c)", "primary": "TANIMSIZ (0/0)", "control": ctrl["R_Q_T_c"], "scope": "CONTROL"},
        {"item": "uretim kaniti", "primary": "YOK", "control": "tohum elle verilmis; uretim kaniti DEGIL",
         "scope": "BOTH"},
        {"item": "fiziksel esdegerlik", "primary": "referans", "control": "KANITLANMAMIS", "scope": "BOTH"},
    ]
    rules = [
        "Kontrol kolunun (g=1, psi_0/psi_min=0.141067) nicel sonuclari birincil kanonik kola TASINAMAZ.",
        "Kontrol kolu bir psi URETIM MEKANIZMASI kaniti degildir: psi_0 bir baslangic kosuludur.",
        "Kontrol kolu birincil kolun perturbatif genislemesi degildir (psi_0/psi_min sonlu).",
        "Denklem duzeyi (BOTH) ifadeler her iki kolda gecerlidir cunku psi=0'da da ayni denklemler yazilir.",
    ]
    return {
        "purpose": "O4.5'in birincil/kontrol kol ayrimini salt-okunur yeniden dogrulama",
        "source": "validation/v2.7.10_o45_scientific_closure/O45_ARMS.json",
        "source_frozen_values": {
            "control_psi_over_psi_min": CONTROL_PSI_OVER_PSI_MIN,
            "control_R_Q_T_c": CONTROL_R_Q,
        },
        "checks": checks,
        "all_checks_pass": all(checks.values()),
        "rows": rows,
        "rules": rules,
        "o45_arm_scope_counts": arms["arm_scope_counts"],
        "o45_n_rows": arms["n_rows"],
        "primary_arm_statement": prim["reading"],
        "control_arm_statement": ctrl["why_not_equivalent"],
    }


# ------------------------------------------------------------------ §6 S1 karari

DECISION = {
    "verdict": "NOT_ADMISSIBLE_IN_CURRENT_MODEL",
    "one_line": ("Kanonik PTUM eyleminde psi'yi sifirdan cikaran bir kaynak yoktur; psi = 0 tam "
                 "klasik dinamiğin degismez altuzayidir. S1 yalnizca ek (ve acikca belirtilmemis) "
                 "bir kuantum/klasiklestirme veya acik Z2-kirici kaynak varsayimiyla baslatilabilir."),
    "rationale": [
        {"point": "psi = 0 degismez altuzay",
         "support": ["O46-L04", "O46-L05", "O46-L07"], "kind": "MATEMATIK"},
        {"point": "Homojen ve uzaysal denklemde psi-bagimsiz kaynak terimi yok",
         "support": ["O46-L04", "O46-L05", "O46-L06"], "kind": "MATEMATIK"},
        {"point": "Kararsizlik bir yumsaltec; tohum saglamaz",
         "support": ["O46-L20"], "kind": "MATEMATIK"},
        {"point": "Kuantum varyansi klasik homojen tohuma ceviren formalizm modelde tanimli degil",
         "support": ["O46-L15", "O46-L16", "O46-L17", "O46-L18"], "kind": "FORMALIZM"},
        {"point": "Z2-kirici kaynak ve termal bias kosullu/belirtilmemis; kanonik eylemde yok",
         "support": ["O46-L09", "O46-L10", "O46-L11", "O46-L12", "O46-L14"], "kind": "KAYNAK"},
        {"point": "Kontrol kolu bir baslangic kosuludur, uretim kaniti degildir",
         "support": ["O46-L21", "O46-L22", "O46-L23"], "kind": "KAPSAM"},
    ],
    "what_would_make_it_conditional": [
        {
            "id": "A-QUANTUM-VARIANCE",
            "assumption": ("Vakum varyansindan renormalize edilmis bir klasik etkin tohum tanimi "
                           "(<psi^2>_ren -> psi_eff, homojen geri tepme) acikca belirtilirse"),
            "missing": ["renormalizasyon semasi", "vakum cikarma", "klasiklestirme/ortalama-alan haritasi"],
            "type": "model disi varsayim (yeni formalizm)",
        },
        {
            "id": "B-EXPLICIT-BIAS",
            "assumption": "Boyut-5 operatorun renormalize vakum bias'i |eps_bias| ve isareti hesaplanip sabitlenirse",
            "missing": ["Wilson katsayilari C_f", "renormalize <O_SM>", "termal gecmis"],
            "type": "eksik model girdisi (kosullu)",
        },
        {
            "id": "C-ENVIRONMENTAL",
            "assumption": "Stokastik/termal banyo terimi kanonik eyleme eklenip parametreleri sabitlenirse",
            "missing": ["gurultu spektrumu", "dissipasyon cekirdegi", "banyo sicakligi"],
            "type": "model uzantisi (yeni arastirma kolu)",
        },
    ],
    "not_a_claim": [
        "Bu karar 'psi uretilemez' seklinde bir fiziksel olanaksizlik iddiasi DEGILDIR.",
        "Bu karar kuantum vakum dalgalanmalarinin yoklugunu iddia ETMEZ.",
        "Bu karar S1'i iptal etmez; S1'in onkosulunun karsilanmadigini kaydeder.",
        "Bu karar gate durumlarini veya P01'i degistirmez.",
    ],
    "s1_status_after_decision": "SUSPENDED_PENDING_PREREQUISITE",
    "must_not_be_presented_as": "mevcut modelin dogrulanmis devami",
}


# --------------------------------------------------- §7 sonraki arastirma sorusu

NEXT_QUESTION = {
    "id": "Q46-PSI-SEED-DERIVATION",
    "question": ("PTUM'un kanonik eyleminden ve fiziksel olarak gerekcelendirilmis bir baslangic "
                 "durumundan, psi alani icin sifir olmayan bir kuantum varyansi veya klasik etkin "
                 "tohum turetilabilir mi; turetilebiliyorsa bunun klasik homojen geri beslemeye "
                 "aktarilmasi hangi kontrollu yaklasim altinda mumkundur?"),
    "why_now": ("S1'in onkosulu (psi tohumunun kaynagi) karsilanmadigi icin S1 dogrudan baslatilamaz. "
                "O4.5'in S1 gerekcesi 'mevcut donmus altyapi' idi; O4.6 bu gerekcenin eksik bacagini "
                "gosterir: tohumun kendisi turetIlmemistir."),
    "relation_to_S1": "PREREQUISITE (S1'in yerine gecmez, onunu acar)",
    "inputs": [
        {"id": "I1", "item": "Kanonik eylem ve psi denklemi (yazili)", "status": "PRESENT",
         "source": "main.tex:355-359, 418-422, 637-640"},
        {"id": "I2", "item": "Lineer mod denklemi ve WKB vakum secimi", "status": "PRESENT",
         "source": "main.tex:724-760"},
        {"id": "I3", "item": "psi vakum durumunun tam tanimi (hangi mod, hangi zaman, hangi sikistirilmis durum)",
         "status": "MISSING_INPUT", "source": "-"},
        {"id": "I4", "item": "<psi^2> icin renormalizasyon semasi ve counterterm'ler", "status": "MISSING_INPUT",
         "source": "main.tex:5257-5260 (acikca uygulanmiyor)"},
        {"id": "I5", "item": "Varyanstan klasik etkin tohuma gecis haritasi (klasiklestirme / ortalama-alan)",
         "status": "MISSING_INPUT", "source": "-"},
        {"id": "I6", "item": "Homojen geri tepme teriminin kontrollu yaklasimi (in-in / stokastik enflasyon / Kadanoff-Baym secimi)",
         "status": "MISSING_INPUT", "source": "-"},
        {"id": "I7", "item": "Gercekci arka plan: H(t), Phi(t) ve gecis suresi (donmus)", "status": "PRESENT",
         "source": "O4.4.3 sabitleri (H=1.0510011235636e12, T_c=7.009292710108183e-13)"},
        {"id": "I8", "item": "m_psi, alpha, E_th, lambda_psi sayisal degerleri ve onlarin belirsizligi",
         "status": "PARTIAL", "source": "main.tex:841 (lambda_psi ~ 0.1, psi_0 ~ 1e13 GeV)"},
        {"id": "I9", "item": "C_f Wilson katsayilari ve renormalize <O_SM> (bias yolu icin)", "status": "MISSING_INPUT",
         "source": "main.tex:1283-1290 (sabitlenmemis)"},
        {"id": "I10", "item": "Termal gecmis / banyo tanimi (termal yol icin)", "status": "MISSING_INPUT",
         "source": "main.tex:1329-1336"},
    ],
    "missing_input_count": 6,
    "required_method_choices": [
        "hangi kuantum durumunun secildigi (adiabatik vakum / sikistirilmis durum) ve gerekcesi",
        "renormalizasyon semasi ve subtraction noktasi",
        "klasiklestirme kriteri (ornegin <psi^2>_ren'in homojen alana esitlenmesi icin kosullar)",
        "yaklasim kontrolu: kuantum duzeltmenin klasik terimlere orani ve gecerlilik penceresi",
    ],
    "model_extension_branch": {
        "id": "Q46X-MODEL-EXTENSION",
        "question": ("Kanonik eyleme acik bir Z2-kirici lineer kaynak veya stokastik banyo terimi "
                     "eklenirse psi tohumu nasil turetIlir ve hangi gozlemsel sinirlar bunu dislar?"),
        "status": "AYRI GELECEK ARASTIRMA KOLU (bu pakette baslatilmaz)",
        "why_separate": ("Model uzantisi yeni bir on-kayit ve yeni dogrulama gerektirir; mevcut "
                         "kanonik modelin sonucu gibi sunulamaz."),
    },
    "predefined_result_guard": ("Mevcut eylemde bulunmayan bir terim eklenerek sonuc onceden "
                                "belirlenmeyecektir; bu pakette hicbir yeni terim eklenmemistir."),
    "falsifiability": [
        "Q46, 'renormalize edilmis <psi^2> makul bir klasik etkin tohum vermez' sonucuyla yanlislanabilir.",
        "Q46, 'kontrollu yaklasim gecerlilik penceresinin disinda kaliyor' sonucuyla sinirlanabilir.",
    ],
}


# --------------------------------------------------------------- §1 provenance

def provenance() -> dict:
    lines = tex_lines()
    head = git("rev-parse", "HEAD").strip()
    o45_parent = ""
    cat = git("cat-file", "-p", O45_COMMIT)
    m = re.search(r"^parent ([0-9a-f]{40})$", cat.split("\n")[1] if len(cat.split("\n")) > 1 else "", re.M)
    if m:
        o45_parent = m.group(1)
    diff = git("diff", "--name-status", f"{A443_COMMIT}..{O45_COMMIT}")
    statuses = [ln.split("\t")[0] for ln in diff.strip().split("\n") if ln.strip() and not ln.startswith("__GIT")]
    counts = {"A": statuses.count("A"), "M": statuses.count("M"), "D": statuses.count("D")}
    o45_manifest = read_json(O45 / "SHA256_MANIFEST_O45.json")
    bad = [f["path"] for f in o45_manifest["files"]
           if sha256_file(ROOT / f["path"]) != f["sha256"]]
    dirty = git("status", "--porcelain", "--", "validation/v2.7.1_inventory_audit",
                "validation/v2.7.2_analytic_pump_bound", "validation/v2.7.3_mathieu_floquet_audit",
                "validation/v2.7.4_energy_transfer_audit", "validation/v2.7.5_o43_independent_falsification",
                "validation/v2.7.6_o44_damped_nonautonomous_audit", "validation/v2.7.7_o441_background_consistency",
                "validation/v2.7.8_o442_quantitative_closure", "validation/v2.7.9_o443_canonical_seed_closure",
                "validation/v2.7.10_o45_scientific_closure")
    dirty_lines = [ln for ln in dirty.strip().split("\n") if ln.strip()]
    checks = {
        "o45_commit_exists": not cat.startswith("__GIT_ERROR__") and len(cat) > 0,
        "o45_parent_is_a443": {"observed": o45_parent, "expected": A443_COMMIT,
                               "match": o45_parent == A443_COMMIT},
        "o45_change_scope": {"added": counts["A"], "modified": counts["M"], "deleted": counts["D"],
                             "match": counts == {"A": 36, "M": 0, "D": 0}},
        "o45_manifest_entries": {"observed": len(o45_manifest["files"]),
                                 "expected": O45_MANIFEST_ENTRIES,
                                 "match": len(o45_manifest["files"]) == O45_MANIFEST_ENTRIES},
        "o45_manifest_hashes": {"mismatches": len(bad), "bad": bad, "match": not bad},
        "o4_o45_packages_untouched": {"unexpected_lines": dirty_lines, "match": not dirty_lines},
        "tex_hash": {"observed": sha256_file(TEX), "expected": TEX_SHA256,
                     "match": sha256_file(TEX) == TEX_SHA256},
        "sim_hash": {"observed": sha256_file(SIM), "expected": SIM_SHA256,
                     "match": sha256_file(SIM) == SIM_SHA256},
        "prereg_hash": {"observed": sha256_file(P01), "expected": PREREG_SHA256,
                        "match": sha256_file(P01) == PREREG_SHA256},
    }
    decisive = ["o45_commit_exists", "o45_parent_is_a443", "o45_change_scope",
                "o45_manifest_entries", "o45_manifest_hashes", "o4_o45_packages_untouched",
                "tex_hash", "sim_hash", "prereg_hash"]
    failing = []
    for k in decisive:
        v = checks[k]
        ok = v["match"] if isinstance(v, dict) and "match" in v else bool(v)
        if not ok:
            failing.append(k)
    verdict = "TAM DOGRULANDI" if not failing else "KISMI DOGRULAMA (eksik: " + ", ".join(failing) + ")"
    return {
        "purpose": "O4.5 kanitinin ve donmus girdilerin depo duzeyinde dogrulanmasi",
        "separation": ("Bu dosya HICBIR fiziksel iddia icermez; yalnizca depo butunlugu ve "
                       "kaynak kimligi denetimi yapar. Bilimsel sonuclar ayri raporlardadir."),
        "head_at_audit": head,
        "o45_commit": O45_COMMIT,
        "o45_commit_short": O45_COMMIT_SHORT,
        "a443_commit": A443_COMMIT,
        "checks": checks,
        "decisive_checks": decisive,
        "failing_checks": failing,
        "verdict": verdict,
        "git_available": not cat.startswith("__GIT_ERROR__"),
        "tex_lines": len(lines),
    }


# ------------------------------------------------------------- §8 degismezler

def invariants() -> dict:
    return {
        "purpose": "O4.6 boyunca degismemesi gereken sinirlar",
        "gate_status": dict(GATE_STATUS),
        "gate_status_changed": False,
        "stage_5": STAGE_5,
        "stage_5_changed": False,
        "p01": P01_STATUS,
        "p01_v1_0_hash": PREREG_SHA256,
        "p01_v1_0_hash_unchanged": sha256_file(P01) == PREREG_SHA256,
        "p01_v1_1_opened": False,
        "p01_started": False,
        "pr_state_declared": dict(PR_STATE),
        "pr_state_changed_by_this_package": False,
        "ode_solved": False,
        "simulation_run": False,
        "parameter_scan_run": False,
        "stage_5_campaign_run": False,
        "new_physics_introduced": False,
        "new_physical_validation_claimed": False,
        "previous_evidence_overwritten": False,
        "prior_packages_read_only": True,
        "prior_package_modules_imported": False,
        "o45_claims_modified": False,
        "legend": {
            "MP": LABELS["MP"], "NR": LABELS["NR"], "AD": LABELS["AD"],
            "CS": LABELS["CS"], "UNRESOLVED": LABELS["UNRESOLVED"], "RETRACTED": LABELS["RETRACTED"],
        },
    }


# -------------------------------------------------------------------- §9 defter

def ledger(psrc: dict, mech: dict, arms: dict, dec: dict) -> dict:
    key = psrc["key_lines"]
    L = [
        dict(id="O46-L01", statement="L_PTUM^(0) dort sektorden olusur: fuel + activation + DM + DE",
             source="main.tex:440-446", arm_scope="BOTH", evidence="ANALITIK (kaynak metni)",
             assumptions=["Sektor ayrisimi yazildigi gibi alinir"], limitations=["Etkilesim terimleri sektorler arasi dagitilmistir"],
             label="MP"),
        dict(id="O46-L02", statement="Aktivasyon Lagranjiyeni: -(1/2)(d psi)^2 - (m_psi^2/2)(alpha Phi^2/E_th^2 - 1) psi^2 - (lambda_psi/4) psi^4",
             source=f"main.tex:{key['lagrangian_activation']-4}-{key['lagrangian_activation']}", arm_scope="BOTH",
             evidence="ANALITIK (kaynak metni)", assumptions=["Isaret konvansiyonu (-,+,+,+)"],
             limitations=["Yalnizca skaler kesim"], label="MP"),
        dict(id="O46-L03", statement="m_eff^2(Phi) = m_psi^2 (alpha Phi^2/E_th^2 - 1); isaret degisimi |Phi| = Phi_c'de",
             source=f"main.tex:{key['effective_mass']-1}-{key['effective_mass']}", arm_scope="BOTH",
             evidence="ANALITIK (tanim)", assumptions=["E_th ve alpha sabit"], limitations=["Esik kosulu efektif kriter"],
             label="MP"),
        dict(id="O46-L04", statement="Homojen psi denkleminin her terimi psi-tek: ddot psi + 3H dot psi + m_eff^2 psi + lambda_psi psi^3 = 0 => psi=0 tam cozum",
             source=f"main.tex:{key['eom_psi_homogeneous']-4}-{key['eom_psi_homogeneous']}", arm_scope="DENKLEM_DUZEYI",
             evidence="ANALITIK (terim-parite denetimi + metin)", assumptions=["Katsayilar sonlu"],
             limitations=["Homojen altuzay; uzaysal genelleme L05'te"], label="MP"),
        dict(id="O46-L05", statement="Uzaysal denklemde psi=0 degismezdir: -grad^2(0)=0, tum terimler psi-tek",
             source=f"main.tex:{key['lattice_psi_eom']-3}-{key['lattice_psi_eom']}", arm_scope="DENKLEM_DUZEYI",
             evidence="ANALITIK (terim-parite denetimi)", assumptions=["Yazili klasik kesim"],
             limitations=["Phi homojen tutulur"], label="MP"),
        dict(id="O46-L06", statement="Phi denklemindeki psi-bagimli terimler psi^2 (cift); psi=0'da geri tepme kaynagi sifir",
             source=f"main.tex:{key['eom_Phi_homogeneous']-4}-{key['eom_Phi_homogeneous']}; {key['lattice_Phi_eom']-3}-{key['lattice_Phi_eom']}",
             arm_scope="DENKLEM_DUZEYI", evidence="ANALITIK (terim-parite denetimi)",
             assumptions=["<psi^2>_V duz hacim ortalamasi"], limitations=["Homojen Phi"], label="MP"),
        dict(id="O46-L07", statement="psi=0 yalnizca homojen ozel cozum degil, tam klasik dinamiğin DEGISMEZ ALTUZAYIDIR",
             source=f"main.tex:{key['zero_field_exact_solution']-2}-{key['zero_field_exact_solution']}", arm_scope="BOTH",
             evidence="ANALITIK (teklik argumani + parite)", assumptions=["Katsayilar Lipschitz"],
             limitations=["Kuantum duzeyi kapsamaz"], label="MP"),
        dict(id="O46-L08", statement="Skaler kesimde psi -> -psi (Z2) tam simetri",
             source=f"main.tex:{key['Z2_symmetry']-2}-{key['Z2_symmetry']}", arm_scope="BOTH",
             evidence="ANALITIK (kaynak metni)", assumptions=["Skaler kesim"], limitations=["Tam EFT'de kirilabilir"],
             label="MP"),
        dict(id="O46-L09", statement="Z2, C_f != 0 boyut-5 fermiyon-Higgs operatoru ile acikca kirilir",
             source=f"main.tex:{key['Z2_breaking_operator']-2}-{key['Z2_breaking_operator']}", arm_scope="BOTH",
             evidence="ANALITIK (kaynak metni)", assumptions=["SM alanlari donusmez"],
             limitations=["Kirmis faz baglami"], label="AD"),
        dict(id="O46-L10", statement="V_bias = -eps_bias psi lineer terimi psi=0'i duragan olmaktan cikarir; |eps_bias| < eps_crit iki minimum kosulu",
             source=f"main.tex:{key['explicit_bias']-1}-{key['explicit_bias']+4}", arm_scope="DENKLEM_DUZEYI",
             evidence="ANALITIK (kaynak metni + turev)", assumptions=["Statik, yari-duz uzay"],
             limitations=["eps_bias degeri verilmemis"], label="AD"),
        dict(id="O46-L11", statement="Renormalize vakum bias'i, isareti ve buyuklugu belirtilmemistir; kaynak gucu hesaplanamaz",
             source="main.tex:1147-1153, 1283-1290", arm_scope="DENKLEM_DUZEYI", evidence="KAYNAK BEYANI",
             assumptions=["Metin kendi sinirini bildirir"], limitations=["Wilson katsayilari yok"],
             label="UNRESOLVED"),
        dict(id="O46-L12", statement="Termal lineer terim Delta V_T sup Sum y^eff Delta_T<fbar f> psi kosullu tek-ilmek ideal-gaz tahminidir",
             source=f"main.tex:{key['thermal_linear_source']-3}-{key['thermal_linear_source']}", arm_scope="DENKLEM_DUZEYI",
             evidence="ANALITIK (kosullu turetim)", assumptions=["Kirmis elektrozayif faz", "Dengede serbest Dirac gazi", "Sabit v_H"],
             limitations=["Gauge/QCD, termal kutle, kimyasal potansiyel dislanmis"], label="AD"),
        dict(id="O46-L13", statement="Kaynak metin termal bias'in 'PTUM bias veya duvar omrunun tahmini OLMADIGINI' belirtir",
             source=f"main.tex:{key['thermal_bias_not_prediction']-2}-{key['thermal_bias_not_prediction']}", arm_scope="BOTH",
             evidence="KAYNAK BEYANI", assumptions=["Beyan oldugu gibi alinir"], limitations=["-"], label="MP"),
        dict(id="O46-L14", statement="Kanonik eylemde stokastik gurultu, hafiza cekirdegi veya cevresel banyo terimi YOKTUR",
             source="main.tex:353-359, 440-446", arm_scope="DENKLEM_DUZEYI", evidence="ANALITIK (Lagranjiyen icerigi)",
             assumptions=["Yazili eylem tamdir"], limitations=["EFT ustu dolayli etkiler kapsam disi"],
             label="MP"),
        dict(id="O46-L15", statement="Lineer duzeyde bir vakum secimi tanimlidir: birinci mertebe WKB + Wronskian = i",
             source=f"main.tex:{key['wkb_vacuum']-7}-{key['wronskian']}", arm_scope="DENKLEM_DUZEYI",
             evidence="ANALITIK (kaynak metni)", assumptions=["Adyabatikite toleransi saglanir"],
             limitations=["Yalnizca lineer mod; geri tepme yok"], label="AD"),
        dict(id="O46-L16", statement="<psi> = 0 iken <psi^2> genel olarak sifir degildir; iki nicelik ozdes degildir",
             source=f"main.tex:{key['wkb_vacuum']-7}-{key['wronskian']}", arm_scope="DENKLEM_DUZEYI",
             evidence="MATEMATIK (tanim + mod acilimi)", assumptions=["Serbest mod acilimi"],
             limitations=["<psi^2> renormalize edilmeden sonlu degil"], label="MP"),
        dict(id="O46-L17", statement="Varyanstan klasik etkin tohuma gecis haritasi (renormalizasyon + klasiklestirme) modelde TANIMLI DEGIL",
             source=f"main.tex:{key['bare_wkb_samples']-9}-{key['bare_wkb_samples']}", arm_scope="DENKLEM_DUZEYI",
             evidence="KAYNAK BEYANI (kapsam disi)", assumptions=["Metin kendi sinirini bildirir"],
             limitations=["Yeni formalizm gerektirir"], label="UNRESOLVED"),
        dict(id="O46-L18", statement="Lattice baslatici 'bare WKB Gaussian' ornekleri uretir; 'renormalized quantum-seeded waterfall' ve 'fiziksel kuantum tahmini' degildir",
             source=f"main.tex:{key['bare_wkb_samples']-9}-{key['bare_wkb_samples']}", arm_scope="CONTROL",
             evidence="KAYNAK BEYANI", assumptions=["Beyan oldugu gibi alinir"],
             limitations=["UV-kesim bagimliligi kayitta"], label="MP"),
        dict(id="O46-L19", statement="Artifact bayragi quantum_vacuum_seeded=false; sifir-tohum satirlari klasik degismez kontroldur",
             source=f"main.tex:{key['quantum_vacuum_seeded_false']-3}-{key['quantum_vacuum_seeded_false']}", arm_scope="PRIMARY",
             evidence="ARTEFAKT BEYANI", assumptions=["Bayrak guvenilir"], limitations=["Kosuya ozgu"], label="MP"),
        dict(id="O46-L20", statement="Tachyonic kararsizlik verili perturbasyonu buyutur; sifir perturbasyonu sifirdan cikarmaz (yumsaltec, kaynak degil)",
             source=f"main.tex:{key['tachyonic_band']-1}-{key['tachyonic_band']}; {key['zero_field_exact_solution']-2}-{key['zero_field_exact_solution']}",
             arm_scope="DENKLEM_DUZEYI", evidence="ANALITIK (lineer teori)", assumptions=["H << mu yaklasik"],
             limitations=["Lineer rejim; dogrusal olmayan akibet kapsam disi"], label="MP"),
        dict(id="O46-L21", statement="P01 v1.0 birincil kolu 'exact classical invariant point (psi=0, psi_dot=0)' olarak tanimlar",
             source="validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json:preregistration.research_question",
             arm_scope="PRIMARY", evidence="ON-KAYIT BEYANI", assumptions=["v1.0 metni degismedi"],
             limitations=["Dondurulmus; degistirilmedi"], label="MP"),
        dict(id="O46-L22", statement="Kontrol kolu (g=1, psi_0/psi_min=0.141067) bir baslangic kosuludur; birincil kola fiziksel esdegerligi kanitlanmamistir",
             source="validation/v2.7.10_o45_scientific_closure/O45_ARMS.json", arm_scope="CONTROL",
             evidence="SALT-OKUNUR DOGRULAMA", assumptions=["O4.5 degerleri dondurulmus"],
             limitations=["Esdegerlik ayri bir arastirma sorusudur"], label="MP"),
        dict(id="O46-L23", statement="Kontrol kolu psi uretim mekanizmasinin kaniti olarak kullanilamaz",
             source="validation/v2.7.10_o45_scientific_closure/O45_ARMS.json; main.tex:885-900", arm_scope="CONTROL",
             evidence="KAPSAM KURALI", assumptions=["Tohum elle verilmis"], limitations=["-"], label="MP"),
        dict(id="O46-L24", statement="S1 onkosulu: kanonik modelde psi tohumu ureten mekanizma yoktur => NOT_ADMISSIBLE_IN_CURRENT_MODEL",
             source="bu paket: O46_S1_ONKOSUL (turetilmis karar)", arm_scope="BOTH",
             evidence="ANALITIK SENTEZ (L04,L05,L07,L14,L17,L20,L23)", assumptions=["Kanonik eylem tamdir", "Ek varsayim eklenmemistir"],
             limitations=["'Uretilemez' seklinde bir olanaksizlik iddiasi degildir"], label="AD"),
        dict(id="O46-L25", statement="Sonraki arastirma sorusu: psi icin sifir olmayan kuantum varyansi/klasik etkin tohum turetimi",
             source="bu paket: O46_NEXT_QUESTION", arm_scope="BOTH", evidence="ACIK SORU",
             assumptions=["MISSING_INPUT listesi tanimli"], limitations=["Bu pakette calisilmadi"], label="UNRESOLVED"),
    ]
    ids = [c["id"] for c in L]
    counts = {LABELS[k]: sum(1 for c in L if c["label"] == k) for k in LABELS}
    return {
        "purpose": "O4.6'nin kendi kanit defteri (O4.5'in 45 iddiasi DEGISTIRILMEZ)",
        "n_claims": len(L),
        "ids_unique": len(ids) == len(set(ids)),
        "label_counts": counts,
        "claims": L,
        "scope_of_claims": {"PRIMARY": sum(1 for c in L if c["arm_scope"] == "PRIMARY"),
                            "CONTROL": sum(1 for c in L if c["arm_scope"] == "CONTROL"),
                            "BOTH": sum(1 for c in L if c["arm_scope"] == "BOTH"),
                            "DENKLEM_DUZEYI": sum(1 for c in L if c["arm_scope"] == "DENKLEM_DUZEYI")},
        "relation_to_o45": ("O4.5 defteri (45 iddia) salt-okunur kaldi; bu defter yalnizca yeni "
                            "sorunun (psi tohumu) iddialarini tasir."),
        "mechanism_counts": mech["counts"],
        "mechanism_ids": [x["id"] for x in mech["mechanisms"]],
        "source_mechanisms_in_canonical_model": mech["aggregate"]["present_in_canonical_model_as_source"],
        "mechanisms_present_in_canonical_model": mech["aggregate"]["present_in_canonical_model"],
        "decision_link": dec["verdict"],
        "arm_link": "bkz. O46_ARM_SCOPE.json",
    }


# ------------------------------------------------------------- §10 manifest

def manifest() -> pathlib.Path:
    files = []
    for p in sorted(PKG.rglob("*")):
        if not p.is_file():
            continue
        if "__pycache__" in p.parts:
            continue
        if p.name == MANIFEST_NAME:
            continue
        files.append(p)
    out = PKG / MANIFEST_NAME
    body = ["# O4.6 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}", f"# dosya sayisi: {len(files)}"]
    for p in files:
        body.append(f"{sha256_file(p)}  {p.relative_to(ROOT)}")
    out.write_text("\n".join(body) + "\n", encoding="utf-8")
    print(f"  yazildi: {MANIFEST_NAME} ({len(files)} dosya)")
    return out


def verify_manifest() -> dict:
    p = PKG / MANIFEST_NAME
    if not p.exists():
        return {"exists": False}
    entries = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        h, rel = ln.split("  ", 1)
        entries.append({"path": rel, "sha256": h,
                        "match": sha256_file(ROOT / rel) == h})
    bad = [e["path"] for e in entries if not e["match"]]
    return {"exists": True, "n_entries": len(entries), "mismatches": len(bad), "bad": bad,
            "all_match": not bad}


# ------------------------------------------------------- §11 olgunluk olcutu

def completion(prov: dict, psrc: dict, mech: dict, led: dict, nq: dict) -> dict:
    """Muhendislik/numerik dogrulama olgunlugu — TEORININ dogrulugu DEGIL."""
    anchors_ok = sum(1 for e in psrc["entries"] if e["tokens_ok"])
    audits = [e for e in psrc["entries"] if e.get("term_audit")]
    audits_ok = sum(1 for e in audits if e["term_audit"]["pass"])
    prov_ok = sum(1 for k in prov["decisive_checks"]
                  if (prov["checks"][k]["match"] if isinstance(prov["checks"][k], dict) and "match" in prov["checks"][k]
                      else bool(prov["checks"][k])))
    claims_sourced = sum(1 for c in led["claims"] if c["source"] and c["source"].strip() != "-")
    inputs = nq["inputs"]
    present = sum(1 for i in inputs if i["status"] == "PRESENT")
    partial = sum(1 for i in inputs if i["status"] == "PARTIAL")
    missing = sum(1 for i in inputs if i["status"] == "MISSING_INPUT")
    phys_input_score = (present + 0.5 * partial) / len(inputs)

    comps = [
        {"component": "kaynak denklemi capalari", "score": round(anchors_ok / psrc["n_entries"], 4), "weight": 0.30,
         "basis": f"{anchors_ok}/{psrc['n_entries']} capa + token dogrulandi"},
        {"component": "denklem parite denetimi", "score": round(audits_ok / len(audits), 4) if audits else 0.0, "weight": 0.20,
         "basis": f"{audits_ok}/{len(audits)} denklem denetimi gecti"},
        {"component": "provenance", "score": round(prov_ok / len(prov["decisive_checks"]), 4), "weight": 0.15,
         "basis": f"{prov_ok}/{len(prov['decisive_checks'])} karar kontrolu"},
        {"component": "kanit defteri kaynak kapsami", "score": round(claims_sourced / led["n_claims"], 4), "weight": 0.15,
         "basis": f"{claims_sourced}/{led['n_claims']} iddia kaynak satiri tasiyor"},
        {"component": "fiziksel girdi tamligi", "score": round(phys_input_score, 4), "weight": 0.20,
         "basis": f"{present} PRESENT, {partial} PARTIAL, {missing} MISSING_INPUT (toplam {len(inputs)})"},
    ]
    eng = sum(c["score"] * c["weight"] for c in comps)
    return {
        "definition": ("Yalnizca MUHENDISLIK ve NUMERIK DOGRULAMA olgunlugu. PTUM teorisinin "
                       "dogruluguna veya fiziksel gercekligine dair bir puan DEGILDIR."),
        "components": comps,
        "engineering_maturity_pct": round(100 * eng, 1),
        "physical_input_completeness_pct": round(100 * phys_input_score, 1),
        "missing_input_count": missing,
        "warning": ("Fiziksel girdi tamligi dusuktur; yuksek muhendislik yuzdesi bilimsel icerik "
                    "boslugunu gizlemez ve oyle okunmamalidir."),
    }


# --------------------------------------------------------------- ana akis

def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    manifest_only = "--manifest-only" in argv
    start = _dt.datetime.now()
    print("O4.6 — psi tohumu kabul edilebilirligi denetimi")
    if not manifest_only:
        print("§1 provenance (bilimsel degerlendirmeden ayri)")
        prov = provenance()
        write_json("O46_PROVENANCE.json", prov)
        print(f"  karar: {prov['verdict']}")

        print("§2 kanonik kaynak haritasi")
        psrc = source_map()
        write_json("O46_SOURCE_EQUATION_MAP.json", psrc)
        if not psrc["all_tokens_ok"]:
            print("  UYARI: eksik tokenlar:", [m["id"] for m in psrc["missing_tokens"]])

        print("§3 psi=0 degismez altuzayi (cebirsel parite)")
        probe = parity_probe()
        write_json("O46_PARITY_PROBE.json", probe)

        print("§4 mekanizma siniflandirmasi")
        mech = mechanisms()
        write_json("O46_MECHANISMS.json", mech)

        print("§5 kol kapsam matrisi")
        arms = arm_scope_matrix()
        write_json("O46_ARM_SCOPE.json", arms)

        print("§6 S1 onkosul karari")
        dec = dict(DECISION)
        dec["purpose"] = "S1 icin tek karar: READY / CONDITIONAL / NOT_ADMISSIBLE_IN_CURRENT_MODEL"
        dec["allowed_verdicts"] = list(S1_VERDICTS)
        dec["evidence_chain"] = [c["id"] for c in ledger(psrc, mech, arms, DECISION)["claims"]
                                 if c["id"] in ("O46-L04", "O46-L05", "O46-L06", "O46-L07",
                                                "O46-L14", "O46-L17", "O46-L20", "O46-L23")]
        dec["mechanism_summary"] = mech["counts"]
        dec["arm_scope_all_pass"] = arms["all_checks_pass"]
        dec["gate_status_unchanged"] = dict(GATE_STATUS)
        write_json("O46_S1_ONKOSUL.json", dec)

        print("§7 sonraki arastirma sorusu")
        nq = dict(NEXT_QUESTION)
        nq["purpose"] = "S1 onkosulu saglanmadigi icin sonraki arastirma onceligi"
        nq["inputs_present"] = sum(1 for i in nq["inputs"] if i["status"] == "PRESENT")
        nq["inputs_missing"] = sum(1 for i in nq["inputs"] if i["status"] == "MISSING_INPUT")
        write_json("O46_NEXT_QUESTION.json", nq)

        print("§8 degismezler")
        inv = invariants()
        write_json("O46_INVARIANTS.json", inv)

        print("§9 kanit defteri")
        led = ledger(psrc, mech, arms, dec)
        write_json("O46_ADMISSIBILITY_LEDGER.json", led)

        print("§10 olgunluk olcutu")
        comp = completion(prov, psrc, mech, led, nq)
        write_json("O46_COMPLETION.json", comp)

        print("§11 main")
        secs = {"provenance": prov["verdict"], "source_map_entries": psrc["n_entries"],
                "mechanisms": mech["n_mechanisms"], "claims": led["n_claims"],
                "s1_verdict": dec["verdict"], "next_question": nq["id"]}
        write_json("O46_MAIN.json", {
            "purpose": "O4.6 ozeti",
            "sections": secs,
            "no_simulation": True,
            "no_ode_solution": True,
            "no_wide_scan": True,
            "no_new_physics": True,
            "no_physical_validation": True,
            "stage5_closed": True,
            "p01": P01_STATUS,
            "gate_status": dict(GATE_STATUS),
            "s1_verdict": dec["verdict"],
            "s1_status": dec["s1_status_after_decision"],
            "next_research_question": nq["id"],
            "next_question_is_prerequisite_of_s1": True,
            "design_parameters_declared": [],
            "completion": {"engineering_maturity_pct": comp["engineering_maturity_pct"],
                           "physical_input_completeness_pct": comp["physical_input_completeness_pct"],
                           "definition": comp["definition"]},
            "manifest": verify_manifest(),
        })

    print("§12 manifest")
    manifest()
    v = verify_manifest()
    if not manifest_only:
        # O46_MAIN.json manifest ozetini tasidigi icin once yazilir, sonra manifest
        # yeniden uretilir; aksi halde MAIN'in kendi hash'i bayat kalir.
        main_json = read_json(PKG / "O46_MAIN.json")
        main_json["manifest"] = v
        (PKG / "O46_MAIN.json").write_text(
            json.dumps(main_json, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        manifest()
        v = verify_manifest()
    print(f"  manifest dogrulama: {v['n_entries']} girdi, {v['mismatches']} uyusmazlik")
    dt = (_dt.datetime.now() - start).total_seconds()
    print(f"bitti — {dt:.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
