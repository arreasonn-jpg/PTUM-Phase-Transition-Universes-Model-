

U0_THRESHOLD_IC = -math.sqrt(2.0 * K_END_OVER_V0 * (V0_HIGH / (MU ** 2 * M_PL ** 2)))


def auto_n_out(s0, tau_end, n_min=8001, samples_per_period=60, cap=200001):
    """Kuartik salinim frekansi ~ sqrt(3 lambda) psi ~ sqrt(3) s mu; yeterli ornekleme sec."""
    freq_mu = math.sqrt(abs(E_RATIO * (KAPPA * 1.0 - 1.0)) + 3.0 * s0 ** 2)
    need = int(tau_end * freq_mu * samples_per_period)
    return max(n_min, min(cap, need))


def run_case(tag, phi0_over_phic, u0, s0, w0=0.0, tau_end=6.0, n_out=None,
             method="DOP853", rtol=1e-10, atol=1e-12, backreaction=True,
             label="CANONICAL_BENCHMARK"):
    if n_out is None:
        n_out = auto_n_out(s0, tau_end)
    run = integrate(phi0_over_phic * PHI_C_OVER_MPL, u0, s0, w0, tau_end=tau_end,
                    n_out=n_out, rtol=rtol, atol=atol, method=method,
                    backreaction=backreaction)
    if not run["success"]:
        return {"tag": tag, "label": label, "success": False,
                "solver_message": run.get("message", "")}
    diag = analyse(run)
    freq_tail = math.sqrt(abs(E_RATIO * (KAPPA - 1.0)) + 3.0 * max(s0, 0.0) ** 2)
    diag["tail_period_tau"] = 2.0 * math.pi / freq_tail if freq_tail > 0 else None
    diag["samples_per_period"] = (diag["tail_period_tau"] / (tau_end / (n_out - 1))
                                  if diag["tail_period_tau"] else None)
    cls = q57_classifier(diag, s0, w0)
    psi_init = s0 * PSI_0
    e_exc_init = 0.25 * LAMBDA_PSI * psi_init ** 4 + 0.5 * (w0 * PSI_0 * MU) ** 2
    out = {
        "tag": tag, "label": label, "success": True,
        "solver": {"method": method, "rtol": rtol, "atol": atol, "n_out": n_out,
                   "tau_end": tau_end, "nfev": run["nfev"], "backreaction": backreaction},
        "ic": {"phi_over_phi_c": phi0_over_phic, "u0": u0, "psi_over_psi_0": s0, "w0": w0},
        "classification": cls,
        "seed_class": ("CANONICAL_SCALE_SEED" if abs(s0) <= 5.0 else "NON_CANONICAL_LARGE_SEED"),
        "E_excitation_initial_GeV4": e_exc_init,
        "capacity_over_requirement": (diag["int_absQ_dt_GeV4"] / e_exc_init) if e_exc_init > 0 else None,
        "diagnostics": diag,
    }
    return out


