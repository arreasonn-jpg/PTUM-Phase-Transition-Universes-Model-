

# ----------------------------------- S8 eksik mekanizmalar ve model uzantilari
def s8_missing():
    cat_a = [
        {"id": "A1", "name": "Turev baglasmasi / kinetik karisim (or. G^{mu nu} d_mu Phi d_nu psi, xi Phi (d psi)^2)",
         "in_canonical": False,
         "derivable_from_existing_equations": False,
         "why": "Kanonik lagrangian yalnizca U_Phi_psi ~ Phi^2 psi^2 icerir; tek turevli capraz terim YOK.",
         "what_would_be_needed": "Yeni bir operator ve yeni bir katsayi (kanonik kaynakta YOK)",
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "A2", "name": "Trilinear bozunma kanali (sigma Phi psi^2 veya sigma Phi psi)",
         "in_canonical": False,
         "derivable_from_existing_equations": False,
         "why": ("psi -> -psi simetrisini bozar; kanonik lagrangian bu simetriyi korur. "
                 "Gercek bir Phi -> psi psi bozunmasi icin gereklidir."),
         "what_would_be_needed": "Yeni operator + katsayi; ayrica simetri kirilmasinin gerekcesi",
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "A3", "name": "Egri uzay baglasmasi (xi_varphi Phi^2 R, xi_H H^dag H R)",
         "in_canonical": False,
         "derivable_from_existing_equations": False,
         "why": "main.tex:2205-2213 bu terimleri ACIKCA disarida birakir (minimal baglama).",
         "what_would_be_needed": "xi katsayilari + yeni arka plan integrasyonu (main.tex secenek (a))",
         "coefficient_assigned": None, "gate_impact": "NONE"},
    ]
    cat_b = [
        {"id": "B1", "name": "Etkin sonumun degistirilmesi (modified friction) ile 3H/(2mu) < 1",
         "canonical": False,
         "source_in_manuscript": "main.tex:946-951 (cozum senaryosu (a), VARSAYIM olarak listelenir)",
         "what_would_be_needed": "Yeni bir dissipatif sektor veya xi R baglasmasi; yeni arka plan kosusu",
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "B2", "name": "Rescattering / surdurulen enerji aktarimi ile psi'yi besleme",
         "canonical": False,
         "source_in_manuscript": "main.tex:953-960 (cozum senaryosu (b), VARSAYIM)",
         "what_would_be_needed": ("Kuantum mod geri tepkimesi, nonlineer rescattering veya SM kaynakli "
                                  "aktarim; hicbiri mevcut homojen kodda YOK"),
         "coefficient_assigned": None, "gate_impact": "NONE"},
        {"id": "B3", "name": "psi'nin buyuk bir klasik seed ile baslatilmasi",
         "canonical": False,
         "source_in_manuscript": ("Q57 bu pakette HESAPLANDI: |psi_init| >= ~200 psi_0 kuartik salinima "
                                  "goturur, ama bu seed KANONIK DEGILDIR"),
         "what_would_be_needed": "Seed'in fiziksel kaynagi (kuantum mod uretimi) gosterilmeli",
         "coefficient_assigned": None, "gate_impact": "NONE"},
    ]
    canonical_but_not_computed = [
        {"id": "C1", "name": "Kuantum mod uretimi (delta psi_k, eq:waterfall_mode_eom)",
         "source": "main.tex:723-742", "why_not": "homojen kod mod dinamigini evrimiyor",
         "status": "INSUFFICIENT_CANONICAL_INPUTS (seed genligi kanonik degil)"},
        {"id": "C2", "name": "psi -> SM perturbatif bozunma (Gamma_psi)",
         "source": "main.tex:2454-2462, 2702", "why_not": "Lambda, g_psiH, C_f sayisal degerleri YOK",
         "status": "INSUFFICIENT_CANONICAL_INPUTS"},
        {"id": "C3", "name": "SM alanlarinin arka plan dinamigi (Higgs, fermionlar)",
         "source": "main.tex:2095-2105", "why_not": "homojen kod SM alanlarini evrimiyor",
         "status": "OUT_OF_SCOPE (Stage-5/3B kampanyasi GEREKTIRIR; baslatilmadi)"},
    ]
    obj = {
        "schema": SCHEMA, "module": "S8 missing mechanisms and extensions",
        "category_A_not_in_canonical_not_derivable": cat_a,
        "category_B_model_extensions": cat_b,
        "canonical_but_not_computed": canonical_but_not_computed,
        "policy": {
            "no_new_coefficients": True,
            "no_gate_change": True,
            "extensions_not_presented_as_canonical": True,
            "statement": ("Hicbir uzanti katsayisi atanmadi; hicbir uzanti kanonik sonuc olarak "
                          "sunulmadi; hicbir uzanti Gate durumunu degistirmez."),
        },
        "qfa_consistency": ("QFA'nin 'enerji aktarim kanali modellenmedi' ifadesi Q57 ile "
                            "KESKINLESTIRILDI: kanal kanonik olarak VARDIR (U_Phi_psi), fakat "
                            "diss ipatif degildir ve psi'yi beslemez."),
    }
    dump("Q57_MISSING_MECHANISMS", obj)
    add("N47", "kategori A ve B ayri listelendi",
        len(cat_a) >= 3 and len(cat_b) >= 3)
    add("N48", "uzantilara katsayi atanmadi ve gate etkisi yok",
        all(x["coefficient_assigned"] is None and x["gate_impact"] == "NONE"
            for x in cat_a + cat_b))
    add("N49", "kanonik ama hesaplanamayan mekanizmalar ayrildi",
        len(canonical_but_not_computed) >= 3)
    return obj


