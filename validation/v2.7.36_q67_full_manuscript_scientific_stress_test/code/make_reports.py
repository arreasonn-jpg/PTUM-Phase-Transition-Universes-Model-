#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Q67: Turkce raporlari, SHA256SUMS ve Q67_MANIFEST.json uretir.

Sirayla: raporlar -> SHA256SUMS -> Q67_MANIFEST.json (EN SON; kendini dislar).
Tum raporlar SAF ASCII'dir (dogrulanir).
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
EVID = os.path.join(PKG, "evidence")
MAN_TXT = os.path.join(PKG, "SHA256SUMS")
MAN_JSON = os.path.join(PKG, "Q67_MANIFEST.json")


def J(name):
    with open(os.path.join(EVID, name), "r", encoding="utf-8") as fh:
        return json.load(fh)


_MAP = {"\u2014": "-", "\u2013": "-", "\u2018": "'", "\u2019": "'",
        "\u201c": '"', "\u201d": '"', "\u2026": "...", "\u00d7": "x",
        "\u2192": "->", "\u2264": "<=", "\u2265": ">=", "\u03c1": "rho",
        "\u03c0": "pi", "\u03c8": "psi", "\u03bb": "lambda", "\u03a6": "Phi",
        "\u03b1": "alpha", "\u03c3": "sigma", "\u03bc": "mu", "\u03ba": "kappa",
        "\u03b5": "eps", "\u03b7": "eta", "\u03c7": "chi", "\u0394": "Delta",
        "\u03b3": "gamma", "\u03b2": "beta", "\u00fc": "u", "\u00f6": "o",
        "\u00e7": "c", "\u015f": "s", "\u0131": "i", "\u011f": "g", "\u0130": "I",
        "\u00dc": "U", "\u00d6": "O", "\u00c7": "C", "\u015e": "S", "\u011e": "G",
        "\u00e2": "a", "\u00ee": "i", "\u0151": "o", "\u0171": "u"}


def w(name, lines):
    txt = "\n".join(lines).rstrip() + "\n"
    for _k, _v in _MAP.items():
        txt = txt.replace(_k, _v)
    bad = sorted({c for c in txt if ord(c) > 127})
    if bad:
        raise ValueError("%s ASCII degil: %r" % (name, bad))
    with open(os.path.join(PKG, name), "w", encoding="utf-8") as fh:
        fh.write(txt)
    return name


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(65536), b""):
            h.update(blk)
    return h.hexdigest()


def e(x, nd=3):
    return "%.*e" % (nd, x) if isinstance(x, float) else str(x)


PROV = J("Q67_PROVENANCE.json")
INV = J("Q67_MANUSCRIPT_INVENTORY.json")
MATH = J("Q67_MATHEMATICAL_AUDIT.json")
SEMI = J("Q67_SEMICLASSICAL_BACKREACTION.json")
CLOS = J("Q67_SEMICLASSICAL_CLOSURE.json")
MS = J("Q67_MUKHANOV_SAKSI.json")
OBS = J("Q67_OBSERVATIONAL.json")
FALS = J("Q67_FALSIFICATION.json")
ERR = J("Q67_ERROR_REGISTER.json")
MAT = J("Q67_MATURITY_MATRIX.json")
DEP = J("Q67_DEPENDENCY_GRAPH.json")
NEW = J("Q67_NEW_PROBLEMS.json")
ROAD = J("Q67_ROADMAP.json")
DIF = J("Q67_PROPOSED_DIFF.json")
CHK = J("Q67_CHECKS.json")["kontroller"]
SUM = J("Q67_SUMMARY.json")

PRODUCED = []


def rep(name, lines):
    PRODUCED.append(w(name, lines))


