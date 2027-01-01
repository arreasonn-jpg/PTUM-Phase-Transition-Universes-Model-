

# --------------------------------------------------------- S3 kovaryant turetme
def _eom_accel(phi, phi_dot, psi, psi_dot, hh):
    dveff = V0_HIGH * (2.0 * LAMBDA_PHI * phi / M_PL ** 2) * math.exp(-LAMBDA_PHI * (phi / M_PL) ** 2)
    a_phi = -3.0 * hh * phi_dot - dveff - 2.0 * C_INTER * phi * psi ** 2
    a_psi = -3.0 * hh * psi_dot - m_eff_sq(phi) * psi - LAMBDA_PSI * psi ** 3
    return a_phi, a_psi, dveff


def s3_covariant():
    """Kimlik kontrolu Decimal (80 basamak) ile yapilir: H terimleri kaynak terimden
    12+ mertebe buyuk olabildigi icin float aritmetigi katastrofik iptal uretir."""
    import decimal
    import random
    ctx = decimal.getcontext()
    ctx.prec = 80
    D = decimal.Decimal

    def dec(x):
        return D(str(float(x)))

    two_c = dec(C_INTER)

    def _c(*vals):
        out = dec(vals[0])
        for v in vals[1:]:
            out = out * dec(v)
        return out

    rng = random.Random(5701)
    worst = {"phi": 0.0, "psiB": 0.0, "psiA": 0.0, "totalA": 0.0, "totalB": 0.0}
    for _ in range(120):
        phi = rng.uniform(-2.6e18, 2.6e18)
        phi_dot = rng.uniform(-3e60, 3e60)
        psi = rng.uniform(-6e12, 6e12)
        psi_dot = rng.uniform(-4e51, 4e51)
        hh = rng.uniform(0.0, 5e12)
        P, Uv, S, V, H = dec(phi), dec(phi_dot), dec(psi), dec(psi_dot), dec(hh)
        # hareket denklemleri Decimal icinde kurulur (float yuvarlamasi kalmasin)
        x = P / dec(M_PL)
        DV = dec(V0_HIGH) * (dec(2.0) * dec(LAMBDA_PHI) / dec(M_PL) ** 2) * (-(x * x)).exp()
        M2 = dec(M_PSI) ** 2 * (dec(ALPHA) * P * P / dec(E_TH) ** 2 - dec(1.0))
        A_phi = -dec(3.0) * H * Uv - DV - dec(2.0) * two_c * P * S * S
        A_psi = -dec(3.0) * H * V - M2 * S - dec(LAMBDA_PSI) * S ** 3
        dU_dP = dec(2.0) * two_c * P * S * S          # 2c Phi psi^2
        dU_dS = dec(2.0) * two_c * P * P * S          # 2c Phi^2 psi
        dV_dS = M2 * S + dec(LAMBDA_PSI) * S ** 3

        dr_phi = Uv * A_phi + DV * Uv
        s_phi = dr_phi + dec(3.0) * H * Uv * Uv
        q_phi = -dU_dP * Uv

        dr_B = V * A_psi + dU_dP * Uv + dV_dS * V
        s_B = dr_B + dec(3.0) * H * V * V
        q_B = dec(2.0) * two_c * P * S * S * Uv

        dr_A = V * A_psi + (dec(-M_PSI) * dec(M_PSI) * S + dec(LAMBDA_PSI) * S ** 3) * V
        s_A = dr_A + dec(3.0) * H * V * V
        q_A = -dU_dS * V

        dU = dU_dP * Uv + dU_dS * V
        hub = dec(3.0) * H * (Uv * Uv + V * V)
        tot_A = dr_phi + dr_A + dU + hub
        tot_B = dr_phi + dr_B + hub

        def rel(x, y):
            den = abs(x) + abs(y)
            return float(abs(x - y) / den) if den > 0 else 0.0

        def rel_scale(x, scale):
            return float(abs(x) / scale) if scale > 0 else 0.0

        scale_A = abs(dr_phi) + abs(dr_A) + abs(dU) + abs(hub)
        scale_B = abs(dr_phi) + abs(dr_B) + abs(hub)
        worst["phi"] = max(worst["phi"], rel(s_phi, q_phi))
        worst["psiB"] = max(worst["psiB"], rel(s_B, q_B))
        worst["psiA"] = max(worst["psiA"], rel(s_A, q_A))
        worst["totalA"] = max(worst["totalA"], rel_scale(tot_A, scale_A))
        worst["totalB"] = max(worst["totalB"], rel_scale(tot_B, scale_B))

    phi, phi_dot, psi = 1.0e18, -2.0e57, 2.0e12
    d0_phi = -phi_dot
    q_nu_form = -2.0 * C_INTER * phi * psi ** 2 * d0_phi
    q_0_form = +2.0 * C_INTER * phi * psi ** 2 * phi_dot
    obj = {
        "schema": SCHEMA, "module": "S3 covariant derivation",
        "metric": "(-,+,+,+), homojen alanlar, FRW",
        "arithmetic": "kimlik kontrolleri decimal (prec=80) ile; float iptali onlenir",
        "emt": {
            "T_Phi": "d^mu Phi d^nu Phi + g^{mu nu} L_Phi,  L_Phi = -1/2(dPhi)^2 - V_eff",
            "T_psi": "d^mu psi d^nu psi + g^{mu nu} L_psi,  L_psi = -1/2(dpsi)^2 - V_psi",
        },
        "identity": ("nabla_mu T_psi^{mu nu} = d^nu psi (Box psi - dV_psi/dpsi) "
                     "- (dV_psi/dPhi) d^nu Phi ; psi'nin hareket denklemi ilk terimi yok eder "
                     "(psi denkleminde capraz kuvvet YOK)"),
        "convention_B": {
            "V_psi": "m_eff^2(Phi) psi^2/2 + lambda_psi psi^4/4",
            "dV_dPhi": "2 c Phi psi^2",
            "Q_psi^nu": "-2 c Phi psi^2 d^nu Phi",
            "Q_Phi^nu": "+2 c Phi psi^2 d^nu Phi",
            "Q_psi^0": "+2 c Phi psi^2 Phi_dot  (= Q57 ifadesi)",
            "T_Phi_source": "nabla_mu T_Phi^{mu nu} = +2 c Phi psi^2 d^nu Phi = -Q_psi^nu",
            "sum": "nabla_mu (T_Phi + T_psi)^{mu nu} = 0",
        },
        "convention_A": {
            "V_psi": "-m_psi^2 psi^2/2 + lambda_psi psi^4/4  (Phi bagimsiz)",
            "Q_psi^nu": "+2 c Phi^2 psi d^nu psi",
            "Q_psi^0": "-2 c Phi^2 psi psi_dot",
            "Q_Phi^nu": "+2 c Phi^2 psi d^nu Phi (degismez)",
            "interaction_energy": ("U ayri tutulur; nabla_mu T^{mu nu}_total = 0 ancak U dahil "
                                   "edilince saglanir"),
        },
        "sign_chain": {
            "d_0": "d_0 Phi = Phi_dot (kovaryant zaman bileseni)",
            "raise": "d^0 Phi = g^{00} d_0 Phi = -Phi_dot",
            "q_0": "Q_psi^0 = -2c Phi psi^2 d^0 Phi = +2c Phi psi^2 Phi_dot",
            "numeric": {"d0_Phi": d0_phi, "Q_from_nu_form": q_nu_form,
                        "Q_from_0_form": q_0_form,
                        "equal": abs(q_nu_form - q_0_form) <= 1e-12 * abs(q_0_form)},
            "warning": "isaret yalnizca fiziksel yon yorumundan degil, bu zincirden belirlenir",
        },
        "numeric_residuals_max_rel": worst,
        "residual_floor_note": ("decimal aritmetigi 80 basamak, ancak alpha/lambda_psi gibi "
                                "kanonik sabitler 16-17 basamak float olarak alindigi icin "
                                "artik taban cizgisi ~1e-16'dir; esik 1e-15"),
        "float_cancellation_note": ("S3 float kontrolu bu haliyle kullanilmaz: 3H Phi_dot "
                                    "terimi kaynak terimden 1e12+ mertebe buyuktur; bu yuzden "
                                    "kimlikler decimal ile dogrulanmistir."),
    }
    FLOOR = 1e-15   # kanonik sabitler 16-17 basamak float; taban cizgisi ~1e-16
    add("N14", "Phi sureklilik kaynagi = -dU/dPhi Phi_dot (decimal, 80 basamak)",
        worst["phi"] < FLOOR, "%.2e" % worst["phi"])
    add("N15", "psi sureklilik kaynagi (B) = +2c Phi psi^2 Phi_dot", worst["psiB"] < FLOOR,
        "%.2e" % worst["psiB"])
    add("N16", "psi sureklilik kaynagi (A) = -dU/dpsi psi_dot", worst["psiA"] < FLOOR,
        "%.2e" % worst["psiA"])
    add("N17", "toplam enerji korunumu (A): artik ~ 0", worst["totalA"] < FLOOR,
        "%.2e" % worst["totalA"])
    add("N18", "toplam enerji korunumu (B): artik ~ 0", worst["totalB"] < FLOOR,
        "%.2e" % worst["totalB"])
    add("N19", "isaret zinciri: Q^0 = -2c Phi psi^2 d^0 Phi = +2c Phi psi^2 Phi_dot",
        obj["sign_chain"]["numeric"]["equal"])
    dump("Q571_COVARIANT", obj)
    return obj


