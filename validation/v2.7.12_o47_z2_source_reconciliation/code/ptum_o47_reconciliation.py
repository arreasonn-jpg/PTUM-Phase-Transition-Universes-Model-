#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""O4.7 — Z2-kirici boyut-5 operator ve kanonik kaynak mutabakati.

Bu modul YENI FIZIK URETMEZ, simulasyon/ODE calistirmaz, parametre eklemez.
Yaptigi is:

  * `main.tex` icindeki boyut-5 operatorun TAM yazili bicimini satir numarasiyla
    cikarir ve alan icerigini (psi kuvveti, Higgs carpani, boyut) cozumler,
  * operatorun psi Euler-Lagrange denklemine katkisini adim adim turetir ve
    isaret konvansiyonunu sayisal olarak dogrular (ODE cozmeden),
  * "Z2 simetrisi" / "psi=0'da kaynak yoklugu" / "psi=0 degismez altuzayi"
    kavramlarini ayri ayri kosullara baglar,
  * M0 / M1 / M2 model durumlarini alti kolonda raporlar,
  * O4.6 kararini tek bir etiketle yeniden degerlendirir,
  * O4.6 testlerinin CI kapsamini workflow dosyasi + API anlik goruntusu uzerinden
    muhasebeler; dogrudan log kaniti alinamadigini acikca kaydeder.

Bagimliliklar: yalnizca Python standart kutuphanesi.
Yeniden uretim: python3 validation/v2.7.12_o47_z2_source_reconciliation/code/ptum_o47_reconciliation.py
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[3]
PKG = ROOT / "validation/v2.7.12_o47_z2_source_reconciliation"
TEX = ROOT / "main.tex"
O45 = ROOT / "validation/v2.7.10_o45_scientific_closure"
O46 = ROOT / "validation/v2.7.11_o46_psi_seed_admissibility"
P01 = ROOT / "validation/v2.7.1_inventory_audit/P01_PREREGISTRATION_v1.0.json"
SIM = ROOT / "ptum_task1_simulation.py"
WORKFLOW = ROOT / ".github/workflows/ptum-scientific-tests.yml"
O46_TEST = ROOT / "tests/test_ptum_o46_admissibility.py"
RAW = PKG / "raw"

SCHEMA = "ptum.o47/v1.0"
MANIFEST_NAME = "O47_SHA256_MANIFEST.txt"

# Donmus kimlikler
O46_COMMIT = "2d19580"          # kisa kimlik (raporlarda)
O46_PARENT = "909f72e"
TEX_SHA256 = "0d326d5ed388a3bd536a5f8d9d88607eea71ce4f55a1a5f6f836397d0b887daa"
SIM_SHA256 = "c957bbe5aa51eb380247a960e57f358824b849d5229bb9d718be13a12a9974a9"
PREREG_SHA256 = "e384e6f1a3ab015db298aff2267b68a6d5813aead496c48f291ad4270f5f375d"
O46_MANIFEST_ENTRIES = 19
O45_MANIFEST_ENTRIES = 34
O46_TEST_COUNT = 67

GATE_STATUS = {"Gate 5": "NOT MET", "Gate 6": "NOT MET", "Gate 8": "PARTIAL", "Gate 9": "NOT MET"}
STAGE_5 = "CLOSED"
P01_STATUS = "NOT STARTED"
PR_STATE = {"#36": "OPEN", "#37": "DRAFT"}

LABELS = {
    "MP": "MATHEMATICALLY_PROVEN",
    "NR": "NUMERICALLY_REPRODUCED",
    "AD": "ANALYTICALLY_DERIVED",
    "CS": "CONDITIONALLY_SUPPORTED",
    "UNRESOLVED": "UNRESOLVED",
    "RETRACTED": "RETRACTED",
}
ARM_SCOPES = ("PRIMARY", "CONTROL", "BOTH", "DENKLEM_DUZEYI")
MODEL_CASES = ("M0", "M1", "M2")
REVIEW_VERDICTS = ("CONFIRMED_NOT_ADMISSIBLE", "CONFIRMED_NOT_ADMISSIBLE_WITH_SYMMETRY_BREAKING",
                   "CONDITIONAL_ON_Cf", "REQUIRES_MODEL_SPECIFICATION", "RETRACTED")


# --------------------------------------------------------------------- yardimci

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


def read_txt_manifest(path: pathlib.Path) -> list[dict]:
    """O4.6 bicimindeki '<sha256>  <goreli yol>' manifestini okur."""
    out = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        if not ln.strip() or ln.startswith("#"):
            continue
        h, rel = ln.split("  ", 1)
        out.append({"path": rel.strip(), "sha256": h.strip()})
    return out


def tex_lines() -> list[str]:
    return TEX.read_text(encoding="utf-8").splitlines()


def anchor_line(lines: list[str], needle: str) -> int:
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


# ------------------------------------------------------- §2 operator kaynak haritasi

OPERATOR_SPECS = [
    ("O47-S01", "reheating_lagrangian", r"\mathcal{L}_{\rm rh} &= -\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", 0, 2,
     [r"\mathcal{L}_{\rm rh}", r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}", r"-\frac{1}{2}g_{\psi H}\psi^2 H^\dagger H"],
     "Sektor ayrismasi: boyut-5 fermiyon operatoru ve Higgs portali"),
    ("O47-S02", "operator_definition", r"\mathcal{O}_{\rm SM}={}&", 0, 7,
     [r"\bar Q_L C_d H d_R", r"\bar Q_L C_u\widetilde H u_R", r"\bar L_L C_e H e_R",
      r"\mathcal{L}_{\psi{\rm SM}}^{(5)}", r"-\frac{\psi}{\Lambda}\mathcal{O}_{\rm SM}"],
     "Operatorun tam tanimi ve L^(5)"),
    ("O47-S03", "wilson_coefficients", r"where $C_{u,d,e}$ are dimensionless flavour matrices and", 0, 1,
     [r"$C_{u,d,e}$", "dimensionless flavour matrices", r"\widetilde H=i\sigma_2H^*"],
     "Wilson katsayilarinin boyutu"),
    ("O47-S04", "broken_phase_form", r"y^S_{\psi f}&=\frac{c^S_{fi}v}{\sqrt{2}\Lambda},\\", 4, 2,
     [r"y^S_{\psi f}", r"y^P_{\psi f}", r"\frac{c^S_{fi}v}{\sqrt{2}\Lambda}", r"\gamma_5"],
     "EWSB sonrasi tek-flavor bicimi"),
    ("O47-S05", "pseudoscalar_vanishing", r"In a CP-even equilibrium ensemble the pseudoscalar one-point function", 0, 4,
     [r"$\langle\bar f i\gamma_5 f\rangle_T$ vanishes", r"$y^S_{\psi f}$"],
     "CP-even toplulukta pseudoskalar bir-nokta fonksiyonu"),
    ("O47-S06", "z2_breaking_operator", r"dimension-five fermion operator is odd in $\psi$ and breaks that", 1, 3,
     ["dimension-five fermion operator is odd", "breaks that", "even", "odd"],
     "Operatorun psi-paritesi ve Z2 kirilmasi"),
    ("O47-S07", "bias_not_assumed", r"the two-vacuum bias and domain-wall evolution must therefore be", 1, 1,
     ["must therefore be", "calculated rather than assumed"],
     "Bias'in hesaplanmasi gerektigi beyani"),
    ("O47-S08", "not_renormalizable", r"it is not a renormalizable chiral-SM interaction", 0, 0,
     ["not a renormalizable chiral-SM interaction"],
     "Operatorun renormalize edilemez oldugu beyani"),
    ("O47-S09", "z2_symmetry_structure", r"symmetry \(\psi\to-\psi\). In the full EFT it is explicitly broken when any", 2, 2,
     [r"\mathbb{Z}_2", r"\psi\to-\psi", r"C_f\ne0"],
     "Simetri yapisi: skaler kesimde tam, tam EFT'de kirilmis"),
    ("O47-S10", "defect_sector_breaking", r"fermion-Higgs operator introduced below explicitly breaks the", 2, 3,
     ["explicitly breaks the", r"$\psi$ reflection"],
     "Defekt sektoru baglaminda acik kirilma"),
    ("O47-S11", "bias_undetermined", r"The renormalized vacuum bias and wall lifetime are not determined by", 0, 0,
     ["renormalized vacuum bias and wall lifetime are not determined"],
     "Renormalize vakum bias'inin belirlenmemis oldugu beyani"),
    ("O47-S12", "thermal_bias_not_prediction", r"not a prediction of the PTUM bias", 2, 0,
     ["not a prediction of the PTUM bias"],
     "Termal bias tahmin degildir"),
    ("O47-S13", "sm_source_neglected", r"zero-field solution remains an exact classical solution", 2, 2,
     ["SM source operator", "neglected", "zero-field solution remains an exact classical solution"],
     "psi=0 cozumunun gecerlilik kosulu: SM kaynagi ihmal edilir"),
    ("O47-S14", "coefficients_not_fixed", r"coefficients $C_f$, cutoff $\Lambda$, Higgs-portal coupling", 1, 3,
     ["$C_f$", r"$\Lambda$", r"$g_{\psi H}$", "not fixed", "no PTUM benchmark value is assigned"],
     "C_f, Lambda ve g_psiH sabitlenmemistir"),
    ("O47-S15", "homogeneous_code_scope", r"not imply that the present homogeneous code evolves the Higgs or", 1, 1,
     ["do", "not imply", "homogeneous code evolves the Higgs or"],
     "Homojen kodun Higgs/fermiyon alanlarini evrilmedigi"),
    ("O47-S16", "cross_interaction_even", r"\mathcal{L}_{\rm int}^{\psi\Phi}", 1, 1,
     [r"\mathcal{L}_{\rm int}^{\psi\Phi}", r"\Phi^2", r"\psi^2"],
     "psi-Phi capraz etkilesimi psi'de cift"),
    ("O47-S17", "higgs_portal_even", r"The scalar portal is specified as the gauge-invariant operator", 0, 3,
     [r"-\tfrac12g_{\psi H}\psi^2H^\dagger H", "forbids a single", r"$\psi\mapsto-\psi$"],
     "Higgs portali psi'de cift"),
    ("O47-S18", "bias_parameterization", r"\frac{2\mu_{\rm eff}^3}", 9, 0,
     [r"V_{\rm bias}=-\epsilon_{\rm bias}\psi", r"\epsilon_{\rm crit}"],
     "V_bias = -eps psi parametrelendirmesi"),
    ("O47-S19", "interaction_inventory", r"The following lines identify the interaction terms already included", 0, 1,
     ["interaction terms already included", r"\mathcal{L}_{\rm full}"],
     "Etkilesim terimlerinin envanteri (ikinci kez eklenmez)"),
]