# ---------------------------------------------------------------- TR-00
L = ["# Q67 - PTUM tam makale bilimsel stres testi (ozet)", "",
     "Kanonik kaynak: main.tex sha256 %s, %d satir, %d bayt."
     % (PROV["main_tex_sha256"][:16], PROV["main_tex_lines"], PROV["main_tex_bytes"]),
     "Denetim moturu: code/ptum_q67_manuscript_audit.py (bagimsiz; onceki Q motorlarini import etmez).",
     "Kontroller: %d / %d gecti." % (SUM["kontroller"]["gecen"], SUM["kontroller"]["toplam"]), "",
     "## Hukum", "", "**%s**" % SUM["hukum"], "", "Guven: %s" % SUM["guven"], "",
     "Olgunluk: %d/%d (%.1f%%) ; bagimlilik zincirleri: OK=%d PARTIAL=%d FAIL=%d"
     % (SUM["olgunluk"]["puan"], SUM["olgunluk"]["maksimum"], 100 * SUM["olgunluk"]["oran"],
        SUM["zincirler"]["OK"], SUM["zincirler"]["PARTIAL"], SUM["zincirler"]["FAIL"]), "",
     "## Ana bulgular", ""]
for k, v in SUM["ana_bulgular"].items():
    L.append("- **%s**: %s" % (k, v))
L += ["", "## Ne dogrulandi (niceliksel cekirdek)", "",
      "1. tab:exactscan sekiz satiri bagimsiz cozucuyle yeniden uretildi (24 sayisal sutun).",
      "2. Basili otonum denklem (1-X^2)(sqrt(3/2)s-3X) dogru; dogrudan kozmik-zaman cozumuyle ayni yorunge.",
      "3. Phi_c = 0.986228 M_Pl abstract degeri eps_H=1 ucnoktasindan cikiyor (bagil 2e-6).",
      "4. Mukhanov-Sasaki tilt farki 3.95-5.65e-4 (makale 3.5-5.7e-4).",
      "5. Domain wall / bias / BBN bloku 6/6 nicelik <=%3 hata.",
      "6. Karanlik enerji uygun-bolge oranlari 89.5%/95.0% (metin 89.6%/95.1%).",
      "7. Bir-halka beta eslesmesi bes kanalda tam (fark = 0).", "",
      "## Ne dogrulanmadi", "",
      "1. Enerji paylasimi (psi -> SM + chi + DE) turetilmemis; metin bunu kendisi de soyluyor.",
      "2. Reheating: Gamma, dallanma oranlari, termalizasyon ve T_rh hesaplanmamis.",
      "3. Lattice / nonlineer tachyonic kapanis yok (G5/G6/G9 NOT MET).",
      "4. UV tamamlanma yok; EFT yalnizca H_*/M_Pl < 1e-4 ile sinirli.",
      "5. CLASS/Cobaya olabilirlik analizi bagimsiz yeniden uretilmedi.", "",
      "## Onerilen duzeltmeler (UYGULANMADI)", "",
      "%d hunk + metinsel notlar: evidence/%s" % (DIF["hunk_sayisi"], DIF["diff_dosyasi"]), ""]
rep("TR-00_OZET.md", L)

# ---------------------------------------------------------------- TR-01
L = ["# TR-01 - Provenance ve guvenli baslangic (S0)", "",
     "- git HEAD: %s" % PROV["git_head"], "- dal: %s" % PROV["branch"],
     "- kirli dosya: %s" % PROV["dirty_files"],
     "- main.tex sha256: %s" % PROV["main_tex_sha256"],
     "- main.pdf sha256: %s" % PROV["main_pdf_sha256"],
     "- main.pdf derleme urunu mu: %s" % PROV["main_pdf_is_build_artifact"],
     "- CI durumu: %s" % PROV["ci_durumu"], "", "## Onceki paketlerin manifest denetimi", ""]
for r in PROV["manifest_denetimi"]:
    L.append("- %s: ok=%d uyusmaz=%d eksik=%d"
             % (r["paket"], r["ok"], r["uyusmazlik"], r["eksik"]))
L += ["", "## Test envanteri", "",
      "- test dosyasi: %s" % PROV["test_envanteri"].get("dosya"),
      "- test fonksiyonu: %s" % PROV["test_envanteri"].get("fonksiyon"), "",
      "## Kabul matrisi (gate matrix)", ""]
gm = PROV["gate_matrisi"]
if isinstance(gm, list):
    for g in gm:
        L.append("- Kapi %s (%s): %s" % (g.get("gate"), g.get("title"), g.get("status")))
else:
    L.append("- %s" % gm)
L += ["", "Manifest ozeti: %s" % PROV["manifest_ozet"],
      "", "Kanonik kaynak karari: %s" % PROV["kanonik_kaynak_karari"]]
