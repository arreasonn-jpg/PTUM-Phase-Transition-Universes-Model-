# TR-16 - Kampanya sonucu ve Q66 dar Bogazi

## 1. Genel karar

  RG_CLOSED_VACUUM_OPEN

  RG sektoru kapandi; yari-klasik kapanis (vakum kosulu, nokta-ayirma
  penceresi, <T_munu>_ren, geri tepme) KAPANMADI.

## 2. b_alpha sonucu

  b_alpha = 1.281320e-17  (TURETILDI, kosulsuz)
  b_alpha/alpha = (4h + 6lP - h mP2/mS2)/(16 pi^2) = 7.389414e-13

## 3. Q64 ile karsilastirma

  Q64: 6.1129e-06 ; oran 4.7708e+11 ; Q64 degeri BETA DEGIL, FIT PARAMETRESI.

## 4. Gercekten hesaplanan betalar (DERIVED)

  b_m_Phi2, b_m_psi2, b_lambda_Phi, b_h, b_V0, b_alpha, gamma=0

## 5. Sembolik/kosullu kalanlar

  b_lambda_psi: CONDITIONALLY_DERIVED (lambda_psi kanonik degil)
  hilltop boyut-6+ operatorler: NOT_COMPUTABLE_FROM_CANONICAL_INPUTS

## 6. Vakum sonlu kosulu

  FINITE_CONDITION_NOT_SPECIFIED  (R1/R2/R3 aileleri tanimlandi, secilmedi)

## 7. Nokta ayirma

  Lambda/Hcal = 94.5919 < 100 -> pencere YOK (5.41 % eksik)

## 8. Stres-enerji ve korunum

  TOPLAM korunum sembolik TAM; sektor bazinda kaynak Q = (h/2) Phi^2 psi psidot.

## 9. Kapali / kirik halkalar

  Halka 1 (<T^psi_munu>_ren) KIRIK -> halka 2,3,4 KURULMADI.

## 10. Iki-ilmek hazirligi

  TWO_LOOP_NOT_READY

## 11. Testler, CI ve manifest

  Motor kontrolleri : 57/57 gecti
  Pytest            : 32 test (tests/test_ptum_q65_mixed_rg_semiclassical_closure.py)
  Kanit JSON        : 15
  Rapor             : 16 TR + README + motor + rapor ureteci
  Butunluk          : SHA256SUMS + Q65_MANIFEST.json (en son, kendini dislar)

## 12. Q66 icin EN ONEMLI TEK DARBOGAZ

  Nokta-ayirma penceresi: Lambda/Hcal = 94.5919, esik 100'un 5.41 % altinda.

  Bu, mode merdiveninin (Lambda_r = 4096) bir SONUCUDUR, fiziksel bir
  engel degildir: Lambda_r >= 4330.2 gerekir. Ancak yalnizca merdiveni
  uzatmak sigma->0 limitini KANITLAMAZ; analitik Hadamard ile IR
  parcanin hesaplanmasi (veya en azindan duzenli kismin ayri testi)
  gerekir. Q65'in onerdigi somut adim: <T_munu>_ren icin Hadamard
  parametrix tabanli, merdiven uzunlugundan BAGIMSIZ bir hesap.

## Gate durumu (degismedi)

  Gate 5 NOT MET, Gate 6 NOT MET, Gate 8 PARTIAL, Gate 9 NOT MET,
  Stage-5 CLOSED, P01 NOT STARTED. Kampanya hicbir gate'i acmadi/kapatmadi.
