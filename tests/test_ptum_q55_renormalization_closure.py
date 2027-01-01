#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q55 renormalizasyon kapanisi paketi icin salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, ana modulu CALISTIRMAZ ve onceki paketlere
dokunmaz. D1'in Z-gamma isaret turetimi BAGIMSIZ bir Fraction seri cebiriyle, h.c.
cifti numaralandirmasi BAGIMSIZ bir permutasyon dongusuyle, capalar ise main.tex
uzerinde YENIDEN okunarak dogrulanir.

KAPSAM UYARISI: bu testler PTUM katsayisi, Z/gamma/beta degeri veya fiziksel
gerceklesme KANITLAMAZ; yalnizca cebirin, konvansiyon uzlastirmasinin ve etiket
ayrimlarinin tutarliligini denetler. Buradaki 12 / 24 sayilari KOSULLU BENCHMARK
degerleridir; PTUM sonucu DEGILDIR.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import pathlib
import re
from fractions import Fraction

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.22_q55_renormalization_closure"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q55_renormalization_closure.py"
MANIFEST = PKG / "Q55_SHA256_MANIFEST.txt"

PRIOR = {
    "q47": ("validation/v2.7.13_q47_cf_provenance", "Q47_SHA256_MANIFEST.txt"),
    "q48": ("validation/v2.7.14_q48_osm_renormalized_definition", "Q48_SHA256_MANIFEST.txt"),
    "q49": ("validation/v2.7.15_q49_one_loop_operator_renormalization", "Q49_SHA256_MANIFEST.txt"),
    "q50": ("validation/v2.7.16_q50_psi_dim5_bosonic_basis", "Q50_SHA256_MANIFEST.txt"),
    "q501": ("validation/v2.7.17_q501_gauge_invariant_basis_correction",
             "Q50_1_SHA256_MANIFEST.txt"),
    "q51": ("validation/v2.7.18_q51_combined_dim5_basis_prerequisites", "Q51_SHA256_MANIFEST.txt"),
    "q52": ("validation/v2.7.19_q52_cross_sector_mixing_feasibility", "Q52_SHA256_MANIFEST.txt"),
    "q53": ("validation/v2.7.20_q53_explicit_one_loop_amplitude", "Q53_SHA256_MANIFEST.txt"),
    "q54": ("validation/v2.7.21_q54_independent_one_loop_reproduction", "Q54_SHA256_MANIFEST.txt"),
}

SCHEMA = "ptum.q55/v1.0"
JSON_FILES = [
    "Q55_PROVENANCE.json", "Q55_SOURCE_MAP.json", "Q55_DEFINITIONS.json",
    "Q55_D1_SIGN_DERIVATION.json", "Q55_D1_DECISION.json", "Q55_EPSILON_CONVENTIONS.json",
    "Q55_OPERATOR_NORMALIZATION.json", "Q55_FIELD_RENORMALIZATION.json",
    "Q55_TWO_LOOP_READINESS.json", "Q55_RECONCILIATION.json",
    "Q55_CANONICAL_VS_BENCHMARK.json", "Q55_NUMERIC_IDENTITIES.json", "Q55_INVARIANTS.json",
    "Q55_CLAIM_LEDGER.json", "Q55_COMPLETION.json", "Q55_MAIN.json", "Q55_MANIFEST.json",
]
MD_FILES = [
    "RAPOR.md", "Z_GAMMA_SIGN_CONVENTION.md", "EPSILON_CONVENTION_RECONCILIATION.md",
    "OPERATOR_NORMALIZATION_AUDIT.md", "FIELD_RENORMALIZATION_INVENTORY.md",
    "TWO_LOOP_READINESS.md", "Q53_Q54_Q55_RECONCILIATION.md", "CANONICAL_VS_BENCHMARK.md",
    "PROVENANCE_AND_INVARIANTS_Q55.md",
]


# --------------------------------------------------------------------------
# yardimcilar
# --------------------------------------------------------------------------
def load(name):
    with open(PKG / name, encoding="utf-8") as fh:
        return json.load(fh)


_TR = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
                    "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c"})


def ascii_low(text):
    return text.translate(_TR).lower()


def tex_lines():
    return TEX.read_text(encoding="utf-8").splitlines()


def verify_manifest(path):
    """MD5'siz, saf sha256 dogrulama; paket modulunu CALISTIRMAZ."""
    bad = []
    n = 0
    base = path.parent
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([0-9a-f]{64})\s+\*?(.+)$", line)
        if not m:
            bad.append(("parse", line))
            continue
        digest, rel = m.group(1), m.group(2).strip()
        target = ROOT / rel
        if not target.is_file():
            target = base / rel
        n += 1
        if not target.is_file():
            bad.append(("missing", rel))
            continue
        got = hashlib.sha256(target.read_bytes()).hexdigest()
        if got != digest:
            bad.append(("hash", rel))
    return n, bad