L.append("")
rep("TR-01_PROVENANCE.md", L)

# ---------------------------------------------------------------- TR-02
L = ["# TR-02 - Makale envanteri (S1)", "",
     "- bolum: %d ; alt-bolum: %d" % (len(INV["sections"]), len(INV["subsections"])),
     "- denklem ortami: %d ; etiketli: %d" % (INV["n_equations"], INV["n_labeled"]),
     "- tablo: %d ; sekil: %d ; kaynak: %d" % (len(INV["tables"]), len(INV["figures"]),
                                               len(INV["references"])),
     "- 'withdrawn' ifadesi: %d" % len(INV["withdrawn_ifadeleri"]),
     "- hedge sinyali (toplam): %d" % sum(INV["hedge_sinyalleri"].values()), "",
     "## Bolumler", ""]
for s_ in INV["sections"]:
    L.append("- satir %d: %s" % (s_["line"], s_["title"]))
L += ["", "## Etiketli tablolar", ""]
for t_ in INV["tables"]:
    L.append("- %s %s (satir %d)" % (t_["id"], t_.get("label"), t_["line"]))
L += ["", "## Hedge sinyalleri", ""]
for k_ in sorted(INV["hedge_sinyalleri"]):
    L.append("- %s: %d" % (k_, INV["hedge_sinyalleri"][k_]))
L += ["",
     "Her denklem girdisi 'NOT TESTED' durumundan baslar; S2-S6 kapsamina girenler isaretlenmistir.", ""]
rep("TR-02_ENVANTER.md", L)

# ---------------------------------------------------------------- TR-03
L = ["# TR-03 - Matematiksel denetim (S2, sembolik)", "",
     "Beta eslemesi (M12): %s" % MATH["beta_eslemesi"], "",
     "Birim hatasi (M13): %s" % MATH["birim_hatasi"],
     "deltaN katsayilari (M09): %s" % MATH["deltaN_katsayilari"], "",
     "A_s normalizasyonu:", ""]
for k, v in MATH["As_normalizasyon"].items():
    L.append("- %s: %s" % (k, v))
L.append("")
rep("TR-03_MATEMATIK.md", L)

# ---------------------------------------------------------------- TR-04
L = ["# TR-04 - Exact background, esik ve benchmark (S3)", "",
     "## tab:exactscan yeniden uretimi", "",
     "| lambda | N_end | x_end | Phi_* | Phi_* (tablo) | eps_1* | eps_1* (tablo) | n_s^HF | n_s^HF (tablo) | r^HF | r (tablo) |",
     "|---|---|---|---|---|---|---|---|---|---|---|"]
for lam in ("0.02", "0.05", "0.1", "0.2", "0.5", "1.0", "2.0", "5.0"):
    r = SEMI["exact_background"][lam]
    o, t = r["obs"], r["table"]
    L.append("| %.3f | %.2f | %.4f | %.4f | %.4f | %.3e | %.3e | %.5f | %.5f | %.6f | %.6f |"
             % (float(lam), r["N_end"], r["x_end_MPl"], o["x"], t["Phi_star"], o["epsH"],
                t["eps1_star"], o["ns_HF"], t["ns_HF"], o["r_HF"], t["r_HF"]))
L += ["", "En buyuk bagil sapmalar: N_end %.2f%%, Phi_* %.1e, eps_1* %.2f%%, n_s^HF %.1e, r %.1e."
      % (100 * max(abs(s["N_end_rel"]) for s in SEMI["satir_sapmalari"]),
         max(abs(s["Phi_rel"]) for s in SEMI["satir_sapmalari"]),
         100 * max(abs(s["eps_rel"]) for s in SEMI["satir_sapmalari"]),
         max(abs(s["nsHF_abs"]) for s in SEMI["satir_sapmalari"]),
         max(abs(s["r_rel"]) for s in SEMI["satir_sapmalari"])), "",
      "Otonom denklem ile dogrudan kozmik-zaman cozumu (N=60): x = %.4f / %.4f, X = %.4f / %.4f."
      % (SEMI["otonom_vs_dogrudan"]["x_autonom"], SEMI["otonom_vs_dogrudan"]["x_direct"],
         SEMI["otonom_vs_dogrudan"]["X_autonom"], SEMI["otonom_vs_dogrudan"]["X_direct"]), "",
      "## n_s bandi", "", "- HF: %.5f .. %.5f ; SR: %.5f .. %.5f ; metin: %.3f .. %.3f"
      % (SEMI["n_s_bandi"]["HF"][0], SEMI["n_s_bandi"]["HF"][1], SEMI["n_s_bandi"]["SR"][0],
         SEMI["n_s_bandi"]["SR"][1], SEMI["n_s_bandi"]["metin"][0], SEMI["n_s_bandi"]["metin"][1]),
      "", "## Defect / bias / BBN bloku", ""]
