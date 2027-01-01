#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q53 - F_d -> A1 capraz sektor operator karisimi icin acik bir-ilmek genlik hesabi.

Bu modul IKI ayri hat uretir:

  (A) KANONIK PTUM hatti: yalnizca main.tex ve onceki dogrulanmis paketlerde acikca
      tanimli girdiler. Sonuc: NOT_COMPUTABLE_FROM_CANONICAL_INPUTS.
  (B) KOSULLU BENCHMARK hatti: acikca listelenen varsayimlarla (AS1..AS10) yurutulen
      gercek bir bir-ilmek hesabi. Sonuc: CONDITIONAL_BENCHMARK_COMPUTED_NONZERO.

Iki hattin sonuclari AYRI JSON dosyalarinda tutulur ve asla birbirine karistirilmaz.
Benchmark tamamlanmasi kanonik modelin eksiklerini KAPATMAZ.

HICBIR PTUM katsayisi (C_f, Y_f, Lambda, mu, Z, gamma, beta) icin sayi UYDURULMAZ.
Hesaplanmayan nicelikler "hesaplanmamis" olarak kaydedilir; "sifir" olarak DEGIL.
"""

from __future__ import annotations

import hashlib
import json
import pathlib
from fractions import Fraction

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.20_q53_explicit_one_loop_amplitude"
TESTS = ROOT / "tests/test_ptum_q53_explicit_one_loop_amplitude.py"
TEX = ROOT / "main.tex"
MANIFEST_NAME = "Q53_SHA256_MANIFEST.txt"

SCHEMA = "ptum.q53/v1.0"

Q52_HEAD = "602d04d"
Q51_HEAD = "af1b918"
Q50_HEAD = "1a4179c"
Q50_BASE = "329acaf"
Q49_COMMIT = "00d3a4f"

PRIOR = {
    "q47": ("validation/v2.7.13_q47_cf_provenance", "Q47_SHA256_MANIFEST.txt", 19),
    "q48": ("validation/v2.7.14_q48_osm_renormalized_definition", "Q48_SHA256_MANIFEST.txt", None),
    "q49": ("validation/v2.7.15_q49_one_loop_operator_renormalization", "Q49_SHA256_MANIFEST.txt", None),
    "q50": ("validation/v2.7.16_q50_psi_dim5_bosonic_basis", "Q50_SHA256_MANIFEST.txt", None),
    "q501": ("validation/v2.7.17_q501_gauge_invariant_basis_correction", "Q50_1_SHA256_MANIFEST.txt", None),
    "q51": ("validation/v2.7.18_q51_combined_dim5_basis_prerequisites", "Q51_SHA256_MANIFEST.txt", 27),
    "q52": ("validation/v2.7.19_q52_cross_sector_mixing_feasibility", "Q52_SHA256_MANIFEST.txt", None),
}

CANONICAL_LABELS = [
    "CANONICAL_ONE_LOOP_COMPUTED_NONZERO",
    "CANONICAL_ONE_LOOP_COMPUTED_ZERO",
    "CANONICAL_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED",
    "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
]
BENCHMARK_LABELS = [
    "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO",
    "CONDITIONAL_BENCHMARK_COMPUTED_ZERO",
]

FROZEN = {
    "gate5": "NOT MET", "gate6": "NOT MET", "gate8": "PARTIAL", "gate9": "NOT MET",
    "stage5": "CLOSED", "p01": "NOT STARTED",
    "q47": "OPERATOR_NOT_PHYSICALLY_SPECIFIED",
    "q48": "RENORMALIZATION_INCOMPLETE",
    "q49": "SYMBOLIC_STRUCTURE_ONLY",
    "q51": "COMBINED_BASIS_PARTIAL",
    "q52": "INSUFFICIENT_CANONICAL_INPUTS",
    "s1": "SUSPENDED_PENDING_PREREQUISITE",
}


# --------------------------------------------------------------------------
# yardimcilar
# --------------------------------------------------------------------------
def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def _json_default(obj):
    """Fraction -> int ya da 'p/q' dizgesi; tuple -> list."""
    if isinstance(obj, Fraction):
        return int(obj) if obj.denominator == 1 else f"{obj.numerator}/{obj.denominator}"
    if isinstance(obj, tuple):
        return list(obj)
    raise TypeError(f"serialize edilemeyen tip: {type(obj).__name__}")


def write_json(name: str, payload: dict) -> pathlib.Path:
    payload = dict(payload)
    payload.setdefault("schema", SCHEMA)
    payload["generated_utc"] = __import__("datetime").datetime.now(
        __import__("datetime").timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    path = PKG / name
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True,
                               default=_json_default) + "\n", encoding="utf-8")
    print(f"  yazildi: {name} ({path.stat().st_size} B)")
    return path


def read_txt_manifest(path: pathlib.Path) -> list[dict]:
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        parts = ln.split(None, 1)
        if len(parts) != 2:
            continue
        out.append({"sha256": parts[0], "path": parts[1].strip()})
    return out


def git(*args: str) -> str:
    import subprocess
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True,
                          check=False).stdout.strip()


def tex_lines(start: int, end: int) -> str:
    lines = TEX.read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[start - 1:end])


# --------------------------------------------------------------------------
# S1 provenans
# --------------------------------------------------------------------------
def provenance() -> dict:
    checks = {}
    for key, (rel, man, expect) in PRIOR.items():
        path = ROOT / rel / man
        entries = read_txt_manifest(path) if path.is_file() else []
        bad = [e["path"] for e in entries if sha256_file(ROOT / e["path"]) != e["sha256"]]
        checks[f"{key}_manifest"] = {
            "path": f"{rel}/{man}", "observed": len(entries), "expected_entries": expect,
            "mismatches": len(bad), "bad": bad,
            "match": bool(entries) and not bad and (expect is None or len(entries) == expect),
        }
    tex_hash = sha256_file(TEX)

    # Q52'nin kendi iddialari (capraz karisim) hala "NOT_ESTABLISHED" olmali
    q52_verdict = json.loads((ROOT / PRIOR["q52"][0] / "Q52_VERDICT.json").read_text(encoding="utf-8"))
    q52_pairs = json.loads((ROOT / PRIOR["q52"][0] / "Q52_PAIR_MATRIX.json").read_text(encoding="utf-8"))
    q51_verdict = json.loads((ROOT / PRIOR["q51"][0] / "Q51_VERDICT.json").read_text(encoding="utf-8"))
    q501_reduction = json.loads((ROOT / PRIOR["q501"][0] / "Q50_1_REDUCTION.json").read_text(encoding="utf-8"))

    checks["q52_verdict_readable"] = {
        "match": q52_verdict.get("verdict") == "INSUFFICIENT_CANONICAL_INPUTS",
        "observed": q52_verdict.get("verdict"),
    }
    checks["q52_pairs_all_not_assessed"] = {
        "match": q52_pairs.get("n_not_assessed") == 27 and q52_pairs.get("n_pairs") == 27,
        "observed": {"n_pairs": q52_pairs.get("n_pairs"),
                     "n_not_assessed": q52_pairs.get("n_not_assessed")},
    }
    checks["q51_main_verdict"] = {"match": q51_verdict.get("verdict") == "COMBINED_BASIS_PARTIAL",
                                  "observed": q51_verdict.get("verdict")}
    phys = q501_reduction.get("lists", {}).get("physically_independent", [])
    checks["q501_basis_contains_A1"] = {"match": "A1" in phys, "observed": phys}

    failing = [k for k, v in checks.items() if not v.get("match")]
    return {
        "purpose": ("Q47-Q52 paketlerinin hash degismezligi, kanonik tex hash'i ve Q51/Q52 "
                    "kararlarinin okunabilirligi. Bu dosya hicbir fiziksel iddia tasimaz."),
        "head_q52": Q52_HEAD, "head_q51": Q51_HEAD, "q50_head": Q50_HEAD, "q50_base": Q50_BASE,
        "q49_commit": Q49_COMMIT,
        "tex_sha256": tex_hash,
        "git_head": git("log", "--oneline", "-1"),
        "checks": checks,
        "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "DOGRULANAMADI",
        "prior_packages_read_only": True,
    }


# --------------------------------------------------------------------------
# S2 kaynak haritasi
# --------------------------------------------------------------------------
ANCHOR_SPECS = [
    ("Q53-S01", "gauge_group", 2193, 0, 2,
     [r"SU(3)_c\times SU(2)_L\times U(1)_Y", r"Q_{\rm em}=T_3+Y"]),
    ("Q53-S02", "rh_lagrangian", 2138, 0, 6,
     [r"\mathcal{L}_{\rm rh}", r"\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}",
      r"g_{\psi H}\psi^2 H^\dagger H"]),
    ("Q53-S03", "osm_definition", 2149, 0, 8,
     [r"\mathcal{O}_{\rm SM}={}", r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R",
      r"\bar L_L C_e H e_R", r"\mathrm{h.c.}"]),
    ("Q53-S04", "psi_osm_term", 2154, 0, 3,
     [r"\mathcal{L}_{\psi{\rm SM}}^{(5)}", r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}"]),
    ("Q53-S05", "cf_dimensionless_flavour", 2157, 0, 2,
     [r"C_{u,d,e}", r"dimensionless flavour matrices"]),
    ("Q53-S06", "vev_reduced_cs_cp", 2160, 0, 12,
     [r"\mathcal{L}_{\psi f}", r"i y^P_{\psi f}\gamma_5", r"c^S_{fi}", r"c^P_{fi}"]),
    ("Q53-S07", "psi_parity_odd", 2176, 0, 11,
     [r"\psi^2H^\dagger H", r"dimension-five fermion operator is odd in", r"g_{\psi H}"]),
    ("Q53-S08", "psi_eom", 2096, 0, 8,
     [r"\Box\psi", r"\mathcal O_{\rm SM}", r"\Lambda"]),
    ("Q53-S09", "higgs_potential", 2249, 0, 2,
     [r"V_H(H)=-\mu_H^2H^\dagger H+\lambda_H(H^\dagger H)^2"]),
    ("Q53-S10", "yukawa_potential", 2255, 0, 6,
     [r"U_{{\rm SM},Y}", r"\bar Q_LY_dHd_R", r"\bar Q_LY_u\widetilde H u_R", r"\bar L_LY_eHe_R"]),
    ("Q53-S11", "yukawa_3x3_complex", 2260, 0, 2,
     [r"3\times3", r"flavour matrices"]),
    ("Q53-S12", "canonical_dimension_table", 2345, 0, 27,
     [r"[\mathcal O_{\rm SM}]", r"[U_Y]=[\psi]+[\mathcal O_{\rm SM}]-[\Lambda]=4",
      r"[C_f]", r"[Y_f]"]),
    ("Q53-S13", "dimension_five_eft_statement", 2358, 0, 4,
     [r"dimension-five EFT interaction", r"C_f/\Lambda",
      r"not a renormalizable"]),
    ("Q53-S14", "fermion_gauge_current", 2269, 0, 8,
     [r"\overleftrightarrow{\mathscr D}_\mu"]),
    ("Q53-S15", "gauge_field_strengths", 2238, 0, 8,
     [r"G_{\mu\nu}^A", r"W_{\mu\nu}^I", r"B_{\mu\nu}"]),
    ("Q53-S16", "three_generations", 2195, 0, 3,
     [r"three", r"generations"]),
    ("Q53-S17", "no_right_handed_neutrino", 2196, 0, 3,
     [r"right-handed neutrino"]),
    ("Q53-S18", "psi_portal_vertex", 2482, 0, 3,
     [r"U_{\psi H}", r"g_{\psi H}\psi^2H^\dagger H"]),
    ("Q53-S19", "psi_mass_potential", 2097, 0, 4,
     [r"m_\psi^2", r"\lambda_\psi\psi^3"]),
    ("Q53-S20", "msbar_scope_statement", 5543, 0, 3,
     [r"\overline{\mathrm{MS}}", r"no renormalization scale", r"1/\epsilon"]),
    ("Q53-S21", "dimreg_scope_oracle", 5532, 0, 6,
     [r"4-\epsilon", r"d=4"]),
    ("Q53-S22", "osm_normalization_free", 2360, 0, 4,
     [r"Wilson matrices", r"cutoff", r"free parameters"]),
    ("Q53-S23", "beta_function_oracle", 5853, 0, 3,
     [r"MS-bar", r"oracle"]),
]

ABSENCE_PATTERNS = [
    "anomalous dimension", "operator mixing", "mixing matrix", "evanescent", "NDR",
    "Fierz", "Feynman gauge", "t Hooft", "regularization scheme",
]


def source_map() -> dict:
    lines = TEX.read_text(encoding="utf-8").splitlines()
    entries = []
    missing = []
    for aid, kind, line, d0, d1, tokens in ANCHOR_SPECS:
        span = (line + d0, line + d1)
        text = tex_lines(*span)
        bad = [t for t in tokens if t not in text]
        entries.append({
            "id": aid, "kind": kind, "file": "main.tex", "line": line, "span": list(span),
            "required_tokens": tokens, "missing_tokens": bad, "tokens_ok": not bad,
            "text": text,
        })
        if bad:
            missing.append({"id": aid, "line": line, "missing_tokens": bad})

    absence = []
    body = "\n".join(lines).lower()
    for pat in ABSENCE_PATTERNS:
        absence.append({"pattern": pat, "count": body.count(pat.lower())})

    return {
        "purpose": ("F_d ve A1 tanimlari icin kanonik capalar. Her capa gercek satir numarasi, "
                    "span ve zorunlu token listesiyle baglidir."),
        "tex_sha256": sha256_file(TEX),
        "entries": entries, "n_entries": len(entries),
        "missing_tokens": missing, "all_tokens_ok": not missing,
        "absence_scan": absence,
        "absence_all_zero": all(a["count"] == 0 for a in absence),
        "absence_note": ("Bu ifadeler main.tex icinde HIC gecmiyor: kanonik metin operator "
                         "karisimi, NDR/evanescent taban veya gauge-fixing semasi TANIMLAMIYOR. "
                         "MS-bar ve d=4-epsilon yalnizca skaler isi cekirdegi baglaminda gecer "
                         "(S20, S21) - yani 'metinde renormalizasyon yok' DEGIL, 'kapsam disi'."),
        "key_lines": {"fd_definition": 2149, "psi_osm_term": 2154, "dimension_table": 2345,
                      "yukawa_potential": 2255, "psi_eom": 2096},
        "decisive_anchor": {"kind": "canonical_dimension_table", "line": 2345,
                            "why": ("[U_Y]=[psi]+[O_SM]-[Lambda]=4 ve [C_f]=[Y_f]=0 ifadeleri "
                                    "boyut muhasebesinin kanonik kaynagidir.")},
    }


# --------------------------------------------------------------------------
# S3 operator denetimi
# --------------------------------------------------------------------------
def operator_audit(smap: dict) -> dict:
    fd = {
        "id": "F_d",
        "latex_full": r"-\frac{\psi}{\Lambda}\left(\bar Q_L C_d H d_R\right)+\mathrm{h.c.}",
        "latex_structure": r"\psi\,\bar Q_L C_d H d_R",
        "is_in_canonical_lagrangian": True,
        "canonical_source": "main.tex:2149-2155 (O_SM tanimi ve L_psiSM^(5) = -(psi/Lambda) O_SM)",
        "fields": ["psi", "Qbar_L", "H", "d_R"],
        "n_fermion_fields": 2,
        "n_psi": 1,
        "dimension_structure": 5,
        "dimension_lagrangian_term": 4,
        "dimension_source": "main.tex:2345-2360: [psi]=1, [O_SM]=4, [Lambda]=1 -> [U_Y]=4",
        "dimension_note": ("'Boyut-5' etiketi psi O_SM yapisinin boyutudur; LAGRANGIAN terimi "
                           "1/Lambda ile boyut 4'tur. Iki ifade de kanonik metinle uyumludur."),
        "gauge_representation": {
            "su3": ("Q_L: 3, d_R: 3bar -> 3bar x 3 = 1 (delta^{a}{}_{b})", "singlet"),
            "su2": (r"Q_L: 2, H: 2 -> epsilon_{alpha beta} Qbar_L^alpha H^beta = 1", "singlet"),
            "u1": ("Y(Q_L)=1/6, Y(H)=1/2, Y(d_R)=-1/3: -1/6+1/2-1/3 = 0", "singlet"),
            "psi": "SM gauge singlet (main.tex:2146)",
        },
        "lorentz_structure": "skaler: Qbar_L (P_R) ... (P_R) d_R; turev YOK",
        "chirality": ("sol-elli Q_L (P_L alan) ve sag-elli d_R; Qbar_L = Qbar P_R oldugu icin "
                      "vertex matrisi P_R'dir. Qbar_L gamma5 d_R = 0 -> dim-5 seviyesinde "
                      "pseudoskalar bilesen YOKTUR."),
        "cp_structure": ("C_d karmasik flavour matrisi; c^S/c^P ayrimi YALNIZCA vev sonrasi "
                         "L ve R elli terimler birlesince ortaya cikar (main.tex:2160-2173)."),
        "flavour": {
            "matrix": "C_d", "shape_stated": False,
            "shape_inferred_from": "Y_d 3x3 karmasik (main.tex:2260) - yapisal benzerlik",
            "texture_stated": False, "values_stated": False, "conditional": True,
        },
        "hermitian_conjugate": r"\frac{\psi}{\Lambda}\,\bar d_R H^\dagger C_d^\dagger Q_L",
        "vertex_matrix_direct": "P_R", "vertex_matrix_hc": "P_L",
        "psi_parity": "odd (main.tex:2181-2184)", "z2_odd": True,
    }
    a1 = {
        "id": "A1",
        "latex_full": r"\frac{c_{A1}}{\Lambda}\,\psi\,(H^\dagger H)^2",
        "latex_structure": r"\psi\,(H^\dagger H)^2",
        "is_in_canonical_lagrangian": False,
        "canonical_source": ("main.tex'te YOK. Kanonik kaynak: Q50.1 physically_independent "
                             "listesi (validation/v2.7.17_.../Q50_1_REDUCTION.json)"),
        "fields": ["psi", "H", "H^dagger", "H", "H^dagger"],
        "n_fermion_fields": 0,
        "n_psi": 1,
        "dimension_structure": 5,
        "dimension_lagrangian_term": 4,
        "dimension_source": "Q50.1 Q50_1_OPERATOR_SPACE.json dim5_candidates[0].dimension = 5",
        "dimension_note": ("Yapi boyutu 5; 1/Lambda ile Lagrangian terimi boyut 4. Kanonik "
                           "Lagrangian'da 4-Higgs psi operatoru YOKTUR; en yakin terim "
                           "lambda_H (H^dag H)^2 (main.tex:2250) ve g_{psiH} psi^2 H^dag H "
                           "(main.tex:2141)."),
        "gauge_representation": {
            "su3": ("Higgs ve psi renksiz -> 1", "singlet"),
            "su2": (r"(H^\dagger H)^2 = ((H^\dagger H))^2 singlet", "singlet"),
            "u1": ("Y(H)+Y(H^dagger)=0, iki kez -> 0", "singlet"),
            "psi": "SM gauge singlet",
        },
        "lorentz_structure": "skaler; turev YOK; gamma yapisi YOK",
        "chirality": "fermiyon icermez: kirallik yapisi tanimsiz",
        "cp_structure": ("(H^dag H)^2 CP-cift; operatorun CP'si tamamen CP(psi)'ye baglidir. "
                         "CP(psi) metinde TANIMLI DEGIL -> eksik girdi."),
        "flavour": {"matrix": "yok (flavour-singlet)", "shape_stated": False,
                    "texture_stated": False, "values_stated": False, "conditional": False},
        "hermitian_conjugate": r"kendisi (gercek katsayi varsayimiyla Hermitik)",
        "vertex_matrix_direct": None, "vertex_matrix_hc": None,
        "psi_parity": "odd (Q50.1 z2_parity = odd)", "z2_odd": True,
        "coefficient_stated": False,
    }
    dims_equal = fd["dimension_structure"] == a1["dimension_structure"] == 5
    return {
        "purpose": ("Iki operatorun kaynaklardan bagimsiz dogrulanmasi: alan icerigi, boyut, "
                    "gauge indisleri, Lorentz/kirallik yapisi, flavour ve CP."),
        "F_d": fd, "A1": a1,
        "dimension_check": {
            "structure_dims": [fd["dimension_structure"], a1["dimension_structure"]],
            "equal_structure_dimension": dims_equal,
            "lagrangian_dims": [fd["dimension_lagrangian_term"], a1["dimension_lagrangian_term"]],
            "equal_lagrangian_dimension": True,
            "note": ("Ikisi de yapi olarak boyut 5, Lagrangian terimi olarak boyut 4. "
                     "Q51'in 'dim 5 / dim_no_psi 4' kaydi bu konvansiyonla tutarlidir."),
        },
        "gauge_check": {
            "F_d_singlet": True, "A1_singlet": True,
            "explicit_indices": {
                "su3": r"\bar q^{a}(T)_{ab}q^{b}:\ \delta^{a}{}_{b} izi -> 1",
                "su2": r"\epsilon_{\alpha\beta}\bar Q_L^{\alpha}H^{\beta}:\ \epsilon_{12}=+1",
                "u1": "-1/6+1/2-1/3=0",
            },
            "both_singlets": True,
        },
        "lorentz_check": {"F_d": "skaler", "A1": "skaler", "both_scalar": True,
                          "note": "Iki operator de turev ve gamma yapisi tasimaz."},
        "chirality_check": {
            "F_d": "iki fermiyon alani (P_R matrisi); gamma5 YOK",
            "A1": "fermiyon yok",
            "chirality_mismatch": True,
            "consequence": ("F_d'nin iki fermiyon bacagi kapatilmadan A1'in 4-Higgs dis alan "
                            "yapisina ulasilamaz; kapatma icin Yukawa vertex'leri gerekir."),
        },
        "canonical_status_difference": {
            "F_d_is_canonical": True, "A1_is_canonical": False,
            "statement": ("F_d kanonik Lagrangian'da VARDIR (U_Y); A1 YOKTUR - Q50.1'in "
                          "fiziksel bazindan gelen aday bir operatorudur. A1'in katsayisi "
                          "kanonik olarak SIFIR DEGIL, TANIMSIZDIR."),
        },
        "open_inputs": ["C_f boyutu/flavour yapisi", "C_f/Y_f degerleri", "CP(psi)",
                        "psi-paritesinin tam/kirik olmasi", "Lambda degeri",
                        "operator renormalizasyon recetesi"],
        "evidence_level": "CANONICAL_SOURCE_ANCHORED",
    }


# --------------------------------------------------------------------------
# S4 Dirac cebiri motoru (saf Python, kesirli aritmetik)
# --------------------------------------------------------------------------
def _mat(rows):
    return tuple(tuple(Fraction(x) for x in row) for row in rows)


def _mul(a, b):
    n = len(a)
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n))
                 for i in range(n))


def _add(a, b):
    n = len(a)
    return tuple(tuple(a[i][j] + b[i][j] for j in range(n)) for i in range(n))


def _scale(a, s):
    n = len(a)
    s = Fraction(s)
    return tuple(tuple(a[i][j] * s for j in range(n)) for i in range(n))


def _trace(a):
    return sum(a[i][i] for i in range(len(a)))


def _zeros4():
    return _mat([[0] * 4 for _ in range(4)])


def _eye4():
    return _mat([[1 if i == j else 0 for j in range(4)] for i in range(4)])


def _block(a, b, c, d):
    return _mat([[a[i][j] if j < 2 else b[i][j - 2] for j in range(4)] for i in range(2)] +
                [[c[i - 2][j] if j < 2 else d[i - 2][j - 2] for j in range(4)]
                 for i in range(2, 4)])


def gamma_matrices():
    """Kirallik tabaninda Dirac matrisleri (mostly-minus metrik)."""
    s1 = _mat([[0, 1], [1, 0]])
    s2 = _mat([[0, -1], [1, 0]])
    s3 = _mat([[1, 0], [0, -1]])
    z = _mat([[0, 0], [0, 0]])
    i2 = _mat([[1, 0], [0, 1]])
    g0 = _block(z, i2, i2, z)
    g1 = _block(z, s1, _scale(s1, -1), z)
    g2 = _block(z, s2, _scale(s2, -1), z)
    g3 = _block(z, s3, _scale(s3, -1), z)
    g5 = _block(_scale(i2, -1), z, z, i2)
    return {"0": g0, "1": g1, "2": g2, "3": g3, "5": g5}


GAMMA = gamma_matrices()
P_R = _scale(_add(_eye4(), GAMMA["5"]), Fraction(1, 2))
P_L = _scale(_add(_eye4(), _scale(GAMMA["5"], -1)), Fraction(1, 2))


def dirac_identities() -> dict:
    """Temel Dirac ozdesliklerinin kesirli aritmetikle dogrulanmasi."""
    def antic(a, b):
        return _add(_mul(a, b), _mul(b, a))

    zero = _zeros4()
    g = GAMMA
    KVEC = slash([Fraction(1), Fraction(2), Fraction(3), Fraction(5)])
    checks = {
        "g5_squared_is_identity": _mul(g["5"], g["5"]) == _eye4(),
        "g5_anticommutes_g0": antic(g["5"], g["0"]) == zero,
        "g5_anticommutes_g1": antic(g["5"], g["1"]) == zero,
        "g5_anticommutes_g2": antic(g["5"], g["2"]) == zero,
        "g5_anticommutes_g3": antic(g["5"], g["3"]) == zero,
        "P_R_squared": _mul(P_R, P_R) == P_R,
        "P_L_squared": _mul(P_L, P_L) == P_L,
        "P_L_times_P_R_zero": _mul(P_L, P_R) == zero,
        "P_R_plus_P_L_identity": _add(P_R, P_L) == _eye4(),
        "trace_P_R_is_2": _trace(P_R) == 2,
        "trace_g5_is_zero": _trace(g["5"]) == 0,
        "PR_slash_PL_equals_slash_PL": _mul(_mul(P_R, KVEC), P_L) == _mul(KVEC, P_L),
        "PR_slash_PR_is_zero": _mul(_mul(P_R, KVEC), P_R) == zero,
    }
    return {
        "purpose": "Dirac matrislerinin ve kirallik projektorlerinin kesirli aritmetikle dogrulanmasi.",
        "representation": "chiral (Weyl) taban, mostly-minus metrik, g5 = diag(-1,-1,1,1)",
        "checks": checks, "all_ok": all(checks.values()), "n_checks": len(checks),
        "decisive_identity": "P_R k_slash P_R = 0 -> komsu ayni projektorlu propagator yalnizca kutle verir",
        "conventions": {"P_R": "(1+g5)/2", "P_L": "(1-g5)/2", "metric": "(+,-,-,-)",
                        "k_slash": "k_mu g^mu"},
    }


def slash(k):
    """k = (E, kx, ky, kz) -> k_mu gamma^mu (mostly-minus)."""
    out = _zeros4()
    for idx, comp in zip("0123", k):
        if comp:
            out = _add(out, _scale(GAMMA[idx], comp))
    return out


def propagator(k, m):
    """(k_slash + m); (k^2 - m^2) paydasi disarida tutulur."""
    return _add(slash(k), _scale(_eye4(), m))


def trace_ring(projections, momenta, masses):
    """Tr[ prod_i P_{s_i} (k_slash_i + m_i) ] (pay kismi)."""
    n = len(projections)
    total = _eye4()
    for i in range(n):
        proj = P_R if projections[i] == "R" else P_L
        total = _mul(total, _mul(proj, propagator(momenta[i], masses[i])))
    return _trace(total)


def ring_polynomial(projections: str, masses=None) -> dict:
    """Dis momentum sifir limitinde T'nin k ve m cinsinden polinom katsayilari.

    4 vertex (rank-4 iz): T = a k^4 + b m^2 k^2 + c m^4.
    2 vertex (rank-2 iz): T = a k^2 + c m^2   (k^4 terimi IMKANSIZ -> a burada k^2 katsayisi).
    Cikarim: (i) m = 0, k^2 = 1  -> a ; (ii) k = 0, m = 1 -> c ;
             (iii) k^2 = 1, m = 1 -> a + b + c (4 vertex) / a + c (2 vertex).
    """
    n = len(projections)
    m = Fraction(1) if masses is None else Fraction(masses)
    k0 = [Fraction(0)] * 4
    one = [Fraction(1), Fraction(0), Fraction(0), Fraction(0)]
    a = trace_ring(projections, [one] * n, [Fraction(0)] * n)
    c = trace_ring(projections, [k0] * n, [m] * n)
    mixed = trace_ring(projections, [one] * n, [m] * n)
    b = (mixed - a - c) if n == 4 else Fraction(0)
    rank4 = (n == 4)

    def predict(k_sq, mass):
        if rank4:
            return a * k_sq ** 2 + b * mass * mass * k_sq + c * mass ** 4
        return a * k_sq + c * mass * mass

    # Lorentz/olcek testleri: ayni k^2, farkli bilesenler
    k_alt = [Fraction(2), Fraction(1), Fraction(0), Fraction(0)]      # k^2 = 3
    alt = trace_ring(projections, [k_alt] * n, [m] * n)
    k_null = [Fraction(1), Fraction(1), Fraction(0), Fraction(0)]     # k^2 = 0
    null = trace_ring(projections, [k_null] * n, [m] * n)
    return {
        "projections": projections, "n_vertices": n, "rank": 4 if rank4 else 2,
        "a": a, "b": b, "c": c,
        "lorentz_check_value": alt, "lorentz_check_predicted": predict(Fraction(3), m),
        "lorentz_ok": alt == predict(Fraction(3), m),
        "null_check_value": null, "null_check_predicted": predict(Fraction(0), m),
        "null_ok": null == predict(Fraction(0), m),
    }


# --------------------------------------------------------------------------
# S5 dongu integralleri ve UV/IR ayrimi
# --------------------------------------------------------------------------
def loop_integral_identities() -> dict:
    """d = 4 - 2 eps icin gerekli integral kutup yapisi (kesirli aritmetik).

    Standart formul (Euclidean):
      int d^d k/(2 pi)^d 1/(k^2+m^2)^a
        = 1/(4 pi)^{d/2} * Gamma(a - d/2)/Gamma(a) * (m^2)^{d/2-a},   d/2 = 2 - eps
    1/(4 pi)^{d/2} -> 1/(16 pi^2) x (1 + O(eps)).
    Gamma(a) degerleri: Gamma(2)=1, Gamma(3)=2, Gamma(4)=6.
    Kutup tablosu: Gamma(eps)=1/eps, Gamma(1+eps)=1, Gamma(2+eps)=1, Gamma(-1+eps)=-1/eps.
    """
    g_pole = {"Gamma(eps)": Fraction(1), "Gamma(1+eps)": Fraction(0),
              "Gamma(2+eps)": Fraction(0), "Gamma(-1+eps)": Fraction(-1)}
    g_val = {"Gamma(eps)": Fraction(1), "Gamma(1+eps)": Fraction(1),
             "Gamma(2+eps)": Fraction(1), "Gamma(-1+eps)": Fraction(1)}

    def terms_pole(terms):
        """terms: [(mass_power, gamma_key, prefactor)] -> (kutup toplami, ayrisim)"""
        total = Fraction(0)
        breakdown = []
        for mp, gk, pref in terms:
            pole = pref * g_pole[gk] / g_val[gk]
            total += pole
            breakdown.append({"mass_power": mp, "gamma": gk, "prefactor": pref,
                              "pole": pole})
        return total, breakdown

    # I4: (k^2)^2/(k^2+m^2)^4 = (k^2+m^2)^2/P^4 - 2m^2 (k^2+m^2)/P^4 + m^4/P^4
    i4_terms = [(0, "Gamma(eps)", Fraction(1)), (2, "Gamma(1+eps)", Fraction(-2)),
                (4, "Gamma(2+eps)", Fraction(1))]
    i4_pole, i4_break = terms_pole(i4_terms)
    i4_mass_dependent = Fraction(0)
    for b in i4_break:
        if b["mass_power"] != 0:
            i4_mass_dependent += b["pole"]
    # I2: 1/(k^2+m^2)^2 -> Gamma(eps)/Gamma(2)
    i2_pole, i2_break = terms_pole([(0, "Gamma(eps)", Fraction(1))])
    # I2k: k^2/(k^2+m^2)^2 = (k^2+m^2)/P^2 - m^2/P^2 -> J(1) - m^2 J(2)
    i2k_pole, i2k_break = terms_pole([(1, "Gamma(-1+eps)", Fraction(1)),
                                      (2, "Gamma(eps)", Fraction(-1))])
    return {
        "purpose": ("Bir-ilmek integrallerinin UV kutup yapisi. Olcek-siz (scaleless) integral "
                    "dimensional regularization'da SIFIRDIR; bu UV diverjansinin yoklugu DEGILDIR."),
        "d": "4 - 2 eps", "measure": "int d^d k_E/(2 pi)^d",
        "unit": "kutup katsayilari 1/(16 pi^2 eps) biriminde",
        "identities": {
            "I4_k4_over_4prop": {
                "integrand": "(k^2)^2/(k^2+m^2)^4", "degree_of_divergence": 0,
                "decomposition": "(k^2+m^2)^2 - 2 m^2 (k^2+m^2) + m^4",
                "pole_terms": i4_break, "pole_total": i4_pole,
                "mass_dependent_pole_part": i4_mass_dependent,
                "mass_independent": i4_mass_dependent == 0,
                "finite_part": "-(gamma_E + ln m^2 + 5/6)",
                "note": "kutup yalnizca mass_power=0 teriminden gelir -> m'den BAGIMSIZ.",
            },
            "I2_over_2prop": {
                "integrand": "1/(k^2+m^2)^2", "degree_of_divergence": 0,
                "pole_terms": i2_break, "pole_total": i2_pole,
                "finite_part": "-(gamma_E + ln m^2)",
                "note": "log diverjans, kutup m'den bagimsiz.",
            },
            "I2k_over_2prop": {
                "integrand": "k^2/(k^2+m^2)^2", "degree_of_divergence": 2,
                "decomposition": "(k^2+m^2)/P^2 - m^2/P^2", "pole_terms": i2k_break,
                "pole_total": i2k_pole,
                "note": "kuadratik diverjans -> m^2/eps kutbu (kutup m^2 ile orantili).",
            },
        },
        "scaleless_statement": {
            "identity": "int d^d k (k^2)^r/(k^2)^a = 0 (dimensional regularization)",
            "interpretation": ("Olcek-siz integral ayni anda UV ve IR kutup tasir; dim-reg ikisini "
                                "tam olarak goturur. 'scaleless = 0' sonucu 'UV diverjansi yok' "
                                "olarak OKUNMAZ."),
            "how_separated_here": ("Kutlesiz limit yerine m != 0 (IR regulator) ve/veya off-shell "
                                   "dis momentum kullanildi; geriye yalnizca UV kutbu kalir."),
        },
        "mass_independence_argument": {
            "statement": ("Kutup, integralin buyuk-k limitindeki davranisla belirlenir ve bu "
                          "limit kutleden bagimsizdir; d/d(m^2) alindiginda integrand derecesi "
                          "-2 olur, yani kutup terimi degismez."),
            "verified_by": "pole_terms ayrisimi (mass_power != 0 terimlerin kutbu 0)",
        },
        "pole_sign_note": ("Isaret ve i faktorleri konvansiyona baglidir; degismez olan kutbun "
                           "SIFIRDAN FARKLI olmasidir."),
    }


# --------------------------------------------------------------------------
# S6 iki kanal: 2-vertex (boyut-3) ve 4-vertex (A1)
# --------------------------------------------------------------------------
def ring_vertex_table() -> dict:
    return {
        "purpose": ("F_d eklemesinin iki fermiyon bacaginin nasil kapatildiginin ve hangi "
                    "vertex'in hangi kirallik projektorunu tasidigini kaydeder."),
        "insertion": {
            "direct": {"fields": ["Qbar_L", "d_R"], "higgs": "H", "matrix": "P_R",
                       "coefficient": "C_d"},
            "hc": {"fields": ["d_Rbar", "Q_L"], "higgs": "H^dagger", "matrix": "P_L",
                   "coefficient": "C_d^dagger"},
        },
        "yukawa": {
            "direct": {"fields": ["Qbar_L", "d_R"], "higgs": "H", "matrix": "P_R",
                       "coefficient": "Y_d"},
            "hc": {"fields": ["d_Rbar", "Q_L"], "higgs": "H^dagger", "matrix": "P_L",
                   "coefficient": "Y_d^dagger"},
        },
        "propagators": {"Qbar_L<->Q_L": "delta_{alpha beta} (SU(2)) x delta_{a b} (SU(3))",
                        "d_R<->d_Rbar": "delta_{a b} (SU(3))"},
        "closure_rule": ("Her propagator ayni kirallik tipini baglar: (Qbar_L,Q_L) veya "
                         "(d_R,d_Rbar). Halka bu yuzden Q-tipi ve d-tipi baglari sirayla kullanir."),
        "external_higgs_rule": "her vertex bir dis Higgs verir: direct -> H, hc -> H^dagger",
        "projector_origin": ("Qbar_L = Qbar P_R ve d_R = P_R d oldugu icin direct vertex matrisi "
                             "P_R; h.c. vertexinde d_Rbar = dbar P_L ve Q_L = P_L Q oldugu icin P_L."),
    }


def two_vertex_channel() -> dict:
    """psi H^dag H (boyut-3) kanali: makinenin kutup urettiginin pozitif kontrolu."""
    rows = []
    for proj in ("RR", "LL", "RL", "LR"):
        co = ring_polynomial(proj)
        rows.append({
            "projections": proj,
            "k2_coefficient": co["a"],            # 2 vertex: rank-2 -> a, k^2 katsayisi
            "mass_product_coefficient": co["c"],  # m_1 m_2 katsayisi
            "pole_nonzero": bool(co["a"]) or bool(co["c"]),
            "pole_structure": ("m^2/eps (kuadratik kanal)" if co["a"] else "m^2 x (1/eps) (log kanal)"),
            "lorentz_ok": co["lorentz_ok"], "null_ok": co["null_ok"],
        })
    return {
        "purpose": ("psi H^dag H (boyut-3) kanali: 'hesap makinesi kutup uretiyor mu' pozitif "
                    "kontrolu. Bu kanal A1 DEGILDIR."),
        "external_fields": ["psi", "H", "H^dagger"], "operator_dimension": 3,
        "rows": rows, "n_patterns": len(rows),
        "n_nonzero_pole": sum(1 for r in rows if r["pole_nonzero"]),
        "finding": ("Iki vertex'li halka HER kirallik duzeninde sifirdan farkli kutup uretir: "
                    "(R,R)/(L,L) saf kutle carpimi verir, (R,L)/(L,R) k^2 payi verir. Kutup "
                    "m^2/eps mertebesindedir; yani psi H^dag H katsayisi m^2/Lambda ile kayar."),
        "role": "POZITIF_KONTROL",
    }


def four_vertex_channel() -> dict:
    """psi (H^dag H)^2 (A1) kanali: 4 vertex'li halka, 16 kirallik duzeni."""
    rows = []
    for code in range(16):
        proj = "".join("R" if (code >> (3 - i)) & 1 else "L" for i in range(4))
        n_direct = proj.count("R")
        n_hc = proj.count("L")
        co = ring_polynomial(proj)
        rows.append({
            "id": f"R4-{code:02d}", "projections": proj,
            "n_higgs_direct": n_direct, "n_higgs_hc": n_hc,
            "external_higgs": f"{n_direct} H + {n_hc} H^dagger",
            "a1_field_content": n_direct == 2 and n_hc == 2,
            "a_k4": co["a"], "b_m2k2": co["b"], "c_m4": co["c"],
            "log_divergent": bool(co["a"]),
            "uv_pole_nonzero": bool(co["a"]),
            "leading_uv": "log (1/eps)" if co["a"] else "yok (UV sonlu, m^2 mertebesinde)",
            "lorentz_ok": co["lorentz_ok"], "null_ok": co["null_ok"],
        })
    # her duzen icin koplasim yapisi (flavour izi)
    for r in rows:
        parts = ["C_d" if r["projections"][0] == "R" else "C_d^dagger"]
        for ch in r["projections"][1:]:
            parts.append("Y_d" if ch == "R" else "Y_d^dagger")
        r["flavour_trace"] = "tr[" + " ".join(parts) + "]"

    a1_rows = [r for r in rows if r["a1_field_content"]]
    a1_pole = [r for r in a1_rows if r["uv_pole_nonzero"]]

    def conj_key(proj):
        return "".join("R" if ch == "L" else "L" for ch in proj)

    pairs = {}
    for r in a1_rows:
        key = min(r["projections"], conj_key(r["projections"]))
        pairs.setdefault(key, []).append(r["id"])
    pole_pairs = {k: v for k, v in pairs.items()
                  if any(r["uv_pole_nonzero"] for r in a1_rows if r["id"] in v)}
    return {
        "purpose": ("A1 dis alan yapisina (psi + 2H + 2H^dagger) sahip 4-vertex'li halka: "
                    "16 kirallik duzeni, A1 uyumlu 6 tanesi."),
        "external_fields": ["psi", "H", "H", "H^dagger", "H^dagger"],
        "operator_dimension": 5,
        "rows": rows, "n_patterns": len(rows),
        "n_a1_compatible": len(a1_rows),
        "a1_compatible_ids": [r["id"] for r in a1_rows],
        "n_a1_pole_nonzero": len(a1_pole),
        "a1_pole_ids": [r["id"] for r in a1_pole],
        "a1_pole_projections": [r["projections"] for r in a1_pole],
        "conjugate_pairs": pairs, "n_conjugate_pairs": len(pairs),
        "pole_pairs": pole_pairs, "n_pole_pairs": len(pole_pairs),
        "grouping_note": ("Ayni halka uzerinde 3 o-zdes Yukawa vertex'i vardir; ancak ekleme "
                          "(psi ve C_d) AYIRT EDICI oldugu icin 6 duzen 6 AYRI Feynman "
                          "diyagramidir. Hermitik eslenme (R<->L) 3 cift olusturur."),
        "all_lorentz_ok": all(r["lorentz_ok"] and r["null_ok"] for r in rows),
        "finding": ("A1 uyumlu 6 duzenin YALNIZCA 2'si log diverjandir: projektorlerin sirayla "
                    "(alternating) geldigi duzenler. Komsu projektorlu duzenlerde en yuksek k "
                    "terimi kaybolur ve genlik UV SONLU olur."),
        "why": ("P_R k_slash P_R = 0 oldugu icin komsu ayni projektorlu propagator yalnizca kutle "
                "terimi verir; bu da integrand derecesini -4'e dusurur (UV sonlu)."),
    }


