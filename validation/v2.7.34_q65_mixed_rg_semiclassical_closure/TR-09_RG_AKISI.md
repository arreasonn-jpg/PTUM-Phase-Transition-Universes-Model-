# TR-09 - Cok-olcekli RG akisi (S5B)

  Aralik: ln(mu/MU0) in [0, 13.815511] (1e6 olcek)
  Baslangic mu_0 = 1.410674e+12

  ln(mu/MU0)        m_Phi^2        m_psi^2     lambda_Phi     lambda_psi              h
      0.0000   6.746244e+25   1.000000e+26   2.275591e-13   1.000000e-01   3.467987e-11
      2.3026   6.746244e+25   1.008905e+26   2.275591e-13   1.026954e-01   3.498870e-11
      6.9078   6.746244e+25   1.027714e+26   2.275591e-13   1.085469e-01   3.564100e-11
     13.8155   6.746244e+25   1.058781e+26   2.275591e-13   1.186913e-01   3.671840e-11

## alpha'nin akisi

  b_alpha/alpha (girdi)      : 7.389414e-13
  lineer tahmin              : 1.020885e-11
  sayisal (Delta ln h - Delta ln m_psi^2): 1.055356e-11
  integral (b_alpha/alpha dt): 1.055197e-11
  O(beta^2) sapma            : 3.38 %

  alpha 1e6 olcek araliginda 1.055e-11 goreli kayar; bu, Q64'un 6.1e-6 'betasi'nin 1e6 olcekte uretecegi kaymanin ~1e-13'u kadardir. Kanonik parametrizasyon pratikte RG-degismezdir.

## Yorum

  - b_alpha/alpha sabit DEGILDIR: (4h + 6lP - h mP2/mS2) kombinasyonu
    akis boyunca degisir (m_psi^2 yuzde 5.878 buyurken m_Phi^2 neredeyse sabit).
  - Bu, bir beta fonksiyonunun normal davranisidir; Q64'teki gibi
    isaret degistiren bir 'calisma' degildir.
  - lambda_psi 1e6 olcek araliginda 0.1000 -> 0.1187 (Landau kutbu yok).