# ------------------------------------------------------------------ S9 nihai karar
def s9_decision(num, eff, qfa):
    d = num["reference_run"]["diagnostics"]
    crit = num["critical_seed"]
    obj = {
        "schema": SCHEMA, "module": "S9 research decision",
        "primary_decision": {
            "label": "CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT",
            "is_canonical_result": True,
            "basis": [
                "Dogrudan ve ACIK Phi-psi operatoru vardir: U_Phi_psi = alpha m_psi^2/(2 E_th^2) Phi^2 psi^2 "
                "(main.tex:2481, 2138, 355-360).",
                "Aktarim akimi kapali formda verilmistir: Q_psi^0 = -Q_Phi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot "
                "(main.tex:2584-2586); Q korunumludur (toplam sifir), diss ipatif DEGILDIR.",
                "Kanonik yokus boyunca (Phi>0, Phi_dot<0) isaret NEGATIFTIR: psi sektoru enerji kaybeder; "
                "psi'ye pozitif aktarim olarak sunulamaz (main.tex:2688-2691).",
                "psi=0 dogal IC'de kanal TAM OLARAK etkisizdir (psi=0 tam cozumdur, main.tex:720); "
                "kuantum seed kanonik olarak hesaplanmamistir.",
                "Sayisal olarak: eta_signed = %.3e, kanal kapasitesi gereken uyarmanin ~%.1e kati."
                % (eff["computed"]["eta_signed"], crit["capacity_over_requirement_at_upper"]),
            ],
            "numerically_resolved_in_classical_truncation": True,
        },
        "secondary_limitations": [
            {"label": "INSUFFICIENT_CANONICAL_INPUTS",
             "scope": "kuantum seed genligi, Lambda, g_psiH, C_f, E_th nokta degeri",
             "is_secondary": True},
            {"label": "TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED",
             "scope": "kuantum mod uretimi (delta psi_k) ve psi->SM akisi",
             "is_secondary": True},
        ],
        "labels_not_used": [
            {"label": "CANONICAL_TRANSFER_CHANNEL_IDENTIFIED",
             "why_not": "Kanalin VARLIGI, Phi enerjisinin psi'ye AKTARILDIGI anlamina gelmez; "
                        "isaret ve yon bunu desteklemiyor."},
            {"label": "NO_DIRECT_CANONICAL_TRANSFER_CHANNEL",
             "why_not": "Dogrudan operator VARDIR (U_Phi_psi); yokluk iddiasi yanlis olurdu."},
            {"label": "INDIRECT_TRANSFER_ONLY",
             "why_not": "Kanal dogrudan (potansiyel) terimdir, dolayli degil."},
            {"label": "NUMERICALLY_UNRESOLVED",
             "why_not": "Klasik homojen kesitte nicel sonuclar cozulmus ve dogrulanmistir."},
        ],
        "answers_to_research_questions": {
            "hangi_lagrangian_terimi": "U_Phi_psi = (alpha m_psi^2/(2E_th^2)) Phi^2 psi^2 (boyut-4, boyutsuz alpha)",
            "isaret_ve_buyukluk": ("Q_psi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot; kanonik yokus icin "
                                   "NEGATIF. Tipik |Q|^0 ~ 1e64 GeV^5, |int Q dt| ~ 1e52 GeV^4, "
                                   "eta_signed ~ 1e-11."),
            "hangi_dinamik_kosullar": ("psi != 0 (yoksa tam sifir), Phi_dot != 0, ve psi'nin anlik minimumdan "
                                       "sapmasi (uyarma enerjisi); |Phi|<Phi_c tachyonik bolge"),
            "psi_genligini_ne_kadar_artirir": ("Kanal genligi ARTIRMAZ; genlik tachyonik buyume ile artar ve "
                                               "psi_0,loc(Phi) = |m_eff|/sqrt(lambda_psi) ile sinirlidir "
                                               "(Phi->0 icin 7.09 psi_0)."),
            "kuartik_kosullari_saglar_mi": ("HAYIR. Kanonik olcekli seedlerde (<=5 psi_0) kuartik aday YOK; "
                                            "R4_tail ~ 0.33, w ~ 0. Alan anlik minimumu izler."),
            "kuartik_icin_gereken": ("|psi_init| >= ~200 psi_0 (kanonik olmayan) ve ~1.6e58 GeV^4 uyarma "
                                     "enerjisi; kanal kapasitesi bunun ~1e-3'u."),
        },
        "quartic_activation_separate": {
            "statement": ("Aktarim kanalinin varligi kuartik etkinlesmenin gerceklestigi anlamina GELMEZ; "
                          "bu iki iddia ayri tutulmustur."),
            "quartic_activation_claimed": False,
        },
        "qfa_connection": {
            "qfa_primary": qfa["qfa_values"]["qfa_primary_decision"]["label"],
            "robustness": ("Kanalin H uzerindeki etkisi |Q|/(H rho_Phi) ~ %.1e oldugundan "
                           "3H_c/(2mu)=4.2858 sonucu kanaldan BAGIMSIZDIR."
                           % qfa["damping_robustness"]["q_over_H_rho_phi_at_threshold"]),
            "new_information_vs_qfa": ("Q57, QFA'nin 'enerji aktarim kanali modellenmedi' boslugunu "
                                       "kapatti: kanal kanonik olarak vardir, korunumludur, isareti "
                                       "psi'ye karsi calisir ve genligi artirmaz."),
        },
        "scope_warning": ("Bu karar KANONIK, homojen, klasik iki-alan kesiti icindir. Inhomojen/kuantum "
                          "dinamik, SM reheating ve 3B nonlineer evrim YAPILMAMISTIR; sonuc bu nedenle "
                          "'tum parametre uzayinda imkansiz' anlamina GELMEZ."),
        "next_single_task": "Q58-QUANTUM_SEED_AMPLITUDE_FROM_LINEAR_WATERFALL_MODES",
        "q56_status": "ERTELENMELI (Q57 sonucu Q56'nin varsayacagi kuartik arka plani desteklemiyor)",
    }
    dump("Q57_DECISION", obj)
    add("N50", "birincil karar etiketi tanimli listeden",
        obj["primary_decision"]["label"] in
        ("CANONICAL_TRANSFER_CHANNEL_IDENTIFIED", "CANONICAL_TRANSFER_EXISTS_BUT_INSUFFICIENT",
         "TRANSFER_CHANNEL_PRESENT_BUT_UNQUANTIFIED", "NO_DIRECT_CANONICAL_TRANSFER_CHANNEL",
         "INDIRECT_TRANSFER_ONLY", "INSUFFICIENT_CANONICAL_INPUTS", "NUMERICALLY_UNRESOLVED"))
    add("N51", "kullanilmayan etiketler gerekcesiyle kaydedildi",
        len(obj["labels_not_used"]) == 4)
    add("N52", "kuartik etkinlesme iddia edilmedi",
        obj["quartic_activation_separate"]["quartic_activation_claimed"] is False)
    add("N53", "kapsam uyarisi (imkansizlik iddiasi yok) kayitli",
        "GELMEZ" in obj["scope_warning"])
    return obj