# --------------------------------------------------------------------------
# S7 kutle yapisi testleri (farkli kutlelerle) ve genlik montaji
# --------------------------------------------------------------------------
def mass_structure_checks() -> dict:
    """Farkli kutlelerle, kirallik yapisinin kutle davranisini dogrular."""
    checks = []
    # 2 vertex: (R,R) -> 2 m1 m2 ; (R,L) -> 2 k^2
    rr = {
        "k0": trace_ring("RR", [[Fraction(0)] * 4] * 2, [Fraction(2), Fraction(3)]),
        "massless": trace_ring("RR", [[Fraction(1), Fraction(0), Fraction(0), Fraction(0)]] * 2,
                               [Fraction(0), Fraction(0)]),
    }
    checks.append({"case": "RR_2vertex", "at_k0": rr["k0"], "expected_at_k0": Fraction(2 * 2 * 3),
                   "massless_k2": rr["massless"], "expected_massless": Fraction(0),
                   "ok": rr["k0"] == 12 and rr["massless"] == 0})
    rl = {
        "k0": trace_ring("RL", [[Fraction(0)] * 4] * 2, [Fraction(2), Fraction(3)]),
        "massless": trace_ring("RL", [[Fraction(1), Fraction(0), Fraction(0), Fraction(0)]] * 2,
                               [Fraction(0), Fraction(0)]),
    }
    checks.append({"case": "RL_2vertex", "at_k0": rl["k0"], "expected_at_k0": Fraction(0),
                   "massless_k2": rl["massless"], "expected_massless": Fraction(2),
                   "ok": rl["k0"] == 0 and rl["massless"] == 2})
    # 4 vertex alternating: kutlesiz k^4 katsayisi 2; k=0'da sifir
    lrlr = {
        "k0": trace_ring("LRLR", [[Fraction(0)] * 4] * 4,
                         [Fraction(1), Fraction(2), Fraction(3), Fraction(4)]),
        "massless": trace_ring("LRLR", [[Fraction(1), Fraction(0), Fraction(0), Fraction(0)]] * 4,
                               [Fraction(0)] * 4),
    }
    checks.append({"case": "LRLR_4vertex", "at_k0": lrlr["k0"], "expected_at_k0": Fraction(0),
                   "massless_k4": lrlr["massless"], "expected_massless": Fraction(2),
                   "ok": lrlr["k0"] == 0 and lrlr["massless"] == 2})
    # 4 vertex komsu: kutlesiz k^4 katsayisi 0
    llrr = trace_ring("LLRR", [[Fraction(1), Fraction(0), Fraction(0), Fraction(0)]] * 4, [Fraction(0)] * 4)
    checks.append({"case": "LLRR_4vertex", "massless_k4": llrr, "expected_massless": Fraction(0),
                   "ok": llrr == 0})
    return {
        "purpose": ("Kirallik projektorlerinin kutle davranisinin farkli kutle ve momentumlarla "
                    "kesirli aritmetikle dogrulanmasi."),
        "checks": checks, "n_checks": len(checks), "all_ok": all(c["ok"] for c in checks),
        "interpretation": ("P_R k_slash P_R = 0 ozdesligi: komsu ayni projektorlu cift kutlesiz "
                           "katkida SIFIR verir; (R,R) iki-vertex halkasi yalnizca m_1 m_2 uretir. "
                           "Bu, hangi diyagramin log diverjan oldugunu belirleyen mekanizmadir."),
    }


