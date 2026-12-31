# TR-10 - Vakum enerjisi sonlu kosulu (S6)

## Soru 1: kanonik kaynak psi icin sonlu kosul veriyor mu?

  HAYIR -> FINITE_CONDITION_NOT_SPECIFIED

  Kanonik metin yalnizca V_1'(Phi_c) = 0 turunden TUREV kosulu verir (etkin potansiyel minimumu, alan-bagimli). Bu kosul psi-vakum enerjisinin alan-bagimsiz sabitini (rho_psi) FIXLEMEZ.

## Soru 2: CW kosulu psi'ye aktarilabilir mi?

  Kosullu olarak, EK varsayimlarla: (i) psi'nin arka plan degeri sifirsa (psi = 0) ve (ii) psi dongusunun katkisi Phi_c'de ihmal edilebilirse, V_1'(Phi_c)=0 korunur, ancak rho_psi icin HICBIR bilgi vermez.

  Aktarim icin gereken ek varsayim: 'psi vakum enerjisi bilinen bir olcekte sifira normalize edilmistir'. Bu kanonik metinde YOK.

## Aileler (kosullu)

  R1 - rho-koordinati
      kosul: rho_psi(mu_0) = 0
      etki : rho_psi(mu) = rho_1loop(mu) - rho_1loop(mu_0); rho ve p birlikte oynar; <psi^2> serbest kalir

  R2 - <psi^2>-koordinati
      kosul: <psi^2>_psi(mu_0) = 0
      etki : <psi^2> belirlenir; rho sabiti yeniden serbestlesir

  R3 - p-koordinati
      kosul: p_psi(mu_0) = 0
      etki : p = -rho oldugundan R1'in ters isaretli esdegeri

## Olcek etkisi (mu_0 -> 10 mu_0)

  rho ailesi genisligi        : 7.290645e+49
  buna karsilik rho_psi/rho_Phi: 7.291e-15
  <psi^2> ailesi genisligi    : 2.916258e+24
  p ailesi genisligi          : -7.290645e+49 (rho ile ZIT isaretli)

  Aile genisligi, geri tepme oranindan (rho_psi/rho_Phi ~ 1.6e-15) DAHA KUCUK veya ayni mertebeden degil: 7.291e-15. Bu nedenle kosulun belirtilmemis olmasi FIZIKSEL sonuclari degistirmez, ancak FORMEL olarak kapanis YOKTUR.

## Karar

  FINITE_CONDITION_NOT_SPECIFIED

  Formel olarak kapanis YOKTUR; fiziksel sonuclar (geri tepme orani,
  kucukluk) bu belirsizlikten etkilenmez. Bu ayrim korunmalidir.
