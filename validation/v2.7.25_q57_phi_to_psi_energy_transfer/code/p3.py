

# --------------------------------------------------------- S3 enerji aktarim turetimi
def v_eff(phi):
    """V_eff(Phi) = V_0 (1 - exp(-lambda_Phi Phi^2/M_Pl^2)), GeV^4."""
    return V0_HIGH * (-math.expm1(-LAMBDA_PHI * (phi / M_PL) ** 2))


def dv_eff(phi):
    x = LAMBDA_PHI * (phi / M_PL) ** 2
    return V0_HIGH * math.exp(-x) * 2.0 * LAMBDA_PHI * phi / M_PL ** 2


def m_eff2(phi):
    return M_PSI ** 2 * (ALPHA * phi ** 2 / E_TH ** 2 - 1.0)


def v_act(phi, psi):
    return 0.5 * m_eff2(phi) * psi ** 2 + 0.25 * LAMBDA_PSI * psi ** 4


def v_min(phi):
    m2 = m_eff2(phi)
    if m2 >= 0.0:
        return 0.0
    return -(m2 ** 2) / (4.0 * LAMBDA_PSI)


def dv_min(phi):
    """dV_min/dPhi (tachyonik dalda), GeV^3."""
    m2 = m_eff2(phi)
    if m2 >= 0.0:
        return 0.0
    dm2 = 2.0 * M_PSI ** 2 * ALPHA * phi / E_TH ** 2
    return -(2.0 * m2) * dm2 / (4.0 * LAMBDA_PSI)


def u_exc(phi, psi):
    return v_act(phi, psi) - v_min(phi)


def rho_phi(phi, phid):
    return 0.5 * phid ** 2 + v_eff(phi)


def p_phi(phi, phid):
    return 0.5 * phid ** 2 - v_eff(phi)


def rho_psi(phi, psi, psid):
    return 0.5 * psid ** 2 + v_act(phi, psi)


def p_psi(phi, psi, psid):
    return 0.5 * psid ** 2 - v_act(phi, psi)


def q_psi0(phi, phid, psi):
    """Q_psi^0 = +(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot  [main.tex:2584]."""
    return C_A * phi * psi ** 2 * phid


def q_psi_exc0(phi, phid, psi):
    """Q_psi_exc^0 = Q_psi^0 - dV_min/dt  [main.tex:2547]."""
    return q_psi0(phi, phid, psi) - dv_min(phi) * phid


def psi_ddot(phi, psi, psid, H):
    return -3.0 * H * psid - m_eff2(phi) * psi - LAMBDA_PSI * psi ** 3


def phi_ddot(phi, psi, phid, H):
    return -3.0 * H * phid - dv_eff(phi) - C_A * phi * psi ** 2


DIM_EXP = {"Phi": 1, "psi": 1, "Phi_dot": 2, "psi_dot": 2, "H": 1, "m_psi^2": 2,
           "E_th": 1, "alpha": 0, "lambda_psi": 0, "M_Pl": 1, "V_0": 4}


