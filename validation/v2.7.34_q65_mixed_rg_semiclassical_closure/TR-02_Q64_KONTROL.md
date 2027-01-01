# TR-02 - Q64 sonuclarinin BAGIMSIZ matematiksel kontrolu (S1)

Q64 motoru IMPORT EDILMEDI; ifadeler sifirdan yeniden turetildi.

## (1) mu_R turevi (acik)

  V_1 = M^4/(64 pi^2) [ln(M^2/mu^2) - 3/2],  M^2 = m^2 + lam phi^2/2
  mu dV_1/dmu = -2 M^4/(64 pi^2)   (acik)
  Sonlu fark dogrulamasi: FD = -3.166319e+09 ; analitik = -3.166319e+09  (rel < 1e-8)

## (2) Beta terimleri TREE potansiyele uygulanir (kuantum sayimi)

  b_lam = 3 lam^2/(16 pi^2) ; b_m2 = lam m^2/(16 pi^2)
  F(phi) alan bagimliligi = 1.51e-16  -> SABIT (dogru sayim)

  NOT: beta'lar 1-loop potansiyele uygulanirsa fazladan hbar^2 terimi uretir;
  Q64'un ilk denemesi bu hatayi yapmis, sonra duzeltmisti. Q65 bunu
  bagimsiz olarak dogruluyor.

## (3) Alan anomalisi katkisi

  -gamma phi dV/dphi terimi AYNI monomlari (phi^2, phi^4) uretir.
  Bu nedenle (b_lam, b_m2, gamma) uclusu TEK BASINA belirlenemez.

## (4) Alan-bagimsiz vakum karsi-terimi

  F(0) = -3.166287e+09
  -m^4/(32 pi^2) = -3.166287e+09
  -> vakum betasi b_V0 = m^4/(32 pi^2) (Q64 ile ayni, bagimsiz turetildi)

## (5) b_m2 neden beta fonksiyonu DEGIL

  Gorunur (naif) cozumun kapali formu:  b_m2 = m^2/(ln(m^2/mu^2) - 1)
        mu     sayisal b_m2      kapali form
        10     1.217976e+05     1.217976e+05
       100     2.773794e+05     2.773794e+05
      1000    -1.000000e+06    -1.000000e+06
     1e+04    -1.784067e+05    -1.784067e+05
     1e+06    -6.749683e+04    -6.749683e+04

  b_m2 isareti mu_R ile DEGISIYOR -> bir beta fonksiyonu olamaz.
  (Bir beta fonksiyonu semaya bagli olabilir, ancak isaret/olcek olarak
  bu denli serbest olamaz; bu, kesilmis ansatz'in fit parametresidir.)

## (6) Karisik sektor artiklari (Q64'un fonksiyonel formu ile)

  1-parametre artik: 2.9801e-02  (Q64: 2.9800e-02)
  2-parametre artik: 3.6700e-03  (Q64: 3.6700e-03)
  2-parametre katsayilari: b_m2 = -1.981765e+25 ; b_alpha = 6.112985e-06

  Q64'un sayilari YENIDEN URETILDI (bagimsiz kod, ayni formuller).
  -> Q64'un sayisal uygulamasi dogru; YORUMU (bunun bir beta oldugu) yanlis.
