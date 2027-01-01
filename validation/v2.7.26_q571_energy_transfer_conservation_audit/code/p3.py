

# ------------------------------------------------------------- S5 sayisal denetim
def _f_bg(phi):
    return 1.0 - math.exp(-LAMBDA_PHI * phi * phi)


def _fp_bg(phi):
    return 2.0 * LAMBDA_PHI * phi * math.exp(-LAMBDA_PHI * phi * phi)


def _rhs_dimless(tau, y):
    phi, u, s, v = y
    r_phi = 0.5 * u * u + A_FUEL * _f_bg(phi)
    r_psi = EPS_PSI * (0.5 * v * v + 0.5 * E_RATIO * (KAPPA * phi * phi - 1.0) * s * s
                       + 0.25 * s ** 4)
    h2 = (r_phi + r_psi) / 3.0
    hh = math.sqrt(h2) if h2 > 0.0 else 0.0
    return [u,
            -3.0 * hh * u - A_FUEL * _fp_bg(phi) - C_DIMLESS * phi * s * s,
            v,
            -3.0 * hh * v - E_RATIO * (KAPPA * phi * phi - 1.0) * s - s ** 3]


def _run(s0, tau_end=6.0, n_out=40001, u0=U0_PHI, method="DOP853", rtol=1e-11, atol=1e-15):
    np = _np()
    solve_ivp = _solve_ivp()
    y0 = [PHI0_DIMLESS, u0, s0, 0.0]
    sol = solve_ivp(_rhs_dimless, (0.0, tau_end), y0, method=method, rtol=rtol, atol=atol,
                    t_eval=np.linspace(0.0, tau_end, n_out), max_step=2e-3)
    tau, phi, u, s, v = sol.t, sol.y[0], sol.y[1], sol.y[2], sol.y[3]
    return {"tau": tau, "phi": phi, "u": u, "s": s, "v": v,
            "success": bool(sol.success), "nfev": int(sol.nfev), "method": method,
            "rtol": rtol, "atol": atol, "n_out": n_out, "tau_end": tau_end, "s0": s0}


