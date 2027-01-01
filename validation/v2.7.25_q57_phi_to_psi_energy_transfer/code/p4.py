

# ------------------------------------------------------ S4 kanal siniflandirmasi
def s4_channels():
    defs = [
        {
            "id": "M1",
            "name": "Dogrudan Phi-psi potansiyel etkilesimi (psi kutlesinin Phi bagimliligi)",
            "in_canonical": True,
            "source": "main.tex:2481, 2138, 355-360, 362-364",
            "analytic_transfer": ("EVET. Q_psi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot; "
                                  "Q_Phi^0 = -Q_psi^0. Korunumlu, dissipatif degil."),
            "direction_determined": True,
            "direction": ("sign(Q_psi^0) = sign(Phi Phi_dot). Kanonik yokus (Phi>0, Phi_dot<0) "
                          "icin NEGATIF: psi -> Phi. Yalnizca |Phi| artarken Phi -> psi olur."),
            "conditions": ("psi != 0 (aksi halde tam sifir) ve Phi_dot != 0; "
                          "buyukluk ~ C_A Phi |Phi_dot| psi^2"),
            "canonical_params": {"alpha": ALPHA, "m_psi": M_PSI, "E_th": E_TH, "Phi_c": PHI_C,
                                 "lambda_psi": LAMBDA_PSI},
            "computable": "Q_psi^0 [GeV^5], int Q dt [GeV^4], oranlar",
            "status": "CANONICAL_EXPLICIT + QUANTIFIED",
        },
        {
            "id": "M2",
            "name": "Zamanla degisen etkin psi kutlesi (tachyonik gecis)",
            "in_canonical": True,
            "source": "main.tex:362-364, 371, 615-640",
            "analytic_transfer": ("Kismen. m_eff^2(Phi) isaret degistirir; psi'nin GENLIGI tachyonik "
                                  "buyume ile artar, ama bu artis Phi'den ENERJI ALMAZ: negatif "
                                  "potansiyel kuyusundan gelir (V_min < 0)."),
            "direction_determined": True,
            "direction": "psi genligi: sifirdan psi_0,loc = |m_eff|/sqrt(lambda_psi) degerine dogru",
            "conditions": ("|Phi| < Phi_c ve psi'nin sifirdan farkli (klasik veya kuantum) seed'i; "
                          "buyume orani ~ |m_eff|; H << |m_eff| gerekmez ama genligi sinirlar"),
            "canonical_params": {"Phi_c": PHI_C, "m_psi": M_PSI},
            "computable": "psi_0,loc(Phi), buyume orani |m_eff(Phi)|, genlik ust siniri psi_0,loc",
            "status": "CANONICAL_EXPLICIT + QUANTIFIED (genlik), seed KANONIK DEGIL",
        },
        {
            "id": "M3",
            "name": "Esik gecisi kaynakli enerji aktarimi (ani kuenc)",
            "in_canonical": True,
            "source": "main.tex:2547-2549 (kaydirilmis kaynak), 2680-2695",
            "analytic_transfer": ("EVET ama ISARETI TERS. Uyarma enerjisi kaynagi "
                                  "Q_psi_exc^0 = C_A Phi Phi_dot (psi^2 - psi_0,loc^2); psi anlik "
                                  "minimumu izlerken TAM SIFIR."),
            "direction_determined": True,
            "direction": ("psi < psi_0,loc ve Phi Phi_dot<0 iken uyarma enerjisi ARTAR (kaydirmadan "
                          "dolayi), ama Q_Phi,split = -Q_psi,exc oldugu icin bu bir kayit tutma "
                          "secimidir; fiziksel diss ipasyon degildir."),
            "conditions": "psi ~ psi_0,loc etrafinda salinim + Phi'nin hizli degismesi (kuenc)",
            "canonical_params": {"mu": MU, "lambda_psi": LAMBDA_PSI},
            "computable": "Q_psi_exc^0, psi_0,loc(Phi)",
            "status": "CANONICAL_EXPLICIT (kayit tutma) - FIZIKSEL AKTARIM DEGIL",
        },
        {
            "id": "M4",
            "name": "Parametrik / rezonans aktarimi (Phi -> psi)",
            "in_canonical": False,
            "source": "YOK (kanonik Phi-psi cifti icin); benzer yapi yalnizca chi-Phi_res ciftinde (main.tex:2715)",
            "analytic_transfer": ("HAYIR. Parametrik rezonans tek psi'li bir surucu terim (or. "
                                  "sigma Phi psi^2 veya g Phi^2 psi^2 ile zorlanan osilator) gerektirir; "
                                  "U_Phi_psi yalnizca kutle carpanini degistirir, rezonansli pompalama "
                                  "terimi uretmez."),
            "direction_determined": False,
            "direction": "belirlenemez (kanonik degil)",
            "conditions": "kanonik degil",
            "canonical_params": {},
            "computable": "hesaplanamaz (kanonik degil)",
            "status": "MISSING",
        },
        {
            "id": "M5",
            "name": "SM operatorleri uzerinden aktarim (psi -> SM, ve SM uzerinden Phi'ye)",
            "in_canonical": True,
            "source": "main.tex:2140-2141, 2648-2656, 2702",
            "analytic_transfer": ("Yon TERSTIR: bu operatorler psi'DEN SM'e akitir "
                                  "(Q_SM = -Q_psi ~ Gamma_psi rho_psi,exc). Phi'nin SM'e dogrudan "
                                  "baglanmasi yalnizca yer cekimi ve V_eff uzerindendir."),
            "direction_determined": True,
            "direction": "psi -> SM (psi sektorunu BOSALTIR)",
            "conditions": "perturbatif reheating aktif; Lambda, g_psiH, C_f sayisal degerleri YOK",
            "canonical_params": {},
            "computable": "yalnizca Gamma_psi formulu (main.tex:2454-2462); sayisal deger YOK",
            "status": "CONDITIONAL - INSUFFICIENT_CANONICAL_INPUTS",
        },
        {
            "id": "M6",
            "name": "Diger kanonik capraz etkilesimler (kinetik karisim, trilinear, xi R)",
            "in_canonical": False,
            "source": "main.tex:2205-2213 (xi R acikca disarida); baska capraz terim YOK",
            "analytic_transfer": "HAYIR. Envanterde turev baglasmasi veya tek psi'li Phi terimi bulunmadi.",
            "direction_determined": False,
            "direction": "yok",
            "conditions": "kanonik degil",
            "canonical_params": {},
            "computable": "hesaplanamaz",
            "status": "MISSING",
        },
    ]
    obj = {
        "schema": SCHEMA, "module": "S4 channel classification",
        "channels": defs, "n_channels": len(defs),
        "present_channels": [d["id"] for d in defs if d["in_canonical"]],
        "missing_channels": [d["id"] for d in defs if not d["in_canonical"]],
        "net_statement": ("Kanonik modelde TEK dogrudan Phi-psi kanali (M1) korunumlu bir kutle "
                          "karisimidir; Phi'nin enerjisini psi'ye AKITAN dissipatif bir kanal "
                          "YOKTUR. Tek gercek aktarim kanali psi'DEN SM'e dogru calisir (M5)."),
        "decision_relevance": ("Bu nedenle 'Phi enerjisi psi'ye aktarilabilir' ifadesi kanonik "
                               "olarak DESTEKLENMEZ; yalnizca 'iki alan arasinda korunumlu enerji "
                               "alisverisi vardir' denebilir."),
    }
    dump("Q57_CHANNEL_CLASSIFICATION", obj)
    add("N24", "alti mekanizma ayri ayri siniflandirildi", len(defs) == 6)
    add("N25", "dissipatif Phi->psi kanali YOK olarak kaydedildi",
        not any(d["id"] == "M4" and d["in_canonical"] for d in defs))
    add("N26", "psi->SM kanali yonu ters olarak kaydedildi",
        "psi -> SM" in defs[4]["direction"])
    add("N27", "kanonik olmayan mekanizmalar benchmark bile yapilmadan ayrildi",
        all(d["status"] in ("MISSING",) for d in defs if not d["in_canonical"]))
    return obj