def operator_map() -> dict:
    lines = tex_lines()
    entries, missing = [], []
    for sid, kind, needle, back, fwd, tokens, note in OPERATOR_SPECS:
        line = anchor_line(lines, needle)
        start = max(1, line - back)
        stop = min(len(lines), line + fwd)
        span = lines[start - 1:stop]
        text = "\n".join(span)
        absent = [t for t in tokens if t not in text]
        if absent:
            missing.append({"id": sid, "line": line, "missing_tokens": absent})
        entries.append({
            "id": sid, "kind": kind, "file": "main.tex", "line": line, "span": [start, stop],
            "span_note": note, "text": text, "required_tokens": tokens,
            "tokens_ok": not absent,
        })
    by_kind = {e["kind"]: e for e in entries}
    return {
        "purpose": "boyut-5 operatorun ve Z2 beyanlarinin satir numarali kaynak haritasi",
        "tex_sha256": sha256_file(TEX),
        "tex_lines": len(lines),
        "n_entries": len(entries),
        "entries": entries,
        "all_tokens_ok": not missing,
        "missing_tokens": missing,
        "key_lines": {k: by_kind[k]["line"] for k in sorted(by_kind)},
    }


# ------------------------------------------------------ §2b operator cozumlemesi

def operator_anatomy(smap: dict) -> dict:
    """Yazili operatorun alan icerigi ve boyut muhasebesi (yalnizca metindeki ifadeler)."""
    return {
        "purpose": "operatorun tam bicimi, alan kuvvetleri ve boyut muhasebesi",
        "lagrangian": {
            "expression": "L_rh = -(psi/Lambda) O_SM - (1/2) g_psiH psi^2 H^dagger H",
            "source": f"main.tex:{smap['key_lines']['reheating_lagrangian']}",
            "psi_power": {"dim5_term": 1, "higgs_portal_term": 2},
        },
        "operator": {
            "expression": "O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
            "source": f"main.tex:{smap['key_lines']['operator_definition']}",
            "field_powers": {
                "psi": 0,
                "higgs_H": 1,
                "quark_bilinear": 1,
                "lepton_bilinear": 1,
                "derivatives": 0,
            },
            "dimension": {"O_SM": 4, "psi/Lambda": 1, "total": 5,
                          "check": "dim(psi)=1, dim(Lambda)=1, dim(O_SM)=4 -> toplam 5"},
            "gauge_invariance": "psi gercek SM gauge singlet; O_SM gauge-invariant (main.tex:2144-2148)",
            "hermitian": "h.c. terimi dahil edildigi icin gercek",
        },
        "wilson_coefficients": {
            "symbol": "C_{u,d,e} (ve tek-flavor bazda C_{f,ii} = c^S_{fi} + i c^P_{fi})",
            "dimension": "boyutsuz (main.tex:2157 'dimensionless flavour matrices')",
            "values": "VERILMEMIS",
            "source": f"main.tex:{smap['key_lines']['wilson_coefficients']}, {smap['key_lines']['coefficients_not_fixed']}",
            "canonical_value": None,
            "statement": "Metin hicbir sayisal C_f degeri vermez; 'not fixed' der (main.tex:2827-2830).",
        },
        "cutoff": {
            "symbol": "Lambda",
            "dimension": "1 (kutle)",
            "value": "VERILMEMIS",
            "source": f"main.tex:{smap['key_lines']['coefficients_not_fixed']}",
        },
        "broken_phase_form": {
            "expression": "L_psi f = -psi fbar (y^S_psi f + i y^P_psi f gamma_5) f, y^S = c^S_fi v/(sqrt2 Lambda)",
            "source": f"main.tex:{smap['key_lines']['broken_phase_form']}",
            "requires": ["elektrozayif simetri kirilmis faz (v != 0)", "tek-flavor kutle bazisi",
                         "diyagonal C_f"],
            "pseudoscalar": "CP-even toplulukta <fbar i gamma5 f>_T = 0 -> yalnizca y^S kalir "
                            f"(main.tex:{smap['key_lines']['pseudoscalar_vanishing']})",
        },
        "psi_parity": {
            "dim5_term": "TEK (psi^1) -> Z2 altinda isaret degistirir",
            "higgs_portal_term": "CIFT (psi^2) -> Z2 altinda degismez",
            "verdict": "Boyut-5 terim psi -> -psi altinda ISARET DEGISTIRIR; eylem Z2-simetrik DEGILDIR.",
            "source": f"main.tex:{smap['key_lines']['z2_breaking_operator']}",
            "textual": "'dimension-five fermion operator is odd in psi and breaks that symmetry'",
        },
        "when_operator_vanishes": {
            "conditions": [
                "C_{u,d,e} = 0 (tum Wilson katsayilari sifir) -> O_SM terimi yok",
                "Lambda -> sonsuz (operator dekuple olur)",
                "elektrozayif simetrik fazda <H> = 0 -> O_SM'in agac-duzeyi beklentisi sifir "
                "(her monomial TEK Higgs icerir)",
                "Higgs ve fermiyon alanlari dinamik degilse (main.tex:2131) ve beklenti degerleri sifirsa",
            ],
            "note": "Metin C_f ve Lambda degerlerini vermedigi icin ilk iki kosulun saglanip saglanmadigi BILINMEZ.",
        },
        "effective_in_action": {
            "present_in_manuscript_action": True,
            "why": ("L_rh, L_full'un parcasi olarak yazilmistir (main.tex:2136-2142: 'already included ... "
                    "not to be added a second time'); ancak (i) katsayilar sabitlenmemis, (ii) homojen kod "
                    "Higgs/fermiyon alanlarini evrilmez (main.tex:2131)."),
            "in_scalar_sector_L0": False,
            "note": "O4.6'nin denetledigi L_PTUM^(0) skaler sektorunde bu operator YOKTUR.",
        },
    }


# ------------------------------------------------- §3 Euler-Lagrange turetimi

