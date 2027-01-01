# Q65 - Phi-psi Karisik Sektorun 1-Loop RG Turetimi ve Yari-Klasik Kapanis

Paket: validation/v2.7.34_q65_mixed_rg_semiclassical_closure
Motor: code/ptum_q65_mixed_rg.py (BAGIMSIZ; Q64 motoru import EDILMEZ)
Kontroller: 57/57 gecti

## Genel karar

  RG_CLOSED_VACUUM_OPEN

  RG sektoru (beta fonksiyonlari, b_alpha, vakum betasi) KAPANDI; yari-klasik kapanis (sonlu kosul, nokta-ayirma penceresi, <T_munu>_ren, geri tepme) KAPANMADI. Tek bir 'basari' etiketi bu farki gizlememeli.

## En onemli sonuc (b_alpha)

  Q64'un b_alpha = 6.1129e-06 degeri GERCEK BIR BETA FONKSIYONU DEGILDIR.
  Q65'te tam turetilen deger:  b_alpha = 1.281320e-17
  Oran (Q64/Q65) = 4.7708e+11  -> Q64 degeri 477078460853 kat buyuk.

  Kapali form (lambda_psi'DEN TAMAMEN BAGIMSIZ):
    b_alpha/alpha = (4h + 6 lambda_Phi - h m_Phi^2/m_psi^2)/(16 pi^2)
    b_alpha/alpha = 7.389414e-13

  Q64 degerinin uc nedeni:
   (1) kesilmis TEK-OZ DEGER CW ansatz'i (2x2 kutle matrisinin ikinci
       oz-degeri ve karisim acisi ihmal edilmis),
   (2) beta terimleri 1-loop potansiyele uygulanmis (tree'ye degil),
   (3) elde edilen 'beta' mu_R'ye GUCLU bagimli -> tanimi geregi beta degil.

## Karar matrisi ozeti (12 satir)

  KAPANDI            : M01, M02, M03, M05
  KOSULLU_KAPANDI    : M08
  KISMI              : M04, M10
  KAPANMADI          : M06, M07, M09, M11, M12

  Tek bir 'basari' etiketi bu farkli olgunluk derecelerini gizlemez.

## Gate durumu (DEGISMEDI)

  Gate 5  : NOT MET
  Gate 6  : NOT MET
  Gate 8  : PARTIAL
  Gate 9  : NOT MET
  Stage-5 : CLOSED
  P01     : NOT STARTED

Kampanya hicbir gate'i acmadi veya kapatmadi.