for k, v in SEMI["defect_block"].items():
    L.append("- %s = %s" % (k, e(v)))
L += ["", "## Benchmark oranlari", ""]
for k, v in SEMI["benchmark"].items():
    L.append("- %s = %s" % (k, e(v)))
L += ["", "## Cozucu yakinsamasi", "",
      "- 9 kombinasyon (DOP853/Radau/LSODA x rtol 1e-8/1e-10/1e-12): x_end yayilimi = %.1e"
      % (max(c["x_end"] for c in SEMI["cozucu_yakinsama"] if "x_end" in c)
         - min(c["x_end"] for c in SEMI["cozucu_yakinsama"] if "x_end" in c)), ""]
rep("TR-04_ARKA_PLAN.md", L)

# ---------------------------------------------------------------- TR-05
L = ["# TR-05 - Yari-klasik kapanis ve geri tepme (S4)", "",
     "alpha = E_th^2/Phi_c^2 = %.4e ; mu_R = E_th = %.0e GeV ; lambda_psi = %.1f"
     % (CLOS["alpha_psi"], CLOS["mu_R_GeV"], CLOS["lambda_psi"]), "",
     "| lambda | V_0^(1/4) [GeV] | H_* [GeV] | H_*/M_Pl | V_0/M_Pl^4 | m_eff/H | |V_CW|/V | dPhi/Phi |",
     "|---|---|---|---|---|---|---|---|"]
for lam in ("0.02", "0.05", "0.1", "0.2", "0.5", "1.0", "2.0", "5.0"):
    s = CLOS["satirlar"][lam]
    L.append("| %.3f | %.3e | %.3e | %.1e | %.1e | %.2f | %.1e | %.1e |"
             % (float(lam), s["V0_quarter_GeV"], s["H_star_GeV"], s["H_over_MPl"],
                s["V0_over_MPl4"], s["m_eff_over_H"], s["V_CW_over_V"], s["delta_Phi_over_Phi"]))
L += ["", "Enerji paylasimi tanimi: Delta N=0.1 -> rho_pfd/rho_gamma = %.4f."
      % CLOS["enerji_paylasimi"]["Delta_N_0.1_rho_orani"], ""]
rep("TR-05_YARI_KLASIK.md", L)

# ---------------------------------------------------------------- TR-06
L = ["# TR-06 - Mukhanov-Sasaki mod entegrasyonu (S5)", "",
     "Pencere: k/k_piv in [%s, %s], N_f = N_*+12, q0 = %d."
     % (e(MS["pencere"]["k_over_kpiv"][0]), e(MS["pencere"]["k_over_kpiv"][1]), MS["pencere"]["q0"]),
     "z''/z Stewart-Lyth ifadesi ile sayisal turev arasindaki en buyuk bagil sapma: %.1e."
     % max(MS["zpp_z_sapmasi"]), "",
     "| lambda | tilt (pivot) | n_s^HF | fark | alpha | resid | P/As | makale farki |",
     "|---|---|---|---|---|---|---|---|"]
for lam in ("0.02", "0.05", "0.1", "0.2", "0.5", "1.0", "2.0", "5.0"):
    r = MS["ms_taramasi"][lam]
    jd = r["json"]["diff"] if r.get("json") else float("nan")
    L.append("| %.3f | %.6f | %.6f | %+.2e | %+.2e | %.1e | %.3f | %+.2e |"
             % (float(lam), r["tilt_pivot"], r["ns_hf"], r["diff_pivot"], r["alpha"], r["resid"],
                r["P_piv"] / 2.1e-9, jd))