def el_derivation() -> dict:
    """Boyut-5 terimin psi EOM katkisi: adim adim turetme + isaret dogrulamasi."""
    # L_int = -(psi/Lambda) O_SM  =>  dL_int/dpsi = -O_SM/Lambda
    # Yazili EL (main.tex:452-460): L = -1/2 (d phi)^2 - V  =>  (1/sqrt-g) d_mu(...) - dV/dphi = 0
    # FRW homojen:  ddot phi + 3H dotphi + dV_tot/dphi = 0
    # V_tot = V(psi) + (psi/Lambda) <O_SM>  =>  dV_tot/dpsi = V'(psi) + <O_SM>/Lambda
    steps = [
        {"step": 1, "statement": "L_int = -(psi/Lambda) O_SM", "source": "main.tex:2154-2155"},
        {"step": 2, "statement": "dL_int/dpsi = -O_SM/Lambda",
         "note": "psi'ye gore turev; O_SM psi icermez (psi^0)"},
        {"step": 3, "statement": "V_tot(psi) = V_act(psi) + (psi/Lambda) <O_SM>",
         "note": "ortalama-alan duzeyinde; <O_SM> bir kaynak beklentisidir"},
        {"step": 4, "statement": "dV_tot/dpsi = V_act'(psi) + <O_SM>/Lambda"},
        {"step": 5, "statement": "psi EOM: ddot psi + 3H dot psi + dV_tot/dpsi = 0",
         "source": "main.tex:452-460 (genel EL) + 418-422 (FRW bicimi)"},
        {"step": 6, "statement": "=> ddot psi + 3H dot psi + m_eff^2 psi + lambda_psi psi^3 + <O_SM>/Lambda = 0"},
        {"step": 7, "statement": "psi=0'da kalan terim: <O_SM>/Lambda"},
        {"step": 8, "statement": "einstein: V_bias = -eps_bias psi (main.tex:1189) ile karsilastirilirsa "
                                "eps_bias = -<O_SM>/Lambda"},
    ]
    # Isaret konvansiyonu dogrulamasi (sayisal, ODE yok): L(psi) = -(psi/L) A
    Lam = 3.0
    residuals = []
    for A in (1.0, -2.5, 0.0):
        h = 1e-6
        L = lambda p: -(p / Lam) * A          # L_int = -(psi/Lambda) A
        dL = (L(h) - L(-h)) / (2 * h)          # dL_int/dpsi = -A/Lambda
        residual = dL + A / Lam                # 0 beklenir
        residuals.append({"A": A, "dL_dpsi_measured": dL, "dL_dpsi_expected": -A / Lam,
                          "potential_slope_dU_dpsi": -dL, "eom_source_term": -dL,
                          "abs_diff": abs(residual)})
    return {
        "purpose": "boyut-5 operatorun psi Euler-Lagrange katkisi (sembolik adimlar + isaret dogrulamasi)",
        "sign_convention_note": ("L = -1/2 (d psi)^2 - V_act(psi) - (psi/Lambda) O_SM yazimiyla EL denklemi "
                                 "psi'' + 3H psi' + V_act'(psi) + <O_SM>/Lambda = 0 verir; yani EOM'e EKLENEN "
                                 "kaynak terimi +<O_SM>/Lambda'dir."),
        "convention": {
            "general_EL": "(1/sqrt(-g)) d_mu( sqrt(-g) g^{mu nu} d_nu phi ) - dV/dphi = 0",
            "source": "main.tex:452-460",
            "frw_homogeneous": "ddot phi + 3H dotphi + dV/dphi = 0",
        },
        "steps": steps,
        "source_term": {
            "expression": "<O_SM>/Lambda",
            "psi_dependence": "YOK (psi^0): psi'den BAGIMSIZ kaynak",
            "statistically": "sifir olmayan deger icin <O_SM> != 0 gerekir",
        },
        "sign_check": {
            "method": "L(psi) = -(psi/Lambda)A uzerinde merkezi fark turevi (h=1e-6); ODE cozulmedi",
            "cases": residuals,
            "max_abs_diff": max(r["abs_diff"] for r in residuals),
            "consistent": all(r["abs_diff"] < 1e-9 for r in residuals),
        },
        "evaluations": {
            "1_at_psi_zero": {
                "answer": "SFIR DEGIL (genel halde)",
                "math": "dV_tot/dpsi |_{psi=0} = <O_SM>/Lambda",
                "consequence": "psi=0 artik duragan nokta degildir; kaynak <O_SM>/Lambda'dir",
                "condition_to_vanish": "<O_SM> = 0 veya C_f = 0 veya Lambda -> sonsuz",
            },
            "2_homogeneous_background": {
                "answer": "SFIR DEGIL (homojen <O_SM>(t) icin)",
                "math": "dV_tot/dpsi = V_act'(psi) + <O_SM>(t)/Lambda ; homojen arka planda kaynak homojendir",
                "note": "Homojen bir arka planda kaynak homojendir; kuculten bir faktor yoktur.",
            },
            "3_spatially_varying_Phi": {
                "answer": "PHI'DEN BAGIMSIZ: gradyan bastirmasi YOK",
                "math": "O_SM, Phi icermez -> d/dPhi [(psi/Lambda)<O_SM>] = 0",
                "note": ("Phi'nin uzaysal degisimi kaynagi degistirmez; kaynak SM sektorunun "
                         "durumuna (Higgs VEV'i, fermiyon kondensati) baglidir. <O_SM> uzaysal "
                         "degisirse kaynak da uzaysal degisir (defekt agi)."),
            },
            "4_linear_psi_source": {
                "answer": "EVET: potansiyelde LINEER psi terimi (tadpole)",
                "math": "V_tot = V_act(psi) + (psi/Lambda)<O_SM>  (psi^1 tadpole); V_bias = -eps psi ile eps = -<O_SM>/Lambda",
                "distinction": ("'psi ile orantili' (kutle terimi) DEGILDIR; 'psi'nin BIRINCI kuvveti' "
                                "olarak lineerdir, yani psi=0'da kaynak uretir."),
            },
            "5_z2_broken_but_psi0_invariant": {
                "answer": "HAYIR: tadpole varsa psi=0 degismez altuzay DEGILDIR",
                "math": ("psi=0'da dV_tot/dpsi = <O_SM>/Lambda != 0 -> TEK COZUM degil; minimum "
                         "psi_* = -<O_SM>/(Lambda m_eff^2) + O(psi^3)"),
                "conditional": "Ancak <O_SM> = 0 ise (ornegin elektrozayif simetrik fazda <H> = 0) "
                               "psi=0 degismezligi KORUNUR.",
                "textual_support": "main.tex:719-720: 'with the expectation value of the SM source operator neglected, the zero-field solution remains an exact classical solution'",
            },
        },
        "dimension_check": {
            "tadpole_term": "(psi/Lambda)<O_SM>: dim 1 - 1 + 4 = 4  -> Lagrangian boyutu ile uyumlu",
            "psi_star": "psi_* = -<O_SM>/(Lambda m_eff^2): dim 4 - (1 + 2) = 1  -> psi boyutu ile uyumlu",
            "note": "Boyut muhasebesi tutarlidir; sayisal deger URETILMEMISTIR.",
        },
        "no_number_produced": {
            "statement": ("<O_SM>, C_f ve Lambda degerleri verilmedigi icin psi_* ve eps_bias icin SAYISAL "
                          "deger hesaplanmamistir; bu pakette hicbir simulasyon veya ODE cozumu yapilmaz."),
            "true": True,
        },
        "polynomial_view": {
            "psi_degrees": {"0": "<O_SM>/Lambda", "1": "ddot psi + 3H dot psi + m_eff^2 psi",
                            "3": "lambda_psi psi^3"},
            "degree_zero_terms": ["<O_SM>/Lambda"],
            "source_exists": True,
            "odd_in_psi": False,
            "note": "psi-polinomu TEK degildir: derece-0 terim Z2'yi kiran kaynagin kendisidir.",
        },
    }


# ---------------------------------------- §4 uc kavramin ayrilmasi (kosullu)

def concept_separation(el: dict, anat: dict) -> dict:
    return {
        "purpose": "Z2 simetrisi / kaynak yoklugu / degismez altuzay kavramlarinin ayrilmasi",
        "concepts": [
            {
                "id": "C1_SYMMETRY",
                "name": "Eylemin Z2 simetrisi",
                "statement": ("L skaler kesimde psi -> -psi altinda degismezdir; boyut-5 terim "
                              "eklendiginde eylem Z2-simetrik DEGILDIR (psi^1 terimi)."),
                "status": "KIRILMIS (boyut-5 terim etkinse) / TAM (yalnizca skaler kesim)",
                "independent_of": "psi=0'in cozum olup olmamasi",
            },
            {
                "id": "C2_NO_SOURCE",
                "name": "psi=0 noktasinda kaynak bulunmamasi",
                "statement": "psi EOM'de psi-bagimsiz (derece-0) terim yok",
                "condition": "O_SM terimi yoksa veya <O_SM> = 0 ise saglanir; aksi halde saglanmaz",
                "status_conditional": True,
            },
            {
                "id": "C3_INVARIANT_SUBSPACE",
                "name": "Tam klasik dinamikte psi=0 altuzayinin degismezligi",
                "statement": ("psi=0 bir CoZUM ise ve teklik gecerliyse altuzay degismezdir "
                              "(ODE: Picard-Lindeloef; PDE: yerel iyi-konululuk + enerji yontemleri)"),
                "conditions": [
                    "psi-bagimsiz kaynak terimi YOK (derece-0 terim yok)",
                    "katsayilar (m_eff^2(Phi), H) sonlu ve Lipschitz",
                    "ilk veri psi(x,t0) = 0, dot psi(x,t0) = 0",
                ],
                "status_m0": "SAGLANIR (skaler kesim)",
                "status_m1": "SAGLANMAZ (tadpole varsa psi=0 cozum bile degildir)",
            },
        ],
        "implication": {
            "z2_broken_without_source": ("Z2 kiran bir terim psi=0'da kaynak URETMEYEBILIR (ornegin psi^2 "
                                         "veya psi^4 ile cift terimler). Bu halde eylem simetrik degildir ama "
                                         "psi=0 degismezliği korunur."),
            "this_operator": ("Boyut-5 terim psi^1 ile lineer oldugundan hem Z2'yi kirar HEM DE <O_SM> != 0 "
                              "iken psi=0'da kaynak uretir; ikisi burada AYNI terimden gelir (tadpole)."),
            "dimension5_is_the_exception": True,
        },
        "ode_pde_caveat": ("ODE teklik argumani dogrudan PDE kaniti olarak SUNULMAZ. Uzaysal halde "
                           "psi=0'in cozum oldugu dogrudan yerine konarak gosterilir (gradyan terimi ve "
                           "Phi kaynagi psi=0'da sifirdir); degismezlik icin PDE iyi-konululuk kosullari "
                           "quiet ayrica gerekir ve bu pakette kanitlanmamistir."),
        "regularity_requirements": [
            "m_eff^2(Phi(t,x)) sonlu ve sinirli",
            "H(t) sonlu (FRW)",
            "psi-bagimsiz kaynak yok (M0) veya <O_SM> = 0",
        ],
        "verdict": {
            "M0": "psi=0 DEGISMEZ ALTUZAY",
            "M1": "psi=0 altuzay DEGIL (tadpole); tek-cozum ozelligini yitirir",
            "M2": "KARAR VERILEMEZ (C_f ve <O_SM> bilinmiyor)",
        },
    }


# ---------------------------------------------------- §5 uc model durumu matrisi

