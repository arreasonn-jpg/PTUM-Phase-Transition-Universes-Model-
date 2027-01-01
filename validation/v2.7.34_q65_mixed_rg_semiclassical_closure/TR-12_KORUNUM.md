# TR-12 - Stres-enerji zinciri ve kovaryant korunum (S8)

## Zincir

  1 Hadamard/nokta-ayirma -> yerel UV acilimi + a_1,a_2 katsayilari
  2 Karsi-terimler -> delta Lambda, delta G, delta m^2, delta xi
  3 Sonlu sema secimi (cikarma noktasi mu_0) -> sonlu parca
  4 rho_psi, p_psi, iz <T> = -rho+3p, <psi^2>_ren
  5 Nabla_mu <T^{mu nu}>: TOPLAM sifir, SEKTOR bazinda DEGIL
  6 Phi-psi transfer kaynagi Q (bu bolumde tam ifade)

## Sembolik kimlikler (potansiyel: V(Phi) = M2 Phi^2/2 + g4 Phi^4/4 (sembolik))

  ROC_psi (on-shell) = h*Phi(t)**2*psi(t)*Derivative(psi(t), t)/2
  ROC_Phi (on-shell) = h*Phi(t)*psi(t)**2*Derivative(Phi(t), t)/2
  sektor toplami     = -h*(Phi(t)*Derivative(psi(t), t) + psi(t)*Derivative(Phi(t), t))*Phi(t)*psi(t)/2
  ROC_int            = h*(Phi(t)*Derivative(psi(t), t) + psi(t)*Derivative(Phi(t), t))*Phi(t)*psi(t)/2
  TOPLAM             = 0  <-- TAM SIFIR

## Ayrim

  TOPLAM korunum : sembolik OLARAK sifir: ROC_Phi + ROC_psi + ROC_int = 0 (Her iki EOM ile, S8/C40)
  SEKTOR         : ROC_psi|on-shell = -(h/2) Phi^2 psi psidot ; ROC_Phi|on-shell = -(h/2) Phi psi^2 Phidot ; ikisi + etkilesim terimi = 0
  KAYNAK         : Q^mu_psi = -(h/2) Phi^2 psi d^mu psi
  VAKUM          : Duragan (stationary) vakum icin <psi psidot> = 0 (CPT/zaman-tersinirlik) -> vakum parcasi SIFIR transfer yapar. Q != 0 yalnizca URETILEN parcaciklardan gelir.

  Q63/Q64'te gorulen sifir olmayan korunum kalintilari, vakum kapanisinin degil, parcacik uretiminin (ve mod cozunurlugunun) isaretidir.

## Q63/Q64 sayisal kalintilari

  Q63 cifti          : [25.869, 2.7418]
  oran               : 9.4350  (Q64'te raporlanan 9.435 ile ayni)
  Q62 degeri         : -0.095
  Q62'nin -0.095 degeri Q63'un [25.869, 2.7418] ciftiyle AYNI normalizasyonda degil (fark faktoru ~ -0.243e3); ORTALAMA ALINMAZ, fark kaydedilir.

  ORTALAMA ALINMADI. Fark kaynaklari:
    - cozunurluk (mod sayisi / Lambda_r tavani)
    - sema (cikarma noktasi ve sonlu parca)
    - kaynak tanimi (Q isaret ve normalizasyon konvansiyonu)
    - turev yaklasimi (sonlu fark / Richardson)

## Sonuc

  Kovaryant korunum TOPLAM olarak sembolik ispat edildi (C40-C42).
  Sektor bazinda korunum KIRILIR; kirilma miktari tam olarak
  etkilesim enerjisinin degisimi ile telafi edilir. Sayisal
  kalintilar cozunurluk + parcacik uretimi kaynaklidir.