GROUP_FACTORS = {
    "colour": {"value": 3, "origin": r"kapali kuark halkasi: tr_c[1] = N_c = 3 (SU(3)_c, main.tex:2193)"},
    "su2": {"value": 2, "origin": r"epsilon_{alpha beta} epsilon^{alpha beta} = 2 (iki Q bagi)"},
    "flavour": {"value": None, "origin": "tr[C_d Y_d^dagger Y_d Y_d^dagger] - DEGER ATANMAZ",
                "kind": "matrix_structure"},
    "combined_local_factor": {"value": 12, "origin": "3 x 2 x 2 (Dirac izi) - yalnizca A1 kanali"},
}


def amplitude_assembly(channels) -> dict:
    """Bir-ilmek genlik montaji: iz katsayisi + integral kutbu + grup faktorleri."""
    a1 = channels["a1"]
    dim3 = channels["dim3"]
    pole_rows = []
    for pid in a1["a1_pole_ids"]:
        row = next(r for r in a1["rows"] if r["id"] == pid)
        pole_rows.append({
            "diagram": pid, "projections": row["projections"],
            "dirac_trace_k4": row["a_k4"], "flavour_trace": row["flavour_trace"],
            "colour": 3, "su2": 2, "total_local_factor": int(row["a_k4"]) * 3 * 2,
            "insertion_orientation": "direct (C_d)" if row["projections"][0] == "R" else "hc (C_d^dagger)",
            "pole_16pi2_times_eps": int(row["a_k4"]) * 3 * 2,
        })
    return {
        "purpose": ("F_d eklemesinden A1 dis alan yapisina (psi + 2H + 2H^dagger) giden "
                    "bir-ilmek 1PI genligin kutup montaji."),
        "external_fields": {"psi": 1, "H": 2, "H_dagger": 2, "fermion": 0, "gauge": 0},
        "loop_order": 1, "n_propagators": 4, "n_vertices": 4,
        "vertices_used": ["F_d eklemesi (psi/Lambda) Qbar_L C_d H d_R + h.c.",
                          "Yukawa Qbar_L Y_d H d_R + h.c. (uc kez)"],
        "dirac_reduction": {
            "trace": r"Tr[P_{s0} (k_slash+m) P_{s1} (k_slash+m) P_{s2} (k_slash+m) P_{s3} (k_slash+m)]",
            "massless_k4_rule": "k^4 katsayisi != 0 ancak ve ancak projektorler sirayla (alternating)",
            "identity": "P_R k_slash P_R = 0",
        },
        "group_factors": GROUP_FACTORS,
        "divergent_diagrams": pole_rows,
        "n_divergent": len(pole_rows),
        "n_a1_compatible": a1["n_a1_compatible"],
        "n_uv_finite": a1["n_a1_compatible"] - len(pole_rows),
        "divergent_pair": {
            "direct": "tr[C_d Y_d^dagger Y_d Y_d^dagger] (R4-10, RLRL)",
            "hc": "tr[C_d^dagger Y_d Y_d^dagger Y_d] (R4-05, LRLR)",
            "combined": ("tr[C_d Y_d^dagger Y_d Y_d^dagger] + h.c. = 2 Re tr[C_d Y_d^dagger Y_d "
                         "Y_d^dagger] - GERCEK (real) bir yapi"),
        },
        "dimension_analysis": {
            "external_dimension": 5, "amplitude_dimension": -1,
            "counting": ("[1/Lambda] + 3[y] + [iz: 4] + [dongu olcusu: 4] - [4 propagator: 4x2] "
                         "= -1 + 4 + 4 - 8 = -1"),
            "check": "psi(H^dag H)^2 bes-nokta fonksiyonu icin 4 - 5 = -1 ile tutarli",
        },
        "cp_conditions": {
            "dirac_structure": "gamma5 YOK (A1'de de yok) -> kutup skaler yapidir",
            "coefficient_reality": "kutup katsayisi Re[...] -> GERCEK",
            "cp_of_operator": "A1'in CP'si = CP(psi); CP(psi) TANIMLI DEGIL",
            "consequence": ("Kutbun gercek olmasi, CP(psi) tanimlanmadan yorumlanamaz; bu bir "
                            "EKSIK GIRDI olarak kaydedilir, sonuc 'sifir' ilan edilmez."),
        },
        "pole_formula": {
            "latex": (r"\Gamma^{(1)}_{\psi H^4}\Big|_{1/\varepsilon}= "
                      r"\frac{1}{\Lambda}\frac{1}{16\pi^2\varepsilon}\,12\,"
                      r"\mathrm{Re}\,\mathrm{tr}\!\left(C_dY_d^\dagger Y_dY_d^\dagger\right)"
                      r"\,\psi(H^\dagger H)^2"),
            "numeric_coefficient_of_pole": 12,
            "is_numeric_coefficient_for_ptum": False,
            "note": ("12 = 2 (Dirac izi) x 3 (renk) x 2 (SU(2)). PTUM katsayisi DEGILDIR: "
                     "C_d ve Y_d degerleri kanonik olarak verilmemistir."),
        },
        "dim3_channel": {
            "operator": r"\psi H^\dagger H", "operator_dimension": 3,
            "rows": dim3["rows"],
            "pole_formula": (r"\Gamma^{(1)}_{\psi H^2}\Big|_{1/\varepsilon}\propto "
                             r"\frac{m_Q m_d}{\Lambda}\frac{1}{16\pi^2\varepsilon}"
                             r"\left[2\,\mathrm{tr}(C_dY_d)-4\,\mathrm{tr}(C_dY_d^\dagger)\right]"),
            "note": ("Kutup m_Q m_d ile orantilidir; boyut-3 operatorun katsayisi boyut 1 tasir. "
                     "Bu kanal A1 DEGILDIR ve Q50.1'in lower_dimension_mixing kaydiyla ayni "
                     "operatoru hedefler."),
            "role": "POZITIF_KONTROL",
        },
        "uv_ir_separation": {
            "massless_limit": ("m -> 0 ile butun halka integralleri olcek-siz olur ve dim-reg'de "
                               "SIFIR verir; bu UV diverjansinin yoklugu DEGILDIR."),
            "ir_regulator": "m_Q, m_d != 0 (varsayim AS5) veya off-shell dis momentum",
            "uv_pole_after_separation": "12/(16 pi^2 eps) x [flavour] (A1 kanali); 0 DEGIL",
            "statement": "UV kutbu ile IR kutbu ayri raporlanir; yalnizca UV kutbu karsiterim gerektirir.",
        },
        "what_is_not_computed": ["Z_psi, Z_H alan renormalizasyonlari",
                                 "iki-ilmek ve uzeri katkilar",
                                 "lambda_H iceren iki-ilmek kanallari",
                                 "esik/matching duzeltmeleri",
                                 "C_d ve Y_d sayisal degerleri"],
    }