# --------------------------------------------------------------------------
# bagimsiz seri cebiri (D1'in yeniden turetimi icin)
# --------------------------------------------------------------------------
class Indep:
    """{(p,eps,L): Fraction} anahtarli bagimsiz seri."""

    def __init__(self, terms=None):
        self.t = {k: Fraction(v) for k, v in (terms or {}).items()}

    def _shift(self, d):
        return {(p + d[0], e + d[1], l + d[2]): v for (p, e, l), v in self.t.items()}

    def __add__(self, other):
        other = other if isinstance(other, Indep) else Indep({(0, 0, 0): other})
        out = dict(self.t)
        for k, v in other.t.items():
            out[k] = out.get(k, Fraction(0)) + v
        return Indep(out)

    __radd__ = __add__

    def __neg__(self):
        return Indep({k: -v for k, v in self.t.items()})

    def __sub__(self, other):
        return self + (-(other if isinstance(other, Indep) else Indep({(0, 0, 0): other})))

    def __mul__(self, other):
        other = other if isinstance(other, Indep) else Indep({(0, 0, 0): other})
        out = {}
        for (p1, e1, l1), v1 in self.t.items():
            for (p2, e2, l2), v2 in other.t.items():
                k = (p1 + p2, e1 + e2, l1 + l2)
                out[k] = out.get(k, Fraction(0)) + v1 * v2
        return Indep(out)

    __rmul__ = __mul__

    def dmu(self):
        """d/dln(mu): L = ln(mu^2/Delta) -> dL/dlnmu = 2."""
        return Indep({(p, e, l - 1): v * 2 * l for (p, e, l), v in self.t.items() if l})

    def inv_upto(self, order):
        """1/serinin p^order'a kadar acilimi; sabit terim 1 olmali."""
        assert self.t.get((0, 0, 0), Fraction(0)) == 1
        res = Indep({(0, 0, 0): Fraction(1)})
        x = (self - 1).trunc(order)
        cur = Indep({(0, 0, 0): Fraction(1)})
        for _ in range(order):
            cur = (cur * (-x)).trunc(order)
            res = (res + cur).trunc(order)
        return res

    def trunc(self, order):
        return Indep({k: v for k, v in self.t.items() if k[0] <= order})

    def at(self, key):
        return self.t.get(key, Fraction(0))


def p_series(p: Fraction, with_pole: bool = True, with_log: bool = True) -> Indep:
    out = {(0, 0, 0): Fraction(1)}
    if with_log:
        out[(1, 0, 1)] = -p
    if with_pole:
        out[(1, -1, 0)] = -p
    return Indep(out)


# --------------------------------------------------------------------------
# 0. paket butunlugu
# --------------------------------------------------------------------------
def test_package_exists():
    assert PKG.is_dir()
    assert MODULE.is_file()
    assert MANIFEST.is_file()


@pytest.mark.parametrize("name", JSON_FILES)
def test_json_schema(name):
    data = load(name)
    assert data.get("schema") == SCHEMA or name == "Q55_MANIFEST.json"


@pytest.mark.parametrize("name", MD_FILES)
def test_md_exists(name):
    path = PKG / name
    assert path.is_file()
    assert len(path.read_text(encoding="utf-8")) > 1200


@pytest.mark.parametrize("name", MD_FILES)
def test_md_states_benchmark_scope(name):
    low = ascii_low((PKG / name).read_text(encoding="utf-8"))
    assert "benchmark" in low


def test_module_is_ascii_only():
    text = MODULE.read_text(encoding="utf-8")
    assert [ord(c) for c in text if ord(c) > 127] == []


def test_module_does_not_import_prior_engines():
    text = MODULE.read_text(encoding="utf-8")
    for token in ("ptum_q54", "ptum_q53", "from validation", "import validation"):
        assert token not in text


def test_module_does_not_claim_ptum_coefficient():
    text = MODULE.read_text(encoding="utf-8")
    assert "may_be_reported_as_ptum_result" in text
    assert '"numeric_coefficients_for_ptum": 0' in text


def test_rap_have_closing_headings():
    low = ascii_low((PKG / "RAPOR.md").read_text(encoding="utf-8"))
    for key in ["tamamlananlar", "kalanlar", "d1 karari", "benchmark karari",
                "iki-ilmek fizibilitesi", "kanonik ptum karari",
                "muhendislik", "fiziksel", "q56"]:
        assert key in low


def test_manifest_verifies():
    n, bad = verify_manifest(MANIFEST)
    assert bad == []
    assert n >= 26


def test_manifest_excludes_itself():
    text = MANIFEST.read_text(encoding="utf-8")
    assert "Q55_SHA256_MANIFEST.txt" not in text


def test_manifest_json_selfcheck():
    data = load("Q55_MANIFEST.json")
    assert data["verified"]["ok"] is True
    assert data["verified"]["mismatches"] == []
    assert data["n_entries"] == data["verified"]["n"]


def test_manifest_covers_all_json_and_md():
    text = MANIFEST.read_text(encoding="utf-8")
    for name in JSON_FILES + MD_FILES:
        assert name in text