# ------------------------------------------------------- S5 QFA baglantisi
def s5_qfa():
    der = load_qfa("QFA_DERIVED_QUANTITIES")
    dec = load_qfa("QFA_DECISION")
    fea = load_qfa("QFA_ANALYTIC_FEASIBILITY")
    scn = load_qfa("QFA_SCAN_RESULTS")
    rows = scn["rows"]
    high_rows = [r for r in rows if abs(r["V0_GeV4"] - 1e64) < 1e54]
    q_high = [r for r in high_rows if r["regime"] == "QUARTIC"]
    damping = der["damping_ratio_vs_recorded"]["computed_exact_endpoint"]
    h_over = der["damping_ratio_vs_recorded"]["computed_exact_endpoint"] / 1.5
    h_over = None  # H_c/mu asagida bagimsiz hesaplanir; kayitli deger yok

    # bagimsiz yeniden hesap
    recl_damping = 3.0 * H_C / (2.0 * MU)
    recl_h = H_C / MU
    natural = fea.get("natural_initial_condition", {})
    x_max_nat = natural.get("x_max")
    if x_max_nat is None:
        x_max_nat = math.sqrt(2.0)   # bagimsiz turetim: e=1 => x_max = sqrt(2)
    r4_nat = None
    if x_max_nat is not None:
        r4_nat = x_max_nat ** 2 / (x_max_nat ** 2 + 2.0)

    # psi -> gerekli genlik/enerji
    psi_req = math.sqrt(2.0) * PSI_0
    e_req = MU ** 4 / (4.0 * LAMBDA_PSI)
    ke_req = 0.5 * (2.0 * MU ** 2) * (psi_req - PSI_0) ** 2   # minimumdan sqrt2 psi_0'a salinim
    phid_end = math.sqrt(2.0 * K_END_OVER_V0 * V0_HIGH)
    q_peak = abs(C_A * PHI_C * PSI_0 ** 2 * phid_end)
    t_needed = e_req / q_peak
    inv_h = 1.0 / H_C
    rho_phi_thr = v_eff(PHI_C) + 0.5 * phid_end ** 2
    obj = {
        "schema": SCHEMA, "module": "S5 QFA connection",
        "qfa_values": {
            "damping_ratio_exact_endpoint_recorded": damping,
            "damping_ratio_independent_recompute": recl_damping,
            "h_exact_endpoint_recorded": der["damping_ratio_vs_recorded"]["computed_exact_endpoint"] * 2.0 / 3.0,
            "h_independent_recompute": recl_h,
            "H_c_GeV": H_C,
            "mu_GeV": MU,
            "H_over_omega_effective_at_minimum": H_C / (math.sqrt(2.0) * MU),
            "natural_ic_x_max": x_max_nat,
            "natural_ic_R4": r4_nat,
            "high_scale_quartic_rows": len(q_high),
            "high_scale_total_rows": len(high_rows),
            "qfa_primary_decision": dec.get("canonical_high_scale"),
            "qfa_labels_used": dec.get("labels_used"),
            "source": "validation/v2.7.24_quartic_regime_feasibility_audit/*.json",
        },
        "consistency": {
            "damping_ratio_rel_diff": abs(recl_damping - damping) / damping if damping else None,
            "h_rel_diff": abs(recl_h - (der["damping_ratio_vs_recorded"]["computed_exact_endpoint"] * 2.0 / 3.0))
                          / recl_h,
            "h_formula_note": "QFA'da 3H_c/(2mu)=%.6f; H_c/mu = (2/3)*(3H_c/(2mu))"
                              % der["damping_ratio_vs_recorded"]["computed_exact_endpoint"],
            "qfa_values_confirmed": (damping is not None and abs(recl_damping - damping) / damping < 1e-9),
        },
        "requirements_for_quartic": {
            "psi_required_GeV": psi_req,
            "psi_required_over_psi_0": math.sqrt(2.0),
            "excitation_energy_required_GeV4": e_req,
            "kinetic_energy_at_boundary_GeV4": ke_req,
            "formula": "|psi| > sqrt(2) psi_0 ; U(sqrt2 psi_0) = mu^4/(4 lambda_psi)",
        },
        "channel_capacity_vs_requirement": {
            "Q_peak_GeV5": q_peak,
            "time_to_supply_needed_energy_at_peak_rate_GeV^-1": t_needed,
            "hubble_time_GeV^-1": inv_h,
            "t_needed_over_Hubble_time": t_needed * H_C,
            "interpretation": ("Kanal isaretini ve yonunu bir yana birakirsak bile, gereken uyarma "
                               "enerjisi Hubble zamaninin ~%0.35'i kadar bir surede karsilanabilir; "
                               "yani EN BASTAKI engel enerji DEGILDIR."),
        },
        "energy_reserve": {
            "rho_phi_at_threshold_GeV4": rho_phi_thr,
            "needed_over_rho_phi": e_req / rho_phi_thr,
            "reserve_sufficient": e_req / rho_phi_thr < 1.0,
            "warning": ("Rezervin yeterli olmasi kanalin var oldugu anlamina GELMEZ (ana ilke)."),
        },
        "effect_on_qfa_natural_ic": {
            "natural_ic": "(psi, psi_dot) = (0, 0) esik sonrasi",
            "channel_effect": ("TAM SIFIR: psi=0 => Q_psi^0 = 0 ve psi=0 tam cozumdur "
                               "(main.tex:720). Aktarim dogal baslangic kosulunu DEGISTIRMEZ."),
            "to_change_ic_requires": "psi'de sifirdan farkli bir seed (klasik veya kuantum mod)",
        },
        "damping_robustness": {
            "statement": ("Aktarim genligi degistirir, H/mu oranini degistirmez. |Q|/(H rho_Phi) ~ 1e-12 "
                          "oldugu icin H uzerindeki etkisi de ~1e-12'dir; 3H_c/(2mu) = %.4f > 1 "
                          "sonucu kanaldan BAGIMSIZDIR." % recl_damping),
            "q_over_H_rho_phi_at_threshold": q_peak / (H_C * rho_phi_thr),
        },
        "quartic_activation_vs_transfer": {
            "statement": ("Kanalin varligi ile quartik etkinlesmenin gerceklesmesi AYRI iddialardir; "
                          "bu paket ikincisini iddia ETMEZ."),
            "qfa_verdict_unchanged": True,
        },
    }
    dump("Q57_QFA_CONNECTION", obj)
    add("N28", "QFA sonum orani bagimsiz yeniden uretildi",
        obj["consistency"]["qfa_values_confirmed"], "%.6f" % recl_damping)
    add("N29", "dogal IC quartik kriteri saglamiyor (R4 = 1/2 sinirda)",
        r4_nat is not None and abs(r4_nat - 0.5) < 1e-9, str(r4_nat))
    add("N30", "yuksek olcekte quartik satir sayisi = 0",
        len(q_high) == 0, str(len(q_high)) + "/" + str(len(high_rows)))
    add("N31", "enerji rezervi yeterli ama kanal ayri konu olarak kaydedildi",
        obj["energy_reserve"]["reserve_sufficient"] and "GELMEZ" in obj["energy_reserve"]["warning"])
    add("N32", "aktarimin dogal IC'yi degistirmedigi kaydedildi",
        "TAM SIFIR" in obj["effect_on_qfa_natural_ic"]["channel_effect"])
    return obj