def model_cases(anat: dict, el: dict) -> dict:
    cases = [
        {
            "id": "M0",
            "name": "Kanonik etkin operator yok",
            "definition": "C_f = 0 veya operator etkin eylemde bulunmuyor (yalnizca L_PTUM^(0) skaler sektoru)",
            "z2_status": "Skaler kesimde TAM (psi -> -psi)",
            "source_at_psi_zero": "YOK (derece-0 terim yok)",
            "homogeneous_invariance": "KORUNUR",
            "full_classical_invariance": "KORUNUR (denklem duzeyi; PDE iyi-konululuk kosullari saglanirsa)",
            "physical_seed_production": "YOK",
            "effect_on_o46": "O4.6 karari AYNEN GECERLI (NOT_ADMISSIBLE_IN_CURRENT_MODEL)",
            "textual_basis": "main.tex:2136-2142 (L_rh dislanir), 418-422, 5175-5182",
            "is_canonical_o46_scope": True,
        },
        {
            "id": "M1",
            "name": "Boyut-5 operator etkin",
            "definition": "C_f != 0 ve operator eylemde; <O_SM> != 0 (kirilmis faz / Higgs kondensati)",
            "z2_status": "KIRILMIS (psi^1 terimi)",
            "source_at_psi_zero": "<O_SM>/Lambda  != 0",
            "homogeneous_invariance": "KAYBOLUR (tadpole homojendir)",
            "full_classical_invariance": "KAYBOLUR: psi=0 cozum degildir; minimum psi_* != 0",
            "physical_seed_production": ("VAR (klasik, deterministik): psi_* = -<O_SM>/(Lambda m_eff^2) "
                                         "+ kuvartik duzeltme; buyuklugu C_f, Lambda ve <O_SM>'a bagli"),
            "effect_on_o46": ("O4.6'nin degismez-altuzay iddiasi L_PTUM^(0) ile sinirlanmalidir; "
                              "karar bu durumda 'kosullu' hale gelir"),
            "textual_basis": "main.tex:2154-2155, 2181-2184, 1189",
            "is_canonical_o46_scope": False,
        },
        {
            "id": "M2",
            "name": "Katsayi veya kapsam belirsiz",
            "definition": "Metin C_f, Lambda ve <O_SM>'in degereini vermiyor (fiilen yazili durum)",
            "z2_status": "BELIRSIZ: terim yazili (psi^1) ama C_f = 0 olup olmadigi bilinmiyor",
            "source_at_psi_zero": "BELIRSIZ: <O_SM>/Lambda (deger hesaplanamaz)",
            "homogeneous_invariance": "BELIRSIZ",
            "full_classical_invariance": "BELIRSIZ",
            "physical_seed_production": "HESAPLANAMAZ",
            "effect_on_o46": "Kesin fiziksel hukum VERILMEZ; karar 'kosullu' olarak kaydedilir",
            "textual_basis": "main.tex:2827-2830 ('not fixed', 'no PTUM benchmark value is assigned'), 1153",
            "is_canonical_o46_scope": False,
            "missing_inputs": [
                {"id": "MI-1", "item": "C_{u,d,e} Wilson katsayilari (deger ve flavor yapisi)", "status": "MISSING_INPUT"},
                {"id": "MI-2", "item": "Lambda cutoff degeri", "status": "MISSING_INPUT"},
                {"id": "MI-3", "item": "<O_SM> renormalize beklentisi ve faz (EW kirilmis/simetrik)", "status": "MISSING_INPUT"},
                {"id": "MI-4", "item": "g_psiH Higgs-portal katsayisi", "status": "MISSING_INPUT"},
                {"id": "MI-5", "item": "ilgili devirdeki termal gecmis (kirilmis faz mi?)", "status": "MISSING_INPUT"},
            ],
        },
    ]
    cols = ["z2_status", "source_at_psi_zero", "homogeneous_invariance",
            "full_classical_invariance", "physical_seed_production", "effect_on_o46"]
    return {
        "purpose": "uc model durumunun alti kolonda karsilastirilmasi",
        "cases": cases,
        "columns": cols,
        "n_cases": len(cases),
        "present_day_status": ("Yazili modelin durumu M2'dir: operator EFT'de yazili, katsayilar "
                               "sabitlenmemis. O4.6'nin denetledigi kanonik skaler sektor ise M0'dir."),
        "note": ("M0 ve M1 ayni eylemin iki farkli kapsamidir; M2 bunlarin hangisinin gecerli "
                 "oldugunun metinden belirlenemedigi durumdur."),
    }


# ------------------------------------- §6 O4.6 kararinin yeniden degerlendirilmesi

def review() -> dict:
    return {
        "purpose": "O4.6 kararinin Z2/boyut-5 gerilimi karsisinda yeniden degerlendirilmesi",
        "o46_verdict": "NOT_ADMISSIBLE_IN_CURRENT_MODEL",
        "verdict": "CONDITIONAL_ON_Cf",
        "allowed_verdicts": list(REVIEW_VERDICTS),
        "one_line": ("O4.6 karari skaler kanonik sektor (M0) icin AYNEN gecerlidir; boyut-5 operator "
                     "etkinse (C_f != 0 ve <O_SM> != 0) psi=0 degismezligi kaybolur ve karar C_f'ye "
                     "kosullu hale gelir. Katsayilar yazili olmadigindan kesin fiziksel hukum verilmez."),
        "why_not_confirmed_plain": ("Operator psi=0'da gercekten kaynak uretir (tadpole); bu nedenle "
                                    "'degismez altuzay' ifadesi tum EFT icin oldugu gibi korunamaz."),
        "why_not_retracted": ("O4.6'nin denetledigi L_PTUM^(0) skaler sektorunde sonuc dogrudur ve "
                              "metin psi=0 cozumunun gecerliligini zaten 'SM kaynagi ihmal edilirse' "
                              "kosuluna baglar (main.tex:719-720)."),
        "why_not_simply_requires_specification": ("Mekanizma tam olarak belirlidir (tadpole = <O_SM>/Lambda); "
                                                  "belirsiz olan yalnizca katsayi degeridir. Bu nedenle karar "
                                                  "'C_f'ye kosullu' olarak ifade edilir; M2 girdileri ayrica "
                                                  "MISSING_INPUT olarak listelenir."),
        "scope_correction": {
            "o46_claim": "O46-L07: 'psi=0 ... tam klasik dinamiğin DEGISMEZ ALTUZAYIDIR'",
            "refined": ("'psi=0, L_PTUM^(0) skaler sektorunun tam klasik dinamiginde, <O_SM> ihmal "
                        "edildiginde (veya C_f = 0 iken) DEGISMEZ ALTUZAYIDIR.'"),
            "o46_package_modified": False,
            "where_recorded": "O47 defteri (O47-L12) — O4.6 paketi salt-okunur kaldi",
        },
        "per_case": {
            "M0": {"o46_decision": "GECERLI", "verdict": "CONFIRMED_NOT_ADMISSIBLE"},
            "M1": {"o46_decision": "KOSULLU: skaler sektor icin gecerli, tam EFT icin degil",
                   "verdict": "CONDITIONAL_ON_Cf"},
            "M2": {"o46_decision": "KARAR VERILEMEZ", "verdict": "REQUIRES_MODEL_SPECIFICATION"},
        },
        "what_would_change_it": [
            {"id": "W-1", "change": "C_f = 0 oldugu gosterilirse", "result": "M0 -> CONFIRMED_NOT_ADMISSIBLE"},
            {"id": "W-2", "change": "C_f != 0 ve <O_SM> != 0 degeri verilirse",
             "result": "M1 -> psi tohumu VAR; O4.6 degismez-altuzay iddiasi o durum icin GECERSIZ"},
            {"id": "W-3", "change": "ilgili devirde EW simetrik faz (<H> = 0) gosterilirse",
             "result": "kaynak agac duzeyinde sifir -> M0'a doner"},
        ],
        "s1_status": ("S1 hala baslatilamaz: M0'da kaynak yok; M1'de kaynak katsayiye bagli ve "
                      "degerler verilmemis; M2'de karar verilemez. O4.6'nin "
                      "SUSPENDED_PENDING_PREREQUISITE durumu DEGISMEZ."),
        "gate_status_unchanged": dict(GATE_STATUS),
        "not_a_claim": [
            "'psi uretilemez' seklinde bir olanaksizlik iddiasi DEGILDIR.",
            "C_f icin herhangi bir deger VARSAYILMAMISTIR.",
            "Operatorun buyuklugu veya isareti hesaplanmamistir.",
            "Bu degerlendirme yeni bir fiziksel sonuc uretmez.",
        ],
    }


# ------------------------------------------------- §7 CI ve test kapsami denetimi

def parse_workflow(path: pathlib.Path) -> dict:
    """Workflow islerini ve YALNIZCA is-duzeyi kosullarini ayristirir (adim kosullari haric)."""
    text = path.read_text(encoding="utf-8")
    jobs_part = text.split("\njobs:\n", 1)[1] if "\njobs:\n" in text else ""
    headers = [(m.start(), m.group(1)) for m in re.finditer(r"^  ([a-z][a-z0-9-]*):\s*$", jobs_part, re.M)]
    jobs = []
    for idx, (pos, name) in enumerate(headers):
        end = headers[idx + 1][0] if idx + 1 < len(headers) else len(jobs_part)
        block = jobs_part[pos:end]
        pre = block.split("    runs-on:", 1)[0]          # baslik + if/needs satirlari
        m_if = re.search(r"^    if:\s*(.*?)(?=^    [a-z]|\Z)", block, re.M | re.S)
        cond = m_if.group(1) if m_if else ""
        m_needs = re.search(r"^    needs:\s*(\S+)", block, re.M)
        if "archive_present" in cond:
            gate = f"needs.{m_needs.group(1)}.outputs.archive_present == 'true'" if m_needs else "archive gate"
            always = False
        elif "full-grid-convergence-" in cond:
            gate = "yalnizca ptum/full-grid-convergence-* dali veya [FULL-SCAN] PR basligi"
            always = False
        elif "convergence-" in cond:
            gate = "yalnizca ptum/convergence-* dali veya [FULL-SCAN] PR basligi"
            always = False
        elif "full-scan-" in cond or "FULL-SCAN" in cond or "workflow_dispatch" in cond:
            gate = "yalnizca ptum/full-scan-* dali, [FULL-SCAN] PR basligi veya workflow_dispatch"
            always = False
        else:
            gate = "kosulsuz (is-duzeyi if yok; her zaman calisir)"
            always = True
        jobs.append({"name": name, "has_job_if": bool(m_if), "gate": gate, "always_runs": always,
                     "needs": m_needs.group(1) if m_needs else None})
    return {
        "n_jobs": len(jobs),
        "jobs": [j["name"] for j in jobs],
        "job_gates": {j["name"]: j["gate"] for j in jobs},
        "always_run_jobs": [j["name"] for j in jobs if j["always_runs"]],
        "conditional_jobs": [j["name"] for j in jobs if not j["always_runs"]],
        "pytest_commands": re.findall(r"^\s*run:\s*(.*pytest.*)$", text, re.M),
        "regression_command": "python -m pytest -q tests",
    }


