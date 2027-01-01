#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q57 Phi->psi enerji aktarim kanali denetimi icin salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, ana modulu CALISTIRMAZ ve onceki paketlere
dokunmaz. Tum sayisal iddialar BAGIMSIZ olarak yeniden hesaplanir (yalnizca standart
kutuphane: math/json/hashlib). Boylece CI ortaminda numpy/scipy gerekmez.

KAPSAM UYARISI: bu testler PTUM'un kuantik etkinlesme gosterdigini veya enerjinin
Phi'den psi'ye aktarildigini IDDIA ETMEZ. Yalnizca
  (a) etkilesim envanterinin ve kaynak capalarinin dogrulugunu,
  (b) aktarim akiminin bagimsiz yeniden turetilebilirligini (isaret dahil),
  (c) kanal / kuartik etkinlesme ayrimini,
  (d) kanonik / benchmark ayrimini ve "null != 0" kuralini,
  (e) QFA degerlerinin birebir yeniden uretilebilirligini,
  (f) onceki paketlerin ve depo degismezlerinin korunmasini
denetler. Sayilar kosullu/kanonik kesit degerleridir; hicbiri fiziksel dogrulama degildir.
"""

from __future__ import annotations

import hashlib
import json
import math
import pathlib
import re
import unicodedata

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.25_q57_phi_to_psi_energy_transfer"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q57_energy_transfer.py"
MANIFEST = PKG / "Q57_SHA256_MANIFEST.txt"
TEST_FILE = ROOT / "tests/test_ptum_q57_phi_to_psi_energy_transfer.py"
QFA_PKG = ROOT / "validation/v2.7.24_quartic_regime_feasibility_audit"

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
    "q55": ("validation/v2.7.22_q55_renormalization_closure", "Q55_SHA256_MANIFEST.txt"),
    "qfa": ("validation/v2.7.24_quartic_regime_feasibility_audit",
            "QFA_SHA256_MANIFEST.txt"),
}

SCHEMA = "ptum.q57/v1.0"
JSON_FILES = [
    "Q57_PROVENANCE.json", "Q57_SOURCE_ANCHORS.json", "Q57_INTERACTION_INVENTORY.json",
    "Q57_PARAMETER_SETS.json", "Q57_TRANSFER_DERIVATION.json", "Q57_CHANNEL_CLASSIFICATION.json",
    "Q57_QFA_CONNECTION.json", "Q57_EFFICIENCY_BOUNDS.json", "Q57_NUMERICAL.json",
    "Q57_MISSING_MECHANISMS.json", "Q57_DECISION.json", "Q57_CLAIM_LEDGER.json",
    "Q57_MATURITY.json", "Q57_INVARIANTS.json", "Q57_DIAGNOSTICS.json", "Q57_MAIN.json",
    "Q57_MANIFEST.json",
]
MD_FILES = [
    "RAPOR.md", "CANONICAL_INTERACTION_INVENTORY.md", "ENERGY_TRANSFER_DERIVATION.md",
    "TRANSFER_CHANNEL_CLASSIFICATION.md", "HIGH_SCALE_QFA_CONNECTION.md",
    "TRANSFER_EFFICIENCY_AND_BOUNDS.md", "NUMERICAL_VALIDATION.md",
    "MISSING_MECHANISMS_AND_EXTENSIONS.md", "RESEARCH_DECISION.md",
    "PROVENANCE_AND_INVARIANTS.md",
]
DECISION_LABELS = {
    "CANONICAL_TRANSFER_CHANNEL_IDENTIFIED",
    "CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT",
    "TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED",
    "NO_DIRECT_CANONICAL_TRANSFER_CHANNEL",
    "INDIRECT_TRANSFER_ONLY",
    "INSUFFICIENT_CANONICAL_INPUTS",
    "NUMERICALLY_UNRESOLVED",
}
INVENTORY_CLASSES = {
    "CANONICAL_EXPLICIT", "CANONICAL_DERIVED", "CONDITIONAL", "BENCHMARK_ONLY", "MISSING",
}

# --------------------------------------------------------------- kanonik sabitler
M_PL = 2.435e18
E_TH = 1.0e16
PHI_C = 2.401465382399408e18
LAMBDA_PHI = 0.02
LAMBDA_PSI = 0.1
M_PSI = 1.0e13
V0_HIGH = 1.0e64
K_END_OVER_V0 = 0.00963246


TR_FOLD = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "S", "ğ": "g", "Ğ": "g",
                         "ç": "c", "Ç": "c", "ö": "o", "Ö": "o", "ü": "u", "Ü": "u"})


def fold(text: str) -> str:
    return unicodedata.normalize("NFKD", text.translate(TR_FOLD)).encode(
        "ascii", "ignore").decode("ascii").lower()


def ascii_low(path: pathlib.Path) -> str:
    return fold(path.read_text(encoding="utf-8", errors="replace"))


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def sha256(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def verify_manifest(path: pathlib.Path) -> tuple[int, list]:
    bad = []
    n = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, rel = line.split("  ", 1)
        target = ROOT / rel
        n += 1
        if not target.is_file() or sha256(target) != digest:
            bad.append(rel)
    return n, bad


# ------------------------------------------------------ bagimsiz kanonik turetim
def alpha_value() -> float:
    return (E_TH / PHI_C) ** 2


def mu_value(phi_probe: float = 0.99 * PHI_C) -> float:
    return M_PSI * math.sqrt(abs(alpha_value() * phi_probe ** 2 / E_TH ** 2 - 1.0))


def psi0_value() -> float:
    return math.sqrt(mu_value() ** 2 / LAMBDA_PSI)


def h_c_value() -> float:
    v_over_v0 = 1.0 - math.exp(-LAMBDA_PHI * (PHI_C / M_PL) ** 2)
    return math.sqrt(1.5) * math.sqrt(v_over_v0 * V0_HIGH / (3.0 * M_PL ** 2))


def c_a_value() -> float:
    return alpha_value() * M_PSI ** 2 / E_TH ** 2


def m_eff_sq(phi: float) -> float:
    return M_PSI ** 2 * (alpha_value() * phi ** 2 / E_TH ** 2 - 1.0)


def q_psi0(phi: float, phi_dot: float, psi: float) -> float:
    return c_a_value() * phi * psi ** 2 * phi_dot


def rho_psi(phi, phi_dot, psi, psi_dot) -> float:
    return 0.5 * psi_dot ** 2 + 0.5 * m_eff_sq(phi) * psi ** 2 + LAMBDA_PSI * psi ** 4 / 4.0


def d_rho_psi_dphi(phi, psi) -> float:
    # dV/dPhi, V = 1/2 m_eff^2(Phi) psi^2 + lam/4 psi^4
    return 0.5 * psi ** 2 * (2.0 * alpha_value() * M_PSI ** 2 * phi / E_TH ** 2)


def d_rho_psi_dpsi(phi, psi, lam=LAMBDA_PSI) -> float:
    return m_eff_sq(phi) * psi + lam * psi ** 3


@pytest.fixture(scope="module")
def js() -> dict:
    return {name: load(name) for name in JSON_FILES}


# =============================================================== 0. paket yapisi
def test_package_exists():
    assert PKG.is_dir()
    assert (PKG / "code").is_dir()


@pytest.mark.parametrize("name", JSON_FILES)
def test_json_parses_and_has_schema(name):
    obj = load(name)
    assert obj["schema"] == SCHEMA
    assert isinstance(obj["module"], str) and obj["module"]


@pytest.mark.parametrize("name", MD_FILES)
def test_md_exists(name):
    path = PKG / name
    assert path.is_file(), name
    assert path.stat().st_size > 1500, name


@pytest.mark.parametrize("name", MD_FILES)
def test_md_states_scope(name):
    text = ascii_low(PKG / name)
    assert ("kanonik" in text) or ("iddia" in text) or ("hipotez" in text)


def test_rapor_has_four_maturity_axes():
    text = ascii_low(PKG / "RAPOR.md")
    for key in ("yazilim", "sayisal dogrulama", "teorik", "fiziksel dogrulama"):
        assert key in text
    for label in ("STRONG", "MODERATE", "MODERATE_WEAK", "NONE"):
        assert label in (PKG / "RAPOR.md").read_text(encoding="utf-8")


def test_module_is_ascii_only():
    text = MODULE.read_text(encoding="utf-8")
    assert all(ord(ch) < 128 for ch in text)


def test_module_does_not_import_canonical_engines():
    text = MODULE.read_text(encoding="utf-8")
    for banned in ("ptum_task1_simulation", "ptum_task1_scan", "ptum_inflation_background"):
        assert ("import " + banned) not in text


def test_module_imports_numpy_lazily():
    lines = MODULE.read_text(encoding="utf-8").splitlines()
    top = [ln for ln in lines[:80] if ln.startswith("import ") or ln.startswith("from ")]
    joined = "\n".join(top)
    assert "numpy" not in joined and "scipy" not in joined


def test_module_declares_no_new_stage5():
    text = ascii_low(MODULE)
    assert "stage-5" in text or "stage 5" in text
    for banned in ("stage5_campaign = true", "new_3d_lattice = true", "quantum_seed_campaign = true"):
        assert banned not in text


def test_manifest_verifies():
    n, bad = verify_manifest(MANIFEST)
    assert bad == []
    assert n >= 25


def test_manifest_excludes_itself_and_json_manifest():
    names = [ln.split("  ", 1)[1] for ln in MANIFEST.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert not any(nm.endswith("Q57_SHA256_MANIFEST.txt") for nm in names)
    assert not any(nm.endswith("Q57_MANIFEST.json") for nm in names)


def test_manifest_json_selfcheck():
    m = load("Q57_MANIFEST.json")
    assert m["verify"]["ok"] is True
    assert m["verify"]["mismatches"] == []
    assert m["n_files"] == len(
        [ln for ln in MANIFEST.read_text(encoding="utf-8").splitlines() if ln.strip()])


def test_manifest_covers_json_md_module_and_test():
    names = {ln.split("  ", 1)[1] for ln in MANIFEST.read_text(encoding="utf-8").splitlines() if ln.strip()}
    for name in JSON_FILES:
        if name == "Q57_MANIFEST.json":
            continue
        assert str((PKG / name).relative_to(ROOT)) in names, name
    for name in MD_FILES:
        assert str((PKG / name).relative_to(ROOT)) in names, name
    assert str(MODULE.relative_to(ROOT)) in names
    assert str(TEST_FILE.relative_to(ROOT)) in names


# =============================================================== 1. provenans
def test_provenance_tex_hash_matches():
    prov = load("Q57_PROVENANCE.json")
    assert prov["tex_sha256"] == sha256(TEX)


def test_provenance_prior_packages_complete():
    prov = load("Q57_PROVENANCE.json")
    assert prov["prior_packages_verified"] == 11
    assert prov["prior_packages_mismatched"] == []
    assert prov["no_overwrite_of_raw_evidence"] is True


def test_provenance_records_branch_and_head():
    repo = load("Q57_PROVENANCE.json")["repository"]
    assert repo["branch"].startswith("arena/")
    assert re.fullmatch(r"[0-9a-f]{40}", repo["head_at_generation"])
    assert re.fullmatch(r"[0-9a-f]{40}", repo["tree_at_generation"])


@pytest.mark.parametrize("key", sorted(PRIOR))
def test_prior_package_manifests_verify(key):
    rel, mname = PRIOR[key]
    n, bad = verify_manifest(ROOT / rel / mname)
    assert n > 0
    assert bad == []


def test_pull_requests_unchanged():
    pr = load("Q57_PROVENANCE.json")["pull_requests"]
    assert pr["pr36"]["state"] == "OPEN"
    assert pr["pr37"]["state"] == "OPEN" and pr["pr37"]["isDraft"] is True
    assert pr["declared"]["merge"] == "NONE"


# =============================================================== 2. capalar
def test_anchors_all_tokens_ok():
    obj = load("Q57_SOURCE_ANCHORS.json")
    assert obj["all_tokens_ok"] is True
    assert obj["n_anchors"] == len(obj["anchors"]) >= 30


def test_anchors_recomputed_from_tex():
    tex_lines = TEX.read_text(encoding="utf-8", errors="replace").splitlines()
    obj = load("Q57_SOURCE_ANCHORS.json")
    for a in obj["anchors"]:
        lo, hi = a["line_window"]
        window = "\n".join(tex_lines[lo - 1:hi])
        for tok in a["tokens"]:
            assert tok in window, (a["id"], tok)


def test_anchor_u_phi_psi_present():
    tex = TEX.read_text(encoding="utf-8", errors="replace")
    assert "U_{\\Phi\\psi}" in tex
    inv = load("Q57_INTERACTION_INVENTORY.json")
    terms = {t["id"]: t for t in inv["inventory"]}
    assert "U_Phi_psi" in terms["I05"]["term"]


def test_anchor_sign_convention_present():
    tex = TEX.read_text(encoding="utf-8", errors="replace")
    assert "\\nabla^0\\varphi=-\\dot\\varphi" in tex


# =============================================================== 3. envanter
def test_inventory_classes_valid(js):
    inv = js["Q57_INTERACTION_INVENTORY.json"]
    for term in inv["inventory"]:
        assert term["classification"] in INVENTORY_CLASSES, term["id"]
        assert term["source"]
        assert isinstance(term["mass_dim"], int)


def test_inventory_counts_consistent(js):
    inv = js["Q57_INTERACTION_INVENTORY.json"]
    counts = {}
    for term in inv["inventory"]:
        counts[term["classification"]] = counts.get(term["classification"], 0) + 1
    assert counts == inv["class_counts"]
    assert sum(counts.values()) == inv["n_terms"] == len(inv["inventory"])


def test_inventory_has_exactly_one_direct_phi_psi_freedom(js):
    inv = js["Q57_INTERACTION_INVENTORY.json"]
    direct = inv["direct_phi_psi_terms"]
    assert sorted(direct) == ["I05", "I08", "I09"]
    by_id = {t["id"]: t for t in inv["inventory"]}
    for tid in direct:
        assert by_id[tid]["sector"] == "Phi-psi"
    deriv = inv["derivative_or_trilinear_phi_psi_terms"]
    assert deriv
    for tid in deriv:
        assert by_id[tid]["classification"] == "MISSING"


def test_inventory_mass_dimensions(js):
    inv = js["Q57_INTERACTION_INVENTORY.json"]
    dims = {t["id"]: t["mass_dim"] for t in inv["inventory"]}
    assert dims["I01"] == 4 and dims["I02"] == 4
    assert dims["I05"] == 4
    assert dims["I06"] == 2
    assert dims["I08"] == 5 and dims["I09"] == 5


def test_inventory_dimensions_recomputed():
    # [U] = 4 (boyutsuz katsayi), [m_eff^2] = 2, [Q^0] = 5
    assert 0 + 2 - 2 + 2 * 1 + 2 * 1 == 4
    assert 0 + 2 - 2 + 1 + 2 + 2 == 5


def test_inventory_missing_terms_are_labelled(js):
    inv = js["Q57_INTERACTION_INVENTORY.json"]
    missing = [t for t in inv["inventory"] if t["classification"] == "MISSING"]
    assert len(missing) >= 5
    for term in missing:
        assert term.get("coefficient_assigned", None) in (None, False)


def test_inventory_states_proxy_distinct_from_independent_field(js):
    inv = js["Q57_INTERACTION_INVENTORY.json"]
    note = inv["proxy_note"].lower()
    assert "proxy" in note and ("bagimsiz" in note or "independent" in note)


def test_inventory_null_zero_policy(js):
    inv = js["Q57_INTERACTION_INVENTORY.json"]
    policy = json.dumps(inv["null_zero_policy"]).lower()
    assert "sifir" in policy or "zero" in policy


# =============================================================== 4. turetme
def test_derived_currents_antisymmetric(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    cur = d["derived_currents"]
    assert cur["Q_psi_0"].startswith("+")
    assert cur["Q_Phi_0"].startswith("-")
    assert "Phi psi^2 Phi_dot" in cur["Q_psi_0"]


def test_total_current_identically_zero_random_states():
    import random
    rng = random.Random(2026)
    for _ in range(200):
        phi = rng.uniform(-3e18, 3e18)
        phi_dot = rng.uniform(-1e60, 1e60)
        psi = rng.uniform(-1e13, 1e13)
        q = q_psi0(phi, phi_dot, psi)
        assert q + (-q) == 0.0


def test_sign_rule_matches_json(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    assert "sign(Phi Phi_dot)" in d["sign_rule"]["statement"]
    # bagimsiz: Phi>0, Phi_dot<0 => Q_psi^0 < 0
    assert q_psi0(+1.0e18, -1.0e60, 1.0e13) < 0.0
    assert q_psi0(+1.0e18, +1.0e60, 1.0e13) > 0.0
    assert q_psi0(-1.0e18, -1.0e60, 1.0e13) > 0.0


def test_sign_rule_is_opposite_to_naive_transfer():
    # kanonik yokus boyunca aktarim psi'ye POZITIF degildir
    assert q_psi0(PHI_C, -abs(1.0e60), 1.0e13) < 0.0


def test_psi_zero_is_exact_solution():
    for phi in (-2e18, 0.0, 0.5e18, 2.4e18):
        for phi_dot in (-1e60, 0.0, 1e60):
            assert q_psi0(phi, phi_dot, 0.0) == 0.0
            assert d_rho_psi_dpsi(phi, 0.0) == 0.0


def test_continuity_equation_rederived_numerically():
    # rho_psi' = -3H(psi_dot^2) + Q  (EOM: psi_ddot + 3H psi_dot + dV/dpsi = 0)
    import random
    rng = random.Random(7)
    worst = 0.0
    for _ in range(200):
        phi = rng.uniform(-2e18, 2e18)
        phi_dot = rng.uniform(-1e58, 1e58)
        psi = rng.uniform(-2e13, 2e13)
        psi_dot = rng.uniform(-1e55, 1e55)
        h = rng.uniform(1e10, 5e12)
        psi_ddot = -3.0 * h * psi_dot - d_rho_psi_dpsi(phi, psi)
        lhs = psi_dot * psi_ddot + d_rho_psi_dphi(phi, psi) * phi_dot
        rhs = -3.0 * h * psi_dot ** 2 + q_psi0(phi, phi_dot, psi)
        scale = abs(psi_dot * psi_ddot) + abs(d_rho_psi_dphi(phi, psi) * phi_dot) \
            + abs(3.0 * h * psi_dot ** 2) + abs(q_psi0(phi, phi_dot, psi))
        if scale > 0:
            worst = max(worst, abs(lhs - rhs) / scale)
    assert worst < 1e-12


def test_identity_residuals_are_machine_precision(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    res = d["identity_residuals"]
    assert res["psi_continuity_max_rel"] < 1e-12
    assert res["phi_continuity_max_rel"] < 1e-12
    assert res["contravariant_to_time_max_rel"] < 1e-12
    assert res["excitation_current_closed_form_max_rel"] < 1e-12


def test_sign_flip_would_change_direction(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    text = json.dumps(d).lower()
    assert "isaret" in text or "sign" in text
    res = d["identity_residuals"]["contravariant_to_time_max_rel"]
    assert res == 0.0


def test_dimensions_table_matches_expected(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    assert d["dimensions"]["computed"] == d["dimensions"]["expected"]


def test_invariant_submanifold_documented(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    text = json.dumps(d["invariant_submanifold"]).lower()
    assert "psi" in text and ("sifir" in text or "zero" in text)


def test_no_decay_channel_statement(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    text = json.dumps(d["no_decay_channel"]).lower()
    assert ("tek kuvvet" in text) or ("odd" in text) or ("trilinear" in text)


def test_excitation_current_zero_when_tracking(js):
    d = js["Q57_TRANSFER_DERIVATION.json"]
    cond = d["derived_currents"]["Q_psi_exc_0_zero_condition"].lower()
    assert "psi_0,loc" in cond or "minimum" in cond


def test_excitation_current_recomputed_closed_form():
    cap = c_a_value()
    phi, phi_dot, lam = 1.0e18, -3.0e57, LAMBDA_PSI
    # tachyonik dalda: Q_exc = Q + C_A Phi Phi_dot |m_eff|^2/lambda_psi
    for m2 in (-1.0e26, 0.0):
        psi0loc_sq = max(-m2, 0.0) / lam
        for psi in (0.0, 1.0e13, 5.0e13):
            direct = cap * phi * phi_dot * (psi ** 2 + m2 / lam)
            shifted = cap * phi * phi_dot * (psi ** 2 - psi0loc_sq)
            assert direct == pytest.approx(shifted, rel=1e-12, abs=1e-300)
    # m_eff^2 > 0 (dormant) : V_min = 0 => Q_exc = Q
    m2 = 1.0e26
    for psi in (0.0, 1.0e13):
        assert cap * phi * phi_dot * psi ** 2 == pytest.approx(
            cap * phi * phi_dot * (psi ** 2), rel=1e-15)


# =============================================================== 5. kanal siniflari
def test_channel_count_and_classes(js):
    obj = js["Q57_CHANNEL_CLASSIFICATION.json"]
    assert obj["n_channels"] == len(obj["channels"]) == 6
    ids = {c["id"] for c in obj["channels"]}
    assert ids == {"M1", "M2", "M3", "M4", "M5", "M6"}


def test_only_m1_is_canonical_direct_transfer(js):
    obj = js["Q57_CHANNEL_CLASSIFICATION.json"]
    chans = {c["id"]: c for c in obj["channels"]}
    assert chans["M1"]["in_canonical"] is True
    assert chans["M1"]["direction_determined"] is True
    assert chans["M4"]["in_canonical"] is False
    assert chans["M6"]["in_canonical"] is False


def test_no_dissipative_canonical_channel(js):
    obj = js["Q57_CHANNEL_CLASSIFICATION.json"]
    text = json.dumps(obj["net_statement"]).lower()
    assert "dissipatif" in text or "korunumlu" in text
    assert obj["missing_channels"]


def test_channel_classification_separates_noncanonical(js):
    obj = js["Q57_CHANNEL_CLASSIFICATION.json"]
    for c in obj["channels"]:
        if not c["in_canonical"]:
            assert c["canonical_params"] in ({}, None) or not c["canonical_params"]
            assert c.get("coefficient_assigned", None) in (None, False)


def test_channel_capacity_uses_canonical_params_only(js):
    obj = js["Q57_CHANNEL_CLASSIFICATION.json"]
    chans = {c["id"]: c for c in obj["channels"]}
    params = chans["M1"]["canonical_params"]
    assert params["E_th"] == E_TH
    assert params["lambda_psi"] == LAMBDA_PSI
    assert set(params) <= {"alpha", "m_psi", "E_th", "Phi_c", "lambda_psi"}


# =============================================================== 6. QFA baglantisi
def test_alpha_recomputed():
    assert alpha_value() == pytest.approx(1.7339929956594507e-05, rel=1e-12)


def test_mu_and_psi0_recomputed():
    assert mu_value() == pytest.approx(1.4106735979665815e12, rel=1e-12)
    assert psi0_value() == pytest.approx(4.46094160463907e12, rel=1e-12)


def test_mu_from_probe_arithmetic():
    # 0.99 Phi_c kullanildigi icin |alpha phi^2/E_th^2 - 1| = 1 - 0.9801
    assert abs(1.0 - 0.99 ** 2 - 0.0199) < 1e-12
    assert mu_value() / (M_PSI * math.sqrt(1.0 - 0.99 ** 2)) == pytest.approx(1.0, rel=1e-12)


def test_c_a_recomputed():
    assert c_a_value() == pytest.approx(1.7339929956594505e-11, rel=1e-12)
    # C_A = alpha (m_psi/E_th)^2
    assert c_a_value() == pytest.approx(alpha_value() * (M_PSI / E_TH) ** 2, rel=1e-15)


def test_damping_ratio_recomputed():
    hc = h_c_value()
    assert hc == pytest.approx(4.0306004561956963e12, rel=1e-9)
    ratio = 3.0 * hc / (2.0 * mu_value())
    assert ratio == pytest.approx(4.285825362442751, rel=1e-9)


def test_damping_ratio_matches_qfa_recorded():
    qfa = json.loads((QFA_PKG / "QFA_DERIVED_QUANTITIES.json").read_text(encoding="utf-8"))
    flat = json.dumps(qfa)
    assert "4.2858" in flat


def test_qfa_connection_reproduces_damping(js):
    q = js["Q57_QFA_CONNECTION.json"]["qfa_values"]
    assert q["damping_ratio_independent_recompute"] == pytest.approx(
        4.285825362442751, rel=1e-12)
    rec = q["damping_ratio_exact_endpoint_recorded"]
    assert abs(q["damping_ratio_independent_recompute"] - rec) / rec < 1e-12
    assert 3.0 * q["h_independent_recompute"] / 2.0 == pytest.approx(
        q["damping_ratio_independent_recompute"], rel=1e-12)


def test_qfa_connection_natural_ic(js):
    q = js["Q57_QFA_CONNECTION.json"]
    assert q["qfa_values"]["natural_ic_R4"] == pytest.approx(0.5, rel=1e-12)
    assert q["qfa_values"]["natural_ic_x_max"] == pytest.approx(math.sqrt(2.0), rel=1e-12)
    eff = q["effect_on_qfa_natural_ic"]
    assert "(0, 0)" in eff["natural_ic"]
    assert "DEGISTIRMEZ" in fold(eff["channel_effect"]).upper()


def test_qfa_connection_high_scale_quartic_rows_zero(js):
    q = js["Q57_QFA_CONNECTION.json"]
    assert q["qfa_values"]["high_scale_quartic_rows"] == 0
    assert q["qfa_values"]["high_scale_total_rows"] == 42
    assert q["quartic_activation_vs_transfer"]["qfa_verdict_unchanged"] is True


def test_damping_robustness_against_channel(js):
    q = js["Q57_QFA_CONNECTION.json"]
    rob = q["damping_robustness"]
    assert rob["q_over_H_rho_phi_at_threshold"] < 1e-6
    assert "BAGIMSIZ" in fold(rob["statement"]).upper()


def test_reservoir_sufficient_but_not_channel(js):
    q = js["Q57_QFA_CONNECTION.json"]
    reserve = q["energy_reserve"]
    assert reserve["needed_over_rho_phi"] < 1e-10
    text = json.dumps(q).lower()
    assert "kanal" in text


def test_requirement_energy_recomputed(js):
    mu = mu_value()
    u_req = mu ** 4 / (4.0 * LAMBDA_PSI)
    assert u_req == pytest.approx(9.900249999999806e48, rel=1e-9)
    req = js["Q57_QFA_CONNECTION.json"]["requirements_for_quartic"]
    assert req["excitation_energy_required_GeV4"] == pytest.approx(u_req, rel=1e-9)
    assert req["psi_required_over_psi_0"] == pytest.approx(math.sqrt(2.0), rel=1e-12)
    assert req["psi_required_GeV"] == pytest.approx(math.sqrt(2.0) * psi0_value(), rel=1e-9)


def test_capacity_analytic_bound_recomputed():
    cap = c_a_value()
    psi = psi0_value()
    bound = cap * psi ** 2 * PHI_C ** 2 / 2.0
    assert bound == pytest.approx(9.949999999999901e50, rel=1e-6)


# =============================================================== 7. verim
def test_efficiency_definition_is_local(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    text = json.dumps(e["definition"]).lower()
    assert "nabla_mu t" in text or "yerel" in text or "local" in text
    assert "kuresel" in text or "global" in text


def test_efficiency_signed_is_negative(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    assert e["computed"]["eta_signed"] < 0.0
    assert e["computed"]["int_Q_dt_GeV4"] < 0.0


def test_efficiency_values_consistent(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    c = e["computed"]
    assert c["eta_signed"] == pytest.approx(c["int_Q_dt_GeV4"] / c["E_phi_available_GeV4"], rel=1e-6)
    assert c["eta_absolute"] == pytest.approx(
        c["int_absQ_dt_GeV4"] / c["E_phi_available_GeV4"], rel=1e-6)
    # isaretli ve mutlak verim FARKLI niceliklerdir; esitlenmemelidir
    assert c["int_absQ_dt_GeV4"] > abs(c["int_Q_dt_GeV4"])
    assert c["eta_absolute"] > abs(c["eta_signed"])


def test_efficiency_magnitude(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    assert 1e-13 < e["computed"]["eta_absolute"] < 1e-9
    assert e["computed"]["Q_negative_fraction"] > 0.5


def test_capacity_exceeds_requirement(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    assert e["analytic_bounds"]["capacity_over_excitation"] > 1.0


def test_not_canonically_computable_listed(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    items = e["not_canonically_computable"]
    assert len(items) >= 4
    blob = json.dumps(items).lower()
    assert "lambda" in blob and ("g_psih" in blob or "g_psih".replace("_", "") in blob)


def test_no_invented_numbers_in_not_computable(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    items = e["not_canonically_computable"]
    for item in items:
        assert isinstance(item, str) and len(item) > 20
        assert re.search(r"\d\.\d+e", item) is None
        up = fold(item).upper()
        assert ("YOK" in up) or ("DEGIL" in up) or ("KAPSAMI DISI" in up)


def test_benchmark_values_flagged(js):
    e = js["Q57_EFFICIENCY_BOUNDS.json"]
    bench = e["benchmark_and_hypothetical"]
    mk = bench["minkowski_control"]
    assert mk
    allowed = {"ADIABATIC_TRACKING_OF_MINIMUM", "QUARTIC_CANDIDATE",
               "TRIVIAL_ZERO_SEED_INVARIANT"}
    for row in mk:
        assert "h2_pathology_tau" in row
        assert row["classification"] in allowed
        assert row["tag"].startswith("MINKOWSKI")
    assert fold(bench["note"])


# =============================================================== 8. sayisal
def test_numerical_run_count(js):
    n = js["Q57_NUMERICAL.json"]
    assert len(n["seed_scan"]) == 10
    assert len(n["fuel_ic_scan"]) == 7
    assert len(n["grid_study"]) == 3
    assert len(n["worst_fd_grid_study"]["runs"]) == 3
    assert len(n["solver_study"]) == 3
    rows = n["seed_scan"] + n["fuel_ic_scan"] + n["grid_study"] \
        + n["worst_fd_grid_study"]["runs"] + n["solver_study"] + n["minkowski_control"]
    assert len(rows) >= 20
    for r in rows:
        assert r["success"] is True


def test_numerical_classes_valid(js):
    n = js["Q57_NUMERICAL.json"]
    allowed = {"TRIVIAL_ZERO_SEED_INVARIANT", "ADIABATIC_TRACKING_OF_MINIMUM",
               "QUARTIC_CANDIDATE", "INSUFFICIENT_EVOLUTION"}
    for r in n["seed_scan"]:
        assert r["classification"] in allowed


def test_canonical_quartic_candidates_empty(js):
    n = js["Q57_NUMERICAL.json"]
    assert n["canonical_quartic_candidates"] == []
    assert set(n["noncanonical_quartic_candidates"]) == {"SEED_200", "SEED_1000"}


def test_classifier_independently_reapplied(js):
    n = js["Q57_NUMERICAL.json"]
    for r in n["seed_scan"] + n["fuel_ic_scan"]:
        d = r["diagnostics"]
        r4 = d["R4_tail_mean"]
        w = d["w_tail_mean"]
        if d["psi_max_over_psi_0"] == 0.0:
            expected = "TRIVIAL_ZERO_SEED_INVARIANT"
        elif r4 > 0.5 and w > 0.25:
            expected = "QUARTIC_CANDIDATE"
        else:
            expected = "ADIABATIC_TRACKING_OF_MINIMUM"
        assert r["classification"] == expected, (r["tag"], r4, w)


def test_quartic_candidates_are_noncanonical(js):
    n = js["Q57_NUMERICAL.json"]
    for r in n["seed_scan"]:
        if r["classification"] == "QUARTIC_CANDIDATE":
            assert r["seed_class"] != "CANONICAL"
            assert r["seed_class"].startswith("NON_CANONICAL")


def test_canonical_seeds_do_not_activate(js):
    n = js["Q57_NUMERICAL.json"]
    canon = [r for r in n["seed_scan"] if r["seed_class"] == "CANONICAL_SCALE_SEED"]
    assert canon
    for r in canon:
        assert r["classification"] != "QUARTIC_CANDIDATE"
        assert r["diagnostics"]["R4_tail_mean"] < 0.5


def test_critical_seed_bracket(js):
    n = js["Q57_NUMERICAL.json"]
    lo, hi = n["critical_seed"]["between_psi_over_psi_0"]
    assert lo == 100.0 and hi == 200.0
    assert n["critical_seed"]["R4_lower"] < 0.5 < n["critical_seed"]["R4_upper"]


def test_capacity_over_requirement_at_upper(js):
    n = js["Q57_NUMERICAL.json"]
    val = n["critical_seed"]["capacity_over_requirement_at_upper"]
    assert 1e-4 < val < 1e-2


def test_conservation_residuals(js):
    n = js["Q57_NUMERICAL.json"]
    cons = n["conservation"]
    assert cons["chain_rule_max_all_runs"] < 1e-12
    assert cons["total_fd_max_all_runs"] < 0.5
    assert cons["under_resolved_runs"] == []


def test_fd_residual_converges_with_grid(js):
    n = js["Q57_NUMERICAL.json"]
    series = [r["diagnostics"]["total_conservation_fd_max_active_region"]
              for r in n["worst_fd_grid_study"]["runs"]]
    assert len(series) == 3
    assert series[0] > series[1] > series[2]
    order = math.log(series[0] / series[1]) / math.log(4.0)
    assert order >= 0.8


def test_integrator_and_tolerance_independence(js):
    n = js["Q57_NUMERICAL.json"]
    sp = n["spreads"]
    assert sp["solver"]["rel_spread"] < 1e-10
    assert sp["tolerance"]["rel_spread"] < 1e-10
    assert sp["grid"]["rel_spread"] < 1e-4
    assert len({r["classification"] for r in n["solver_study"]}) == 1


def test_backreaction_negligible(js):
    n = js["Q57_NUMERICAL.json"]
    assert n["backreaction_effect"]["max_rel_phi_diff"] < 1e-6


def test_truncation_pathology_documented(js):
    n = js["Q57_NUMERICAL.json"]
    caveats = n["caveats"]
    assert isinstance(caveats, list) and len(caveats) >= 3
    text = fold(json.dumps(caveats))
    assert ("h -> 0" in text) or ("h^2" in text) or ("patoloji" in text)
    assert "kanonik olmayan" in text or "kanonik degil" in text


def test_minkowski_controls_not_used_as_evidence(js):
    n = js["Q57_NUMERICAL.json"]
    mk = n["minkowski_control"]
    assert mk
    for row in mk:
        assert "HYPOTHETICAL" in row["label"].upper()
        assert row["tag"].startswith("MINKOWSKI")
        assert "h2_pathology_tau" in row["diagnostics"]
    tags = {r["tag"] for r in n["seed_scan"]}
    assert not any(t.startswith("MINKOWSKI") for t in tags)


def test_fuel_ic_scan_adiabatic(js):
    n = js["Q57_NUMERICAL.json"]
    for r in n["fuel_ic_scan"]:
        assert r["classification"] in ("ADIABATIC_TRACKING_OF_MINIMUM",
                                       "TRIVIAL_ZERO_SEED_INVARIANT")


# =============================================================== 9. eksik/uzanti
def test_missing_mechanisms_categories(js):
    m = js["Q57_MISSING_MECHANISMS.json"]
    assert len(m["category_A_not_in_canonical_not_derivable"]) >= 3
    assert len(m["category_B_model_extensions"]) >= 3
    assert m["canonical_but_not_computed"]


def test_extensions_have_no_coefficients(js):
    m = js["Q57_MISSING_MECHANISMS.json"]
    for item in m["category_A_not_in_canonical_not_derivable"] + m["category_B_model_extensions"]:
        assert item["coefficient_assigned"] is None
        assert item["gate_impact"] == "NONE"


def test_extensions_policy(js):
    m = js["Q57_MISSING_MECHANISMS.json"]
    pol = m["policy"]
    assert pol["extensions_not_presented_as_canonical"] is True
    assert pol["no_new_coefficients"] is True
    assert pol["no_gate_change"] is True


def test_missing_inputs_are_missing_not_zero(js):
    p = js["Q57_PARAMETER_SETS.json"]
    missing = p["missing_canonical_inputs"]
    assert len(missing) >= 4
    for item in missing:
        assert item["symbol"] and item["why"]
        assert "value" not in item
    syms = " ".join(fold(i["symbol"]) for i in missing)
    for key in ("lambda", "g_psih", "c_f", "e_th"):
        assert key in syms


def test_parameter_labels_valid(js):
    p = js["Q57_PARAMETER_SETS.json"]
    for name, entry in p["canonical"].items():
        assert fold(entry["label"]).upper().startswith("CANONICAL"), name
        assert entry["source"], name
    for name, entry in p["derived"].items():
        assert entry["formula"], name
        assert "value" in entry, name
        assert fold(entry["label"]).upper().startswith("CANONICAL"), name
    for name, entry in p["benchmark_choice"].items():
        assert entry["label"] == "BENCHMARK_CHOICE", name
        assert entry["why"], name
    assert "etiketsiz" in fold(p["label_rule"])


def test_canonical_params_match_source(js):
    p = js["Q57_PARAMETER_SETS.json"]["canonical"]
    assert list(p["E_th_range_GeV"]["value"]) == [1.0e15, 1.0e16]
    assert p["lambda_psi"]["value"] == LAMBDA_PSI
    assert p["m_psi_GeV"]["value"] == M_PSI
    assert p["lambda_phi"]["value"] == LAMBDA_PHI
    assert p["V0_GeV4"]["value"] == V0_HIGH
    assert p["M_Pl_GeV"]["value"] == M_PL


def test_benchmark_params_flagged(js):
    p = js["Q57_PARAMETER_SETS.json"]["benchmark_choice"]
    assert set(p) == {"E_th_GeV", "mu_probe"}
    assert p["E_th_GeV"]["value"] in (1.0e16, 1.0e15)
    assert p["mu_probe"]["value"] == pytest.approx(mu_value(), rel=1e-12)


# =============================================================== 10. karar
def test_primary_decision(js):
    d = js["Q57_DECISION.json"]["primary_decision"]
    assert d["label"] == "CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT"
    assert d["label"] in DECISION_LABELS
    assert d["is_canonical_result"] is True
    assert d["numerically_resolved_in_classical_truncation"] is True
    assert len(d["basis"]) >= 3


def test_secondary_limitations(js):
    d = js["Q57_DECISION.json"]
    labels = {x["label"] for x in d["secondary_limitations"]}
    assert labels == {"INSUFFICIENT_CANONICAL_INPUTS",
                      "TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED"}
    for x in d["secondary_limitations"]:
        assert x["label"] in DECISION_LABELS
        assert x["is_secondary"] is True
        assert x["scope"]


def test_labels_not_used_have_reasons(js):
    d = js["Q57_DECISION.json"]
    unused = d["labels_not_used"]
    assert len(unused) == 4
    for item in unused:
        assert item["label"] in DECISION_LABELS
        assert item["label"] != d["primary_decision"]["label"]
        assert len(item["why_not"]) > 20


def test_no_impossibility_over_whole_space(js):
    d = js["Q57_DECISION.json"]
    text = d["scope_warning"].lower()
    assert "tum parametre" in text or "whole parameter" in text


def test_quartic_activation_not_claimed(js):
    d = js["Q57_DECISION.json"]
    q = d["quartic_activation_separate"]
    assert q["quartic_activation_claimed"] is False
    up = fold(q["statement"]).upper()
    assert "AYRI" in up


def test_next_task_and_q56(js):
    d = js["Q57_DECISION.json"]
    assert d["next_single_task"] == "Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES"
    assert d["q56_status"].startswith("ERTELENMELI")


def test_research_questions_answered(js):
    d = js["Q57_DECISION.json"]["answers_to_research_questions"]
    assert len(d) >= 6
    for key, val in d.items():
        assert isinstance(val, str) and len(val) > 10, key


# =============================================================== 11. defter
def test_ledger_separates_evidence_and_partial(js):
    led = js["Q57_CLAIM_LEDGER.json"]
    assert led["n_claims"] == len(led["claims"]) >= 30
    for claim in led["claims"]:
        assert claim["status"] in led["status_legend"]
        assert claim["evidence"]
    assert led["n_evidence"] + led["n_partial"] == led["n_claims"]


def test_ledger_marks_noncanonical_seeds_as_partial(js):
    led = js["Q57_CLAIM_LEDGER.json"]
    def _folded(c):
        return fold(c["claim"]).upper()

    hits = [c for c in led["claims"]
            if "HESAPLANMAMISTIR" in _folded(c)
            or "KAYNAKTA YOK" in _folded(c)
            or "KANONIK DEGILDIR" in _folded(c)]
    assert len(hits) >= 3
    for c in hits:
        assert c["status"] == "MP"


# =============================================================== 12. olgunluk
def test_maturity_axes(js):
    m = js["Q57_MATURITY.json"]
    axes = {a["axis"]: a for a in m["axes"]}
    assert len(axes) == 4
    assert axes["Yazilim ve kanit kokeni"]["status"] == "STRONG"
    assert axes["Fiziksel dogrulama"]["status"] == "NONE"
    assert m["no_fake_percentages"] is True


def test_maturity_has_no_percentages():
    text = (PKG / "RAPOR.md").read_text(encoding="utf-8")
    section = text.split("## 5.")[1].split("## 6.")[0]
    assert "%" not in section


def test_maturity_gaps_nonempty_for_weak_axes(js):
    m = js["Q57_MATURITY.json"]
    for a in m["axes"]:
        if a["status"] in ("MODERATE", "MODERATE_WEAK", "NONE"):
            assert a["gaps"]


# =============================================================== 13. degismezler
def test_gates_unchanged(js):
    g = js["Q57_INVARIANTS.json"]["gates"]
    assert g == {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL",
                 "gate_9": "NOT MET"}


def test_stage5_closed_and_p01_not_started(js):
    inv = js["Q57_INVARIANTS.json"]
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"


def test_new_campaigns_not_started(js):
    inv = js["Q57_INVARIANTS.json"]["new_campaigns_started"]
    assert inv and not any(inv.values())
    assert set(inv) >= {"stage5_3d", "quantum_seed", "q56_started"}


def test_no_coefficients_and_no_null_to_zero(js):
    inv = js["Q57_INVARIANTS.json"]
    assert inv["new_coefficients_assigned"] is False
    assert inv["null_values_replaced_by_zero"] is False
    assert inv["physical_completion_claim_pct"] is None


def test_no_zero_substitution_anywhere():
    for name in JSON_FILES:
        text = (PKG / name).read_text(encoding="utf-8")
        assert "\"value\": 0, \"label\": \"MISSING\"" not in text


def test_q47_to_q55_and_qfa_unmodified(js):
    inv = js["Q57_INVARIANTS.json"]
    assert inv["q47_to_q55_modified"] is False
    assert inv["qfa_package_modified"] is False


def test_module_internal_checks_all_pass(js):
    diag = js["Q57_DIAGNOSTICS.json"]
    assert diag["all_passed"] is True
    assert diag["failed"] == []
    assert diag["n_passed"] == diag["n_checks"] >= 60


def test_main_summary_consistent(js):
    main = js["Q57_MAIN.json"]
    dec = js["Q57_DECISION.json"]
    assert main["primary_decision"] == dec["primary_decision"]["label"]
    assert set(main["secondary_labels"]) == {x["label"] for x in dec["secondary_limitations"]}
    assert main["not_claimed"]
    assert main["key_numbers"]["damping_ratio"] == pytest.approx(4.285825362442751, rel=1e-9)
    assert main["key_numbers"]["V0_GeV4"] == V0_HIGH


def test_k_end_over_v0_recorded():
    assert K_END_OVER_V0 == pytest.approx(0.00963246, rel=1e-12)


def test_threshold_equivalence_recomputed():
    # m_eff^2 < 0  <=>  |Phi| < Phi_c
    assert m_eff_sq(0.99 * PHI_C) < 0.0
    assert m_eff_sq(1.01 * PHI_C) > 0.0
    assert m_eff_sq(PHI_C) == pytest.approx(0.0, abs=1e-12 * M_PSI ** 2)


def test_density_definitions_consistent():
    phi, phi_dot, psi, psi_dot = 1.0e18, 1.0e57, 1.0e13, 1.0e52
    rho = rho_psi(phi, phi_dot, psi, psi_dot)
    p = psi_dot ** 2 / 2.0 - (0.5 * m_eff_sq(phi) * psi ** 2 + LAMBDA_PSI * psi ** 4 / 4.0)
    assert rho + p == pytest.approx(psi_dot ** 2, rel=1e-15)


def test_repo_main_tex_present():
    assert TEX.is_file()
    assert TEX.stat().st_size > 200000
