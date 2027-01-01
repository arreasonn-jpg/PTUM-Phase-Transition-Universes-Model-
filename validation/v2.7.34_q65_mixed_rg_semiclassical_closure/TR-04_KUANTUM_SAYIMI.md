# TR-04 - Kuantum sayimi: beta'lar neden TREE potansiyele uygulanir

## RG denklemi

  mu dV/dmu|_phi = 0  =>  beta_p dV_tree/dp + [acik mu bagimliligi] = 0

  Acik mu bagimliligi yalnizca 1-loop parcasindan gelir:
     mu dV_1/dmu = -2 M^4/(64 pi^2)
  Beta terimleri ise TREE potansiyele etki eder (cunku beta ~ hbar,
  dV_tree/dp ~ hbar^0 -> carpim hbar^1).

## Hata: beta'lari 1-loop potansiyele de uygulamak

  O zaman ekstra hbar^2 terimler olusur ve denge bozulur. Bozulmayi
  absorbe etmek icin 'gorunur' bir katsayi tanimlanir:

     b_m2^gorunur = m^2/(ln(m^2/mu^2) - 1)

  Sayisal dogrulama (kapali form ile birebir):

        mu     sayisal b_m2      kapali form
        10     1.217976e+05     1.217976e+05
       100     2.773794e+05     2.773794e+05
      1000    -1.000000e+06    -1.000000e+06
     1e+04    -1.784067e+05    -1.784067e+05
     1e+06    -6.749683e+04    -6.749683e+04

  Bu nicelik mu_R'ye bagimlidir ve isaret degistirir: beta DEGIL.

## Q64'un karisik sektor b_alpha'si bu sinifa girer

  TR-08'deki mu_R taramasinda ayni davranis gorulur: b_alpha dort
  dekadlik olcekte buyuk olcude degisir. Bu, kesilmis bir ansatz'in
  (tek oz-deger) eksik fizigi 'calisma' olarak absorbe etmesinin
  imzasidir.

## Ders

  - Kuantum sayimi (hangi terime hangi beta) turetimin parabazidir.
  - Bir 'beta' adayi: (i) semaya bagli olabilir, (ii) olcek ile
    logaritmik degismelidir, (iii) isaret/olcek olarak serbest
    OLMAMALIDIR. Q64'un b_alpha'si (iii)'u ihlal eder.