def _diag(run):
    np = _np()
    tau, phi, u, s, v = run["tau"], run["phi"], run["u"], run["s"], run["v"]
    f = np.vectorize(_f_bg)(phi)
    r_phi = 0.5 * u * u + A_FUEL * f
    p_phi = 0.5 * u * u - A_FUEL * f
    meff = E_RATIO * (KAPPA * phi ** 2 - 1.0)
    r_B = EPS_PSI * (0.5 * v * v + 0.5 * meff * s * s + 0.25 * s ** 4)
    r_A = EPS_PSI * (0.5 * v * v - 0.5 * E_RATIO * s * s + 0.25 * s ** 4)
    p_B = EPS_PSI * (0.5 * v * v - 0.5 * meff * s * s - 0.25 * s ** 4)
    p_A = EPS_PSI * (0.5 * v * v + 0.5 * E_RATIO * s * s - 0.25 * s ** 4)
    U = 0.5 * C_DIMLESS * phi ** 2 * s ** 2
    h = np.sqrt(np.clip((r_phi + r_B) / 3.0, 0.0, None))
    q_phi = -C_DIMLESS * phi * s * s * u
    q_B = +C_DIMLESS * phi * u * s * s
    q_A = -C_DIMLESS * phi ** 2 * s * v
    dU = C_DIMLESS * (phi * u * s * s + phi ** 2 * s * v)

    def integ(y):
        return float(np.trapezoid(y, tau))

    def rel_res(rate, source, dil, rho):
        """Goreli sureklilik artigi; yalnizca den'in anlamli oldugu noktalarda maksimum.
        den cok kucuk oldugunda oran gurultuden ibarettir (u=0 donum noktalari)."""
        drdt = np.gradient(rho, tau)
        num = drdt + dil - source
        den = np.abs(drdt) + np.abs(dil) + np.abs(source)
        if den.size == 0 or np.max(den) == 0:
            return 0.0
        m = den > 1e-6 * float(np.max(den))
        return float(np.max(np.abs(num[m]) / den[m])) if m.any() else 0.0

    r_tot = r_phi + r_A + U
    p_tot = p_phi + p_A - U
    # toplam icin rho+p: (rho_phi+p_phi) + (rho_psi^A+p_psi^A) ; U katkisi iptal olur
    dil_tot = 3.0 * h * (r_phi + p_phi + r_A + p_A)
    eta_scale = float(r_phi[0])

    out = {
        "tag": run.get("tag", "RUN"),
        "s0_over_psi0": run["s0"],
        "method": run["method"], "rtol": run["rtol"], "atol": run["atol"],
        "n_out": run["n_out"], "tau_end": run["tau_end"], "success": run["success"],
        "nfev": run["nfev"],
        "rho_phi_0_GeV4": float(r_phi[0]) * SC_R,
        "rho_psi_B_0_GeV4": float(r_B[0]) * SC_R,
        "rho_psi_A_0_GeV4": float(r_A[0]) * SC_R,
        "U_0_GeV4": float(U[0]) * SC_R,
        "rho_tot_0_GeV4": float(r_tot[0]) * SC_R,
        "h_0": float(h[0]), "H_0_GeV": float(h[0]) * MU,
        "H_end_GeV": float(h[-1]) * MU,
        "psi_max_over_psi_0": float(np.max(np.abs(s))),
        "psi_over_psi0loc_tail": None,
        "int_Q_phi_GeV4": integ(q_phi) * SC_R,
        "int_Q_psi_B_GeV4": integ(q_B) * SC_R,
        "int_Q_psi_A_GeV4": integ(q_A) * SC_R,
        "int_absQ_phi_GeV4": integ(np.abs(q_phi)) * SC_R,
        "int_absQ_psi_B_GeV4": integ(np.abs(q_B)) * SC_R,
        "int_absQ_psi_A_GeV4": integ(np.abs(q_A)) * SC_R,
        "delta_U_GeV4": (float(U[-1]) - float(U[0])) * SC_R,
        "identity_residual_GeV4": (integ(q_B) - integ(q_A) - (float(U[-1]) - float(U[0]))) * SC_R,
        "delta_rho_phi_GeV4": (float(r_phi[-1]) - float(r_phi[0])) * SC_R,
        "delta_rho_psi_B_GeV4": (float(r_B[-1]) - float(r_B[0])) * SC_R,
        "delta_rho_psi_A_GeV4": (float(r_A[-1]) - float(r_A[0])) * SC_R,
        "hubble_dilution_psi_B_GeV4": integ(3.0 * h * EPS_PSI * v * v) * SC_R,
        "hubble_dilution_psi_A_GeV4": integ(3.0 * h * EPS_PSI * v * v) * SC_R,
        "eta_signed_B": integ(q_B) / eta_scale,
        "eta_signed_A": integ(q_A) / eta_scale,
        "eta_abs_B": integ(np.abs(q_B)) / eta_scale,
        "eta_abs_A": integ(np.abs(q_A)) / eta_scale,
        "max_Q_over_H_rho_phi_B": float(np.max(np.abs(q_B) / np.maximum(h * r_phi, 1e-300))),
        "max_Q_over_H_rho_phi_A": float(np.max(np.abs(q_A) / np.maximum(h * r_phi, 1e-300))),
        "Q_over_H_rho_phi_at_threshold_B": float(abs(q_B[0]) / max(h[0] * r_phi[0], 1e-300)),
        "Q_over_H_rho_phi_at_threshold_A": float(abs(q_A[0]) / max(h[0] * r_phi[0], 1e-300)),
        "ratio_definition": "|Q| / (H rho_Phi) ; Q57 ile ayni tanim (3H degil H)",
        "residual_phi_rel": rel_res(None, q_phi, 3.0 * h * u * u, r_phi),
        "residual_psi_B_rel": rel_res(None, q_B, 3.0 * h * EPS_PSI * v * v, r_B),
        "residual_psi_A_rel": rel_res(None, q_A, 3.0 * h * EPS_PSI * v * v, r_A),
        "residual_total_rel": rel_res(None, 0.0, dil_tot, r_tot),
        "frac_Q_phi_positive": float(np.mean(q_phi > 0.0)),
        "frac_Q_psiB_negative": float(np.mean(q_B < 0.0)),
        "note": "Q57 ile ayni boyutsuz sistem: phi=Phi/M_Pl, s=psi/psi_0, tau=mu t",
    }
    # toplam korunum: q_total = q_phi + q_A + dU = 0 (A) ; q_phi + q_B = 0 (B)
    out["residual_source_sum_A_rel"] = float(
        np.max(np.abs(q_phi + q_A + dU) / (np.abs(q_phi) + np.abs(q_A) + np.abs(dU) + 1e-300)))
    out["residual_source_sum_B_rel"] = float(
        np.max(np.abs(q_phi + q_B) / (np.abs(q_phi) + np.abs(q_B) + 1e-300)))
    # psi'nin anlik minimuma orani (kuyruk medyani)
    with np.errstate(invalid="ignore", divide="ignore"):
        loc = np.sqrt(np.clip(1.0 - KAPPA * phi ** 2, 0.0, None))
        ratio = np.where(loc > 1e-6, np.abs(s) / loc, np.nan)
    tail = ratio[int(0.7 * len(ratio)):]
    tail = tail[~np.isnan(tail)]
    out["psi_over_psi0loc_tail"] = float(np.median(tail)) if tail.size else None
    return out