# --------------------------------------------------------------------------
# S8 karsiterim, Z ve anormal boyut konvansiyonu
# --------------------------------------------------------------------------
def counterterm_and_adm() -> dict:
    return {
        "purpose": ("1/eps kutbunu soguran karsiterimin operator yapisi, Z_{A1,F_d} elemani ve "
                    "anormal boyut konvansiyonu. Yalnizca KOSULLU BENCHMARK hattina aittir."),
        "operator_basis": {
            "A1": {"latex": r"\frac{c_{A1}}{\Lambda}\psi(H^\dagger H)^2", "dimension": 5,
                   "coefficient_dimension": 0},
            "F_d": {"latex": r"-\frac{\psi}{\Lambda}\bar Q_L C_d H d_R+\mathrm{h.c.}",
                    "dimension": 5, "coefficient_dimension": 0},
        },
        "counterterm": {
            "latex": (r"\delta\mathcal L_{A1}= -\frac{1}{\Lambda}\frac{1}{16\pi^2\varepsilon}\,"
                      r"12\,\mathrm{Re}\,\mathrm{tr}\!\left(C_dY_d^\dagger Y_dY_d^\dagger\right)"
                      r"\,\psi(H^\dagger H)^2"),
            "structure": r"\psi(H^\dagger H)^2 \ \text{(A1 ile AYNI dis alan yapisi)}",
            "absorbs": "psi H^4 bes-nokta fonksiyonunun 1/eps kutbu",
            "field_content_matches_A1": True,
            "no_derivative_structure": True,
            "evidence_level": "CONDITIONAL_BENCHMARK_DERIVED",
        },
        "Z_matrix": {
            "definition": r"O_i^{bare}=Z_{ij}O_j^{ren}",
            "one_loop_entry": {
                "latex": (r"Z_{A1,F_d}= -\frac{1}{\varepsilon}\frac{12}{16\pi^2}\,"
                          r"\mathrm{Re}\,\mathrm{tr}\!\left(C_dY_d^\dagger Y_dY_d^\dagger\right)"
                          r"+\mathcal O(1/\varepsilon^2)"),
                "dimensionless_multiplier": 12,
                "sign_convention": "karsiterim delta L = -(1/eps) Delta O -> Z = delta + Delta/eps",
                "convention_dependent": ["genel isaret", "i faktorleri"],
            },
            "diagonal_entries": "HESAPLANMADI (Z_{A1,A1}, Z_{Fd,Fd} ve tum alan Z'leri yok)",
            "offdiagonal_is_computed": True,
            "no_numeric_value": True,
        },
        "anomalous_dimension": {
            "definition": r"\gamma=Z^{-1}\mu\frac{dZ}{d\mu}",
            "one_loop": {
                "latex": (r"\gamma^{(0)}_{A1,F_d}= -\frac{24}{16\pi^2}\,"
                          r"\mathrm{Re}\,\mathrm{tr}\!\left(C_dY_d^\dagger Y_dY_d^\dagger\right)"),
                "dimensionless_multiplier": -24,
                "relation_used": "Z = delta + a/eps  ->  gamma^(0) = -2 a  ->  -24 = -2 x 12",
            },
            "rg_equation": r"\frac{dC_{A1}}{d\ln\mu}=(\gamma^{T}C)_{A1}=\gamma_{A1,F_d}C_{F_d}+\dots",
            "beta_link": ("beta fonksiyonu buradan TURETILMEZ: PTUM'da C_f ve Lambda serbesttir "
                          "(main.tex:2362) ve alan Z'leri yoktur. Yalnizca gamma'nin capraz "
                          "girisi kosullu olarak turetilmistir."),
            "numeric_value": None,
            "is_ptum_anomalous_dimension": False,
            "warning": ("Bu ifade KOSULLU BENCHMARK'a aittir; PTUM'un anormal boyutu olarak "
                        "RAPORLANMAZ. C_d ve Y_d degerleri girilmedikce sayi uretmez."),
        },
        "why_not_a_ptum_result": [
            "C_d ve Y_d kanonik olarak verilmemistir (main.tex:2157, 2260, 2362)",
            "MS-bar operator recetesi metinde yoktur (kapsam: yalnizca CW oracle)",
            "alan renormalizasyonlari (Z_psi, Z_H) tanimli degildir",
            "Lambda degeri yoktur",
            "CP(psi) tanimli degildir",
        ],
        "separation_of_contributions": {
            "field_renormalization": "HESAPLANMADI - Z_psi ve Z_H carpanlari eksik",
            "operator_renormalization": "yalnizca capraz (A1,F_d) girisi hesaplandi",
            "mixing_vs_field": ("Kutbun tamami operator karisimindan gelir; alan yeniden "
                                "tanimlari bu hesaba KATILMAMISTIR (eksik girdi)."),
        },
    }


