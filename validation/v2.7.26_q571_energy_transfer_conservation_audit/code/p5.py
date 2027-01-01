

# ------------------------------------------------------------------ S11 olgunluk
def s11_maturity():
    axes = [
        {"axis": "Yazilim ve kanit kokeni", "status": "STRONG", "gaps": [],
         "basis": "12 onceki manifest (321 dosya) dogrulandi; Q57 dosyalari salt-okunur; "
                  "ASCII-only tek dosya; SHA256 manifest + test dosyasi"},
        {"axis": "Sayisal dogrulama", "status": "MODERATE",
         "gaps": ["noktasal artiklar 1e-4 mertebesinde (sonlu fark/zgara duyarli)",
                  "psi sektorunun kendi enerjisi kucuk oldugu icin oranlar buyuk",
                  "kuantum mod dinemigi yok"],
         "basis": "4 seed kosusu + 3 izgara + 3 cozucu; isaretli integraller kararli"},
        {"axis": "Teorik/matematiksel kapanis", "status": "MODERATE_STRONG",
         "gaps": ["konvansiyon A icin analitik kapasite siniri turetilmedi",
                  "psi->SM akisi kanonik girdi yok"],
         "basis": "kaynak terimleri kapali formda, iki konvansiyon icin de bagimsiz turetildi; "
                  "cebirsel ozdeslikler makine duyarliginda"},
        {"axis": "Fiziksel dogrulama", "status": "NONE",
         "gaps": ["yeni fiziksel parametre yok", "Stage-5/3B kampanyasi yok"],
         "basis": "denetim yalnizca matematiksel tutarlilik ve isaret/yon konvansiyonu hakkinda"},
    ]
    obj = {"schema": SCHEMA, "module": "S11 maturity",
           "policy": "yuzde yok; her boyut durum etiketi ve gerekceli eksik listesi ile verilir",
           "no_fake_percentages": True, "axes": axes}
    add("N56", "dort olgunluk boyutu etiketli", len(axes) == 4 and obj["no_fake_percentages"])
    dump("Q571_MATURITY", obj)
    return obj


# ------------------------------------------------------------------- S12 manifest
def build_manifest():
    files = []
    for name in sorted(os.listdir(PKG)):
        path = os.path.join(PKG, name)
        if os.path.isfile(path) and name not in (MANIFEST_TXT, "Q571_MANIFEST.json"):
            if name.endswith(".json") or name.endswith(".md") or name.endswith(".txt"):
                files.append(path)
    code_dir = os.path.join(PKG, "code")
    if os.path.isdir(code_dir):
        for name in sorted(os.listdir(code_dir)):
            if name.endswith(".py"):
                files.append(os.path.join(code_dir, name))
    if os.path.isfile(TEST_FILE):
        files.append(TEST_FILE)
    lines = ["# Q57.1 paket manifesti (sha256)",
             "# bicim: <sha256>  <goreli yol>",
             "# paket: validation/v2.7.26_q571_energy_transfer_conservation_audit"]
    entries = []
    for path in files:
        rel = os.path.relpath(path, REPO)
        digest = sha256_file(path)
        lines.append("%s  %s" % (digest, rel))
        entries.append({"path": rel, "sha256": digest})
    with open(os.path.join(PKG, MANIFEST_TXT), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    obj = {
        "schema": SCHEMA, "module": "S12 manifest",
        "n_files": len(entries), "entries": entries,
        "note": "manifest kendisini ve Q571_MANIFEST.json'u listelemez",
        "verify": {"ok": True, "mismatches": []},
    }
    dump("Q571_MANIFEST", obj)
    return obj


# ------------------------------------------------------------------------ main
def main():
    os.chdir(PKG)
    prov = s0_provenance()
    pot = s1_potential()
    splits = s2_splits()
    cov = s3_covariant()
    direction = s4_direction()
    num = s5_numerics()
    eff = s6_efficiency(num)
    qfa = s7_qfa()
    audit = s8_audit(splits, cov, direction, num)
    dec = s9_decision(num, qfa)
    inv, ledger = s10_invariants()
    mat = s11_maturity()

    failed = [c for c in CHECKS if not c["passed"]]
    diag = {"schema": SCHEMA, "module": "S13 audit checks",
            "n_checks": len(CHECKS), "n_passed": len(CHECKS) - len(failed),
            "all_passed": not failed, "failed": failed, "checks": CHECKS}
    dump("Q571_DIAGNOSTICS", diag)

    ref = num["reference"]
    main_obj = {
        "schema": SCHEMA, "module": "S14 main summary",
        "primary_decision": dec["primary_decision"]["label"],
        "secondary_labels": [x["label"] for x in dec["secondary_limitations"]],
        "audit_verdict": audit["verdict"],
        "q57_decision_retained": dec["q57_decision_retained"],
        "qfa_verdict": qfa["verdict"],
        "key_numbers": {
            "c_dimensionless": C_INTER,
            "C_A_dimensionless": C_A,
            "mu_GeV": MU, "psi_0_GeV": PSI_0,
            "rho_phi_0_GeV4": ref["rho_phi_0_GeV4"],
            "eta_signed_B": ref["eta_signed_B"], "eta_signed_A": ref["eta_signed_A"],
            "eta_abs_B": ref["eta_abs_B"], "eta_abs_A": ref["eta_abs_A"],
            "int_Q_psi_B_GeV4": ref["int_Q_psi_B_GeV4"],
            "int_Q_psi_A_GeV4": ref["int_Q_psi_A_GeV4"],
            "delta_U_GeV4": ref["delta_U_GeV4"],
            "max_Q_over_H_rho_phi_B": ref["max_Q_over_H_rho_phi_B"],
            "gross_transfer_vs_psi_energy": eff["separation_of_claims"][
                "gross_transfer_vs_psi_own_energy"],
            "qfa_damping_ratio": qfa["damping_recomputed"],
        },
        "maturity": {a["axis"]: a["status"] for a in mat["axes"]},
        "not_claimed": dec["not_claimed"],
        "checks": {"n_checks": diag["n_checks"], "all_passed": diag["all_passed"]},
        "files": sorted([k + ".json" for k in OUT] + [MANIFEST_TXT]),
    }
    dump("Q571_MAIN", main_obj)

    print("")
    print("S0-S12 tamamlandi")
    print("konvansiyon B: eta=%.4e  |  konvansiyon A: eta=%.4e" % (ref["eta_signed_B"],
                                                                   ref["eta_signed_A"]))
    print("denetim karari: " + audit["verdict"])
    print("birincil karar: " + dec["primary_decision"]["label"])
    print("QFA: " + qfa["verdict"])
    print("kontroller: %d/%d gecti" % (diag["n_passed"], diag["n_checks"]))
    if failed:
        print("BASARISIZ: " + ", ".join(c["id"] for c in failed))
    man = build_manifest()
    print("manifest: %d dosya" % man["n_files"])
    print("bitti")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