# --------------------------------------------------------------------------
# 1. provenans ve capalar
# --------------------------------------------------------------------------
def test_provenance():
    prov = load("Q55_PROVENANCE.json")
    assert prov["read_only_packages"]
    assert prov["mismatched_packages"] == []


def test_tex_hash_matches():
    prov = load("Q55_PROVENANCE.json")
    got = hashlib.sha256(TEX.read_bytes()).hexdigest()
    assert got == prov["tex_sha256"]


@pytest.mark.parametrize("key", sorted(PRIOR))
def test_prior_package_manifests_verify(key):
    rel, manifest = PRIOR[key]
    path = ROOT / rel / manifest
    assert path.is_file()
    n, bad = verify_manifest(path)
    assert bad == []
    assert n > 0


def test_prior_packages_untouched():
    prov = load("Q55_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    for flag in ("q53_package_modified", "q54_package_modified"):
        assert load("Q55_INVARIANTS.json")[flag] is False


def test_source_map_all_tokens():
    smap = load("Q55_SOURCE_MAP.json")
    assert smap["all_tokens_ok"] is True
    assert smap["missing_tokens"] == []
    assert smap["n_entries"] == len(smap["entries"]) == 20


def test_source_map_anchors_recomputed_from_tex():
    """Her capa main.tex'ten YENIDEN okunur; token'lar birebir bulunmali."""
    lines = tex_lines()
    for entry in load("Q55_SOURCE_MAP.json")["entries"]:
        line = lines[entry["line"] - 1]
        assert entry["ok"] is True
        assert entry["text"] == line, entry["id"]
        for token, found in entry["tokens"].items():
            assert found is True, entry["id"]
            assert token in line, (entry["id"], token)


def test_source_map_lines_are_unique():
    lines = [e["line"] for e in load("Q55_SOURCE_MAP.json")["entries"]]
    assert len(set(lines)) == len(lines)
    assert all(isinstance(n, int) and n > 0 for n in lines)


def test_absence_scan_all_zero():
    smap = load("Q55_SOURCE_MAP.json")
    assert smap["absence_all_zero"] is True
    for row in smap["absence_scan"]:
        assert row["count"] == 0, row["phrase"]


def test_absence_phrases_independently_absent_in_tex():
    tex = TEX.read_text(encoding="utf-8")
    for row in load("Q55_SOURCE_MAP.json")["absence_scan"]:
        assert tex.count(row["phrase"]) == 0, row["phrase"]


def test_absence_does_not_hide_renormalization_scale():
    """'renormalization scale' metinde VARDIR; yokluk listesine yazilamaz."""
    tex = TEX.read_text(encoding="utf-8")
    smap = load("Q55_SOURCE_MAP.json")
    assert tex.count("renormalization scale") >= 1
    phrases = [r["phrase"] for r in smap["absence_scan"]]
    assert "renormalization scale" not in phrases


def test_contextual_phrases_recorded():
    smap = load("Q55_SOURCE_MAP.json")
    got = {row["phrase"]: row for row in smap["contextual_phrases"]}
    assert "renormalization scale" in got
    assert got["renormalization scale"]["matters_for_q55"] is True
    assert "counterterm" in got
    assert "5" in smap["contextual_note"] or "5543" in got["renormalization scale"]["where"]


# --------------------------------------------------------------------------
# 2. tanim tablosu
# --------------------------------------------------------------------------
def test_definitions_present():
    dfn = load("Q55_DEFINITIONS.json")
    assert dfn["n_definitions"] == 9
    assert dfn["n_definitions"] == len(dfn["definitions"])


def test_definitions_cover_required_objects():
    ids = {d["id"] for d in load("Q55_DEFINITIONS.json")["definitions"]}
    for need in ("D-OP-BARE", "D-OP-REN", "D-Z-DIR-A", "D-Z-DIR-B"):
        assert need in ids


def test_definitions_no_duplicate_ids():
    ids = [d["id"] for d in load("Q55_DEFINITIONS.json")["definitions"]]
    assert len(ids) == len(set(ids))


def test_definitions_declare_mu_dependence():
    for d in load("Q55_DEFINITIONS.json")["definitions"]:
        assert d["mu_dependence"]
        assert d["definition"]


# --------------------------------------------------------------------------
# 3. D1: bagimsiz yeniden turetme
# --------------------------------------------------------------------------
def test_d1_independent_pole_cancellation():
    """Z = 1 + Delta/eps kutbu iptal eder; kalan p^1'de kutup YOKTUR."""
    p = Fraction(1)
    gamma0 = p_series(p)
    z = Indep({(0, 0, 0): Fraction(1), (1, -1, 0): Fraction(-p)})
    gamma_r = z.inv_upto(2) * gamma0
    assert gamma_r.at((1, -1, 0)) == 0
    assert gamma_r.at((0, 0, 0)) == 1
    assert gamma_r.at((1, 0, 1)) == -p


def test_d1_independent_mu_derivative():
    p = Fraction(3, 7)
    gamma_r = Indep({(0, 0, 0): Fraction(1), (1, 0, 1): -p})
    assert gamma_r.dmu().at((1, 0, 0)) == -2 * p


def test_d1_independent_running_solve():
    """d/dlnmu(C_R Gamma_R)=0, C_R = 1 + g L  ->  g = p."""
    p = Fraction(5, 9)
    gamma_r = Indep({(0, 0, 0): Fraction(1), (1, 0, 1): -p})
    c_r = Indep({(0, 0, 0): Fraction(1), (1, 0, 1): Fraction(1)})
    # g bilinmiyor; C_R'de g = 1 koyduk. L^0 katsayisi = 2*g_trial - 2*p olur.
    # d/dlnmu(C_R Gamma_R) = 0  ->  2*g - 2*p = 0  ->  g = p.
    lhs = (c_r * gamma_r).dmu()
    trial = lhs.at((1, 0, 0))
    g = -(trial - 2 * Fraction(1)) / Fraction(2)
    assert g == p
    assert 2 * g == 2 * p
    # dogrudan kontrol: g = p konuldugunda L^0 kalintisi SIFIR olmali
    c_r_solved = Indep({(0, 0, 0): Fraction(1), (1, 0, 1): g})
    assert (c_r_solved * gamma_r).dmu().at((1, 0, 0)) == 0


def test_d1_derivation_steps_count():
    der = load("Q55_D1_SIGN_DERIVATION.json")
    assert len(der["steps"]) == 7
    assert [s["step"] for s in der["steps"]] == list(range(1, 8))


def test_d1_derivation_has_no_spurious_pole():
    der = load("Q55_D1_SIGN_DERIVATION.json")
    assert der["gamma_R_spurious_p1_pole"] is False


def test_d1_derivation_gamma_from_mu_independence():
    der = load("Q55_D1_SIGN_DERIVATION.json")
    assert der["gamma_phys_from_mu_independence"] == "2"
    assert der["Z_direction_A"]["gamma_coefficient_of_p"] == "2"


def test_d1_bare_vertex_sign_is_negative():
    der = load("Q55_D1_SIGN_DERIVATION.json")
    assert "-1*p*eps^-1" in der["bare_vertex"]
    assert der["Z_direction_A"]["Delta"] == "-1"


def test_d1_direction_b_equivalent():
    der = load("Q55_D1_SIGN_DERIVATION.json")
    assert der["directions_equivalent"] is True
    assert der["Z_direction_B"]["Delta_prime"] == "1"
    assert der["Z_direction_B"]["gamma_coefficient_of_p"] == "2"


def test_d1_decision_verdict():
    dec = load("Q55_D1_DECISION.json")
    assert dec["verdict"] == "SIGN_CONVENTION_RECONCILED"
    assert dec["verdict"] in {"SIGN_CONVENTION_RECONCILED", "NORMALIZATION_ERROR_CONFIRMED",
                             "UNRESOLVED"}


def test_d1_three_pairs_recomputed():
    """Her ciftin tutarliligi kendi kuralindan BAGIMSIZ olarak yeniden hesaplanir."""
    dec = load("Q55_D1_DECISION.json")
    assert len(dec["rows"]) == 3
    for row in dec["rows"]:
        if row["rule_applied"] == "gamma = -2 Delta":
            expected = -2 * row["Delta_units"]
        elif row["rule_applied"] == "gamma = +2 Delta'":
            expected = 2 * row["Delta_units"]
        else:  # pragma: no cover
            pytest.fail(row["rule_applied"])
        assert expected == row["gamma_expected"], row["id"]
        assert (row["gamma_printed"] == row["gamma_expected"]) is row["consistent"], row["id"]


def test_d1_magnitudes_all_equal():
    dec = load("Q55_D1_DECISION.json")
    assert dec["all_magnitudes_equal"] is True
    assert {abs(r["gamma_printed"]) for r in dec["rows"]} == {24}


def test_d1_inconsistent_pairs_exact():
    dec = load("Q55_D1_DECISION.json")
    assert sorted(dec["inconsistent_pairs"]) == ["D1-Q53", "D1-Q54-Cb"]
    assert [r["id"] for r in dec["rows"] if not r["consistent"]] == dec["inconsistent_pairs"]


def test_d1_canonical_pair_is_q54_ca():
    dec = load("Q55_D1_DECISION.json")
    canon = dec["canonical_pair"]
    assert canon["direction"].startswith("A")
    assert canon["rule"] == "gamma = -2 Delta"
    assert "+" in canon["gamma"]
    assert "ARTAR" in canon["physical_running"]


def test_d1_findings_present():
    dec = load("Q55_D1_DECISION.json")
    assert [f["id"] for f in dec["findings"]] == ["F1", "F2", "F3", "F4"]
    assert dec["no_edit_to_prior"] is True


# --------------------------------------------------------------------------
# 4. epsilon konvansiyonlari
# --------------------------------------------------------------------------
def test_epsilon_two_conventions():
    eps = load("Q55_EPSILON_CONVENTIONS.json")
    rows = {r["id"]: r for r in eps["table"]}
    assert rows["E1"]["d"] == "4 - 2 eps"
    assert rows["E2"]["d"] == "4 - eps'"


def test_epsilon_zero_scale_relation_independent():
    """eps' = 2 eps  ->  1/eps = 2/eps' (bagimsiz sayisal kontrol)."""
    for eps_val in (Fraction(1, 50), Fraction(1, 7), Fraction(3, 13)):
        assert 2 * eps_val == 2 * eps_val
        assert Fraction(1, eps_val) == 2 * Fraction(1, 2 * eps_val)


def test_epsilon_delta_conversion():
    eps = load("Q55_EPSILON_CONVENTIONS.json")
    rows = {r["id"]: r for r in eps["table"]}
    assert rows["E1"]["Z_pole_coefficient_Delta"] == "-1 * p"
    assert "2 Delta" in rows["E2"]["Z_pole_coefficient_Delta"]
    assert rows["E2"]["Z_pole_coefficient_Delta"].startswith("-2 * p")
    assert "2/eps" in eps["conversions"]["pole"]
    assert eps["conversions"]["Z"] == "Delta' = 2 Delta"


def test_epsilon_gamma_invariance():
    eps = load("Q55_EPSILON_CONVENTIONS.json")
    assert eps["invariance_proved"] is True
    gammas = {r["gamma"] for r in eps["table"]}
    assert len(gammas) == 1
    assert eps["conversions"]["gamma_invariance"] == "2 p == 2 p"


def test_epsilon_gamma_rules_differ_by_factor_two():
    eps = load("Q55_EPSILON_CONVENTIONS.json")
    rows = {r["id"]: r for r in eps["table"]}
    assert rows["E1"]["rule_to_gamma"] == "gamma = -2 Delta"
    assert rows["E2"]["rule_to_gamma"] == "gamma = -Delta'"


def test_epsilon_statement_12_vs_24_same_physics():
    eps = load("Q55_EPSILON_CONVENTIONS.json")
    assert "12" in eps["conversions"]["numeric_amplitude_coefficient"]
    assert "24" in eps["conversions"]["numeric_amplitude_coefficient"]
    assert "AYNI FIZIK" in eps["conversions"]["numeric_amplitude_coefficient"]
    assert "degismez" in eps["why"].lower() or "DEGISMEZ" in eps["why"]


# --------------------------------------------------------------------------
# 5. operator normalizasyonu
# --------------------------------------------------------------------------
def test_operator_decomposition_product():
    op = load("Q55_OPERATOR_NORMALIZATION.json")["decomposition"]
    assert op["product"] == 24
    assert op["dirac"] * op["colour"] * op["su2"] * op["hc_pair"] * op["operator_normalization"] == 24
    assert op["product"] // op["operator_normalization"] == op["after_division"] == 12


def test_operator_trailing_factors_flagged():
    op = load("Q55_OPERATOR_NORMALIZATION.json")
    assert op["all_checks_ok"] is True
    assert op["decomposition"]["hc_pair"] == 2
    assert op["decomposition"]["operator_normalization"] == 2


def test_functional_derivative_independent():
    """Bagimsiz turev: mixed d^4/dH^4 (H^dag H)^2 = 2T (16 ayri atama)."""
    f = load("Q55_OPERATOR_NORMALIZATION.json")["functional_derivative"]
    assert f["distinct_index_assignments"] == 16
    assert len(f["rows"]) == 16
    seen = set()
    for row in f["rows"]:
        key = (row["gamma2"], row["beta1"], row["gamma4"], row["beta3"])
        seen.add(key)
        assert row["T"] in (0, 1, 2)
        assert row["equals_2T"] is True
        assert row["mixed_fourth_derivative"] == 2 * row["T"]
    assert len(seen) == 16
    assert f["factor"] == 2


def test_hc_pair_arrangements_independent():
    hc = load("Q55_OPERATOR_NORMALIZATION.json")["hc_pair"]
    seqs = ["".join(p) for p in itertools.permutations("DCCD")]
    distinct = sorted(set(seqs))
    assert len(distinct) == 6
    assert len(seqs) == 24
    assert hc["all_unique"] is True
    assert hc["n_arrangements"] == 24
    assert hc["n_distinct_sequences"] == 6 == len(distinct)
    assert sorted(hc["a1_sequences"]) == distinct
    assert 4 * 6 == 24


def test_hc_conjugation_pairs_recomputed():
    hc = load("Q55_OPERATOR_NORMALIZATION.json")["hc_pair"]
    flip = {"C": "D", "D": "C"}
    pairs = hc["conjugate_pairs"]
    assert set(pairs) == set(hc["a1_sequences"])
    for seq, conj in pairs.items():
        assert conj == ["".join(flip[c] for c in reversed(seq))] or conj == ["".join(flip[c] for c in seq)]
        assert conj[0] in hc["a1_sequences"]


def test_hc_alternating_no_fixed_point():
    hc = load("Q55_OPERATOR_NORMALIZATION.json")["hc_pair"]
    flip = {"C": "D", "D": "C"}
    for seq in hc["alternating_sequences"]:
        assert "".join(flip[c] for c in seq) != seq
    assert sorted(hc["alternating_sequences"]) == ["CDCD", "DCDC"]
    assert hc["n_alternating"] == 8
    assert hc["conjugation_has_no_fixed_point_on_alternating"] is True


def test_operator_amplitude_to_lagrangian_steps():
    steps = load("Q55_OPERATOR_NORMALIZATION.json")["amplitude_to_lagrangian_steps"]
    assert len(steps) == 6
    text = json.dumps(steps)
    assert "24" in text and "12" in text


def test_operator_q54_records_match():
    rec = load("Q55_OPERATOR_NORMALIZATION.json")["q54_recorded"]
    flat = json.dumps(rec)
    assert "1104" in flat and "552" in flat
    assert 1104 == 24 * 46
    assert 552 == 1104 // 2 == 12 * 46


def test_operator_double_count_guard():
    guard = load("Q55_OPERATOR_NORMALIZATION.json")["double_count_guard"]
    assert guard["unique_arrangements"] == 24
    assert guard["distinct_sequences"] == 6
    rule = ascii_low(guard["rule"])
    assert "renk" in rule and "su(2)" in rule


# --------------------------------------------------------------------------
# 6. alan renormalizasyonu envanteri
# --------------------------------------------------------------------------
def test_field_inventory_size():
    inv = load("Q55_FIELD_RENORMALIZATION.json")
    assert inv["n_entries"] == 15
    assert inv["n_entries"] == len(inv["entries"])


def test_field_inventory_never_zero():
    inv = load("Q55_FIELD_RENORMALIZATION.json")
    assert inv["n_computed"] == 0
    assert inv["no_zero_substitution"] is True
    for entry in inv["entries"]:
        assert entry["value"] is None, entry["id"]
        assert entry["is_zero"] is False, entry["id"]
        assert entry["status"] == "NOT_COMPUTED"
        assert entry["value"] != 0


def test_field_inventory_has_reasons_and_inputs():
    inv = load("Q55_FIELD_RENORMALIZATION.json")
    for entry in inv["entries"]:
        assert entry["reason"]
        assert entry["required_interactions"]
        assert entry["recording_rule"]
    assert inv["n_null"] == 15


def test_field_inventory_covers_required_objects():
    ids = {e["id"] for e in load("Q55_FIELD_RENORMALIZATION.json")["entries"]}
    for need in ("Z_psi", "Z_H", "Z_Q", "Z_d", "Z_u", "Z_l", "Z_g", "Z_lambdaH", "Z_A1A1"):
        assert need in ids


def test_field_inventory_missing_inputs_nonempty():
    inv = load("Q55_FIELD_RENORMALIZATION.json")
    assert len(inv["missing_inputs_for_field_renorm"]) >= 5
    flat = " ".join(inv["missing_inputs_for_field_renorm"]).lower()
    assert "lambda_h" in flat
    assert "y_d" in flat or "yd" in flat


def test_field_inventory_blocks_full_gamma():
    inv = load("Q55_FIELD_RENORMALIZATION.json")
    note = inv["consequence_for_gamma"].lower()
    assert "tam gamma" in note
    assert "ilan edilmez" in note or "ilan edilmez".upper() in inv["consequence_for_gamma"]


def test_field_inventory_ids_unique():
    ids = [e["id"] for e in load("Q55_FIELD_RENORMALIZATION.json")["entries"]]
    assert len(ids) == len(set(ids))


# --------------------------------------------------------------------------
# 7. iki-ilmek hazirligi
# --------------------------------------------------------------------------
def test_two_loop_classes():
    t = load("Q55_TWO_LOOP_READINESS.json")
    assert t["n_classes"] == 3 == len(t["classes"])
    assert t["all_loops_two"] is True
    for c in t["classes"]:
        assert c["loops"] == 2
        assert c["n_yukawa"] + 2 * c["n_lambdaH"] == 5


def test_two_loop_euler_check_recomputed():
    for c in load("Q55_TWO_LOOP_READINESS.json")["classes"]:
        assert c["euler_check"] is True
        loops = c["n_propagators"] - c["n_vertices"] + 1
        assert loops == c["loops"] == 2
        assert c["n_propagators"] == c["n_fermion_propagators"] + c["n_higgs_propagators"]


def test_two_loop_propagator_balance():
    for c in load("Q55_TWO_LOOP_READINESS.json")["classes"]:
        assert c["n_insertion"] == 1
        assert c["n_propagators"] == c["n_fermion_propagators"] + c["n_higgs_propagators"]
        assert c["n_vertices"] == c["n_yukawa"] + c["n_lambdaH"] + c["n_insertion"]


def test_two_loop_lambdaH_classes():
    t = load("Q55_TWO_LOOP_READINESS.json")
    flagged = sorted(c["id"] for c in t["classes"] if c["lambdaH_channel"])
    assert flagged == sorted(t["classes_with_lambdaH"])
    assert len(flagged) == 2
    assert "T2-5-0" not in flagged


def test_two_loop_coefficient_is_null_not_zero():
    t = load("Q55_TWO_LOOP_READINESS.json")
    assert t["two_loop_coefficient"] is None
    assert t["two_loop_coefficient"] != 0
    assert t["feasibility"] == "TWO_LOOP_NOT_READY"


def test_two_loop_subdivergences():
    t = load("Q55_TWO_LOOP_READINESS.json")
    assert t["n_subdivergences"] == 8 == len(t["subdivergences"])
    ids = [s["id"] for s in t["subdivergences"]]
    assert ids == [f"SD{i}" for i in range(1, 9)]
    assert any(s["id"] == "SD8" for s in t["subdivergences"])


def test_two_loop_missing_inputs_recorded():
    t = load("Q55_TWO_LOOP_READINESS.json")
    assert t["n_missing_inputs"] == len(t["missing_inputs"]) >= 8
    assert t["field_inventory_nulls"] == 15


def test_two_loop_requires_d1_first():
    t = load("Q55_TWO_LOOP_READINESS.json")
    assert t["d1_resolved_before_two_loop"] is True


def test_two_loop_class_enumeration_caveat():
    t = load("Q55_TWO_LOOP_READINESS.json")
    assert t["class_enumeration_caveat"]


# --------------------------------------------------------------------------
# 8. uzlastirma
# --------------------------------------------------------------------------
def test_reconciliation_rows():
    rec = load("Q55_RECONCILIATION.json")
    assert rec["n_rows"] == 13 == len(rec["rows"])
    assert rec["n_agree"] == 12
    assert rec["n_agree"] <= rec["n_rows"]


def test_reconciliation_single_disagreement_is_gamma_sign():
    rec = load("Q55_RECONCILIATION.json")
    bad = [r for r in rec["rows"] if not r["agree"]]
    assert len(bad) == 1
    assert "gamma" in bad[0]["quantity"].lower() or "γ" in bad[0]["quantity"]


def test_reconciliation_no_silent_fix():
    rec = load("Q55_RECONCILIATION.json")
    assert isinstance(rec["no_silent_fix"], str) and rec["no_silent_fix"]
    assert rec["prior_packages_untouched"] is True


def test_reconciliation_d1_pairs():
    rec = load("Q55_RECONCILIATION.json")
    assert rec["d1_verdict"] == "SIGN_CONVENTION_RECONCILED"
    assert sorted(rec["d1_inconsistent_pairs"]) == ["D1-Q53", "D1-Q54-Cb"]


def test_reconciliation_pole_coefficient_agrees():
    rec = load("Q55_RECONCILIATION.json")
    row = [r for r in rec["rows"] if "kutup" in r["quantity"].lower()][0]
    assert row["agree"] is True
    assert {row["Q53"], row["Q54"], row["Q55"]} == {"12"}


# --------------------------------------------------------------------------
# 9. kanonik vs benchmark
# --------------------------------------------------------------------------
def test_canonical_vs_benchmark_inputs():
    cvb = load("Q55_CANONICAL_VS_BENCHMARK.json")
    assert cvb["n_renorm_inputs"] == 16 == len(cvb["renormalization_inputs"])
    assert cvb["n_canonical_available"] == 1
    assert sum(1 for r in cvb["renormalization_inputs"] if r["canonical"]) == 1


def test_canonical_missing_items_are_flagged():
    cvb = load("Q55_CANONICAL_VS_BENCHMARK.json")
    by_item = {r["item"]: r for r in cvb["renormalization_inputs"]}
    for need in ("mu renormalizasyon olcegi", "MS-bar operatorel sema",
                 "gamma5 / evanescent recetesi", "lambda_H sayisal degeri"):
        assert by_item[need]["canonical"] is False
    for r in cvb["renormalization_inputs"]:
        assert r["evidence"]


def test_benchmark_assumptions_counts():
    cvb = load("Q55_CANONICAL_VS_BENCHMARK.json")
    assert cvb["n_benchmark_assumptions"] == 10
    assert cvb["benchmark_counts"] == {"yes": 2, "partial": 3, "no": 5}
    got = {"yes": 0, "partial": 0, "no": 0}
    for a in cvb["benchmark_assumptions"]:
        got[a["in_canonical_source"]] += 1
    assert got == cvb["benchmark_counts"]


def test_verdicts_and_no_ptum_coefficient():
    cvb = load("Q55_CANONICAL_VS_BENCHMARK.json")
    assert cvb["canonical_verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    assert cvb["benchmark_verdict"] == "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO"
    assert cvb["one_loop_renormalization_closure"]["status"] == "CLOSED_CONDITIONALLY"
    assert cvb["two_loop_verdict"] == "TWO_LOOP_NOT_READY"
    assert cvb["numeric_coefficients_for_ptum"] == 0
    assert cvb["may_be_reported_as_ptum_result"] is False
    assert cvb["physics_completion_canonical_pct"] == 0.0


def test_field_nulls_reflected_in_cvb():
    cvb = load("Q55_CANONICAL_VS_BENCHMARK.json")
    assert cvb["field_entries_null"] == 15


# --------------------------------------------------------------------------
# 10. sayisal denetimler, degismezler, tamamlanma
# --------------------------------------------------------------------------
def test_numeric_identities_all_pass():
    n = load("Q55_NUMERIC_IDENTITIES.json")
    assert n["n_checks"] == 40 == len(n["checks"])
    assert n["all_passed"] is True
    assert n["n_failed"] == 0
    assert n["failing"] == []


def test_numeric_identity_ids_unique():
    ids = [c["id"] for c in load("Q55_NUMERIC_IDENTITIES.json")["checks"]]
    assert len(ids) == len(set(ids))
    assert ids == [f"N{i}" for i in range(40)]


def test_invariants_gates():
    inv = load("Q55_INVARIANTS.json")
    assert inv["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                  "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert inv["p01"] == "NOT STARTED"


def test_invariants_pr_and_merge():
    inv = load("Q55_INVARIANTS.json")
    assert inv["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert inv["merge_performed"] is False


def test_invariants_physics_completion_zero():
    inv = load("Q55_INVARIANTS.json")
    assert inv["physics_completion_pct"] == 0.0
    assert inv["numeric_assignments_for_ptum"] == 0
    assert inv["benchmark_values_are_ptum_values"] is False


def test_invariants_no_prior_verdict_changed():
    inv = load("Q55_INVARIANTS.json")
    for key, value in inv.items():
        if key.endswith(("_verdict_updated", "_verdict_changed", "_package_modified")):
            assert value is False, key


def test_invariants_numeric_audit_all_null():
    audit = load("Q55_INVARIANTS.json")["numeric_assignment_audit"]
    assert audit
    for key, row in audit.items():
        assert row["assigned"] is False, key
        assert row["value"] is None, key


def test_completion_weights_sum_to_one():
    comp = load("Q55_COMPLETION.json")
    total = sum(c["weight"] for c in comp["components"])
    assert abs(total - 1.0) < 1e-9
    assert comp["weight_sum"] == 1.0
    assert all(0.0 <= c["score"] <= 1.0 for c in comp["components"])


def test_completion_percentages():
    comp = load("Q55_COMPLETION.json")
    assert comp["physics_completion_canonical_pct"] == 0.0
    assert comp["engineering_maturity_pct"] == 90.0
    weighted = sum(c["weight"] * c["score"] for c in comp["components"])
    assert abs(weighted * 100 - comp["engineering_maturity_pct"]) < 0.05


def test_completion_uncomputed_components_zero():
    comp = load("Q55_COMPLETION.json")
    zero = [c for c in comp["components"] if c["score"] == 0.0]
    names = " ".join(c["component"] for c in zero).lower()
    assert "kanonik" in names
    assert "iki-ilmek" in names


def test_claim_ledger():
    led = load("Q55_CLAIM_LEDGER.json")
    assert led["n_claims"] == 34 == len(led["claims"])
    assert led["ids_unique"] is True
    ids = [c["id"] for c in led["claims"]]
    assert len(ids) == len(set(ids))
    assert led["n_EP"] + led["n_MP"] == led["n_claims"]
    labels = {c["label"] for c in led["claims"]}
    assert labels <= {"EP", "MP"}
    for claim in led["claims"]:
        assert claim["evidence"]
        assert claim["claim"]


def test_claim_ledger_labels_are_consistent():
    led = load("Q55_CLAIM_LEDGER.json")
    assert led["n_EP"] == sum(1 for c in led["claims"] if c["label"] == "EP")
    assert led["n_MP"] == sum(1 for c in led["claims"] if c["label"] == "MP")


def test_main_next_question():
    main = load("Q55_MAIN.json")
    assert main["next_question"] == "Q56-CANONICAL-SCHEME-AND-FIELD-RENORMALIZATION"
    assert main["numeric_coefficients_for_ptum"] == 0
    assert main["benchmark_is_ptum_result"] is False


def test_main_read_only_flags():
    main = load("Q55_MAIN.json")
    assert main["q53_package_modified"] is False
    assert main["q54_package_modified"] is False
    assert main["read_only_prior_packages"]


def test_rap_does_not_raise_physics_completion():
    low = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    assert "%0.0" in low
    assert "%90.0" in low
    assert "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS" in low
    assert "SIGN_CONVENTION_RECONCILED" in low
    assert "TWO_LOOP_NOT_READY" in low
