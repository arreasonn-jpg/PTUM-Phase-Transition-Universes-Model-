# TR-12 - Karar matrisi (10 konu; her biri AYRI)

  no  konu                                       karar                          kanit
  1   Q65 RG sonuclarinin bagimsiz denetimi      DOGRULANDI                     C05-C10
  2   Hadamard parametresi ve 2-nokta fonksiyonu DOGRULANDI                     C14-C18
  3   Renormalize stres-enerji (rho, p, iz ayri) KISMI                          C19-C24, C29-C30
  4   UV merdiveni bagimsizligi (A vs B)         DOGRULANDI (Hadamard durumlar  C28-C34
  5   Kuantum durum bagimliligi                  DOGRULANDI (sinirli)           C32-C34
  6   Kovaryant korunum / aktarim                KISMI                          C35-C36, C19-C19b
  7   Phi geri tepmesi                           KISMI (aralik-kosullu)         C37-C40
  8   Sonlu renormalizasyon kosulu               BULUNAMADI                     C41-C42
  9   Iki-ilmek hazirligi                        PARTIAL                        C43
  10  Bagimsiz motor + kanit + rapor + testler   DOGRULANDI                     C01-C04

## Gerekceler

  1 (DOGRULANDI):
      5 beta + gamma^(1)=0 bagimsiz turetildi; Q65 sayilari <=1e-6 ile yeniden uretildi

  2 (DOGRULANDI):
      V0, V1, a2, anomali; U/V0/V1 geometrik, W (kuyruk) tek durum-bagimli parca

  3 (KISMI):
      rho/p/iz ayri hesaplandi; sonlu parca sema-bagimli (S8)

  4 (DOGRULANDI (Hadamard durumlar icin)):
      rho_ren yayilim 2.4e-10, <psi2>_ren %2.3; merdiven tek basina YETERSIZ (Lambda^4/ Lambda^2)

  5 (DOGRULANDI (sinirli)):
      iki Hadamard durum merdiven-bagimsiz ve farkli; sikistirilmis durum REDDEDILDI

  6 (KISMI):
      klasik kimlik %1.5e-4 ile dogrulandi; renormalize seviyede karsi-terim akisi gerekir; Q62/Q63/Q64/Q65 artiklari AYRI raporlandi

  7 (KISMI (aralik-kosullu)):
      |V_cw|/V_0 <= 1e-10 ve Phi_c bir-ilmekte korunur; yalnizca test edilen aralikta

  8 (BULUNAMADI):
      R1/R2/R3 aileleri; gozlemlenebilir basina sema bagimliligi ayri; RG-olcek ayri yargi

  9 (PARTIAL):
      1-ilmek girdiler hazir, 2-ilmek katsayilar YOK; sayisal 2-ilmek iddiasi NOT_READY

  10 (DOGRULANDI):
      motor bagimsiz (C04), JSON kanit, SHA256 manifest (rapor betigi), testler

## GENEL HUKUM

  GENEL HUKUM: KISMI. Hadamard yerel yapisi ve UV-merdiven bagimsizligi DOGRULANDI; sonlu renormalizasyon kosulu BULUNAMADI; iki-ilmek HAZIR DEGIL; Phi geri tepmesi yalnizca test edilen aralikta kucuk.

## Kapanmayan bosluklar

  - sonlu renormalizasyon kosulu yok -> rho_psi'nin isaret/buyuklugu sema-bagimli
  - renormalize seviyede aktarim kimligi karsi-terim akisi olmadan ifade edilemez
  - 2-ilmek katsayilarinin hicbiri turetilmedi
  - Phi geri tepmesinin gozlemlenebilir etkisi (n_s, r) hesaplanmadi
  - sikistirilmis/Hadamard olmayan durumlar icin fiziksel yorum yok
  - Q62/Q63/Q64/Q65 artiklari ortalanmadi; her biri ayri raporlandi

## Kapilar

  Gate 5   NOT MET (degismedi)
  Gate 6   NOT MET (degismedi)
  Gate 8   PARTIAL (degismedi)
  Gate 9   NOT MET (degismedi)
  P01      NOT STARTED (degismedi)
  Stage-5  CLOSED (degismedi)

  Kampanya hicbir gate'i acmadi/kapatmadi.