def parse_check_durations(path: pathlib.Path) -> list[dict]:
    """`gh pr checks` ciktisindan (is, durum, sure, url) satirlarini ayristirir."""
    rows = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        parts = ln.split("\t")
        if len(parts) < 3:
            continue
        name, state, dur = parts[0], parts[1], parts[2]
        secs = 0
        for num, unit in re.findall(r"(\d+)([smh])", dur):
            secs += int(num) * {"s": 1, "m": 60, "h": 3600}[unit]
        rows.append({"job": name, "state": state, "duration_text": dur, "duration_s": secs,
                     "url": parts[3] if len(parts) > 3 else ""})
    return rows


def ci_accounting() -> dict:
    wf = parse_workflow(WORKFLOW)
    test_fns = re.findall(r"^def (test_[A-Za-z0-9_]+)\(", O46_TEST.read_text(encoding="utf-8"), re.M)
    run = read_json(RAW / "gh_run_52529033253.json")
    jobs = run["jobs"]
    pass_jobs = sorted(j["name"] for j in jobs if j["conclusion"] == "success")
    skip_jobs = sorted(j["name"] for j in jobs if j["conclusion"] == "skipped")
    log_err = (RAW / "ci_log_fetch_error.txt").read_text(encoding="utf-8")
    chk_path = RAW / "gh_pr37_checks_o47.txt"
    checks = parse_check_durations(chk_path) if chk_path.exists() else []
    sec_path = RAW / "gh_run_52533227027.json"
    sec_run = read_json(sec_path) if sec_path.exists() else None
    reg_chk = next((c for c in checks if c["job"] == "python-regression"), None)
    local_suite_s = 444.67
    secondary = None
    if sec_run is not None:
        sec_jobs = sec_run["jobs"]
        sec_secondary = {
            "source": "raw/gh_run_52533227027.json (gh run view --json jobs) + raw/gh_pr37_checks_o47.txt (gh pr checks)",
            "run_id": sec_run["databaseId"],
            "head_sha": sec_run["headSha"][:7],
            "event": sec_run["event"],
            "conclusion": sec_run["conclusion"],
            "n_jobs": len(sec_jobs),
            "n_success": sum(1 for j in sec_jobs if j["conclusion"] == "success"),
            "n_skipped": sum(1 for j in sec_jobs if j["conclusion"] == "skipped"),
            "check_run_durations": checks,
            "python_regression_duration_s": None if reg_chk is None else reg_chk["duration_s"],
            "local_full_suite_duration_s": local_suite_s,
            "duration_ratio": None if reg_chk is None else round(reg_chk["duration_s"] / local_suite_s, 3),
            "interpretation": ("python-regression suresi yerel tam dizin pytest suresiyle ayni mertebede; "
                               "dakikalar mertebesinde bir is, tam dizin toplamasinin kostugunu gosterir. "
                               "Yine de pytest'in kendi ozet satiri (ornegin '1186 passed') ALINAMAMISTIR; "
                               "sayim iddiasi kanitlanmis degildir."),
            "covers_commit": "cf8186d (O4.7); O4.6 test dosyasi sha256 sabit oldugu icin ayni 67 test kapsanir",
        }
        secondary = sec_secondary

    reg = next((j for j in jobs if j["name"] == "python-regression"), None)
    return {
        "purpose": "O4.6 testlerinin CI kapsaminin kanit bazli muhasebesi",
        "workflow": {
            "file": ".github/workflows/ptum-scientific-tests.yml",
            "sha256": sha256_file(WORKFLOW),
            "n_jobs": wf["n_jobs"],
            "jobs": wf["jobs"],
            "pytest_commands": wf["pytest_commands"],
            "regression_command": wf["regression_command"],
            "collection_root": "tests/ (dizin duzeyinde; dosya/dugum secimi yok)",
            "pytest_config_files": {
                "pytest.ini": (ROOT / "pytest.ini").exists(),
                "pyproject.toml": (ROOT / "pyproject.toml").exists(),
                "setup.cfg": (ROOT / "setup.cfg").exists(),
                "tox.ini": (ROOT / "tox.ini").exists(),
            },
            "job_gates": wf["job_gates"],
            "always_run_jobs": wf["always_run_jobs"],
            "conditional_jobs": wf["conditional_jobs"],
            "python_regression_always_runs": "python-regression" in wf["always_run_jobs"],
            "python_version": "3.11",
            "dependencies": "requirements-ci.txt (pytest, numpy, scipy, sympy, mpmath pinli)",
            "job_timeout_minutes": 45,
        },
        "o46_test_file": {
            "path": "tests/test_ptum_o46_admissibility.py",
            "sha256": sha256_file(O46_TEST),
            "n_test_functions": len(test_fns),
            "expected": O46_TEST_COUNT,
            "matches": len(test_fns) == O46_TEST_COUNT,
            "in_collection_root": str(O46_TEST.relative_to(ROOT)).replace("\\", "/").startswith("tests/"),
        },
        "run_snapshot": {
            "source": "raw/gh_run_52529033253.json (gh run view --json jobs)",
            "run_id": run["databaseId"],
            "head_sha": run["headSha"][:7],
            "event": run["event"],
            "conclusion": run["conclusion"],
            "n_jobs": len(jobs),
            "success_jobs": pass_jobs,
            "n_success": len(pass_jobs),
            "skipped_jobs": skip_jobs,
            "n_skipped": len(skip_jobs),
            "skipped_reasons": {n: wf["job_gates"].get(n, "?") for n in skip_jobs},
            "python_regression_job": None if reg is None else {
                "name": reg["name"], "conclusion": reg["conclusion"],
                "started_at": reg.get("startedAt"), "completed_at": reg.get("completedAt"),
                "steps": [s.get("name") for s in reg.get("steps", [])],
            },
        },
        "summary_attribution": {
            "8_pass_4_skip": "JOB sayimidir (12 job = 8 success + 4 skipped); TEST sayimi DEGILDIR.",
            "1186_passed_1_skipped": ("YEREL calistirmadir: `python -m pytest -q tests` -> 1187 toplanan "
                                      "testten 1186 gecti, 1 atlandi. CI'nin kendi pytest ozet satiri "
                                      "bu ortamdan ALINAMAMISTIR."),
        },
        "test_level_skips": [
            {"test": "tests/test_ptum_consistency.py::test_tracked_ptum_zip_archive_inventory_is_pinned_and_contains_no_class_cobaya_inputs",
             "count": 1,
             "reason": "PTUM.zip bu dalin izlenen agacinda yok (arsiv envanteri atlanir); pytest.skip cagrisi",
             "source": "tests/test_ptum_consistency.py:6182",
             "ci_annotation": "detect-bundled-archive adimi PTUM.zip olmadigi icin archive_present=false yazar"},
        ],
        "test_level_skip_conditionals": [
            {"source": "tests/test_ptum_v24_hadamard.py:99", "condition": "skipif(mp is None)",
             "fires_locally": False, "note": "mpmath pinli oldugu icin yerelde de atlanmadi"},
            {"source": "tests/test_ptum_v25_hadamard_state.py:62", "condition": "mpmath yoksa skip",
             "fires_locally": False, "note": "mpmath pinli"},
            {"source": "tests/test_ptum_v25_hadamard_state.py:73", "condition": "mpmath yoksa skip",
             "fires_locally": False, "note": "mpmath pinli"},
        ],
        "job_level_skips": [{"job": n, "reason": wf["job_gates"].get(n, "?")} for n in skip_jobs],
        "direct_log_evidence": {
            "available": False,
            "attempted": "gh run view --job 162517406026 --log ; gh api .../actions/jobs/162517406026/logs",
            "error": [ln for ln in log_err.strip().splitlines() if ln.startswith("reason:")][-1]
                     if "reason:" in log_err else log_err.strip().splitlines()[-1],
            "reason": ("imzali blob host'u (productionresultssa15.blob.core.windows.net) bu calisma "
                       "ortaminin disari-erisim listesinde degil; log indirilemiyor."),
        },
        "secondary_run_snapshot": secondary,
        "api_surface_disagreement": {
            "finding": ("Ayni run icin iki farkli API yuzeyi farkli sure veriyor: `gh run view --json jobs` "
                        "tum isleri ~5-12 s gosteriyor (bir is icin bitis < baslangic), `gh pr checks` ise "
                        "python-regression icin 6m51s veriyor."),
            "preferred_surface": "check-run yuzeyi (gh pr checks) — yerel tam dizin suresiyle (444 s) tutarli",
            "consequence": ("Bu pakette sure iddiasi YALNIZCA check-run yuzeyinden alinir; jobs yuzeyinin "
                            "zaman damgalari kanit olarak KULLANILMAZ."),
        },
        "timing_integrity": {
            "checked": True,
            "consistent": False,
            "observations": [
                "python-regression: started 2026-12-29T13:18:21Z, completed 2026-12-29T13:18:26Z -> 5 s; "
                "oysa ayni pytest komutu yerelde 441 s suruyor.",
                "latex-build: started 2026-12-29T13:18:33Z, completed 2026-12-29T13:18:26Z -> bitis baslangictan ONCE.",
                "class-cobaya-archive-audit: started 2026-12-29T13:18:27Z, completed 2026-12-29T13:18:26Z -> ayni tutarsizlik.",
            ],
            "note": ("Bu tutarsizlik YALNIZCA `gh run view --json jobs` yuzeyine aittir; `gh pr checks` "
                     "yuzeyi dakika mertebesinde tutarli sureler verir (bkz. api_surface_disagreement)."),
            "consequence": ("Jobs yuzeyindeki zaman damgalarindan hicbir cikarim YAPILMAZ. Anlik goruntudeki zaman damgalari kendi "
                            "icinde tutarsiz oldugundan, 'testler gercekten kostu ve gecti' iddiasi yalnizca "
                            "(i) workflow komutuna ve (ii) job sonucuna dayanir; ikisi de dolayli kanittir."),
            "no_duration_claim": True,
        },
        "evidence_grade": {
            "workflow_command_runs_tests": "DOGRUDAN (dosya okunur)",
            "job_level_conclusions": "DOGRUDAN (API anlik goruntusu)",
            "full_suite_execution_in_ci": ("GUVCLU DOLAYLI: python-regression suresi (check-run yuzeyi) "
                                           "yerel tam dizin suresiyle ayni mertebede"),
            "test_level_pass_counts": "KANITLANMADI (pytest ozet satiri indirilemedi)",
            "overall": ("DOLAYLI / ORTA: 'tam dizin kostu ve job basarili oldu' iddiasi guclu dolayli kanita "
                        "dayanir; '67 test gecti, 1186 passed' gibi SAYISAL iddialar kanitlanmis DEGILDIR"),
        },
        "claims_status": {
            "o46_tests_collected_by_ci_command": {
                "status": "DOLAYLI KANIT",
                "basis": "workflow 'python -m pytest -q tests' tum tests/ dizinini toplar; dosya tests/ altinda"},
            "o46_tests_passed_in_ci": {
                "status": "DOLAYLI KANIT",
                "basis": "python-regression job conclusion=success; pytest hata sayisi > 0 olsaydi adim basarisiz olurdu"},
            "o46_exact_count_in_ci": {
                "status": "KANITLANMADI",
                "basis": "CI log satiri (pytest ozet satiri) indirilemedi"},
            "no_local_as_ci": ("Yerel 1186/1 sonucu CI sonucu gibi SUNULMAZ; ayri satirda ve 'YEREL' "
                               "etiketiyle yer alir."),
        },
    }


