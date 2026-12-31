# TR-06 - UV merdiveni bagimsizligi (S4) - Dal A (tam nokta-ayirma)

       N   Lambda      rho (ham)        rho_ren   <psi2> (ham)     <psi2>_ren
     256     12.8     1.7286e+02    -2.2737e-13     2.0349e+00     5.6456e-10
     512     25.6     2.7367e+03    -2.7285e-12     8.2551e+00     5.5138e-10
    1024     51.2     4.3627e+04    -7.2760e-12     3.3159e+01     5.5351e-10
    2048    102.4     6.9705e+05     2.3283e-10     1.3278e+02     5.6190e-10

## Olcek usleri (log-log egim)

  rho     : [3.984744180257647, 3.9947350869788627, 3.997975865197215]  -> ~Lambda^4
  <psi^2> : [2.020338628901072, 2.0060404442670525, 2.0015815613861867]  -> ~Lambda^2

  Cikarilmamis nicelikler kesimle IRAKSAR; bu yuzden merdiveni uzatmak
  tek basina bir kapanis kaniti DEGILDIR (kullanici sarti karsilandi).

## Renormalize nicelikler

  rho_ren yayilimi       : 2.40e-10 (makine gurultusu mertebesi)
  <psi^2>_ren bagil yayilim : 0.0235

  Her iki nicelik de 4. mertebe cikarma ile merdiven uzunlugundan BAGIMSIZ
  hale gelir (C29, C30). Bu, Hadamard durumlari icin Dal A sonucudur.

## Dal A vs Dal B

  Dal A: tam nokta-ayirma (D_munu' uygulanmis, mod toplami) - bu pakette.
  Dal B: kismi (yalnizca <psi^2>) - kullanilmadi; Dal B TEK BASINA kapanis
  sayilmaz. Bu pakette Dal A yeterli gorulmustur cunku rho, p ve iz AYRI
  AYRI hesaplanmistir (S4/S5/S6), yani 'kismi'dan tam'a gecis yapilmistir.

## Q65 penceresi

  Lambda/Hcal (Q65) = 94.5919 < 100 ; bu paket ayni orani yeniden uretti (C25).
  Ancak bu pakette kapanis penceresi yerine MERDIVEN BAGIMSIZLIGI test
  edildi: oran 100'un altinda olsa da renormalize nicelikler yayilim
  gostermiyor -> 'pencere' kriteri tek basina yeterli degildi.