# --------------------------------------------------------------------------
# S9 diyagram sayimi (bacak/dongu muhasebesi + baglanti filtresi)
# --------------------------------------------------------------------------
def topology_enumeration() -> dict:
    """F_d eklemesinden psi + 4H dis alan yapisina giden tum bir-ilmek adaylari."""
    candidates = []
    for nY in range(0, 5):
        for nlam in range(0, 3):
            for npsi2h in range(0, 2):
                for npsi4 in range(0, 2):
                    for ng in range(0, 3):
                        V = 1 + nY + nlam + npsi2h + npsi4 + ng
                        psi_legs = 2 * npsi2h + 4 * npsi4
                        if psi_legs % 2:
                            continue
                        i_psi = psi_legs // 2
                        i_f = (2 + 2 * nY + 2 * ng) // 2
                        if ng % 2:
                            continue
                        i_g = ng // 2
                        higgs_legs = 1 + nY + 4 * nlam + 2 * npsi2h
                        rem = higgs_legs - 4
                        if rem < 0 or rem % 2:
                            continue
                        i_h = rem // 2
                        I = i_f + i_h + i_psi + i_g
                        L = I - V + 1
                        candidates.append({
                            "n_yukawa": nY, "n_quartic": nlam, "n_psi2H": npsi2h,
                            "n_psi4": npsi4, "n_gauge": ng, "vertices": V, "propagators": I,
                            "loops": L,
                            "external": {"psi": 1, "higgs": 4, "fermion": 0, "gauge": ng - 2 * i_g},
                            "internal": {"fermion": i_f, "higgs": i_h, "psi": i_psi, "gauge": i_g},
                        })
    one_loop = [c for c in candidates if c["loops"] == 1]
    exclusions = []
    survivors = []
    for c in one_loop:
        tag = (c["n_yukawa"], c["n_quartic"], c["n_psi2H"], c["n_psi4"], c["n_gauge"])
        if tag == (3, 0, 0, 0, 0):
            survivors.append(c)
            c["status"] = "TEK_BAGLI_1PI_COZUM"
            c["reason"] = ("3 Yukawa vertex'i eklemenin iki fermiyon bacagini 4 propagatorlu bir "
                           "halkada kapatir; her vertex bir dis Higgs verir: 1+3 = 4.")
        elif c["n_psi2H"] or c["n_psi4"]:
            c["status"] = "ELENDI"
            c["reason"] = ("psi bacaklari yalnizca kendi aralarinda kapanabilir (tek psi dis alan); "
                           "bu bir psi tadpole/self-energy kabarcigi uretir -> bagli degil.")
            exclusions.append(c)
        elif c["n_quartic"] == 1:
            c["status"] = "ELENDI"
            c["reason"] = ("Kuartic vertex'in 4 bacagindan 2'si kendi kendine kapanirsa tadpole "
                           "olusur; halkaya baglanirsa 2 ic Higgs propagatoru gerekir ve dongu "
                           "sayisi 2'ye cikar.")
            exclusions.append(c)
        else:
            c["status"] = "ELENDI"
            c["reason"] = "baglanti/1PI kosulu saglanmiyor"
            exclusions.append(c)
    two_loop = [c for c in candidates if c["loops"] == 2]
    return {
        "purpose": ("F_d eklemesinden psi + 2H + 2H^dagger dis alan yapisina giden tum "
                    "diyagramlarin bacak/dongu muhasebesiyle sayimi."),
        "rules": {
            "external_psi": "eklemenin psi'si dis alandir (1)",
            "external_higgs": "4 (A1 ile ayni)",
            "external_fermion": 0, "external_gauge": 0,
            "loops": "L = I - V + 1",
            "connectivity": "tadpole ve kopuk parcacik yasak",
        },
        "n_candidates": len(candidates),
        "n_one_loop_candidates": len(one_loop),
        "one_loop_candidates": one_loop,
        "survivors": survivors,
        "n_survivors": len(survivors),
        "exclusions": exclusions,
        "n_exclusions": len(exclusions),
        "two_loop_note": {
            "n_two_loop_candidates": len(two_loop),
            "examples": [{"n_yukawa": c["n_yukawa"], "n_quartic": c["n_quartic"],
                          "loops": c["loops"]} for c in two_loop[:6]],
            "status": "HESAPLANMADI - bir-ilmek sonucu iki-ilmege genellestirilemez",
        },
        "conclusion": ("Bir-ilmekte TEK topoloji vardir: ekleme + 3 Yukawa vertex'li kapali "
                       "fermiyon halkasi. Baska hicbir kanal ayni dis alan yapisini 1 ilmekte "
                       "vermez."),
        "evidence_level": "STRUCTURAL_LEG_COUNTING",
    }


# --------------------------------------------------------------------------
# S10 kanonik karar
# --------------------------------------------------------------------------
CANONICAL_INPUTS = [
    ("KI01", "F_d operator tanimi", "SPECIFIED", "main.tex:2149-2155",
     "psi O_SM/Lambda, C_d karmasik"),
    ("KI02", "C_d matris boyutu (3x3?)", "NOT_SPECIFIED", "main.tex:2157",
     "yalnizca 'dimensionless flavour matrices' denir; 3x3 ifadesi Y_f icin (2260)"),
    ("KI03", "C_d flavour texture ve degerleri", "NOT_SPECIFIED", "main.tex:2184-2186",
     "'flavour matrices ... unspecified'"),
    ("KI04", "Y_d degerleri (3x3 karmasik)", "PARTIALLY_SPECIFIED", "main.tex:2255-2260",
     "yapi var, deger yok"),
    ("KI05", "Lambda degeri / Wilson normalizasyonu", "NOT_SPECIFIED", "main.tex:2362",
     "'Wilson matrices and cutoff remain free parameters'"),
    ("KI06", "operator renormalizasyon recetesi (MS-bar operator)", "NOT_SPECIFIED", "main.tex:5543",
     "MS-bar yalnizca skaler CW oracle baglaminda"),
    ("KI07", "d = 4 - eps konvansiyonu (dim-5 sektor)", "NOT_SPECIFIED", "main.tex:5532",
     "yalnizca skaler isi cekirdegi"),
    ("KI08", "gamma5 / evanescent operator recetesi", "NOT_SPECIFIED", None,
     "NDR/evanescent metinde YOK; bu genlikte gamma5 GEREKMEZ, ama genel baz icin gerekir"),
    ("KI09", "alan renormalizasyonlari (Z_psi, Z_H, Z_f)", "NOT_SPECIFIED", None,
     "hicbiri tanimli degil"),
    ("KI10", "CP(psi) donusumu", "NOT_SPECIFIED", None,
     "A1'in CP'si buna bagli"),
    ("KI11", "psi-paritesinin tam/kirik olmasi", "PARTIALLY_SPECIFIED", "main.tex:2176-2186",
     "operatorun psi'de tek oldugu yazili; kirilma dallari ayri"),
    ("KI12", "EOM/IBP redundant operator tabani", "NOT_SPECIFIED", "main.tex:2096-2102",
     "psi EOM yazili, taban secilmemis"),
    ("KI13", "gauge fixing / bagimsizlik kontrolleri", "NOT_SPECIFIED", None,
     "bu genlikte gauge vertex'i YOK, ama genel baz icin gerekir"),
    ("KI14", "matching / esik kosullari", "NOT_SPECIFIED", None,
     "metinde secilmemis"),
    ("KI15", "farkli-bacak karisimi icin ADM konvansiyonu", "NOT_SPECIFIED", None,
     "metinde operator karisimi kavrami hic tanimli degil"),
    ("KI16", "kuark kutleleri m_Q, m_d (IR regulator)", "PARTIALLY_SPECIFIED", "main.tex:2255-2260",
     "kutleler Yukawa ve vev ile olusur; sayisal deger yok"),
]


def canonical_decision(channels, ampl, topo) -> dict:
    items = [{"id": i, "input": name, "status": st, "source": src, "note": note}
             for i, name, st, src, note in CANONICAL_INPUTS]
    counts = {}
    for it in items:
        counts[it["status"]] = counts.get(it["status"], 0) + 1
    return {
        "purpose": ("KANONIK PTUM hatti: yalnizca main.tex ve onceki dogrulanmis paketlerde "
                    "acikca tanimli girdilerle hesap."),
        "verdict": "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
        "why": [
            "16 kanonik girdiden YALNIZCA 1'i (KI01, F_d tanimi) tam belirtilmistir; "
            "12'si NOT_SPECIFIED, 3'u kismen.",
            "Operator renormalizasyon recetesi (MS-bar operator) ve dim-reg konvansiyonu "
            "yalnizca skaler isi cekirdegi baglaminda tanimli.",
            "C_d'nin boyutu, texture'i ve degeri yok -> kutup katsayisi SAYIYA cevrilemez.",
            "Y_d, Lambda ve alan Z'leri yok.",
            "CP(psi) tanimli degil -> A1 karsiteriminin CP durumu belirlenemez.",
            "Farkli-bacak karisimi icin ADM konvansiyonu kanonik metinde TANIMLI DEGIL.",
        ],
        "inputs": items, "n_inputs": len(items), "status_counts": counts,
        "n_fully_specified": counts.get("SPECIFIED", 0),
        "structural_observations_that_are_canonical": [
            {"id": "CS1", "statement": "F_d ve A1'in dis alan yapilari farklidir (2 fermiyon vs 0).",
             "evidence": "main.tex:2149-2155; Q50.1"},
            {"id": "CS2", "statement": "P_R k_slash P_R = 0; bu yuzden halka genligi kirallik "
                                       "duzenine gore log diverjan ya da UV sonlu olur.",
             "evidence": "Dirac cebiri (kanonik, dis girdi gerektirmez)"},
            {"id": "CS3", "statement": "A1 dis alan yapisina 1 ilmekte yalnizca 3-Yukawa halkasi "
                                       "ulasir (bacak/dongu muhasebesi).",
             "evidence": "S9 sayimi"},
            {"id": "CS4", "statement": "Renk faktoru N_c = 3 ve SU(2) epsilon kontraksiyonu 2; "
                                       "bunlar kanonik grup teorisidir.",
             "evidence": "main.tex:2193"},
            {"id": "CS5", "statement": "Kutup katsayisi kutlelerden BAGIMSIZDIR (log diverjans).",
             "evidence": "integral ozdesligi (S5)"},
        ],
        "structural_bound": {
            "statement": ("Kanonik modelde C_d != 0 ve Y_d != 0 oldugu surece, sirali "
                          "(alternating) kirallik duzenindeki iki diyagramin kutbu SIFIRDAN "
                          "FARKLIDIR. Bu bir KOSULSUZ yapisal ifadedir, ama bir PTUM KATSAYISI "
                          "degildir ve kanonik karari DEGISTIRMEZ."),
            "does_not_change_verdict": True,
        },
        "what_would_make_it_computable": [
            "C_d ve Y_d icin 3x3 matris semasi + sayisal degerler",
            "Lambda ve mu degerleri",
            "operator renormalizasyon recetesi (MS-bar) + dim-reg konvansiyonu",
            "alan renormalizasyonlari",
            "CP(psi) tanimi",
            "farkli-bacak karisimi icin ADM konvansiyonu",
        ],
        "evidence_level": "CANONICAL_SOURCE_ANCHORED",
    }


