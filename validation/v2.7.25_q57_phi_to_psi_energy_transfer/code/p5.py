

# ------------------------------------------------------------ S7 sayisal dogrulama
LAM = LAMBDA_PHI
PHI_C_OVER_MPL = PHI_C / M_PL
A_FUEL = V0_HIGH / (MU ** 2 * M_PL ** 2)
E_RATIO = M_PSI ** 2 / MU ** 2
C_CROSS = C_A * PSI_0 ** 2 / MU ** 2
EPS_PSI = MU ** 2 / (M_PL ** 2 * LAMBDA_PSI)
U0 = MU ** 4 / (4.0 * LAMBDA_PSI)


def f_fuel(phi):
    return -math.expm1(-LAM * phi ** 2)


def fp_fuel(phi):
    return 2.0 * LAM * phi * math.exp(-LAM * phi ** 2)


def g_psi(phi):
    return E_RATIO * (KAPPA * phi ** 2 - 1.0)


def rhs_system(tau, y, backreaction=True):
    phi, u, s, w = y
    g = g_psi(phi)
    rho_phi_d = 0.5 * u ** 2 + A_FUEL * f_fuel(phi)
    rho_psi_d = EPS_PSI * (0.5 * w ** 2 + 0.5 * g * s ** 2 + 0.25 * s ** 4)
    h2 = (rho_phi_d + rho_psi_d) / 3.0
    h = math.sqrt(h2) if h2 > 0.0 else 0.0
    cross = C_CROSS * phi * s ** 2 if backreaction else 0.0
    dphi = u
    du = -3.0 * h * u - A_FUEL * fp_fuel(phi) - cross
    ds = w
    dw = -3.0 * h * w - g * s - s ** 3
    return [dphi, du, ds, dw]


def h_of_state(phi, u, s, w):
    g = g_psi(phi)
    rho_phi_d = 0.5 * u ** 2 + A_FUEL * f_fuel(phi)
    rho_psi_d = EPS_PSI * (0.5 * w ** 2 + 0.5 * g * s ** 2 + 0.25 * s ** 4)
    h2 = (rho_phi_d + rho_psi_d) / 3.0
    return math.sqrt(h2) if h2 > 0.0 else 0.0


def omega_eff(phi, s):
    """V_act'in egrisi: omega^2 = m_eff^2 + 3 lambda_psi psi^2 (psi_0^2=mu^2/lambda cinsinden)."""
    w2 = MU ** 2 * (g_psi(phi) + 3.0 * s ** 2)
    return math.sqrt(abs(w2)), w2


def integrate(phi0, u0, s0, w0, tau_end=2.0, n_out=4001, rtol=1e-10, atol=1e-12,
              method="DOP853", backreaction=True):
    np = _np()
    solve_ivp = _solve_ivp()
    tau_eval = np.linspace(0.0, tau_end, n_out)
    sol = solve_ivp(lambda t, y: rhs_system(t, y, backreaction), (0.0, tau_end),
                    [phi0, u0, s0, w0], method=method, t_eval=tau_eval,
                    rtol=rtol, atol=atol, max_step=tau_end / 2000.0)
    if not sol.success:
        return {"success": False, "message": sol.message, "method": method}
    phi = sol.y[0]
    u = sol.y[1]
    s = sol.y[2]
    w = sol.y[3]
    out = {"success": True, "method": method, "rtol": rtol, "atol": atol,
           "n_out": n_out, "tau_end": tau_end, "backreaction": backreaction,
           "nfev": int(sol.nfev), "tau": sol.t, "phi": phi, "u": u, "s": s, "w": w}
    return out


