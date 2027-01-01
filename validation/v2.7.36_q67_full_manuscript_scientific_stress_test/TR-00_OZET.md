# Q67 - PTUM tam makale bilimsel stres testi (ozet)

Kanonik kaynak: main.tex sha256 0d326d5ed388a3bd, 6319 satir, 288597 bayt.
Denetim moturu: code/ptum_q67_manuscript_audit.py (bagimsiz; onceki Q motorlarini import etmez).
Kontroller: 82 / 82 gecti.

## Hukum

**KISMI DOGRULAMA**

Guven: YUKSEK (niceliksel cekirdek) / ORTA (makale duzeyi iddia)

Olgunluk: 125/252 (49.6%) ; bagimlilik zincirleri: OK=2 PARTIAL=4 FAIL=1

## Ana bulgular

- **CW_geri_tepme**: |V_CW|/V <= 1.1e-10
- **DE_taramasi**: 89.5%/95.0% (metin 89.6%/95.1%)
- **MS_tilt**: 3.95-5.65e-4 (makale 3.5-5.7e-4)
- **acik_kalan**: reheating/termalizasyon, lattice, UV tamamlanma, CLASS olabilirlik
- **beta_eslesmesi**: 5 kanal, fark=0
- **defect_block**: 6/6 nicelik <=3%
- **otonum_denklem**: basili (1-X^2)(sqrt(3/2)s-3X) dogru; dogrudan kozmik-zaman cozumuyle |dx|=1e-4
- **planck_ns**: -1.19..-2.01 sigma (sistematik dusuk)
- **tab_exactscan_8_satir**: 24 sayisal sutun yeniden uretildi (N_end<=0.5%, Phi*<=3e-4, eps<=1.2%, n_s<=2.2e-4)
- **x_end_Phi_c**: 0.98623 vs 0.986228 (bagil 2e-6)

## Ne dogrulandi (niceliksel cekirdek)

1. tab:exactscan sekiz satiri bagimsiz cozucuyle yeniden uretildi (24 sayisal sutun).
2. Basili otonum denklem (1-X^2)(sqrt(3/2)s-3X) dogru; dogrudan kozmik-zaman cozumuyle ayni yorunge.
3. Phi_c = 0.986228 M_Pl abstract degeri eps_H=1 ucnoktasindan cikiyor (bagil 2e-6).
4. Mukhanov-Sasaki tilt farki 3.95-5.65e-4 (makale 3.5-5.7e-4).
5. Domain wall / bias / BBN bloku 6/6 nicelik <=%3 hata.
6. Karanlik enerji uygun-bolge oranlari 89.5%/95.0% (metin 89.6%/95.1%).
7. Bir-halka beta eslesmesi bes kanalda tam (fark = 0).

## Ne dogrulanmadi

1. Enerji paylasimi (psi -> SM + chi + DE) turetilmemis; metin bunu kendisi de soyluyor.
2. Reheating: Gamma, dallanma oranlari, termalizasyon ve T_rh hesaplanmamis.
3. Lattice / nonlineer tachyonic kapanis yok (G5/G6/G9 NOT MET).
4. UV tamamlanma yok; EFT yalnizca H_*/M_Pl < 1e-4 ile sinirli.
5. CLASS/Cobaya olabilirlik analizi bagimsiz yeniden uretilmedi.

## Onerilen duzeltmeler (UYGULANMADI)

5 hunk + metinsel notlar: evidence/Q67_PROPOSED_main.tex.diff