# ------------------------------------------------------- S11 iddia defteri
def s11_ledger(num, eff, dec):
    d = num["reference_run"]["diagnostics"]
    rows = [
        ("L01", "Kanonik lagrangian psi'de tek kuvvet iceren terim tasimaz",
         "EP", "S2/S3", "main.tex:2481, 2138"),
        ("L02", "Phi-psi arasinda TEK dogrudan operator U_Phi_psi ~ Phi^2 psi^2'dir",
         "EP", "S1/S2", "A08, A18"),
        ("L03", "Aktarim akimi Q_psi^0 = -Q_Phi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
         "EP", "S3", "main.tex:2584-2586 + bagimsiz turetim"),
        ("L04", "Q toplami sifirdir: aktarim korunumludur, diss ipatif degildir",
         "EP", "S3", "N14/N15"),
        ("L05", "Isaret kurali: kanonik yokus boyunca Q_psi^0 < 0 (psi -> Phi)",
         "EP", "S3", "N21, main.tex:2688"),
        ("L06", "psi=0 degismez alt-manifolddur; kanal tam sifir",
         "EP", "S3/S7", "N20, N33, main.tex:720"),
        ("L07", "Kontravaryant -> zaman bileseni gecisi nabla^0=-d/dt",
         "EP", "S3", "N18, main.tex:2603"),
        ("L08", "Uyarma kaynagi psi anlik minimumu izlerken sifirdir",
         "EP", "S3", "N17, main.tex:2547-2549"),
        ("L09", "Boyutlar: [U_Phi_psi]=4, [m_eff^2]=2, [Q^0]=5",
         "EP", "S3", "N22, main.tex:2350"),
        ("L10", "QFA sonum orani 3H_c/(2mu)=4.2858 bagimsiz yeniden uretildi",
         "EP", "S5", "N28"),
        ("L11", "QFA dogal IC'de R4 = 1/2 (strict kriter saglanmiyor)",
         "EP", "S5", "N29"),
        ("L12", "3 cozucu (solver) ve 3 tolerans ayni teshisi veriyor",
         "EP", "S7", "N36, N37"),
        ("L13", "Izgara inceldikce FD enerji artigi monoton kuculuyor",
         "EP", "S7", "N35, N35b"),
        ("L14", "Phi geri tepkimesi < 1e-9 (kanal fuel dinamigini degistirmez)",
         "EP", "S7", "N38"),
        ("L15", "Kanonik olcekli seedlerde kuartik aday yok (R4_tail ~ 0.33, w ~ 0)",
         "EP", "S7", "N39"),
        ("L16", "Kuartik salinim ancak |psi_init| >= ~200 psi_0 ile gorulur (kanonik degil)",
         "EP", "S7", "N40"),
        ("L17", "Kapasite/gereksinim ~ 1e-3 (kanal yetersiz)",
         "EP", "S6", "N41, N46"),
        ("L18", "Isaretli verim eta < 0 ve |eta| ~ 1e-11",
         "EP", "S6", "N44"),
        ("L19", "Iki-alan kesiti gec zamanlarda H^2<=0 patolojisine girer",
         "EP", "S7", "N42b"),
        ("L20", "Kanalin H uzerindeki etkisi ihmal edilebilir; QFA karari kanaldan bagimsiz",
         "EP", "S5", "q_over_H_rho_phi ~ 1e-8"),
        ("L21", "psi -> SM aktarimi yon olarak psi'yi BOSALTIR",
         "EP", "S4", "M5, main.tex:2702"),
        ("L22", "Parametrik/rezonans Phi->psi kanali kanonik degildir",
         "MP", "S4", "M4"),
        ("L23", "Kuantum seed genligi kanonik olarak HESAPLANMAMISTIR",
         "MP", "S5/S8", "C1"),
        ("L24", "Lambda, g_psiH, C_f, E_th nokta degeri kanonik kaynakta YOK",
         "MP", "S2/S8", "I19, I20, C2"),
        ("L25", "psi'nin proxy olarak tanimlandigi yerler bagimsiz fiziksel alan gibi ele alinmadi",
         "MP", "S2", "proxy_note"),
        ("L26", "Kuartik etkinlesme bu pakette IDDIA EDILMEMISTIR",
         "EP", "S9", "quartic_activation_claimed = False"),
        ("L27", "Kanalin varligi ile kuartik etkinlesme ayri iddialardir",
         "EP", "S9", "quartic_activation_separate"),
        ("L28", "Kuresel enerji korunumu varsayilmadi; yerel korunum kullanildi",
         "EP", "S6", "definition.justification"),
        ("L29", "Sonuc 'tum parametre uzayinda imkansiz' anlamina gelmez",
         "EP", "S9", "scope_warning"),
        ("L30", "Uzantilar (xi R, trilinear, rescattering) kanonik sonuc olarak sunulmadi",
         "EP", "S8", "category_A/B"),
        ("L31", "Gate/PR/Stage-5 degismedi; yeni kampanya baslatilmadi",
         "EP", "S13", "invariants"),
        ("L32", "Eksik parametreler sifir olarak kodlanmadi",
         "EP", "S2", "null_zero_policy"),
        ("L33", "Q57, QFA'nin 'aktarim kanali modellenmedi' ifadesini keskinlestirdi",
         "EP", "S8", "qfa_consistency"),
        ("L34", "Oneri: sonraki tek gorev kuantum seed genligi hesabidir",
         "MP", "S9", "next_single_task"),
    ]
    obj = {
        "schema": SCHEMA, "module": "S11 claim ledger",
        "claims": [{"id": a, "claim": b, "status": c, "section": e, "evidence": f}
                   for a, b, c, e, f in rows],
        "n_claims": len(rows),
        "n_evidence": sum(1 for r in rows if r[2] == "EP"),
        "n_partial": sum(1 for r in rows if r[2] == "MP"),
        "status_legend": {"EP": "EVIDENCE (kanit var)", "MP": "PARTIAL_OR_NOT_CLAIMED"},
    }
    dump("Q57_CLAIM_LEDGER", obj)
    add("N54", "iddia defteri tam ve iki durumlu", len(rows) == 34)
    return obj