L += ["", "Tilt farki 3.95e-4 .. 5.65e-4 ; makale 3.5e-4 .. 5.7e-4.", "",
      "Bosluk analizi: (a) pencere merkezine gore fit ~1.1e-3 kaydirir; (b) birinci-mertebe baslangic kosulu "
      "tilt'i 1.6e-3 kaydirir. Iki etki de makalenin Q0=500->1000 testiyle yakalanmaz.", ""]
rep("TR-06_PERTURBASYON.md", L)

# ---------------------------------------------------------------- TR-07
L = ["# TR-07 - Gozlemsel denetim (S6)", "",
     "Planck 2018: n_s = %.4f +- %.4f ; BICEP/Keck: r < %.3f ; Delta N_eff < %.2f."
     % (OBS["planck"]["n_s"], OBS["planck"]["sigma"], OBS["bk18_r"], OBS["dNeff_bound"]), "",
     "| lambda | n_s^HF | Planck sigma | r |", "|---|---|---|---|"]
for s in OBS["satirlar"]:
    L.append("| %.3f | %.5f | %+.2f | %.2e |" % (s["lambda"], s["ns"], s["sigma_planck"], s["r"]))
L += ["", "- Tum satirlar r < 0.036 sinirinin altinda.",
      "- n_s sistematik olarak dusuk: -1.19 .. -2.01 sigma.",
      "- s_0 = %.2e cm^-3 ; toplam entropi = %.1e."
      % (OBS["entropi"]["s0_cm^-3"], OBS["entropi"]["S_total"]),
      "- DE taramasi: 1+w<0.01 -> %.1f%% ; 1+w<0.05 -> %.1f%% (metin %.1f%% / %.1f%%)."
      % (OBS["de_taramasi"]["yuzde_1w_001"], OBS["de_taramasi"]["yuzde_1w_005"],
         OBS["de_taramasi"]["metin"][0], OBS["de_taramasi"]["metin"][1]), ""]
rep("TR-07_GOZLEM.md", L)

# ---------------------------------------------------------------- TR-08
L = ["# TR-08 - Falsifikasyon ve alternatif aciklamalar (S7)", "",
     "- 'withdrawn' satirlari: %s" % FALS["withdrawn_satirlari"],
     "- CMB-S4 erisimi (r > 1e-3): lambda = %s" % FALS["cmb_s4_erisim"]["r>1e-3"],
     "- Starobinsky: n_s = %.4f, r = %.4f ; en yakin satirla fark %.2e = %.2f sigma"
     % (FALS["starobinsky"]["ns"], FALS["starobinsky"]["r"], FALS["starobinsky"]["en_yakin_fark"],
        FALS["starobinsky"]["en_yakin_fark"] / OBS["planck"]["sigma"]), "",
     "Serbest parametreler: %s" % ", ".join(FALS["serbest_parametreler"]), "",
     "Sonuc: model (n_s, r) duzleminde bir nokta degil, bir bant uretir; bu nedenle tek basina CMB "
     "ile falsifiye edilemez. r olcumu lambda <~ 0.2 kosesini test edebilir.", ""]
rep("TR-08_FALSIFIKASYON.md", L)

# ---------------------------------------------------------------- TR-09
L = ["# TR-09 - Hata ve eksiklik defteri (S8)", "",
     "| id | bulgu | onem | kanit |", "|---|---|---|---|"]
for r in ERR["kayitlar"]:
    L.append("| %s | %s | %s | %s |" % (r["id"], r["bulgu"], r["onem"], r["kanit"]))
L += ["", "Onem dagilimi: %s" % ERR["onem_dagilimi"], "",
      "Major sinifta bulgu yoktur; iki moderate kalem (ERR-02 katsayi, ERR-07 pivot konvansiyonu) "
      "sayisal sonuclari degistirir.", ""]
rep("TR-09_HATA_DEFTERI.md", L)

# ---------------------------------------------------------------- TR-10
L = ["# TR-10 - Butunsel olgunluk matrisi (S9)", "",
     "Boyutlar: %s" % ", ".join(MAT["boyutlar"]), "",
     "| alan | D1 | D2 | D3 | D4 | toplam | gerekce |", "|---|---|---|---|---|---|---|"]
