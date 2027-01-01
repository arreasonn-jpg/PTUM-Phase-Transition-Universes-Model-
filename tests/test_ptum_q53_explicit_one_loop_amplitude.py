#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q53 bir-ilmek genlik paketi icin salt-okunur testler.

Bu dosya HICBIR dosyayi yazmaz, modulu CALISTIRMAZ ve onceki paketlere dokunmaz.
Dirac izlerini BAGIMSIZ bir temsille (Dirac tabani + karmasik aritmetik) yeniden
hesaplayarak paket JSON'larindaki katsayilari dogrular.

KAPSAM UYARISI: bu testler PTUM katsayisi, Z/gamma/beta degeri veya fiziksel
gerceklesme KANITLAMAZ; yalnizca hesabin ve etiket ayrimlarinin tutarliligini denetler.
"""

from __future__ import annotations

import cmath
import hashlib
import json
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.20_q53_explicit_one_loop_amplitude"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q53_one_loop.py"
MANIFEST = PKG / "Q53_SHA256_MANIFEST.txt"

PRIOR = {
    "q47": ("validation/v2.7.13_q47_cf_provenance", "Q47_SHA256_MANIFEST.txt"),
    "q48": ("validation/v2.7.14_q48_osm_renormalized_definition", "Q48_SHA256_MANIFEST.txt"),
    "q49": ("validation/v2.7.15_q49_one_loop_operator_renormalization", "Q49_SHA256_MANIFEST.txt"),
    "q50": ("validation/v2.7.16_q50_psi_dim5_bosonic_basis", "Q50_SHA256_MANIFEST.txt"),
    "q501": ("validation/v2.7.17_q501_gauge_invariant_basis_correction", "Q50_1_SHA256_MANIFEST.txt"),
    "q51": ("validation/v2.7.18_q51_combined_dim5_basis_prerequisites", "Q51_SHA256_MANIFEST.txt"),
    "q52": ("validation/v2.7.19_q52_cross_sector_mixing_feasibility", "Q52_SHA256_MANIFEST.txt"),
}

SCHEMA = "ptum.q53/v1.0"
CANONICAL_LABELS = {
    "CANONICAL_ONE_LOOP_COMPUTED_NONZERO", "CANONICAL_ONE_LOOP_COMPUTED_ZERO",
    "CANONICAL_TOPOLOGY_POSSIBLE_BUT_UNCOMPUTED", "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS",
}
BENCHMARK_LABELS = {"CONDITIONAL_BENCHMARK_COMPUTED_NONZERO",
                    "CONDITIONAL_BENCHMARK_COMPUTED_ZERO"}

JSON_FILES = [
    "Q53_PROVENANCE.json", "Q53_SOURCE_MAP.json", "Q53_OPERATOR_AUDIT.json",
    "Q53_DIRAC_ALGEBRA.json", "Q53_LOOP_INTEGRALS.json", "Q53_TOPOLOGY_ENUMERATION.json",
    "Q53_DIAGRAM_CHANNELS.json", "Q53_AMPLITUDE_AND_POLE.json",
    "Q53_COUNTERTERM_AND_ADM.json", "Q53_CANONICAL_DECISION.json",
    "Q53_BENCHMARK_DECISION.json", "Q53_EOM_MATCHING_VEV.json",
    "Q53_NUMERIC_IDENTITIES.json", "Q53_INVARIANTS.json", "Q53_CLAIM_LEDGER.json",
    "Q53_COMPLETION.json", "Q53_MAIN.json",
]

MD_FILES = [
    "RAPOR.md", "FD_A1_OPERATOR_SOURCE_AUDIT.md", "ONE_LOOP_DIAGRAMS.md",
    "AMPLITUDE_AND_UV_POLE.md", "DIMENSIONAL_REGULARIZATION.md",
    "COUNTERTERM_AND_ANOMALOUS_DIMENSION.md", "CANONICAL_VS_BENCHMARK.md",
    "EOM_MATCHING_AND_VEV.md", "MISSING_INPUTS.md", "PROVENANCE_AND_INVARIANTS_Q53.md",
]

FINAL_HEADINGS = [
    "## Tamamlananlar", "## Kalanlar", "## Bilimsel karar",
    "## Mühendislik/nümerik olgunluk (%)", "## Fiziksel tamamlanma (%)",
    "## Q54 için önerilen araştırma sorusu",
]


# ---- bagimsiz Dirac motoru (Dirac tabani, karmasik aritmetik) -----------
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


def gamma_dirac():
    """Dirac tabani: g0 = diag(I,-I), gi = [[0,si],[-si,0]], g5 = [[0,I],[I,0]]."""
    s = {
        1: [[0, 1], [1, 0]],
        2: [[0, -1j], [1j, 0]],
        3: [[1, 0], [0, -1]],
    }
    g = {}
    g["0"] = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]]
    for idx in (1, 2, 3):
        m = s[idx]
        g[str(idx)] = [[0, 0, m[0][0], m[0][1]],
                       [0, 0, m[1][0], m[1][1]],
                       [-m[0][0], -m[0][1], 0, 0],
                       [-m[1][0], -m[1][1], 0, 0]]
    g["5"] = [[0, 0, 1, 0], [0, 0, 0, 1], [1, 0, 0, 0], [0, 1, 0, 0]]
    return {k: [[complex(x) for x in row] for row in v] for k, v in g.items()}


GD = gamma_dirac()
PR = _mscale(_madd(_eye(), GD["5"]), 0.5)
PL = _mscale(_madd(_eye(), _mscale(GD["5"], -1.0)), 0.5)


def _slash(k):
    out = _zero()
    for idx, comp in zip("0123", k):
        if comp:
            out = _madd(out, _mscale(GD[idx], comp))
    return out


def _trace_ring(proj, k, mass):
    total = _eye()
    for ch in proj:
        p = PR if ch == "R" else PL
        total = _mm(total, _mm(p, _madd(_slash(k), _mscale(_eye(), mass))))
    return _tr(total)


def _k_sq(k):
    return k[0] ** 2 - k[1] ** 2 - k[2] ** 2 - k[3] ** 2


K1 = (0.7, 0.3, -0.2, 0.5)
K2 = (1.9, 0.4, 1.1, -0.6)


# ---- 1. paket butunlugu -------------------------------------------------
def test_package_exists():
    assert PKG.is_dir() and (PKG / "code").is_dir()


@pytest.mark.parametrize("name", JSON_FILES)
def test_json_schema(name: str):
    path = PKG / name
    assert path.is_file(), name
    assert json.loads(path.read_text(encoding="utf-8"))["schema"] == SCHEMA


@pytest.mark.parametrize("name", MD_FILES)
def test_md_exists(name: str):
    path = PKG / name
    assert path.is_file(), name
    assert len(path.read_text(encoding="utf-8")) > 900, name


def test_module_is_ascii_only():
    src = MODULE.read_text(encoding="utf-8")
    assert [c for c in src if ord(c) > 127] == []
    compile(src, str(MODULE), "exec")


# ---- 2. manifest ve provenans ------------------------------------------
def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest_entries(path):
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        d, rel = ln.split(None, 1)
        out.append((d, rel.strip()))
    return out


def test_manifest_verifies():
    entries = manifest_entries(MANIFEST)
    assert len(entries) >= 28
    for digest, rel in entries:
        path = ROOT / rel
        assert path.is_file(), rel
        assert sha256(path) == digest, rel
    rels = {rel for _, rel in entries}
    assert "tests/test_ptum_q53_explicit_one_loop_amplitude.py" in rels
    for name in MD_FILES + JSON_FILES:
        assert f"validation/v2.7.20_q53_explicit_one_loop_amplitude/{name}" in rels


def test_manifest_excludes_itself():
    rels = {rel for _, rel in manifest_entries(MANIFEST)}
    assert "validation/v2.7.20_q53_explicit_one_loop_amplitude/Q53_SHA256_MANIFEST.txt" not in rels


def test_provenance_passes():
    prov = json.loads((PKG / "Q53_PROVENANCE.json").read_text(encoding="utf-8"))
    assert prov["verdict"] == "TAM DOGRULANDI"
    assert prov["failing_checks"] == []
    assert prov["head_q52"] == "602d04d" and prov["head_q51"] == "af1b918"
    manifests = [k for k in prov["checks"] if k.endswith("_manifest")]
    assert len(manifests) == 7
    assert all(prov["checks"][k]["match"] for k in manifests)


def test_tex_hash_matches():
    smap = json.loads((PKG / "Q53_SOURCE_MAP.json").read_text(encoding="utf-8"))
    assert smap["tex_sha256"] == sha256(TEX)


@pytest.mark.parametrize("key", sorted(PRIOR))
def test_prior_package_manifests_verify(key: str):
    rel, man = PRIOR[key]
    entries = manifest_entries(ROOT / rel / man)
    assert entries, key
    for digest, path in entries:
        assert sha256(ROOT / path) == digest, path


# ---- 3. kaynak haritasi -------------------------------------------------
def test_source_map():
    smap = json.loads((PKG / "Q53_SOURCE_MAP.json").read_text(encoding="utf-8"))
    assert smap["n_entries"] == 23
    assert smap["all_tokens_ok"] is True and smap["missing_tokens"] == []
    assert smap["absence_all_zero"] is True
    assert all(a["count"] == 0 for a in smap["absence_scan"])
    pats = {a["pattern"] for a in smap["absence_scan"]}
    assert {"operator mixing", "evanescent", "NDR"} <= pats
    assert smap["decisive_anchor"]["line"] == 2345


def test_canonical_dimension_anchor_text():
    smap = json.loads((PKG / "Q53_SOURCE_MAP.json").read_text(encoding="utf-8"))
    entry = next(e for e in smap["entries"] if e["kind"] == "canonical_dimension_table")
    assert entry["span"][0] <= 2345 <= entry["span"][1]
    assert "[U_Y]" in entry["text"] and "[C_f]" in entry["text"]


# ---- 4. operator denetimi ----------------------------------------------
def test_operator_audit():
    a = json.loads((PKG / "Q53_OPERATOR_AUDIT.json").read_text(encoding="utf-8"))
    assert a["F_d"]["is_in_canonical_lagrangian"] is True
    assert a["A1"]["is_in_canonical_lagrangian"] is False
    assert a["F_d"]["dimension_structure"] == 5 and a["A1"]["dimension_structure"] == 5
    assert a["F_d"]["dimension_lagrangian_term"] == 4 == a["A1"]["dimension_lagrangian_term"]
    assert a["dimension_check"]["equal_structure_dimension"] is True
    assert a["gauge_check"]["both_singlets"] is True
    assert a["F_d"]["vertex_matrix_direct"] == "P_R"
    assert a["F_d"]["vertex_matrix_hc"] == "P_L"
    assert a["F_d"]["flavour"]["shape_stated"] is False
    assert a["F_d"]["flavour"]["conditional"] is True


def test_operator_chirality_no_pseudoscalar():
    a = json.loads((PKG / "Q53_OPERATOR_AUDIT.json").read_text(encoding="utf-8"))
    assert "P_R" in a["chirality_check"]["F_d"]
    assert a["chirality_check"]["chirality_mismatch"] is True
    assert "pseudoskalar" in a["F_d"]["chirality"]


# ---- 5. bagimsiz Dirac dogrulamasi -------------------------------------
def test_independent_dirac_identities():
    k = _slash(K1)
    assert _mm(PR, PR) == PR
    assert _mm(PL, PR) == _zero()
    assert _mm(_mm(PR, k), PR) == _zero()          # P_R k_slash P_R = 0
    assert _mm(_mm(PR, k), PL) == _mm(k, PL)       # P_R k_slash P_L = k_slash P_L
    assert abs(_tr(PR) - 2) < 1e-12


def _frac(value):
    if isinstance(value, str):
        num, den = value.split("/")
        return float(num) / float(den)
    return float(value)


@pytest.mark.parametrize("pattern", ["RR", "LL", "RL", "LR"])
def test_two_vertex_traces_reproduce(pattern):
    ch = json.loads((PKG / "Q53_DIAGRAM_CHANNELS.json").read_text(encoding="utf-8"))
    row = next(r for r in ch["dim3_channel"]["rows"] if r["projections"] == pattern)
    a = _frac(row["k2_coefficient"])
    c = _frac(row["mass_product_coefficient"])
    m = 1.7
    for k in (K1, K2):
        assert abs(_trace_ring(pattern, k, m) - (a * _k_sq(k) + c * m * m)) < 1e-9


@pytest.mark.parametrize("pattern", ["RRRL", "LLRR", "LRLR", "RLRL", "RRLL", "LRRL", "RLLR", "LLLL"])
def test_four_vertex_traces_reproduce(pattern):
    ch = json.loads((PKG / "Q53_DIAGRAM_CHANNELS.json").read_text(encoding="utf-8"))
    row = next(r for r in ch["a1_channel"]["rows"] if r["projections"] == pattern)
    a = _frac(row["a_k4"])
    b = _frac(row["b_m2k2"])
    c = _frac(row["c_m4"])
    m = 0.9
    for k in (K1, K2):
        ks = _k_sq(k)
        pred = a * ks ** 2 + b * m * m * ks + c * m ** 4
        assert abs(_trace_ring(pattern, k, m) - pred) < 1e-9


def test_alternating_patterns_are_the_only_log_divergent():
    ch = json.loads((PKG / "Q53_DIAGRAM_CHANNELS.json").read_text(encoding="utf-8"))
    rows = [r for r in ch["a1_channel"]["rows"] if r["a1_field_content"]]
    diverging = [r["projections"] for r in rows if r["uv_pole_nonzero"]]
    assert set(diverging) == {"LRLR", "RLRL"}
    for r in rows:
        alternating = all(r["projections"][i] != r["projections"][i + 1] for i in range(3)) \
            and r["projections"][0] != r["projections"][3]
        assert r["uv_pole_nonzero"] == alternating, r["projections"]
        assert _frac(r["a_k4"]) == (2 if alternating else 0)


def test_dirac_algebra_json():
    d = json.loads((PKG / "Q53_DIRAC_ALGEBRA.json").read_text(encoding="utf-8"))
    assert d["all_ok"] is True and d["n_checks"] == 13
    assert d["checks"]["PR_slash_PR_is_zero"] is True
    assert d["checks"]["P_L_times_P_R_zero"] is True


# ---- 6. topoloji ve kanallar -------------------------------------------
def test_topology_enumeration():
    t = json.loads((PKG / "Q53_TOPOLOGY_ENUMERATION.json").read_text(encoding="utf-8"))
    assert t["n_survivors"] == 1
    s = t["survivors"][0]
    assert s["n_yukawa"] == 3 and s["loops"] == 1 and s["propagators"] == 4
    assert s["external"] == {"psi": 1, "higgs": 4, "fermion": 0, "gauge": 0}
    assert t["n_exclusions"] >= 2
    assert all(e["reason"] for e in t["exclusions"])


def test_channels_counts():
    ch = json.loads((PKG / "Q53_DIAGRAM_CHANNELS.json").read_text(encoding="utf-8"))
    a1 = ch["a1_channel"]
    assert a1["n_a1_compatible"] == 6
    assert a1["n_a1_pole_nonzero"] == 2
    assert a1["all_lorentz_ok"] is True
    assert ch["dim3_channel"]["n_nonzero_pole"] == 4
    assert a1["n_pole_pairs"] == 1 and a1["n_conjugate_pairs"] == 3


def test_channel_rows_have_required_fields():
    ch = json.loads((PKG / "Q53_DIAGRAM_CHANNELS.json").read_text(encoding="utf-8"))
    for r in ch["a1_channel"]["rows"]:
        for key in ("projections", "external_higgs", "a1_field_content", "a_k4", "b_m2k2",
                    "c_m4", "uv_pole_nonzero", "flavour_trace", "lorentz_ok", "null_ok"):
            assert key in r, (r["id"], key)


# ---- 7. genlik ve kutup ------------------------------------------------
def test_amplitude():
    a = json.loads((PKG / "Q53_AMPLITUDE_AND_POLE.json").read_text(encoding="utf-8"))
    assert a["n_divergent"] == 2 and a["n_uv_finite"] == 4
    assert a["n_a1_compatible"] == 6
    assert a["loop_order"] == 1 and a["n_propagators"] == 4 and a["n_vertices"] == 4
    assert a["pole_formula"]["numeric_coefficient_of_pole"] == 12
    assert a["pole_formula"]["is_numeric_coefficient_for_ptum"] is False
    assert a["group_factors"]["colour"]["value"] == 3
    assert a["group_factors"]["su2"]["value"] == 2
    assert a["dimension_analysis"]["external_dimension"] == 5
    assert a["dimension_analysis"]["amplitude_dimension"] == -1
    assert "2 Re" in a["divergent_pair"]["combined"]
    assert a["cp_conditions"]["coefficient_reality"].startswith("kutup")


def test_amplitude_uv_ir_separation():
    a = json.loads((PKG / "Q53_AMPLITUDE_AND_POLE.json").read_text(encoding="utf-8"))
    sep = a["uv_ir_separation"]
    assert "SIFIR" in sep["massless_limit"]
    assert sep["uv_pole_after_separation"].startswith("12/")


def test_loop_integrals():
    li = json.loads((PKG / "Q53_LOOP_INTEGRALS.json").read_text(encoding="utf-8"))
    i4 = li["identities"]["I4_k4_over_4prop"]
    assert _frac(i4["pole_total"]) == 1
    assert i4["mass_independent"] is True
    assert _frac(i4["mass_dependent_pole_part"]) == 0
    assert _frac(li["identities"]["I2_over_2prop"]["pole_total"]) == 1
    assert _frac(li["identities"]["I2k_over_2prop"]["pole_total"]) == -2
    assert "OKUNMAZ" in li["scaleless_statement"]["interpretation"]


# ---- 8. karsiterim / Z / gamma -----------------------------------------
def test_counterterm():
    c = json.loads((PKG / "Q53_COUNTERTERM_AND_ADM.json").read_text(encoding="utf-8"))
    assert c["counterterm"]["field_content_matches_A1"] is True
    assert c["counterterm"]["no_derivative_structure"] is True
    z = c["Z_matrix"]["one_loop_entry"]["dimensionless_multiplier"]
    g = c["anomalous_dimension"]["one_loop"]["dimensionless_multiplier"]
    assert z == 12 and g == -24 and g == -2 * z
    assert c["Z_matrix"]["no_numeric_value"] is True
    assert c["anomalous_dimension"]["numeric_value"] is None
    assert c["anomalous_dimension"]["is_ptum_anomalous_dimension"] is False
    assert "HESAPLANMADI" in c["Z_matrix"]["diagonal_entries"]


# ---- 9. kanonik / benchmark ayrimi -------------------------------------
def test_canonical_decision():
    c = json.loads((PKG / "Q53_CANONICAL_DECISION.json").read_text(encoding="utf-8"))
    assert c["verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    assert c["verdict"] in CANONICAL_LABELS
    assert c["n_inputs"] == 16
    assert c["n_fully_specified"] == 1
    assert c["status_counts"] == {"NOT_SPECIFIED": 12, "PARTIALLY_SPECIFIED": 3, "SPECIFIED": 1}
    assert len(c["structural_observations_that_are_canonical"]) == 5
    assert c["structural_bound"]["does_not_change_verdict"] is True
    assert len(c["why"]) >= 5


def test_benchmark_decision():
    b = json.loads((PKG / "Q53_BENCHMARK_DECISION.json").read_text(encoding="utf-8"))
    assert b["verdict"] == "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO"
    assert b["verdict"] in BENCHMARK_LABELS
    assert b["n_assumptions"] == 10
    assert b["n_not_in_canonical_source"] == 5
    assert b["n_in_canonical_source"] == 2
    assert b["benchmark_is_not_canonical"] is True
    assert b["may_be_reported_as_ptum_result"] is False
    assert b["counts"]["numeric_coefficients_for_ptum"] == 0
    for row in b["assumptions"]:
        for key in ("id", "assumption", "in_canonical_source", "why_needed",
                    "effect_on_result", "would_change_if"):
            assert key in row, (row["id"], key)


def test_benchmark_label_never_in_canonical_files():
    canon = (PKG / "Q53_CANONICAL_DECISION.json").read_text(encoding="utf-8")
    assert "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO" not in canon
    inv = (PKG / "Q53_INVARIANTS.json").read_text(encoding="utf-8")
    assert "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO" in inv  # ayri alanda, kanonik karar degil
    assert json.loads(inv)["canonical_verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"


# ---- 10. EOM / vev / matching -----------------------------------------
def test_eom_matching_vev():
    e = json.loads((PKG / "Q53_EOM_MATCHING_VEV.json").read_text(encoding="utf-8"))
    assert e["n_objects"] == 5
    assert e["n_uv_mixing"] == 1
    assert e["vev_used_as_uv_proof"] is False
    assert e["eom_used_as_adm"] is False
    ids = [o["id"] for o in e["objects"]]
    assert ids == ["E1", "E2", "E3", "E4", "E5"]
    assert next(o for o in e["objects"] if o["id"] == "E1")["is_uv_mixing"] is True


# ---- 11. kontroller, degismezler, iddialar, olgunluk -------------------
def test_numeric_identities():
    n = json.loads((PKG / "Q53_NUMERIC_IDENTITIES.json").read_text(encoding="utf-8"))
    assert n["n_checks"] == 29
    assert n["all_passed"] is True and n["failing"] == []
    ids = [c["id"] for c in n["checks"]]
    assert ids == [f"N{i}" for i in range(29)]
    assert all(c["ok"] for c in n["checks"])


def test_invariants():
    i = json.loads((PKG / "Q53_INVARIANTS.json").read_text(encoding="utf-8"))
    assert i["q47_verdict_changed"] is False
    assert i["q48_verdict_updated"] is False and i["q49_verdict_updated"] is False
    assert i["q50_verdict_updated"] is False and i["q501_verdict_updated"] is False
    assert i["q51_verdict_updated"] is False and i["q52_verdict_updated"] is False
    assert i["gate_status"] == {"Gate 5": "NOT MET", "Gate 6": "NOT MET",
                                "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
    assert i["stage_5"] == "CLOSED" and i["p01"] == "NOT STARTED"
    assert i["pr_state_declared"] == {"#36": "OPEN", "#37": "DRAFT"}
    assert i["numeric_assignments_for_ptum"] == 0
    assert i["benchmark_values_are_ptum_values"] is False
    assert all(v["assigned"] is False for v in i["numeric_assignment_audit"].values())


def test_claim_ledger():
    l = json.loads((PKG / "Q53_CLAIM_LEDGER.json").read_text(encoding="utf-8"))
    assert l["n_claims"] == 34 and l["ids_unique"] is True
    ids = [c["id"] for c in l["claims"]]
    assert ids[0] == "Q53-L01" and ids[-1] == "Q53-L34"
    assert len(set(ids)) == 34
    assert set(l["benchmark_claims_marked"]) == {"Q53-L24", "Q53-L25"}
    for c in l["claims"]:
        assert c["label"] in {"EP", "MP"}
        assert c["evidence"]


def test_completion():
    c = json.loads((PKG / "Q53_COMPLETION.json").read_text(encoding="utf-8"))
    assert abs(c["weight_sum"] - 1.0) < 1e-9
    assert abs(sum(r["weight"] for r in c["components"]) - 1.0) < 1e-9
    assert c["physics_completion_canonical_pct"] == 0.0
    assert 0.0 < c["engineering_maturity_pct"] < 100.0
    zeros = [r for r in c["components"] if r["score"] == 0.0]
    assert len(zeros) == 2
    assert any("KANONIK" in r["component"] for r in zeros)
    assert "HESAPLANMADIGINI" in c["warning"]


def test_main_json():
    m = json.loads((PKG / "Q53_MAIN.json").read_text(encoding="utf-8"))
    s = m["sections"]
    assert s["canonical_verdict"] == "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS"
    assert s["benchmark_verdict"] == "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO"
    assert s["log_divergent_diagrams"] == 2 and s["uv_finite_diagrams"] == 4
    assert s["pole_local_factor"] == 12
    assert s["physics_completion_pct"] == 0.0
    assert m["numeric_coefficients_for_ptum"] == 0
    assert m["benchmark_is_ptum_result"] is False
    assert m["read_only_prior_packages"] is True
    assert s["checks_passed"] is True


def test_uncomputed_is_not_zero():
    c = json.loads((PKG / "Q53_COUNTERTERM_AND_ADM.json").read_text(encoding="utf-8"))
    assert c["anomalous_dimension"]["numeric_value"] is None
    assert c["Z_matrix"]["no_numeric_value"] is True
    b = json.loads((PKG / "Q53_BENCHMARK_DECISION.json").read_text(encoding="utf-8"))
    assert b["counts"]["numeric_coefficients_for_ptum"] == 0
    assert b["benchmark_is_not_canonical"] is True


# ---- 12. MD icerik -----------------------------------------------------
def test_rapor_headings_and_order():
    text = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    idx = [text.index(h) for h in FINAL_HEADINGS]
    assert idx == sorted(idx)
    assert text.rstrip().endswith("?")


@pytest.mark.parametrize("name", MD_FILES)
def test_md_mentions_scope_guard(name: str):
    text = (PKG / name).read_text(encoding="utf-8")
    assert ("benchmark" in text.lower() or "BENCHMARK" in text)


def test_rapor_states_both_verdicts():
    text = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    assert "NOT_COMPUTABLE_FROM_CANONICAL_INPUTS" in text
    assert "CONDITIONAL_BENCHMARK_COMPUTED_NONZERO" in text
    assert "%0.0" in text


def test_no_md_claims_ptum_coefficient():
    for name in MD_FILES:
        text = " ".join((PKG / name).read_text(encoding="utf-8").split())
        assert ("PTUM katsay" in text or "PTUM katsayisi" in text
                or "PTUM katsay\u0131s\u0131" in text or "PTUM'un katsay" in text
                or "PTUM de\u011fildir" in text)