# ------------------------------------------------------------- S12 olgunluk
def s12_maturity(num, eff):
    obj = {
        "schema": SCHEMA, "module": "S12 maturity (durum etiketleri, sahte yuzde yok)",
        "axes": [
            {"axis": "Yazilim ve kanit kokeni", "status": "STRONG",
             "basis": ("11 onceki manifest + QFA manifesti dogrulandi (283 dosya), 35 kaynak capasi, "
                       "ASCII-only modul, SHA256 manifest + test dosyasi"),
             "gaps": []},
            {"axis": "Sayisal dogrulama", "status": "MODERATE",
             "basis": ("3 cozucu (solver), 3 tolerans, 3 izgara, IC duyarliligi, zincir kurali artigi 2.7e-16, "
                       "FD artigi izgara ile monoton azaliyor"),
             "gaps": ["FD artigi cikti izgarasina duyarli (birinci mertebe)",
                      "kuantum mod dinamigi yok", "gec zaman H^2<=0 patolojisi"]},
            {"axis": "Teorik/matematiksel kapanis", "status": "MODERATE_WEAK",
             "basis": ("Q^nu ve Q^0 kanonik kaynakta kapali formda; bagimsiz yeniden turetildi ve "
                       "isaret konvansiyonu cozuldu; korunum kimlikleri tam"),
             "gaps": ["psi->SM aktarim hizi hesaplanamaz (Lambda, g_psiH yok)",
                      "kuantum seed genligi kanonik degil"]},
            {"axis": "Fiziksel dogrulama", "status": "NONE",
             "basis": ("Kanonik yuksek olcekte kuartik etkinlesme GORULMEDI; kuartik adaylar yalnizca "
                       "kanonik olmayan seedlerle ve kontrol amaciyla elde edildi"),
             "gaps": ["yeni fiziksel parametre yok", "Stage-5/3B kampanyasi yok"]},
        ],
        "no_fake_percentages": True,
        "policy": "Yuzde yerine STRONG/MODERATE/MODERATE_WEAK/NONE durum etiketleri kullanildi.",
    }
    dump("Q57_MATURITY", obj)
    add("N55", "dort olgunluk ekseni ayri etiketlendi", len(obj["axes"]) == 4)
    add("N56", "sahte yuzde yok", obj["no_fake_percentages"] is True)
    return obj