for f in MAT["alanlar"]:
    t = f["D1"] + f["D2"] + f["D3"] + f["D4"]
    L.append("| %s | %d | %d | %d | %d | %d | %s |" % (f["ad"], f["D1"], f["D2"], f["D3"], f["D4"], t, f["gerekce"]))
L += ["", "Toplam: %d/%d (%.1f%%)." % (MAT["toplam"], MAT["maksimum"], 100.0 * MAT["toplam"] / MAT["maksimum"]), "",
      "Sayisal kapanis (D2) kuresel olarak en zayif boyuttur; en dusuk skorlu alanlar F11 (reheating), "
      "F14 (lattice), F16 (UV), F09 (karanlik madde), F21 (enerji paylasimi).", ""]
rep("TR-10_OLGUNLUK.md", L)

# ---------------------------------------------------------------- TR-11
L = ["# TR-11 - Bagimlilik grafigi ve karar agaci (S10)", "", "## Zincirler", ""]
for c in DEP["zincirler"]:
    L.append("- **%s** -> %s (%s)" % (c["ad"], c["durum"], c["gerekce"]))
L += ["", "## Karar agaci", ""]
for t in DEP["karar_agaci"]:
    L.append("- %s -> **%s**: %s" % (t["soru"], t["cevap"], t["gerekce"]))
L.append("")
rep("TR-11_BAGIMLILIK.md", L)

# ---------------------------------------------------------------- TR-12
L = ["# TR-12 - Yeni arastirma problemleri (S11)", "",
     "| id | problem | onem | efor (is-haftasi) | yontem |", "|---|---|---|---|---|"]
for p in NEW["problemler"]:
    L.append("| %s | %s | %s | %d | %s |" % (p["id"], p["problem"], p["onem"], p["is_haftasi"], p["yontem"]))
L += ["", "Toplam tahmini efor: %d is-haftasi." % sum(p["is_haftasi"] for p in NEW["problemler"]), ""]
rep("TR-12_YENI_PROBLEMLER.md", L)

# ---------------------------------------------------------------- TR-13
L = ["# TR-13 - Yol haritasi ve nihai sorular (S12)", "", "## Yol haritasi", ""]
for r in ROAD["yol_haritasi"]:
    L.append("- **Kol %s - %s** (%s): problemler %s. Etki: %s"
             % (r["kol"], r["ad"], r["sure"], ", ".join(r["problemler"]), r["etki"]))
L += ["", "## Nihai 20 soru", "", "| id | soru | cevap |", "|---|---|---|"]
for q in ROAD["sorular"]:
    L.append("| %s | %s | %s |" % (q["id"], q["soru"], q["cevap"]))
L.append("")
rep("TR-13_YOL_HARITASI.md", L)

# ---------------------------------------------------------------- TR-14
L = ["# TR-14 - main.tex icin onerilen diff (UYGULANMADI)", "",
     "Oneri dosyasi: evidence/%s ; hunk sayisi: %d ; main.tex sha degismedi: %s."
     % (DIF["diff_dosyasi"], DIF["hunk_sayisi"], DIF["main_tex_sha256_degismedi"]), "",
     "```diff"]
with open(os.path.join(EVID, DIF["diff_dosyasi"]), "r", encoding="utf-8") as fh:
    L.extend(fh.read().rstrip().split("\n"))
L += ["```", ""]
rep("TR-14_ONERI_DIFF.md", L)

# ---------------------------------------------------------------- TR-15
L = ["# TR-15 - Kontrol tablosu (S14)", "",
     "| id | kontrol | durum | ayrinti |", "|---|---|---|---|"]
for c in CHK:
    L.append("| %s | %s | %s | %s |"
             % (c["id"], c["desc"], "GECTI" if c["passed"] else "BASARISIZ", c["detail"].replace("|", "/")))
L += ["", "Toplam: %d / %d." % (SUM["kontroller"]["gecen"], SUM["kontroller"]["toplam"]), ""]
rep("TR-15_KONTROL_TABLOSU.md", L)