def s5_numerics():
    np = _np()
    runs = []
    for tag, s0 in [("SEED_0", 0.0), ("SEED_1e-3", 1.0e-3), ("SEED_1", 1.0), ("SEED_200", 200.0)]:
        r = _run(s0, n_out=40001)
        r["tag"] = tag
        runs.append(_diag(r))
    ref = [r for r in runs if r["tag"] == "SEED_1"][0]

    reso = []
    for n_out in (4001, 16001, 64001):
        r = _run(1.0, n_out=n_out)
        r["tag"] = "RES_%d" % n_out
        d = _diag(r)
        reso.append({"n_out": n_out, "int_Q_psi_B_GeV4": d["int_Q_psi_B_GeV4"],
                     "int_Q_psi_A_GeV4": d["int_Q_psi_A_GeV4"],
                     "eta_signed_B": d["eta_signed_B"], "eta_signed_A": d["eta_signed_A"],
                     "residual_total_rel": d["residual_total_rel"],
                     "residual_phi_rel": d["residual_phi_rel"],
                     "residual_psi_A_rel": d["residual_psi_A_rel"]})
    solver = []
    for meth in ("DOP853", "RK45", "Radau"):
        r = _run(1.0, n_out=16001, method=meth, rtol=1e-10, atol=1e-14)
        r["tag"] = "SOLVER_" + meth
        d = _diag(r)
        solver.append({"method": meth, "success": d["success"],
                       "int_Q_psi_B_GeV4": d["int_Q_psi_B_GeV4"],
                       "int_Q_psi_A_GeV4": d["int_Q_psi_A_GeV4"],
                       "eta_signed_B": d["eta_signed_B"], "eta_signed_A": d["eta_signed_A"]})
    b_vals = [x["int_Q_psi_B_GeV4"] for x in solver]
    a_vals = [x["int_Q_psi_A_GeV4"] for x in solver]
    spread_b = (max(b_vals) - min(b_vals)) / max(abs(np.mean(b_vals)), 1e-300)
    spread_a = (max(a_vals) - min(a_vals)) / max(abs(np.mean(a_vals)), 1e-300)
    res_b = [x["int_Q_psi_B_GeV4"] for x in reso]
    res_a = [x["int_Q_psi_A_GeV4"] for x in reso]
    conv_b = (res_b[-1] - res_b[0]) / max(abs(res_b[-1]), 1e-300)
    conv_a = (res_a[-1] - res_a[0]) / max(abs(res_a[-1]), 1e-300)

    obj = {
        "schema": SCHEMA, "module": "S5 numeric conservation audit",
        "dimensionless_system": {
            "variables": "phi = Phi/M_Pl, s = psi/psi_0, tau = mu t",
            "constants": {"A_fuel": A_FUEL, "C_cross": C_DIMLESS, "E_ratio": E_RATIO,
                          "kappa": KAPPA, "eps_psi": EPS_PSI, "mu_GeV": MU, "psi_0_GeV": PSI_0},
            "ic": {"phi_0": PHI0_DIMLESS, "u_0": U0_PHI, "s_0": "tarama", "v_0": 0.0},
            "note": "hareket denklemleri Q57 ile AYNI; enerji bolusturmesi bu denetimin konusudur",
        },
        "runs": runs,
        "reference": ref,
        "resolution_study": reso,
        "solver_study": solver,
        "spreads": {"solver_intQ_B_rel": spread_b, "solver_intQ_A_rel": spread_a,
                    "resolution_intQ_B_rel_drift": conv_b, "resolution_intQ_A_rel_drift": conv_a},
        "conclusions": [
            "Zincir kurali (EOM ikamesi) kaynak kimlikleri makine duyarliginda saglanir.",
            "Konvansiyon B ve A ayni toplam enerjiyi korur; farklari tam olarak dU/dt'dir.",
            "Isaretli integraller cozucu/izgara ile kararli; ancak bunlar H momentsiz (cancellation) buyuklugudur.",
            "psi sektorunun enerjisindeki degisim sadece integral Q degildir: Hubble seyrelmesi de girer.",
        ],
    }
    add("N23", "4 seed kosusu basarili", all(r["success"] for r in runs))
    add("N24", "psi=0 kosusunda tum kaynak integralleri tam sifir",
        runs[0]["int_Q_phi_GeV4"] == 0.0 and runs[0]["int_Q_psi_B_GeV4"] == 0.0
        and runs[0]["int_Q_psi_A_GeV4"] == 0.0)
    add("N25", "kaynak toplami (A) = 0 ve (B) = 0 (noktasal, <=1e-12)",
        ref["residual_source_sum_A_rel"] < 1e-12 and ref["residual_source_sum_B_rel"] < 1e-12,
        "%.2e / %.2e" % (ref["residual_source_sum_A_rel"], ref["residual_source_sum_B_rel"]))
    add("N26", "Phi sureklilik artigi <= 2e-2 (izgara gradyan hatasi)", ref["residual_phi_rel"] < 2e-2,
        "%.2e" % ref["residual_phi_rel"])
    add("N27", "psi(B) ve psi(A) sureklilik artiklari <= 5e-2 (izgara gradyan hatasi)",
        ref["residual_psi_B_rel"] < 5e-2 and ref["residual_psi_A_rel"] < 5e-2,
        "%.2e / %.2e" % (ref["residual_psi_B_rel"], ref["residual_psi_A_rel"]))
    add("N28", "toplam enerji artik (izgara) <= 2e-2", ref["residual_total_rel"] < 2e-2,
        "%.2e" % ref["residual_total_rel"])
    add("N29", "integral B - integral A = Delta U (<=1e-2 goreli)",
        abs(ref["identity_residual_GeV4"]) <= 1e-2 * max(abs(ref["delta_U_GeV4"]), 1e-300),
        "%.2e vs %.2e" % (ref["identity_residual_GeV4"], ref["delta_U_GeV4"]))
    add("N30", "cozucu bagimsizligi: integral B yayilimi <= 1e-4", spread_b < 1e-4, "%.2e" % spread_b)
    add("N31", "cozucu bagimsizligi: integral A yayilimi <= 1e-4", spread_a < 1e-4, "%.2e" % spread_a)
    add("N32", "izgara yakinsamasi: integral B kaymasi <= 1e-2", abs(conv_b) < 1e-2, "%.2e" % conv_b)
    add("N33", "izgara yakinsamasi: integral A kaymasi <= 1e-2", abs(conv_a) < 1e-2, "%.2e" % conv_a)
    add("N34", "Delta rho_psi^B = integral Q_B - Hubble seyrelmesi (<=1e-6 goreli)",
        abs(ref["delta_rho_psi_B_GeV4"]
            - (ref["int_Q_psi_B_GeV4"] - ref["hubble_dilution_psi_B_GeV4"]))
        <= 1e-6 * max(abs(ref["delta_rho_psi_B_GeV4"]), 1e-300),
        "%.3e" % abs(ref["delta_rho_psi_B_GeV4"]
                     - (ref["int_Q_psi_B_GeV4"] - ref["hubble_dilution_psi_B_GeV4"])))
    dump("Q571_NUMERICS", obj)
    return obj
