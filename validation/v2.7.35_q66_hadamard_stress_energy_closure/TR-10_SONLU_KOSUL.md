# TR-10 - Sonlu renormalizasyon kosulu arastirmasi (S8)

  Karsilastirma noktasi: t=30.0, m^2=1.4975 m_psi^2, mu_R=1000 m_psi

  sema                              rho_ren       <psi2>_ren
  P1_adyabatik_Hadamard          2.3283e-10       5.6190e-10
  P2_CW_MS_kanonik               5.2942e-02      -1.3667e-01
  P3_kritik_nokta                0.0000e+00       0.0000e+00

  Oranlar: rho P2/P1 = 2.3e+08 ; <psi2> P2/P1 = 2.4e+08 (ters isaret: True)

## SONUC

  SONLU RENORMALIZASYON KOSULU BULUNAMADI (tek, dogal, butun gozlemlenebilirleri sabitleyen kosul yok)

## Aranan kosullar

  K1: adyabatik (Hadamard) taban
     saglanan: rho_ren ~ 0 (bu pencere)
     sorun    : durum secimine bagli; kanonik CW/MS ile 1e8 mertebesinde celisir

  K2: MS-bar (main.tex, c=3/2)
     saglanan: RG-tutarli, log'lar minimize
     sorun    : O(m^4) ve O(m^2 R) yerel sabitler serbest kalir; CC'yi olcmez, kosar

  K3: kritik-nokta normalizasyonu rho(Phi_c)=0
     saglanan: bir sabiti sabitler
     sorun    : tek bagimsiz kombinasyonu sabitler; p, iz, <psi^2> serbest

  K4: trace-anomali normalizasyonu
     saglanan: anomali katsayisi kesin (a2)
     sorun    : anomali disi (m^4, m^2 R) parcalari sabitlemez

## Sema aileleri

  R1 : Adyabatik/Hadamard taban: rho_ren ~ 0; durum-bagimli; sikistirilmis durumlarda merdiven-bagimli oldugu icin fiziksel vakum degil

  R2 : MS-bar / CW (main.tex): RG-tutarli; O(m^4), O(m^2 R) yerel belirsizlikler kosan karsi-terimlerle tasinir; gozlemlenebilir basina ayri sabit

  R3 : Kritik-nokta normalizasyonu rho(Phi_c)=0; Phi_c'de P2 ile ortusur, tek kombinasyonu sabitler

## Gozlemlenebilir basina sema bagimliligi (AYRI yargilar)

  iz     : anomali parcasi sema-bagimsiz (a2/16pi^2); m^4 parcasi sema-bagimli
  p      : rho ile ayni yapi (p = 1/2 psidot^2 - grad/6 - m^2 psi^2/2); iz uzerinden bagimli
  psi2   : P1=+5.62e-10 ; P2=-1.37e-01 -> 2.4e+08 x ve ters isaret
  rho    : P1 ~ 2.3e-10 ; P2 ~ 5.3e-2 -> 2.3e+08 x, TAMAMEN sema-bagimli

## RG-olcek bagimsizligi (AYRI yargi)

  AYRI degerlendirildi: d rho/dln mu_R = m^4/(32 pi^2) (yerel, a2 yok) -> kosan CC ile yutulur
  Kosul : yalnizca Lambda karsi-terimi kosuyorsa; bu pakette 1-ilmek beta turetildi, 2-ilmek yok
  Durum : RG-olcek bagimsizligi 1-ilmekte TUTARLI; UV-merdiven bagimsizligi (C29/C30) AYRI testtir

  BAGIMSIZLIK TURLERI AYRILDI:
    (a) UV-merdiven bagimsizligi  -> S4/S5 (Lambda degisimi)  [DOGRULANDI]
    (b) RG-olcek bagimsizligi      -> S8 (mu_R degisimi)       [1-ilmek tutarli]
    (c) sema bagimsizligi          -> S8 (cikarma recetesi)    [YOK]