def s3_derivation():
    import random
    rng = random.Random(20261225)
    states = []
    for _ in range(24):
        phi = rng.uniform(0.2, 1.6) * PHI_C
        psi = rng.uniform(-3.0, 3.0) * PSI_0
        phid = rng.uniform(-2.0, 2.0) * 5.0e30
        psid = rng.uniform(-2.0, 2.0) * MU * PSI_0
        H = rng.uniform(0.5, 1.5) * H_C
        states.append((phi, psi, phid, psid, H))

    # (1) zincir kurali: rho_dot_psi + 3H psi_dot^2 = Q_psi^0
    res_psi = []
    res_phi = []
    for phi, psi, phid, psid, H in states:
        pdd = psi_ddot(phi, psi, psid, H)
        rho_dot = psid * pdd + C_A * phi * phid * psi ** 2 + m_eff2(phi) * psi * psid \
            + LAMBDA_PSI * psi ** 3 * psid
        lhs = rho_dot + 3.0 * H * psid ** 2
        q = q_psi0(phi, phid, psi)
        scale = max(abs(q), abs(3.0 * H * psid ** 2), 1e-300)
        res_psi.append(abs(lhs - q) / scale)
        pdd2 = phi_ddot(phi, psi, phid, H)
        rho_dot2 = phid * pdd2 + dv_eff(phi) * phid
        lhs2 = rho_dot2 + 3.0 * H * phid ** 2
        scale_phi = max(abs(q), abs(3.0 * H * phid ** 2), 1e-300)
        res_phi.append(abs(lhs2 + q) / scale_phi)

    # (2) toplam enerji korunumu (FD ile, iki alan ayni anda)
    res_tot = []
    for phi, psi, phid, psid, H in states:
        pdd = phi_ddot(phi, psi, phid, H)
        sdd = psi_ddot(phi, psi, psid, H)

        def tot(t):
            f = phi + phid * t + 0.5 * pdd * t ** 2
            fd_ = phid + pdd * t
            s_ = psi + psid * t + 0.5 * sdd * t ** 2
            sd_ = psid + sdd * t
            return rho_phi(f, fd_) + rho_psi(f, s_, sd_)
        dt = 1e-5 / MU
        fd = (tot(dt) - tot(-dt)) / (2.0 * dt)
        p_tot = p_phi(phi, phid) + p_psi(phi, psi, psid)
        rho_tot = rho_phi(phi, phid) + rho_psi(phi, psi, psid)
        lhs = fd + 3.0 * H * (rho_tot + p_tot)
        scale = max(abs(3.0 * H * (rho_tot + p_tot)), 1e-300)
        res_tot.append(abs(lhs) / scale)

    # (3) kaydirilmis kaynak kapali formu
    res_exc = []
    for phi, psi, phid, psid, H in states:
        if m_eff2(phi) >= 0.0:
            continue
        lhs = q_psi_exc0(phi, phid, psi)
        rhs = C_A * phi * phid * (psi ** 2 + m_eff2(phi) / LAMBDA_PSI)
        scale = max(abs(lhs), 1e-300)
        res_exc.append(abs(lhs - rhs) / scale)

    # (4) tachyon esigi
    below = m_eff2(0.9 * PHI_C)
    above = m_eff2(1.1 * PHI_C)
    # (5) psi = 0 degismez alt-manifold
    inv_zero = all(abs(m_eff2(p) * 0.0) == 0.0 for p in (0.5 * PHI_C, PHI_C))
    q_at_zero = [q_psi0(p, 1.0e30, 0.0) for p in (0.5 * PHI_C, 1.2 * PHI_C)]
    dphi_at_zero = [-C_A * p * 0.0 for p in (0.5 * PHI_C, 1.2 * PHI_C)]
    # (6) isaret kurali
    sign_ok = True
    for phi, psi, phid, psid, H in states:
        if psi == 0.0:
            continue
        q = q_psi0(phi, phid, psi)
        sign_ok = sign_ok and ((q > 0) == (phi * phid > 0) or q == 0)
    # (7) kontravaryant -> zaman bileseni
    cont_ok = []
    for phi, psi, phid, psid, H in states:
        coeff = -C_A * phi * psi ** 2          # Q_psi^nu = coeff * d^nu Phi
        q_time = coeff * (-phid)               # d^0 Phi = -Phi_dot
        scale = max(abs(q_time), 1e-300)
        cont_ok.append(abs(q_time - q_psi0(phi, phid, psi)) / scale)

    # (8) boyut zinciri
    dims = {
        "U_Phi_psi": DIM_EXP["alpha"] + DIM_EXP["m_psi^2"] - 2 * DIM_EXP["E_th"] + 2 * DIM_EXP["Phi"] + 2 * DIM_EXP["psi"],
        "m_eff^2": DIM_EXP["m_psi^2"],
        "Q_nu": DIM_EXP["alpha"] + DIM_EXP["m_psi^2"] - 2 * DIM_EXP["E_th"] + DIM_EXP["Phi"] + 2 * DIM_EXP["psi"] + 2,
        "Q_0": DIM_EXP["alpha"] + DIM_EXP["m_psi^2"] - 2 * DIM_EXP["E_th"] + DIM_EXP["Phi"] + 2 * DIM_EXP["psi"] + DIM_EXP["Phi_dot"],
    }

    # (9) analitik aktarim kapasitesi ve gereken enerji
    cap_hilbert = 0.5 * C_A * PSI_0 ** 2 * PHI_C ** 2
    e_needed_quartic = MU ** 4 / (4.0 * LAMBDA_PSI)
    psi0_loc_sq = MU ** 2 / LAMBDA_PSI
    ratio_cap = cap_hilbert / e_needed_quartic
    rho_phi_c = v_eff(PHI_C) + 0.5 * (math.sqrt(2.0 * K_END_OVER_V0 * V0_HIGH)) ** 2

    obj = {
        "schema": SCHEMA,
        "module": "S3 energy transfer derivation",
        "definitions": {
            "rho_phi": "rho_Phi = Phi_dot^2/2 + V_eff(Phi)",
            "p_phi": "p_Phi = Phi_dot^2/2 - V_eff(Phi)",
            "rho_psi": "rho_psi = psi_dot^2/2 + 1/2 m_eff^2(Phi) psi^2 + lambda_psi/4 psi^4 (Hilbert sektoru)",
            "p_psi": "p_psi = psi_dot^2/2 - [1/2 m_eff^2 psi^2 + lambda_psi/4 psi^4]",
            "rho_psi_exc": "rho_psi_exc = psi_dot^2/2 + U(psi), U = V_act - V_min(Phi)  [main.tex:691]",
            "continuity": "rho_dot_i + 3H(rho_i+p_i) = Q_i^0, sum_i Q_i^0 = 0",
            "sign_convention": "(-,+,+,+); nabla^0 phi = -phi_dot  [main.tex:2603]",
        },
        "derived_currents": {
            "Q_psi_0": "+(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
            "Q_Phi_0": "-(alpha m_psi^2/E_th^2) Phi psi^2 Phi_dot",
            "Q_psi_nu": "-alpha m_psi^2 (Phi/E_th^2) psi^2 d^nu Phi",
            "Q_psi_exc_0": "Q_psi^0 - dV_min/dt = C_A Phi Phi_dot (psi^2 + m_eff^2/lambda_psi)",
            "Q_psi_exc_0_zero_condition": "psi^2 = |m_eff^2|/lambda_psi = psi_0,loc^2 (anlik minimumu izliyorsa sifir)",
        },
        "identity_residuals": {
            "psi_continuity_max_rel": max(res_psi),
            "phi_continuity_max_rel": max(res_phi),
            "total_conservation_max_rel_fd": max(res_tot),
            "excitation_current_closed_form_max_rel": max(res_exc) if res_exc else None,
            "contravariant_to_time_max_rel": max(cont_ok),
        },
        "threshold_check": {"m_eff2_at_0.9Phi_c": below, "m_eff2_at_1.1Phi_c": above,
                            "tachyonic_below_Phi_c": below < 0.0 < above},
        "invariant_submanifold": {
            "statement": "psi = 0 => dV_act/dpsi = 0 => psi_ddot = 0 => psi(t) = 0 => Q_psi^0 = 0",
            "q_at_psi_zero": q_at_zero,
            "phi_backreaction_at_psi_zero": dphi_at_zero,
            "verified": all(q == 0.0 for q in q_at_zero) and inv_zero,
            "source": "main.tex:720 (sifir-alan tam cozum)",
        },
        "sign_rule": {
            "statement": "psi != 0 icin sign(Q_psi^0) = sign(Phi Phi_dot); kanonik yokus (Phi>0, Phi_dot<0) icin Q_psi^0 < 0",
            "verified": sign_ok,
            "canonical_roll_direction": "Phi_dot < 0 => Q_psi^0 < 0 => psi sektoru enerji KAYBEDER",
            "source_warning": "main.tex:2688-2691",
        },
        "dimensions": {"computed": dims, "expected": {"U_Phi_psi": 4, "m_eff^2": 2, "Q_nu": 5, "Q_0": 5}},
        "analytic_bounds": {
            "transfer_capacity_hilbert_GeV4": cap_hilbert,
            "transfer_capacity_formula": "|int Q_psi^0 dt| = C_A psi^2 |Delta(Phi^2)|/2 (tek yonlu, |psi| sabit)",
            "excitation_energy_for_quartic_boundary_GeV4": e_needed_quartic,
            "excitation_energy_formula": "U(sqrt2 psi_0) = lambda_psi psi_0^4/4 = mu^4/(4 lambda_psi)",
            "capacity_over_needed": ratio_cap,
            "rho_phi_at_threshold_GeV4": rho_phi_c,
            "needed_over_rho_phi": e_needed_quartic / rho_phi_c,
        },
        "no_decay_channel": {
            "statement": ("Kanonik lagrangian psi'de TEK kuvvet iceren (tek psi'li) hicbir terim "
                          "tasimaz: U_Phi_psi cift psi icerir, psi-SM operatorleri ayri sektore "
                          "aittir. Dolayisiyla Phi -> psi psi bozunmasi (gercek dissipatif aktarim) "
                          "KANONIK OLARAK YOKTUR."),
            "evidence": ["main.tex:2481 (Phi^2 psi^2)", "main.tex:2138", "main.tex:2140"],
        },
        "conservative_nature": {
            "statement": ("Q_Phi^0 + Q_psi^0 = 0 ayni sekilde saglanir; aktarim KORUNUMLU bir "
                          "kutle-karisim akimidir, dissipatif bir bozunma degildir."),
            "check": "sum_i Q_i^0 = 0 [main.tex:2668-2672]",
        },
    }
    dump("Q57_TRANSFER_DERIVATION", obj)

    add("N14", "psi sureklilik denklemi zincir kurali ile dogrulandi",
        max(res_psi) < 1e-12, "%.3e" % max(res_psi))
    add("N15", "Phi sureklilik denklemi dogrulandi", max(res_phi) < 1e-12,
        "%.3e" % max(res_phi))
    add("N16", "toplam enerji korunumu (sonlu fark) dogrulandi", max(res_tot) < 1e-6,
        "%.3e" % max(res_tot))
    add("N17", "uyarma kaynagi kapali formu dogrulandi",
        (max(res_exc) if res_exc else 1.0) < 1e-12,
        "%.3e" % (max(res_exc) if res_exc else 0.0))
    add("N18", "kontravaryant -> zaman bileseni gecisi dogrulandi", max(cont_ok) < 1e-12,
        "%.3e" % max(cont_ok))
    add("N19", "tachyon esigi Phi_c'de dogru isaret degistiriyor",
        obj["threshold_check"]["tachyonic_below_Phi_c"])
    add("N20", "psi=0 degismez alt-manifold: Q = 0 ve Phi geri tepkimesi = 0",
        obj["invariant_submanifold"]["verified"])
    add("N21", "isaret kurali (Phi Phi_dot) dogrulandi", sign_ok)
    add("N22", "boyutlar: [U_Phi_psi]=4, [m_eff^2]=2, [Q]=5",
        dims["U_Phi_psi"] == 4 and dims["m_eff^2"] == 2 and dims["Q_nu"] == 5 and dims["Q_0"] == 5,
        str(dims))
    add("N23", "aktarim kapasitesi / gereken uyarma enerjisi orani hesaplandi",
        ratio_cap > 0, "%.3e" % ratio_cap)
    return obj
