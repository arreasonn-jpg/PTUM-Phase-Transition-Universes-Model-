# TR-03 - Dejenerasyon teoremi: CW tek basina beta'yi belirlemez

## Ifade

  RG denklemi  mu dV/dmu + beta_p dV/dp - gamma phi dV/dphi = sabit
  icin (b_lam, b_m2, gamma) uclusu TEK DEGILDIR: her c icin
     (b_lam + 4c lam,  b_m2 + 2c m^2,  gamma + c)
  de bir cozumdur.

## Dogrulama

  c = 0     -> alan bagimliligi 1.51e-16
  c = 0.01  -> alan bagimliligi 1.51e-16
  c = -0.03 -> alan bagimliligi 1.51e-16

## Sonuc

  (b_lam + 4c*lam, b_m2 + 2c*m^2, gamma + c) HER c icin RG denklemini saglar -> CW tek basina beta'lari BELIRLEMEZ. Q64'un 'tekil dogrulama' yorumu burada DUZELTILDI: yalnizca tutarlilik.

## Dejenerasyon nasil cozulur?

  Anomali boyutu gamma'yi BAGIMSIZ olarak hesaplamak gerekir. 1-loop'ta
  oz-enerjinin p^2 kanali YOKTUR (tadpole-tipi), dolayisiyla
     gamma_Phi^(1) = gamma_psi^(1) = 0
  ve dejenerasyon yonu tam olarak sabitlenir: c = -gamma = 0.
  Bu, S4'teki cozumun tek oldugunu GARANTI eder (bkz. TR-07).

## Q64 ile fark

  Q64 bunu 'tekil dogrulama' olarak yorumlamisti. Q65: bu yalnizca
  TUTARLILIK (consistency) kosuludur; tek basina beta turetmez.
