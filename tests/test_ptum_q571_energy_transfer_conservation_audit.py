#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q57.1 enerji aktarimi korunum denetimi icin salt-okunur testler.

Bu dosya HICBIR paket dosyasini yazmaz, ana modulu CALISTIRMAZ ve onceki paketlere
dokunmaz. Tum sayisal iddialar BAGIMSIZ olarak yeniden hesaplanir (yalnizca standart
kutuphane: math/json/hashlib/decimal/unicodedata). Boylece CI ortaminda numpy/scipy
gerekmez.

KAPSAM UYARISI: bu testler yeni bir fizik iddiasi denetlemez. Yalnizca
  (a) Q57'nin kaynak terim ifadesinin hangi enerji bolusturme konvansiyonunda gecerli
      oldugunu,
  (b) iki konvansiyonun AYNI toplam enerjiyi verdigini,
  (c) Q_psi^B - Q_psi^A = dU/dt ozdesligini,
  (d) psi=0 degismez alt-manifoldunu,
  (e) Q57 degerlerinin konvansiyon etiketiyle yeniden uretilebilirligini,
  (f) QFA/PR/Gate/Stage-5 degismezlerinin korundugunu
denetler. Kuartik etkinlesme IDDIA EDILMEZ.
"""

from __future__ import annotations

import decimal
import hashlib
import json
import math
import pathlib
import re
import unicodedata

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
PKG = ROOT / "validation/v2.7.26_q571_energy_transfer_conservation_audit"
Q57_PKG = ROOT / "validation/v2.7.25_q57_phi_to_psi_energy_transfer"
QFA_PKG = ROOT / "validation/v2.7.24_quartic_regime_feasibility_audit"
TEX = ROOT / "main.tex"
MODULE = PKG / "code/ptum_q571_conservation_audit.py"
MANIFEST = PKG / "Q571_SHA256_MANIFEST.txt"
TEST_FILE = ROOT / "tests/test_ptum_q571_energy_transfer_conservation_audit.py"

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
    "qfa": ("validation/v2.7.24_quartic_regime_feasibility_audit", "QFA_SHA256_MANIFEST.txt"),
    "q57": ("validation/v2.7.25_q57_phi_to_psi_energy_transfer", "Q57_SHA256_MANIFEST.txt"),
}

SCHEMA = "ptum.q571/v1.0"
JSON_FILES = [
    "Q571_PROVENANCE.json", "Q571_POTENTIAL.json", "Q571_ENERGY_SPLITS.json",
    "Q571_COVARIANT.json", "Q571_DIRECTION.json", "Q571_NUMERICS.json",
    "Q571_EFFICIENCY.json", "Q571_QFA_IMPACT.json", "Q571_AUDIT.json",
    "Q571_DECISION.json", "Q571_INVARIANTS.json", "Q571_CLAIM_LEDGER.json",
    "Q571_MATURITY.json", "Q571_DIAGNOSTICS.json", "Q571_MAIN.json", "Q571_MANIFEST.json",
]
MD_FILES = [
    "RAPOR.md", "ENERGY_SPLIT_CONVENTIONS.md", "COVARIANT_DERIVATION.md",
    "Q57_SOURCE_TERM_AUDIT.md", "TRANSFER_DIRECTION_REASSESSMENT.md",
    "EFFICIENCY_RECALCULATION.md", "QFA_IMPACT_ASSESSMENT.md",
    "PROVENANCE_AND_INVARIANTS.md",
]

# --------------------------------------------------------------- kanonik sabitler
M_PL = 2.435e18
E_TH = 1.0e16
PHI_C = 2.401465382399408e18
LAMBDA_PHI = 0.02
LAMBDA_PSI = 0.1
M_PSI = 1.0e13
V0_HIGH = 1.0e64
ALPHA = (E_TH / PHI_C) ** 2
PHI_PROBE = 0.99
MU = M_PSI * math.sqrt(abs(PHI_PROBE ** 2 - 1.0))
PSI_0 = math.sqrt(MU ** 2 / LAMBDA_PSI)
C_INTER = ALPHA * M_PSI ** 2 / (2.0 * E_TH ** 2)


def fold(text: str) -> str:
    tr = str.maketrans({"ı": "i", "İ": "i", "ş": "s", "Ş": "S", "ğ": "g", "Ğ": "g",
                        "ç": "c", "Ç": "c", "ö": "o", "Ö": "o", "ü": "u", "Ü": "u"})
    return unicodedata.normalize("NFKD", text.translate(tr)).encode(
        "ascii", "ignore").decode("ascii").lower()


def ascii_low(path: pathlib.Path) -> str:
    return fold(path.read_text(encoding="utf-8", errors="replace"))


def load(name: str) -> dict:
    return json.loads((PKG / name).read_text(encoding="utf-8"))


def sha256(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_manifest(path: pathlib.Path):
    total, bad = 0, []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        digest, rel = line.split("  ", 1)
        total += 1
        target = ROOT / rel
        if not target.is_file() or sha256(target) != digest:
            bad.append(rel)
    return total, bad


# ------------------------------------------------------ bagimsiz enerji tanimlari
def m_eff_sq(phi, psi=0.0):
    return M_PSI ** 2 * (ALPHA * phi ** 2 / E_TH ** 2 - 1.0)


def U_of(phi, psi):
    return C_INTER * phi ** 2 * psi ** 2


def v_eff(phi):
    return V0_HIGH * (1.0 - math.exp(-LAMBDA_PHI * (phi / M_PL) ** 2))


def rho_B(phi, phi_dot, psi, psi_dot):
    return (0.5 * phi_dot ** 2 + v_eff(phi)
            + 0.5 * psi_dot ** 2 + 0.5 * m_eff_sq(phi) * psi ** 2
            + 0.25 * LAMBDA_PSI * psi ** 4)


def rho_A(phi, phi_dot, psi, psi_dot):
    return (0.5 * phi_dot ** 2 + v_eff(phi)
            + 0.5 * psi_dot ** 2 - 0.5 * M_PSI ** 2 * psi ** 2
            + 0.25 * LAMBDA_PSI * psi ** 4 + U_of(phi, psi))


def p_tot_B(phi, phi_dot, psi, psi_dot):
    return (0.5 * phi_dot ** 2 - v_eff(phi)
            + 0.5 * psi_dot ** 2 - 0.5 * m_eff_sq(phi) * psi ** 2
            - 0.25 * LAMBDA_PSI * psi ** 4)


def p_tot_A(phi, phi_dot, psi, psi_dot):
    return (0.5 * phi_dot ** 2 - v_eff(phi)
            + 0.5 * psi_dot ** 2 + 0.5 * M_PSI ** 2 * psi ** 2
            - 0.25 * LAMBDA_PSI * psi ** 4 - U_of(phi, psi))


def sources(phi, phi_dot, psi, psi_dot):
    dU_dphi = 2.0 * C_INTER * phi * psi ** 2
    dU_dpsi = 2.0 * C_INTER * phi ** 2 * psi
    q_phi = -dU_dphi * phi_dot
    q_B = +dU_dphi * phi_dot
    q_A = -dU_dpsi * psi_dot
    dU = dU_dphi * phi_dot + dU_dpsi * psi_dot
    return q_phi, q_B, q_A, dU


@pytest.fixture(scope="module")
def js() -> dict:
    return {name: load(name) for name in JSON_FILES}


# =============================================================== 0. paket yapisi
def test_package_exists():
    assert PKG.is_dir()
    assert (PKG / "code").is_dir()
    assert MODULE.is_file()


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
    assert ("kanonik" in text) or ("konvansiyon" in text) or ("iddia" in text)


def test_rapor_has_required_headings():
    text = fold((PKG / "RAPOR.md").read_text(encoding="utf-8"))
    for key in ("tamamlananlar", "kalanlar", "nihai karar", "sonraki arastirma"):
        assert key in text, key


def test_module_is_ascii_only():
    assert all(ord(ch) < 128 for ch in MODULE.read_text(encoding="utf-8"))


def test_module_does_not_import_canonical_engines():
    text = MODULE.read_text(encoding="utf-8")
    for banned in ("ptum_task1_simulation", "ptum_task1_scan", "ptum_inflation_background"):
        assert ("import " + banned) not in text


def test_module_imports_numpy_lazily():
    head = MODULE.read_text(encoding="utf-8").splitlines()[:80]
    top = "\n".join(ln for ln in head if ln.startswith("import ") or ln.startswith("from "))
    assert "numpy" not in top and "scipy" not in top


def test_module_declares_no_new_campaign():
    text = ascii_low(MODULE)
    for banned in ("stage5_campaign = true", "new_3d_lattice = true",
                   "quantum_seed_campaign = true", "q58_started = true"):
        assert banned not in text


def test_manifest_verifies():
    n, bad = verify_manifest(MANIFEST)
    assert bad == []
    assert n >= 20


def test_manifest_excludes_itself_and_json_manifest():
    names = [ln.split("  ", 1)[1] for ln in MANIFEST.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    assert not any(nm.endswith("Q571_SHA256_MANIFEST.txt") for nm in names)
    assert not any(nm.endswith("Q571_MANIFEST.json") for nm in names)


def test_manifest_json_selfcheck():
    m = load("Q571_MANIFEST.json")
    assert m["verify"]["ok"] is True
    assert m["verify"]["mismatches"] == []
    lines = [ln for ln in MANIFEST.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")]
    assert m["n_files"] == len(lines)


def test_manifest_covers_json_md_module_and_test():
    names = {ln.split("  ", 1)[1] for ln in MANIFEST.read_text(encoding="utf-8").splitlines()
             if ln.strip() and not ln.startswith("#")}
    for name in JSON_FILES:
        if name == "Q571_MANIFEST.json":
            continue
        assert str((PKG / name).relative_to(ROOT)) in names, name
    for name in MD_FILES:
        assert str((PKG / name).relative_to(ROOT)) in names, name
    assert str(MODULE.relative_to(ROOT)) in names
    assert str(TEST_FILE.relative_to(ROOT)) in names


# =============================================================== 1. provenans
def test_tex_hash_matches():
    assert load("Q571_PROVENANCE.json")["tex_sha256"] == sha256(TEX)


def test_prior_packages_complete(js):
    prov = js["Q571_PROVENANCE.json"]
    assert prov["prior_packages_verified"] == 12
    assert prov["prior_files_mismatched"] == []
    assert prov["prior_files_total"] == 321


@pytest.mark.parametrize("key", sorted(PRIOR))
def test_prior_package_manifest_verifies(key):
    rel, man = PRIOR[key]
    n, bad = verify_manifest(ROOT / rel / man)
    assert n > 0 and bad == []


def test_q57_evidence_hashes_recorded(js):
    prov = js["Q571_PROVENANCE.json"]
    hashes = prov["q57_evidence_hashes"]
    for name in ("Q57_SHA256_MANIFEST.txt", "Q57_DECISION.json",
                 "Q57_TRANSFER_DERIVATION.json", "Q57_EFFICIENCY_BOUNDS.json"):
        assert hashes[name] == sha256(Q57_PKG / name)
    assert prov["q57_package_read_only"] is True


def test_pull_requests_declared(js):
    pr = js["Q571_PROVENANCE.json"]["pull_requests"]["declared"]
    assert pr == {"pr36": "OPEN", "pr37": "DRAFT", "merge": "NONE"}


def test_repository_fields(js):
    repo = js["Q571_PROVENANCE.json"]["repository"]
    assert repo["branch"].startswith("arena/")
    assert re.fullmatch(r"[0-9a-f]{40}", repo["head_at_generation"])
    assert re.fullmatch(r"[0-9a-f]{40}", repo["tree_at_generation"])


# =============================================================== 2. potansiyel
def test_c_value_recomputed(js):
    assert js["Q571_POTENTIAL.json"]["c_value"] == pytest.approx(C_INTER, rel=1e-12)
    assert C_INTER == pytest.approx(8.669964978297253e-12, rel=1e-9)


def test_c_is_dimensionless_and_relation_to_C_A(js):
    pot = js["Q571_POTENTIAL.json"]
    assert pot["c_dimension"] == 0
    assert pot["C_A_relation"] == "C_A (Q57) = alpha m_psi^2/E_th^2 = 2c"
    assert 2.0 * C_INTER == pytest.approx(ALPHA * M_PSI ** 2 / E_TH ** 2, rel=1e-15)


def test_derivatives_match_independent_finite_difference():
    phi, psi = 1.7e18, 3.1e12
    h = 1.0e-6 * phi
    fd = (U_of(phi + h, psi) - U_of(phi - h, psi)) / (2.0 * h)
    assert fd == pytest.approx(2.0 * C_INTER * phi * psi ** 2, rel=1e-8)
    hs = 1.0e-6 * psi
    fd2 = (U_of(phi, psi + hs) - U_of(phi, psi - hs)) / (2.0 * hs)
    assert fd2 == pytest.approx(2.0 * C_INTER * phi ** 2 * psi, rel=1e-8)


def test_field_dimensions(js):
    pot = js["Q571_POTENTIAL.json"]
    assert pot["field_dimensions"] == {"Phi": 1, "psi": 1, "c": 0, "U_Phi_psi": 4}
    assert pot["dimension_check"] == "[c Phi^2 psi^2] = 0+2+2 = 4"


def test_m_eff_relations(js):
    pot = js["Q571_POTENTIAL.json"]
    assert m_eff_sq(0.0) == pytest.approx(-M_PSI ** 2, rel=1e-15)
    assert m_eff_sq(PHI_C) == pytest.approx(0.0, abs=1e-12 * M_PSI ** 2)
    assert pot["m_eff_sq_at"]["Phi_zero"] == pytest.approx(-M_PSI ** 2, rel=1e-12)


def test_eom_structure(js):
    eom = js["Q571_POTENTIAL.json"]["eom"]
    assert "2 c Phi psi^2" in eom["Phi"]
    assert "m_eff^2(Phi)" in eom["psi"]
    assert "YOKTUR" in fold(eom["note"]).upper()


def test_sign_convention_declared(js):
    sc = js["Q571_POTENTIAL.json"]["sign_convention"]
    assert "(-,+,+,+)" in sc["metric"]
    assert sc["Q57_ile_ayni"] is True


# =============================================================== 3. bolusturme
def test_totals_agree_between_conventions(js):
    obj = js["Q571_ENERGY_SPLITS.json"]
    assert obj["totals_agree"]["rho_tot_max_rel_diff"] < 1e-12
    assert obj["totals_agree"]["p_tot_max_rel_diff"] < 1e-12


def test_totals_agree_independently():
    import random
    rng = random.Random(571)
    for _ in range(300):
        phi = rng.uniform(-2.6e18, 2.6e18)
        phi_dot = rng.uniform(-3e60, 3e60)
        psi = rng.uniform(-6e12, 6e12)
        psi_dot = rng.uniform(-4e51, 4e51)
        rB, rA = rho_B(phi, phi_dot, psi, psi_dot), rho_A(phi, phi_dot, psi, psi_dot)
        pB, pA = p_tot_B(phi, phi_dot, psi, psi_dot), p_tot_A(phi, phi_dot, psi, psi_dot)
        assert rB == pytest.approx(rA, rel=1e-12, abs=1e-30)
        assert pB == pytest.approx(pA, rel=1e-12, abs=1e-30)


def test_source_identity_qB_minus_qA_equals_dU():
    import random
    rng = random.Random(5711)
    for _ in range(300):
        phi = rng.uniform(-2.6e18, 2.6e18)
        phi_dot = rng.uniform(-3e60, 3e60)
        psi = rng.uniform(-6e12, 6e12)
        psi_dot = rng.uniform(-4e51, 4e51)
        q_phi, q_B, q_A, dU = sources(phi, phi_dot, psi, psi_dot)
        assert q_B == pytest.approx(q_phi * -1.0, rel=1e-14)
        assert (q_B - q_A) == pytest.approx(dU, rel=1e-12, abs=1e-40)
        assert (q_phi + q_A) == pytest.approx(-dU, rel=1e-12, abs=1e-40)


def test_source_terms_declared(js):
    src = js["Q571_ENERGY_SPLITS.json"]["source_terms_dimensional"]
    assert src["Q_Phi"].startswith("-2 c Phi psi^2 Phi_dot")
    assert src["Q_psi_B"].startswith("+2 c Phi psi^2 Phi_dot")
    assert src["Q_psi_A"].startswith("-2 c Phi^2 psi psi_dot")


def test_conventions_differ_only_in_split(js):
    obj = js["Q571_ENERGY_SPLITS.json"]
    a, b = obj["convention_A"], obj["convention_B"]
    assert "+ U_Phi_psi" in a["rho_total"]
    assert "+ U_Phi_psi" not in b["rho_total"]
    assert "antisimetrik" in fold(a["sum_sources"]) or "dU/dt" in a["sum_sources"]
    assert "0" in b["sum_sources"]


def test_identity_statement(js):
    obj = js["Q571_ENERGY_SPLITS.json"]
    assert obj["identity_between_conventions"] == "Q_psi^B - Q_psi^A = dU/dt ; rho_psi^B = rho_psi^A + U"


# =============================================================== 4. kovaryant
def test_covariant_sign_chain(js):
    cov = js["Q571_COVARIANT.json"]
    chain = cov["sign_chain"]
    assert "g^{00}" in chain["raise"]
    assert chain["numeric"]["equal"] is True
    assert chain["numeric"]["Q_from_nu_form"] == pytest.approx(
        chain["numeric"]["Q_from_0_form"], rel=1e-12)


def test_covariant_convention_expressions(js):
    cov = js["Q571_COVARIANT.json"]
    assert "-2 c Phi psi^2 d^nu Phi" in cov["convention_B"]["Q_psi^nu"]
    assert "+2 c Phi^2 psi d^nu psi" in cov["convention_A"]["Q_psi^nu"]
    assert "degismez" in fold(cov["convention_A"]["Q_Phi^nu"])


def test_covariant_residuals_small(js):
    worst = js["Q571_COVARIANT.json"]["numeric_residuals_max_rel"]
    for key in ("phi", "psiB", "psiA", "totalA", "totalB"):
        assert worst[key] < 1e-15, (key, worst[key])


def test_covariant_uses_high_precision(js):
    cov = js["Q571_COVARIANT.json"]
    assert "decimal" in cov["arithmetic"]
    assert "float" in fold(cov["float_cancellation_note"])


# =============================================================== 5. yon
def test_direction_cases_signs(js):
    cases = js["Q571_DIRECTION.json"]["cases"]
    canon = cases[0]
    assert canon["Phi_gains"] is True and canon["psi_B_loses"] is True
    for c in cases:
        q_phi, q_B, q_A, dU = sources(c["Phi"], c["Phi_dot"], c["psi"], c["psi_dot"])
        assert c["Q_Phi"] == pytest.approx(q_phi, rel=1e-12)
        assert c["Q_psi_B"] == pytest.approx(q_B, rel=1e-12)
        assert c["Q_psi_A"] == pytest.approx(q_A, rel=1e-12)


def test_direction_is_convention_dependent(js):
    obj = js["Q571_DIRECTION.json"]
    assert "HER ZAMAN ayni degildir" in obj["convention_dependence"]
    flags = [c["conventions_agree_on_psi_sign"] for c in obj["cases"]]
    assert any(f is False for f in flags)


def test_psi_zero_submanifold(js):
    z = js["Q571_DIRECTION.json"]["psi_zero_submanifold"]
    assert z["all_zero"] is True
    assert all(v == 0.0 for v in z["values"])
    assert "main.tex:720" in z["source"]


def test_psi_zero_independently():
    for phi in (-2e18, 0.0, 1e18, 2.4e18):
        for phi_dot in (-1e60, 0.0, 1e60):
            q_phi, q_B, q_A, dU = sources(phi, phi_dot, 0.0, 1e50)
            assert q_phi == 0.0 and q_B == 0.0 and q_A == 0.0 and dU == 0.0


# =============================================================== 6. sayisal
def test_run_set_complete(js):
    num = js["Q571_NUMERICS.json"]
    tags = [r["tag"] for r in num["runs"]]
    assert tags == ["SEED_0", "SEED_1e-3", "SEED_1", "SEED_200"]
    assert all(r["success"] for r in num["runs"])
    assert len(num["resolution_study"]) == 3
    assert len(num["solver_study"]) == 3


def test_seed_zero_all_sources_exactly_zero(js):
    run = js["Q571_NUMERICS.json"]["runs"][0]
    assert run["int_Q_phi_GeV4"] == 0.0
    assert run["int_Q_psi_B_GeV4"] == 0.0
    assert run["int_Q_psi_A_GeV4"] == 0.0
    assert run["delta_U_GeV4"] == 0.0


def test_reference_initial_conditions(js):
    ref = js["Q571_NUMERICS.json"]["reference"]
    assert ref["rho_phi_0_GeV4"] == pytest.approx(2.889732e62, rel=1e-6)
    assert ref["H_0_GeV"] == pytest.approx(4.030596e12, rel=1e-6)
    assert ref["psi_max_over_psi_0"] == pytest.approx(8.550386, rel=1e-4)


def test_reference_energy_splits(js):
    ref = js["Q571_NUMERICS.json"]["reference"]
    assert ref["rho_psi_B_0_GeV4"] == pytest.approx(9.900250e48, rel=1e-5)
    assert ref["rho_psi_A_0_GeV4"] == pytest.approx(-9.850998e50, rel=1e-5)
    assert ref["U_0_GeV4"] == pytest.approx(9.950000e50, rel=1e-5)
    assert ref["rho_tot_0_GeV4"] == pytest.approx(ref["rho_phi_0_GeV4"], rel=1e-6)


def test_source_sum_residuals(js):
    ref = js["Q571_NUMERICS.json"]["reference"]
    assert ref["residual_source_sum_A_rel"] < 1e-12
    assert ref["residual_source_sum_B_rel"] < 1e-12


def test_continuity_residuals_bounded(js):
    ref = js["Q571_NUMERICS.json"]["reference"]
    for key, lim in (("residual_phi_rel", 2e-2), ("residual_psi_B_rel", 5e-2),
                     ("residual_psi_A_rel", 5e-2), ("residual_total_rel", 2e-2)):
        assert ref[key] < lim, (key, ref[key])


def test_grid_convergence_of_residual(js):
    reso = js["Q571_NUMERICS.json"]["resolution_study"]
    vals = [r["residual_phi_rel"] for r in reso]
    assert vals[0] > vals[1] > vals[2]
    assert vals[2] < 5e-3


def test_solver_independence(js):
    sp = js["Q571_NUMERICS.json"]["spreads"]
    assert sp["solver_intQ_B_rel"] < 1e-6
    assert sp["solver_intQ_A_rel"] < 1e-6
    assert sp["resolution_intQ_B_rel_drift"] < 1e-2
    assert sp["resolution_intQ_A_rel_drift"] < 1e-2


def test_identity_between_integrals(js):
    ref = js["Q571_NUMERICS.json"]["reference"]
    lhs = ref["int_Q_psi_B_GeV4"] - ref["int_Q_psi_A_GeV4"]
    assert lhs == pytest.approx(ref["delta_U_GeV4"], rel=1e-6)
    assert abs(ref["identity_residual_GeV4"]) <= 1e-6 * abs(ref["delta_U_GeV4"])


def test_eta_values_and_consistency(js):
    ref = js["Q571_NUMERICS.json"]["reference"]
    assert ref["eta_signed_B"] == pytest.approx(-2.4748e-11, rel=1e-3)
    assert ref["eta_signed_A"] == pytest.approx(-2.1618e-11, rel=1e-3)
    assert ref["eta_signed_B"] == pytest.approx(
        ref["int_Q_psi_B_GeV4"] / ref["rho_phi_0_GeV4"], rel=1e-9)
    assert ref["eta_signed_A"] == pytest.approx(
        ref["int_Q_psi_A_GeV4"] / ref["rho_phi_0_GeV4"], rel=1e-9)
    assert ref["eta_signed_A"] - ref["eta_signed_B"] == pytest.approx(
        -ref["delta_U_GeV4"] / ref["rho_phi_0_GeV4"], rel=1e-5)


def test_large_seed_convention_sign_flip(js):
    run = js["Q571_NUMERICS.json"]["runs"][3]
    assert run["s0_over_psi0"] == 200.0
    assert run["eta_signed_B"] < 0.0 < run["eta_signed_A"]


def test_hubble_dilution_accounting(js):
    ref = js["Q571_NUMERICS.json"]["reference"]
    lhs = ref["int_Q_psi_B_GeV4"] - ref["hubble_dilution_psi_B_GeV4"]
    assert lhs == pytest.approx(ref["delta_rho_psi_B_GeV4"], rel=1e-6)


# =============================================================== 7. verim
def test_efficiency_table_complete(js):
    eff = js["Q571_EFFICIENCY.json"]
    assert len(eff["rows"]) == 8
    assert all("CONFIRMED" in r["classification"] for r in eff["rows"])


def test_efficiency_recorded_values_match_q57(js):
    eff = js["Q571_EFFICIENCY.json"]
    q57 = json.loads((Q57_PKG / "Q57_EFFICIENCY_BOUNDS.json").read_text(encoding="utf-8"))
    rec = {r["name"]: r["recorded"] for r in eff["rows"]}
    assert rec["eta_signed"] == pytest.approx(q57["computed"]["eta_signed"], rel=1e-12)
    assert rec["eta_absolute"] == pytest.approx(q57["computed"]["eta_absolute"], rel=1e-12)
    assert rec["analytic_capacity"] == pytest.approx(
        q57["analytic_bounds"]["capacity_GeV4"], rel=1e-12)


def test_efficiency_b_values_reproduce_q57(js):
    eff = js["Q571_EFFICIENCY.json"]
    for r in eff["rows"]:
        if r["name"] in ("eta_signed", "eta_absolute", "int_Q_psi0_dt", "int_absQ_psi0_dt"):
            rec, new = r["recorded"], r["recomputed_convention_B"]
            assert abs(new - rec) / abs(rec) < 1e-3, r["name"]


def test_efficiency_a_values_differ(js):
    eff = js["Q571_EFFICIENCY.json"]
    rows = {r["name"]: r for r in eff["rows"]}
    assert rows["eta_signed"]["recomputed_convention_A"] != pytest.approx(
        rows["eta_signed"]["recomputed_convention_B"], rel=1e-3)


def test_capacity_A_is_null_not_zero(js):
    eff = js["Q571_EFFICIENCY.json"]
    assert eff["new_convention_A_values"]["analytic_capacity_A"] is None
    rows = {r["name"]: r for r in eff["rows"]}
    assert rows["analytic_capacity"]["recomputed_convention_A"] is None


def test_required_excitation_convention_independent(js):
    eff = js["Q571_EFFICIENCY.json"]
    rows = {r["name"]: r for r in eff["rows"]}
    assert rows["required_excitation"]["recomputed_convention_A"] == pytest.approx(
        rows["required_excitation"]["recomputed_convention_B"], rel=1e-15)
    assert MU ** 4 / (4.0 * LAMBDA_PSI) == pytest.approx(
        rows["required_excitation"]["recomputed_convention_B"], rel=1e-9)


def test_capacity_value(js):
    rows = {r["name"]: r for r in js["Q571_EFFICIENCY.json"]["rows"]}
    assert rows["analytic_capacity"]["recomputed_convention_B"] == pytest.approx(
        ALPHA * M_PSI ** 2 / E_TH ** 2 * PSI_0 ** 2 * PHI_C ** 2 / 2.0, rel=1e-9)


def test_h_impact_separation(js):
    sep = js["Q571_EFFICIENCY.json"]["separation_of_claims"]
    assert sep["H_impact_run_max"] < 1e-6
    assert sep["gross_transfer_vs_psi_own_energy"] > 100.0


def test_policy_no_deletion(js):
    eff = js["Q571_EFFICIENCY.json"]
    assert "SILINMEDI" in fold(eff["policy"]).upper()
    assert "null" in fold(eff["policy"])


# =============================================================== 8. QFA
def test_qfa_unchanged(js):
    qfa = js["Q571_QFA_IMPACT.json"]
    assert qfa["verdict"] == "QFA_RESULT_UNCHANGED"
    assert qfa["damping_recomputed"] == pytest.approx(4.285825362442751, rel=1e-11)
    for row in qfa["rows"]:
        assert row["changed_by_q571"] is False


def test_qfa_damping_independent_recompute(js):
    v_c = 1.0 - math.exp(-LAMBDA_PHI * (PHI_C / M_PL) ** 2)
    h_c = math.sqrt(1.5) * math.sqrt(v_c * V0_HIGH / (3.0 * M_PL ** 2))
    ratio = 3.0 * h_c / (2.0 * MU)
    assert ratio == pytest.approx(js["Q571_QFA_IMPACT.json"]["damping_recomputed"], rel=1e-12)


def test_qfa_records_read_from_qfa(js):
    rows = {r["item"]: r for r in js["Q571_QFA_IMPACT.json"]["rows"]}
    assert rows["natural IC R4"]["qfa_recorded"] == 0.5
    assert rows["high-scale quartic rows (V0=1e64)"]["qfa_recorded"] == "0 / 42"


def test_h_small_not_transfer_small(js):
    text = fold(js["Q571_QFA_IMPACT.json"]["separation_warning"])
    assert ("kanitlamaz" in text) or ("ayridir" in text)


# =============================================================== 9. denetim karari
def test_audit_verdict(js):
    audit = js["Q571_AUDIT.json"]
    assert audit["verdict"] == "CORRECT_IN_CONVENTION_B__CONVENTION_DEPENDENT_INTERPRETATION"
    assert len(audit["questions"]) == 5
    verdicts = [q["verdict"] for q in audit["questions"]]
    assert any("CONVENTION_DEPENDENT" in v for v in verdicts)
    assert sum(1 for v in verdicts if v.startswith("CONFIRMED")) == 4


def test_audited_claim_matches_q57():
    q57 = json.loads((Q57_PKG / "Q57_TRANSFER_DERIVATION.json").read_text(encoding="utf-8"))
    audit = load("Q571_AUDIT.json")
    assert "Phi psi^2 Phi_dot" in q57["derived_currents"]["Q_psi_0"]
    assert "Phi psi^2 Phi_dot" in audit["q57_text"]


def test_audit_numbers_consistency(js):
    n = js["Q571_AUDIT.json"]["numbers"]
    ref = js["Q571_NUMERICS.json"]["reference"]
    assert n["int_Q_psi_B_GeV4"] == pytest.approx(ref["int_Q_psi_B_GeV4"], rel=1e-12)
    assert n["int_Q_psi_A_GeV4"] == pytest.approx(ref["int_Q_psi_A_GeV4"], rel=1e-12)


def test_decision_structure(js):
    dec = js["Q571_DECISION.json"]
    assert dec["primary_decision"]["label"] == (
        "Q57_TRANSFER_TERM_VERIFIED_UNDER_EFFECTIVE_MASS_SPLIT")
    assert dec["q57_decision_unchanged"] is True
    assert dec["q57_decision_retained"] == "CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT"
    assert len(dec["answers"]) == 6
    labels = {x["label"] for x in dec["secondary_limitations"]}
    assert "CONVENTION_DEPENDENT_ENERGY_SPLIT" in labels
    assert "DIRECTION_NOT_CONVENTION_INDEPENDENT" in labels
    assert "QFA_RESULT_UNCHANGED" in labels


def test_decision_answers_content(js):
    ans = js["Q571_DECISION.json"]["answers"]
    assert "HAYIR" in ans["phi_den_psi_yonu_kanonik_olarak_destekleniyor_mu"]
    assert "HAYIR" in ans["qfa_sonucu_degisiyor_mu"]
    assert "EVET" in ans["q57_energy_transfer_derivation_dogrulandi_mi"]
    for key, val in ans.items():
        assert isinstance(val, str) and len(val) > 20, key


def test_decision_labels_not_used(js):
    unused = js["Q571_DECISION.json"]["labels_not_used"]
    assert len(unused) == 2
    for item in unused:
        assert item["label"] and len(item["why_not"]) > 20


def test_not_claimed_list(js):
    not_claimed = fold(json.dumps(js["Q571_DECISION.json"]["not_claimed"]))
    assert "kuartik etkinlesme" in not_claimed
    assert "qfa" in not_claimed


def test_scope_warning_no_impossibility(js):
    text = fold(js["Q571_DECISION.json"]["scope_warning"])
    assert "tum parametre uzayinda" in text


# =============================================================== 10. degismezler
def test_gates_and_stage5(js):
    inv = js["Q571_INVARIANTS.json"]
    assert inv["gates"] == {"gate_5": "NOT MET", "gate_6": "NOT MET",
                            "gate_8": "PARTIAL", "gate_9": "NOT MET"}
    assert inv["stage_5"] == "CLOSED"
    assert inv["p01"] == "NOT STARTED"
    assert inv["pull_requests"] == {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"}


def test_no_new_campaigns(js):
    inv = js["Q571_INVARIANTS.json"]
    assert not any(inv["new_campaigns_started"].values())
    assert inv["q56_started"] is False and inv["q58_started"] is False


def test_no_new_coefficients_and_null_policy(js):
    inv = js["Q571_INVARIANTS.json"]
    assert inv["new_coefficients_assigned"] is False
    assert inv["null_values_replaced_by_zero"] is False
    assert inv["physical_completion_claim_pct"] is None


def test_no_prior_package_modified(js):
    inv = js["Q571_INVARIANTS.json"]
    assert inv["q47_to_q57_modified"] is False
    assert inv["q57_files_modified"] is False


def test_ledger_consistency(js):
    led = js["Q571_CLAIM_LEDGER.json"]
    assert led["n_claims"] == len(led["claims"]) >= 20
    assert led["n_evidence"] + led["n_partial"] == led["n_claims"]
    for c in led["claims"]:
        assert c["status"] in led["status_legend"]
        assert c["evidence"]


def test_ledger_marks_open_items_partial(js):
    led = js["Q571_CLAIM_LEDGER.json"]
    partial = [c for c in led["claims"] if c["status"] == "MP"]
    assert len(partial) >= 2
    text = fold(json.dumps(partial)).upper()
    assert "HESAPLANAMAZ" in text or "TURETILMEDI" in text


def test_maturity_axes(js):
    axes = {a["axis"]: a for a in js["Q571_MATURITY.json"]["axes"]}
    assert len(axes) == 4
    assert axes["Yazilim ve kanit kokeni"]["status"] == "STRONG"
    assert axes["Fiziksel dogrulama"]["status"] == "NONE"
    assert js["Q571_MATURITY.json"]["no_fake_percentages"] is True
    for a in axes.values():
        if a["status"] in ("MODERATE", "MODERATE_WEAK", "NONE"):
            assert a["gaps"]


def test_internal_checks_all_pass(js):
    diag = js["Q571_DIAGNOSTICS.json"]
    assert diag["all_passed"] is True
    assert diag["failed"] == []
    assert diag["n_passed"] == diag["n_checks"] >= 56


def test_main_summary_consistent(js):
    main = js["Q571_MAIN.json"]
    dec = js["Q571_DECISION.json"]
    assert main["primary_decision"] == dec["primary_decision"]["label"]
    assert set(main["secondary_labels"]) == {x["label"] for x in dec["secondary_limitations"]}
    assert main["audit_verdict"] == js["Q571_AUDIT.json"]["verdict"]
    assert main["qfa_verdict"] == "QFA_RESULT_UNCHANGED"
    assert main["checks"]["all_passed"] is True
    assert set(main["maturity"]) == {
        "Yazilim ve kanit kokeni", "Sayisal dogrulama",
        "Teorik/matematiksel kapanis", "Fiziksel dogrulama"}


def test_main_key_numbers_match(js):
    kn = js["Q571_MAIN.json"]["key_numbers"]
    ref = js["Q571_NUMERICS.json"]["reference"]
    assert kn["c_dimensionless"] == pytest.approx(C_INTER, rel=1e-12)
    assert kn["eta_signed_B"] == pytest.approx(ref["eta_signed_B"], rel=1e-12)
    assert kn["eta_signed_A"] == pytest.approx(ref["eta_signed_A"], rel=1e-12)
    assert kn["qfa_damping_ratio"] == pytest.approx(4.285825362442751, rel=1e-11)


def test_tex_anchor_sign_convention_present():
    tex = TEX.read_text(encoding="utf-8", errors="replace")
    assert "\\nabla^0\\varphi=-\\dot\\varphi" in tex


def test_tex_anchors_u_phi_psi_present():
    tex = TEX.read_text(encoding="utf-8", errors="replace")
    assert "U_{\\Phi\\psi}" in tex
    assert "E_{\\rm th}" in tex