def s7_numerics():
    ref = run_case("REF_S1", 1.00, U0_THRESHOLD_IC, 1.0)

    seed_scan = [run_case("SEED_%g" % s0, 1.00, U0_THRESHOLD_IC, s0)
                 for s0 in (0.0, 1e-3, 0.1, 1.0, 2.0, 5.0, 20.0, 100.0, 200.0, 1000.0)]

    fuel_scan = []
    for phi0 in (0.95, 1.00, 1.05):
        fuel_scan.append(run_case("FUEL_phi%g" % phi0, phi0, U0_THRESHOLD_IC, 1.0))
    for u0 in (0.0, -2.0, -8.0, +2.0):
        fuel_scan.append(run_case("FUEL_u%+g" % u0, 1.00, u0, 1.0))

    solver_study = []
    for method in ("DOP853", "RK45", "Radau"):
        run = run_case("SOLVER_%s" % method, 1.00, U0_THRESHOLD_IC, 1.0, method=method,
                       tau_end=2.0, n_out=4001)
        if run["success"]:
            run["solver"]["psi_end"] = run["diagnostics"]["psi_max_GeV"]
            run["solver"]["R4_tail"] = run["diagnostics"]["R4_tail_mean"]
        solver_study.append(run)

    tol_study = [run_case("TOL_%g" % rt, 1.00, U0_THRESHOLD_IC, 1.0, rtol=rt, atol=rt * 1e-2,
                          tau_end=2.0, n_out=4001)
                 for rt in (1e-8, 1e-10, 1e-12)]

    grid_study = [run_case("GRID_%d" % n, 1.00, U0_THRESHOLD_IC, 1.0, tau_end=6.0, n_out=n)
                  for n in (4001, 16001, 64001)]
    # en kotu FD artigi veren kosu icin de izgara trendi
    worst_fd_tag = max(
        [r for r in fuel_scan if r.get("success")],
        key=lambda r: r["diagnostics"]["total_conservation_fd_max_active_region"] or 0.0)
    worst_fd_grid = []
    for n in (4001, 16001, 64001):
        worst_fd_grid.append(run_case("WORSTFD_%d" % n, worst_fd_tag["ic"]["phi_over_phi_c"],
                                      worst_fd_tag["ic"]["u0"], worst_fd_tag["ic"]["psi_over_psi_0"],
                                      tau_end=6.0, n_out=n))

    coupling_off = run_case("NO_BACKREACTION", 1.00, U0_THRESHOLD_IC, 1.0,
                            backreaction=False, tau_end=2.0, n_out=4001)

    minkowski = [run_case("MINKOWSKI_s%g" % s0, 0.0, 0.0, s0, tau_end=12.0, n_out=16001,
                          label="HYPOTHETICAL_CONTROL_MINKOWSKI")
                 for s0 in (math.sqrt(2.0), 6.0, 200.0, 1000.0)]

    # egim karsilastirmalari (sayisal sapma)
    def spread(runs, key):
        vals = [r["diagnostics"][key] for r in runs
                if r.get("success") and r["diagnostics"][key] is not None]
        if len(vals) < 2:
            return None
        m = sum(vals) / len(vals)
        return {"min": min(vals), "max": max(vals), "mean": m,
                "rel_spread": (max(vals) - min(vals)) / abs(m) if m else None}

    solver_spread = spread(solver_study, "psi_max_GeV")
    grid_spread = spread(grid_study, "psi_max_GeV")
    tol_spread = spread(tol_study, "psi_max_GeV")

    # geri tepkime etkisi
    back_max = None
    if coupling_off.get("success") and ref.get("success"):
        r1 = integrate(PHI_C_OVER_MPL, U0_THRESHOLD_IC, 1.0, 0.0, tau_end=2.0, n_out=4001)
        r0 = integrate(PHI_C_OVER_MPL, U0_THRESHOLD_IC, 1.0, 0.0, tau_end=2.0, n_out=4001,
                       backreaction=False)
        dphi = max(abs(a - b) for a, b in zip(r1["phi"], r0["phi"])) / PHI_C_OVER_MPL
        ds = max(abs(a - b) / max(abs(a), 1e-30) for a, b in zip(r1["s"], r0["s"]))
        back_max = {"max_rel_phi_diff": dphi, "max_rel_psi_diff": ds}

    classes = {}
    for r in seed_scan + fuel_scan + minkowski:
        if r.get("success"):
            classes[r["classification"]] = classes.get(r["classification"], 0) + 1
    canonical_quartic = [r["tag"] for r in seed_scan + fuel_scan
                         if r.get("success") and r["classification"] == "QUARTIC_CANDIDATE"
                         and r["seed_class"] == "CANONICAL_SCALE_SEED"]
    noncanonical_quartic = [r["tag"] for r in seed_scan
                            if r.get("success") and r["classification"] == "QUARTIC_CANDIDATE"
                            and r["seed_class"] == "NON_CANONICAL_LARGE_SEED"]

    # kritik seed: R4>0.5 ilk gecis (100 -> 200 arasi)
    crit = None
    prev = None
    for r in seed_scan:
        if not r.get("success") or r["classification"] == "NUMERICALLY_UNDER_RESOLVED":
            continue
        if prev is not None and prev["diagnostics"]["R4_tail_mean"] <= 0.5 < r["diagnostics"]["R4_tail_mean"]:
            crit = {"between_psi_over_psi_0": [prev["ic"]["psi_over_psi_0"], r["ic"]["psi_over_psi_0"]],
                    "E_excitation_at_upper_GeV4": r["E_excitation_initial_GeV4"],
                    "capacity_over_requirement_at_upper": r["capacity_over_requirement"],
                    "R4_lower": prev["diagnostics"]["R4_tail_mean"],
                    "R4_upper": r["diagnostics"]["R4_tail_mean"]}
        prev = r

    obj = {
        "schema": SCHEMA, "module": "S7 numerical validation",
        "system": {
            "dimensionless": ("phi=Phi/M_Pl, s=psi/psi_0, tau=mu t; "
                              "phi'' + 3h phi' + A f'(phi) + C phi s^2 = 0; "
                              "s'' + 3h s' + E(kappa phi^2 - 1) s + s^3 = 0"),
            "coefficients": {"A": A_FUEL, "C": C_CROSS, "E": E_RATIO, "kappa": KAPPA,
                             "eps_psi_in_h": EPS_PSI},
            "hubble": "h^2 = (1/3)[phi'^2/2 + A f(phi) + eps_psi(..)]",
            "ic_threshold_matched": {"phi_over_phi_c": 1.0,
                                     "u0": U0_THRESHOLD_IC,
                                     "u0_source": "K_end/V_0 = 0.00963246 (main.tex:1491)"},
            "classifier": ("PROPOSED_DIAGNOSTIC: R4_tail>1/2 ve H/omega<1 ve >=2 donum noktasi "
                           "=> QUARTIC_CANDIDATE; QFA'nin siniflandiricisinin yerine GECMEZ"),
        },
        "reference_run": ref,
        "seed_scan": seed_scan,
        "fuel_ic_scan": fuel_scan,
        "solver_study": solver_study,
        "tolerance_study": tol_study,
        "grid_study": grid_study,
        "worst_fd_grid_study": {"tag": worst_fd_tag["tag"], "runs": worst_fd_grid},
        "no_backreaction_run": coupling_off,
        "backreaction_effect": back_max,
        "minkowski_control": minkowski,
        "spreads": {"solver": solver_spread, "grid": grid_spread, "tolerance": tol_spread},
        "class_counts": classes,
        "canonical_quartic_candidates": canonical_quartic,
        "noncanonical_quartic_candidates": noncanonical_quartic,
        "critical_seed": crit,
        "truncation_pathology": {
            "statement": ("Iki-alan kesitinde psi sektorunun Hilbert enerjisi V_min = -mu^4/(4 lambda_psi) "
                          "kadar negatif olabilir; fuel enerjisi tukendiginde toplam rho < 0 olur ve "
                          "H^2 < 0 cikar. Bu, iki-alan kesitinin (SM/reheating ve vakum enerjisi "
                          "yeniden normalizasyonu OLMADAN) gec zamanlarda gecerli olmadigini gosterir."),
            "V_min_at_phi_zero_GeV4": -(M_PSI ** 4) / (4.0 * LAMBDA_PSI),
            "runs_with_h2_pathology": [r["tag"] for r in seed_scan + fuel_scan + minkowski
                                       if r.get("success")
                                       and r["diagnostics"]["h2_pathology_tau"] is not None],
            "first_pathology_tau": {r["tag"]: r["diagnostics"]["h2_pathology_tau"]
                                    for r in seed_scan + fuel_scan + minkowski
                                    if r.get("success")
                                    and r["diagnostics"]["h2_pathology_tau"] is not None},
            "consequence": ("Gec zaman teshisleri (R4, w, H/omega) yalnizca gecerli pencere icinde "
                            "yorumlanir; patoloji sonrasi degerler KANIT SAYILMAZ."),
        },
        "conservation": {
            "chain_rule_max_all_runs": max(
                [r["diagnostics"]["chain_rule_residual_max"] for r in seed_scan + fuel_scan
                 if r.get("success")] or [0.0]),
            "total_fd_max_all_runs": max(
                [r["diagnostics"]["total_conservation_fd_max_active_region"]
                 for r in seed_scan + fuel_scan
                 if r.get("success") and r["classification"] != "NUMERICALLY_UNDER_RESOLVED"
                 and r["diagnostics"]["total_conservation_fd_max_active_region"]]
                or [0.0]),
            "under_resolved_runs": [r["tag"] for r in seed_scan + fuel_scan
                                    if r.get("success")
                                    and r["classification"] == "NUMERICALLY_UNDER_RESOLVED"],
            "note": ("zincir kurali artigi EOM ile ODE'nin ayni oldugunu dogrular (cebir); "
                     "sonlu fark artigi cikti izgarasinin fonksiyonudur ve izgara inceldikce kuculur"),
        },
        "caveats": [
            "Iki-alan kesitinde V_eff(0)=0 oldugu icin gec zamanlarda H -> 0; bu yuzden "
            "'H/omega < 1' gec kuyrukta KISITLAYICI degildir ve tek basina etkinlesme kaniti sayilmaz.",
            "psi=0 dogal IC'de kanal tamamen etkisizdir; tum kuartik adaylar psi'de sifirdan "
            "farkli ve KANONIK OLMAYAN seed gerektirir.",
            "SM/reheating ve kuantum mod uretimi bu kesitte YOK; sonuclar bu sinirlama altinda gecerlidir.",
        ],
    }
    dump("Q57_NUMERICAL", obj)

    # kontroller
    add("N33", "psi=0 kosusu tam degismez (Q = 0, psi = 0)",
        seed_scan[0]["diagnostics"]["psi_max_GeV"] == 0.0
        and seed_scan[0]["diagnostics"]["int_absQ_dt_GeV4"] == 0.0)
    add("N34", "zincir kurali artigi tum kosularda < 1e-12",
        obj["conservation"]["chain_rule_max_all_runs"] < 1e-12,
        "%.2e" % obj["conservation"]["chain_rule_max_all_runs"])
    fd_series = [r["diagnostics"]["total_conservation_fd_max_active_region"]
                 for r in worst_fd_grid if r.get("success")]
    fd_series = [x for x in fd_series if x is not None]
    monotone = len(fd_series) == 3 and fd_series[0] > fd_series[1] > fd_series[2]
    add("N35", "enerji bilanco artigi (FD) izgara inceldikce monoton kuculuyor",
        monotone, " -> ".join("%.2e" % x for x in fd_series))
    order = None
    if len(fd_series) == 3 and all(x > 0 for x in fd_series):
        order = math.log(fd_series[0] / fd_series[1]) / math.log(4.0)
    add("N35b", "FD artigi birinci mertebe yakinsiyor (gozlenen mertebe >= 0.8)",
        order is not None and order >= 0.8,
        "p=%.2f son=%.2e" % (order if order is not None else -1.0,
                             fd_series[-1] if fd_series else -1.0))
    add("N36", "3 cozucu (solver) ayni rejimi veriyor",
        len({r["classification"] for r in solver_study if r.get("success")}) == 1,
        str([r.get("classification") for r in solver_study]))
    gs = (grid_spread or {}).get("rel_spread")
    ts = (tol_spread or {}).get("rel_spread")
    add("N37", "izgara ve tolerans calismalari 1e-4 duzeyinde kararli",
        gs is not None and ts is not None and gs < 1e-4 and ts < 1e-4,
        "grid=%.1e tol=%.1e" % (gs if gs is not None else -1.0,
                                ts if ts is not None else -1.0))
    add("N38", "Phi geri tepkimesi ihmal edilebilir",
        (back_max or {}).get("max_rel_phi_diff", 1.0) < 1e-6,
        str((back_max or {}).get("max_rel_phi_diff")))
    add("N39", "kanonik (dogal IC) kosullarda kuartik aday YOK",
        len(canonical_quartic) == 0, str(canonical_quartic))
    add("N40", "kuartik aday yalnizca buyuk (kanonik olmayan) seed ile",
        crit is not None, str(crit))
    add("N41", "aktarim kapasitesi gereken uyarmanin altinda",
        crit is not None and crit["capacity_over_requirement_at_upper"] < 0.5,
        str((crit or {}).get("capacity_over_requirement_at_upper")))
    add("N42b", "iki-alan kesitinin gec zaman patolojisi (H^2<=0) belgelendi",
        len(obj["truncation_pathology"]["runs_with_h2_pathology"]) > 0,
        str(obj["truncation_pathology"]["runs_with_h2_pathology"]))
    add("N42", "Minkowski kontrolu ayri etiketlendi",
        all(r["label"] == "HYPOTHETICAL_CONTROL_MINKOWSKI" for r in minkowski))
    return obj