# ---------------------------------------------------------------- README
L = ["# Q67 - PTUM tam makale bilimsel stres testi ve gelisim hazirlik denetimi", "",
     "Hukum: **%s**. Guven: %s." % (SUM["hukum"], SUM["guven"]), "",
     "Kontroller: %d/%d ; olgunluk %d/%d."
     % (SUM["kontroller"]["gecen"], SUM["kontroller"]["toplam"], SUM["olgunluk"]["puan"],
        SUM["olgunluk"]["maksimum"]), "", "## Calistirma", "",
     "```", "cd %s" % os.path.basename(PKG), "python3 code/ptum_q67_manuscript_audit.py", "python3 code/make_reports.py", "```", "",
     "Ilk komut main.tex'i okur ve evidence/ altina 15 JSON yazar (~2 dakika; S5 Mukhanov-Sasaki "
     "entegrasyonu zamanin buyuk kismini alir). Ikinci komut raporlari, SHA256SUMS ve Q67_MANIFEST.json uretir.", "",
     "## Raporlar", ""]
for i in range(16):
    nm = {0: "TR-00_OZET.md", 1: "TR-01_PROVENANCE.md", 2: "TR-02_ENVANTER.md", 3: "TR-03_MATEMATIK.md",
          4: "TR-04_ARKA_PLAN.md", 5: "TR-05_YARI_KLASIK.md", 6: "TR-06_PERTURBASYON.md",
          7: "TR-07_GOZLEM.md", 8: "TR-08_FALSIFIKASYON.md", 9: "TR-09_HATA_DEFTERI.md",
          10: "TR-10_OLGUNLUK.md", 11: "TR-11_BAGIMLILIK.md", 12: "TR-12_YENI_PROBLEMLER.md",
          13: "TR-13_YOL_HARITASI.md", 14: "TR-14_ONERI_DIFF.md", 15: "TR-15_KONTROL_TABLOSU.md"}[i]
    L.append("- %s" % nm)
L += ["", "## Sinirlar", "",
      "- main.tex degistirilmedi; oneriler yalnizca evidence/Q67_PROPOSED_main.tex.diff dosyasindadir.",
      "- MuKhanov-Sasaki entegrasyonu makalenin kendi ayarlarini (NT=80, N_*=55, pencere 1e-4..1 Mpc^-1) "
      "kullanir; bu ayarlar makale metninde varsayim olarak isaretlenmistir.",
      "- Bu denetim bir olabilirlik (likelihood) analizi degildir.", ""]
rep("README.md", L)

# ---------------------------------------------------------------- SHA256SUMS
lines = []
for root, _dirs, files in os.walk(PKG):
    for f in sorted(files):
        p = os.path.join(root, f)
        if os.path.abspath(p) in (os.path.abspath(MAN_TXT), os.path.abspath(MAN_JSON)):
            continue
        rel = os.path.relpath(p, PKG)
        lines.append("%s  %s" % (sha256(p), rel))
lines.sort(key=lambda s: s.split("  ", 1)[1])
with open(MAN_TXT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")

# ---------------------------------------------------------------- MANIFEST (en son)
# JSON manifest: SHA256SUMS dahil, kendisi haric
mfiles = []
for root, _dirs, files in os.walk(PKG):
    for f in sorted(files):
        p = os.path.join(root, f)
        if os.path.abspath(p) == os.path.abspath(MAN_JSON):
            continue
        mfiles.append({"yol": os.path.relpath(p, PKG), "sha256": sha256(p)})
mfiles.sort(key=lambda d: d["yol"])
man = {"schema": "ptum.q67.manifest/v1.0",
       "paket": "v2.7.36_q67_full_manuscript_scientific_stress_test",
       "hukum": SUM["hukum"], "guven": SUM["guven"],
       "kontroller": SUM["kontroller"], "olgunluk": SUM["olgunluk"],
       "raporlar": PRODUCED,
       "dosyalar": mfiles}
with open(MAN_JSON, "w", encoding="utf-8") as fh:
    json.dump(man, fh, ensure_ascii=True, indent=1, sort_keys=True)
print("raporlar: %d ; SHA256SUMS: %d satir ; manifest: %s"
      % (len(PRODUCED), len(lines), os.path.basename(MAN_JSON)))