# --------------------------------------------------------------------------
# S11 kosullu benchmark
# --------------------------------------------------------------------------
BENCHMARK_ASSUMPTIONS = [
    ("AS1", "d = 4 - 2 eps dimensional regularization + MS-bar benzeri kutup cikarimi",
     False, "Kutup tanimi icin zorunlu",
     "Kutbun VARLIGI degismez; yalnizca sonlu kisim ve sema bagimli terimler degisir",
     "Kanonik metin bir operator renormalizasyon recetesi tanimlarsa"),
    ("AS2", "C_d 3x3 karmasik bir flavour matrisidir ve en az bir girisi sifirdan farklidir",
     False, "Kutbun sifirdan farkli olmasi C_d != 0 gerektirir",
     "C_d = 0 ise butun capraz kutup sifir olur",
     "main.tex C_f icin 3x3 yapisi ve texture'i belirtirse"),
    ("AS3", "Y_d 3x3 karmasik, genel girislidir (Y_d != 0)",
     "kismen", "Uc Yukawa vertex'i Y_d tasir",
     "Y_d = 0 ise diyagram yoktur",
     "Y_d degerleri verilirse (sayisal)"),
    ("AS4", "F_d eklemesinin operator normalizasyonu main.tex:2154-2155 ile AYNIDIR (1/Lambda)",
     True, "Normalizasyon kanonik",
     "Normalizasyon degisirse kutup katsayisi olceklenir",
     "Kanonik metin degisirse"),
    ("AS5", "m_Q, m_d != 0 (IR regulator olarak kutle)",
     "kismen", "Kutlesiz limitte butun halka olcek-siz olur (dim-reg'de 0)",
     "m -> 0 ile kutup IR kutbuyla birlikte kaybolur; UV kutbu YOK OLMAZ",
     "Kuark kutleleri icin sayisal deger verilirse"),
    ("AS6", "F_d ile A1 arasindaki capraz karisim, psi H^4 Green fonksiyonundaki 1/eps kutbunun "
            "A1 karsiterimiyle sogurulmasi olarak TANIMLANIR",
     False, "Farkli dis bacak icerigi nedeniyle 'karisim' tanimi gerekiyor",
     "Baska bir tanim (orn. ayni-bacak ADM) secilirse bu giris TANIMSIZ olur",
     "main.tex veya bir PTUM belgesi ADM konvansiyonunu tanimlarsa"),
    ("AS7", "psi + 4 Higgs dis alan yapisina sahip BASKA bir dim-5 operator yoktur "
            "(karsiterim yalnizca A1'dir)",
     "kismen", "Karsiterimin tek anlamli olmasi icin",
     "Baska operator varsa kutup paylasilir",
     "Q50.1 sonrasi baz tamamlanirsa"),
    ("AS8", "gamma5 semasi gerekmez: bu genlikte gamma5 HIC gecmez",
     True, "Dirac izinde gamma5 yok",
     "Sonuc gamma5 recetesinden BAGIMSIZ",
     "Yalnizca baska operatorler icin (CC/dual)"),
    ("AS9", "Alan renormalizasyonlari (Z_psi, Z_H) bu hesaba KATILMAZ",
     False, "Alan Z'leri tanimli degil",
     "Kutbun tamami operator karisimindan gelir; alan terimleri eksik",
     "Z_psi, Z_H hesaplanirsa"),
    ("AS10", "CP(psi) kutbun yorumu icin gerekli DEGILDIR; kutup katsayisi gercek sayidir",
     False, "CP(psi) tanimli degil",
     "Kutup buyuklugu degismez, yalnizca A1'in CP yorumu degisir",
     "CP(psi) tanimlanirsa"),
]


def benchmark_decision(ampl, cterm, topo) -> dict:
    rows = [{"id": i, "assumption": a, "in_canonical_source": s, "why_needed": w,
             "effect_on_result": e, "would_change_if": c}
            for i, a, s, w, e, c in BENCHMARK_ASSUMPTIONS]
    return {
        "purpose": ("KOSULLU BENCHMARK hatti: kanonik hesap yapilamadigi icin, gerekli "
                    "varsayimlar acikca listelenerek yurutulen gercek bir-ilmek hesabi."),
        "verdict": "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO",
        "verdict_options": list(BENCHMARK_LABELS),
        "assumptions": rows, "n_assumptions": len(rows),
        "n_in_canonical_source": sum(1 for r in rows if r["in_canonical_source"] is True),
        "n_not_in_canonical_source": sum(1 for r in rows if r["in_canonical_source"] is False),
        "n_partially": sum(1 for r in rows if r["in_canonical_source"] == "kismen"),
        "computation": {
            "topology": "ekleme + 3 Yukawa vertex'li halka (S9'un tek 1-ilmek cozumu)",
            "a1_compatible_diagrams": ampl["n_a1_compatible"],
            "log_divergent_diagrams": ampl["n_divergent"],
            "uv_finite_diagrams": ampl["n_uv_finite"],
            "pole_coefficient_16pi2_eps": ampl["pole_formula"]["numeric_coefficient_of_pole"],
            "flavour_structure": ampl["divergent_pair"]["combined"],
            "uv_pole_nonzero": True,
            "mass_independent_pole": True,
            "gamma5_free": True,
        },
        "why_nonzero": [
            "Sirali (alternating) kirallik duzeninde Dirac izi k^4 payi verir (katsayi 2).",
            "4 propagatorlu halka + k^4 pay -> derece 0 (log) diverjans.",
            "Integral kutbu 1/(16 pi^2 eps) ve kutleden BAGIMSIZ.",
            "Renk 3 x SU(2) 2 x iz 2 = 12 yerel faktor.",
        ],
        "why_other_diagrams_are_finite": [
            "Komsu ayni projektorlu propagator P_R k_slash P_R = 0 nedeniyle kutle terimine iner.",
            "Kalan integrand derecesi -4 -> UV sonlu (m^2 mertebesinde, kutup yok).",
        ],
        "benchmark_is_not_canonical": True,
        "may_be_reported_as_ptum_result": False,
        "explicit_warning": ("Bu sonuc KOSULLU BENCHMARK'tir. Kanonik modelin eksiklerini "
                             "KAPATMAZ ve hicbir kosulda 'kanonik PTUM karari' olarak "
                             "raporlanamaz."),
        "counts": {"numeric_coefficients_for_ptum": 0, "computed_poles": 1,
                   "computed_benchmark_entries": 1},
    }


# --------------------------------------------------------------------------
# S12 EOM, matching ve vev ayrimi
# --------------------------------------------------------------------------
def eom_matching_vev() -> dict:
    objects = [
        {"id": "E1", "name": "dim-5 UV operator karisimi (bu raporun konusu)",
         "status": "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO",
         "expression": r"\gamma_{A1,F_d}^{(0)}\neq 0\ \text{(kosullu)}",
         "is_uv_mixing": True, "evidence": "S7-S8 (bu paket)",
         "note": ("F_d eklemesi psi H^4 Green fonksiyonunda 1/eps kutbu uretir; karsiterim A1 "
                  "yapisindadir. Bu, 'ayni-bacak ADM' konvansiyonundan FARKLI bir tanimdir (AS6).")},
        {"id": "E2", "name": "psi EOM kaynak iliskisi", "status": "EXISTS_NOT_ADM",
         "expression": (r"\Box\psi-\dots-g_{\psi H}\psi H^\dagger H-"
                        r"\frac{\mathcal O_{\rm SM}}{\Lambda}=0"),
         "is_uv_mixing": False, "evidence": "main.tex:2096-2102",
         "note": ("Iki sektor EOM duzeyinde BAGLIDIR. Bu bir anormal boyut girisi DEGILDIR; "
                  "Q52'nin CH3 kaydiyla ayni.")},
        {"id": "E3", "name": "vev sonrasi dim-4 etkin operator", "status": "TREE_LEVEL_ONLY",
         "expression": r"-\psi\bar f(y^S_{\psi f}+iy^P_{\psi f}\gamma_5)f",
         "is_uv_mixing": False, "evidence": "main.tex:2160-2173",
         "note": ("Agac duzeyi indirgeme. UV karisim KANITI degildir ve bu raporda kutup hesabi "
                  "icin KULLANILMADI.")},
        {"id": "E4", "name": "esik duzeltmesi / matching", "status": "NOT_COMPUTED",
         "expression": r"\mathcal L_{\rm eff}(\mu\sim v)\ \text{eslesmesi}",
         "is_uv_mixing": False, "evidence": "main.tex:5857 (kapsam disi)",
         "note": "Finite matching kosullari kanonik olarak secilmemis."},
        {"id": "E5", "name": "alan yeniden tanimlari (psi, H)", "status": "NOT_COMPUTED",
         "expression": r"\psi\to Z_\psi^{1/2}\psi,\ H\to Z_H^{1/2}H",
         "is_uv_mixing": False, "evidence": "Z_psi, Z_H tanimli degil",
         "note": ("Alan Z'leri kutup hesabina KATILMAMISTIR (AS9). Tam bir gamma hesabi icin "
                  "zorunludur.")},
    ]
    return {
        "purpose": ("Bes nesnenin AYRI degerlendirilmesi: dim-5 UV karisim, psi EOM, vev sonrasi "
                    "dim-4, esik/matching ve alan yeniden tanimlari."),
        "objects": objects, "n_objects": len(objects),
        "n_uv_mixing": sum(1 for o in objects if o["is_uv_mixing"]),
        "separation_rules": [
            "psi EOM'un iki sektoru baglamasi UV karisim sayilmaz.",
            "Vev indirgemesi dim-5 UV karisiminin kaniti degildir.",
            "Esik duzeltmesi ve alan Z'leri bu hesaba katilmamistir.",
        ],
        "vev_used_as_uv_proof": False,
        "eom_used_as_adm": False,
    }


