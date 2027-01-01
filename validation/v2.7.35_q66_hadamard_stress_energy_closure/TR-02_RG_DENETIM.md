# TR-02 - Q65 RG sonuclarinin BAGIMSIZ denetimi ve alpha zincir kurali (S1)

Q65 motoru IMPORT EDILMEDI; beta fonksiyonlari 1-loop diyagramlarindan
yeniden turetildi (lambda/4! konvansiyonu).

## Turetilen beta fonksiyonlari (Q66, lambda/4!)

  b_mP2  = (h*mS2 + lambda_Phi*mP2)/(16*pi**2)
  b_mS2  = (h*mP2 + lambda_psi*mS2)/(16*pi**2)
  b_lP   = 3*(h**2 + lambda_Phi**2)/(16*pi**2)
  b_lS   = 3*(h**2 + lambda_psi**2)/(16*pi**2)
  b_h    = h*(4*h + lambda_Phi + lambda_psi)/(16*pi**2)

  Donusum: Q65 lambda/4 kullaniyordu -> lambda_4! = 6 lambda_4.
  Tek-alan limitleri: b_l = 3 l^2/(16 pi^2), b_m2 = l m^2/(16 pi^2)  (C05, C06)
  Alan anomalisi: gamma^(1) = 0 (yalnizca tadpole; p^2 kanali yok)     (C09)

## Q65 sayilarinin yeniden uretimi (bagimsiz kod)

  nicelik      deger          Q65 ile bagil fark
  b_m_Phi2     2.254458e+13   -3.98e-08
  b_m_psi2     3.799544e+23   1.02e-07
  b_h          1.317677e-13   4.24e-10

  Tum farklar <= 1e-6 (float yuvarlama mertebesi) -> Q65 sayisal uygulamasi
  BAGIMSIZ olarak dogrulandi (C10).

## alpha zincir kurali

  Tanim : alpha = (E_th/Phi_c)^2 ;  kanonik baglanti: h = 2 m_psi^2/Phi_c^2
  Kural : beta_alpha/alpha = 2(beta_Eth/E_th - beta_PhiC/Phi_c)
  Kapanma kosulu: beta_h/h - beta_m_psi2/m_psi^2 = 0 olmak ZORUNDA

  Olculen kapanma ihlali: 7.389423e-13

  Okuma R1 (E_th, Phi_c sabit disal olcekler): beta_alpha = 0 (tam), ancak
    kanonik parametrizasyon 1-loop'da RG-KAPALI DEGIL.
  Okuma R2 (h ve m_psi^2 bagimsiz): beta_alpha/alpha = 7.389423e-13 -> alpha KOSMALI.

## Sonuc

  Q65'in 'b_alpha KOSULSUZ beta' iddiasi GERI CEKILDI. b_alpha = 1.281321e-17 degeri, kanonik parametrizasyonun RG-KAPANMA IHLALININ olcusudur; temel bir baglasimin beta fonksiyonu DEGILDIR. Sayisal deger gecerlidir, YORUM duzeltilmistir.

  Q64'un 6.1129e-06 degeri HICBIR okumada beta olamaz: 12 mertebe buyuk ve mu_R'ye bagimli.

  main.tex denetimi (C13): E_th ve Phi_c icin RG-running ifadesi YOK;
  'running' kelimesi yalnizca LaTeX baslik komutlarinda (\titlerunning,
  \authorrunning) gecer, beta_ sembolleri yalnizca beta_f / beta_iso
  (faz-uzayi ve izokurvatur) icin kullanilir. mu_R bir MS-bar olcegidir
  ama E_th/Phi_c'nin kostugu iddia EDILMEZ.