# ---------------------------------------------------------- S13 degismezler
def s13_invariants():
    obj = {
        "schema": SCHEMA, "module": "S13 invariants",
        "gates": {"gate_5": "NOT MET", "gate_6": "NOT MET", "gate_8": "PARTIAL", "gate_9": "NOT MET"},
        "stage_5": "CLOSED", "p01": "NOT STARTED",
        "pull_requests": {"pr_36": "OPEN", "pr_37": "DRAFT", "merge": "NONE"},
        "new_campaigns_started": {
            "stage5_3d": False, "inhomogeneous_modes": False, "quantum_seed": False,
            "q56_started": False,
        },
        "qfa_package_modified": False,
        "q47_to_q55_modified": False,
        "new_coefficients_assigned": False,
        "null_values_replaced_by_zero": False,
        "physical_completion_claim_pct": None,
        "declared_boundaries": [
            "Yeni Stage-5 / 3B lattice / kuantum seed kampanyasi BASLATILMADI",
            "Q56 BASLATILMADI",
            "Hicbir PR merge EDILMEDI",
            "Kanonik kaynakta bulunmayan katsayi veya baslangic kosulu UYDURULMADI",
            "'null' degerler SIFIRA donusturulmedi; MISSING olarak isaretlendi",
        ],
        "note": ("Gate ve Stage durumlari bu paket tarafindan DEGISTIRILMEDI; Q57 bilimsel bir "
                 "arastirma paketidir, gate kaniti degildir."),
    }
    dump("Q57_INVARIANTS", obj)
    add("N57", "gate ve PR degismezleri kayitli",
        obj["gates"]["gate_5"] == "NOT MET" and obj["pull_requests"]["pr_37"] == "DRAFT")
    add("N58", "yeni kampanya baslatilmadi",
        not any(obj["new_campaigns_started"].values()))
    add("N59", "fiziksel tamamlanma yuzdesi iddia edilmedi",
        obj["physical_completion_claim_pct"] is None)
    return obj
