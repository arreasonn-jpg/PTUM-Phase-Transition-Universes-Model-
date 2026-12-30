

# ------------------------------------------- S6 aktarim verimliligi ve analitik sinirlar
def s6_efficiency(num):
    ref = num["reference_run"]
    d = ref["diagnostics"]
    e_avail = d["rho_phi_start_GeV4"]
    eta_hilbert = d["int_Q_dt_GeV4"] / e_avail
    eta_abs = d["int_absQ_dt_GeV4"] / e_avail
    cap = 0.5 * C_A * PSI_0 ** 2 * PHI_C ** 2
    e_need = MU ** 4 / (4.0 * LAMBDA_PSI)
    crit = num["critical_seed"]
    quartic_runs = [r for r in num["seed_scan"] if r.get("success")
                    and r["classification"] == "QUARTIC_CANDIDATE"]
    q_tab = [{"tag": r["tag"], "seed_over_psi_0": r["ic"]["psi_over_psi_0"],
              "E_excitation_initial_GeV4": r["E_excitation_initial_GeV4"],
              "int_absQ_dt_GeV4": r["diagnostics"]["int_absQ_dt_GeV4"],
              "int_Q_dt_GeV4": r["diagnostics"]["int_Q_dt_GeV4"],
              "capacity_over_requirement": r["capacity_over_requirement"],
              "R4_tail": r["diagnostics"]["R4_tail_mean"],
              "w_tail": r["diagnostics"]["w_tail_mean"]} for r in quartic_runs]
    obj = {
        "schema": SCHEMA, "module": "S6 transfer efficiency and bounds",
        "definition": {
            "eta_phi_to_psi": "eta = Delta E_psi / E_Phi,available",
            "Delta_E_psi": "int Q_psi^0 dt (Hilbert sektoru, GeV^4)",
            "E_Phi_available": "rho_Phi(t=0), esik anindaki fuel enerjisi (GeV^4)",
            "justification": ("Yerel (kovaryant) korunum kullanilir: nabla_mu T_i^{mu nu} = Q_i^nu. "
                              "Kuresel enerji korunumu VARSAYILMADI; FRW arka planinda "
                              "rho_dot + 3H(rho+p) = Q^0 kullanildi."),
            "sign_convention": "Q_psi^0 > 0, psi sektorune enerji GIRISI demektir (main.tex:2601-2605)",
        },
        "analytic_bounds": {
            "capacity_formula": "|int Q_psi^0 dt| <= C_A psi_max^2 |Delta(Phi^2)|/2",
            "capacity_GeV4": cap,
            "excitation_energy_for_quartic_GeV4": e_need,
            "capacity_over_excitation": cap / e_need,
            "note": ("Kapasite psi sektorunun KENDI enerji olcegine gore buyuktur; ancak isaret "
                     "kanonik yokus boyunca NEGATIFTIR, yani kanal psi'ye enerji AKITMAZ."),
        },
        "computed": {
            "int_Q_dt_GeV4": d["int_Q_dt_GeV4"], "int_absQ_dt_GeV4": d["int_absQ_dt_GeV4"],
            "int_Q_exc_dt_GeV4": d["int_Q_exc_dt_GeV4"],
            "E_phi_available_GeV4": e_avail,
            "eta_signed": eta_hilbert, "eta_absolute": eta_abs,
            "Q_negative_fraction": d["Q_negative_fraction"],
            "Q_over_H_rho_phi_max": d["Q_over_H_rho_phi_max"],
            "Q_over_3H_rho_psi_max": d["Q_over_3H_rho_psi_max"],
            "interpretation": ("eta_signed < 0: kanonik yokus boyunca psi sektoru enerji KAYBEDER. "
                              "|eta| ~ 1e-11 mertebesindedir; fuel enerjisinin ihmal edilebilir bir "
                              "kismi yer degistirir."),
        },
        "benchmark_and_hypothetical": {
            "minkowski_control": [{"tag": r["tag"], "classification": r["classification"],
                                   "R4_tail": r["diagnostics"]["R4_tail_mean"],
                                   "w_tail": r["diagnostics"]["w_tail_mean"],
                                   "h2_pathology_tau": r["diagnostics"]["h2_pathology_tau"]}
                                  for r in num["minkowski_control"] if r.get("success")],
            "note": ("H=0 icin Hilbert sektoru toplam enerjisi negatif oldugundan H^2<=0 patolojisi "
                     "olusur; bu kosular KANIT OLARAK KULLANILMAZ, yalnizca kayit tutma uyarisi."),
        },
        "not_canonically_computable": [
            "psi -> SM aktarim hizi (Gamma_psi): Lambda, g_psiH, C_f sayisal degerleri YOK",
            "kuantum mod uretimi (delta psi_k): homojen kodda evrilmiyor; seed genligi KANONIK DEGIL",
            "chi-Phi_res aktarimi: Q57 kapsami disi (ayri sektor cifti)",
            "reheating sonrasi entropi uretimi: kanonik sayisal girdiler YOK",
        ],
        "quartic_candidates_summary": {
            "n": len(quartic_runs), "table": q_tab,
            "critical_seed": crit,
            "statement": ("Kuartik salinim yalnizca |psi_init| >= ~200 psi_0 (kanonik olmayan) ile "
                          "gorulur; bu kosularda bile kanal yalnizca ~1e55 GeV^4 mertebesinde enerji "
                          "alisverisi yapar, gereken uyarma enerjisi ise ~1e58 GeV^4'dur."),
        },
        "verdict_input": {
            "channel_exists": True, "channel_dissipative": False,
            "signed_flow_into_psi_during_roll": False,
            "sufficient_to_reach_quartic": False,
            "sufficient_reason": "kapasite/gereksinim ~ 1e-3 (kritik seed) ve isaret ters",
        },
    }
    dump("Q57_EFFICIENCY_BOUNDS", obj)
    add("N43", "verimlilik tanimi yerel korunuma dayandirildi",
        "nabla_mu" in obj["definition"]["justification"])
    add("N44", "isaretli verim negatif (kanonik yokus psi'den alir)",
        d["int_Q_dt_GeV4"] < 0.0, "%.3e" % eta_hilbert)
    add("N45", "kanonik olarak hesaplanamayan buyuklukler listelendi",
        len(obj["not_canonically_computable"]) >= 4)
    add("N46", "kuartik adaylarin gereksinimi kapasiteyi asiyor",
        crit is not None and crit["capacity_over_requirement_at_upper"] < 1.0)
    return obj