# ------------------------------------------------------------------ §8 degismezler

def invariants() -> dict:
    return {
        "purpose": "O4.7 boyunca degismemesi gereken sinirlar",
        "gate_status": dict(GATE_STATUS),
        "gate_status_changed": False,
        "stage_5": STAGE_5,
        "stage_5_changed": False,
        "p01": P01_STATUS,
        "p01_v1_0_hash": PREREG_SHA256,
        "p01_v1_0_hash_unchanged": sha256_file(P01) == PREREG_SHA256,
        "p01_v1_1_opened": False,
        "pr_state_declared": dict(PR_STATE),
        "pr_state_changed_by_this_package": False,
        "no_simulation": True,
        "no_ode_solution": True,
        "no_parameter_scan": True,
        "no_new_physics": True,
        "no_new_parameter_added": True,
        "no_new_source_term_added": True,
        "o45_claims_modified": False,
        "o46_claims_modified": False,
        "o45_package_read_only": True,
        "o46_package_read_only": True,
        "legend": {k: v for k, v in LABELS.items()},
    }


# ---------------------------------------------------------------- §1 provenance

def provenance() -> dict:
    head = git("rev-parse", "HEAD").strip()
    short = head[:7]
    # O4.6 kimligi: HEAD'e gore DEGIL, sabit SHA'ya gore dogrulanir (sonraki commit'ler
    # eklendiginde provenance bozulmasin diye).
    cat = git("cat-file", "-p", O46_COMMIT)
    parent = ""
    parts = cat.split("\n")
    if len(parts) > 1 and parts[1].startswith("parent "):
        parent = parts[1].split()[1][:7]
    diff = git("diff", "--name-status", f"{O46_PARENT}..{O46_COMMIT}")
    statuses = [ln.split("\t")[0] for ln in diff.strip().split("\n") if ln.strip() and not ln.startswith("__GIT")]
    counts = {"A": statuses.count("A"), "M": statuses.count("M"), "D": statuses.count("D")}
    m46 = read_txt_manifest(O46 / "O46_SHA256_MANIFEST.txt")
    bad46 = [e["path"] for e in m46 if sha256_file(ROOT / e["path"]) != e["sha256"]]
    m45 = read_json(O45 / "SHA256_MANIFEST_O45.json")
    bad45 = [f["path"] for f in m45["files"] if sha256_file(ROOT / f["path"]) != f["sha256"]]
    dirty = git("status", "--porcelain", "--",
                "validation/v2.7.1_inventory_audit", "validation/v2.7.2_analytic_pump_bound",
                "validation/v2.7.3_mathieu_floquet_audit", "validation/v2.7.4_energy_transfer_audit",
                "validation/v2.7.5_o43_independent_falsification", "validation/v2.7.6_o44_damped_nonautonomous_audit",
                "validation/v2.7.7_o441_background_consistency", "validation/v2.7.8_o442_quantitative_closure",
                "validation/v2.7.9_o443_canonical_seed_closure", "validation/v2.7.10_o45_scientific_closure",
                "validation/v2.7.11_o46_psi_seed_admissibility")
    dirty_lines = [ln for ln in dirty.strip().split("\n") if ln.strip()]
    checks = {
        "o46_commit_exists": not cat.startswith("__GIT_ERROR__") and bool(cat.strip()),
        "o46_parent_is_recorded_sha": {"observed": parent, "expected": O46_PARENT, "match": parent == O46_PARENT},
        "o46_parent": {"observed": parent, "expected": O46_PARENT, "match": parent == O46_PARENT},
        "o46_change_scope": {"added": counts["A"], "modified": counts["M"], "deleted": counts["D"],
                             "match": counts == {"A": 21, "M": 0, "D": 0}},
        "o46_manifest": {"observed": len(m46), "expected": O46_MANIFEST_ENTRIES,
                         "mismatches": len(bad46), "bad": bad46,
                         "match": len(m46) == O46_MANIFEST_ENTRIES and not bad46},
        "o45_manifest": {"observed": len(m45["files"]), "expected": O45_MANIFEST_ENTRIES,
                         "mismatches": len(bad45), "bad": bad45,
                         "match": len(m45["files"]) == O45_MANIFEST_ENTRIES and not bad45},
        "packages_untouched": {"unexpected_lines": dirty_lines, "match": not dirty_lines},
        "tex_hash": {"observed": sha256_file(TEX), "expected": TEX_SHA256, "match": sha256_file(TEX) == TEX_SHA256},
        "sim_hash": {"observed": sha256_file(SIM), "expected": SIM_SHA256, "match": sha256_file(SIM) == SIM_SHA256},
        "prereg_hash": {"observed": sha256_file(P01), "expected": PREREG_SHA256,
                        "match": sha256_file(P01) == PREREG_SHA256},
    }
    decisive = list(checks)
    failing = []
    for k in decisive:
        v = checks[k]
        ok = v["match"] if isinstance(v, dict) and "match" in v else bool(v)
        if not ok:
            failing.append(k)
    return {
        "purpose": "O4.6 kanitinin ve donmus girdilerin depo duzeyinde dogrulanmasi",
        "separation": ("Bu dosya HICBIR fiziksel iddia icermez; yalnizca depo butunlugu ve kaynak "
                       "kimligi denetimi yapar."),
        "head_at_audit": head,
        "o46_commit": O46_COMMIT,
        "o46_parent": O46_PARENT,
        "checks": checks,
        "decisive_checks": decisive,
        "failing_checks": failing,
        "verdict": "TAM DOGRULANDI" if not failing else "KISMI DOGRULAMA (eksik: " + ", ".join(failing) + ")",
        "git_available": not cat.startswith("__GIT_ERROR__"),
    }


# ------------------------------------------------------------------- §9 defter