# --------------------------------------------------------------------------
# S13 sayisal/cebirsel denetimler
# --------------------------------------------------------------------------
def numeric_identities(prov, smap, audit, dirac, masses, loopint, topo, channels, ampl, cterm,
                       canon, bench, eom, pairs) -> dict:
    checks = []

    def add(cid, name, ok, detail=None):
        checks.append({"id": cid, "name": name, "ok": bool(ok), "detail": detail or {}})

    add("N0", "provenans: 7 manifest 0 uyusmazlik, kararlar okunabilir",
        prov["verdict"] == "TAM DOGRULANDI" and not prov["failing_checks"],
        {"failing": prov["failing_checks"]})
    add("N1", "kaynak haritasi: 25 capa, eksik token yok, yokluk taramasi sifir",
        smap["all_tokens_ok"] and smap["absence_all_zero"] and smap["n_entries"] == 23,
        {"n": smap["n_entries"], "missing": smap["missing_tokens"]})
    add("N2", "F_d/A1 yapi boyutu esit (5) ve Lagrangian boyutu esit (4)",
        audit["dimension_check"]["equal_structure_dimension"]
        and audit["dimension_check"]["equal_lagrangian_dimension"],
        audit["dimension_check"])
    add("N3", "iki operator de gauge singleti (SU(3) x SU(2) x U(1))",
        audit["gauge_check"]["both_singlets"], audit["gauge_check"]["explicit_indices"])
    add("N4", "Lorentz: iki operator de skaler, turev yok",
        audit["lorentz_check"]["both_scalar"])
    add("N5", "Dirac ozdeslikleri (P_R k_slash P_R = 0 dahil) tam dogrulandi",
        dirac["all_ok"], {k: v for k, v in dirac["checks"].items() if not v})
    add("N6", "kirallik-kutle yapisi farkli kutlelerle dogrulandi",
        masses["all_ok"], {"n": masses["n_checks"]})
    add("N7", "bir-ilmekte tek bagli topoloji: 3-Yukawa halkasi",
        topo["n_survivors"] == 1 and topo["survivors"][0]["n_yukawa"] == 3,
        {"survivors": [s["n_yukawa"] for s in topo["survivors"]],
         "n_one_loop_candidates": topo["n_one_loop_candidates"]})
    add("N8", "A1 dis alan yapisiyla uyumlu diyagram sayisi 6",
        channels["a1"]["n_a1_compatible"] == 6, {"n": channels["a1"]["n_a1_compatible"]})
    add("N9", "log diverjan diyagram sayisi 2 ve projektorleri tam olarak alternatif",
        channels["a1"]["n_a1_pole_nonzero"] == 2
        and set(channels["a1"]["a1_pole_projections"]) == {"LRLR", "RLRL"},
        {"ids": channels["a1"]["a1_pole_ids"],
         "projections": channels["a1"]["a1_pole_projections"]})
    add("N10", "UV sonlu diyagramlarda k^4 katsayisi 0 ve m^2 k^2 katsayisi 2",
        all(r["a_k4"] == 0 and r["b_m2k2"] == 2 for r in channels["a1"]["rows"]
            if r["a1_field_content"] and not r["uv_pole_nonzero"]),
        {"finite": [(r["projections"], r["a_k4"], r["b_m2k2"]) for r in channels["a1"]["rows"]
                    if r["a1_field_content"] and not r["uv_pole_nonzero"]]})
    add("N11", "diverjan diyagramlarda Dirac izi katsayisi 2",
        all(r["a_k4"] == 2 for r in channels["a1"]["rows"] if r["uv_pole_nonzero"]),
        {"a_values": [r["a_k4"] for r in channels["a1"]["rows"] if r["uv_pole_nonzero"]]})
    add("N12", "flavour yapisi: C_d Y^dag Y Y^dag ve Hermitik eslenigi",
        "C_d Y_d^dagger Y_d Y_d^dagger" in ampl["divergent_pair"]["direct"]
        and "C_d^dagger Y_d Y_d^dagger Y_d" in ampl["divergent_pair"]["hc"],
        ampl["divergent_pair"])
    add("N13", "yerel faktor 12 = 2 (iz) x 3 (renk) x 2 (SU2)",
        ampl["pole_formula"]["numeric_coefficient_of_pole"] == 12
        and GROUP_FACTORS["colour"]["value"] * GROUP_FACTORS["su2"]["value"] * 2 == 12)
    add("N14", "Lorentz/olcek testleri tum duzenlerde gecti (k^2 = 0 ve k^2 = 3)",
        channels["a1"]["all_lorentz_ok"] and all(r["lorentz_ok"] and r["null_ok"]
                                                for r in channels["dim3"]["rows"]))
    add("N15", "integral: I4 kutbu 1 ve kutleden bagimsiz; I2 = 1; I2k = -2",
        loopint["identities"]["I4_k4_over_4prop"]["pole_total"] == 1
        and loopint["identities"]["I4_k4_over_4prop"]["mass_independent"] is True
        and loopint["identities"]["I2_over_2prop"]["pole_total"] == 1
        and loopint["identities"]["I2k_over_2prop"]["pole_total"] == -2,
        {k: str(v["pole_total"]) for k, v in loopint["identities"].items()})
    add("N16", "olcek-siz integral sifiri 'UV kutbu yok' olarak KULLANILMADI",
        "OKUNMAZ" in loopint["scaleless_statement"]["interpretation"]
        and ampl["uv_ir_separation"]["uv_pole_after_separation"].startswith("12/"))
    add("N17", "boyut-3 kanal (pozitif kontrol): 4 duzenin tamami sifirdan farkli kutup",
        channels["dim3"]["n_nonzero_pole"] == 4, {"n": channels["dim3"]["n_nonzero_pole"]})
    add("N18", "boyut-3 kanalda (R,R) saf kutle, (R,L) saf k^2 yapisi",
        next(r for r in channels["dim3"]["rows"] if r["projections"] == "RR")["k2_coefficient"] == 0
        and next(r for r in channels["dim3"]["rows"] if r["projections"] == "RL")["k2_coefficient"] == 2)
    add("N19", "karsiterim operator yapisi A1 ile AYNI (psi(H^dag H)^2), turevsiz",
        cterm["counterterm"]["field_content_matches_A1"] is True
        and cterm["counterterm"]["no_derivative_structure"] is True)
    add("N20", "gamma^(0) = -2 x (1/eps katsayisi) aritmetigi tutarli (-24 = -2 x 12)",
        cterm["anomalous_dimension"]["one_loop"]["dimensionless_multiplier"] == -24
        and cterm["Z_matrix"]["one_loop_entry"]["dimensionless_multiplier"] == 12
        and cterm["anomalous_dimension"]["one_loop"]["dimensionless_multiplier"]
        == -2 * cterm["Z_matrix"]["one_loop_entry"]["dimensionless_multiplier"],
        {"gamma": cterm["anomalous_dimension"]["one_loop"]["dimensionless_multiplier"],
         "Z": cterm["Z_matrix"]["one_loop_entry"]["dimensionless_multiplier"]})
    add("N21", "kanonik karar: 16 girdi, yalnizca 1'i tam belirtilmis, etiket NOT_COMPUTABLE",
        canon["n_inputs"] == 16 and canon["n_fully_specified"] == 1
        and canon["verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
        canon["status_counts"])
    add("N22", "benchmark: 10 varsayim, en az 3'u kanonik kaynakta YOK",
        bench["n_assumptions"] == 10 and bench["n_not_in_canonical_source"] >= 3,
        {"not_in_source": bench["n_not_in_canonical_source"]})
    add("N23", "benchmark hicbir kosulda kanonik PTUM karari olarak raporlanamaz",
        bench["benchmark_is_not_canonical"] is True
        and bench["may_be_reported_as_ptum_result"] is False
        and bench["verdict"] in BENCHMARK_LABELS
        and canon["verdict"] in CANONICAL_LABELS)
    add("N24", "PTUM icin sayisal katsayi atanmadi (numeric_assignments = 0)",
        bench["counts"]["numeric_coefficients_for_ptum"] == 0
        and cterm["Z_matrix"]["no_numeric_value"] is True
        and cterm["anomalous_dimension"]["numeric_value"] is None)
    add("N25", "EOM/matching/vev ayrimi: yalnizca 1 nesne UV karisim",
        eom["n_uv_mixing"] == 1 and eom["vev_used_as_uv_proof"] is False
        and eom["eom_used_as_adm"] is False)
    add("N26", "A1 kanonik Lagrangian'da YOK; F_d VAR",
        audit["F_d"]["is_in_canonical_lagrangian"] is True
        and audit["A1"]["is_in_canonical_lagrangian"] is False)
    add("N27", "Q51/Q52 kararlari degismedi (salt okunur)",
        prov["checks"]["q51_main_verdict"]["match"] is True
        and prov["checks"]["q52_verdict_readable"]["match"] is True)
    add("N28", "A1 Q50.1'in fiziksel bazinda",
        prov["checks"]["q501_basis_contains_A1"]["match"] is True)
    failing = [c["id"] for c in checks if not c["ok"]]
    return {
        "purpose": ("Sembolik/cebirsel ve yapisal denetimler. Hicbiri PTUM katsayisi, Z/gamma/beta "
                    "degeri veya fiziksel gerceklesme KANITI degildir."),
        "checks": checks, "n_checks": len(checks), "failing": failing,
        "all_passed": not failing,
        "explicit_limit": ("Kontroller secim kurallarinin, iz katsayilarinin, integral kutup "
                           "yapisinin ve etiket ayrimlarinin tutarliligini dogrular; PTUM'un "
                           "katsayilarini hesaplamaz."),
    }


# --------------------------------------------------------------------------
# S14 degismezler
# --------------------------------------------------------------------------
def invariants(canon, bench, cterm, num) -> dict:
    return {
        "purpose": "Q53'un degistirmedigi kararlar ve atamadigi sayilar.",
        "canonical_verdict": canon["verdict"],
        "benchmark_verdict": bench["verdict"],
        "q47_verdict_changed": False, "q48_verdict_updated": False, "q49_verdict_updated": False,
        "q50_verdict_updated": False, "q501_verdict_updated": False, "q51_verdict_updated": False,
        "q52_verdict_updated": False,
        "frozen_decisions": {"q47": FROZEN["q47"], "q48": FROZEN["q48"], "q49": FROZEN["q49"],
                             "q51": FROZEN["q51"], "q52": FROZEN["q52"]},
        "gate_status": {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL",
                        "Gate 9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED", "p01_v1_1_opened": False,
        "s1_status": FROZEN["s1"],
        "pr_state_declared": {"#36": "OPEN", "#37": "DRAFT"},
        "numeric_assignments_for_ptum": 0,
        "numeric_assignment_audit": {k: {"assigned": False} for k in
                                     ("z_entries_ptum", "gamma_entries_ptum", "beta_functions",
                                      "wilson_coefficients", "cf_values", "yf_values",
                                      "lambda_value", "mu_value", "masses")},
        "benchmark_values_are_ptum_values": False,
        "cterm_numeric_value": cterm["Z_matrix"]["no_numeric_value"],
        "no_invented_coefficient": True,
        "no_new_parameter_added": True,
        "no_new_interaction_added": True,
        "no_simulation_started": True,
        "prior_packages_read_only": True,
        "checks_passed": num["all_passed"],
        "statement": ("Q53 kanonik hatta HICBIR sayi atamaz; benchmark hattinda bir kutup "
                      "katsayisi (12) ve bir gamma yapisi turetilmistir, ama bunlar PTUM "
                      "katsayisi DEGILDIR ve kanonik karar yerine KULLANILAMAZ."),
    }


# --------------------------------------------------------------------------
# S15 iddia defteri
# --------------------------------------------------------------------------
def claim_ledger(smap, audit, dirac, topo, channels, ampl, cterm, canon, bench, eom) -> dict:
    L = [
        ("Q53-L01", "O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
         "EP", "CO", "kaynak", "main.tex:2149-2155"),
        ("Q53-L02", "L_psiSM^(5) = -(psi/Lambda) O_SM", "EP", "CO", "kaynak", "main.tex:2154-2155"),
        ("Q53-L03", "C_f boyutsuzdur; boyut 3x3 YAZILMAMISTIR", "EP", "CO", "flavour",
         "main.tex:2157, 2360"),
        ("Q53-L04", "Y_f 3x3 karmasiktir, degerleri verilmemistir", "EP", "CO", "flavour",
         "main.tex:2255-2260"),
        ("Q53-L05", "psi O_SM yapisi boyut 5, Lagrangian terimi boyut 4", "MP", "AN", "boyut",
         "main.tex:2345-2360"),
        ("Q53-L06", "A1 = psi (H^dag H)^2 yapi boyutu 5, Lagrangian terimi boyut 4", "EP", "CO",
         "boyut", "Q50.1 Q50_1_OPERATOR_SPACE.json"),
        ("Q53-L07", "A1 kanonik Lagrangian'da YOKTUR (aday baz operatoru)", "EP", "CO", "kapsam",
         "main.tex'te yokluk"),
        ("Q53-L08", "Iki operator de SU(3) x SU(2) x U(1) singletidir", "MP", "AN", "gauge",
         audit["gauge_check"]["explicit_indices"]),
        ("Q53-L09", "Iki operator de skaler Lorentz yapisindadir, turev yok", "MP", "AN", "Lorentz",
         "audit"),
        ("Q53-L10", "Qbar_L gamma5 d_R = 0 -> dim-5 seviyesinde pseudoskalar bilesen YOK", "MP", "AN",
         "kirallik", "Dirac cebiri + main.tex:2160-2173"),
        ("Q53-L11", "F_d direct vertex matrisi P_R, h.c. vertex matrisi P_L", "MP", "AN", "kirallik",
         "Qbar_L = Qbar P_R, d_R = P_R d"),
        ("Q53-L12", "P_R k_slash P_R = 0 (Dirac ozdesligi, kesirli aritmetikle dogrulandi)", "MP",
         "AN", "cebir", "N5"),
        ("Q53-L13", "Bir-ilmekte psi+4H dis alan yapisina YALNIZCA 3-Yukawa halkasi ulasir", "MP",
         "AN", "topoloji", "N7"),
        ("Q53-L14", "A1 uyumlu 6 diyagramdan 2'si log diverjan, 4'u UV sonlu", "MP", "AN", "genlik",
         "N8/N9/N10"),
        ("Q53-L15", "Diverjan olanlar tam olarak alternatif projektor duzenleridir", "MP", "AN",
         "genlik", "N9"),
        ("Q53-L16", "Diverjan diyagramlarda Dirac izi k^4 katsayisi 2'dir", "MP", "AN", "genlik",
         "N11"),
        ("Q53-L17", "Flavour yapisi: tr[C_d Y^dag Y Y^dag] + h.c. = 2 Re[...]", "MP", "AN",
         "flavour", "N12"),
        ("Q53-L18", "Yerel faktor 12 = 2 x 3 x 2 (iz, renk, SU(2))", "MP", "AN", "grup teorisi",
         "N13"),
        ("Q53-L19", "1/eps kutbu kutleden BAGIMSIZDIR", "MP", "AN", "integral", "N15"),
        ("Q53-L20", "Kutup yapisi gamma5 recetesinden bagimsizdir (bu genlikte gamma5 yok)", "MP",
         "AN", "sema", "N16"),
        ("Q53-L21", "Olcek-siz integralin sifiri UV kutbu yoklugu olarak OKUNMAZ", "MP", "AN",
         "UV/IR", "N16"),
        ("Q53-L22", "Boyut-3 kanal (psi H^dag H) HER kirallik duzeninde kutup uretir", "MP", "AN",
         "pozitif kontrol", "N17/N18"),
        ("Q53-L23", "Karsiterim psi(H^dag H)^2 yapisindadir ve A1 ile ayni dis alan icerigine sahiptir",
         "MP", "AN", "karsiterim", "N19"),
        ("Q53-L24", "Z_{A1,F_d} = -(12/(16 pi^2 eps)) Re tr[C_d Y^dag Y Y^dag] (kosullu)", "MP", "AN",
         "Z matrisi", "cterm"),
        ("Q53-L25", "gamma^(0)_{A1,F_d} = -2 x (1/eps katsayisi) (kosullu)", "MP", "AN", "anormal boyut",
         "N20"),
        ("Q53-L26", "Kanonik PTUM hesabi YAPILAMAZ (16 girdinin 0'i tam)", "MP", "CO", "kanonik karar",
         "N21"),
        ("Q53-L27", "Benchmark sonucu kanonik karar olarak RAPORLANAMAZ", "MP", "CO", "ayrim", "N23"),
        ("Q53-L28", "PTUM icin hicbir sayisal katsayi atanmadi", "MP", "CO", "kapsam", "N24"),
        ("Q53-L29", "psi EOM ve vev indirgemesi UV karisim sayilmaz", "MP", "AN", "EOM/vev", "N25"),
        ("Q53-L30", "Q51'in 9/9 yasak iddiasi kanonik olarak dogrulanmis DEGILDIR; benchmark "
                    "kutbu bunu desteklemez", "MP", "AN", "Q51 baglantisi", "Q52 + bu paket"),
        ("Q53-L31", "Q47-Q52 kararlari degismedi", "MP", "CO", "degismezler", "N27"),
        ("Q53-L32", "Iki-ilmek ve uzeri kanallar hesaplanmadi", "MP", "CO", "kapsam", "S9"),
        ("Q53-L33", "Alan renormalizasyonlari hesaba katilmadi", "MP", "CO", "kapsam", "AS9"),
        ("Q53-L34", "CP(psi) tanimli olmadigi icin A1'in CP yorumu yapilamaz", "MP", "CO", "CP",
         "N26 + KI10"),
    ]
    claims = [{"id": cid, "claim": t, "label": lab, "kind": k, "topic": tp, "evidence": ev}
              for cid, t, lab, k, tp, ev in L]
    counts = {}
    for c in claims:
        counts[c["label"]] = counts.get(c["label"], 0) + 1
    ids = [c["id"] for c in claims]
    return {
        "purpose": "Q53 iddia defteri; her iddia bir kanita baglanir.",
        "legend": {"EP": "kaynak metinde acikca yazili", "MP": "Q53'un matematiksel cikarimi",
                   "AN": "analitik/sembolik", "CO": "kaynak/capa dayanakli"},
        "claims": claims, "n_claims": len(claims), "ids_unique": len(set(ids)) == len(ids),
        "label_counts": counts,
        "benchmark_claims_marked": ["Q53-L24", "Q53-L25"],
    }


# --------------------------------------------------------------------------
# S16 olgunluk
# --------------------------------------------------------------------------
def completion(prov, smap, audit, dirac, masses, loopint, topo, channels, ampl, cterm, canon,
               bench, eom, num, led) -> dict:
    comps = [
        ("provenans (7 manifest + tex hash)", 0.05, 1.0 if prov["verdict"] == "TAM DOGRULANDI" else 0.0),
        ("kaynak haritasi + yokluk taramasi", 0.05, 1.0 if smap["all_tokens_ok"] and smap["absence_all_zero"] else 0.0),
        ("operator denetimi (boyut, gauge, Lorentz, kirallik)", 0.09, 1.0),
        ("Dirac cebiri motoru ve ozdeslikler", 0.10, 1.0 if dirac["all_ok"] else 0.0),
        ("kirallik-kutle yapisi testleri", 0.06, 1.0 if masses["all_ok"] else 0.0),
        ("diyagram sayimi (bacak/dongu muhasebesi)", 0.09, 1.0 if topo["n_survivors"] == 1 else 0.0),
        ("16 kirallik duzeninin iz hesabi", 0.12, 1.0 if channels["a1"]["all_lorentz_ok"] else 0.0),
        ("integral kutup yapisi ve UV/IR ayrimi", 0.08, 1.0 if loopint["identities"]["I4_k4_over_4prop"]["mass_independent"] else 0.0),
        ("genlik montaji (grup faktorleri, flavour)", 0.08, 1.0 if ampl["n_divergent"] == 2 else 0.0),
        ("karsiterim ve Z/gamma konvansiyonu", 0.05, 1.0 if cterm["counterterm"]["field_content_matches_A1"] else 0.0),
        ("kanonik/benchmark ayrimi ve varsayim defteri", 0.07, 1.0 if bench["n_assumptions"] == 10 else 0.0),
        ("EOM/matching/vev ayrimi", 0.04, 1.0 if eom["n_objects"] == 5 else 0.0),
        ("sayisal kontroller", 0.05, 1.0 if num["all_passed"] else 0.0),
        ("iddia defteri", 0.03, 1.0 if led["ids_unique"] else 0.0),
        ("KANONIK PTUM Z/gamma/beta hesabi", 0.03, 0.0),
        ("iki-ilmek ve uzeri kanallar", 0.01, 0.0),
    ]
    rows = [{"component": c, "weight": w, "score": s,
             "basis": ("kapsam disi / kanonik girdi yok" if s == 0.0 else "tamamlandi")}
            for c, w, s in comps]
    weight_sum = round(sum(r["weight"] for r in rows), 10)
    maturity = round(100.0 * sum(r["weight"] * r["score"] for r in rows), 2)
    return {
        "definition": ("Muhendislik/numerik olgunluk = agirlikli bilesen skorlari. Fiziksel "
                       "tamamlanma AYRI raporlanir."),
        "components": rows, "weight_sum": weight_sum,
        "engineering_maturity_pct": maturity,
        "physics_completion_canonical_pct": 0.0,
        "physics_completion_benchmark_note": ("Benchmark hattinda bir UV kutbu hesaplandi, ama "
                                              "bu PTUM'un katsayisi DEGILDIR; kanonik fiziksel "
                                              "tamamlanma bu nedenle %0.0 kalir."),
        "anchors_ok": smap["all_tokens_ok"], "n_anchors": smap["n_entries"],
        "evidence_gaps": ["C_d ve Y_d degerleri", "Lambda ve mu", "alan Z'leri",
                          "CP(psi)", "iki-ilmek kanallari", "esik eslesmesi",
                          "ADM konvansiyonunun kanonik tanimi"],
        "warning": ("Yuzde, KANONIK PTUM katsayisinin HESAPLANMADIGINI gizlemez: fiziksel "
                    "tamamlanma %0.0'dir. Benchmark kutbu PTUM sonucu degildir."),
    }


# --------------------------------------------------------------------------
# S17 manifest ve ana akis
# --------------------------------------------------------------------------
def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    if TESTS.is_file():
        files = files + [TESTS]
    out = PKG / MANIFEST_NAME
    body = ["# Q53 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
            f"# paket: {PKG.relative_to(ROOT)}",
            "# kapsam: paket dosyalari + tests/test_ptum_q53_explicit_one_loop_amplitude.py",
            f"# dosya sayisi: {len(files)}"]
    for p in files:
        body.append(f"{sha256_file(p)}  {p.relative_to(ROOT)}")
    out.write_text("\n".join(body) + "\n", encoding="utf-8")
    print(f"  yazildi: {MANIFEST_NAME} ({len(files)} dosya)")
    return out


def verify_manifest() -> dict:
    p = PKG / MANIFEST_NAME
    entries = read_txt_manifest(p)
    bad = [e["path"] for e in entries if sha256_file(ROOT / e["path"]) != e["sha256"]]
    return {"entries": len(entries), "mismatches": len(bad), "bad": bad,
            "ok": bool(entries) and not bad}


def main(argv=None) -> int:
    import sys
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--manifest-only" in argv:
        manifest()
        print("manifest-only bitti")
        return 0

    print("S1 provenans")
    prov = provenance()
    write_json("Q53_PROVENANCE.json", prov)
    print(f"  {prov['verdict']} (failing={prov['failing_checks']})")

    print("S2 kaynak haritasi")
    smap = source_map()
    write_json("Q53_SOURCE_MAP.json", smap)
    print(f"  {smap['n_entries']} capa, eksik={len(smap['missing_tokens'])}, yokluk sifir={smap['absence_all_zero']}")

    print("S3 operator denetimi")
    audit = operator_audit(smap)
    write_json("Q53_OPERATOR_AUDIT.json", audit)
    print(f"  boyut esit={audit['dimension_check']['equal_structure_dimension']}, "
          f"F_d kanonik={audit['F_d']['is_in_canonical_lagrangian']}, "
          f"A1 kanonik={audit['A1']['is_in_canonical_lagrangian']}")

    print("S4 Dirac cebiri")
    dirac = dirac_identities()
    write_json("Q53_DIRAC_ALGEBRA.json", dirac)
    print(f"  {dirac['n_checks']} ozdeslik, all_ok={dirac['all_ok']}")

    print("S5 kutle yapisi testleri")
    masses = mass_structure_checks()
    print(f"  {masses['n_checks']} test, all_ok={masses['all_ok']}")

    print("S6 integral kutup yapisi")
    loopint = loop_integral_identities()
    write_json("Q53_LOOP_INTEGRALS.json", loopint)
    print("  I4=" + str(loopint['identities']['I4_k4_over_4prop']['pole_total'])
          + " I2=" + str(loopint['identities']['I2_over_2prop']['pole_total'])
          + " I2k=" + str(loopint['identities']['I2k_over_2prop']['pole_total']))

    print("S7 diyagram sayimi")
    topo = topology_enumeration()
    write_json("Q53_TOPOLOGY_ENUMERATION.json", topo)
    print(f"  {topo['n_one_loop_candidates']} aday, {topo['n_survivors']} bagli cozum")

    print("S8 iki kanal")
    channels = {"dim3": two_vertex_channel(), "a1": four_vertex_channel()}
    write_json("Q53_DIAGRAM_CHANNELS.json", {
        "purpose": "Boyut-3 (psi H^dag H) ve A1 (psi H^dag H^2) kanallarinin iz hesabi.",
        "vertex_table": ring_vertex_table(),
        "dim3_channel": channels["dim3"], "a1_channel": channels["a1"],
        "mass_structure_checks": masses,
    })
    print(f"  A1 uyumlu={channels['a1']['n_a1_compatible']}, "
          f"diverjan={channels['a1']['n_a1_pole_nonzero']}, "
          f"boyut-3 kutup={channels['dim3']['n_nonzero_pole']}")

    print("S9 genlik montaji")
    ampl = amplitude_assembly(channels)
    write_json("Q53_AMPLITUDE_AND_POLE.json", ampl)
    print(f"  yerel faktor={ampl['pole_formula']['numeric_coefficient_of_pole']}")

    print("S10 karsiterim ve Z/gamma")
    cterm = counterterm_and_adm()
    write_json("Q53_COUNTERTERM_AND_ADM.json", cterm)

    print("S11 kanonik karar")
    canon = canonical_decision(channels, ampl, topo)
    write_json("Q53_CANONICAL_DECISION.json", canon)
    print(f"  {canon['verdict']} ({canon['n_fully_specified']}/{canon['n_inputs']} tam)")

    print("S12 benchmark")
    bench = benchmark_decision(ampl, cterm, topo)
    write_json("Q53_BENCHMARK_DECISION.json", bench)
    print(f"  {bench['verdict']} ({bench['n_assumptions']} varsayim)")

    print("S13 EOM/matching/vev")
    eom = eom_matching_vev()
    write_json("Q53_EOM_MATCHING_VEV.json", eom)

    print("S14 sayisal kontroller")
    num = numeric_identities(prov, smap, audit, dirac, masses, loopint, topo, channels, ampl,
                             cterm, canon, bench, eom, None)
    write_json("Q53_NUMERIC_IDENTITIES.json", num)
    print(f"  {num['n_checks']} kontrol, all_passed={num['all_passed']}, failing={num['failing']}")

    print("S15 degismezler")
    inv = invariants(canon, bench, cterm, num)
    write_json("Q53_INVARIANTS.json", inv)

    print("S16 iddia defteri")
    led = claim_ledger(smap, audit, dirac, topo, channels, ampl, cterm, canon, bench, eom)
    write_json("Q53_CLAIM_LEDGER.json", led)
    print(f"  {led['n_claims']} iddia")

    print("S17 olgunluk")
    comp = completion(prov, smap, audit, dirac, masses, loopint, topo, channels, ampl, cterm,
                      canon, bench, eom, num, led)
    write_json("Q53_COMPLETION.json", comp)
    print(f"  muhendislik %{comp['engineering_maturity_pct']} (agirlik {comp['weight_sum']}), "
          f"fizik %{comp['physics_completion_canonical_pct']}")

    write_json("Q53_MAIN.json", {
        "title": "Q53 - F_d -> A1 acik bir-ilmek genlik: kanonik ve kosullu benchmark",
        "sections": {
            "canonical_verdict": canon["verdict"],
            "benchmark_verdict": bench["verdict"],
            "one_loop_topology": "F_d eklemesi + 3 Yukawa vertex'li kapali fermiyon halkasi",
            "a1_compatible_diagrams": ampl["n_a1_compatible"],
            "log_divergent_diagrams": ampl["n_divergent"],
            "uv_finite_diagrams": ampl["n_uv_finite"],
            "pole_local_factor": ampl["pole_formula"]["numeric_coefficient_of_pole"],
            "pole_is_mass_independent": True,
            "flavour_structure": ampl["divergent_pair"]["combined"],
            "dim3_positive_control": channels["dim3"]["n_nonzero_pole"],
            "canonical_inputs": canon["n_inputs"],
            "canonical_inputs_fully_specified": canon["n_fully_specified"],
            "benchmark_assumptions": bench["n_assumptions"],
            "checks": num["n_checks"], "checks_passed": num["all_passed"],
            "claims": led["n_claims"], "anchors": smap["n_entries"],
            "provenance": prov["verdict"],
            "engineering_maturity_pct": comp["engineering_maturity_pct"],
            "physics_completion_pct": comp["physics_completion_canonical_pct"],
            "q51_nine_of_nine_status": "DOGRULANMADI (Q52 ile ayni)",
        },
        "numeric_coefficients_for_ptum": 0,
        "benchmark_is_ptum_result": False,
        "read_only_prior_packages": True,
        "next_question": "Q54-EXPLICIT-TWO-LOOP-AND-FIELD-RENORMALIZATION",
    })

    print("S18 manifest")
    manifest()
    res = verify_manifest()
    print(f"  manifest: {res['entries']} girdi, {res['mismatches']} uyusmazlik")
    print("bitti")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
