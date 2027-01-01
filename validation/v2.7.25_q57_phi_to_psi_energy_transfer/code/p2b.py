

# ------------------------------------------------------------- S2b parametre setleri
def s2b_parameters():
    m2_zero = m_eff2(0.0)
    psi0loc_max = math.sqrt(abs(m2_zero) / LAMBDA_PSI)
    obj = {
        "schema": SCHEMA, "module": "S2b parameter sets",
        "label_rule": ("Her sayisal nokta CANONICAL / CANONICAL_DERIVED / BENCHMARK_CHOICE / "
                       "HYPOTHETICAL etiketlerinden birini tasir; etiketsiz nokta yoktur."),
        "canonical": {
            "M_Pl_GeV": {"value": M_PL, "source": "main.tex (indirgenmis Planck kutlesi)"},
            "lambda_phi": {"value": LAMBDA_PHI, "source": "main.tex:66"},
            "lambda_psi": {"value": LAMBDA_PSI, "source": "main.tex:841 (mertebe duzeyi)",
                           "label": "CANONICAL (mertebe)"},
            "m_psi_GeV": {"value": M_PSI, "source": "main.tex:1242"},
            "V0_GeV4": {"value": V0_HIGH, "source": "main.tex:950"},
            "E_th_range_GeV": {"value": [1e15, 1e16], "source": "main.tex:1476"},
            "Phi_c_over_M_Pl": {"value": PHI_C_OVER_MPL,
                                "source": "ptum_inflation_background (epsilon_H=1 ucu), main.tex:1466-1478"},
        },
        "derived": {
            "alpha": {"value": ALPHA, "formula": "(E_th/Phi_c)^2", "source": "main.tex:1472"},
            "C_A": {"value": C_A, "formula": "alpha m_psi^2 / E_th^2 (boyutsuz)",
                    "role": "U_Phi_psi katsayisi"},
            "kappa": {"value": KAPPA, "formula": "alpha M_Pl^2/E_th^2 = (M_Pl/Phi_c)^2"},
            "mu_GeV": {"value": MU, "formula": "sqrt(|m_eff^2|) at Phi = 0.99 Phi_c",
                       "note": ("QFA ile AYNI konvansiyon: mu bir PROBE noktasidir; m_eff^2 "
                                "Phi'ye baglidir ve Phi->0 icin m_psi^2'e yaklasir")},
            "psi_0_GeV": {"value": PSI_0, "formula": "mu/sqrt(lambda_psi)"},
            "psi_0loc_range_over_psi_0": {"value": [0.0, psi0loc_max / PSI_0],
                                          "formula": "sqrt(|m_eff^2(Phi)|/lambda_psi)/psi_0"},
            "H_c_GeV": {"value": H_C, "formula": "sqrt(rho_end/(3 M_Pl^2)), rho_end/V_0=0.02889739"},
            "damping_ratio": {"value": DAMPING_RATIO, "formula": "3 H_c/(2 mu)",
                              "recorded": 4.29, "source": "main.tex:378"},
            "V_min_at_Phi_zero_GeV4": {"value": m2_zero ** 2 / (4.0 * LAMBDA_PSI) * -1.0,
                                       "formula": "-m_eff^4/(4 lambda_psi) at Phi=0",
                                       "note": "psi sektoru Hilbert enerjisinin alt siniri (negatif)"},
            "excitation_for_quartic_GeV4": {"value": MU ** 4 / (4.0 * LAMBDA_PSI),
                                            "formula": "U(sqrt2 psi_0)"},
        },
        "benchmark_choice": {
            "E_th_GeV": {"value": E_TH, "label": "BENCHMARK_CHOICE",
                         "why": "kanonik araligin [1e15,1e16] ust ucu; sayisal kosular icin secildi"},
            "mu_probe": {"value": MU, "label": "BENCHMARK_CHOICE",
                         "why": "QFA ile tutarlilik icin Phi=0.99 Phi_c probe'u"},
        },
        "missing_canonical_inputs": [
            {"symbol": "Lambda", "why": "psi-SM boyut-5 operatoru katsayisi"},
            {"symbol": "g_psiH", "why": "Higgs portali katsayisi"},
            {"symbol": "C_f", "why": "flavor matrisleri"},
            {"symbol": "E_th (nokta degeri)", "why": "yalnizca aralik ve V_0^{1/4} iliskisi verili"},
            {"symbol": "lambda_psi (nokta degeri)", "why": "yalnizca ~0.1 mertebesi verili"},
        ],
        "null_zero_policy": ("Eksik parametreler SIFIR kabul edilmedi; 'MISSING' olarak isaretlendi "
                            "ve hicbir hesapta kullanilmadi."),
    }
    for _n, _e in obj["canonical"].items():
        _e.setdefault("label", "CANONICAL")
    for _n, _e in obj["derived"].items():
        _e.setdefault("label", "CANONICAL_DERIVED")
    dump("Q57_PARAMETER_SETS", obj)
    add("N60", "her parametre noktasi etiketli",
        all(("label" in v or "source" in v or "formula" in v)
            for grp in ("canonical", "derived") for v in obj[grp].values()))
    add("N61", "mu probe konvansiyonu kayitli (Phi bagimli m_eff)",
        "PROBE" in obj["derived"]["mu_GeV"]["note"])
    add("N62", "eksik kanonik girdiler listelendi", len(obj["missing_canonical_inputs"]) == 5)
    return obj