def ledger(anat: dict, el: dict, cases: dict, rev: dict, ci: dict) -> dict:
    k = anat["lagrangian"]["source"]
    L = [
        dict(id="O47-L01", statement="L_rh = -(psi/Lambda) O_SM - (1/2) g_psiH psi^2 H^dagger H",
             source="main.tex:2140-2142", arm_scope="BOTH", evidence="KAYNAK METNI",
             assumptions=["L_rh, L_full'un parcasi olarak yazilmistir"],
             limitations=["Katsayilar sabitlenmemis"], label="MP"),
        dict(id="O47-L02", statement="O_SM = Qbar_L C_d H d_R + Qbar_L C_u Htilde u_R + Lbar_L C_e H e_R + h.c.",
             source="main.tex:2148-2156", arm_scope="BOTH", evidence="KAYNAK METNI",
             assumptions=["Gauge-invariant yazim"], limitations=["Flavor yapisi verilmemis"], label="MP"),
        dict(id="O47-L03", statement="Operator boyutu: dim(O_SM)=4, dim(psi/Lambda)=1 -> toplam 5",
             source="main.tex:2146-2156", arm_scope="BOTH", evidence="BOYUT MUHASEBESI",
             assumptions=["dim(psi)=dim(Lambda)=1"], limitations=["-"], label="MP"),
        dict(id="O47-L04", statement="C_{u,d,e} boyutsuz flavor matrisleridir; sayisal deger VERILMEMISTIR",
             source="main.tex:2157, 2827-2830", arm_scope="BOTH", evidence="KAYNAK METNI",
             assumptions=["Metin kendi eksigini bildirir"], limitations=["C_f = 0 mi? bilinmiyor"], label="UNRESOLVED"),
        dict(id="O47-L05", statement="EWSB sonrasi: L_psi f = -psi fbar(y^S + i y^P gamma5) f, y^S = c^S v/(sqrt2 Lambda)",
             source="main.tex:2162-2170", arm_scope="BOTH", evidence="KAYNAK METNI",
             assumptions=["Tek-flavor kutle bazisi", "Diyagonal C_f"], limitations=["Kirilmis faz gerekir"], label="AD"),
        dict(id="O47-L06", statement="CP-even toplulukta <fbar i gamma5 f>_T = 0; ideal-gaz bias yalnizca y^S kullanir",
             source="main.tex:2171-2175", arm_scope="BOTH", evidence="KAYNAK METNI",
             assumptions=["Denge toplulugu"], limitations=["Kosullu tek-ilmek tahmini"], label="AD"),
        dict(id="O47-L07", statement="Boyut-5 terim psi'de TEKTIR: Z2 (psi -> -psi) simetrisini ACIKCA kirar",
             source="main.tex:2181-2184", arm_scope="BOTH", evidence="KAYNAK METNI + PARITE",
             assumptions=["SM alanlari donusmez"], limitations=["-"], label="MP"),
        dict(id="O47-L08", statement="Higgs portali psi'de CIFTTIR; tek psi uretimini yasaklar",
             source="main.tex:2177-2180", arm_scope="BOTH", evidence="KAYNAK METNI",
             assumptions=["-"], limitations=["-"], label="MP"),
        dict(id="O47-L09", statement="Operatorun psi EOM katkisi TEK adimda: dV_tot/dpsi = V_act' + <O_SM>/Lambda",
             source="main.tex:452-460, 2154-2155", arm_scope="DENKLEM_DUZEYI", evidence="ANALITIK TURETIM",
             assumptions=["Ortalama-alan (<O_SM>)", "L = -1/2(dpsi)^2 - V_act + L_int"],
             limitations=["<O_SM> bir beklenti degeridir; tam kuantum islem yapilmadi"], label="AD"),
        dict(id="O47-L10", statement="psi=0'da kaynak terimi <O_SM>/Lambda'dir; <O_SM> != 0 ise SFIR DEGILDIR",
             source="main.tex:2154-2155 + O47-L09", arm_scope="DENKLEM_DUZEYI", evidence="ANALITIK TURETIM",
             assumptions=["<O_SM> != 0"], limitations=["<O_SM> degeri verilmemis"], label="AD"),
        dict(id="O47-L11", statement="Kaynak psi-bagimsizdir (psi^0) ve Phi icermez: gradyan/Phi bastirmasi YOK",
             source="main.tex:2148-2156", arm_scope="DENKLEM_DUZEYI", evidence="ANALITIK (alan icerigi)",
             assumptions=["O_SM'de Phi yok"], limitations=["Uzaysal <O_SM>(x) degisebilir"], label="AD"),
        dict(id="O47-L12", statement=("O46-L07 kapsam duzeltmesi: psi=0 degismezligi L_PTUM^(0) skaler sektoru icin, "
                                      "<O_SM> ihmal edildiginde (veya C_f=0) gecerlidir"),
             source="main.tex:719-720, 2137-2142; O4.6 O46-L07", arm_scope="DENKLEM_DUZEYI",
             evidence="SENTEZ", assumptions=["O4.6 metni oldugu gibi alinir"],
             limitations=["O4.6 paketi degistirilmedi"], label="AD"),
        dict(id="O47-L13", statement="Z2 kirilmasi tek basina psi=0 degismezligini bozmaz; bozan sey tadpole'dur",
             source="main.tex:2181-2184 + O47-L10", arm_scope="DENKLEM_DUZEYI", evidence="MANTIKSAL AYRIM",
             assumptions=["-"], limitations=["psi^2 tipi Z2-kirici terimler kaynak uretmez"], label="MP"),
        dict(id="O47-L14", statement="Elektrozayif simetrik fazda <H>=0 -> <O_SM>`in agac-duzeyi degeri sifir (her monomial tek H icerir)",
             source="main.tex:2148-2156, 2820-2827", arm_scope="DENKLEM_DUZEYI", evidence="ALAN ICERIGI",
             assumptions=["Agac duzeyi", "Higgs kondensati yok"], limitations=["Dongu/termal katkilar dislanmadi"], label="AD"),
        dict(id="O47-L15", statement="M0 (operator etkin degil): kaynak yok, psi=0 degismez, O4.6 karari AYNEN gecerli",
             source="bu paket: O47_MODEL_CASE_MATRIX.json", arm_scope="BOTH", evidence="DURUM ANALIZI",
             assumptions=["C_f=0 veya operator yok"], limitations=["-"], label="AD"),
        dict(id="O47-L16", statement="M1 (operator etkin, <O_SM>!=0): psi=0 cozum degil; psi_* = -<O_SM>/(Lambda m_eff^2)",
             source="bu paket: O47_OPERATOR_DERIVATION.json", arm_scope="DENKLEM_DUZEYI", evidence="ANALITIK",
             assumptions=["<O_SM> kucuk (perturbatif tadpole)"], limitations=["Buyukluk sayisal olarak hesaplanmadi"], label="AD"),
        dict(id="O47-L17", statement="M2 (katsayi belirsiz): C_f, Lambda, <O_SM>, g_psiH, termal gecmis MISSING_INPUT",
             source="main.tex:2827-2830", arm_scope="BOTH", evidence="KAYNAK METNI",
             assumptions=["Metin kendi eksigini bildirir"], limitations=["Kesin fiziksel hukum verilemez"], label="UNRESOLVED"),
        dict(id="O47-L18", statement="O4.6 karari: CONDITIONAL_ON_Cf — M0'da gecerli, M1'de askida, M2'de karar verilemez",
             source="bu paket: O47_DECISION_REVIEW.json", arm_scope="BOTH", evidence="SENTEZ (O47-L09..L17)",
             assumptions=["Yeni katsayi eklenmedi"], limitations=["Kosullu ifade; kesin hukum degil"], label="AD"),
        dict(id="O47-L19", statement="CI: `python -m pytest -q tests` tum tests/ dizinini toplar; O4.6 dosyasi 67 test icerir",
             source=".github/workflows/ptum-scientific-tests.yml:36", arm_scope="BOTH", evidence="WORKFLOW METNI",
             assumptions=["Dosya tests/ altinda"], limitations=["Toplandigi logla gosterilemedi"], label="MP"),
        dict(id="O47-L20", statement="8 pass / 4 skip JOB sayimidir (12 job); test sayimi degildir",
             source="raw/gh_run_52529033253.json", arm_scope="BOTH", evidence="GITHUB API ANLIK GORUNTUSU",
             assumptions=["Anlik goruntu run 52529033253'e aittir"], limitations=["-"], label="MP"),
        dict(id="O47-L21", statement="Test duzeyinde 1 atlama vardir: PTUM.zip izlenen agacta yok",
             source="tests/test_ptum_consistency.py:6182", arm_scope="BOTH", evidence="TEST KAYNAGI",
             assumptions=["-"], limitations=["-"], label="MP"),
        dict(id="O47-L22", statement="O4.6 testlerinin CI'da gectigi YALNIZCA dolayli kanitlanabilir; pytest ozet satiri indirilemedi",
             source="raw/ci_log_fetch_error.txt", arm_scope="BOTH", evidence="KANIT BOSLUGU",
             assumptions=["-"], limitations=["Log host'u erisilemez"], label="UNRESOLVED"),
        dict(id="O47-L23", statement=("CI anlik goruntusundeki zaman damgalari kendi icinde tutarsizdir "
                                      "(latex-build bitisi baslangicindan once; python-regression 5 s, yerelde 441 s) "
                                      "-> sure tabanli hicbir cikarim yapilmaz"),
             source="raw/gh_run_52529033253.json", arm_scope="BOTH", evidence="GITHUB API ANLIK GORUNTUSU",
             assumptions=["Anlik goruntu run 52529033253'e aittir"], limitations=["Zaman damgalari guvenilmez"],
             label="MP"),
    ]
    ids = [c["id"] for c in L]
    for c in L:                              # kisa kod -> tam etiket (tek bicim)
        c["label_code"] = c["label"]
        c["label"] = LABELS[c["label"]]
    counts = {LABELS[k]: sum(1 for c in L if c["label_code"] == k) for k in LABELS}
    return {
        "purpose": "O4.7'nin kendi kanit defteri (O4.5 45 ve O4.6 25 iddiasi DEGISTIRILMEZ)",
        "n_claims": len(L),
        "ids_unique": len(ids) == len(set(ids)),
        "label_counts": counts,
        "claims": L,
        "scope_of_claims": {s: sum(1 for c in L if c["arm_scope"] == s) for s in ARM_SCOPES},
        "relation_to_prior": {
            "o45_n_claims": read_json(O45 / "O45_LEDGER.json")["n_claims"],
            "o46_n_claims": read_json(O46 / "O46_ADMISSIBILITY_LEDGER.json")["n_claims"],
            "modified": False,
        },
    }


# --------------------------------------------------------------- §10 olgunluk

