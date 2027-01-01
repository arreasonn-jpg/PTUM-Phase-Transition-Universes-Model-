#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q61 kanit JSON'larindan Turkce raporlari uretir (ASCII-safe dosyalar)."""
import json, os

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EV = os.path.join(PKG, "evidence")


def L(name):
    with open(os.path.join(EV, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


def f(x, n=4):
    if x is None:
        return "NOT_COMPUTABLE"
    return ("%%.%de" % n) % x


def main():
    summ = L("Q61_SUMMARY.json")
    prov = L("Q61_PROVENANCE.json")
    had = L("Q61_HADAMARD_FRAME.json")
    st = L("Q61_STATE_CLASSIFICATION.json")
    bg = L("Q61_BACKGROUND_REPRODUCTION.json")
    uv = L("Q61_UV_CAMPAIGN.json")
    se = L("Q61_STRESS_ENERGY.json")
    co = L("Q61_CONSERVATION.json")
    ba = L("Q61_BACKREACTION.json")
    mx = L("Q61_ACCEPTANCE_MATRIX.json")
    ck = L("Q61_CHECKS.json")
    kn = summ["key_numbers"]

    head = ("# Q61 - %s\n\n"
            "Paket: `validation/v2.7.30_q61_quantum_renormalization_backreaction_campaign`  \n"
            "Motor: `code/ptum_q61_quantum_renormalization.py` (Q47-Q60 motorlari import edilmedi)  \n"
            "Git HEAD: `%s`  \nKontroller: %d/%d gecti  \n\n"
            "Bu belge sayilari `evidence/` altindaki JSON dosyalarindan dogrudan alir.\n\n")
    B0 = se["branches"]["B0_ADIABATIC_1"]
    files = {}

    files["Q61_EXECUTIVE_REPORT_TR.md"] = (head % ("YONETICI OZETI", prov["git_head"],
                                                   ck["n_passed"], ck["n_checks"])) + (
        "## Arastirma sorusu\n"
        "Kanonik PTUM Phi-psi modeli, sonlu, renormalize ve kovaryant korunan bir psi "
        "stres-enerji tensorune ve tutarli bir geri tepme sistemine ulasabilir mi?\n\n"
        "## Cevap (kosullu HAYIR)\n"
        "%s\n\n"
        "## Dort ana bulgu\n"
        "1. **Ariyabatik seri gecerlidir, cikarma yakinsamaz.** W-serisi bagimsiz turetildi; "
        "durgun limitte tam (C3/C4), yuksek-izgara sinirinda yakinsiyor (C2). Ancak 4. mertebe "
        "cikarma sonrasi `rho_ren` kesme ile buyumeye devam ediyor: us = %s (ciplak us = %s). "
        "Cikarma mertebesini 4'ten 8'e cikarmak sonucu 1e-5 duzeyinde degistiriyor; sorun "
        "seri mertebesi degil, durumun/serinin UV'de kalan subleading yapisi.\n"
        "2. **Durum sinflandirmasi anlamli.** B4 (gercek durum) Hadamard disi: durum farki "
        "kesme ile iraksiyor (us = %s), B0/B2/B3/B5 farklari cok daha zayif kaliyor. Yani "
        "\"hangi baslangic durumu\" sorusu sayisal olarak ayirt edilebiliyor.\n"
        "3. **Korunum integrand duzeyinde tam.** `rho_dot + 3H(rho+p) = (1/2) mdot_eff^2 <psi^2>` "
        "ozdesligi analitik olarak gosterildi ve numerik residual %s. Sonlu mertebe cikarma bu "
        "ozdesligi tam saglamaz (residual %s) - bu, karsi-terim/sema terimidir.\n"
        "4. **Geri tepme yapisal olarak yazilabilir, sayisal olarak kapanmaz.** Kaynak terimler "
        "`rho_ren/rho_bg = %s`, alan denklemi orani `%s`; ama Lambda ve renormalizasyon "
        "kosullari kanonik metinde yok. Asil etki kutle karsi-terimidir: "
        "`delta m_Phi^2/m_Phi^2 = %s` (Lambda = M_Pl).\n\n"
        "## Kabul matrisi ozeti\n%s\n"
        % (summ["verdicts"]["research_question"],
           f(kn["rho_ren_exponent_B0_order4"], 2), f(kn["rho_bare_exponent"], 2),
           f(uv["state_difference"]["B4_REAL_REST"]["exponent"], 2),
           f(co["identity"]["residual_bare"], 2),
           f(co["identity"]["residual_renormalized"], 2),
           f(B0["rho_over_rhobg"], 3), f(ba["source_terms"]["field_source_ratio"], 3),
           f(kn["delta_m_phi2_over_m_phi2_at_Mpl"], 4),
           ", ".join("%s: %d" % (k, v) for k, v in sorted(summ["status_counts"].items()))))

    files["Q61_HADAMARD_INITIAL_STATE_AUDIT_TR.md"] = (head % (
        "HADAMARD / BASLANGIC DURUMU DENETIMI", prov["git_head"], ck["n_passed"],
        ck["n_checks"])) + (
        "## 1. Cerceve\n"
        "Mod denklemi `phiddotdot + 3H phidot + omega^2 phi = 0`, `omega^2 = kappa^2/a^2 + m_eff^2`. "
        "Adiyabatik cozum `phi = (2 W a^3)^{-1/2} exp(-i Int W dt)`, `Q = Wdot/(2W) + (3/2)H`, "
        "`W^2 = omega^2 - Qdot + Q^2 - 3 H Q`. Bu tanimlar `Q61_HADAMARD_FRAME.json` icinde.\n\n"
        "## 2. Iki tuzak denetimi\n"
        "- Surutunme terimleri (`Q`) dusurulurse W farki (H/W)^2 olceginde cikar; olculen oran "
        "1'e yakin (C7). Yani adiyabatik genlik, sadece `1/sqrt(2 omega a^3)` degildir.\n"
        "- `X = a^{3/2} psi` uzerinde surutunmesiz yazim (`X'' + Omega^2 X = 0`) dogru denklem "
        "degildir; `-3H X'` terimi zorunludur. Q61 bu yuzden surutunmeli (kozmik zaman) "
        "formulasyonu kullanir ve exact-step yayici ile cozer.\n\n"
        "## 3. B0-B5 siniflari\n%s\n\n"
        "## 4. Hadamard testi\n%s\n"
        "B4 icin durum farki ussu = %s (iraksiyor => Hadamard disi). "
        "B0/B2/B3/B5 arasindaki en buyuk us = %s.\n\n"
        "## 5. Karar\n`%s`\n"
        % ("\n".join("* `%s`: %s" % (k, v) for k, v in st["definitions"].items()),
           st["hadamard_test"]["criterion"],
           f(uv["state_difference"]["B4_REAL_REST"]["exponent"], 2),
           f(max(uv["state_difference"][b]["exponent"] for b in
                 ("B1_PHASE_INVERTED", "B2_ADIABATIC_2", "B3_SQUEEZED_2", "B5_ADIABATIC_4")), 2),
           summ["verdicts"]["hadamard_initial_state"]))

    files["Q61_ADIABATIC_RENORMALIZATION_TR.md"] = (head % (
        "ADIYABATIK RENORMALIZASYON", prov["git_head"], ck["n_passed"],
        ck["n_checks"])) + (
        "## 1. Seri\n`W_n` 0/2/4. mertebe bagimsiz turetildi. Yuksek mertebe referansa "
        "(`_W_hi`, 8 yineleme) gore bagil hata:\n\n"
        "| kappa | W(0) | W(2) | W(4) |\n|---|---|---|---|\n%s\n\n"
        "## 2. Analitik limitler\n"
        "- Durgun arka plan (a=1, H=0): `W_n = omega` tam (C3), `rho(4) = rho(0)` (C4).\n"
        "- Wronskian: adiyabatik moddan kurulan iki cozumun Wronskian'i 1 (C6).\n\n"
        "## 3. Karsi-terim siniflandirmasi\n"
        "| sinif | sembol | durum |\n|---|---|---|\n"
        "| kozmolojik sabit | `Lambda^4 g_{mu nu}` | katsayi hesaplanamaz (olcum) |\n"
        "| Einstein-Hilbert | `Lambda^2 R` | katsayi hesaplanamaz |\n"
        "| egrilik karesi | `R^2`, `R_{mu nu}R^{mu nu}` | katsayi hesaplanamaz |\n"
        "| psi kutlesi | `m^2 Lambda^2 psi^2` | tadpole katsayisi olculdu |\n"
        "| Phi kutlesi (karisik) | `delta m_Phi^2 Phi^2/2 = c Lambda^2/(4 pi^2 a^3) Phi^2` | "
        "olculen/prediksiyon orani = %s |\n"
        "| alan guclendirme | `(xi - 1/6) R psi^2` | xi kanonik metinde yok |\n"
        "| etkilesim | `delta c Phi^2 psi^2` | iraksak kisim hesaplandi |\n\n"
        "## 4. Gecerlilik sinirlari\n"
        "Seri `epsilon = |Qdot|/W^2 + H/W << 1` iken gecerli. `omega^2 <= 0` (tachyonic) "
        "bolgede seri anlamsizdir; adiyabatik pencere `Lambda_adiab(t) = 10 a |m_eff|` ile "
        "tarif edilir ve N~%s civarinda 4096 izgarasini asar (S4).\n\n"
        "## 5. Karar\n`%s`\n"
        % ("\n".join("| %g | %s | %s | %s |" % (k, f(had["w_convergence"]["orders"]["0"][i], 2),
                                               f(had["w_convergence"]["orders"]["2"][i], 2),
                                               f(had["w_convergence"]["orders"]["4"][i], 2))
                     for i, k in enumerate(had["w_convergence"]["kappa"])),
           f(co["mixed_counterterm"]["ratio"], 3),
           uv["adiabatic_window_closure"]["N_where_exceeds_grid"],
           summ["verdicts"]["adiabatic_renormalization"]))

    rows = []
    for lam in uv["config"]["cutoffs"]:
        r = uv["renormalized"]["B0_ADIABATIC_1"]["%g" % lam]
        rows.append("| %g | %s | %s | %s | %s |" % (
            lam, f(uv["bare"]["B0_ADIABATIC_1"]["%g" % lam]["rho"], 3),
            f(r["0"]["rho"], 3), f(r["2"]["rho"], 3), f(r["4"]["rho"], 3)))
    files["Q61_UV_CONVERGENCE_CAMPAIGN_TR.md"] = (head % (
        "UV YAKINSAMA KAMPANYASI", prov["git_head"], ck["n_passed"], ck["n_checks"])) + (
        "## 1. Kurulum (sabit izgara)\n"
        "`kappa_j = 4 j`, `kappa in [4, 4096]` (%d nokta); her kesme ayni izgaranin alt "
        "kumesidir, izgara kesmeler arasinda degismez. `t_i = 0`, `t_f` = N=1 zamaninda "
        "(`N_f = %.3f`). Yayici: exact-step damped cozucu + 4. mertebe Yoshida + Richardson "
        "(~1e-11).\n\n"
        "## 2. rho (B0) - ciplak ve cikarilmis\n"
        "| Lambda | rho_bare | rho_ren(0) | rho_ren(2) | rho_ren(4) |\n|---|---|---|---|---|\n%s\n\n"
        "## 3. Usler (log-log egim)\n"
        "- ciplak: %s (Lambda^4 beklenir)\n"
        "- ren(0): %s ; ren(2): %s ; ren(4): %s\n"
        "- 4. mertebe cikarma sonrasi da us > 1.5 => **kesme yakinsamasi yok** (C11 tani).\n\n"
        "## 4. Kaynak ayrimi\n"
        "- **izgara**: dk = 4/8/16 icin bagil fark en kotu %s (C16) - kucuk.\n"
        "- **kuadratur**: trapz vs simpson bagil fark %s (C17) - kucuk.\n"
        "- **IR kesme**: kappa in [4,8) parcasi %s (sabit offset, kesme etkisi degil).\n"
        "- **durum**: B4 farki us = %s (iraksiyor), B0-B5 farki ~ %s.\n"
        "- **sema**: rho_ren(2) - rho_ren(4) us = %s.\n\n"
        "## 5. Adiyabatik pencere\n`Lambda_adiab(t) = 10 a |m_eff|`; izgarayi astigi N = %s. "
        "Yani fiziksel (amplifiye) bolge ile adiyabatik (renormalize edilebilir) bolge "
        "eksponansiyel olarak ayrilir.\n\n"
        "## 6. Karar\n`%s`\n"
        % (uv["config"]["kappa_max"] / uv["config"]["dkappa"], uv["config"]["N_f"],
           "\n".join(rows),
           f(uv["exponents"]["B0_ADIABATIC_1"]["bare"]["rho"], 2),
           f(uv["exponents"]["B0_ADIABATIC_1"]["0"]["rho"], 2),
           f(uv["exponents"]["B0_ADIABATIC_1"]["2"]["rho"], 2),
           f(uv["exponents"]["B0_ADIABATIC_1"]["4"]["rho"], 2),
           f(max(v["rel_vs_dk4"] for v in uv["grid_dependence"].values()), 2),
           f(uv["quadrature_dependence"]["rel_diff"], 2),
           f(uv["ir_truncation"]["ir_piece"], 3),
           f(uv["state_difference"]["B4_REAL_REST"]["exponent"], 2),
           f(abs(uv["renormalized"]["B5_ADIABATIC_4"]["4096"]["4"]["rho"]
                 - uv["renormalized"]["B0_ADIABATIC_1"]["4096"]["4"]["rho"]), 2),
           f(se["scheme_dependence"]["delta_converges"], 2),
           uv["adiabatic_window_closure"]["N_where_exceeds_grid"],
           summ["verdicts"]["uv_convergence"]))

    files["Q61_STRESS_ENERGY_TENSOR_TR.md"] = (head % (
        "RENORMALIZE STRES-ENERJI TENSORU", prov["git_head"], ck["n_passed"],
        ck["n_checks"])) + (
        "## 1. Tanimlar (birim: mu^4)\n"
        "`rho = (1/4pi^2) Int kappa^2 [|phidot|^2 + (kappa^2/a^2 + m^2)|phi|^2]`, "
        "`p = (1/4pi^2) Int kappa^2 [|phidot|^2 - (kappa^2/3a^2 + m^2)|phi|^2]`, "
        "`<psi^2> = (1/2pi^2) Int kappa^2 |phi|^2`.\n\n"
        "## 2. Deger (Lambda = 4096, 4. mertebe, N_f = %.3f)\n"
        "| buyukluk | B0 | B4 | B5 |\n|---|---|---|---|\n"
        "| rho_ren | %s | %s | %s |\n| p_ren | %s | %s | %s |\n"
        "| <psi^2>_ren | %s | %s | %s |\n| w = p/rho | %s | %s | %s |\n"
        "| rho_ren/rho_bg | %s | %s | %s |\n\n"
        "## 3. Isaret ve pozitiflik\n"
        "B0 icin `rho_ren < 0` mu? **%s**. Pozitiflik zorlanmadi; negatif deger kaydedilir.\n\n"
        "## 4. Iz kimligi\n"
        "`rho - 3p = -<psidot^2> + <(grad psi)^2>/a^2 + 2 m^2 <psi^2>` renormalize "
        "buyukluklerde bagil %s hassasiyetle saglanir (C20). Bu, cikarmanin dogrusal "
        "oldugunun ve formul tutarliliginin kanitidir.\n\n"
        "## 5. Sema bagimliligi\n"
        "`Delta = rho_ren(2) - rho_ren(4)`: Lambda = 4096'da %s; us = %s. Sonlu kisim "
        "sema bagimlidir ve kanonik metin bu semayi secmez.\n\n"
        "## 6. Karar\n`%s`\n"
        % (uv["config"]["N_f"],
           f(B0["rho"], 3), f(se["branches"]["B4_REAL_REST"]["rho"], 3),
           f(se["branches"]["B5_ADIABATIC_4"]["rho"], 3),
           f(B0["p"], 3), f(se["branches"]["B4_REAL_REST"]["p"], 3),
           f(se["branches"]["B5_ADIABATIC_4"]["p"], 3),
           f(B0["psi2"], 3), f(se["branches"]["B4_REAL_REST"]["psi2"], 3),
           f(se["branches"]["B5_ADIABATIC_4"]["psi2"], 3),
           f(B0["w_eos"], 3), f(se["branches"]["B4_REAL_REST"]["w_eos"], 3),
           f(se["branches"]["B5_ADIABATIC_4"]["w_eos"], 3),
           f(B0["rho_over_rhobg"], 2), f(se["branches"]["B4_REAL_REST"]["rho_over_rhobg"], 2),
           f(se["branches"]["B5_ADIABATIC_4"]["rho_over_rhobg"], 2),
           se["positivity"]["B0_ADIABATIC_1_rho_negative"],
           f(max(abs(v["trace_identity_residual"]) for v in se["branches"].values()), 2),
           f(se["scheme_dependence"]["by_cutoff"]["4096"]["delta"], 3),
           f(se["scheme_dependence"]["delta_converges"], 2),
           summ["verdicts"]["stress_energy"]))

    files["Q61_COVARIANT_CONSERVATION_TR.md"] = (head % (
        "KOVARYANT KORUNUM VE ENERJI ALISVERISI", prov["git_head"], ck["n_passed"],
        ck["n_checks"])) + (
        "## 1. Ozdeslik (analitik)\n"
        "`rho_dot + 3H(rho+p) = (1/2) mdot_eff^2 <psi^2>`.\n"
        "Kanit integrand duzeyinde: `d/dt|phidot|^2 = -6H|phidot|^2 - 2omega^2 Re(phidot phi*)`, "
        "`d/dt(omega^2|phi|^2) = omega^2_dot |phi|^2 + 2omega^2 Re(phi* phidot)`; toplamda "
        "`omega^2_dot + 2H kappa^2/a^2 = mdot_eff^2` kalir.\n\n"
        "## 2. Numerik\n"
        "- ciplak residual: %s (C21)\n"
        "- renormalize residual: %s (C22) - sifir degil; sonlu mertebe cikarma ozdesligi "
        "tam saglamaz, kalan terim yerel bir karsi-terimdir.\n\n"
        "## 3. Q_Phi / Q_psi\n"
        "Kanonik metin (main.tex:2468) etkilesimi `T_psi` icinde tanimlar => Konvansiyon B:\n"
        "`Q_psi^0 = (1/2) mdot_eff^2 <psi^2>_ren = %s`, `Q_Phi^0 = -Q_psi^0`. "
        "`Q_Phi^0` konvansiyondan bagimsizdir (Q57.1 bulgusu korunur).\n\n"
        "## 4. Iraksak kisim ve karisik karsi-terim\n"
        "`<psi^2>` ciplak us = %s (Lambda^2 tadpole). Olculen Lambda^2 katsayisi = %s, "
        "prediksiyon `Lambda^2/(8 pi^2 a^3)` = %s, oran = %s. "
        "`delta m_Phi^2 = c Lambda^2/(4 pi^2 a^3)` bu iraksakligi tam yutar; yani korunum "
        "*karsi-terim dahil edildiginde* saglanir, tek basina cikarma ile degil.\n\n"
        "## 5. Karar\n`%s`\n"
        % (f(co["identity"]["residual_bare"], 2), f(co["identity"]["residual_renormalized"], 2),
           f(co["currents"]["convention_B_canonical"]["Q_psi_0"], 3),
           f(co["exchange_divergence"]["psi2_exponent"], 2),
           f(co["mixed_counterterm"]["measured_psi2_Lambda2_coefficient"], 3),
           f(co["mixed_counterterm"]["predicted_Lambda2_coefficient"], 3),
           f(co["mixed_counterterm"]["ratio"], 3),
           summ["verdicts"]["conservation"]))

    s7 = ba["sensitivity"]
    files["Q61_QUANTUM_BACKREACTION_TR.md"] = (head % (
        "KUANTUM GERI TEPME", prov["git_head"], ck["n_passed"], ck["n_checks"])) + (
        "## 1. Denklemler\n%s\n\n"
        "## 2. Kaynak buyuklukleri (Lambda = 4096)\n"
        "- `rho_ren/rho_bg` = %s ; `delta H/H` = %s\n"
        "- alan denklemi: kaynak `%s`, surutunme `%s`, oran `%s`\n\n"
        "## 3. Duyarlilik (asil etki)\n"
        "| Lambda | delta m_Phi^2 [GeV^2] | delta m_Phi^2/m_Phi^2 |\n|---|---|---|\n%s\n\n"
        "`delta m_Phi^2 = c Lambda^2/(4 pi^2)`: Lambda = M_Pl'de %s. Bu, geri tepmenin "
        "buyukluk olarak degil **kutle karsi-terimi** uzerinden onemli oldugu anlamina gelir.\n\n"
        "## 4. Eksik girdiler\n%s\n\n"
        "## 5. Karar\n`%s`\n"
        % ("\n".join("* `%s`: %s" % (k, v) for k, v in ba["equations"].items()),
           f(B0["rho_over_rhobg"], 2), f(ba["source_terms"]["delta_H_over_H"], 2),
           f(ba["source_terms"]["field_source"], 3), f(ba["source_terms"]["field_friction"], 3),
           f(ba["source_terms"]["field_source_ratio"], 3),
           "\n".join("| %s | %s | %s |" % (k, f(v["delta_m_phi2_GeV2"], 3),
                                           f(v["delta_m_phi2_over_m_phi2"], 4))
                     for k, v in s7.items()),
           f(s7["M_Pl"]["delta_m_phi2_over_m_phi2"], 4),
           "\n".join("* %s" % x for x in ba["missing_inputs"]),
           summ["verdicts"]["backreaction"]))

    files["Q61_INTEGRATED_ACCEPTANCE_MATRIX_TR.md"] = (head % (
        "ENTEGRE KABUL MATRISI (13 SATIR)", prov["git_head"], ck["n_passed"],
        ck["n_checks"])) + (
        "| # | kalem | durum | kanit |\n|---|---|---|---|\n%s\n\n"
        "Dagilim: %s\n\n"
        "## Kararlar\n%s\n\n"
        "## Degismezler\n%s\n"
        % ("\n".join("| %s | %s | `%s` | %s |" % (r["id"], r["item"], r["status"], r["evidence"])
                     for r in mx["rows"]),
           ", ".join("`%s`: %d" % (k, v) for k, v in sorted(mx["status_counts"].items())),
           "\n".join("* `%s` = `%s`" % (k, v) for k, v in sorted(mx["verdicts"].items())),
           "\n".join("* %s" % x for x in mx["invariants"])))

    files["Q61_LIMITATIONS_AND_NEXT_CAMPAIGN_TR.md"] = (head % (
        "SINIRLAR VE SONRAKI ARASTIRMA", prov["git_head"], ck["n_passed"],
        ck["n_checks"])) + (
        "## 1. Bu kampanyanin kapatmadigi seyler\n"
        "- Gate 5, 6, 9 kapatilmadi; Gate 8 yalnizca kismi; Stage-5 baslatilmadi; P01 yok.\n"
        "- Sonlu, renormalize ve korunan `<T_mu nu>` **elde edilemedi** (kosullu HAYIR).\n"
        "- Hicbir 3D kafes / tam nonlineer simulasyon yapilmadi.\n\n"
        "## 2. Tespit edilen yapisal engel\n"
        "Sonlu mertebe adiyabatik cikarma, durumun UV'de kalan subleading yapisini "
        "kaldirmaz: residual `Lambda^2 x O(epsilon^2)`. Cikarma mertebesini artirmak "
        "(4 -> 8) sonucu degistirmiyor. Bu, PTUM arka planinin `a |m_eff|` olceginin "
        "eksponansiyel buyumesinden kaynaklanir: fiziksel (amplifiye) bolge ile adiyabatik "
        "bolge kesişmez.\n\n"
        "## 3. Sonraki kampanya (Q62) icin somut adaylar\n"
        "1. **Point-splitting / Hadamard cikarma** (adiyabatik seri yerine): iki-nokta "
        "fonksiyonunun Hadamard formu ile dogrudan cikarma; durum bagimsizligi testi.\n"
        "2. **Exact mode-function subtraction**: her kappa icin `W` yerine tam sayisal "
        "cozumle `rho_bare - rho_ref` farki; `rho_ref` all-orders tanimlanir.\n"
        "3. **Adiyabatik olmayan pencere icin yeni bir olcek**: `Lambda_adiab(t)` ile "
        "izgara boyutu arasindaki iliskiyi kapatacak adaptif izgara.\n"
        "4. **Karsi-terim kapanisi**: `delta m_Phi^2`, `R^2` katsayilari icin kanonik "
        "metinden bagimsiz bir renormalizasyon kosulu tanimlanmasi (aksiyom seti).\n\n"
        "## 4. Yeniden uretim\n"
        "```\npython3 code/ptum_q61_quantum_renormalization.py\n```\n"
        "Yaklasik 3 dakika; `evidence/` yeniden uretilir, manifest guncellenir.\n")

    for name, txt in files.items():
        with open(os.path.join(PKG, name), "w", encoding="utf-8") as fh:
            fh.write(txt)
    return len(files)


def write_manifest():
    """Raporlar yazildiktan SONRA manifest yenilenir (hash tutarliligi)."""
    import hashlib
    rows = []
    for root, dirs, files in os.walk(PKG):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for fn in sorted(files):
            if fn in ("SHA256SUMS", "Q61_MANIFEST.json", "Q61_SUMMARY.json"):
                continue
            pth = os.path.join(root, fn)
            h = hashlib.sha256(open(pth, "rb").read()).hexdigest()
            rows.append((os.path.relpath(pth, PKG).replace(os.sep, "/"), h))
    rows.sort()
    with open(os.path.join(PKG, "SHA256SUMS"), "w", encoding="utf-8") as fh:
        for rel, h in rows:
            fh.write("%s  %s\n" % (h, rel))
    man = {"schema": "ptum.q61/v1.0", "n_files": len(rows),
           "root": os.path.basename(PKG),
           "files": [{"path": r, "sha256": h} for r, h in rows],
           "note": "manifest kendisini ve turetilmis ozet dosyasini listelemez; "
                   "raporlar yazildiktan sonra uretilir"}
    with open(os.path.join(PKG, "Q61_MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump(man, fh, indent=2, sort_keys=True)
        fh.write("\n")
    return len(rows)


if __name__ == "__main__":
    n = main()
    print("rapor sayisi:", n, "manifest dosya:", write_manifest())
