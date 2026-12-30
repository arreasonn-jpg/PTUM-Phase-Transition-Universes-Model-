

# ------------------------------------------------------------- S15 manifest
def build_manifest():
    entries = []
    rel_pkg = os.path.relpath(PKG, REPO)
    files = []
    for name in sorted(os.listdir(PKG)):
        full = os.path.join(PKG, name)
        if not os.path.isfile(full):
            continue
        if name in (MANIFEST_TXT, "Q57_MANIFEST.json"):
            continue
        files.append(os.path.join(rel_pkg, name))
    code_dir = os.path.join(PKG, "code")
    if os.path.isdir(code_dir):
        for name in sorted(os.listdir(code_dir)):
            full = os.path.join(code_dir, name)
            if os.path.isfile(full) and name.endswith(".py"):
                files.append(os.path.join(rel_pkg, "code", name))
    if os.path.exists(TEST_FILE):
        files.append(os.path.relpath(TEST_FILE, REPO))
    lines = []
    for rel in files:
        lines.append("%s  %s" % (sha256_file(os.path.join(REPO, rel)), rel))
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    check = verify_manifest(os.path.join(rel_pkg, MANIFEST_TXT))
    obj = {"schema": SCHEMA, "module": "S15 manifest", "n_files": len(lines),
           "verify": {"n": check["n"], "mismatches": check["mismatches"],
                      "ok": not check["mismatches"]},
           "note": "manifest kendisini ve Q57_MANIFEST.json'u ICERMEZ"}
    dump("Q57_MANIFEST", obj)
    return obj