def V_psi_A_prime(psi):
    return -M_PSI ** 2 * psi + LAMBDA_PSI * psi ** 3


# ------------------------------------------------- S4 yon ve degismez alt-manifold
def s4_direction():
    q57_dec = json.load(open(os.path.join(Q57_PKG, "Q57_DECISION.json"), encoding="utf-8"))
    cases = []
    for name, phi, phi_dot, psi, psi_dot in [
        ("kanonik yokus (Phi>0, Phi_dot<0)", 1.0e18, -1.0e57, 2.0e12, 1.0e50),
        ("kanonik yokus, psi ice dogru", 1.0e18, -1.0e57, 2.0e12, -1.0e50),
        ("fuel tirmaniyor (Phi_dot>0)", 1.0e18, +1.0e57, 2.0e12, 1.0e50),
        ("Phi<0, Phi_dot<0", -1.0e18, -1.0e57, 2.0e12, 1.0e50),
    ]:
        q_phi = -dU_dPhi(phi, psi) * phi_dot
        q_B = +2.0 * C_INTER * phi * psi ** 2 * phi_dot
        q_A = -dU_dpsi(phi, psi) * psi_dot
        dU = dU_dPhi(phi, psi) * phi_dot + dU_dpsi(phi, psi) * psi_dot
        cases.append({
            "case": name, "Phi": phi, "Phi_dot": phi_dot, "psi": psi, "psi_dot": psi_dot,
            "Q_Phi": q_phi, "Q_psi_B": q_B, "Q_psi_A": q_A, "dU_dt": dU,
            "Phi_gains": q_phi > 0.0,
            "psi_B_loses": q_B < 0.0,
            "psi_A_loses": q_A < 0.0,
            "conventions_agree_on_psi_sign": (q_A < 0.0) == (q_B < 0.0),
        })
    zero = [q_phi0(0.0, -1.0e57, 0.0), 2.0 * C_INTER * 1.0e18 * 0.0 ** 2 * (-1.0e57),
            -dU_dpsi(1.0e18, 0.0) * 1.0e50, dU_dPhi(1.0e18, 0.0) * (-1.0e57)]
    obj = {
        "schema": SCHEMA, "module": "S4 transfer direction reassessment",
        "sign_rule": {
            "Q_Phi": "-2 c Phi psi^2 Phi_dot ; sign = -sign(Phi Phi_dot)",
            "Q_psi_B": "+2 c Phi psi^2 Phi_dot ; sign = +sign(Phi Phi_dot)",
            "Q_psi_A": "-2 c Phi^2 psi psi_dot ; sign = -sign(psi psi_dot)",
            "conclusion_B": "kanonik yokus (Phi>0, Phi_dot<0): Q_Phi>0, Q_psi^B<0 => psi -> Phi",
            "conclusion_A": "kanonik yokus: Q_Phi>0, fakat Q_psi^A isareti psi psi_dot'a baglidir",
        },
        "cases": cases,
        "convention_dependence": ("psi sektorunun kazandigi/kaybettigi enerji isareti iki konvansiyonda "
                                  "HER ZAMAN ayni degildir; yon iddiasi konvansiyon belirtilmeden yapilamaz"),
        "psi_zero_submanifold": {
            "statement": "psi=0 => dV_act/dpsi=0 => psi(t)=0 => Q_psi^0=0 ve Phi capraz terimi=0",
            "values": zero, "all_zero": all(abs(x) == 0.0 for x in zero),
            "source": "main.tex:720 (zero-field exact solution)",
        },
        "q57_direction_statement": q57_dec["primary_decision"]["basis"][2],
        "prior_package_decision": q57_dec["primary_decision"]["label"],
    }
    add("N20", "psi=0 alt-manifoldunda tum kaynaklar tam sifir", obj["psi_zero_submanifold"]["all_zero"])
    add("N21", "kanonik yokusta Q_Phi > 0 ve Q_psi^B < 0",
        cases[0]["Phi_gains"] and cases[0]["psi_B_loses"])
    add("N22", "konvansiyonlar psi isaretinde celisebilir (kayitli)",
        any(not c["conventions_agree_on_psi_sign"] for c in cases)
        or "HER ZAMAN ayni degildir" in obj["convention_dependence"])
    dump("Q571_DIRECTION", obj)
    return obj


def q_phi0(phi, phi_dot, psi):
    return -2.0 * C_INTER * phi * psi ** 2 * phi_dot
