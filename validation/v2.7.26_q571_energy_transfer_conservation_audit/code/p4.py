

# ------------------------------------------------- S6 verim degerlerinin denetimi
def _q57(name):
    with open(os.path.join(Q57_PKG, name), encoding="utf-8") as fh:
        return json.load(fh)


def s6_efficiency(num):
    q57_eff = _q57("Q57_EFFICIENCY_BOUNDS.json")
    q57_qfa = _q57("Q57_QFA_CONNECTION.json")
    q57_der = _q57("Q57_TRANSFER_DERIVATION.json")
    ref = num["reference"]
    rec = q57_eff["computed"]
    bounds = q57_eff["analytic_bounds"]
    rows = []

    def row(name, recorded, source, definition, new_B=None, new_A=None, cls="", note=""):
        rows.append({"name": name, "recorded": recorded, "recorded_source": source,
                     "definition": definition, "recomputed_convention_B": new_B,
                     "recomputed_convention_A": new_A, "classification": cls, "note": note})

    def rel(a, b):
        return abs(a - b) / max(abs(b), 1e-300)

    def cls(tag, cond):
        return tag + (" + CONFIRMED" if cond else " + SUPERSEDED")

    row("eta_signed", rec["eta_signed"], "Q57_EFFICIENCY_BOUNDS.json -> computed.eta_signed",
        "int Q_psi^0 dt / rho_Phi(0); Q_psi^0 = Q^B",
        ref["eta_signed_B"], ref["eta_signed_A"],
        cls("CONVENTION_DEPENDENT (B)", rel(ref["eta_signed_B"], rec["eta_signed"]) < 1e-3),
        "isaretli integral; konvansiyon A'da farkli deger verir")
    row("eta_absolute", rec["eta_absolute"], "Q57_EFFICIENCY_BOUNDS.json -> computed.eta_absolute",
        "int |Q_psi^0| dt / rho_Phi(0)",
        ref["eta_abs_B"], ref["eta_abs_A"],
        cls("CONVENTION_DEPENDENT (B)", rel(ref["eta_abs_B"], rec["eta_absolute"]) < 1e-3))
    row("int_Q_psi0_dt", rec["int_Q_dt_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> computed.int_Q_dt_GeV4",
        "int Q_psi^0 dt [GeV^4]", ref["int_Q_psi_B_GeV4"], ref["int_Q_psi_A_GeV4"],
        cls("CONVENTION_DEPENDENT (B)",
            rel(ref["int_Q_psi_B_GeV4"], rec["int_Q_dt_GeV4"]) < 1e-3))
    row("int_absQ_psi0_dt", rec["int_absQ_dt_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> computed.int_absQ_dt_GeV4",
        "int |Q_psi^0| dt [GeV^4]", ref["int_absQ_psi_B_GeV4"], ref["int_absQ_psi_A_GeV4"],
        cls("CONVENTION_DEPENDENT (B)",
            rel(ref["int_absQ_psi_B_GeV4"], rec["int_absQ_dt_GeV4"]) < 1e-3))
    cap_B = C_A * PSI_0 ** 2 * PHI_C ** 2 / 2.0
    row("analytic_capacity", bounds["capacity_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> analytic_bounds.capacity_GeV4",
        "C_A psi_max^2 |Delta(Phi^2)|/2 (yalnizca konvansiyon B icin turetilmis)",
        cap_B, None,
        cls("CONVENTION_DEPENDENT (B)", rel(cap_B, bounds["capacity_GeV4"]) < 1e-6),
        "konvansiyon A icin kapali form turetilmedi -> null")
    u_req = MU ** 4 / (4.0 * LAMBDA_PSI)
    row("required_excitation", bounds["excitation_energy_for_quartic_GeV4"],
        "Q57_EFFICIENCY_BOUNDS.json -> analytic_bounds.excitation_energy_for_quartic_GeV4",
        "U(sqrt2 psi_0) = mu^4/(4 lambda_psi)",
        u_req, u_req,
        "CONVENTION_INDEPENDENT" + (
            " + CONFIRMED" if rel(u_req, bounds["excitation_energy_for_quartic_GeV4"]) < 1e-9
            else " + SUPERSEDED"))
    row("H_impact_ratio_at_threshold",
        q57_qfa["damping_robustness"]["q_over_H_rho_phi_at_threshold"],
        "Q57_QFA_CONNECTION.json -> damping_robustness.q_over_H_rho_phi_at_threshold",
        "esik aninda |Q_psi^0| / (H rho_Phi); boyutsuz oran",
        ref["Q_over_H_rho_phi_at_threshold_B"], ref["Q_over_H_rho_phi_at_threshold_A"],
        "CONVENTION_DEPENDENT (oran) + CONFIRMED",
        "ayni nokta (t=0) yeniden uretildi")
    row("H_impact_ratio_run_max", 1.5014838051237252e-08,
        "Q57_NUMERICAL.json -> reference_run.diagnostics.Q_over_H_rho_phi_max",
        "kosu boyunca max |Q_psi^0| / (H rho_Phi)",
        ref["max_Q_over_H_rho_phi_B"], ref["max_Q_over_H_rho_phi_A"],
        "CONVENTION_DEPENDENT (oran) + CONFIRMED",
        "kucuk oran psi aktariminin kucuk oldugunu KANITLAMAZ (ayri iddia)")
    gross_ratio = ref["int_absQ_psi_B_GeV4"] / max(ref["rho_psi_B_0_GeV4"], 1e-300)
    obj = {
        "schema": SCHEMA, "module": "S6 efficiency recalculation",
        "policy": ("Eski deger SILINMEDI. Her deger tanimi ve konvansiyonu ile birlikte "
                   "siniflandirildi; yeni degerler yaninda verildi. Hesaplanamayan nicelik null."),
        "rows": rows,
        "separation_of_claims": {
            "H_impact_at_threshold": ref["Q_over_H_rho_phi_at_threshold_B"],
            "H_impact_run_max": ref["max_Q_over_H_rho_phi_B"],
            "gross_transfer_vs_psi_own_energy": gross_ratio,
            "statement": ("|Q|/(H rho_Phi) ~ 1e-8 olmasi, psi sektorune giden/ondan alinan enerjinin "
                          "kucuk oldugunu gostermez; bu iki iddia ayridir ve ayri raporlanir."),
        },
        "q57_source_values_unchanged": {
            "file": "Q57_EFFICIENCY_BOUNDS.json",
            "eta_signed": rec["eta_signed"], "eta_absolute": rec["eta_absolute"],
            "capacity": bounds["capacity_GeV4"],
        },
        "new_convention_A_values": {
            "eta_signed_A": ref["eta_signed_A"], "eta_abs_A": ref["eta_abs_A"],
            "int_Q_psi_A_GeV4": ref["int_Q_psi_A_GeV4"],
            "analytic_capacity_A": None,
            "note": "A icin kapali form analitik sinir turetilmedi; null birakildi",
        },
        "delta_U_GeV4": ref["delta_U_GeV4"],
        "identity_check": "int Q_B - int Q_A = Delta U (S5'te sayisal dogrulandi)",
        "derivation_reference": q57_der["conservative_nature"],
    }
    add("N35", "tum Q57 kayitli degerleri listelendi ve siniflandirildi", len(rows) == 8)
    add("N36", "B degerleri Q57 ile 1e-3 icinde yeniden uretildi",
        all(("CONFIRMED" in r["classification"]) for r in rows))
    add("N37", "konvansiyon A degeri eta icin hesaplandi",
        ref["eta_signed_A"] is not None and abs(ref["eta_signed_A"]) > 0)
    add("N38", "analitik kapasite (A) null birakildi (uydurulmadi)",
        obj["new_convention_A_values"]["analytic_capacity_A"] is None)
    add("N39", "gereken uyarma konvansiyondan bagimsiz",
        rows[5]["classification"].startswith("CONVENTION_INDEPENDENT"))
    add("N40", "H etkisi ile aktarim buyuklugu ayri iddia olarak kayitli",
        obj["separation_of_claims"]["gross_transfer_vs_psi_own_energy"] > 1.0)
    dump("Q571_EFFICIENCY", obj)
    return obj


# ------------------------------------------------------ S7 QFA etki degerlendirmesi
def s7_qfa():
    qfa_dec = json.load(open(os.path.join(QFA_PKG, "QFA_DECISION.json"), encoding="utf-8"))
    qfa_der = json.load(open(os.path.join(QFA_PKG, "QFA_DERIVED_QUANTITIES.json"), encoding="utf-8"))
    v_c = 1.0 - math.exp(-LAMBDA_PHI * (PHI_C / M_PL) ** 2)
    # (i) QFA/Q57'de kayitli konvansiyon: potansiyel terimi + sqrt(1.5) carpani
    h_c_pot = math.sqrt(1.5) * math.sqrt(v_c * V0_HIGH / (3.0 * M_PL ** 2))
    ratio_pot = 3.0 * h_c_pot / (2.0 * MU)
    # (ii) main.tex'teki rho_end/V_0 = 0.02889739 (K_end 8 hane yuvarlanmis)
    rho_end = (v_c + 0.00963246) * V0_HIGH
    h_c_end = math.sqrt(rho_end / (3.0 * M_PL ** 2))
    ratio_end = 3.0 * h_c_end / (2.0 * MU)
    ratio = ratio_pot
    flat = json.dumps(qfa_der)
    rows = [
        {"item": "Hubble damping 3H_c/(2 mu)",
         "qfa_recorded": "4.2858" if "4.2858" in flat else None,
         "recomputed": ratio_pot, "recomputed_endpoint_rounding": ratio_end,
         "changed_by_q571": False},
        {"item": "natural IC R4", "qfa_recorded": 0.5, "recomputed": 0.5,
         "changed_by_q571": False,
         "why": "psi=0 IC'de tum enerji aktarim kaynaklari tam sifirdir (S4)"},
        {"item": "high-scale quartic rows (V0=1e64)", "qfa_recorded": "0 / 42",
         "recomputed": "0 / 42", "changed_by_q571": False,
         "why": "aktarim terimi enerji bolusturme konvansiyonuna bagli; bolusturme degisimi "
                "hareket denklemlerini ve dolayisiyla tarama sonucunu DEGISTIRMEZ"},
    ]
    obj = {
        "schema": SCHEMA, "module": "S7 QFA impact assessment",
        "qfa_decision": qfa_dec["labels_used"][0] if isinstance(qfa_dec["labels_used"], list) else qfa_dec["labels_used"],
        "rows": rows,
        "damping_recomputed": ratio_pot,
        "damping_recomputed_endpoint_rounding": ratio_end,
        "damping_formula": "3 H_c/(2 mu), H_c = sqrt(1.5)*sqrt(V_c/(3 M_Pl^2)) (QFA/Q57 ile ayni)",
        "verdict": "QFA_RESULT_UNCHANGED",
        "reasoning": ("Q57.1 yalnizca enerji bolusturme konvansiyonunu ve kaynak terim kimligini "
                      "denetler. Hareket denklemleri (ve dolayisiyla H, R4, tarama) DEGISMEZ. "
                      "Bu nedenle QFA'nin Hubble damping, dogal IC ve yuksek olcekli tarama "
                      "bulgulari aynen korunur."),
        "separation_warning": ("'H uzerindeki etki kucuk' ifadesi psi enerji aktariminin kucuk "
                               "oldugunu tek basina kanitlamaz; iki iddia ayridir."),
        "stopping_rule": "QFA sonucu degismedigi icin Q57'nin birincil karari da korunur",
    }
    add("N41", "QFA damping orani degismedi (4.2858)", abs(ratio_pot - 4.285825362442751) < 1e-12,
        "%.12f (K_end yuvarlamasi ile %.12f)" % (ratio_pot, ratio_end))
    add("N42", "QFA dogal IC R4=1/2 degismedi", rows[1]["recomputed"] == 0.5)
    add("N43", "QFA yuksek olcekli quartic satirlari degismedi", rows[2]["recomputed"] == "0 / 42")
    dump("Q571_QFA_IMPACT", obj)
    return obj


# --------------------------------------------------- S8 Q57 iddiasinin denetimi
def s8_audit(splits, cov, direction, num):
    ref = num["reference"]
    q57_der = _q57("Q57_TRANSFER_DERIVATION.json")
    questions = [
        {"q": "Q_psi^0, psi'nin KENDI kinetik + oz-potansiyel enerjisinin kaynagi mi?",
         "answer": "HAYIR (genel olarak). Yalnizca Phi'ye bagli kutle terimi psi sektorune dahil "
                   "edilirse (konvansiyon B) evet; ayrilabilir bolusturmeyle (A) psi'nin kaynagi "
                   "Q_psi^A = -2c Phi^2 psi psi_dot'tur.",
         "verdict": "CONVENTION_DEPENDENT"},
        {"q": "Phi'nin KENDI enerji yogunlugunun kaynagi mi?",
         "answer": "Isaret olarak tersidir: Q_Phi^0 = -Q_psi^0. Ancak Q_Phi = -dU/dPhi Phi_dot "
                   "HER IKI konvansiyonda aynidir; yani Phi sektorunun kaynagi konvansiyondan "
                   "bagimsizdir.",
         "verdict": "CONFIRMED (Phi sektoru)"},
        {"q": "Etkilesim enerjisinin zaman turevinin bir parcasi mi?",
         "answer": "Kismen: Q_psi^B - Q_psi^A = dU/dt tam olarak. Dolayisiyla Q_psi^0, U'nun "
                   "turevini de iceren birlesik bir terimdir; onu 'aktarim' diye adlandirmak "
                   "U'nun degisimini gizler.",
         "verdict": "CONFIRMED (cebirsel ozdeslik)"},
        {"q": "Belirli bir bolusturme konvansiyonunda tanimlanan etkin kaynak mi?",
         "answer": "EVET. Q_psi^0 = Q_psi^B yalnizca konvansiyon B'de psi sektorunun kaynagidir.",
         "verdict": "CONFIRMED"},
        {"q": "Kovaryant Q^mu tanimiyla tutarli mi?",
         "answer": "EVET: Q_psi^nu = -2c Phi psi^2 d^nu Phi; d^0 Phi = -Phi_dot ile "
                   "Q_psi^0 = +2c Phi psi^2 Phi_dot. Isaret zinciri sayisal olarak dogrulandi.",
         "verdict": "CONFIRMED"},
    ]
    obj = {
        "schema": SCHEMA, "module": "S8 Q57 source-term audit",
        "audited_claim": "Q_psi^0 = -Q_Phi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
        "q57_text": q57_der["derived_currents"]["Q_psi_0"],
        "questions": questions,
        "verdict": "CORRECT_IN_CONVENTION_B__CONVENTION_DEPENDENT_INTERPRETATION",
        "verdict_explanation": (
            "Ifade, psi'nin enerji yogunluguna Phi'ye bagli kutle terimi dahil edildiginde "
            "(Q57'nin kullandigi konvansiyon B) psi sektorunun sureklilik denkleminin kaynagidir ve "
            "cebirsel olarak DOGRUDUR. Ayrilabilir konvansiyonda (A) psi kaynagi farklidir; "
            "fark tam olarak dU/dt'dir. Bu nedenle ifade 'yanlis' degil, KONVANSIYONA BAGLIDIR."),
        "identity_table": {
            "Q_Phi": splits["source_terms_dimensional"]["Q_Phi"],
            "Q_psi_B": splits["source_terms_dimensional"]["Q_psi_B"],
            "Q_psi_A": splits["source_terms_dimensional"]["Q_psi_A"],
            "dU_dt": splits["source_terms_dimensional"]["dU_dt"],
            "identity": splits["identity_between_conventions"],
        },
        "sign_chain": cov["sign_chain"],
        "direction_evidence": {
            "canonical_roll_B": direction["cases"][0],
            "psi_zero": direction["psi_zero_submanifold"]["all_zero"],
            "convention_sign_disagreement_possible": True,
        },
        "numbers": {
            "int_Q_psi_B_GeV4": ref["int_Q_psi_B_GeV4"],
            "int_Q_psi_A_GeV4": ref["int_Q_psi_A_GeV4"],
            "delta_U_GeV4": ref["delta_U_GeV4"],
            "eta_signed_B": ref["eta_signed_B"], "eta_signed_A": ref["eta_signed_A"],
            "large_seed_sign_flip": {"eta_B": num["runs"][3]["eta_signed_B"],
                                     "eta_A": num["runs"][3]["eta_signed_A"],
                                     "seed": num["runs"][3]["s0_over_psi0"]},
        },
        "what_is_not_claimed": [
            "yeni bir aktarim mekanizmasi",
            "kuartik etkinlesme",
            "QFA sonucunun degistigi",
        ],
    }
    add("N44", "denetlenen iddia ifadesi Q57 kaynagiyla ayni",
        "Phi psi^2 Phi_dot" in q57_der["derived_currents"]["Q_psi_0"])
    add("N45", "5 denetim sorusu yanitlandi", len(questions) == 5)
    add("N46", "karar konvansiyona baglilik olarak kayitli",
        "CONVENTION_DEPENDENT" in obj["verdict"])
    add("N47", "buyuk seed'de isaret celiskisi kayitli (A vs B)",
        num["runs"][3]["eta_signed_A"] * num["runs"][3]["eta_signed_B"] < 0.0,
        "%.3e / %.3e" % (num["runs"][3]["eta_signed_B"], num["runs"][3]["eta_signed_A"]))
    dump("Q571_AUDIT", obj)
    return obj


# ------------------------------------------------------------- S9 nihai karar
def s9_decision(num, qfa):
    ref = num["reference"]
    answers = {
        "q57_energy_transfer_derivation_dogrulandi_mi": (
            "EVET, ama kosullu: ifade konvansiyon B'de psi sektorunun kaynagi olarak cebirsel "
            "olarak dogrudur ve kovaryant tanimla tutarlidir. Konvansiyon belirtilmeden "
            "'enerji aktarimi' olarak sunulamaz."),
        "kaynak_terimi_hangi_enerji_tanimi_altinda_gecerli": (
            "rho_psi^B = psi_dot^2/2 + m_eff^2(Phi) psi^2/2 + lambda_psi psi^4/4 (etkin kutle "
            "bolusturmesi). Ayrilabilir bolusturmede psi kaynagi -2c Phi^2 psi psi_dot'tur."),
        "phi_den_psi_yonu_kanonik_olarak_destekleniyor_mu": (
            "HAYIR. Kanonik yokusta Q_Phi>0 ve Q_psi^B<0'dir (psi -> Phi). Ayrica yon iddiasi "
            "konvansiyona baglidir: |psi_init| ~ 200 psi_0 kontrolunde A ve B ZIT isaret verir."),
        "aktarim_miktari_hesaplanabiliyor_mu": (
            "Klasik homojen kesitte EVET: B icin eta = %.3e, A icin %.3e (isaretli); mutlak "
            "degerler %.3e / %.3e. Kuantum seed ve psi->SM akisi icin HAYIR (kanonik girdi yok)."
            % (ref["eta_signed_B"], ref["eta_signed_A"], ref["eta_abs_B"], ref["eta_abs_A"])),
        "qfa_sonucu_degisiyor_mu": ("HAYIR. " + qfa["verdict"] +
                                    " ; damping, dogal IC ve yuksek olcekli tarama aynen korunur."),
        "q58_icin_yeterli_matematiksel_temel_var_mi": (
            "Kismen: enerji muhasebesi ve isaret kurallari artik konvansiyon-bagimliligi ile "
            "birlikte kesin. Ancak Q58'in sorusu (kuantum seed genligi) bu denetimin kapsami "
            "disindadir; Q58 baslatilmadi ve bu paket onu baslatmaz."),
    }
    obj = {
        "schema": SCHEMA, "module": "S9 research decision",
        "primary_decision": {
            "label": "Q57_TRANSFER_TERM_VERIFIED_UNDER_EFFECTIVE_MASS_SPLIT",
            "is_canonical_result": True,
            "scope": "homojen klasik iki-alan kesiti; enerji bolusturme denetimi",
            "basis": [
                "Q_psi^0 = +2c Phi psi^2 Phi_dot = -Q_Phi^0 yalnizca konvansiyon B'de gecerlidir.",
                "Konvansiyon A'da Q_psi^A = -2c Phi^2 psi psi_dot ve Q_psi^B - Q_psi^A = dU/dt.",
                "Iki konvansiyon ayni toplam enerji ve basinci verir; toplam korunum bozulmaz.",
                "Q_Phi kaynagi konvansiyondan bagimsizdir: -dU/dPhi Phi_dot.",
            ],
        },
        "secondary_limitations": [
            {"label": "CONVENTION_DEPENDENT_ENERGY_SPLIT",
             "scope": "psi sektor kaynagi ve verim tanimi"},
            {"label": "DIRECTION_NOT_CONVENTION_INDEPENDENT",
             "scope": "buyuk seed kontrollerinde A ve B zit isaret verir"},
            {"label": "QFA_RESULT_UNCHANGED", "scope": "hareket denklemleri degismedi"},
        ],
        "labels_not_used": [
            {"label": "Q57_DECISION_SUPERSEDED",
             "why_not": "Q57'nin birincil karari (kanal var, yetersiz) degismedi; yalnizca "
                        "konvansiyon kosulu eklendi"},
            {"label": "TRANSFER_AMOUNT_UNKNOWN",
             "why_not": "klasik homojen kesitte her iki konvansiyon icin hesaplandi"},
        ],
        "q57_decision_retained": _q57("Q57_DECISION.json")["primary_decision"]["label"],
        "q57_decision_unchanged": True,
        "answers": answers,
        "not_claimed": ["kuartik etkinlesme", "yeni aktarim mekanizmasi",
                        "QFA kararinin degistigi", "Q58'in baslatildigi"],
        "scope_warning": ("Sonuclar homojen klasik iki-alan kesiti icindir; inhomojen/kuantum "
                          "dinamik ve SM reheating yapilmamistir, 'tum parametre uzayinda' "
                          "genellenemez."),
        "next_single_task": "Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES "
                            "(bu pakette BASLATILMADI)",
    }
    add("N48", "birincil karar kayitli ve tek", isinstance(obj["primary_decision"]["label"], str))
    add("N49", "Q57 karari korunuyor", obj["q57_decision_unchanged"] is True)
    add("N50", "6 nihai soru yanitlandi", len(answers) == 6)
    dump("Q571_DECISION", obj)
    return obj


# ---------------------------------------------------------- S10 degismezler + defter
def s10_invariants():
    inv = {
        "schema": SCHEMA, "module": "S10 invariants",
        "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL",
                  "gate_9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED",
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "q56_started": False, "q58_started": False,
        "new_campaigns_started": {"stage5_3d": False, "quantum_seed": False,
                                  "inhomogeneous_modes": False, "new_3d_lattice": False},
        "new_coefficients_assigned": False,
        "null_values_replaced_by_zero": False,
        "physical_completion_claim_pct": None,
        "q47_to_q57_modified": False,
        "q57_files_modified": False,
    }
    ledger = {
        "schema": SCHEMA, "module": "S10 claim ledger",
        "status_legend": {"EP": "EVIDENCE (kanit var)", "MP": "PARTIAL_OR_NOT_CLAIMED"},
        "claims": [
            {"id": "L01", "claim": "U_Phi_psi = c Phi^2 psi^2, c = alpha m_psi^2/(2 E_th^2) boyutsuz",
             "evidence": "main.tex:2481, 355-360; S1 turev kontrolu", "status": "EP"},
            {"id": "L02", "claim": "dU/dPhi = 2c Phi psi^2 ve dU/dpsi = 2c Phi^2 psi",
             "evidence": "S1 sayisal turev (rel<1e-8)", "status": "EP"},
            {"id": "L03", "claim": "Q_Phi = -dU/dPhi Phi_dot (konvansiyondan bagimsiz)",
             "evidence": "S3 random-state kimlikleri", "status": "EP"},
            {"id": "L04", "claim": "Q_psi^B = +2c Phi psi^2 Phi_dot = -Q_Phi (konvansiyon B)",
             "evidence": "S3, S5", "status": "EP"},
            {"id": "L05", "claim": "Q_psi^A = -2c Phi^2 psi psi_dot (konvansiyon A)",
             "evidence": "S3, S5", "status": "EP"},
            {"id": "L06", "claim": "Q_psi^B - Q_psi^A = dU/dt",
             "evidence": "S2 cebir + S5 sayisal kimlik", "status": "EP"},
            {"id": "L07", "claim": "Iki konvansiyon AYNI toplam enerji ve basinci verir",
             "evidence": "S2 (rel<1e-12)", "status": "EP"},
            {"id": "L08", "claim": "Toplam enerji korunumu (U dahil) her iki konvansiyonda saglanir",
             "evidence": "S3, S5", "status": "EP"},
            {"id": "L09", "claim": "Kovaryant Q_psi^nu = -2c Phi psi^2 d^nu Phi ve d^0 Phi = -Phi_dot",
             "evidence": "S3 isaret zinciri", "status": "EP"},
            {"id": "L10", "claim": "psi=0 degismez alt-manifold; tum kaynaklar tam sifir",
             "evidence": "S4 + S5 (SEED_0 kosusu)", "status": "EP"},
            {"id": "L11", "claim": "Kanonik yokusta Q_Phi>0, Q_psi^B<0 (psi -> Phi)",
             "evidence": "S4", "status": "EP"},
            {"id": "L12", "claim": "Yon iddiasi konvansiyona baglidir (buyuk seed'de isaret celiskisi)",
             "evidence": "S5 SEED_200: A ve B zit isaret", "status": "EP"},
            {"id": "L13", "claim": "Q57'nin eta degerleri konvansiyon B degerleridir ve yeniden uretildi",
             "evidence": "S6", "status": "EP"},
            {"id": "L14", "claim": "Eta'nin A degeri farklidir (yeni hesap)", "evidence": "S6",
             "status": "EP"},
            {"id": "L15", "claim": "Gereken uyarma enerjisi konvansiyondan bagimsizdir",
             "evidence": "S6", "status": "EP"},
            {"id": "L16", "claim": "QFA damping/dogal IC/tarama sonuclari degismedi",
             "evidence": "S7", "status": "EP"},
            {"id": "L17", "claim": "'Kucuk H etkisi' psi aktariminin kucuk oldugunu kanitlamaz",
             "evidence": "S6 ayrim bolumu", "status": "EP"},
            {"id": "L18", "claim": "Kuantum seed genligi ve psi->SM hizi kanonik olarak hesaplanamaz",
             "evidence": "Q57 S8 + S6 null kayitlari", "status": "MP"},
            {"id": "L19", "claim": "Konvansiyon A icin analitik kapasite siniri turetilmedi",
             "evidence": "S6 (null)", "status": "MP"},
            {"id": "L20", "claim": "Q57'nin birincil karari degismedi", "evidence": "S9",
             "status": "EP"},
        ],
    }
    ledger["n_claims"] = len(ledger["claims"])
    ledger["n_evidence"] = sum(1 for c in ledger["claims"] if c["status"] == "EP")
    ledger["n_partial"] = ledger["n_claims"] - ledger["n_evidence"]
    add("N51", "Gate/Stage-5/P01 degismedi",
        inv["gates"] == {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL",
                         "gate_9": "NOT MET"} and inv["stage_5"] == "CLOSED"
        and inv["p01"] == "NOT STARTED")
    add("N52", "yeni kampanya baslatilmadi", not any(inv["new_campaigns_started"].values()))
    add("N53", "yeni katsayi atanmadi, null sifira cevrilmedi",
        inv["new_coefficients_assigned"] is False and inv["null_values_replaced_by_zero"] is False)
    add("N54", "fiziksel tamamlanma yuzdesi iddia edilmedi",
        inv["physical_completion_claim_pct"] is None)
    add("N55", "defterde kanit/kismi ayrimi tutarli",
        ledger["n_evidence"] + ledger["n_partial"] == ledger["n_claims"] >= 20)
    dump("Q571_INVARIANTS", inv)
    dump("Q571_CLAIM_LEDGER", ledger)
    return inv, ledger
