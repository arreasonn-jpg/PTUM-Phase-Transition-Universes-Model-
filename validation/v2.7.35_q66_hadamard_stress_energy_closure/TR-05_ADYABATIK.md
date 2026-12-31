# TR-05 - 4. mertebe adyabatik (Hadamard) cikarma: bagimsiz turetme (S4)

Amac: UV aykiri terimleri durumdan BAGIMSIZ bicimde cikarmak. Kullanilan
yontem adyabatik (WKB) acilimdir; katsayilar sifirdan turetildi.

## Turetilen katsayilar

  w2 = (1/(2w))[ 3/4 (wdot/w)^2 - 1/2 (wddot/w) ]
     = (-2 w'' w + 3 w'^2)/(8 w^3)

  w4 = -(w2)^2/(2w)
     = (-4 w''^2 w^2 + 12 w'' w'^2 w - 9 w'^4)/(128 w^7)

## Neden bu kadar onemli

  w4 YALNIZCA w, w', w'' (jet) uzerinden ifade edilir. Bu, birinci
  mertebe adyabatik (Ricci tipi) acilimda W = w + eps^2 w2 + eps^4 w4
  toplaminin 4. mertebeye kadar TAM oldugu anlamina gelir: w''' veya
  w'''' gerekmez. Aksi halde '4. mertebe cikarma' eksik olurdu.

## Sayisal dogrulama

  2 W |v|^2 = 1 testi: 4e-6 ... 2e-8 (sikistirilmamis baslangic).

## Iki sayisal tuzak (kayda gecirildi)

  (1) RK4 tuzagi: v'' + w^2 v = 0 denkleminde klasik RK4 uniter DEGILDIR;
     hata adiabatik cikarmadan SONRA Lambda^4 gibi buyur ve sikistirilmis
     durumun isaretini bastirir. Cozum: her adimda w sabit (orta noktada
     dondurulmus) TAM harmonik propagator:
        v  <- cos(w dt) v + sin(w dt)/w * vdot
        vdot <- -w sin(w dt) v + cos(w dt) vdot
     dt'i kucultmek bu hatayi GIZLER, duzeltmez.

  (2) Sembolik tuzagi: genisletilmemis rasyonel Riccati formunda
     coeff(eps,4) cagrisi >600 s surer. Cozum: once expand(), sonra
     katsayiya bak; ya da Riccati'yi W^4 ile carparak polinom yap.

## Model

  duz uzay, xi=0, zaman bagimli kutle m^2(t) = m^2(1+0.5 tanh(t/T)), T=10/m; kutle PTUM'un m_eff^2(t) yapisini taklit eder
  DK=0.05, T0=-10.0, TOBS=30.0, DT=0.0025, kesimler=['256', '512', '1024', '2048']