# ------------------------------------------------------------------ ana akis
def main():
    print("Q57 - Phi->psi enerji aktarim kanali denetimi (v1.0)")
    prov = s0_provenance()
    print("S0 provenans: %d manifest, uyusmazlik=%d" %
          (prov["prior_packages_verified"], len(prov["prior_packages_mismatched"])))
    anchors = s1_anchors()
    print("S1 capalar: %d, hepsi_ok=%s" % (anchors["n_anchors"], anchors["all_tokens_ok"]))
    params = s2b_parameters()
    inv = s2_inventory()
    print("S2 envanter: %d terim, %s" % (inv["n_terms"], inv["class_counts"]))
    der = s3_derivation()
    print("S3 turetim: zincir kurali psi=%.1e phi=%.1e, => aktarim korunumlu"
          % (der["identity_residuals"]["psi_continuity_max_rel"],
             der["identity_residuals"]["phi_continuity_max_rel"]))
    ch = s4_channels()
    print("S4 kanallar: mevcut=%s eksik=%s" % (ch["present_channels"], ch["missing_channels"]))
    qfa = s5_qfa()
    print("S5 QFA: 3Hc/(2mu)=%.4f (kayit %.4f), yuksek olcek quartik satir=%d/%d"
          % (qfa["qfa_values"]["damping_ratio_independent_recompute"],
             qfa["qfa_values"]["damping_ratio_exact_endpoint_recorded"],
             qfa["qfa_values"]["high_scale_quartic_rows"],
             qfa["qfa_values"]["high_scale_total_rows"]))
    num = s7_numerics()
    print("S7 sayisal: %d kosu, siniflar=%s" % (
        len(num["seed_scan"]) + len(num["fuel_ic_scan"]) + len(num["minkowski_control"]),
        num["class_counts"]))
    print("    kanonik kuartik aday=%s | kanonik olmayan=%s" % (
        num["canonical_quartic_candidates"], num["noncanonical_quartic_candidates"]))
    print("    kritik seed: %s ; kapasite/gereksinim=%.2e" % (
        num["critical_seed"]["between_psi_over_psi_0"],
        num["critical_seed"]["capacity_over_requirement_at_upper"]))
    eff = s6_efficiency(num)
    print("S6 verim: eta_signed=%.3e, |int Q|=%.3e GeV^4, |int Q|/E_phi=%.3e" % (
        eff["computed"]["eta_signed"], eff["computed"]["int_absQ_dt_GeV4"],
        eff["computed"]["eta_absolute"]))
    miss = s8_missing()
    print("S8 eksik/uzanti: A=%d B=%d C=%d" % (
        len(miss["category_A_not_in_canonical_not_derivable"]),
        len(miss["category_B_model_extensions"]),
        len(miss["canonical_but_not_computed"])))
    dec = s9_decision(num, eff, qfa)
    print("S9 karar: %s" % dec["primary_decision"]["label"])
    print("    ikincil: %s" % [s["label"] for s in dec["secondary_limitations"]])
    ledger = s11_ledger(num, eff, dec)
    mat = s12_maturity(num, eff)
    invs = s13_invariants()

    passed = sum(1 for c in CHECKS if c["pass"])
    failed = [c for c in CHECKS if not c["pass"]]
    diag = {"schema": SCHEMA, "module": "S10 audit checks",
            "n_checks": len(CHECKS), "n_passed": passed,
            "all_passed": len(failed) == 0,
            "failed": [{"id": c["id"], "desc": c["desc"], "detail": c["detail"]} for c in failed],
            "checks": CHECKS}
    dump("Q57_DIAGNOSTICS", diag)
    print("S10 denetimler: %d gecti=%s basarisiz=%s" % (passed, not failed, [c["id"] for c in failed]))

    main_obj = {
        "schema": SCHEMA, "module": "S14 main summary",
        "primary_decision": dec["primary_decision"]["label"],
        "secondary_labels": [s["label"] for s in dec["secondary_limitations"]],
        "canonical_physics_answers": dec["answers_to_research_questions"],
        "key_numbers": {
            "C_A_dimensionless": C_A,
            "alpha": ALPHA, "mu_GeV": MU, "psi_0_GeV": PSI_0,
            "V0_GeV4": V0_HIGH, "H_c_GeV": H_C,
            "damping_ratio": DAMPING_RATIO,
            "Q_peak_GeV5": qfa["channel_capacity_vs_requirement"]["Q_peak_GeV5"],
            "int_absQ_dt_GeV4_reference": eff["computed"]["int_absQ_dt_GeV4"],
            "eta_signed": eff["computed"]["eta_signed"],
            "critical_seed_over_psi_0": num["critical_seed"]["between_psi_over_psi_0"],
            "capacity_over_requirement": num["critical_seed"]["capacity_over_requirement_at_upper"],
            "E_excitation_required_GeV4": num["critical_seed"]["E_excitation_at_upper_GeV4"],
            "Rho_phi_at_threshold_GeV4": qfa["energy_reserve"]["rho_phi_at_threshold_GeV4"],
        },
        "tests": {"n_checks": len(CHECKS), "n_passed": passed, "all_passed": not failed},
        "files": ["Q57_PROVENANCE", "Q57_SOURCE_ANCHORS", "Q57_INTERACTION_INVENTORY",
                  "Q57_PARAMETER_SETS", "Q57_TRANSFER_DERIVATION", "Q57_CHANNEL_CLASSIFICATION",
                  "Q57_QFA_CONNECTION", "Q57_NUMERICAL", "Q57_EFFICIENCY_BOUNDS",
                  "Q57_MISSING_MECHANISMS", "Q57_DECISION", "Q57_DIAGNOSTICS",
                  "Q57_CLAIM_LEDGER", "Q57_MATURITY", "Q57_INVARIANTS", "Q57_MAIN", "Q57_MANIFEST"],
        "not_claimed": [
            "kuartik etkinlesmenin gerceklestigi",
            "Phi enerjisinin psi'ye aktarildigi",
            "kuantum seed genliginin hesaplandigi",
            "Gate durumlarinin degistigi",
            "Q56'nin baslatilmasi",
        ],
    }
    dump("Q57_MAIN", main_obj)
    man = build_manifest()
    print("S15 manifest: %d dosya, %s" % (man["n_files"], man["verify"]))
    print("bitti")
    return 0


if __name__ == "__main__":
    sys.exit(main())