def completion(prov: dict, omap: dict, el: dict, cases: dict, rev: dict, ci: dict, led: dict) -> dict:
    anchors = sum(1 for e in omap["entries"] if e["tokens_ok"])
    el_steps = len(el["steps"])
    sign_ok = el["sign_check"]["consistent"]
    case_cols = all(all(c[col] for col in cases["columns"]) for c in cases["cases"])
    verdict_single = rev["verdict"] in REVIEW_VERDICTS
    ci_jobs_ok = ci["run_snapshot"]["n_success"] + ci["run_snapshot"]["n_skipped"] == ci["run_snapshot"]["n_jobs"]
    log_gap = 0.0 if ci["direct_log_evidence"]["available"] else 1.0
    comps = [
        {"component": "operator kaynak capalari", "score": round(anchors / omap["n_entries"], 4), "weight": 0.20,
         "basis": f"{anchors}/{omap['n_entries']} capa + token dogrulandi"},
        {"component": "EL turetimi ve isaret dogrulamasi", "score": 1.0 if (el_steps == 8 and sign_ok) else 0.5,
         "weight": 0.15, "basis": f"{el_steps} adim; isaret farki {el['sign_check']['max_abs_diff']:.2e}"},
        {"component": "model durumu matrisi", "score": 1.0 if (cases["n_cases"] == 3 and case_cols) else 0.5,
         "weight": 0.12, "basis": "3 durum x 6 kolon dolu"},
        {"component": "karar tekilligi", "score": 1.0 if verdict_single else 0.0, "weight": 0.08,
         "basis": f"tek etiket: {rev['verdict']}"},
        {"component": "CI muhasebesi", "score": 0.8 if ci_jobs_ok else 0.4, "weight": 0.15,
         "basis": ("job sayimi tam; zaman damgalari tutarsiz ve pytest ozet satiri yok (-0.2)")},
        {"component": "kanit derecelendirmesi (log boslugunun acikca yazilmasi)", "score": 1.0,
         "weight": 0.05, "basis": "direct_log_evidence=false + evidence_grade alanlari mevcut"},
        {"component": "provenance", "score": round(1 - len(prov["failing_checks"]) / len(prov["decisive_checks"]), 4),
         "weight": 0.15, "basis": f"{len(prov['decisive_checks']) - len(prov['failing_checks'])}/{len(prov['decisive_checks'])} kontrol"},
        {"component": "M1'in sayisal uygulanabilirligi", "score": 0.25, "weight": 0.10,
         "basis": "mekanizma analitik olarak tam belirli; C_f ve <O_SM> degeri olmadigi icin SAYI URETILEMEZ"},
    ]
    weight_sum = round(sum(c["weight"] for c in comps), 10)
    eng = sum(c["score"] * c["weight"] for c in comps)
    return {
        "definition": ("Yalnizca MUHENDISLIK ve NUMERIK DOGRULAMA olgunlugu. PTUM teorisinin "
                       "dogruluguna veya fiziksel gercekligine dair bir puan DEGILDIR."),
        "components": comps,
        "weight_sum": weight_sum,
        "engineering_maturity_pct": round(100 * eng, 1),
        "missing_input_count": 5,
        "evidence_gaps": [
            "CI pytest ozet satiri (log host'u erisilemez) — dolayli kanitla sinirli",
            "C_f, Lambda, <O_SM>, g_psiH, termal gecmis degerleri (M2)",
        ],
        "warning": ("Mekanik muhasebe tamligi yuksek olsa da fiziksel girdiler eksiktir; yuzde "
                    "bilimsel icerik boslugunu gizlemez."),
    }


# ------------------------------------------------------------ §9b sonraki soru

def next_question(rev: dict, cases: dict) -> dict:
    m2 = [c for c in cases["cases"] if c["id"] == "M2"][0]
    return {
        "purpose": "O4.7 sonrasi TEK arastirma sorusu (en fazla uc aday arasindan secilmistir)",
        "selection_rule": "onceki paketlerin kararlarini degistirmeyen, yeni simulasyon/parametre eklemeyen, "
                          "ve M0/M1/M2 belirsizligini dogrudan azaltan soru secilir",
        "candidates": [
            {"id": "Q47-CAND-1", "question": ("PTUM'nin UV tamamlanmasinda Wilson katsayilari C_f ve cutoff Lambda "
                                              "sabitlenebilir mi; sabitlenemiyorsa EFT belirsizligi niceleştirilebilir mi?"),
             "requires_new_simulation": False, "requires_new_parameter": False},
            {"id": "Q47-CAND-2", "question": "<O_SM>(T) termal beklentisi ilk devirde sayisal olarak ne kadardir?",
             "requires_new_simulation": True, "requires_new_parameter": True},
            {"id": "Q47-CAND-3", "question": "Renormalize iki-vakum bias'i ve domain-wall omru nasil hesaplanir?",
             "requires_new_simulation": True, "requires_new_parameter": True},
        ],
        "selected": {
            "id": "Q47-CAND-1",
            "name": "Q47-CF-PROVENANCE",
            "question": ("Q47-CF-PROVENANCE: PTUM'nin kendi UV motivasyonunda C_f ve Lambda sabitlenebilir mi; "
                         "sabitlenemiyorsa EFT belirsizligi (C_f'nin izinli araligi ve buna bagli psi tohumu) "
                         "niceleştirilebilir mi?"),
            "why": ("O4.7, psi=0 kaynagi sorusunun tamamen C_f'ye bagli oldugunu gosterdi; M2 durumunun "
                    "kalkmasi icin tek eksik bu katsayidir."),
            "not_a_physics_claim": True,
            "prerequisites": [m["item"] for m in m2["missing_inputs"]],
            "does_not_change": ["Gate durumlari", "Stage-5 kapali", "P01 v1.0 dondurulmus", "O4.5/O4.6 iddialari"],
        },
        "deferred": [
            {"id": "Q47-CAND-2", "reason": "yeni simulasyon ve yeni termal girdi gerektirir; O4.7 kapsami disinda"},
            {"id": "Q47-CAND-3", "reason": "C_f bilinmeden hesaplanamaz; Q47-CF-PROVENANCE'in arkasinda bekler"},
        ],
        "o46_next_question_unchanged": "Q46-PSI-SEED-DERIVATION",
        "relation_to_o46": ("Q47-CF-PROVENANCE, Q46-PSI-SEED-DERIVATION'in onkosulunu adresler; onu "
                            "degistirmez, ona girdi saglar."),
        "s1_remains_suspended": True,
    }


# ------------------------------------------------------------------ manifest

def manifest() -> pathlib.Path:
    files = [p for p in sorted(PKG.rglob("*"))
             if p.is_file() and "__pycache__" not in p.parts and p.name != MANIFEST_NAME]
    out = PKG / MANIFEST_NAME
    body = ["# O4.7 paket manifesti (sha256)", "# bicim: <sha256>  <goreli yol>",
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
        entries.append({"path": rel, "sha256": h, "match": sha256_file(ROOT / rel) == h})
    bad = [e["path"] for e in entries if not e["match"]]
    return {"exists": True, "n_entries": len(entries), "mismatches": len(bad), "bad": bad, "all_match": not bad}


# ----------------------------------------------------------------- ana akis

def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    manifest_only = "--manifest-only" in argv
    start = _dt.datetime.now()
    print("O4.7 — Z2-kirici operator ve kanonik kaynak mutabakati")
    if not manifest_only:
        print("§1 provenance")
        prov = provenance()
        write_json("O47_PROVENANCE.json", prov)
        print(f"  karar: {prov['verdict']}")

        print("§2 operator kaynak haritasi ve cozumleme")
        omap = operator_map()
        write_json("O47_OPERATOR_SOURCE_MAP.json", omap)
        anat = operator_anatomy(omap)
        write_json("O47_OPERATOR_ANATOMY.json", anat)

        print("§3 Euler-Lagrange turetimi")
        el = el_derivation()
        write_json("O47_OPERATOR_DERIVATION.json", el)

        print("§4 kavram ayrimi")
        sep = concept_separation(el, anat)
        write_json("O47_CONCEPT_SEPARATION.json", sep)

        print("§5 model durumlari")
        cases = model_cases(anat, el)
        write_json("O47_MODEL_CASE_MATRIX.json", cases)

        print("§6 O4.6 kararinin yeniden degerlendirilmesi")
        rev = review()
        write_json("O47_DECISION_REVIEW.json", rev)

        print("§7 CI ve test kapsami")
        ci = ci_accounting()
        write_json("O47_CI_TEST_ACCOUNTING.json", ci)

        print("§8 degismezler")
        inv = invariants()
        write_json("O47_INVARIANTS.json", inv)

        print("§9 kanit defteri")
        led = ledger(anat, el, cases, rev, ci)
        write_json("O47_CLAIM_LEDGER.json", led)

        print("§9b sonraki arastirma sorusu")
        nq = next_question(rev, cases)
        write_json("O47_NEXT_QUESTION.json", nq)

        print("§10 olgunluk")
        comp = completion(prov, omap, el, cases, rev, ci, led)
        write_json("O47_COMPLETION.json", comp)

        print("§11 main")
        write_json("O47_MAIN.json", {
            "purpose": "O4.7 ozeti",
            "sections": {
                "provenance": prov["verdict"],
                "operator_entries": omap["n_entries"],
                "el_steps": len(el["steps"]),
                "model_cases": cases["n_cases"],
                "claims": led["n_claims"],
                "o46_review": rev["verdict"],
                "ci_jobs": ci["run_snapshot"]["n_jobs"],
                "ci_direct_log_evidence": ci["direct_log_evidence"]["available"],
                "engineering_maturity_pct": comp["engineering_maturity_pct"],
            },
            "no_simulation": True, "no_ode_solution": True, "no_parameter_scan": True,
            "no_new_physics": True, "no_new_parameter_added": True, "no_new_source_term_added": True,
            "gate_status": dict(GATE_STATUS), "stage5_closed": True, "p01": P01_STATUS,
            "o46_verdict": "NOT_ADMISSIBLE_IN_CURRENT_MODEL",
            "o47_review_verdict": rev["verdict"],
            "s1_status": rev["s1_status"],
            "next_question": nq["selected"]["name"],
            "missing_inputs": [m["item"] for m in [c for c in cases["cases"] if c["id"] == "M2"][0]["missing_inputs"]],
            "completion": {"engineering_maturity_pct": comp["engineering_maturity_pct"],
                           "definition": comp["definition"]},
            "manifest": verify_manifest(),
        })

    print("§12 manifest")
    manifest()
    v = verify_manifest()
    if not manifest_only:
        main_json = read_json(PKG / "O47_MAIN.json")
        main_json["manifest"] = v
        (PKG / "O47_MAIN.json").write_text(
            json.dumps(main_json, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
        manifest()
        v = verify_manifest()
    print(f"  manifest dogrulama: {v['n_entries']} girdi, {v['mismatches']} uyusmazlik")
    dt = (_dt.datetime.now() - start).total_seconds()
    print(f"bitti — {dt:.2f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
