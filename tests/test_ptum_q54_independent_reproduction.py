#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q54 bagimsiz bir-ilmek yeniden uretim paketi icin salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, ana modulu CALISTIRMAZ ve onceki paketlere
dokunmaz. Dirac izlerini BAGIMSIZ bir temsille (Dirac-Pauli tabani + karmasik
aritmetik), SU(2) kontraksiyonlarini ve flavour kuralini da ACIK indis toplamiyla
yeniden hesaplayarak paket JSON'larindaki katsayilari dogrular.

KAPSAM UYARISI: bu testler PTUM katsayisi, Z/gamma/beta degeri veya fiziksel
gerceklesme KANITLAMAZ; yalnizca hesabin ve etiket ayrimlarinin tutarliligini
denetler. Buradaki 12 / 24 sayilari KOSULLU BENCHMARK degerleridir.
"""

from __future__ import annotations

import hashlib
import itertools
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.21_q54_independent_one_loop_reproduction"
Q53 = ROOT / "validation/v2.7.20_q53_explicit_one_loop_amplitude"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q54_independent_reproduction.py"
MANIFEST = PKG / "Q54_SHA256_MANIFEST.txt"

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
}

SCHEMA = "ptum.q54/v1.0"
CANONICAL_LABELS = {
    "CANONICAL_ONE_LOOP_COMPUTED_NONZERO", "CANONICAL_ONE_LOOP_COMPUTED_ZERO",
    "CANONICAL_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
}
BENCHMARK_LABELS = {"CONDITIONAL_BENCHMARK_COMPUTED_NONZERO",
                    "CONDITIONAL_BENCHMARK_COMPUTED_ZERO"}

JSON_FILES = [
    "Q54_PROVENANCE.json", "Q54_SOURCE_MAP.json", "Q54_VERTEX_INVENTORY.json",
    "Q54_FERMION_LINES.json", "Q54_CHIRALITY_PATTERNS.json", "Q54_DIRAC_TRACES.json",
    "Q54_INDEX_CONTRACTIONS.json", "Q54_COMBINATORICS.json", "Q54_LOOP_INTEGRALS.json",
    "Q54_COUNTERTERM_ADM.json", "Q54_COMPARISON.json", "Q54_CANONICAL_INPUTS.json",
    "Q54_CANONICAL_DECISION.json", "Q54_BENCHMARK_DECISION.json",
    "Q54_NUMERIC_IDENTITIES.json", "Q54_INVARIANTS.json", "Q54_CLAIM_LEDGER.json",
    "Q54_COMPLETION.json", "Q54_MAIN.json", "Q54_MANIFEST.json",
]

MD_FILES = [
    "RAPOR.md", "BAGIMSIZ_DIYAGRAM_VE_KIRALITE_DENETIMI.md", "DIRAC_IZLERI.md",
    "GAUGE_VE_FLAVOUR_KONTRAKSIYONLARI.md", "KOMBINATORIK_KATSAYI_DENETIMI.md",
    "UV_IR_VE_DIMREG.md", "COUNTERTERM_VE_ANORMAL_BOYUT.md", "Q53_Q54_KARSILASTIRMASI.md",
    "KANONIK_VE_BENCHMARK_SINIRI.md", "PROVENANS_VE_DEGISMEZLER_Q54.md",
]

FINAL_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Bilimsel karar",
    "## Mühendislik/nümerik olgunluk (%)", "## Fiziksel tamamlanma (%)",
    "## Q55 için önerilen araştırma sorusu",
]

SINGLE_LOOP = ["DCDC", "CDCD"]
INDEX_OK = ["DCDC", "CDDC", "DCCD", "CDCD"]


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def frac(value) -> float:
    if isinstance(value, str):
        if "/" in value:
            num, den = value.split("/")
            return float(num) / float(den)
        return float(value)
    return float(value)


# ---------------------------------------------------------------------------
# Bagimsiz Dirac motoru (Dirac-Pauli tabani, karmasik aritmetik)
# ---------------------------------------------------------------------------
def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def _madd(a, b):
    return [[a[i][j] + b[i][j] for j in range(4)] for i in range(4)]


def _mscale(a, s):
    return [[a[i][j] * s for j in range(4)] for i in range(4)]


def _tr(a):
    return sum(a[i][i] for i in range(4))


def _eye():
    return [[1.0 if i == j else 0.0 for j in range(4)] for i in range(4)]


def _zero():
    return [[0.0] * 4 for _ in range(4)]


def gamma_pauli():
    """Dirac-Pauli: g0 = diag(I,-I), gi = [[0,si],[-si,0]], g5 = [[0,I],[I,0]]."""
    sig = {
        1: [[0, 1], [1, 0]],
        2: [[0, -1j], [1j, 0]],
        3: [[1, 0], [0, -1]],
    }
    out = {"0": [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]}
    for idx in (1, 2, 3):
        s = sig[idx]
        out[str(idx)] = [[0, 0, s[0][0], s[0][1]],
                         [0, 0, s[1][0], s[1][1]],
                         [-s[0][0], -s[0][1], 0, 0],
                         [-s[1][0], -s[1][1], 0, 0]]
    out["5"] = [[0, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, 0]]
    return {k: [[complex(x) for x in row] for row in v] for k, v in out.items()}


GD = gamma_pauli()
PR = _mscale(_madd(_eye(), GD["5"]), 0.5)
PL = _mscale(_madd(_eye(), _mscale(GD["5"], -1.0)), 0.5)


def slash(k):
    out = _zero()
    for idx, comp in zip("0123", k):
        if comp:
            out = _madd(out, _mscale(GD[idx], comp))
    return out


def ring_trace(sequence, k, m_q, m_d):
    """Tr[(k+m0) P0 (k+m1) P1 (k+m2) P2 (k+m3) P3] (D->R, C->L).

    Kutle dizisi KONUM tabanlidir ve i indeksi (i, i+1) kenaridir:
    kapanis Q kenarlarini (0-1) ve (2-3), d kenarlarini (1-2) ve (3-0) secer;
    bu nedenle (m_Q, m_d, m_Q, m_d) - kiraliteye gore DEGIL.
    """
    masses = (m_q, m_d, m_q, m_d)
    total = _eye()
    for ch, mass in zip(sequence, masses):
        prop = _madd(slash(k), _mscale(_eye(), mass))
        p = PR if ch == "D" else PL
        total = _mm(total, _mm(prop, p))
    return _tr(total)


K_A = (1.0, 2.0, 3.0, 4.0)
K_B = (2.5, 0.5, 1.0, 2.0)
M_Q = 1.5
M_D = 1.25


def k2(k):
    return k[0] ** 2 - k[1] ** 2 - k[2] ** 2 - k[3] ** 2


# ---------------------------------------------------------------------------
# 1. paket butunlugu
# ---------------------------------------------------------------------------
def test_package_exists():
    assert PKG.is_dir() and (PKG / "code").is_dir()
    assert (PKG / "code/ptum_q54_independent_reproduction.py").is_file()


@pytest.mark.parametrize("name", JSON_FILES)
def test_json_schema(name):
    path = PKG / name
    assert path.is_file(), name
    assert json.loads(path.read_text(encoding="utf-8"))["schema"] == SCHEMA


@pytest.mark.parametrize("name", MD_FILES)
def test_md_exists(name):
    path = PKG / name
    assert path.is_file(), name
    assert len(path.read_text(encoding="utf-8")) > 900, name


@pytest.mark.parametrize("name", MD_FILES)
def test_md_states_benchmark_scope(name):
    text = (PKG / name).read_text(encoding="utf-8")
    assert "benchmark" in text.lower(), name


def test_module_is_ascii_only():
    src = MODULE.read_text(encoding="utf-8")
    assert [c for c in src if ord(c) > 127] == []
    compile(src, str(MODULE), "exec")


def test_module_does_not_import_q53():
    src = MODULE.read_text(encoding="utf-8")
    assert "import q53" not in src and "from q53" not in src
    assert "v2.7.20_q53" in src  # yalnizca S11 karsilastirmasinda yol olarak gecer


def test_rap_have_closing_headings():
    text = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    for heading in FINAL_HEADINGS:
        assert heading in text, heading


# ---------------------------------------------------------------------------
# 2. manifest ve provenans
# ---------------------------------------------------------------------------
def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entries(path: pathlib.Path):
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, rel = line.split(None, 1)
        out.append((digest, rel.strip()))
    return out


def test_manifest_verifies():
    entries = manifest_entries(MANIFEST)
    assert len(entries) >= 31
    for digest, rel in entries:
        path = ROOT / rel
        assert path.is_file(), rel
        assert sha256(path) == digest, rel
    rels = {rel for _, rel in entries}
    for name in MD_FILES + JSON_FILES:
        assert f"{PKG.relative_to(ROOT).as_posix()}/{name}" in rels, name
    assert "tests/test_ptum_q54_independent_reproduction.py" in rels


def test_manifest_excludes_itself():
    rels = {rel for _, rel in manifest_entries(MANIFEST)}
    assert f"{PKG.relative_to(ROOT).as_posix()}/Q54_SHA256_MANIFEST.txt" not in rels


def test_manifest_json_selfcheck():
    data = load("Q54_MANIFEST.json")
    assert data["n_entries"] == len(manifest_entries(MANIFEST))
    assert data["verified"]["ok"] is True and data["verified"]["mismatches"] == []


def test_provenance():
    prov = load("Q54_PROVENANCE.json")
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["mismatched_packages"] == []
    assert prov["packages_verified"] == 8
    keys = [k for k in prov["checks"] if k.endswith("_manifest")]
    assert len(keys) == 8
    assert all(prov["checks"][k]["match"] for k in keys)


def test_tex_hash_matches():
    smap = load("Q54_SOURCE_MAP.json")
    assert smap["tex_sha256"] == sha256(TEX) == load("Q54_PROVENANCE.json")["tex_sha256"]


@pytest.mark.parametrize("key", sorted(PRIOR))
def test_prior_package_manifests_verify(key):
    rel, man = PRIOR[key]
    entries = manifest_entries(ROOT / rel / man)
    assert entries, key
    for digest, path in entries:
        assert sha256(ROOT / path) == digest, path


def test_q53_package_untouched():
    inv = load("Q54_INVARIANTS.json")
    assert inv["q53_package_modified"] is False
    assert inv["q53_verdict_updated"] is False
    for digest, path in manifest_entries(Q53 / "Q53_SHA256_MANIFEST.txt"):
        assert sha256(ROOT / path) == digest, path


# ---------------------------------------------------------------------------
# 3. kaynak haritasi ve vertex envanteri
# ---------------------------------------------------------------------------
def test_source_map():
    smap = load("Q54_SOURCE_MAP.json")
    assert smap["n_entries"] == 16
    assert smap["all_tokens_ok"] is True and smap["missing_tokens"] == []
    assert smap["absence_all_zero"] is True
    assert all(a["count"] == 0 for a in smap["absence_scan"])
    pats = {a.get("phrase", a.get("pattern", "")) for a in smap["absence_scan"]}
    assert {"operator mixing", "evanescent", "NDR", "Fierz"} <= pats
    assert smap["decisive_anchor"]["line"] == 2345


def test_vertex_inventory():
    v = load("Q54_VERTEX_INVENTORY.json")
    assert v["n_vertices"] == 4
    assert all(v["checks"].values()), v["checks"]
    ids = [x["id"] for x in v["vertices"]]
    assert ids == ["V1", "V2", "V3", "V4"]
    insertion = [x for x in v["vertices"] if x["is_insertion"]]
    assert len(insertion) == 2
    assert all(x["external"].get("psi") == 1 for x in insertion)
    assert all(x["external"].get("higgs") == 1 for x in insertion)
    assert [x["dirac_matrix"] for x in insertion] == ["P_R", "P_L"]


def test_vertex_hc_is_elementwise_conjugate():
    v = load("Q54_VERTEX_INVENTORY.json")
    assert "C_d^*" in v["vertices"][1]["flavour_matrix"]
    assert "TRANSPOZ DEGIL" in v["conventions"]["hc_note"]


# ---------------------------------------------------------------------------
# 4. fermiyon hatti ve kiralite desenleri
# ---------------------------------------------------------------------------
def test_fermion_lines_enumeration():
    f = load("Q54_FERMION_LINES.json")
    assert f["n_fermion_legs"] == 8
    assert f["q_matchings"] == 3 and f["d_matchings"] == 3
    assert f["n_candidates"] == 9
    assert f["n_single_loop"] == 6 and f["n_rejected"] == 3
    assert len(f["valid"]) == 6 and len(f["rejected"]) == 3
    assert f["n_orientations"] == 2
    assert f["sign"]["fermion_loop_sign"] == -1
    assert f["sign"]["symmetry_factor"] == 1
    assert all(r.get("reason") for r in f["rejected"])


def test_fermion_lines_independent_count():
    """3 eslesme x 2 farkli eslesme = 6 tek dongu (bagimsiz sayim)."""
    perms = list(itertools.permutations(range(4)))
    matchings = set()
    for p in perms:
        pairs = frozenset(frozenset((i, p[i])) for i in range(4))
        if len(pairs) == 2:
            matchings.add(pairs)
    assert len(matchings) == 3
    valid = [(a, b) for a in matchings for b in matchings if a != b]
    assert len(valid) == 6


def test_chirality_patterns():
    c = load("Q54_CHIRALITY_PATTERNS.json")
    assert c["n_patterns"] == 16 and len(c["patterns"]) == 16
    assert c["n_a1_compatible"] == 6 and len(c["a1_sequences"]) == 6
    assert c["n_alternating"] == 2 and c["alternating_sequences"] == SINGLE_LOOP
    assert c["alternating_subset_of_a1"] is True
    assert "2^4" in c["completeness"]["count"]
    assert "C(4,2)" in c["completeness"]["a1_count"]


def test_chirality_a1_selection_rule():
    c = load("Q54_CHIRALITY_PATTERNS.json")
    for row in c["patterns"]:
        two_each = row["sequence"].count("D") == 2 and row["sequence"].count("C") == 2
        assert row["a1_compatible"] == two_each, row["sequence"]
    assert sorted(c["a1_sequences"]) == sorted(
        s for s in ("".join(p) for p in itertools.product("DC", repeat=4))
        if s.count("D") == 2)


def test_chirality_independent_route():
    """Bagimsiz sayim: 4 x 3 / 2 = 6 (iki D bacagi ayirt edilemez) -> C(4,2) = 6."""
    a1 = {"DDCC", "DCDC", "CDDC", "DCCD", "CDCD", "CCDD"}
    labelled = set()
    for insertion_leg in range(4):
        for second_d in range(4):
            if second_d == insertion_leg:
                continue
            legs = ["C"] * 4
            legs[insertion_leg] = "D"
            legs[second_d] = "D"
            labelled.add("".join(legs))
    assert labelled == a1
    assert 4 * 3 // 2 == len(a1) == 6


# ---------------------------------------------------------------------------
# 5. bagimsiz Dirac dogrulamasi
# ---------------------------------------------------------------------------
def test_independent_dirac_identities():
    k = slash(K_A)
    assert _mm(PR, PR) == PR
    assert _mm(_mm(PR, k), PR) == _zero()
    assert _mm(_mm(PL, k), PL) == _zero()
    assert _mm(_mm(PR, k), PL) == _mm(k, PL)
    assert _mm(PL, PR) == _zero()
    assert abs(_tr(PR) - 2) < 1e-12 and abs(_tr(PL) - 2) < 1e-12


def test_independent_trace_of_two_slashes():
    k = K_A
    val = _tr(_mm(slash(k), slash(k)))
    assert abs(val - 4 * k2(k)) < 1e-9
    assert abs(val - (-112)) < 1e-9


@pytest.mark.parametrize("sequence", [r for r in
                                      ["CCCC", "DCCC", "CDCC", "DDCC", "CCDC", "DCDC", "CDDC",
                                       "DDDC", "CCCD", "DCCD", "CDCD", "DDCD", "CCDD", "DCDD",
                                       "CDDD", "DDDD"]])
def test_four_vertex_trace_reproduces(sequence):
    data = load("Q54_DIRAC_TRACES.json")
    row = next(r for r in data["rows"] if r["sequence"] == sequence)
    a, b, c = frac(row["a_k4"]), frac(row["b_k2"]), frac(row["c_const"])
    for k in (K_A, K_B):
        ks = k2(k)
        expected = a * ks ** 2 + b * ks + c
        got = ring_trace(sequence, k, M_Q, M_D)
        assert abs(got - expected) < 1e-8, (sequence, k, got, expected)


@pytest.mark.parametrize("sequence", SINGLE_LOOP)
def test_alternating_patterns_give_2k4(sequence):
    data = load("Q54_DIRAC_TRACES.json")
    row = next(r for r in data["rows"] if r["sequence"] == sequence)
    assert frac(row["a_k4"]) == 2
    assert row["log_divergent"] is True
    assert row["uv_degree"] == 0
    assert frac(row["b_k2"]) == 0 and frac(row["c_const"]) == 0


def test_only_alternating_patterns_diverge():
    data = load("Q54_DIRAC_TRACES.json")
    assert data["n_rows"] == 16
    assert data["n_log_divergent"] == 2 and data["n_uv_finite"] == 14
    assert data["n_a1_compatible"] == 6 and data["n_a1_finite"] == 4
    divergent = [r["sequence"] for r in data["rows"] if r["log_divergent"]]
    assert sorted(divergent) == sorted(SINGLE_LOOP)
    assert data["non_a1_divergent"] == []
    assert sorted(data["a1_and_divergent_sequences"]) == sorted(SINGLE_LOOP)


def test_three_engines_agree():
    data = load("Q54_DIRAC_TRACES.json")
    assert data["n_engines"] == 3 and data["all_engines_agree"] is True
    assert data["all_polynomial_forms_ok"] is True
    for row in data["rows"]:
        assert row["engines_agree"] is True
        assert len(set(row["engines"].values())) == 1
        assert row["polynomial_form_ok"] is True


def test_trace_reality_and_mass_independence():
    data = load("Q54_DIRAC_TRACES.json")
    assert data["mass_independence_holds"] is True
    assert len(data["mass_independence"]) == 5
    assert data["masses"]["m_Q"] != data["masses"]["m_d"]
    for row in data["mass_independence"]:
        assert row["differs_from_massless"] is False
        assert row["equals_2k4"] is True


def test_independent_mass_independence():
    for m_q, m_d in ((0.0, 0.0), (1.0, 2.0), (1.5, 1.25), (7 / 3, 1 / 5)):
        for seq in SINGLE_LOOP:
            assert abs(ring_trace(seq, K_A, m_q, m_d) - 1568) < 1e-8, (seq, m_q, m_d)


# ---------------------------------------------------------------------------
# 6. SU(2), renk ve flavour kontraksiyonlari (bagimsiz)
# ---------------------------------------------------------------------------
EPS_DN = {(0, 0): 0, (1, 1): 0, (0, 1): 1, (1, 0): -1}
EPS_UP = {(0, 0): 0, (1, 1): 0, (0, 1): -1, (1, 0): 1}


def su2_sum(kind):
    """kind: 'DC' (eps_{ab}eps^{ag}), 'DD', 'CC' toplami."""
    out = {}
    for b in (0, 1):
        for c in (0, 1):
            total = 0
            for a in (0, 1):
                if kind == "DC":
                    total += EPS_DN[(a, b)] * EPS_UP[(a, c)]
                elif kind == "DD":
                    total += EPS_DN[(a, b)] * EPS_DN[(a, c)]
                else:
                    total += EPS_UP[(a, b)] * EPS_UP[(a, c)]
            out[(b, c)] = total
    return out


def test_eps_contractions_independent():
    assert su2_sum("DC") == {(b, c): (-1 if b == c else 0) for b in (0, 1) for c in (0, 1)}
    assert su2_sum("DD") == {(b, c): (1 if b == c else 0) for b in (0, 1) for c in (0, 1)}
    assert su2_sum("CC") == {(b, c): (1 if b == c else 0) for b in (0, 1) for c in (0, 1)}


def test_su2_json_classification():
    ic = load("Q54_INDEX_CONTRACTIONS.json")
    su2 = ic["su2"]
    assert sorted(su2["gives_HdagH_squared_sequences"]) == sorted(INDEX_OK)
    assert su2["n_gives_HdagH_squared"] == 4
    assert su2["does_not_give_HdagH_squared_count"] == 12
    assert su2["all_pairings_as_expected"] is True
    assert su2["alternating_gives_HdagH_squared"] is True
    assert su2["alternating_subset_of_index_ok"] is True
    assert su2["factor_per_alternating_diagram"] == 1


def test_su2_index_ok_rule_independent():
    """Her Q kenari (0,1) ve (2,3) D-C cifti ise indeks yapisi dogrudur."""
    for row in load("Q54_INDEX_CONTRACTIONS.json")["su2"]["rows"]:
        seq = row["sequence"]
        every_edge_mixed = all(
            {seq[i], seq[j]} == {"D", "C"} for i, j in ((0, 1), (2, 3))
        )
        assert row["structure_is_HdagH_squared"] == every_edge_mixed, seq
        assert row["matches_expected_pairing"] is True, seq


def test_colour_factor():
    colour = load("Q54_INDEX_CONTRACTIONS.json")["colour"]
    assert colour["factor"] == 3
    assert colour["is_wick_contraction_count"] is False
    delta = {(a, b): (1 if a == b else 0) for a in range(3) for b in range(3)}
    assert sum(delta.values()) == 3


def _rand_matrices():
    m1 = [[2, -1, 0], [0, 3, 1], [1, 0, -2]]
    m2 = [[1, 0, 2], [-1, 2, 0], [0, 1, 1]]
    m3 = [[0, 1, -1], [2, 0, 1], [1, 2, 0]]
    m4 = [[3, 0, 1], [0, -1, 2], [2, 1, 0]]
    return m1, m2, m3, m4


def _matmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _matT(a):
    return [[a[j][i] for j in range(3)] for i in range(3)]


def _trace(a):
    return sum(a[i][i] for i in range(3))


def test_flavour_rule_independent():
    m1, m2, m3, m4 = _rand_matrices()
    # acik indis toplami: i1=i2, i3=i4, j2=j3, j4=j1
    brute = sum(m1[i1][j1] * m2[i2][j2] * m3[i3][j3] * m4[i4][j4]
                for i1 in range(3) for i2 in range(3) for i3 in range(3) for i4 in range(3)
                for j1 in range(3) for j2 in range(3) for j3 in range(3) for j4 in range(3)
                if i1 == i2 and i3 == i4 and j2 == j3 and j4 == j1)
    closed = _trace(_matmul(_matmul(m1, _matT(m4)), _matmul(m3, _matT(m2))))
    assert brute == closed


def test_flavour_json_rule():
    ic = load("Q54_INDEX_CONTRACTIONS.json")
    assert ic["flavour_rule"]["rule"] == "tr[M1 M4^T M3 M2^T]"
    assert ic["flavour_rule"]["all_verify"] is True
    assert ic["flavour_rule"]["n_verifications"] == 48
    assert ic["target_form"] == "tr[C_d Y_d^dag Y_d Y_d^dag]"
    assert ic["conjugate_value"] == "46+20i"
    assert ic["target_value"] == "46-20i"


def test_flavour_re_and_hc():
    ic = load("Q54_INDEX_CONTRACTIONS.json")
    assert "eleman-eleman" in ic["h_c_relation"]["statement"]
    assert "2 Re" in ic["h_c_relation"]["consequence"]
    assert "KOMUTATIF VARSAYILMADI" in ic["trace_reality"]["non_commuting"]


# ---------------------------------------------------------------------------
# 7. kombininatorik ve operator normalizasyonu
# ---------------------------------------------------------------------------
def test_combinatorics_counts():
    c = load("Q54_COMBINATORICS.json")
    assert len(c["per_diagram"]) == 24
    assert c["n_alternating_arrangements"] == 8
    d = c["decomposition"]
    assert d["product"] == 24
    assert (d["dirac_a"] * d["colour"] * d["su2_index_contraction"]
            * d["hc_conjugate_pair"] * d["operator_normalization"]) == 24
    assert d["after_operator_normalization"] == 12
    assert 24 // d["operator_normalization"] == 12


def test_operator_normalization_functional_derivative():
    c = load("Q54_COMBINATORICS.json")
    norm = c["operator_normalization"]
    assert norm["verified"] is True and norm["factor"] == 2
    assert len(norm["rows"]) == 16
    assert all(row["equals_2T"] is True for row in norm["rows"])
    assert {row["T_tensor"] for row in norm["rows"]} <= {"0", "1", "2"}


def test_assembly_matches_12_re():
    a = load("Q54_COMBINATORICS.json")["assembly"]
    assert frac(a["tensor_coefficient"]) == 1104
    assert frac(a["operator_coefficient_sample0"]) == 552
    assert frac(a["expected_if_12Re"]) == 552
    assert a["matches_12Re"] is True
    assert a["flavour_target_sample0"] == "46-20i"
    assert 1104 == 24 * 46 and 552 == 12 * 46
    assert 1104 // 2 == 552


def test_tensor_is_proportional_to_operator():
    t = load("Q54_INDEX_CONTRACTIONS.json")["tensor_check"]
    assert t["is_proportional_to_operator"] is True
    assert len(t["unique_ratios"]) == 1
    assert frac(t["unique_ratios"][0]) == 1104


# ---------------------------------------------------------------------------
# 8. dongu integralleri, UV/IR ve dim-reg
# ---------------------------------------------------------------------------
def test_loop_integral_conventions():
    li = load("Q54_LOOP_INTEGRALS.json")
    assert len(li["conventions"]) == 2
    a, b = li["conventions"]
    assert a["d"] == "4-2 eps" and a["I4_pole"] == "1/(16 pi^2 eps)"
    assert a["final_coefficient"] == "12/(16 pi^2 eps Lambda)"
    assert b["d"] == "4-eps" and b["I4_pole"] == "2/(16 pi^2 eps)"
    assert b["final_coefficient"] == "24/(16 pi^2 eps Lambda)"
    assert 2 * frac("12") == frac("24")   # ayni fizik, farkli eps tanimi


def test_loop_integral_pole_source():
    li = load("Q54_LOOP_INTEGRALS.json")
    rows = li["feynman"]["rows"]
    assert len(rows) == 3
    poles = [r["pole_d4m2eps"] for r in rows]
    assert poles[0] == "1/eps" and poles[1] == "0" and poles[2] == "0"
    assert rows[1]["pole_d4meps"] == "0" and rows[2]["pole_d4meps"] == "0"
    assert li["feynman"]["param_norm_is_one"] is True
    assert "YALNIZCA (k^2)^2" in li["feynman"]["conclusion"]


def test_loop_integral_uv_ir():
    uv = load("Q54_LOOP_INTEGRALS.json")["uv_ir"]
    assert uv["uv_pole_independent_of_masses"] is True
    assert "SIFIR" in uv["massless_limit"]
    assert "YOKLUGU anlami" in uv["scaleless_warning"]
    assert "kutbun" in load("Q54_LOOP_INTEGRALS.json")["pole_only"]


def test_feynman_parametrization_numeric():
    """6 * int_0^1 x(1-x) dx = 1 (bagimsiz sayisal kontrol)."""
    n = 20000
    total = sum((i / n) * (1 - i / n) for i in range(n)) / n
    assert abs(6 * total - 1.0) < 1e-3


# ---------------------------------------------------------------------------
# 9. karsiterim, Z ve gamma
# ---------------------------------------------------------------------------
def test_counterterm_sign_chain():
    c = load("Q54_COUNTERTERM_ADM.json")
    assert len(c["sign_chain"]) == 5
    assert c["sign_chain"][2]["count"] == "-1"
    assert c["counterterm"]["field_content_matches_A1"] is True
    assert c["counterterm"]["no_derivative"] is True
    assert c["counterterm"]["required_delta_L"].startswith("+(1/Lambda)")
    assert c["amplitude_pole"].startswith("M|pole = -(1/Lambda)")


def test_z_and_gamma_conventions():
    c = load("Q54_COUNTERTERM_ADM.json")
    conv = {x["id"]: x for x in c["conventions"]}
    assert set(conv) == {"C-a", "C-b"}
    assert all(x["consistent_with_amplitude_sign"] is True for x in conv.values())
    assert conv["C-a"]["gamma_rule"].startswith("gamma = -2 Delta")
    assert conv["C-b"]["gamma_rule"].startswith("gamma = +2 Delta")
    assert "TUTARSIZDIR" in c["gamma_sign_consistency_rule"]
    ad = c["anomalous_dimension"]
    assert ad["magnitude"] == 24 and ad["relation_to_pole"] == "|gamma| = 2 x (kutup katsayisi) = 2 x 12"
    assert ad["value_C_a"].startswith("+24/")
    assert ad["value_C_b"].startswith("-24/")
    assert ad["is_ptum_anomalous_dimension"] is False


def test_uncomputed_is_not_zero():
    c = load("Q54_COUNTERTERM_ADM.json")
    assert c["Z_matrix"]["numeric_value"] is None
    assert c["anomalous_dimension"]["numeric_value"] is None
    assert c["beta_function"]["derived"] is False
    assert c["Z_matrix"]["field_renormalization"].startswith("hesaplanmadi")
    assert c["Z_matrix"]["diagonal_entries"] == "hesaplanmadi"
    for key in ("field_renormalization", "mass_renormalization", "threshold_matching"):
        assert "hesaplanmadi" in c["separation_of_contributions"][key]


def test_gamma_magnitude_relation_independent():
    z = 12
    gamma_a = 2 * z
    gamma_b = -2 * z
    assert abs(gamma_a) == abs(gamma_b) == 24
    assert gamma_a == 24 and gamma_b == -24


# ---------------------------------------------------------------------------
# 10. Q53 karsilastirmasi (bulgular kaydedildi, sessiz duzeltme yok)
# ---------------------------------------------------------------------------
def test_comparison_rows():
    cmp = load("Q54_COMPARISON.json")
    assert cmp["n_rows"] == 16 and len(cmp["rows"]) == 16
    assert cmp["n_agree"] == 12 and cmp["n_disagree"] == 2 and cmp["n_not_comparable"] == 2
    for row in cmp["rows"]:
        assert "quantity" in row and "agree" in row
    agree = [r for r in cmp["rows"] if r["agree"] is True]
    assert len(agree) == 12


def test_comparison_findings():
    cmp = load("Q54_COMPARISON.json")
    ids = [f["id"] for f in cmp["unresolved_findings"]]
    assert ids == ["D1", "D2"]
    d1 = next(f for f in cmp["unresolved_findings"] if f["id"] == "D1")
    assert "tutarsiz" in d1["statement"]
    assert "BUYUKLUK 24 dogrulandi" in d1["statement"]
    assert "sessizce duzeltilmedi" in d1["statement"]
    assert "h.c." in next(f for f in cmp["unresolved_findings"] if f["id"] == "D2")["statement"]
    assert "sessizce duzeltilmedi" in cmp["no_silent_fix"]
    assert sorted(cmp["mismatched_quantities"]) == ["SU(2) faktoru", "gamma^(0) isareti"]


def test_comparison_q53_verdicts_unchanged():
    cmp = load("Q54_COMPARISON.json")
    assert cmp["q53_main_verdicts"]["canonical"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    assert cmp["q53_main_verdicts"]["benchmark"] == "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO"
    assert cmp["q53_main_verdicts"]["physics_completion_pct"] == 0.0
    q53_main = json.loads((Q53 / "Q53_MAIN.json").read_text(encoding="utf-8"))
    assert q53_main["sections"]["canonical_verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"


# ---------------------------------------------------------------------------
# 11. kanonik / benchmark ayrimi
# ---------------------------------------------------------------------------
def test_canonical_inputs():
    ci = load("Q54_CANONICAL_INPUTS.json")
    assert ci["n_inputs"] == 16 and len(ci["items"]) == 16
    assert ci["status_counts"] == {"NOT_SPECIFIED": 12, "PARTIALLY_SPECIFIED": 3,
                                   "SPECIFIED": 1}
    assert ci["n_fully_specified"] == 1 and ci["fully_specified_ids"] == ["KC01"]
    partial = [i["id"] for i in ci["items"] if i["status"] == "PARTIALLY_SPECIFIED"]
    assert partial == ["KC04", "KC11", "KC16"]
    for item in ci["items"]:
        assert item["status"] in {"SPECIFIED", "PARTIALLY_SPECIFIED", "NOT_SPECIFIED"}
        assert item["item"]


def test_canonical_decision():
    c = load("Q54_CANONICAL_DECISION.json")
    assert c["verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    assert c["verdict"] in CANONICAL_LABELS
    assert c["n_inputs"] == 16 and c["n_fully_specified"] == 1
    assert c["structural_bound"]["does_not_change_verdict"] is True
    assert len(c["structural_observations"]) == 6
    assert len(c["why"]) >= 5


def test_benchmark_decision():
    b = load("Q54_BENCHMARK_DECISION.json")
    assert b["verdict"] == "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO"
    assert b["verdict"] in BENCHMARK_LABELS
    assert b["n_assumptions"] == 10
    assert b["counts"]["in_canonical_source"] == {"yes": 2, "partial": 3, "no": 5}
    assert b["n_in_canonical_source"] == 2 and b["n_not_in_canonical_source"] == 5
    assert b["benchmark_is_not_canonical"] is True
    assert b["may_be_reported_as_ptum_result"] is False
    assert b["counts"]["numeric_coefficients_for_ptum"] == 0
    assert b["result"]["coefficient"] == 12
    for row in b["assumptions"]:
        for key in ("id", "assumption", "in_canonical_source", "why_needed",
                    "effect_on_result", "would_change_if"):
            assert key in row, (row["id"], key)


def test_benchmark_label_not_in_canonical_files():
    canon = (PKG / "Q54_CANONICAL_DECISION.json").read_text(encoding="utf-8")
    assert "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO" not in canon
    bench = (PKG / "Q54_BENCHMARK_DECISION.json").read_text(encoding="utf-8")
    assert "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS" not in bench


def test_benchmark_is_not_ptum_result():
    main = load("Q54_MAIN.json")
    assert main["numeric_coefficients_for_ptum"] == 0
    assert main["benchmark_is_ptum_result"] is False
    assert main["sections"]["physics_completion_pct"] == 0.0


# ---------------------------------------------------------------------------
# 12. kontroller, degismezler, iddialar, olgunluk
# ---------------------------------------------------------------------------
def test_numeric_identities():
    n = load("Q54_NUMERIC_IDENTITIES.json")
    assert n["n_checks"] == 35 and len(n["checks"]) == 35
    assert n["all_passed"] is True and n["failing"] == []
    assert all(c["ok"] for c in n["checks"])
    ids = [c["id"] for c in n["checks"]]
    assert ids[0] == "N0" and len(set(ids)) == 35
    assert "N16b" in ids


def test_invariants():
    i = load("Q54_INVARIANTS.json")
    assert i["q47_verdict_changed"] is False
    assert i["q48_verdict_updated"] is False and i["q49_verdict_updated"] is False
    assert i["q50_verdict_updated"] is False and i["q501_verdict_updated"] is False
    assert i["q51_verdict_updated"] is False and i["q52_verdict_updated"] is False
    assert i["q53_verdict_updated"] is False
    assert i["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert i["stage_5"] == "CLOSED" and i["p01"] == "NOT STARTED"
    assert i["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert i["numeric_assignments_for_ptum"] == 0
    assert i["merge_performed"] is False
    assert i["benchmark_values_are_ptum_values"] is False
    assert all(v["assigned"] is False for v in i["numeric_assignment_audit"].values())


def test_claim_ledger():
    ledger = load("Q54_CLAIM_LEDGER.json")
    assert ledger["n_claims"] == 34 and ledger["ids_unique"] is True
    ids = [c["id"] for c in ledger["claims"]]
    assert ids[0] == "Q54-L01" and ids[-1] == "Q54-L34"
    assert len(set(ids)) == 34
    assert set(ledger["labels"]) <= {"EP", "MP"}
    for claim in ledger["claims"]:
        assert claim["label"] in {"EP", "MP"}
        assert claim["evidence"]


def test_completion():
    c = load("Q54_COMPLETION.json")
    assert abs(c["weight_sum"] - 1.0) < 1e-9
    assert abs(sum(r["weight"] for r in c["components"]) - 1.0) < 1e-9
    assert c["physics_completion_canonical_pct"] == 0.0
    assert 0.0 < c["engineering_maturity_pct"] < 100.0
    zeros = [r for r in c["components"] if r["score"] == 0.0]
    assert len(zeros) == 2
    assert any("KANONIK" in r["component"] for r in zeros)
    assert any("iki-ilmek" in r["component"] for r in zeros)
    weighted = sum(r["weight"] * r["score"] for r in c["components"])
    assert abs(c["engineering_maturity_pct"] - round(100 * weighted, 1)) < 1e-9
    assert "YAPILMADIGINI" in c["warning"]


def test_main_json():
    m = load("Q54_MAIN.json")
    s = m["sections"]
    assert s["canonical_verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    assert s["benchmark_verdict"] == "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO"
    assert s["n_chiarity_patterns"] == 16
    assert s["n_log_divergent"] == 2 and s["n_uv_finite"] == 14
    assert s["n_a1_compatible"] == 6
    assert s["pole_coefficient"] == 12
    assert s["|gamma|"] == 24
    assert frac(s["operator_coefficient_sample0"]) == 552
    assert s["n_checks"] == 35 and s["checks_passed"] is True
    assert s["n_unresolved_findings"] == 2
    assert s["physics_completion_pct"] == 0.0
    assert m["read_only_prior_packages"] is True
    assert m["q53_package_modified"] is False
    assert m["next_question"].startswith("Q55-")


def test_decomposition_consistency():
    m = load("Q54_MAIN.json")["sections"]["decomposition"]
    d = load("Q54_BENCHMARK_DECISION.json")["result"]["decomposition"]
    assert m == d
    assert m["product"] == 24 and m["after_operator_normalization"] == 12
    assert m["su2_index_contraction"] == 1 and m["hc_conjugate_pair"] == 2