def analyse(run):
    """Boyutsuz kosudan fiziksel teshisler (GeV birimleri)."""
    np = _np()
    phi = run["phi"] * M_PL
    phid = run["u"] * M_PL * MU
    psi = run["s"] * PSI_0
    psid = run["w"] * PSI_0 * MU
    tau = run["tau"]
    H = np.array([h_of_state(phi[i] / M_PL, run["u"][i], run["s"][i], run["w"][i]) * MU
                  for i in range(len(tau))])
    q = np.array([q_psi0(phi[i], phid[i], psi[i]) for i in range(len(tau))])
    q_exc = np.array([q_psi_exc0(phi[i], phid[i], psi[i]) for i in range(len(tau))])
    rp = np.array([rho_phi(phi[i], phid[i]) for i in range(len(tau))])
    pp = np.array([p_phi(phi[i], phid[i]) for i in range(len(tau))])
    rs = np.array([rho_psi(phi[i], psi[i], psid[i]) for i in range(len(tau))])
    ps_ = np.array([p_psi(phi[i], psi[i], psid[i]) for i in range(len(tau))])
    r_exc = np.array([0.5 * psid[i] ** 2 + u_exc(phi[i], psi[i]) for i in range(len(tau))])

    g_arr = np.array([g_psi(phi[i] / M_PL) for i in range(len(tau))])
    rho_phi_t = 0.5 * run["u"] ** 2 + A_FUEL * np.array([f_fuel(phi[i] / M_PL) for i in range(len(tau))])
    rho_psi_t = EPS_PSI * (0.5 * run["w"] ** 2 + 0.5 * g_arr * run["s"] ** 2 + 0.25 * run["s"] ** 4)
    h2_arr = (rho_phi_t + rho_psi_t) / 3.0
    if np.any(h2_arr <= 0.0):
        first_bad = int(np.argmax(h2_arr <= 0.0))
        h2_pathology_tau = float(tau[first_bad])
        valid_frac = first_bad / float(len(tau))
    else:
        h2_pathology_tau = None
        valid_frac = 1.0
    valid_mask = (h2_arr > 0.0)
    m2 = np.array([m_eff2(phi[i]) for i in range(len(tau))])
    psi0_loc = np.where(m2 < 0.0, np.sqrt(np.abs(m2) / LAMBDA_PSI), 0.0)
    with np.errstate(divide="ignore", invalid="ignore"):
        ratio = np.where(psi0_loc > 0.0, np.abs(psi) / psi0_loc, np.inf)
    omega = np.array([omega_eff(phi[i] / M_PL, run["s"][i])[0] for i in range(len(tau))])
    h_over_omega = H / omega

    dt = np.gradient(tau) / MU
    int_q = float(np.sum(q * dt))
    int_abs_q = float(np.sum(np.abs(q) * dt))
    int_q_exc = float(np.sum(q_exc * dt))

    # zincir kurali artigi (EOM ile) - terim olcekli, katastrofik iptal korumali
    chain = []
    for i in range(len(tau)):
        Hh = H[i]
        pdd = psi_ddot(phi[i], psi[i], psid[i], Hh)
        terms = [psid[i] * pdd,
                 C_A * phi[i] * phid[i] * psi[i] ** 2,
                 m_eff2(phi[i]) * psi[i] * psid[i],
                 LAMBDA_PSI * psi[i] ** 3 * psid[i],
                 3.0 * Hh * psid[i] ** 2]
        lhs = sum(terms)
        denom = sum(abs(t) for t in terms) + abs(q[i])
        chain.append(abs(lhs - q[i]) / denom if denom > 0.0 else 0.0)

    # toplam enerji korunumu (FD, cikti izgarasinda) - simetrik goreli
    rho_tot = rp + rs
    p_tot = pp + ps_
    drho = np.gradient(rho_tot, tau) * MU
    src = 3.0 * H * (rho_tot + p_tot)
    denom = np.abs(drho) + np.abs(src)
    tot_res = np.where(denom > 0.0, np.abs(drho + src) / np.maximum(denom, 1e-300), 0.0)
    big = np.abs(src) > 1e-6 * np.max(np.abs(src))
    interior = np.zeros(len(tau), dtype=bool)
    interior[25:-25] = True
    mask = big & interior & valid_mask
    tot_res_big = float(np.max(tot_res[mask])) if np.any(mask) else None

    # quartic teshisi (QFA tarzi, kuyruk ortalamasi)
    v2 = 0.5 * m2 * psi ** 2
    v4 = 0.25 * LAMBDA_PSI * psi ** 4
    r4 = np.where((v4 + np.abs(v2)) > 0.0, v4 / (v4 + np.abs(v2)), 0.0)
    uexc = v4 + v2 - np.where(m2 < 0.0, -(m2 ** 2) / (4.0 * LAMBDA_PSI), 0.0)
    ke = 0.5 * psid ** 2
    wpsi = np.where((ke + uexc) > 0.0, (ke - uexc) / np.maximum(ke + uexc, 1e-300), 0.0)
    tail_idx = slice(int(0.8 * len(tau)), len(tau))
    r4_tail = float(np.mean(r4[tail_idx]))
    w_tail = float(np.mean(wpsi[tail_idx]))
    ratio_med = float(np.median(ratio[tail_idx])) if np.all(np.isfinite(ratio[tail_idx])) else None
    sign_changes = int(np.sum(np.sign(psi[:-1]) != np.sign(psi[1:])))
    turning_points = int(np.sum(np.sign(psid[:-1]) != np.sign(psid[1:])))
    tail_ratio = ratio[tail_idx]
    tail_hw = h_over_omega[tail_idx]
    return {
        "H_start_GeV": float(H[0]), "H_end_GeV": float(H[-1]),
        "H_over_omega_min": float(np.nanmin(h_over_omega)),
        "H_over_omega_tail_median": float(np.median(tail_hw)),
        "psi_max_GeV": float(np.max(np.abs(psi))),
        "psi_max_over_psi_0": float(np.max(np.abs(psi)) / PSI_0),
        "psi_over_psi0loc_max": float(np.max(ratio[np.isfinite(ratio)])) if np.any(np.isfinite(ratio)) else None,
        "psi_over_psi0loc_tail_min": float(np.nanmin(tail_ratio)) if np.all(np.isfinite(tail_ratio)) else None,
        "psi_over_psi0loc_tail_max": float(np.nanmax(tail_ratio)) if np.all(np.isfinite(tail_ratio)) else None,
        "psi_over_psi0loc_tail_median": ratio_med,
        "R4_tail_mean": r4_tail,
        "w_tail_mean": w_tail,
        "sign_changes": sign_changes,
        "Q_peak_abs_GeV5": float(np.max(np.abs(q))),
        "Q_first_GeV5": float(q[0]), "Q_last_GeV5": float(q[-1]),
        "int_Q_dt_GeV4": int_q, "int_absQ_dt_GeV4": int_abs_q,
        "int_Q_exc_dt_GeV4": int_q_exc,
        "Q_negative_fraction": float(np.mean(q < 0.0)),
        "h2_pathology_tau": h2_pathology_tau,
        "h2_pathology_fraction_after": (1.0 - valid_frac) if h2_pathology_tau is not None else 0.0,
        "valid_window_fraction": valid_frac,
        "chain_rule_residual_max": float(np.max(chain)),
        "total_conservation_fd_max": float(np.max(tot_res)),
        "total_conservation_fd_max_active_region": tot_res_big,
        "total_conservation_fd_median": float(np.median(tot_res)),
        "turning_points": turning_points,
        "rho_phi_start_GeV4": float(rp[0]), "rho_phi_end_GeV4": float(rp[-1]),
        "rho_psi_exc_start_GeV4": float(r_exc[0]), "rho_psi_exc_end_GeV4": float(r_exc[-1]),
        "Q_over_H_rho_phi_max": float(np.max(np.abs(q) / np.maximum(np.abs(H * rp), 1e-300))),
        "Q_over_3H_rho_psi_max": float(np.max(np.abs(q) / np.maximum(np.abs(3.0 * H * rs), 1e-300))),
    }


def q57_classifier(diag, s0, w0):
    """Q57'ye OZGU teshis siniflandiricisi (PROPOSED_DIAGNOSTIC; QFA'nin yerine gecmez)."""
    if abs(s0) < 1e-14 and abs(w0) < 1e-14:
        return "TRIVIAL_ZERO_SEED_INVARIANT"
    if diag["turning_points"] < 2:
        if (diag["psi_over_psi0loc_tail_median"] or 0.0) > math.sqrt(2.0):
            return "QUARTIC_DOMINANT_SETTLING_NO_OSCILLATION"
        return "NO_OSCILLATION_TRACKING"
    if diag["R4_tail_mean"] > 0.5 and diag["H_over_omega_tail_median"] < 1.0:
        return "QUARTIC_CANDIDATE"
    med = diag["psi_over_psi0loc_tail_median"]
    if med is not None and 0.5 <= med <= 1.5:
        return "ADIABATIC_TRACKING_OF_MINIMUM"
    return "NON_QUARTIC_EXCITED"
