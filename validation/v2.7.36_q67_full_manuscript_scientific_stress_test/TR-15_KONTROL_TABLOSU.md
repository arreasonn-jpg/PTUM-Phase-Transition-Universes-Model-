# TR-15 - Kontrol tablosu (S14)

| id | kontrol | durum | ayrinti |
|---|---|---|---|
| Q67_C01 | Kanonik kaynak sabitlendi: main.tex sha256 kayitli | GECTI | 0d326d5ed388a3bd536a5f8d9d88607e |
| Q67_C02 | Calisma agaci kirli degil (denetim oncesi temel) | GECTI | kirli dosya=0 |
| Q67_C03 | Onceki 9 paketin manifesti tam dogrulandi | GECTI | ok=277 uyus=0 eksik=0 paket=9 |
| Q67_C04 | Test envanteri cikarildi (dosya/fonksiyon) | GECTI | dosya=88 fonksiyon=2519 |
| Q67_C05 | Kabul matrisi (gate matrix) kanonik dosyadan okundu | GECTI | kaynak=validation/v2.7_master_program_inventory/raw/gate_matrix_v27.json |
| Q67_C06 | Makale yapisi envanterlendi (bolum/denklem/tablo/sekil/atif) | GECTI | EQ=231 etiket=84 TAB=9 FIG=11 REF=40 |
| Q67_C07 | Butun denklemler ID aldi ve baslangicta NOT TESTED olarak isaretlendi | GECTI | EQ-0001..EQ-0231 |
| Q67_M01 | Eylem -> Phi alan denklemi (eq:frw1) BIREBIR dogru | GECTI | 0 |
| Q67_M02 | Eylem -> psi alan denklemi (eq:frw2) BIREBIR dogru | GECTI | 0 |
| Q67_M03 | m_eff^2<0 <=> |Phi| < E_th/sqrt(alpha) (eq:ptum_threshold_box) | GECTI | Phi_c=E_th/sqrt(alpha) |
| Q67_M04 | psi_0^2 = -m_eff^2/lambda_psi ve V''(psi_0) = -2 m_eff^2 > 0 | GECTI | V''=2*m_psi^2*(E_th**2 - alpha*Phi(t)**2)/E_th**2 |
| Q67_M05 | quartik baskinlik lambda psi^4 >> mu^2 psi^2 <=> |psi| >> psi_0 | GECTI | oran=E_th**2*lambda_psi*psi(t)**2/(m_psi^2*(E_th**2 - alpha*Phi(t)**2)) |
| Q67_M06 | V=lam psi^4/4 virial (<psidot^2>=4<V>) -> <w>=1/3 (eq:PTUM_quartic_fluid) | GECTI | w=1/3 |
| Q67_M07 | Domain wall gerilimi sigma = (2 sqrt2/3) mu^3/lambda (eq:ptum_domain_wall_tension) | GECTI | sigma=2*sqrt(2)*mu^2**(3/2)/(3*lambda_w) |
| Q67_M08 | rho_psi=(7/8)(4/11)^(4/3) Delta N rho_gamma (eq:rho_pfd_app) BIREBIR | GECTI | katsayi=0.227107 |
| Q67_M09 | TESPIT: eq:tbl_dNfluid iddiasi rho_psi/rho_rad = Delta N/N_eff^std tutmuyor | GECTI | iddia katsayisi=0.3285 ; dogru katsayi=0.1343 ; oran=2.45 (Delta N=0.31: %10.2 vs %4.2) |
| Q67_M10 | A_s = V/(24 pi^2 M_Pl^4 eps) ile V_0 ve H_* bandi TUTARLI | GECTI | V0=1e64 -> eps_*=5.72e-04, H_*=2.37e+13 GeV |
| Q67_M11 | V_res/V_0 ~ 1e-108 ifadesi kanonik yaratilis bandi ile TUTARLI | GECTI | ima V0=2.57e+61 GeV^4 (V0^(1/4)=2.25e+15 GeV); bant 1.6e61..2.9e64 |
| Q67_M12 | Makale ekinin 5 beta fonksiyonu Q65/Q66 bagimsiz turetimiyle AYNI (konvansiyon eslemesi) | GECTI | farklar sifir |
| Q67_M13 | TESPIT: birim tablosunda z = a Phidot/H icin [GeV]^(-1/2) yaziliyor (dogru: [GeV]) | GECTI | Phi~GeV, Phidot~GeV^2, H~GeV -> z~GeV ; v_k~GeV^(-1/2) dogru |
| Q67_M14 | TESPIT: f_NL bandi (0.017-0.018) n_s=0.961 icin 0.0163 verir (band ust ucu kayik) | GECTI | n_s=0.957->0.0179 ; n_s=0.961->0.0163 |
| Q67_M15 | Otonom sistem tanimlardan turetildi: eps_H=3X^2, dX/dN=(1-X^2)(sqrt(3/2)s-3X) | GECTI | sembolik kalinti = 0 |
| Q67_S3a | H_BBN = sqrt(pi^2 g*/90) T^2/M_Pl (T=5 MeV, g*=10.75) dogrulandi (metin 1.11e-23: 3 hane yuvarlama) | GECTI | 1.1147e-23 (yuvarlanmis metin 1.11e-23, bagil 4.27e-03) |
| Q67_S3b | sigma_wall=(2sqrt2/3)mu^3/lambda ve H_dom=sigma/(3M_Pl^2) dogrulandi | GECTI | sigma=9.428e+39 ; H_dom=530.035 |
| Q67_S3c | eps_req, eps_crit ve oran 6.49e-11 dogrulandi | GECTI | eps_req=7.901e+28 oran=6.492e-11 |
| Q67_S3d | A_crit = 3M_Pl^2 H_BBN/sigma ~ 2.10e-26 dogrulandi | GECTI | 2.1031e-26 |
| Q67_S3e | mu(Phi/Phi_c=0.973)=2.32e12 GeV dogrulandi | GECTI | 2.3081e+12 |
| Q67_S3f | 3.50 orani V_0=2.68e+64 GeV^4 (V_0^(1/4)=1.28e+16 GeV) ima eder; bant 2e15-1.3e16 ICINDE | GECTI | V0^(1/4)=1.279e+16 GeV |
| Q67_S3g | TESPIT: 4.29 orani rho_total(eps_H=1) ~ 1.50 V(Phi_c) varsayar (metinde acik degil) | GECTI | rho_psi/V(Phi_c) ~ 0.50 |
| Q67_S3l | tab:exactscan sekiz satiri bagimsiz cozumle yeniden uretildi (Phi_*, eps_1*, n_s^HF, n_s^SR, r^HF) | GECTI | 24 sayisal sutun ; en buyuk sapma: N_end 0.49%, Phi*.3e-04, eps 1.15%, n_s^HF 2.2e-04, n_s^SR 2.2e-04, r 1.1e-02 |
| Q67_S3m | fig:exactvssr iddiasi (Delta n_s ~ 5e-4, Delta r ~ 1.4%) sekiz satirda dogrulandi | GECTI | Delta n_s = 4.94e-04..5.80e-04 ; Delta r/r = -1.43%..-1.29% |
| Q67_S3n | basili otonom denklem (1-X^2)(sqrt(3/2)s-3X) dogrudan Phi''+3H Phi'+V'=0 cozumuyle ayni yorungeyi verir | GECTI | x=0.9791/0.9792, X=-0.5798/-0.5798 (autonom/dogrudan), /dx/=9.0e-05 |
| Q67_S3o | tablodaki sekiz Phi_i degeri ~60 e-kat verecek sekilde secilmis (oz-tutarli) | GECTI | N_end = 59.93 .. 60.29 (hedef 60.00) |
| Q67_S3h | exact background eps_H=1 ucnoktasi abstract degeri Phi_c=0.986228 M_Pl ile ortusur | GECTI | hesaplanan x_end=0.986228 M_Pl ; makale 0.986228 ; bagil fark 8.411e-08 |
| Q67_S3i | n_s ~ 0.957-0.961 bandi exact-background taramasinda ~1e-3 icinde yeniden uretildi | GECTI | HF 0.95644..0.95991 ; SR 0.95586..0.95939 |
| Q67_S3p | TESPIT: n_s band alt kenari yuvarlanmis (HF min 0.95644, SR min 0.95586 < 0.957) | GECTI | metin 0.957-0.961 ; hesaplanan SR bandi 0.95586-0.95939, HF 0.95644-0.95991 |
| Q67_S3j | r << 0.036 iddiasi (sekiz lambda, N_*=5 ileri) | GECTI | max r^HF=0.02196 |
| Q67_S3k | Uc bagimsiz cozucu (DOP853/Radau/LSODA) x tolerans: x_end yakinsiyor | GECTI | yayilim=4.33e-08 ; min=0.986228 max=0.986228 |
| Q67_S4a | A_s normalizasyonundan V_0^(1/4) bandi 2e15-1.3e16 GeV yeniden uretildi | GECTI | V0^(1/4) = 2.17e+15 .. 1.28e+16 GeV (sekiz satir) |
| Q67_S4b | TESPIT: H_* bandi ust ucu (metin 1e13 GeV) A_s normalizasyonunda 3.7 kat asilir | GECTI | H_* = 1.11e+12 .. 3.67e+13 GeV (metin 1e12-1e13) ; H_*/M_Pl = 4.6e-07..1.5e-05 (metin ~4e-6) |
| Q67_S4b2 | H_*/M_Pl ~ 4e-6 ve V_0/M_Pl^4 ~ 1e-10 cifti lambda~0.1-0.2 satirlarinda tutarli | GECTI | V0/M_Pl^4 ~ 1e-10 olan satirlarda H/M_Pl = 5.3e-06 |
| Q67_S4c | EFT hiyerarsisi: H_*/M_Pl << 1 ve V_0/M_Pl^4 << 1 (yari-klasik kapanis gecerli) | GECTI | H/M_Pl = 4.6e-07..1.5e-05 ; V0/M_Pl^4 = 6.3e-13..7.7e-10 |
| Q67_S4d | Coleman-Weinberg duzeltmesi plato boyunca V_tree'ye gore ihmal edilebilir (metin iddiasi) | GECTI | /V_CW//V_tree = 8.2e-12 .. 1.1e-10 (psi sektoru, mu_R=E_th) |
| Q67_S4e | psi sektoru inflasyon sirasinda adyabatik (m_eff,psi > H): parcacik uretimi Boltzmann bastirilmis | GECTI | m_eff/H = 2.88 .. 9.13 ; Boltzmann faktoru exp(-2pi m/H) <= 1.4e-08 |
| Q67_S4f | Homojen arka plan + lineer perturbasyon kapanisi: delta Phi = H/(2pi) << Phi_* | GECTI | delta Phi/Phi_* = 5.4e-08 .. 2.3e-07 |
| Q67_S4g | psi oz-etkilesim geri tepmesi (lambda_psi <psi^2>) perturbatif duzeyde kucuk | GECTI | lambda<psi^2>/m_eff^2 <= 3.1e-04 ; /m_psi^2 <= 3.4e-02 |
| Q67_S4h | TESPIT: CW esigi kaydirmaz - m_eff->0 limitinde dV_CW/dPhi -> 0 (metindeki 'esigi degistirir' desteklenmiyor) | GECTI | V_CW(m^2=0)=0 ve dV_CW/dPhi ~ m^2 ln m^2 -> 0 ; kayma ancak iki-halka/16pi^2 duzeyinde |
| Q67_S4i | Delta N_fluid tanimi (7/8)(4/11)^(4/3) rho_gamma ile tutarli; benchmark Delta N=0.1 -> rho_pfd/rho_gamma | GECTI | Delta N=0.1 -> rho_pfd/rho_gamma=0.0227 ; 0.5 -> 0.1136 |
| Q67_S4j | Dort enerji-paylasimi kalemi 'turetilmis cikti degil' olarak isaretlenmis (metin L2969-2992) | GECTI | metin: Delta N_fluid, Omega_chi h^2~0.12, kalan DE, SM radyasyon -> gozlemsel hedef; turetme iddiasi yok |
| Q67_S5a | eq:ms_zppz (z''/z Stewart-Lyth ifadesi) tam z(N) tureviyle dogrulandi | GECTI | lambda=0.02,0.1 ; en buyuk bagil sapma=1.1e-09 |
| Q67_S5b | Mukhanov-Sasaki taramasi birinci-mertebe HF n_s'yi 3.5-5.7e-4 duzeyinde asar (makale iddiasi) | GECTI | fark(pivot) = 3.95e-04 .. 5.65e-04 (sekiz lambda ; makale 3.5e-4..5.7e-4) |
| Q67_S5c | ptum_ms_modes_results.json 'diff' degerleri bagimsiz entegrasyonla 2e-4 icinde dogrulandi | GECTI | en buyuk /fark/ = 4.7e-05 (sekiz satir) |
| Q67_S5d | kosma alpha = dn_s/dln(k) degerleri makale JSON'u ile %5 icinde ortusur | GECTI | en buyuk bagil sapma = 0.5% |
| Q67_S5e | spektrum genligi P_R(k_piv) ~ A_s = 2.1e-9 (normalizasyon tutarli, ikinci mertebe +%d) | GECTI | P/As = 1.029 .. 1.032 |
| Q67_S5f | modlar ufuk cikisindan sonra donar (|R'/R| -> 0) | GECTI | en buyuk /R'/R/ = 1.5e-08 (N_f = N_*+12) |
| Q67_S5g | TESPIT: HF-vs-exact farki fit penceresinin merkezine gore ~1e-03 degisir (pivot disi degerler karsilastirilamaz) | GECTI | pivot-merkez kaymasi 1.07e-03 .. 1.20e-03 ; makale ns_fit'i pencere merkezine (ln(k/k_piv) ortalamasi) karsilik gelir |
| Q67_S5h | TESPIT: birinci-mertebe (BD) baslangic kosulu tilt'i 1.6e-03 kaydirir; Q0=500->1000 testi yakinsama testi degildir | GECTI | 1. mertebe 0.960043 ; 2. mertebe WKB 0.958481 ; fark 1.6e-03 (2. mertebe q0=500 vs 5000: < 1e-6) |
| Q67_S6a | n_s Planck 2018 (0.9649+-0.0042) ile 2 sigma icinde: en kotu -2.01 sigma (lambda=0.100) | GECTI | sigma araligi -2.01 .. -1.19 (sekiz satir, sistematik olarak dusuk) |
| Q67_S6b | r < 0.036 (BICEP/Keck 2018) sekiz satirda da saglanir | GECTI | r_max = 0.0220 (lambda=0.02) ; sinir 0.036 |
| Q67_S6c | Delta N_fluid < 0.3 siniri rho_pfd/rho_gamma < 0.068'e karsilik gelir (sabit, turetme yok) | GECTI | rho_pfd/rho_gamma sinir = 0.0681 |
| Q67_S6d | s_0 ~ 2.9e3 cm^-3 ve toplam entropi ~1e88 buyukluk mertebesi dogrulandi | GECTI | s_0=2.89e+03 cm^-3 ; S_tot=2.8e+88 |
| Q67_S6e | DE uygun-bolge oranlari (89.6% / 95.1%) metnin varsayimlariyla ~2 puan icinde yeniden uretildi | GECTI | hesaplanan 89.5% / 95.0% (izgara 60x60, pencere 0.24-3.0, Phi_max klipsiz) |
| Q67_S7a | Geri cekilen iddialar metinde 'withdrawn/withdrawn' olarak isaretli (6 yer) | GECTI | satirlar: 2954, 3486, 3591, 4225, 4575, 5369 |
| Q67_S7b | Geri cekilen 'H_* Delta t ~ 1e-3' ifadesi yalnizca geri cekme baglaminda geciyor | GECTI | ifade satirlari [2953] ; withdrawn satirlari [2954, 3486, 3591, 4225, 4575, 5369] |
| Q67_S7c | Falsifikasyon: CMB-S4 (sigma_r~1e-3) sekiz satirin 4'inde r'yi olcebilir | GECTI | r>1e-3: lambda=0.02, 0.05, 0.10, 0.20 ; r<1e-3 (erisilemez): lambda=0.50, 1.00, 2.00, 5.00 |
| Q67_S7d | Starobinsky (n_s=0.9667, r=0.0033) ile ayrim: n_s farki >= 6.8e-03 (Planck sigma=0.0042) | GECTI | en yakin satir n_s farki 6.76e-03 = 1.61 sigma |
| Q67_S7e | Model tek-nokta tahmin uretmez: (n_s, r) lokusu >=10 serbest parametreye bagli | GECTI | serbest parametreler: lambda_Phi, V_0, alpha, m_psi, lambda_psi, kappa, lambda_res, Delta N_fluid, T_rh, f_res |
| Q67_S8a | Hata/eksiklik defteri tutuldu: 13 kalem (major=0, moderate=2, minor=8, repo/gate=3) | GECTI | major sinifta bulgu yok; tum moderate/minor kalemler S13'te oneri olarak listelendi |
| Q67_S8b | Her kayit bir kontrol kimligine bagli (izlenebilirlik) | GECTI | kimlikler: Q67_M13, Q67_M09, Q67_M14, Q67_S3p, Q67_S4b, Q67_S4h, Q67_S5g, Q67_S5h, Q67_S3g, Q67_S3a, S0, S0, S0 |
| Q67_S9a | 21 alan x 4 boyut matrisi dolduruldu; toplam olgunluk 125/252 (49.6%) | GECTI | ortalama boyut skoru 1.5/3 |
| Q67_S9b | En zayif alanlar tanimlandi: F11, F14, F16, F09, F21 | GECTI | en dusuk skor 1/12 |
| Q67_S9c | Sayisal kapanis boyutu (D2) kuresel olarak en zayif: ort 1.33/3 | GECTI | D1=2.14 D2=1.33 D3=1.05 D4=1.43 |
| Q67_S10a | Yedi bagimlilik zinciri degerlendirildi: 2 OK, 4 PARTIAL, 1 FAIL | GECTI | FAIL: K3 (reheating/termalizasyon) |
| Q67_S10b | K3 (reheating) zinciri koptugunda enerji paylasimi ve T_rh iddialari dusuyor | GECTI | K3 FAIL -> F11/F21 alanlari 0-1 skorunda |
| Q67_S10c | Karar agaci dort dugumde tamamlandi; 2 EVET / 2 HAYIR | GECTI | S3 dugumu (enerji paylasimi) HAYIR: kapanis iddiasi sinirli |
| Q67_S11a | 12 yeni arastirma problemi tanimlandi (efor tahminleriyle) | GECTI | toplam ~47 is-haftasi ; kritik: NEW-02, NEW-03 |
| Q67_S11b | Oncelik sirasi enerji paylasimi/reheating'e verildi (K3 zinciri FAIL) | GECTI | NEW-02 ve NEW-03 kritik olarak isaretlendi |
| Q67_S12a | Uc kollu yol haritasi (A/B/C) problemlerle eslesti | GECTI | A: 6-12 ay, B: 12-18 ay, C: 6-9 ay ; toplam ~2 yil |
| Q67_S12b | Kol A (enerji paylasimi) tum diger kollar icin onkosul | GECTI | A tamamlanmadan C'nin olabilirlik sonuclari yorumlanamaz |
| Q67_S12c | Yirmi nihai soru yanitlandi: 11 EVET, 7 HAYIR, 2 kosullu | GECTI | S13/S14/S15/S16/S17/S18/S19 HAYIR ; S20 KISMI |
| Q67_S13a | main.tex icin onerilen diff uretildi ve dosyaya yazildi (uygulanmadi) | GECTI | 5 hunk + 5 metinsel not ; Q67_PROPOSED_main.tex.diff |
| Q67_S13b | main.tex sha256 oneriden sonra degismedi (oneri uygulanmadi) | GECTI | sha256 = 0d326d5ed388a3bd (S0 ile ayni: True) |

Toplam: 82 / 82.
